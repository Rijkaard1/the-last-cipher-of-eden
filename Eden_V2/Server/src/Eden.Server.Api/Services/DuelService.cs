using System.Security.Cryptography;
using Eden.Core;
using Eden.Server.Api.Infrastructure;
using Eden.Server.Data;
using Eden.Server.Data.Runs;
using Eden.Server.Data.Social;
using Eden.Server.Domain;
using Microsoft.Extensions.Options;

namespace Eden.Server.Api.Services;

/// <summary>Duels (section 12.2 of the server design). A Duel is a challenge with 48 hours to answer; there is no real-time connection.</summary>
public sealed class DuelService(DatabaseGate gate, FriendService friends, LanguageAccess languages, BankProvider bank, TimeProvider clock, IOptions<GameOptions> game)
{
    private DuelStore Store => new(gate.Require());

    public async Task<DuelBody> CreateAsync(PlayerRow me, DuelCreateRequest request)
    {
        var f = new Dictionary<string, string>();
        if (string.IsNullOrWhiteSpace(request.Language)) f["language"] = "This field is required.";
        if (request.Band is not (>= 1 and <= 3)) f["band"] = "Use 1 to 3.";
        if (f.Count > 0) throw ApiException.Validation("The request was refused.", f);

        var won = await new PlayerRepository(gate.Require()).WonStoryRegionsAsync(me.Id);
        if (!Progression.UnlockedModes(won, game.Value.UnlockAll).Contains(GameRules.Duel))
            throw new ApiException(new(403, "mode_locked", "Duels open when chapter 4 is finished."));
        var language = await languages.RequireAsync(request.Language);

        PlayerRef? opponent = null;
        if (!string.IsNullOrWhiteSpace(request.OpponentFriendCode))
        {
            opponent = await friends.FindAsync(me, request.OpponentFriendCode);
            if (!await friends.AreFriendsAsync(me.Id, opponent.Id)) throw new ApiException(new(403, "not_friends", "A Duel needs a friend. Send a friend request first."));
        }

        // the 10 questions are fixed now, so both players answer the same questions even if the bank grows before the opponent plays
        var theBank = await bank.GetAsync();
        var seed = BitConverter.ToInt64(RandomNumberGenerator.GetBytes(8));
        var picked = theBank.ActiveByRegion.TryGetValue(language, out var byRegion)
            ? QuestionSets.Spread(byRegion, QuestionSets.DuelRegions(request.Band!.Value), GameRules.DuelQuestions, seed)
            : new List<int>();
        if (picked.Count < GameRules.DuelQuestions)
            throw new ApiException(new(422, "not_enough_questions", "This language does not have enough questions for this band yet."));

        var id = await Store.CreateAsync(new NewDuel
        {
            ChallengerId = me.Id, OpponentId = opponent?.Id, IsGhost = opponent is null, Language = language, Band = request.Band!.Value, Seed = seed,
            QuestionIds = picked.Select(src => theBank.Questions[(language, src)].DbId).ToArray(), ExpiresAt = clock.GetUtcNow().AddHours(GameRules.DuelHours),
        });
        return await GetAsync(me, id);
    }

    public async Task<DuelBody> GetAsync(PlayerRow me, Guid id)
    {
        var duel = await Store.FindAsync(id);
        if (duel is null || !IsVisibleTo(duel, me.Id)) throw ApiException.NotFound("No Duel of yours has this id.");
        return await ToBodyAsync(duel, me.Id);
    }

    public async Task<IReadOnlyList<DuelBody>> ListAsync(PlayerRow me, string? box)
    {
        var parsed = (box ?? "inbox").ToLowerInvariant() switch
        {
            "inbox" => DuelBox.Inbox, "sent" => DuelBox.Sent, "finished" => DuelBox.Finished, _ => (DuelBox?)null,
        };
        if (parsed is null) throw ApiException.Validation("The request was refused.", new Dictionary<string, string> { ["box"] = "Use inbox, sent or finished." });
        var rows = await Store.ListAsync(me.Id, parsed.Value);
        var result = new List<DuelBody>();
        foreach (var row in rows) result.Add(await ToBodyAsync(row, me.Id));
        return result;
    }

    public async Task DeclineAsync(PlayerRow me, Guid id)
    {
        switch (await Store.DeclineAsync(id, me.Id))
        {
            case DeclineStatus.NotFound: throw ApiException.NotFound("No Duel of yours has this id.");
            case DeclineStatus.NotOpponent: throw new ApiException(new(403, PlayerErrorCodes.Forbidden, "Only the player who was challenged can decline a Duel."));
            case DeclineStatus.AlreadyFinished: throw new ApiException(new(409, "duel_finished", "This Duel is finished already."));
        }
    }

    /// <summary>The challenger sees a Duel from its creation; the opponent only after the challenger has played it.</summary>
    private static bool IsVisibleTo(DuelRow d, Guid player) =>
        d.ChallengerId == player || (d.OpponentId == player && d.ChallengerRunId is not null);

    private async Task<DuelBody> ToBodyAsync(DuelRow d, Guid me)
    {
        var challenger = d.ChallengerId == me;
        var finished = d.Status == "finished";
        var theBank = await bank.GetAsync();
        var questionIds = d.QuestionIds.Select(id => theBank.SourceIdOf[id]).ToList();

        var myScore = challenger ? d.ChallengerScore : d.OpponentScore;
        var myTime = challenger ? d.ChallengerTimeMs : d.OpponentTimeMs;
        int? theirScore = null, theirTime = null;
        string? outcome = null;
        int? rating = null;
        if (finished)
        {
            theirScore = d.IsGhost ? d.GhostScore : challenger ? d.OpponentScore : d.ChallengerScore;
            theirTime = d.IsGhost ? d.GhostTimeMs : challenger ? d.OpponentTimeMs : d.ChallengerTimeMs;
            outcome = d.WinnerId == me ? "won"
                : d.WinnerId is not null ? "lost"
                : d.IsGhost && DuelRules.Decide(new DuelSide(myScore ?? 0, myTime ?? 0), new DuelSide(theirScore ?? 0, theirTime ?? 0)) != DuelOutcome.Draw ? "lost"
                : "draw";
            rating = d.IsGhost ? 0 : challenger ? d.RatingChange : -d.RatingChange;
        }
        return new DuelBody(d.Id, challenger ? "challenger" : "opponent", d.ChallengerName, d.IsGhost ? null : d.OpponentName, d.IsGhost, d.Language, d.Band, d.Status,
            d.CreatedAt, d.ExpiresAt, questionIds, myScore, myTime, theirScore, theirTime, outcome, d.WinnerName, rating);
    }
}
