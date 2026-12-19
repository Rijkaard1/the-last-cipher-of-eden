using Dapper;
using Npgsql;

namespace Eden.Server.Data.Runs;

public sealed class DailyRow
{
    public int Id { get; set; }
    public DateOnly ChallengeDate { get; set; }
    public long Seed { get; set; }
    /// <summary>The 10 questions, as ids of the table questions.</summary>
    public int[] QuestionIds { get; set; } = Array.Empty<int>();
}

public sealed class DailyBoardRow
{
    public int Position { get; set; }
    public string Name { get; set; } = "";
    public int Level { get; set; }
    public int Score { get; set; }
    public int TotalTimeMs { get; set; }
    public Guid PlayerId { get; set; }
}

/// <summary>
/// The Daily Challenge. Nothing runs at midnight: the challenge of a day and a language is made by the first call that asks for it
/// (<c>INSERT ... ON CONFLICT DO NOTHING</c>, then read, so two players calling at the same moment get the same set).
/// </summary>
public sealed class DailyStore(NpgsqlDataSource dataSource)
{
    static DailyStore() => DapperSetup.Init();

    private const string Select = """
        SELECT d.id, d.challenge_date, d.seed, d.question_ids FROM daily_challenges d
        WHERE d.challenge_date = @date AND d.language_id = (SELECT id FROM languages WHERE code = @language)
        """;

    public async Task<DailyRow?> FindAsync(DateOnly date, string language)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        return await conn.QuerySingleOrDefaultAsync<DailyRow>(Select, new { date, language });
    }

    /// <summary>The challenge of the day; if it does not exist yet it is made now with the questions that <paramref name="draw"/> gives.</summary>
    public async Task<DailyRow?> GetOrCreateAsync(DateOnly date, string language, long seed, int[] questionIds)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        await conn.ExecuteAsync("""
            INSERT INTO daily_challenges (challenge_date, language_id, seed, question_ids)
            SELECT @date, l.id, @seed, @questionIds FROM languages l WHERE l.code = @language
            ON CONFLICT (challenge_date, language_id) DO NOTHING
            """, new { date, language, seed, questionIds });
        return await conn.QuerySingleOrDefaultAsync<DailyRow>(Select, new { date, language });
    }

    /// <summary>The score of the player in this challenge, or null if the player has not played it.</summary>
    public async Task<int?> ScoreOfAsync(int dailyId, Guid playerId)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        return await conn.ExecuteScalarAsync<int?>("SELECT score FROM daily_results WHERE daily_id = @dailyId AND player_id = @playerId", new { dailyId, playerId });
    }

    /// <summary>Q8 of queries.sql: points, then total time. The top 50, or only the row of the player with the position.</summary>
    public async Task<List<DailyBoardRow>> BoardAsync(int dailyId, Guid me, bool onlyMe)
    {
        var filter = onlyMe ? "player_id = @me" : "position <= " + BoardStore.Top;
        await using var conn = await dataSource.OpenConnectionAsync();
        return (await conn.QueryAsync<DailyBoardRow>($"""
            WITH ranked AS (
                SELECT p.id AS player_id, p.name, p.level, r.score, r.total_time_ms,
                       (row_number() OVER (ORDER BY r.score DESC, r.total_time_ms, r.completed_at, p.id))::int AS position
                FROM daily_results r JOIN players p ON p.id = r.player_id
                WHERE r.daily_id = @dailyId AND p.banned_at IS NULL
            )
            SELECT * FROM ranked WHERE {filter} ORDER BY position
            """, new { dailyId, me })).ToList();
    }
}
