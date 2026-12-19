using Dapper;
using Npgsql;

namespace Eden.Server.Data.Social;

public sealed class AdminRunRow
{
    public Guid Id { get; set; }
    public string PlayerName { get; set; } = "";
    public string FriendCode { get; set; } = "";
    public string Mode { get; set; } = "";
    public string Language { get; set; } = "";
    public string Result { get; set; } = "";
    public int Score { get; set; }
    public bool Verified { get; set; }
    public string? RejectReason { get; set; }
    public string? Flag { get; set; }
    public DateTimeOffset StartedAt { get; set; }
    public DateTimeOffset CreatedAt { get; set; }
}

public enum BanStatus { Done, NotFound, IsAdmin }
public enum QuestionToggle { Done, NotFound }

/// <summary>What the administrator calls need (section 13 of the server design).</summary>
public sealed class AdminStore(NpgsqlDataSource dataSource)
{
    static AdminStore() => DapperSetup.Init();

    /// <summary>Writes a teacher code that ends at <paramref name="expiresAt"/>. A code that is taken is replaced by a new one.</summary>
    public async Task<string> CreateTeacherCodeAsync(Func<string> newCode, DateTimeOffset expiresAt)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        for (var attempt = 1; ; attempt++)
        {
            var code = newCode();
            try
            {
                await conn.ExecuteAsync("INSERT INTO teacher_codes (code, expires_at) VALUES (@code, @expiresAt)", new { code, expiresAt });
                return code;
            }
            catch (PostgresException e) when (e.SqlState == PostgresErrorCodes.UniqueViolation && attempt < 10) { }
        }
    }

    /// <summary>Bans or lifts the ban. An administrator cannot be banned (so the team cannot lock itself out).</summary>
    public async Task<BanStatus> SetBanAsync(string friendCode, bool banned)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        var role = await conn.ExecuteScalarAsync<string?>("SELECT role::text FROM players WHERE friend_code = @friendCode", new { friendCode });
        if (role is null) return BanStatus.NotFound;
        if (banned && role == "admin") return BanStatus.IsAdmin;
        await conn.ExecuteAsync("""
            UPDATE players SET banned_at = CASE WHEN @banned THEN coalesce(banned_at, now()) ELSE NULL END, updated_at = now() WHERE friend_code = @friendCode
            """, new { friendCode, banned });
        return BanStatus.Done;
    }

    /// <summary>
    /// Switches a question off or on. A question is never deleted, because old answers point to it. It is found by its number in the file of a language (when
    /// <paramref name="language"/> is given) or by its number in the database. A question switched off is marked, so the importer does not switch it on again.
    /// </summary>
    public async Task<QuestionToggle> SetQuestionActiveAsync(int id, string? language, bool active)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        var changed = await conn.ExecuteAsync("""
            UPDATE questions SET active = @active, admin_off = NOT @active
            WHERE CASE WHEN @language::text IS NULL THEN id = @id ELSE source_id = @id AND language_id = (SELECT l.id FROM languages l WHERE l.code = @language) END
            """, new { id, language, active });
        return changed == 0 ? QuestionToggle.NotFound : QuestionToggle.Done;
    }

    /// <summary>The newest 100 runs that were rejected (with the reason) or flagged (with the flag).</summary>
    public async Task<List<AdminRunRow>> RunsAsync(bool rejected)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        var where = rejected ? "NOT r.verified" : "r.flag IS NOT NULL";
        return (await conn.QueryAsync<AdminRunRow>($"""
            SELECT r.id, p.name AS player_name, p.friend_code, m.code AS mode, l.code AS language, r.result::text AS result, r.score, r.verified,
                   r.reject_reason, r.flag, r.started_at, r.created_at
            FROM runs r JOIN players p ON p.id = r.player_id JOIN modes m ON m.id = r.mode_id JOIN languages l ON l.id = r.language_id
            WHERE {where} ORDER BY r.created_at DESC, r.id LIMIT 100
            """)).ToList();
    }
}
