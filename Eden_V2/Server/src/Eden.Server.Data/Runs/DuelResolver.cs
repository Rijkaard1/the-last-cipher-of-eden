using Dapper;
using Eden.Core;
using Npgsql;

namespace Eden.Server.Data.Runs;

/// <summary>A Duel as it is when it is locked, inside the transaction that saves a Duel run.</summary>
public sealed class DuelLock
{
    public Guid Id { get; set; }
    public Guid ChallengerId { get; set; }
    public Guid? OpponentId { get; set; }
    public bool IsGhost { get; set; }
    public long Seed { get; set; }
    public string Status { get; set; } = "";
    public bool PastEnd { get; set; }
    public Guid? ChallengerRunId { get; set; }
    public Guid? OpponentRunId { get; set; }
    public int[] QuestionIds { get; set; } = Array.Empty<int>();
    public bool IsChallenger(Guid player) => ChallengerId == player;
}

/// <summary>What a Duel run changes for the player who sent it: coins from a win, and counters for the achievements.</summary>
public sealed class DuelEffect
{
    public int Coins { get; set; }
    public Dictionary<string, long> Counters { get; } = new();
}

/// <summary>
/// The rules about who may send a run for a Duel, and the end of a Duel (section 12.2 of the server design). The same check is made before the run is replayed
/// (to refuse early) and inside the transaction (to be sure when two calls arrive together).
/// </summary>
public static class DuelResolver
{
    /// <summary>Null if the player may send the run now, otherwise the reason of the rejection.</summary>
    public static string? Check(Guid player, DuelLock d)
    {
        var challenger = d.IsChallenger(player);
        if (!challenger && d.OpponentId != player) return "duel_not_yours";
        if (d.Status is "finished" or "expired" || d.PastEnd) return "duel_expired";
        if (challenger) return d.Status == "created" && d.ChallengerRunId is null ? null : "duel_already_played";
        if (d.Status != "sent") return "duel_not_yours";   // the challenger has not played yet: the Duel has not reached the opponent
        return d.OpponentRunId is null ? null : "duel_already_played";
    }

    /// <summary>Locks the Duel and then both players, always in the same order, so that two Duel runs sent together cannot wait for each other for ever.</summary>
    public static async Task<DuelLock?> LockAsync(NpgsqlConnection conn, NpgsqlTransaction tx, Guid duelId, Guid player)
    {
        var duel = await conn.QuerySingleOrDefaultAsync<DuelLock>("""
            SELECT id, challenger_id, opponent_id, is_ghost, seed, status::text AS status, (expires_at <= now()) AS past_end, challenger_run_id, opponent_run_id, question_ids
            FROM duels WHERE id = @duelId FOR UPDATE
            """, new { duelId }, tx);
        if (duel is null) return null;
        await conn.ExecuteAsync("SELECT id FROM players WHERE id = ANY(@ids) ORDER BY id FOR UPDATE",
            new { ids = new[] { duel.ChallengerId, duel.OpponentId ?? duel.ChallengerId, player } }, tx);
        return duel;
    }

    private sealed class Rating { public Guid Id { get; set; } public int DuelRating { get; set; } }

