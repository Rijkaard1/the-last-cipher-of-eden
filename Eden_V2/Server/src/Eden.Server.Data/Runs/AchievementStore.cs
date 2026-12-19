using Dapper;
using Eden.Core;
using Npgsql;

namespace Eden.Server.Data.Runs;

public sealed class NewAchievement
{
    public string Code { get; set; } = "";
    public string Name { get; set; } = "";
    public int CoinReward { get; set; }
}

public sealed class AchievementRow
{
    public string Code { get; set; } = "";
    public string Name { get; set; } = "";
    public string Description { get; set; } = "";
    public string Grp { get; set; } = "";
    public int CoinReward { get; set; }
    public DateTimeOffset? EarnedAt { get; set; }
    public long? ProgressCurrent { get; set; }
    public long? ProgressTarget { get; set; }
}

/// <summary>
/// The achievements (rules in <see cref="Achievements"/> of Eden.Core). They are calculated by the server from the checked runs and the purchases, never sent by
/// the game, because a line that the player can edit would let the player give himself coins. Granting happens inside the transaction of the run or the purchase.
/// </summary>
public static class AchievementStore
{
    /// <summary>Adds to the counters of the player (bugs driven out, fast answers, coins earned and spent, flies caught).</summary>
    public static async Task AddCountersAsync(NpgsqlConnection conn, NpgsqlTransaction tx, Guid playerId, IReadOnlyDictionary<string, long> deltas)
    {
        foreach (var (counter, delta) in deltas)
        {
            if (delta <= 0) continue;
            await conn.ExecuteAsync("""
                INSERT INTO player_counters (player_id, counter, value) VALUES (@playerId, @counter, @delta)
                ON CONFLICT (player_id, counter) DO UPDATE SET value = player_counters.value + EXCLUDED.value
                """, new { playerId, counter, delta }, tx);
        }
    }

    private static async Task<AchievementFacts> FactsAsync(NpgsqlConnection conn, NpgsqlTransaction? tx, Guid playerId, RunFacts? run)
    {
        var totals = (await conn.QueryAsync<(string Counter, long Value)>("SELECT counter, value FROM player_counters WHERE player_id = @playerId", new { playerId }, tx))
            .ToDictionary(x => x.Counter, x => x.Value);
        var languages = await conn.ExecuteScalarAsync<int>("""
            SELECT count(DISTINCT r.language_id)::int FROM runs r JOIN modes m ON m.id = r.mode_id
            WHERE r.player_id = @playerId AND m.code = 'story' AND r.region_id = 7 AND r.result = 'won' AND r.verified
            """, new { playerId }, tx);
        var costumes = await conn.QuerySingleAsync<(int Owned, int Total)>("""
            SELECT (SELECT count(*)::int FROM inventory inv JOIN items i ON i.id = inv.item_id WHERE inv.player_id = @playerId AND i.kind = 'costume' AND inv.quantity > 0),
                   (SELECT count(*)::int FROM items WHERE kind = 'costume')
            """, new { playerId }, tx);
        var streak = await conn.ExecuteScalarAsync<int>("SELECT daily_streak FROM players WHERE id = @playerId", new { playerId }, tx);
        return new AchievementFacts { Run = run, Totals = totals, FinaleLanguages = languages, CostumesOwned = costumes.Owned, CostumesTotal = costumes.Total, DailyStreak = streak };
    }

    /// <summary>Gives every achievement that is now earned and was not yet, adds its coins to the player, and returns the new ones (for the banner).</summary>
    public static async Task<List<NewAchievement>> GrantAsync(NpgsqlConnection conn, NpgsqlTransaction tx, Guid playerId, RunFacts? run)
    {
        var facts = await FactsAsync(conn, tx, playerId, run);
        var granted = new List<NewAchievement>();
        foreach (var code in Achievements.Satisfied(facts))
        {
            var row = await conn.QuerySingleOrDefaultAsync<NewAchievement>("""
                WITH ins AS (
                    INSERT INTO player_achievements (player_id, achievement_id)
                    SELECT @playerId, a.id FROM achievements a WHERE a.code = @code
                    ON CONFLICT DO NOTHING RETURNING achievement_id)
                SELECT a.code, a.name, a.coin_reward FROM ins JOIN achievements a ON a.id = ins.achievement_id
                """, new { playerId, code }, tx);
            if (row is not null) granted.Add(row);
        }
        var coins = granted.Sum(g => g.CoinReward);
        if (coins > 0) await conn.ExecuteAsync("UPDATE players SET coins = coins + @coins WHERE id = @playerId", new { coins, playerId }, tx);
        return granted;
    }

    /// <summary>All 30 achievements with the date each was earned (null if not yet) and, for those that count something, the progress.</summary>
    public static async Task<List<AchievementRow>> ListAsync(NpgsqlDataSource dataSource, Guid playerId)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        var rows = (await conn.QueryAsync<AchievementRow>("""
            SELECT a.code, a.name, a.description, a.grp, a.coin_reward, pa.earned_at
            FROM achievements a LEFT JOIN player_achievements pa ON pa.achievement_id = a.id AND pa.player_id = @playerId ORDER BY a.id
            """, new { playerId })).ToList();
        var facts = await FactsAsync(conn, null, playerId, null);
        foreach (var row in rows)
        {
            var progress = Achievements.Rules.FirstOrDefault(r => r.Code == row.Code)?.Progress;
            if (progress is null) continue;
            var (current, target) = progress(facts);
            row.ProgressCurrent = row.EarnedAt is null ? current : target;
            row.ProgressTarget = target;
        }
        return rows;
    }
}
