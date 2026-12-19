using Dapper;
using Npgsql;

namespace Eden.Server.Data.Social;

public sealed class DuelRow
{
    public Guid Id { get; set; }
    public Guid ChallengerId { get; set; }
    public string ChallengerName { get; set; } = "";
    public Guid? OpponentId { get; set; }
    public string? OpponentName { get; set; }
    public bool IsGhost { get; set; }
    public string Language { get; set; } = "";
    public int Band { get; set; }
    public long Seed { get; set; }
    public string Status { get; set; } = "";
    public DateTimeOffset CreatedAt { get; set; }
    public DateTimeOffset ExpiresAt { get; set; }
    /// <summary>The 10 questions, as ids of the table questions.</summary>
    public int[] QuestionIds { get; set; } = Array.Empty<int>();
    public Guid? ChallengerRunId { get; set; }
    public Guid? OpponentRunId { get; set; }
    public Guid? WinnerId { get; set; }
    public string? WinnerName { get; set; }
    public int? RatingChange { get; set; }
    public DateTimeOffset? FinishedAt { get; set; }
    public bool RewardGiven { get; set; }
    public int? GhostScore { get; set; }
    public int? GhostTimeMs { get; set; }
    public int? ChallengerScore { get; set; }
    public int? ChallengerTimeMs { get; set; }
    public int? OpponentScore { get; set; }
    public int? OpponentTimeMs { get; set; }
}

public sealed class NewDuel
{
    public Guid ChallengerId { get; set; }
    public Guid? OpponentId { get; set; }
    public bool IsGhost { get; set; }
    public string Language { get; set; } = "";
    public int Band { get; set; }
    public long Seed { get; set; }
    public int[] QuestionIds { get; set; } = Array.Empty<int>();
    public DateTimeOffset ExpiresAt { get; set; }
}

public enum DuelBox { Inbox, Sent, Finished }
public enum DeclineStatus { Declined, NotFound, NotOpponent, AlreadyFinished }

/// <summary>Duels (section 12.2 of the server design). Nothing runs on a timer: a Duel is set to expired when somebody reads or lists it after its end time.</summary>
public sealed class DuelStore(NpgsqlDataSource dataSource)
{
    static DuelStore() => DapperSetup.Init();

    private const string Select = """
        SELECT d.id, d.challenger_id, c.name AS challenger_name, d.opponent_id, o.name AS opponent_name, d.is_ghost, l.code AS language, d.band, d.seed,
               d.status::text AS status, d.created_at, d.expires_at, d.question_ids, d.challenger_run_id, d.opponent_run_id, d.winner_id, w.name AS winner_name,
               d.rating_change, d.finished_at, d.reward_given, d.ghost_score, d.ghost_time_ms,
               cr.score AS challenger_score, (SELECT coalesce(sum(time_ms), 0)::int FROM run_answers WHERE run_id = d.challenger_run_id) AS challenger_time_ms,
               orr.score AS opponent_score, (SELECT coalesce(sum(time_ms), 0)::int FROM run_answers WHERE run_id = d.opponent_run_id) AS opponent_time_ms
        FROM duels d
        JOIN players c ON c.id = d.challenger_id
        JOIN languages l ON l.id = d.language_id
        LEFT JOIN players o ON o.id = d.opponent_id
        LEFT JOIN players w ON w.id = d.winner_id
        LEFT JOIN runs cr ON cr.id = d.challenger_run_id
        LEFT JOIN runs orr ON orr.id = d.opponent_run_id
        """;

    /// <summary>Sets every open Duel of a player whose end time has passed to expired.</summary>
    private static Task ExpireAsync(NpgsqlConnection conn, Guid? player, Guid? duel) =>
        conn.ExecuteAsync("""
            UPDATE duels SET status = 'expired'
            WHERE status IN ('created', 'sent') AND expires_at <= now()
              AND (@player::uuid IS NULL OR challenger_id = @player OR opponent_id = @player) AND (@duel::uuid IS NULL OR id = @duel)
            """, new { player, duel });

    public async Task<Guid> CreateAsync(NewDuel d)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        return await conn.ExecuteScalarAsync<Guid>("""
            INSERT INTO duels (challenger_id, opponent_id, is_ghost, language_id, band, seed, status, expires_at, question_ids)
            VALUES (@ChallengerId, @OpponentId, @IsGhost, (SELECT id FROM languages WHERE code = @Language), @Band, @Seed, 'created', @ExpiresAt, @QuestionIds)
            RETURNING id
            """, d);
    }

    /// <summary>One Duel (expired if its time has passed). Null if there is none.</summary>
    public async Task<DuelRow?> FindAsync(Guid id)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        await ExpireAsync(conn, null, id);
        return await conn.QuerySingleOrDefaultAsync<DuelRow>(Select + " WHERE d.id = @id", new { id });
    }

    public async Task<List<DuelRow>> ListAsync(Guid me, DuelBox box)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        await ExpireAsync(conn, me, null);
        var where = box switch
        {
            DuelBox.Inbox => "d.opponent_id = @me AND d.status = 'sent' ORDER BY d.expires_at",
            DuelBox.Sent => "d.challenger_id = @me AND d.status IN ('created', 'sent') ORDER BY d.created_at DESC",
            // a Duel that was never played by the challenger was never delivered, so the opponent does not see it
            _ => "((d.challenger_id = @me AND d.status IN ('finished', 'expired')) OR (d.opponent_id = @me AND (d.status = 'finished' OR (d.status = 'expired' AND d.challenger_run_id IS NOT NULL)))) ORDER BY coalesce(d.finished_at, d.expires_at) DESC",
        };
        return (await conn.QueryAsync<DuelRow>(Select + " WHERE " + where + " LIMIT 50", new { me })).ToList();
    }

    private sealed class DeclineRow
    {
        public Guid? OpponentId { get; set; }
        public Guid ChallengerId { get; set; }
        public string Status { get; set; } = "";
        public Guid? ChallengerRunId { get; set; }
    }

    /// <summary>The opponent declines a Duel that was sent: it expires.</summary>
    public async Task<DeclineStatus> DeclineAsync(Guid id, Guid me)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        await ExpireAsync(conn, null, id);
        var duel = await conn.QuerySingleOrDefaultAsync<DeclineRow>(
            "SELECT opponent_id, challenger_id, status::text AS status, challenger_run_id FROM duels WHERE id = @id", new { id });
        if (duel is null) return DeclineStatus.NotFound;
        if (duel.OpponentId != me)
            return duel.ChallengerId == me ? DeclineStatus.NotOpponent : DeclineStatus.NotFound;
        if (duel.ChallengerRunId is null) return DeclineStatus.NotFound;   // the Duel was not delivered yet
        if (duel.Status == "finished") return DeclineStatus.AlreadyFinished;
        await conn.ExecuteAsync("UPDATE duels SET status = 'expired' WHERE id = @id AND status IN ('created', 'sent')", new { id });
        return DeclineStatus.Declined;
    }
}
