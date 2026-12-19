using Dapper;
using Eden.Core;
using Npgsql;

namespace Eden.Server.Data.Runs;

public sealed class ShopItemRow
{
    public string Code { get; set; } = "";
    public string Kind { get; set; } = "";
    public string Name { get; set; } = "";
    public int Price { get; set; }
    public int Owned { get; set; }
    public int? MaxCarry { get; set; }
}

public enum PurchaseStatus { Bought, Repeated, UnknownItem, NotForSale, CarryLimit, AlreadyOwned, InsufficientCoins, ClientIdTaken, NotOwned }

public sealed class PurchaseOutcome
{
    public PurchaseStatus Status { get; set; }
    public string ItemCode { get; set; } = "";
    public int Quantity { get; set; }
    public int Coins { get; set; }
    public List<NewAchievement> NewAchievements { get; set; } = new();
}

/// <summary>
/// Mira's shop. The price is read from the table items, never from the request. A purchase is ONE transaction with the player's row locked: the coins go
/// down, the item goes into the inventory, the purchase is written down (Q11 of queries.sql does the same in one statement; here the reasons for a refusal are told).
/// The game makes the id of the purchase, so a purchase that is sent twice (the connection broke) is counted once.
/// </summary>
public sealed class ShopStore(NpgsqlDataSource dataSource)
{
    static ShopStore() => DapperSetup.Init();

    public async Task<List<ShopItemRow>> ListAsync(Guid playerId)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        return (await conn.QueryAsync<ShopItemRow>("""
            SELECT i.code, i.kind::text AS kind, i.name, i.price, coalesce(inv.quantity, 0) AS owned, i.max_carry
            FROM items i LEFT JOIN inventory inv ON inv.item_id = i.id AND inv.player_id = @playerId
            WHERE i.for_sale ORDER BY i.id
            """, new { playerId })).ToList();
    }

    public async Task<PurchaseOutcome> PurchaseAsync(Guid playerId, Guid clientId, string itemCode)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        await using var tx = await conn.BeginTransactionAsync();
        var coins = await conn.ExecuteScalarAsync<int>("SELECT coins FROM players WHERE id = @playerId FOR UPDATE", new { playerId }, tx);

        var item = await conn.QuerySingleOrDefaultAsync<(int Id, string Kind, int? Price, bool ForSale, int? MaxCarry)?>(
            "SELECT id, kind::text, price, for_sale, max_carry FROM items WHERE code = @itemCode", new { itemCode }, tx);

        // the same purchase again (same id of the game): nothing changes, the answer is the same
        var earlier = await conn.QuerySingleOrDefaultAsync<(Guid PlayerId, int ItemId)?>("SELECT player_id, item_id FROM purchases WHERE client_id = @clientId", new { clientId }, tx);
        if (earlier is not null)
        {
            await tx.RollbackAsync();
            if (earlier.Value.PlayerId != playerId) return new PurchaseOutcome { Status = PurchaseStatus.ClientIdTaken };
            return await CurrentAsync(conn, playerId, earlier.Value.ItemId, PurchaseStatus.Repeated);
        }

        if (item is null) { await tx.RollbackAsync(); return new PurchaseOutcome { Status = PurchaseStatus.UnknownItem, ItemCode = itemCode }; }
        var (id, kind, price, forSale, maxCarry) = item.Value;
        if (!forSale || price is null) { await tx.RollbackAsync(); return new PurchaseOutcome { Status = PurchaseStatus.NotForSale, ItemCode = itemCode }; }

        var owned = await conn.ExecuteScalarAsync<int?>("SELECT quantity FROM inventory WHERE player_id = @playerId AND item_id = @id", new { playerId, id }, tx) ?? 0;
        if (kind == "costume" && owned >= 1) { await tx.RollbackAsync(); return new PurchaseOutcome { Status = PurchaseStatus.AlreadyOwned, ItemCode = itemCode, Quantity = owned, Coins = coins }; }
        if (kind == "power_up" && maxCarry is { } max && owned >= max) { await tx.RollbackAsync(); return new PurchaseOutcome { Status = PurchaseStatus.CarryLimit, ItemCode = itemCode, Quantity = owned, Coins = coins }; }
        if (coins < price) { await tx.RollbackAsync(); return new PurchaseOutcome { Status = PurchaseStatus.InsufficientCoins, ItemCode = itemCode, Quantity = owned, Coins = coins }; }

        await conn.ExecuteAsync("UPDATE players SET coins = coins - @price, updated_at = now() WHERE id = @playerId", new { price, playerId }, tx);
        await conn.ExecuteAsync("""
            INSERT INTO inventory (player_id, item_id, quantity) VALUES (@playerId, @id, 1)
            ON CONFLICT (player_id, item_id) DO UPDATE SET quantity = inventory.quantity + 1
            """, new { playerId, id }, tx);
        await conn.ExecuteAsync("INSERT INTO purchases (player_id, item_id, quantity, price_paid, client_id) VALUES (@playerId, @id, 1, @price, @clientId)", new { playerId, id, price, clientId }, tx);
        await AchievementStore.AddCountersAsync(conn, tx, playerId, new Dictionary<string, long> { [Counters.CoinsSpent] = price.Value });
        var granted = await AchievementStore.GrantAsync(conn, tx, playerId, null);   // Big Spender, Collector
        var after = await conn.ExecuteScalarAsync<int>("SELECT coins FROM players WHERE id = @playerId", new { playerId }, tx);
        await tx.CommitAsync();
        return new PurchaseOutcome { Status = PurchaseStatus.Bought, ItemCode = itemCode, Quantity = owned + 1, Coins = after, NewAchievements = granted };
    }

    private static async Task<PurchaseOutcome> CurrentAsync(NpgsqlConnection conn, Guid playerId, int itemId, PurchaseStatus status)
    {
        var row = await conn.QuerySingleAsync<(string Code, int Quantity, int Coins)>("""
            SELECT i.code, coalesce((SELECT quantity FROM inventory WHERE player_id = @playerId AND item_id = i.id), 0), (SELECT coins FROM players WHERE id = @playerId)
            FROM items i WHERE i.id = @itemId
            """, new { playerId, itemId });
        return new PurchaseOutcome { Status = status, ItemCode = row.Code, Quantity = row.Quantity, Coins = row.Coins };
    }

    /// <summary>Wears a costume (or none, for null). Only a costume that the player owns.</summary>
    public async Task<PurchaseStatus> WearAsync(Guid playerId, string? costumeCode)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        if (costumeCode is null)
        {
            await conn.ExecuteAsync("UPDATE players SET costume_id = NULL, updated_at = now() WHERE id = @playerId", new { playerId });
            return PurchaseStatus.Bought;
        }
        var id = await conn.ExecuteScalarAsync<int?>("SELECT id FROM items WHERE code = @costumeCode AND kind = 'costume'", new { costumeCode });
        if (id is null) return PurchaseStatus.UnknownItem;
        var owns = await conn.ExecuteScalarAsync<bool>("SELECT EXISTS (SELECT 1 FROM inventory WHERE player_id = @playerId AND item_id = @id AND quantity > 0)", new { playerId, id });
        if (!owns) return PurchaseStatus.NotOwned;
        await conn.ExecuteAsync("UPDATE players SET costume_id = @id, updated_at = now() WHERE id = @playerId", new { playerId, id });
        return PurchaseStatus.Bought;
    }
}
