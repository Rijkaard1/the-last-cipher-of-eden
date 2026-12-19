using System.Text.Json;
using Eden.Core;
using Eden.Server.Api.Infrastructure;
using Eden.Server.Data;
using Eden.Server.Data.Content;
using Eden.Server.Data.Runs;
using Eden.Server.Data.Social;
using Eden.Server.Domain;
using Microsoft.Extensions.Options;

namespace Eden.Server.Api.Services;

/// <summary>
/// POST /runs: the steps of section 8 of the server design. A run arrives as answers only; the score, the XP and the coins are calculated here
/// by the same <see cref="RunReplay"/> that the game uses. A run that cannot be true is kept with a reason and pays nothing.
/// </summary>
public sealed class RunService
{
    private static readonly HashSet<string> Modes = new() { "story", "practice", "time_attack", "survival", "boss_rush", "code_fixer", "daily", "duel", "class" };
    private static readonly HashSet<string> Results = new() { "won", "lost", "finished", "abandoned" };
    private const int MaxAnswersInBody = 400;

    private readonly DatabaseGate _gate;
    private readonly PlayerService _players;
    private readonly TimeProvider _clock;
    private readonly IOptions<GameOptions> _game;
    private readonly BankProvider _bank;
    private readonly DailyService _daily;
    private readonly DuelService _duels;

    public RunService(DatabaseGate gate, PlayerService players, TimeProvider clock, IOptions<GameOptions> game, BankProvider bank, DailyService daily, DuelService duels)
    {
        _gate = gate; _players = players; _clock = clock; _game = game; _bank = bank; _daily = daily; _duels = duels;
    }

    private RunStore Store => new(_gate.Require());
    private ProfileStore Profile => new(_gate.Require());

