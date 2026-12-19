using Dapper;
using Npgsql;

namespace Eden.Server.Data.Runs;

public sealed class TopicStatRow
{
    public string Topic { get; set; } = "";
    public int Answered { get; set; }
    public int Correct { get; set; }
    public decimal? AccuracyPercent { get; set; }
    public decimal? AverageSeconds { get; set; }
}

public sealed class InventoryRow
{
    public string ItemCode { get; set; } = "";
    public string Kind { get; set; } = "";
    public int Quantity { get; set; }
}

public sealed class SaveRow
{
    public string Language { get; set; } = "";
    public int RegionId { get; set; }
    public int Bugs { get; set; }
    public string StateJson { get; set; } = "{}";
    public DateTimeOffset UpdatedAt { get; set; }
}

/// <summary>The reads and writes of the profile pages: statistics, inventory and the cloud saves of the Story.</summary>
public sealed class ProfileStore(NpgsqlDataSource dataSource)
{
    static ProfileStore() => DapperSetup.Init();

    public async Task<List<TopicStatRow>> TopicStatsAsync(Guid playerId, string language)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        return (await conn.QueryAsync<TopicStatRow>("""
            SELECT topic, answered, correct, accuracy_percent, average_seconds FROM v_topic_accuracy
            WHERE player_id = @playerId AND language_id = (SELECT id FROM languages WHERE code = @language) ORDER BY topic
            """, new { playerId, language })).ToList();
    }

    /// <summary>Q6 of queries.sql: the weakest topic (at least 10 answers).</summary>
    public async Task<string?> WeakestTopicAsync(Guid playerId, string language)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        return await conn.ExecuteScalarAsync<string?>("""
            SELECT topic FROM v_topic_accuracy
            WHERE player_id = @playerId AND language_id = (SELECT id FROM languages WHERE code = @language) AND answered >= 10
            ORDER BY accuracy_percent, answered DESC LIMIT 1
            """, new { playerId, language });
    }

    public async Task<List<InventoryRow>> InventoryAsync(Guid playerId)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        return (await conn.QueryAsync<InventoryRow>("""
            SELECT i.code AS item_code, i.kind::text AS kind, inv.quantity
            FROM inventory inv JOIN items i ON i.id = inv.item_id WHERE inv.player_id = @playerId AND inv.quantity > 0 ORDER BY i.id
            """, new { playerId })).ToList();
    }

    public async Task<Dictionary<string, int>> InventoryCountsAsync(Guid playerId) =>
        (await InventoryAsync(playerId)).ToDictionary(x => x.ItemCode, x => x.Quantity);

    private const string SaveSelect = """
        SELECT l.code AS language, s.region_id, s.bugs, s.state::text AS state_json, s.updated_at
        FROM saves s JOIN languages l ON l.id = s.language_id WHERE s.player_id = @playerId
        """;

    public async Task<List<SaveRow>> SavesAsync(Guid playerId)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        return (await conn.QueryAsync<SaveRow>(SaveSelect + " ORDER BY l.id", new { playerId })).ToList();
    }

    public async Task<SaveRow?> SaveAsync(Guid playerId, string language)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        return await conn.QuerySingleOrDefaultAsync<SaveRow>(SaveSelect + " AND l.code = @language", new { playerId, language });
    }

    /// <summary>
    /// Stores the save of one language. If the server holds a newer one (by <c>updated_at</c>) nothing is changed and that save is returned
    /// (the game then asks the player which to keep). Returns null when the save was stored.
    /// </summary>
    public async Task<SaveRow?> PutSaveAsync(Guid playerId, SaveRow save)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        await using var tx = await conn.BeginTransactionAsync();
        var current = await conn.QuerySingleOrDefaultAsync<SaveRow>(
            SaveSelect + " AND l.code = @language FOR UPDATE OF s", new { playerId, language = save.Language }, tx);
        if (current is not null && current.UpdatedAt > save.UpdatedAt) { await tx.RollbackAsync(); return current; }
        await conn.ExecuteAsync("""
            INSERT INTO saves (player_id, language_id, region_id, bugs, state, updated_at)
            VALUES (@playerId, (SELECT id FROM languages WHERE code = @language), @regionId, @bugs, @stateJson::jsonb, @updatedAt)
            ON CONFLICT (player_id, language_id) DO UPDATE SET region_id = EXCLUDED.region_id, bugs = EXCLUDED.bugs, state = EXCLUDED.state, updated_at = EXCLUDED.updated_at
            """, new { playerId, language = save.Language, regionId = save.RegionId, bugs = save.Bugs, stateJson = save.StateJson, updatedAt = save.UpdatedAt }, tx);
        await tx.CommitAsync();
        return null;
    }
}
