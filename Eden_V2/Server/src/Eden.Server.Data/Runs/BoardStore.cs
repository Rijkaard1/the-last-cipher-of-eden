using Dapper;
using Npgsql;

namespace Eden.Server.Data.Runs;

public sealed class BoardRow
{
    public Guid PlayerId { get; set; }
    public string Name { get; set; } = "";
    public int Level { get; set; }
    public int Score { get; set; }
    public int Position { get; set; }
}

public enum BoardScope { All, Today, Week, Friends }

/// <summary>
/// The leaderboards (queries Q3, Q4 and Q5 of queries.sql, with a position that is a row number: players with the same score are in the order in which they
/// reached it). A banned player is not shown. All times of the periods are Bangkok times: the day and the week begin at 00:00 in Bangkok.
/// </summary>
public sealed class BoardStore(NpgsqlDataSource dataSource)
{
    public const int Top = 50;

    static BoardStore() => DapperSetup.Init();

    private const string Players = """
        FROM leaderboard_best b JOIN players p ON p.id = b.player_id
        WHERE b.mode_id = (SELECT id FROM modes WHERE code = @mode) AND b.language_id = (SELECT id FROM languages WHERE code = @language) AND b.band = @band
          AND p.banned_at IS NULL
        """;

    /// <summary>
    /// The top 50 of a board (<paramref name="onlyMe"/> false), or only the row of the player, with the position that the player has (true).
    /// <paramref name="from"/> is the start of the period for Today and Week (00:00 in Bangkok).
    /// </summary>
    public async Task<List<BoardRow>> RowsAsync(string mode, string language, int band, BoardScope scope, Guid me, DateTimeOffset? from, bool onlyMe)
    {
        var filter = onlyMe ? "player_id = @me" : "position <= " + Top;
        string sql;
        if (scope is BoardScope.Today or BoardScope.Week)
        {
            sql = $"""
                WITH per_run AS (
                    SELECT r.player_id, coalesce(r.finished_at, r.started_at) AS at,
                           CASE WHEN m.code = 'survival' THEN ((SELECT count(*) FROM run_answers ra WHERE ra.run_id = r.id) * 1000000 + least(r.score, 999999))::int ELSE r.score END AS score
                    FROM runs r JOIN modes m ON m.id = r.mode_id
                    WHERE m.code = @mode AND r.language_id = (SELECT id FROM languages WHERE code = @language) AND r.band = @band
                      AND r.verified AND r.result = 'finished' AND coalesce(r.finished_at, r.started_at) >= @from
                ), best AS (
                    SELECT DISTINCT ON (player_id) player_id, score, at FROM per_run ORDER BY player_id, score DESC, at
                ), ranked AS (
                    SELECT p.id AS player_id, p.name, p.level, b.score, (row_number() OVER (ORDER BY b.score DESC, b.at, p.id))::int AS position
                    FROM best b JOIN players p ON p.id = b.player_id WHERE p.banned_at IS NULL
                )
                SELECT * FROM ranked WHERE {filter} ORDER BY position
                """;
        }
        else
        {
            // the friends of a player: the accepted links, and the player
            var friends = scope == BoardScope.Friends
                ? " AND (p.id = @me OR p.id IN (SELECT friend_id FROM friend_links WHERE player_id = @me AND status = 'accepted'))"
                : "";
            sql = $"""
                WITH ranked AS (
                    SELECT p.id AS player_id, p.name, p.level, b.score, (row_number() OVER (ORDER BY b.score DESC, b.achieved_at, p.id))::int AS position
                    {Players}{friends}
                )
                SELECT * FROM ranked WHERE {filter} ORDER BY position
                """;
        }
        await using var conn = await dataSource.OpenConnectionAsync();
        return (await conn.QueryAsync<BoardRow>(sql, new { mode, language, band, me, from = from?.ToUniversalTime() })).ToList();   // the database takes a time with offset 0
    }
}