    public async Task<(RunResultBody Body, bool Created)> SubmitAsync(PlayerRow player, RunSubmission s)
    {
        Validate(s);
        var existing = await Store.FindAsync(s.Id);
        if (existing is not null)
        {
            if (existing.PlayerId != player.Id) throw new ApiException(new(409, "run_id_taken", "A run with this id exists for another player."));
            return (await ToBodyAsync(existing), false);
        }

        var record = Start(player, s);
        var check = await CheckAsync(player, s);
        if (check.Reason is not null) return await RejectAsync(player, record, check.Reason);
        var replay = check.Replay;
        var resolved = check.Resolved;
        record.DailyChallengeId = check.DailyId;
        record.DailyDate = check.DailyDate;
        record.ClassId = check.ClassId;
        record.DuelId = check.DuelId;
        if (check.DuelBand is { } duelBand) record.Band = duelBand;

        // the checked values replace everything that the game said
        record.Verified = true;
        record.Score = replay!.Score;
        record.XpEarned = replay.Xp;
        record.CoinsEarned = replay.Coins;
        record.BugsAtEnd = _isFinaleOrStoryOrSurvival(record.Mode) ? replay.BugsAtEnd : null;
        record.Facts = new RunFacts
        {
            Mode = record.Mode, RegionId = record.RegionId ?? 0, Result = replay.Result, Answers = replay.Answers.Count, WrongAnswers = replay.WrongAnswers, CorrectAnswers = replay.CorrectAnswers,
            LongestStreak = replay.LongestStreak, PerfectStages = replay.PerfectStages, HintsUsed = replay.HintsUsed,
        };
        record.CounterDeltas = new Dictionary<string, long>
        {
            [Counters.FixerProgramsCompleted] = replay.FixerProgramsCompleted,
            [Counters.BugsDrivenOut] = replay.BugsRemoved, [Counters.FastCorrectAnswers] = replay.FastCorrect, [Counters.FliesCaught] = replay.FliesCounted,
        };
        record.Result = replay.Result;
        record.PowerUpsUsed = replay.PowerUpsUsed;
        var flag = (string?)null;

        // the world: coins and chests on the path cannot be proved by the answers, so they are claims, cut to what the region has
        var claims = s.Claims ?? new Dictionary<string, int>();
        if (record.Mode == "story" && claims.TryGetValue("worldCoins", out var claimed) && claimed > 0)
        {
            var cap = Regions.Get(record.RegionId ?? 0).WorldCoinCap;
            record.CoinsEarned += Math.Min(claimed, cap);
            if (claimed > cap) flag = "claims_capped";
        }
        if (replay.FliesCapped) flag ??= "claims_capped";
        if (replay.Answers.Count >= 10 && replay.Answers.All(a => a.IsCorrect) && s.Answers!.Count(a => a.TimeMs < 1500) * 5 >= s.Answers!.Count * 4) flag ??= "fast_answers";
        if (await Store.CountVerifiedSinceAsync(player.Id, _clock.GetUtcNow().AddHours(-1)) >= 40) flag ??= "many_runs";
        record.Flag = flag;

        if (record.Result == "finished" && record.Mode is GameRules.TimeAttack or GameRules.CodeFixer) record.BoardScore = record.Score;
        if (record.Result == "finished" && record.Mode == "survival") record.BoardScore = Scoring.SurvivalBoardScore(replay.Answers.Count, record.Score);

        for (var i = 0; i < replay.Answers.Count; i++)
        {
            var o = replay.Answers[i];
            var given = s.Answers![i];
            record.Answers.Add(new AnswerRecord
            {
                Seq = o.Seq, QuestionDbId = resolved![i].QuestionDbId, ProgramDbId = resolved[i].ProgramDbId, GivenJson = RawJson(given.Given),
                IsCorrect = o.IsCorrect, TimeMs = given.TimeMs, UsedHint = given.UsedHint, PowerUp = given.PowerUp, BugAdded = o.BugAdded, Points = o.Points,
            });
        }

        var saved = await Store.SaveVerifiedAsync(record);
        switch (saved.Status)
        {
            case SaveStatus.PowerUpNotOwned: return await RejectAsync(player, record, "power_up_not_owned");
            case SaveStatus.DailyAlreadyPlayed: return await RejectAsync(player, record, "daily_already_played");
            case SaveStatus.DuelRefused: return await RejectAsync(player, record, saved.Reason ?? "duel_not_yours");
            case SaveStatus.AlreadyThere:
                // the same run was sent twice at the same moment: the other call wrote it
                return (await ToBodyAsync((await Store.FindAsync(s.Id))!), false);
        }

        var me = await _players.ReloadAsync(player.Id);
        var duelBody = record.DuelId is { } duelId ? await _duels.GetAsync(player, duelId) : null;   // the result of the Duel, if this run ended it
        return (new RunResultBody(s.Id, "verified", null, record.Score, record.XpEarned, saved.CoinsEarned, saved.LeveledUpTo, saved.NewRank, saved.BoardPosition,
            saved.NewAchievements.Select(a => (object)new NewAchievementBody(a.Code, a.Name, a.CoinReward)).ToList(), replay.Answers.Select(a => new AnswerResultBody(a.Seq, a.IsCorrect, a.Points, a.BugAdded)).ToList(), me, duelBody), true);
    }

    private static bool _isFinaleOrStoryOrSurvival(string mode) => mode is "story" or "survival";

    // ---------------------------------------------------------------------------------------------------------------- the steps
    private RunRecord Start(PlayerRow player, RunSubmission s) => new()
    {
        Id = s.Id, PlayerId = player.Id, Mode = s.Mode!, Language = s.Language!, RegionId = s.Mode is "story" or "practice" ? s.RegionId : null,
        Band = s.Mode == "time_attack" ? s.Band ?? 0 : 0, StartedAt = s.StartedAt!.Value.ToUniversalTime(), FinishedAt = s.FinishedAt?.ToUniversalTime(), Result = s.Result!,   // the game may send +07:00; the database keeps the exact moment
        DurationS = s.FinishedAt is null ? null : (int)Math.Round((s.FinishedAt.Value - s.StartedAt.Value).TotalSeconds), ClientVersion = s.ClientVersion!,
        ClaimsJson = s.Claims is { Count: > 0 } ? JsonSerializer.Serialize(s.Claims) : null,
    };

