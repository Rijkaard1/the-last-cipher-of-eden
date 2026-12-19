using Dapper;
using Eden.Core;
using Npgsql;

namespace Eden.Server.Data.Runs;

public sealed class AnswerRecord
{
    public int Seq { get; set; }
    public int? QuestionDbId { get; set; }
    public int? ProgramDbId { get; set; }
    public string GivenJson { get; set; } = "null";
    public bool IsCorrect { get; set; }
    public int TimeMs { get; set; }
    public bool UsedHint { get; set; }
    public string? PowerUp { get; set; }
    public bool BugAdded { get; set; }
    public int Points { get; set; }
}

/// <summary>Everything that is written for one run.</summary>
public sealed class RunRecord
{
    public Guid Id { get; set; }
    public Guid PlayerId { get; set; }
    public string Mode { get; set; } = "";
    public string Language { get; set; } = "";
    public int? RegionId { get; set; }
    public int Band { get; set; }
    public DateTimeOffset StartedAt { get; set; }
    public DateTimeOffset? FinishedAt { get; set; }
    public string Result { get; set; } = "";
    public int Score { get; set; }
    public int XpEarned { get; set; }
    public int CoinsEarned { get; set; }
    public int? BugsAtEnd { get; set; }
    public int? DurationS { get; set; }
    public string ClientVersion { get; set; } = "";
    public bool Verified { get; set; }
    public string? RejectReason { get; set; }
    public string? ClaimsJson { get; set; }
    public string? Flag { get; set; }
    public List<AnswerRecord> Answers { get; set; } = new();
    /// <summary>The power-ups used (and taken from the inventory), by code.</summary>
    public Dictionary<string, int> PowerUpsUsed { get; set; } = new();
    /// <summary>The score of the leaderboard if this run is a ranked, finished run; otherwise null.</summary>
    public int? BoardScore { get; set; }
    /// <summary>The Daily Challenge that this run answers (mode daily), and its date (a Bangkok date).</summary>
    public int? DailyChallengeId { get; set; }
    public DateOnly? DailyDate { get; set; }
    /// <summary>What the run adds to the counters of the player (bugs driven out, fast answers, flies); the coins earned are added by the store.</summary>
    public Dictionary<string, long> CounterDeltas { get; set; } = new();
    /// <summary>The class that this run answers (mode class), if it exists.</summary>
    public Guid? ClassId { get; set; }
    /// <summary>The Duel that this run answers (mode duel).</summary>
    public Guid? DuelId { get; set; }
    /// <summary>What the achievements need to know about this run.</summary>
    public Eden.Core.RunFacts? Facts { get; set; }
}

public sealed class StoredAnswer
{
    public int Seq { get; set; }
    public bool IsCorrect { get; set; }
    public int Points { get; set; }
    public bool BugAdded { get; set; }
}

public sealed class StoredRun
{
    public Guid Id { get; set; }
    public Guid PlayerId { get; set; }
    public bool Verified { get; set; }
    public string? RejectReason { get; set; }
    public int Score { get; set; }
    public int XpEarned { get; set; }
    public int CoinsEarned { get; set; }
    public List<StoredAnswer> Answers { get; set; } = new();
}

public enum SaveStatus { Saved, PowerUpNotOwned, AlreadyThere, DailyAlreadyPlayed, DuelRefused }

public sealed class SaveOutcome
{
    public SaveStatus Status { get; set; }
    public int? LeveledUpTo { get; set; }
    public string? NewRank { get; set; }
    public int? BoardPosition { get; set; }
    /// <summary>The coins of the run, with the coins of the Daily Challenge that the store added.</summary>
    public int CoinsEarned { get; set; }
    /// <summary>For SaveStatus.DuelRefused: why (duel_not_yours, duel_expired, duel_already_played).</summary>
    public string? Reason { get; set; }
    public List<NewAchievement> NewAchievements { get; set; } = new();
}

