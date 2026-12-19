using System;
using System.Collections.Generic;
using System.Linq;

namespace Eden.Core
{
    /// <summary>The fixed sets of questions of a Duel and of a class: drawn once with a seed and kept (the questions never change afterwards, even if the bank grows).</summary>
    public static class QuestionSets
    {
        /// <summary>
        /// Takes one question from each of the <paramref name="regions"/> in turn, at random with the seed, and never the same question twice, until there are
        /// <paramref name="count"/> of them. A region with no questions left is skipped. Returns fewer than <paramref name="count"/> only when the regions do not have
        /// enough questions together.
        /// </summary>
        /// <param name="byRegion">For each region: the ids of its active questions, in a fixed order (for example by id).</param>
        public static List<int> Spread(IReadOnlyDictionary<int, List<int>> byRegion, IReadOnlyList<int> regions, int count, long seed)
        {
            var rng = new SeededRandom(seed);
            var pools = regions.Distinct().Where(byRegion.ContainsKey).ToDictionary(r => r, r => new List<int>(byRegion[r]));
            var order = pools.Keys.OrderBy(r => r).ToList();
            var chosen = new List<int>();
            while (chosen.Count < count && order.Count > 0)
            {
                foreach (var region in order.ToList())
                {
                    if (chosen.Count == count) break;
                    var pool = pools[region];
                    if (pool.Count == 0) { order.Remove(region); continue; }
                    var i = rng.Next(pool.Count);
                    chosen.Add(pool[i]);
                    pool.RemoveAt(i);
                }
            }
            return chosen;
        }

        /// <summary>The regions that a Duel of a band draws from (the same as Time Attack: chapters 1 to 2, 3 to 4, 5 to 6).</summary>
        public static int[] DuelRegions(int band) => GameRules.RegionsOfBand(band);

        /// <summary>The regions of a class: from <paramref name="from"/> to <paramref name="to"/>, both inside 1 to 6.</summary>
        public static int[] ClassRegions(int from, int to) => Enumerable.Range(from, to - from + 1).ToArray();
    }
}
