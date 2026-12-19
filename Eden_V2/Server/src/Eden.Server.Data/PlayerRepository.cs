using Dapper;
using Npgsql;

namespace Eden.Server.Data;

/// <summary>The profile of a player as the calls need it. (The username is private: it is returned only to the player itself.)</summary>
public sealed class PlayerRow
{
    public Guid Id { get; set; }
    public string Name { get; set; } = "";
    public string FriendCode { get; set; } = "";
    public string? Username { get; set; }
    public bool HasAccount { get; set; }
    public string Role { get; set; } = "player";
    public int Level { get; set; }
    public int Xp { get; set; }
    public int Coins { get; set; }
    public string RankName { get; set; } = "";
    public string? CostumeCode { get; set; }
    public int DuelRating { get; set; }
    public int DailyStreak { get; set; }
    /// <summary>The Bangkok date of the last Daily Challenge that the player played.</summary>
    public DateOnly? LastDailyOn { get; set; }
    public bool Banned { get; set; }
    /// <summary>The key of this call was last used more than 5 minutes ago (only set by FindByKeyHashAsync).</summary>
    public bool Stale { get; set; }
}

public sealed record Credentials(Guid Id, string PasswordHash, bool Banned);

public enum AttachResult { Ok, LocalProgressExists }
public enum RedeemResult { Ok, Invalid }
public enum ResetResult { Ok, NotFound, NoAccount }

/// <summary>All SQL about players, keys, accounts and teacher codes. Every query uses parameters; no SQL is built from text of the player.</summary>
public sealed class PlayerRepository(NpgsqlDataSource dataSource)
{
    public const int MaxKeysPerPlayer = 5;

    static PlayerRepository() => DapperSetup.Init();

    private const string Select = """
        SELECT p.id, p.name, p.friend_code, p.username, (p.username IS NOT NULL) AS has_account, p.role::text AS role,
               p.level, p.xp, p.coins, r.name AS rank_name, i.code AS costume_code, p.duel_rating, p.daily_streak,
               (p.banned_at IS NOT NULL) AS banned, p.last_daily_on
        FROM players p
        JOIN ranks r ON r.id = p.rank_id
        LEFT JOIN items i ON i.id = p.costume_id
        """;

