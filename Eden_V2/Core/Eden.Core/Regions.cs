using System;
using System.Collections.Generic;

namespace Eden.Core
{
    public enum HintRule { Free, Shop, None }

    public sealed class RegionRule
    {
        public RegionRule(int id, string code, int multiplierTenths, int? timeLimitSeconds, HintRule hint, int worldCoinCap)
        {
            Id = id; Code = code; MultiplierTenths = multiplierTenths; TimeLimitSeconds = timeLimitSeconds; Hint = hint; WorldCoinCap = worldCoinCap;
        }

        public int Id { get; }
        public string Code { get; }
        /// <summary>The difficulty multiplier in tenths (12 = 1.2), so that no calculation uses a floating point number.</summary>
        public int MultiplierTenths { get; }
        public int? TimeLimitSeconds { get; }
        public int TimeLimitMs => (TimeLimitSeconds ?? 0) * 1000;
        public HintRule Hint { get; }
        /// <summary>
        /// The most that the world can give in the region: coins on the path and chests (5 to 8 coins and one chest of up to 30 for each stage).
        /// The log of answers cannot prove these coins, so the game only claims them and the server cuts the claim to this number.
        /// PROVISIONAL: it is filled again when each region is built.
        /// </summary>
        public int WorldCoinCap { get; }
    }

    /// <summary>The regions (the same numbers as the table <c>regions</c> of the database; a test compares them).</summary>
    public static class Regions
    {
        private static readonly RegionRule[] All =
        {
            new RegionRule(0, "prologue", 10, 45, HintRule.Free, 20),
            new RegionRule(1, "garden",   10, 40, HintRule.Shop, 114),
            new RegionRule(2, "river",    12, 36, HintRule.Shop, 114),
            new RegionRule(3, "library",  14, 32, HintRule.Free, 114),
            new RegionRule(4, "tower",    16, 28, HintRule.None, 114),
            new RegionRule(5, "tunnels",  18, 25, HintRule.Free, 114),
            new RegionRule(6, "fortress", 20, 22, HintRule.Free, 114),
            new RegionRule(7, "finale",   20, null, HintRule.Free, 0),
        };

        public static IReadOnlyList<RegionRule> Rules => All;

        public static bool Exists(int id) => id >= 0 && id < All.Length;

        public static RegionRule Get(int id)
        {
            if (!Exists(id)) throw new ArgumentOutOfRangeException(nameof(id));
            return All[id];
        }
    }
}