public sealed class RunSummaryRow
{
    public Guid Id { get; set; }
    public string Mode { get; set; } = "";
    public string Language { get; set; } = "";
    public string Result { get; set; } = "";
    public int Score { get; set; }
    public DateTimeOffset FinishedAt { get; set; }
    public DateTimeOffset StartedAt { get; set; }
    public bool Verified { get; set; }
}

/// <summary>Writes a run. The checked run is written in ONE transaction, with the player's row locked, so two runs of one player are never applied at the same moment.</summary>
public sealed class RunStore(NpgsqlDataSource dataSource)
{
    static RunStore() => DapperSetup.Init();

    private const string InsertRun = """
        INSERT INTO runs (id, player_id, mode_id, language_id, region_id, band, daily_id, class_id, started_at, finished_at, result, score, xp_earned, coins_earned,
                          bugs_at_end, duration_s, client_version, verified, reject_reason, claims, flag)
        VALUES (@Id, @PlayerId, (SELECT id FROM modes WHERE code = @Mode), (SELECT id FROM languages WHERE code = @Language), @RegionId, @Band, @DailyChallengeId, @ClassId,
                @StartedAt, @FinishedAt, @Result::run_result, @Score, @XpEarned, @CoinsEarned, @BugsAtEnd, @DurationS, @ClientVersion,
                @Verified, @RejectReason, @ClaimsJson::jsonb, @Flag)
        """;