    private sealed record Resolved(int? QuestionDbId, int? ProgramDbId);

    private sealed class Checked
    {
        public string? Reason { get; init; }
        public int Seq { get; init; }
        public ReplayResult? Replay { get; init; }
        public List<Resolved>? Resolved { get; init; }
        public int? DailyId { get; init; }
        public DateOnly? DailyDate { get; init; }
        public Guid? ClassId { get; init; }
        public Guid? DuelId { get; init; }
        public int? DuelBand { get; init; }
        public static Checked Rejected(string reason, int seq, Guid? classId = null) => new() { Reason = reason, Seq = seq, ClassId = classId };
    }

    /// <summary>Steps 4 to 7: the content, the timeline, the replay and the rights. The result holds the reason of a rejection, or the replay.</summary>
    private async Task<Checked> CheckAsync(PlayerRow player, RunSubmission s)
    {
        var now = _clock.GetUtcNow();

        // the Daily Challenge: today's date, and exactly the questions of the challenge, once
        int? dailyId = null;
        DateOnly? dailyDate = null;
        if (s.Mode == "daily")
        {
            var today = BangkokTime.Today(_clock);
            if (!DateOnly.TryParseExact(s.DailyDate, "yyyy-MM-dd", out var asked) || asked != today) return Checked.Rejected("daily_date_mismatch", 0);
            var challenge = await new DailyStore(_gate.Require()).FindAsync(today, s.Language!);
            if (challenge is null) return Checked.Rejected("set_mismatch", 0);
            var sourceIds = (await _bank.GetAsync()).SourceIdOf;
            var allowed = challenge.QuestionIds.Select(id => sourceIds[id]).ToHashSet();
            var bad = s.Answers!.FirstOrDefault(a => a.QuestionId is null || !allowed.Contains(a.QuestionId.Value));
            if (bad is not null) return Checked.Rejected("set_mismatch", bad.Seq);
            if (await new DailyStore(_gate.Require()).ScoreOfAsync(challenge.Id, player.Id) is not null) return Checked.Rejected("daily_already_played", 0);
            dailyId = challenge.Id;
            dailyDate = today;
        }

        // a Duel or a class: who may play it, and exactly the questions of its fixed set
        Guid? classId = null, duelId = null;
        int? duelBand = null, expected = null;
        if (s.Mode == GameRules.Duel)
        {
            var duel = s.DuelId is null ? null : await new DuelStore(_gate.Require()).FindAsync(s.DuelId.Value);
            if (duel is null) return Checked.Rejected("duel_not_yours", 0);
            var reason = DuelResolver.Check(player.Id, new DuelLock
            {
                Id = duel.Id, ChallengerId = duel.ChallengerId, OpponentId = duel.OpponentId, IsGhost = duel.IsGhost, Status = duel.Status, PastEnd = duel.ExpiresAt <= now,
                ChallengerRunId = duel.ChallengerRunId, OpponentRunId = duel.OpponentRunId,
            });
            if (reason is not null) return Checked.Rejected(reason, 0);
            if (duel.Language != s.Language) return Checked.Rejected("set_mismatch", 0);
            if (await FixedSetMismatchAsync(s, duel.QuestionIds) is { } bad) return Checked.Rejected("set_mismatch", bad);
            duelId = duel.Id; duelBand = duel.Band; expected = duel.QuestionIds.Length;
        }
        else if (s.Mode == GameRules.Class)
        {
            var found = s.ClassId is null ? null : await new ClassStore(_gate.Require()).FindAsync(s.ClassId.Value, player.Id);
            if (found is null || !found.IsMember) return Checked.Rejected("class_not_member", 0);
            if (found.Closed) return Checked.Rejected("class_closed", 0, found.Id);
            if (found.Language != s.Language) return Checked.Rejected("set_mismatch", 0, found.Id);
            if (await FixedSetMismatchAsync(s, found.QuestionIds) is { } bad) return Checked.Rejected("set_mismatch", bad, found.Id);
            classId = found.Id; expected = found.QuestionIds.Length;
        }

        // the modes that are open to this player (a Duel is open to the player who was challenged: the challenger needed chapter 4 to make it)
        if (s.Mode != GameRules.Duel)
        {
            var won = await new PlayerRepository(_gate.Require()).WonStoryRegionsAsync(player.Id);
            if (!Progression.UnlockedModes(won, _game.Value.UnlockAll).Contains(s.Mode!)) return Checked.Rejected("mode_locked", 0);
        }

        if (s.StartedAt!.Value > now.AddMinutes(5) || s.StartedAt.Value < now.AddDays(-90)) return Checked.Rejected("timeline_impossible", 0);

        var bank = await _bank.GetAsync();
        var input = new ReplayInput
        {
            Mode = s.Mode!, RegionId = s.RegionId ?? 0, Band = s.Band ?? 0, ClaimedResult = s.Result!, ClaimedBugs = s.BugsAtEnd,
            DurationMs = s.FinishedAt is null ? (long)s.Answers!.Sum(a => (long)a.TimeMs) : (long)(s.FinishedAt.Value - s.StartedAt.Value).TotalMilliseconds,
            ClaimedFlies = s.Claims is not null && s.Claims.TryGetValue("flies", out var flies) ? flies : 0,
            PoolSize = bank.SurvivalPool.GetValueOrDefault(s.Language!, int.MaxValue),
            ExpectedQuestions = expected ?? 0,
        };
        var resolved = new List<Resolved>();
        var usedVersions = 0;
        foreach (var a in s.Answers!)
        {
            var answer = new ReplayAnswer { Seq = a.Seq, TimeMs = a.TimeMs, UsedHint = a.UsedHint, PowerUp = a.PowerUp };
            if ((s.Mode == GameRules.CodeFixer) != (a.ProgramKind == "fixer")) return Checked.Rejected(RejectReasons.BadAnswer, a.Seq);
            if (a.ProgramKind == "scorpion")
            {
                if (s.Mode != GameRules.Story || s.RegionId != 6) return Checked.Rejected(RejectReasons.BadAnswer, a.Seq);
                answer.ProgramTimedOut = a.Given.ValueKind == JsonValueKind.Null;
            }
            ParseGiven(a.Given, answer);
            if (a.QuestionId is { } qid)
            {
                if (!bank.Questions.TryGetValue((s.Language!, qid), out var q)) return Checked.Rejected("unknown_question", a.Seq);
                answer.Question = q.Facts;
                usedVersions = Math.Max(usedVersions, q.ContentVersion);
                resolved.Add(new Resolved(q.DbId, null));
            }
            else
            {
                if (!bank.Programs.TryGetValue((s.Language!, a.ProgramKind!, a.ProgramTitle!), out var p)) return Checked.Rejected("unknown_program", a.Seq);
                answer.Program = p.Facts;
                usedVersions = Math.Max(usedVersions, p.ContentVersion);
                resolved.Add(new Resolved(null, p.DbId));
            }
            input.Answers.Add(answer);
        }

        var replay = RunReplay.Run(input);
        if (!replay.Accepted)
        {
            // a question that was corrected after the game loaded its files can give another result: the game must load the new release
            if (replay.RejectReason == RejectReasons.ReplayMismatch && s.ContentVersion is { } v && v < usedVersions) return Checked.Rejected("content_outdated", replay.RejectSeq);
            return Checked.Rejected(replay.RejectReason!, replay.RejectSeq);
        }

        // the power-ups that were used must be in the inventory of the player
        if (replay.PowerUpsUsed.Count > 0)
        {
            var owned = await Profile.InventoryCountsAsync(player.Id);
            foreach (var (code, count) in replay.PowerUpsUsed)
                if (owned.GetValueOrDefault(code) < count) return Checked.Rejected("power_up_not_owned", 0);
        }
        return new Checked { Replay = replay, Resolved = resolved, DailyId = dailyId, DailyDate = dailyDate, ClassId = classId, DuelId = duelId, DuelBand = duelBand };
    }

