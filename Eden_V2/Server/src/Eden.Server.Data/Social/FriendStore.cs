using Dapper;
using Npgsql;

namespace Eden.Server.Data.Social;

public sealed class FriendRow
{
    public string Name { get; set; } = "";
    public string FriendCode { get; set; } = "";
    public int Level { get; set; }
}

public sealed class FriendLists
{
    public List<FriendRow> Friends { get; set; } = new();
    public List<FriendRow> Received { get; set; } = new();
    public List<FriendRow> Sent { get; set; } = new();
}

/// <summary>A player found by the friend code.</summary>
public sealed record PlayerRef(Guid Id, string Name, string FriendCode, bool Banned);

public enum FriendSendStatus { Sent, Accepted, AlreadyFriends, RequestExists, BlockedByMe, FriendLimit }
public enum FriendAcceptStatus { Accepted, NoRequest, FriendLimit }

/// <summary>
/// Friends (section 12.1 of the server design). A request is one row (me, friend, pending). Accepting sets it to accepted and adds the opposite row, so a query
/// on one side finds the friend. A block is a row (me, other, blocked) that only the blocker can remove.
/// </summary>
public sealed class FriendStore(NpgsqlDataSource dataSource)
{
    public const int MaxFriends = 200;

    static FriendStore() => DapperSetup.Init();

