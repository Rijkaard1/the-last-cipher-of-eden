using Eden.Server.Api.Infrastructure;
using Eden.Core;
using Eden.Server.Data;
using Eden.Server.Data.Runs;
using Eden.Server.Domain;

namespace Eden.Server.Api.Services;

/// <summary>The Daily Challenge (section 11.2 of the server design). The day is a Bangkok day.</summary>
public sealed class DailyService(DatabaseGate gate, BankProvider bankProvider, LanguageAccess languages, TimeProvider clock)
{
    private DailyStore Store => new(gate.Require());

    /// <summary>The challenge of today. If nobody has asked yet, it is made now with a seed that comes from the date and the language, so the set is the same for every player.</summary>
    public async Task<DailyRow> TodayAsync(string language)
    {
        var today = BangkokTime.Today(clock);
        var existing = await Store.FindAsync(today, language);
        if (existing is not null) return existing;

        var bank = await bankProvider.GetAsync();
        var seed = DailyDraw.Seed(today.ToString("yyyy-MM-dd"), language);
        var picked = bank.ActiveByRegion.TryGetValue(language, out var byRegion) ? DailyDraw.Pick(byRegion, seed) : new List<int>();
        if (picked.Count < GameRules.DailyQuestions)
            throw ApiException.Unavailable("This language does not have 10 questions in the regions 1 to 6 yet.", 3600);
        var created = await Store.GetOrCreateAsync(today, language, seed, picked.Select(id => bank.Questions[(language, id)].DbId).ToArray());
        return created ?? throw ApiException.Unavailable("The challenge could not be made.");
    }

    public async Task<DailyBody> GetAsync(PlayerRow player, string language)
    {
        var code = await languages.RequireAsync(language);
        var row = await TodayAsync(code);
        var bank = await bankProvider.GetAsync();
        var score = await Store.ScoreOfAsync(row.Id, player.Id);
        var today = BangkokTime.Today(clock);
        // the streak is alive if the player played yesterday or today
        var streak = player.LastDailyOn is { } last && last >= today.AddDays(-1) ? player.DailyStreak : 0;
        return new DailyBody(row.Id, row.ChallengeDate, code, row.QuestionIds.Select(id => bank.SourceIdOf[id]).ToList(), score is not null, score, streak);
    }

    public async Task<BoardBody> BoardAsync(PlayerRow player, string language, string? dateText)
    {
        var code = await languages.RequireAsync(language);
        var date = BangkokTime.Today(clock);
        if (dateText is not null && !DateOnly.TryParseExact(dateText, "yyyy-MM-dd", out date))
            throw ApiException.Validation("The request was refused.", new Dictionary<string, string> { ["date"] = "Use a date such as 2026-12-18." });
        if (date > BangkokTime.Today(clock)) throw ApiException.NotFound("This day has not come yet.");
        var row = date == BangkokTime.Today(clock) ? await TodayAsync(code) : await Store.FindAsync(date, code) ?? throw ApiException.NotFound("There was no challenge on this day.");

        var top = await Store.BoardAsync(row.Id, player.Id, false);
        var me = top.FirstOrDefault(r => r.PlayerId == player.Id) ?? (await Store.BoardAsync(row.Id, player.Id, true)).FirstOrDefault();
        return new BoardBody("daily", code, 0, "all", top.Select(r => new BoardEntryBody(r.Position, r.Name, r.Level, r.Score, null, r.TotalTimeMs)).ToList(),
            me is null ? null : new BoardMeBody(me.Position, me.Score, null));
    }
}