    public async Task<StoredRun?> FindAsync(Guid id)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        var run = await conn.QuerySingleOrDefaultAsync<StoredRun>(
            "SELECT id, player_id, verified, reject_reason, score, xp_earned, coins_earned FROM runs WHERE id = @id", new { id });
        if (run is null) return null;
        run.Answers = (await conn.QueryAsync<StoredAnswer>(
            "SELECT seq, is_correct, points, bug_added FROM run_answers WHERE run_id = @id ORDER BY seq", new { id })).ToList();
        return run;
    }

    /// <summary>A rejected run is kept (for the review of the administrator) with its reason. It changes nothing else: no XP, no coins, no statistics, no board.</summary>
    public async Task<SaveOutcome> SaveRejectedAsync(RunRecord r)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        try { await conn.ExecuteAsync(InsertRun, r); }
        catch (PostgresException e) when (e.SqlState == PostgresErrorCodes.UniqueViolation) { return new SaveOutcome { Status = SaveStatus.AlreadyThere }; }
        return new SaveOutcome { Status = SaveStatus.Saved };
    }

    public async Task<SaveOutcome> SaveVerifiedAsync(RunRecord r)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        await using var tx = await conn.BeginTransactionAsync();

        // a Duel run: the Duel and both players are locked first (always in the same order), and the rules about who may play are checked again
        DuelLock? duel = null;
        if (r.DuelId is { } duelId)
        {
            duel = await DuelResolver.LockAsync(conn, tx, duelId, r.PlayerId);
            var refused = duel is null ? "duel_not_yours" : DuelResolver.Check(r.PlayerId, duel);
            if (refused is not null) { await tx.RollbackAsync(); return new SaveOutcome { Status = SaveStatus.DuelRefused, Reason = refused }; }
        }

        var player = await conn.QuerySingleAsync<(int Level, int Xp, int Coins, int RankId, int DailyStreak, DateOnly? LastDailyOn)>(
            "SELECT level, xp, coins, rank_id AS RankId, daily_streak AS DailyStreak, last_daily_on AS LastDailyOn FROM players WHERE id = @id FOR UPDATE", new { id = r.PlayerId }, tx);

        // the Daily Challenge: the streak of days in a row (Bangkok dates) and the coins of the day
        var streak = player.DailyStreak;
        if (r.DailyDate is { } day)
        {
            streak = player.LastDailyOn == day.AddDays(-1) ? player.DailyStreak + 1 : player.LastDailyOn == day ? player.DailyStreak : 1;
            r.CoinsEarned += Eden.Core.Scoring.DailyCoins(streak);
        }

        // power-ups come out of the inventory; if the player no longer has them (another run was faster), nothing is written
        foreach (var (code, count) in r.PowerUpsUsed)
        {
            var taken = await conn.ExecuteAsync("""
                UPDATE inventory SET quantity = quantity - @count
                WHERE player_id = @playerId AND item_id = (SELECT id FROM items WHERE code = @code) AND quantity >= @count
                """, new { playerId = r.PlayerId, code, count }, tx);
            if (taken == 0) { await tx.RollbackAsync(); return new SaveOutcome { Status = SaveStatus.PowerUpNotOwned }; }
        }

        try { await conn.ExecuteAsync(InsertRun, r, tx); }
        catch (PostgresException e) when (e.SqlState == PostgresErrorCodes.UniqueViolation) { await tx.RollbackAsync(); return new SaveOutcome { Status = SaveStatus.AlreadyThere }; }

        if (r.DailyChallengeId is { } dailyId)
        {
            // one attempt for each player, challenge and language (the table refuses a second one)
            try
            {
                await conn.ExecuteAsync("INSERT INTO daily_results (daily_id, player_id, run_id, score, total_time_ms) VALUES (@dailyId, @playerId, @runId, @score, @totalTimeMs)",
                    new { dailyId, playerId = r.PlayerId, runId = r.Id, score = r.Score, totalTimeMs = r.Answers.Sum(a => a.TimeMs) }, tx);
            }
            catch (PostgresException e) when (e.SqlState == PostgresErrorCodes.UniqueViolation) { await tx.RollbackAsync(); return new SaveOutcome { Status = SaveStatus.DailyAlreadyPlayed }; }
        }

        if (r.Answers.Count > 0)
            await conn.ExecuteAsync("""
                INSERT INTO run_answers (run_id, seq, question_id, program_id, given, is_correct, time_ms, used_hint, power_up_id, bug_added, points)
                VALUES (@RunId, @Seq, @QuestionDbId, @ProgramDbId, @GivenJson::jsonb, @IsCorrect, @TimeMs, @UsedHint,
                        (SELECT id FROM items WHERE code = @PowerUp), @BugAdded, @Points)
                """, r.Answers.Select(a => new
                {
                    RunId = r.Id, a.Seq, a.QuestionDbId, a.ProgramDbId, a.GivenJson, a.IsCorrect, a.TimeMs, a.UsedHint, a.PowerUp, a.BugAdded, a.Points,
                }), tx);

        // Q1 of queries.sql: the answers go into the statistics of the topics
        await conn.ExecuteAsync("""
            INSERT INTO topic_stats (player_id, language_id, topic_id, answered, correct, total_time_ms)
            SELECT r.player_id, r.language_id, q.topic_id, count(*), sum(CASE WHEN ra.is_correct THEN 1 ELSE 0 END), sum(ra.time_ms)
            FROM runs r JOIN run_answers ra ON ra.run_id = r.id JOIN questions q ON q.id = ra.question_id
            WHERE r.id = @id GROUP BY r.player_id, r.language_id, q.topic_id
            ON CONFLICT (player_id, language_id, topic_id) DO UPDATE
            SET answered = topic_stats.answered + EXCLUDED.answered, correct = topic_stats.correct + EXCLUDED.correct,
                total_time_ms = topic_stats.total_time_ms + EXCLUDED.total_time_ms
            """, new { id = r.Id }, tx);

        // Q2: only the best score of the player stays in a board
        int? position = null;
        if (r.BoardScore is { } boardScore)
        {
            var key = new { playerId = r.PlayerId, mode = r.Mode, language = r.Language, band = r.Band, score = boardScore, runId = r.Id, achievedAt = r.FinishedAt ?? r.StartedAt };
            await conn.ExecuteAsync("""
                INSERT INTO leaderboard_best (mode_id, language_id, band, player_id, score, run_id, achieved_at)
                VALUES ((SELECT id FROM modes WHERE code = @mode), (SELECT id FROM languages WHERE code = @language), @band, @playerId, @score, @runId, @achievedAt)
                ON CONFLICT (mode_id, language_id, band, player_id) DO UPDATE
                SET score = EXCLUDED.score, run_id = EXCLUDED.run_id, achieved_at = EXCLUDED.achieved_at
                WHERE EXCLUDED.score > leaderboard_best.score
                """, key, tx);
            position = await conn.ExecuteScalarAsync<int>("""
                SELECT count(*)::int + 1 FROM leaderboard_best b
                WHERE b.mode_id = (SELECT id FROM modes WHERE code = @mode) AND b.language_id = (SELECT id FROM languages WHERE code = @language) AND b.band = @band
                  AND b.score > (SELECT score FROM leaderboard_best WHERE mode_id = b.mode_id AND language_id = b.language_id AND band = b.band AND player_id = @playerId)
                """, key, tx);
        }

        // a Duel: link the run, and decide the Duel when both sides have played (the winner, the Elo step, the coins of a win)
        var duelEffect = duel is null ? null : await DuelResolver.ApplyAsync(conn, tx, duel, r);
        if (duelEffect is not null) r.CoinsEarned += duelEffect.Coins;

        // the player: XP (inside the level), level, coins and rank
        Progression.AddXp(player.Level, player.Xp, r.XpEarned, out var level, out var xp);
        var rank = Progression.RankAfter(player.RankId, r.Mode, r.RegionId ?? 0, r.Result);
        await conn.ExecuteAsync("""
            UPDATE players SET level = @level, xp = @xp, coins = coins + @coins, rank_id = @rank, updated_at = now(),
                               daily_streak = @streak, last_daily_on = coalesce(@day::date, last_daily_on)
            WHERE id = @id
            """, new { id = r.PlayerId, level, xp, coins = r.CoinsEarned, rank, streak, day = r.DailyDate }, tx);
        var rankName = rank > player.RankId ? await conn.ExecuteScalarAsync<string>("SELECT name FROM ranks WHERE id = @rank", new { rank }, tx) : null;

        // the counters of the player, and the achievements that this run has earned (their coins are added to the player)
        var deltas = new Dictionary<string, long>(r.CounterDeltas) { [Eden.Core.Counters.CoinsEarned] = r.CoinsEarned };
        if (duelEffect is not null) foreach (var (counter, value) in duelEffect.Counters) deltas[counter] = value;
        await AchievementStore.AddCountersAsync(conn, tx, r.PlayerId, deltas);
        var granted = await AchievementStore.GrantAsync(conn, tx, r.PlayerId, r.Facts);

        await tx.CommitAsync();
        return new SaveOutcome
        {
            Status = SaveStatus.Saved, LeveledUpTo = level > player.Level ? level : null, NewRank = rankName, BoardPosition = position,
            CoinsEarned = r.CoinsEarned, NewAchievements = granted,
        };
    }

    /// <summary>For the soft flag many_runs.</summary>
    public async Task<int> CountVerifiedSinceAsync(Guid playerId, DateTimeOffset since)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        return await conn.ExecuteScalarAsync<int>("SELECT count(*)::int FROM runs WHERE player_id = @playerId AND verified AND created_at >= @since", new { playerId, since });
    }

    /// <summary>The runs of a player, newest first, 20 for each page. The cursor is the start time and the id of the last run of the page before.</summary>
    public async Task<List<RunSummaryRow>> HistoryAsync(Guid playerId, DateTimeOffset? beforeStarted, Guid? beforeId, int take)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        const string select = """
            SELECT r.id, m.code AS mode, l.code AS language, r.result::text AS result, r.score,
                   coalesce(r.finished_at, r.started_at) AS finished_at, r.started_at, r.verified
            FROM runs r JOIN modes m ON m.id = r.mode_id JOIN languages l ON l.id = r.language_id
            WHERE r.player_id = @playerId
            """;
        var rows = beforeStarted is null
            ? await conn.QueryAsync<RunSummaryRow>(select + " ORDER BY r.started_at DESC, r.id DESC LIMIT @take", new { playerId, take })
            : await conn.QueryAsync<RunSummaryRow>(select + " AND (r.started_at, r.id) < (@beforeStarted, @beforeId) ORDER BY r.started_at DESC, r.id DESC LIMIT @take",
                new { playerId, beforeStarted, beforeId, take });
        return rows.ToList();
    }
}