    /// <summary>
    /// Links the run to the Duel and, when the Duel is over, decides it: the winner, the Elo step, the 100 coins (the first 3 wins of a Bangkok day) and the counters.
    /// The run has been written, with its answers. A change for the other player is written here; a change for the sender is returned.
    /// </summary>
    public static async Task<DuelEffect> ApplyAsync(NpgsqlConnection conn, NpgsqlTransaction tx, DuelLock d, RunRecord run)
    {
        var effect = new DuelEffect();
        var challenger = d.IsChallenger(run.PlayerId);
        var mine = new DuelSide(run.Score, run.Answers.Sum(a => (long)a.TimeMs));

        if (challenger)
            await conn.ExecuteAsync("UPDATE duels SET challenger_run_id = @run, status = CASE WHEN is_ghost THEN status ELSE 'sent'::duel_status END WHERE id = @id", new { run = run.Id, id = d.Id }, tx);
        else
            await conn.ExecuteAsync("UPDATE duels SET opponent_run_id = @run WHERE id = @id", new { run = run.Id, id = d.Id }, tx);

        if (!d.IsGhost && challenger) return effect;   // a Duel against a friend waits for the friend

        var ratings = (await conn.QueryAsync<Rating>("SELECT id, duel_rating FROM players WHERE id = ANY(@ids)", new { ids = new[] { d.ChallengerId, d.OpponentId ?? d.ChallengerId } }, tx))
            .ToDictionary(x => x.Id, x => x.DuelRating);
        Guid? winner;
        var ratingChange = 0;
        int? ghostScore = null, ghostTime = null;

        if (d.IsGhost)
        {
            var regions = (await conn.QueryAsync<int>("""
                SELECT q.region_id FROM unnest(@ids) WITH ORDINALITY AS u(id, ord) JOIN questions q ON q.id = u.id ORDER BY u.ord
                """, new { ids = d.QuestionIds }, tx)).ToList();
            var ghost = DuelRules.PlayGhost(regions, d.Seed, ratings[d.ChallengerId]);
            ghostScore = ghost.Score;
            ghostTime = (int)ghost.TotalTimeMs;
            winner = DuelRules.Decide(mine, ghost) == DuelOutcome.ChallengerWins ? d.ChallengerId : null;   // no winner: Rook won, or it was a draw. No rating change in a ghost Duel
        }
        else
        {
            var theirs = await conn.QuerySingleAsync<(int Score, long Time)>("""
                SELECT r.score AS Score, (SELECT coalesce(sum(time_ms), 0) FROM run_answers WHERE run_id = r.id) AS Time FROM runs r WHERE r.id = @id
                """, new { id = d.ChallengerRunId }, tx);
            var challengerSide = new DuelSide(theirs.Score, theirs.Time);
            var outcome = DuelRules.Decide(challengerSide, mine);
            winner = outcome switch { DuelOutcome.ChallengerWins => d.ChallengerId, DuelOutcome.OpponentWins => d.OpponentId, _ => null };
            ratingChange = DuelRules.RatingChange(outcome, ratings[d.ChallengerId], ratings[d.OpponentId!.Value]);
            await conn.ExecuteAsync("UPDATE players SET duel_rating = @rating WHERE id = @id", new { rating = DuelRules.Apply(ratings[d.ChallengerId], ratingChange), id = d.ChallengerId }, tx);
            await conn.ExecuteAsync("UPDATE players SET duel_rating = @rating WHERE id = @id", new { rating = DuelRules.Apply(ratings[d.OpponentId.Value], -ratingChange), id = d.OpponentId.Value }, tx);
        }

        // the 100 coins of a win: the first 3 wins of a Bangkok day (ghost wins count too), so two friends cannot trade wins for coins
        var rewarded = false;
        if (winner is { } w)
        {
            rewarded = await conn.ExecuteScalarAsync<int>("""
                SELECT count(*)::int FROM duels WHERE winner_id = @w AND reward_given AND finished_at >= bangkok_day_start(bangkok_today())
                """, new { w }, tx) < GameRules.DuelWinCoinsPerDay;
            var counter = d.IsGhost ? Counters.GhostWins : Counters.DuelsWon;
            var coins = rewarded ? GameRules.DuelWinCoins : 0;
            if (w == run.PlayerId)
            {
                effect.Coins = coins;
                effect.Counters[counter] = 1;
            }
            else
            {
                // the winner is the player who sent the first run: the result and the coins reach that player now
                var deltas = new Dictionary<string, long> { [counter] = 1, [Counters.CoinsEarned] = coins };
                await conn.ExecuteAsync("UPDATE players SET coins = coins + @coins, updated_at = now() WHERE id = @w", new { coins, w }, tx);
                await AchievementStore.AddCountersAsync(conn, tx, w, deltas);
                await AchievementStore.GrantAsync(conn, tx, w, null);
            }
        }

        await conn.ExecuteAsync("""
            UPDATE duels SET status = 'finished', finished_at = now(), winner_id = @winner, rating_change = @ratingChange, reward_given = @rewarded,
                             ghost_score = @ghostScore, ghost_time_ms = @ghostTime
            WHERE id = @id
            """, new { id = d.Id, winner, ratingChange, rewarded, ghostScore, ghostTime }, tx);
        return effect;
    }
}