    public async Task<PlayerRow?> FindByKeyHashAsync(string keyHash)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        return await conn.QuerySingleOrDefaultAsync<PlayerRow>(
            Select.Replace("FROM players p", "FROM player_keys k JOIN players p ON p.id = k.player_id")
                  .Replace("(p.banned_at IS NOT NULL) AS banned",
                           "(p.banned_at IS NOT NULL) AS banned, (coalesce(k.last_used_at, '-infinity') < now() - interval '5 minutes') AS stale")
            + " WHERE k.key_hash = @keyHash", new { keyHash });
    }

    /// <summary>The regions of the Story that the player has won (a verified run that ended in "won"): they open the other modes.</summary>
    public async Task<HashSet<int>> WonStoryRegionsAsync(Guid id)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        var rows = await conn.QueryAsync<int>("""
            SELECT DISTINCT r.region_id FROM runs r JOIN modes m ON m.id = r.mode_id
            WHERE r.player_id = @id AND m.code = 'story' AND r.result = 'won' AND r.verified AND r.region_id IS NOT NULL
            """, new { id });
        return rows.ToHashSet();
    }

    public async Task<PlayerRow?> GetAsync(Guid id)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        return await conn.QuerySingleOrDefaultAsync<PlayerRow>(Select + " WHERE p.id = @id", new { id });
    }

    public async Task<PlayerRow?> FindByFriendCodeAsync(string friendCode)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        return await conn.QuerySingleOrDefaultAsync<PlayerRow>(Select + " WHERE p.friend_code = @friendCode", new { friendCode });
    }

    /// <summary>Remembers that the key was used (at most once in 5 minutes for a key, so a busy player does not write at every call).</summary>
    public async Task TouchAsync(string keyHash, Guid playerId)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        await conn.ExecuteAsync("""
            UPDATE player_keys SET last_used_at = now() WHERE key_hash = @keyHash;
            UPDATE players SET last_seen_at = now() WHERE id = @playerId;
            """, new { keyHash, playerId });
    }

    /// <summary>The first contact. Returns the new profile, or the profile that already has this key (created = false).</summary>
    public async Task<(PlayerRow Player, bool Created)> CreateAsync(string name, string keyHash, Func<string> newFriendCode)
    {
        for (var attempt = 0; attempt < 8; attempt++)
        {
            var id = await TryInsertAsync(name, keyHash, newFriendCode());
            if (id is not null) return ((await GetAsync(id.Value))!, true);
            // the key is known (the same call sent twice, perhaps at the same moment): return that profile; otherwise the friend code clashed: try another
            var existing = await FindByKeyHashAsync(keyHash);
            if (existing is not null) return (existing, false);
        }
        throw new InvalidOperationException("Could not make a friend code that is free.");
    }

    /// <summary>Null when the key or the friend code is already in use.</summary>
    private async Task<Guid?> TryInsertAsync(string name, string keyHash, string friendCode)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        await using var tx = await conn.BeginTransactionAsync();
        try
        {
            var id = await conn.ExecuteScalarAsync<Guid>(
                "INSERT INTO players (name, friend_code) VALUES (@name, @friendCode) RETURNING id", new { name, friendCode }, tx);
            await conn.ExecuteAsync("INSERT INTO player_keys (key_hash, player_id, last_used_at) VALUES (@keyHash, @id, now())", new { keyHash, id }, tx);
            await tx.CommitAsync();
            return id;
        }
        catch (PostgresException e) when (e.SqlState == PostgresErrorCodes.UniqueViolation)
        {
            await tx.RollbackAsync();
            return null;
        }
    }

    public async Task UpdateNameAsync(Guid id, string name)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        await conn.ExecuteAsync("UPDATE players SET name = @name, updated_at = now() WHERE id = @id", new { id, name });
    }

    /// <summary>Adds the username and the password hash. False when the username is taken (in any case).</summary>
    public async Task<bool> SetAccountAsync(Guid id, string username, string passwordHash)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        try
        {
            await conn.ExecuteAsync("UPDATE players SET username = @username, password_hash = @passwordHash, updated_at = now() WHERE id = @id",
                new { id, username, passwordHash });
            return true;
        }
        catch (PostgresException e) when (e.SqlState == PostgresErrorCodes.UniqueViolation) { return false; }
    }

    public async Task<Credentials?> FindCredentialsByUsernameAsync(string username)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        return await conn.QuerySingleOrDefaultAsync<Credentials>(
            "SELECT id, password_hash AS PasswordHash, (banned_at IS NOT NULL) AS Banned FROM players WHERE lower(username) = lower(@username)", new { username });
    }

    public async Task<string?> GetPasswordHashAsync(Guid id)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        return await conn.ExecuteScalarAsync<string?>("SELECT password_hash FROM players WHERE id = @id", new { id });
    }

    /// <summary>Sets a new password hash and removes the keys of all other computers (the key given stays).</summary>
    public async Task ChangePasswordAsync(Guid id, string passwordHash, string? keepKeyHash)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        await using var tx = await conn.BeginTransactionAsync();
        await conn.ExecuteAsync("UPDATE players SET password_hash = @passwordHash, updated_at = now() WHERE id = @id", new { id, passwordHash }, tx);
        if (keepKeyHash is not null)
            await conn.ExecuteAsync("DELETE FROM player_keys WHERE player_id = @id AND key_hash <> @keepKeyHash", new { id, keepKeyHash }, tx);
        await tx.CommitAsync();
    }

    /// <summary>
    /// Log in: adds the key of this computer to the profile of the account. A fresh profile that this computer made before is deleted,
    /// but only when it has no progress, or when the player agreed (replaceLocal).
    /// </summary>
    public async Task<AttachResult> AttachKeyAsync(Guid targetId, string keyHash, bool replaceLocal)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        await using var tx = await conn.BeginTransactionAsync();
        var current = await conn.ExecuteScalarAsync<Guid?>("SELECT player_id FROM player_keys WHERE key_hash = @keyHash FOR UPDATE", new { keyHash }, tx);
        if (current is not null && current != targetId)
        {
            var hasProgress = await conn.ExecuteScalarAsync<bool>("""
                SELECT EXISTS (SELECT 1 FROM runs WHERE player_id = @id) OR p.xp > 0 OR p.coins > 0 OR p.role <> 'player'
                FROM players p WHERE p.id = @id
                """, new { id = current }, tx);
            if (hasProgress && !replaceLocal) { await tx.RollbackAsync(); return AttachResult.LocalProgressExists; }
            await conn.ExecuteAsync("DELETE FROM players WHERE id = @id", new { id = current }, tx);   // its key row goes with it
        }
        await conn.ExecuteAsync("INSERT INTO player_keys (key_hash, player_id, last_used_at) VALUES (@keyHash, @targetId, now()) ON CONFLICT (key_hash) DO UPDATE SET last_used_at = now()",
            new { keyHash, targetId }, tx);
        // at most 5 computers: the key used longest ago goes
        await conn.ExecuteAsync("""
            DELETE FROM player_keys WHERE key_hash IN (
                SELECT key_hash FROM player_keys WHERE player_id = @targetId
                ORDER BY coalesce(last_used_at, created_at) DESC OFFSET @max)
            """, new { targetId, max = MaxKeysPerPlayer }, tx);
        await tx.CommitAsync();
        return AttachResult.Ok;
    }

    public async Task<bool> RemoveKeyAsync(string keyHash)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        return await conn.ExecuteAsync("DELETE FROM player_keys WHERE key_hash = @keyHash", new { keyHash }) > 0;
    }

    public async Task DeleteAsync(Guid id)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        await conn.ExecuteAsync("DELETE FROM players WHERE id = @id", new { id });   // the database removes everything of the player
    }

    /// <summary>Uses a teacher code: it must exist, not be used and not be ended. An administrator keeps the role admin.</summary>
    public async Task<RedeemResult> RedeemTeacherCodeAsync(Guid playerId, string code)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        await using var tx = await conn.BeginTransactionAsync();
        var marked = await conn.ExecuteAsync(
            "UPDATE teacher_codes SET used_by = @playerId, used_at = now() WHERE code = @code AND used_by IS NULL AND expires_at > now()", new { playerId, code }, tx);
        if (marked == 0) { await tx.RollbackAsync(); return RedeemResult.Invalid; }
        await conn.ExecuteAsync("UPDATE players SET role = 'teacher', updated_at = now() WHERE id = @playerId AND role = 'player'", new { playerId }, tx);
        await tx.CommitAsync();
        return RedeemResult.Ok;
    }

    /// <summary>For an administrator: a temporary password for the player with this friend code. The player must already have an account.</summary>
    public async Task<ResetResult> ResetPasswordAsync(string friendCode, string passwordHash)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        var row = await conn.QuerySingleOrDefaultAsync<PlayerRow>(Select + " WHERE p.friend_code = @friendCode", new { friendCode });
        if (row is null) return ResetResult.NotFound;
        if (!row.HasAccount) return ResetResult.NoAccount;
        await conn.ExecuteAsync("UPDATE players SET password_hash = @passwordHash, updated_at = now() WHERE id = @id", new { id = row.Id, passwordHash });
        return ResetResult.Ok;
    }
}