    /// <summary>
    /// A Duel or a class run must answer exactly the questions of the fixed set, each once. Returns null if it does, otherwise the number of the first answer that is not
    /// in the set (or the number after the last answer, when some questions are missing or repeated).
    /// </summary>
    private async Task<int?> FixedSetMismatchAsync(RunSubmission s, int[] questionDbIds)
    {
        var sourceIds = (await _bank.GetAsync()).SourceIdOf;
        var allowed = questionDbIds.Select(id => sourceIds[id]).ToHashSet();
        var bad = s.Answers!.FirstOrDefault(a => a.QuestionId is null || !allowed.Contains(a.QuestionId.Value));
        if (bad is not null) return bad.Seq;
        var distinct = s.Answers!.Select(a => a.QuestionId!.Value).Distinct().Count();
        return distinct == allowed.Count && s.Answers!.Count == allowed.Count ? null : s.Answers!.Count + 1;
    }

    private async Task<(RunResultBody, bool)> RejectAsync(PlayerRow player, RunRecord record, string reason)
    {
        record.Verified = false;
        record.RejectReason = reason;
        record.Score = 0; record.XpEarned = 0; record.CoinsEarned = 0; record.BugsAtEnd = null;
        var saved = await Store.SaveRejectedAsync(record);
        if (saved.Status == SaveStatus.AlreadyThere) return (await ToBodyAsync((await Store.FindAsync(record.Id))!), false);
        return (new RunResultBody(record.Id, "rejected", reason, 0, 0, 0, null, null, null, Array.Empty<object>(), Array.Empty<AnswerResultBody>(), await _players.ReloadAsync(player.Id), null), true);
    }