    public async Task<PlayerRef?> FindByCodeAsync(string friendCode)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        return await conn.QuerySingleOrDefaultAsync<PlayerRef>(
            "SELECT id, name, friend_code, (banned_at IS NOT NULL) AS banned FROM players WHERE friend_code = @friendCode", new { friendCode });
    }

    public async Task<FriendLists> ListAsync(Guid me)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        var lists = new FriendLists();
        lists.Friends = (await conn.QueryAsync<FriendRow>("""
            SELECT p.name, p.friend_code, p.level FROM friend_links f JOIN players p ON p.id = f.friend_id
            WHERE f.player_id = @me AND f.status = 'accepted' AND p.banned_at IS NULL ORDER BY p.name, p.friend_code
            """, new { me })).ToList();
        lists.Received = (await conn.QueryAsync<FriendRow>("""
            SELECT p.name, p.friend_code, p.level FROM friend_links f JOIN players p ON p.id = f.player_id
            WHERE f.friend_id = @me AND f.status = 'pending' AND p.banned_at IS NULL ORDER BY f.created_at, p.friend_code
            """, new { me })).ToList();
        lists.Sent = (await conn.QueryAsync<FriendRow>("""
            SELECT p.name, p.friend_code, p.level FROM friend_links f JOIN players p ON p.id = f.friend_id
            WHERE f.player_id = @me AND f.status = 'pending' AND p.banned_at IS NULL ORDER BY f.created_at, p.friend_code
            """, new { me })).ToList();
        return lists;
    }

    private static Task<string?> StatusAsync(NpgsqlConnection conn, NpgsqlTransaction tx, Guid from, Guid to) =>
        conn.ExecuteScalarAsync<string?>("SELECT status::text FROM friend_links WHERE player_id = @from AND friend_id = @to", new { from, to }, tx);

    private static async Task<bool> AtLimitAsync(NpgsqlConnection conn, NpgsqlTransaction tx, Guid player) =>
        await conn.ExecuteScalarAsync<int>("SELECT count(*)::int FROM friend_links WHERE player_id = @player AND status = 'accepted'", new { player }, tx) >= MaxFriends;

    /// <summary>
    /// A friend request from <paramref name="me"/> to <paramref name="other"/>. If the other player has blocked the sender, nothing is written and the answer is the
    /// same as for a sent request, so a block is not shown. If the other player has already asked the sender, the two requests make a friendship.
    /// </summary>
    public async Task<FriendSendStatus> SendAsync(Guid me, Guid other)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        await using var tx = await conn.BeginTransactionAsync();
        // the two rows of the pair are changed together: lock the two players in a fixed order so that two calls at the same moment wait for each other
        await conn.ExecuteAsync("SELECT id FROM players WHERE id IN (@me, @other) ORDER BY id FOR UPDATE", new { me, other }, tx);

        var mine = await StatusAsync(conn, tx, me, other);
        var theirs = await StatusAsync(conn, tx, other, me);
        if (mine == "accepted") return FriendSendStatus.AlreadyFriends;
        if (mine == "pending") return FriendSendStatus.RequestExists;
        if (mine == "blocked") return FriendSendStatus.BlockedByMe;
        if (theirs == "blocked") return FriendSendStatus.Sent;   // not shown to the sender

        if (theirs == "pending")
        {
            if (await AtLimitAsync(conn, tx, me) || await AtLimitAsync(conn, tx, other)) return FriendSendStatus.FriendLimit;
            await conn.ExecuteAsync("UPDATE friend_links SET status = 'accepted' WHERE player_id = @other AND friend_id = @me", new { me, other }, tx);
            await conn.ExecuteAsync("INSERT INTO friend_links (player_id, friend_id, status) VALUES (@me, @other, 'accepted')", new { me, other }, tx);
            await tx.CommitAsync();
            return FriendSendStatus.Accepted;
        }

        await conn.ExecuteAsync("INSERT INTO friend_links (player_id, friend_id, status) VALUES (@me, @other, 'pending')", new { me, other }, tx);
        await tx.CommitAsync();
        return FriendSendStatus.Sent;
    }

    public async Task<FriendAcceptStatus> AcceptAsync(Guid me, Guid other)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        await using var tx = await conn.BeginTransactionAsync();
        await conn.ExecuteAsync("SELECT id FROM players WHERE id IN (@me, @other) ORDER BY id FOR UPDATE", new { me, other }, tx);
        if (await StatusAsync(conn, tx, other, me) != "pending") return FriendAcceptStatus.NoRequest;
        if (await AtLimitAsync(conn, tx, me) || await AtLimitAsync(conn, tx, other)) return FriendAcceptStatus.FriendLimit;
        await conn.ExecuteAsync("UPDATE friend_links SET status = 'accepted' WHERE player_id = @other AND friend_id = @me", new { me, other }, tx);
        await conn.ExecuteAsync("""
            INSERT INTO friend_links (player_id, friend_id, status) VALUES (@me, @other, 'accepted')
            ON CONFLICT (player_id, friend_id) DO UPDATE SET status = 'accepted'
            """, new { me, other }, tx);
        await tx.CommitAsync();
        return FriendAcceptStatus.Accepted;
    }

    /// <summary>
    /// Refuses a request, cancels a request or removes a friend: the rows of both directions go. The one row that stays is a block that the OTHER player set,
    /// otherwise a blocked player could lift the block by calling this.
    /// </summary>
    public async Task RemoveAsync(Guid me, Guid other)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        await conn.ExecuteAsync("""
            DELETE FROM friend_links
            WHERE (player_id = @me AND friend_id = @other) OR (player_id = @other AND friend_id = @me AND status <> 'blocked')
            """, new { me, other });
    }

    /// <summary>Blocks: the friendship or request goes, and the row (me, other, blocked) is written. A block that the other player set stays.</summary>
    public async Task BlockAsync(Guid me, Guid other)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        await using var tx = await conn.BeginTransactionAsync();
        await conn.ExecuteAsync("SELECT id FROM players WHERE id IN (@me, @other) ORDER BY id FOR UPDATE", new { me, other }, tx);
        await conn.ExecuteAsync("DELETE FROM friend_links WHERE (player_id = @me AND friend_id = @other) OR (player_id = @other AND friend_id = @me AND status <> 'blocked')", new { me, other }, tx);
        await conn.ExecuteAsync("INSERT INTO friend_links (player_id, friend_id, status) VALUES (@me, @other, 'blocked')", new { me, other }, tx);
        await tx.CommitAsync();
    }

    /// <summary>Both rows say accepted (they are written together).</summary>
    public async Task<bool> AreFriendsAsync(Guid a, Guid b)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        return await conn.ExecuteScalarAsync<int>("""
            SELECT count(*)::int FROM friend_links WHERE status = 'accepted' AND ((player_id = @a AND friend_id = @b) OR (player_id = @b AND friend_id = @a))
            """, new { a, b }) == 2;
    }
}