    /// <summary>The answer of a run that is already known (the same body sent again, or GET /runs/{id}). The things that happened once are not repeated.</summary>
    public async Task<RunResultBody> ToBodyAsync(StoredRun run)
    {
        var me = await _players.ReloadAsync(run.PlayerId);
        return new RunResultBody(run.Id, run.Verified ? "verified" : "rejected", run.RejectReason, run.Score, run.XpEarned, run.CoinsEarned, null, null, null,
            Array.Empty<object>(), run.Answers.Select(a => new AnswerResultBody(a.Seq, a.IsCorrect, a.Points, a.BugAdded)).ToList(), me, null);
    }

    public async Task<RunResultBody> GetAsync(PlayerRow player, Guid id)
    {
        var run = await Store.FindAsync(id);
        if (run is null || run.PlayerId != player.Id) throw ApiException.NotFound("No run of yours has this id.");   // somebody else's run is not shown to exist
        return await ToBodyAsync(run);
    }

    // ---------------------------------------------------------------------------------------------------------------- the shape (step 3)
    private static void Validate(RunSubmission s)
    {
        var f = new Dictionary<string, string>();
        if (s.Id == Guid.Empty) f["id"] = "This field is required.";
        if (s.Mode is null || !Modes.Contains(s.Mode)) f["mode"] = "Use one of: " + string.Join(", ", Modes) + ".";
        if (s.Language is null || !ContentCatalog.LanguageCodes.Contains(s.Language)) f["language"] = "This language is not known.";
        if (s.StartedAt is null) f["startedAt"] = "This field is required.";
        if (s.StartedAt is not null && s.FinishedAt is not null && s.FinishedAt < s.StartedAt) f["finishedAt"] = "The run cannot end before it starts.";
        if (s.Result is null || !Results.Contains(s.Result)) f["result"] = "Use won, lost, finished or abandoned.";
        if (string.IsNullOrWhiteSpace(s.ClientVersion) || s.ClientVersion.Length > 20) f["clientVersion"] = "Give the version of the game (up to 20 characters).";
        if (s.RegionId is < 0 or > 7) f["regionId"] = "Use 0 to 7.";
        if (s.Band is < 0 or > 3) f["band"] = "Use 0 to 3.";
        if (s.Claims is not null && s.Claims.Values.Any(v => v is < 0 or > 100_000)) f["claims"] = "A claim must be between 0 and 100000.";
        if (s.Answers is null) f["answers"] = "This field is required.";
        else if (s.Answers.Count > MaxAnswersInBody) f["answers"] = "At most " + MaxAnswersInBody + " answers.";
        else
            for (var i = 0; i < s.Answers.Count; i++)
            {
                var a = s.Answers[i];
                if (a is null) { f[$"answers[{i}]"] = "An answer is required."; break; }
                var isQuestion = a.QuestionId is not null && a.ProgramKind is null && a.ProgramTitle is null;
                var isProgram = a.QuestionId is null && (a.ProgramKind is "final" or "fixer" or "scorpion") && !string.IsNullOrWhiteSpace(a.ProgramTitle);
                if (!isQuestion && !isProgram) { f[$"answers[{i}]"] = "Give a questionId alone, or a programTitle with programKind final, fixer or scorpion."; break; }
                if (a.TimeMs is < 0 or > 3_600_000) { f[$"answers[{i}].timeMs"] = "Use 0 to 3600000."; break; }
                if (a.Given.ValueKind == JsonValueKind.Undefined) { f[$"answers[{i}].given"] = "This field is required (null when the time ran out)."; break; }
            }
        if (f.Count == 0 && s.Mode is "story" or "practice" && s.RegionId is null) f["regionId"] = "The region is required for this mode.";
        if (f.Count == 0 && s.Mode == "daily" && s.DailyDate is null) f["dailyDate"] = "The date of the challenge is required for the Daily Challenge.";
        if (f.Count == 0 && s.Mode == "time_attack" && s.Band is null or 0) f["band"] = "The band (1 to 3) is required for Time Attack.";
        if (f.Count == 0 && s.Mode == "duel" && s.DuelId is null) f["duelId"] = "The Duel is required for a Duel.";
        if (f.Count == 0 && s.Mode == "class" && s.ClassId is null) f["classId"] = "The class is required for Class Mode.";
        if (f.Count == 0 && s.Mode == "duel" && s.DuelId is null) f["duelId"] = "The Duel is required for a Duel.";
        if (f.Count == 0 && s.Mode == "class" && s.ClassId is null) f["classId"] = "The class is required for Class Mode.";
        if (f.Count > 0) throw ApiException.Validation("The request was refused.", f);

        // the modes whose rules are checked so far (the others come with the steps S5 and S6, and with the content that they need)
        if (!GameRules.SupportedModes.Contains(s.Mode!))
            throw new ApiException(new(422, "mode_not_supported", "The server does not check runs of this mode yet.", s.Mode));
    }

    private static void ParseGiven(JsonElement given, ReplayAnswer answer)
    {
        switch (given.ValueKind)
        {
            case JsonValueKind.Number when given.TryGetInt32(out var index): answer.GivenIndex = index; break;
            case JsonValueKind.Null: answer.GivenIndex = -1; answer.GivenOrder = null; break;
            case JsonValueKind.Array:
                answer.GivenOrder = given.EnumerateArray().Select(x => x.ValueKind == JsonValueKind.Number && x.TryGetInt32(out var n) ? n : -99).ToArray();
                break;
            case JsonValueKind.Object:
                answer.ProgramLine = given.TryGetProperty("line", out var l) && l.ValueKind == JsonValueKind.Number && l.TryGetInt32(out var line) ? line : 0;
                if (given.TryGetProperty("fix", out var x))
                    answer.ProgramFix = x.ValueKind == JsonValueKind.Number && x.TryGetInt32(out var fix) && fix >= 0 ? fix : int.MinValue;
                break;
            default: answer.GivenIndex = int.MinValue; break;   // not a usable answer: the replay refuses it as bad_answer
        }
    }

    private static string RawJson(JsonElement e) => e.ValueKind == JsonValueKind.Undefined ? "null" : e.GetRawText();
}
