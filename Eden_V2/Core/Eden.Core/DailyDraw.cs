using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;

namespace Eden.Core
{
    /// <summary>A small random generator that gives the same numbers on every computer for the same seed (SplitMix64), so that a seed always means the same set of questions.</summary>
    public sealed class SeededRandom
    {
        private ulong _state;

        public SeededRandom(long seed) { _state = unchecked((ulong)seed); }

        public ulong NextUInt64()
        {
            unchecked
            {
                _state += 0x9E3779B97F4A7C15UL;
                var z = _state;
                z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9UL;
                z = (z ^ (z >> 27)) * 0x94D049BB133111EBUL;
                return z ^ (z >> 31);
            }
        }

        /// <summary>A number from 0 to <paramref name="exclusiveMax"/> - 1.</summary>
        public int Next(int exclusiveMax) => (int)(NextUInt64() % (ulong)exclusiveMax);
    }

    /// <summary>The set of the Daily Challenge: 10 questions drawn with a seed, spread over the regions 1 to 6.</summary>
    public static class DailyDraw
    {
        /// <summary>The seed of a day and a language (FNV-1a over the date and the language code), the same on every computer.</summary>
        public static long Seed(string isoDate, string language)
        {
            unchecked
            {
                var hash = 14695981039346656037UL;
                foreach (var b in Encoding.UTF8.GetBytes(isoDate + "|" + language)) { hash ^= b; hash *= 1099511628211UL; }
                return (long)hash;
            }
        }

        /// <summary>
        /// Takes one question from region 1, then 2 ... 6, then 1, 2, 3, 4 again (so the regions 1 to 4 have two questions and 5 and 6 have one), at random with the seed,
        /// and never the same question twice. A region with no questions left is skipped. Returns fewer than 10 only when the bank has fewer than 10 questions.
        /// </summary>
        /// <param name="byRegion">For each region 1 to 6: the ids of its active questions, in a fixed order (for example by id).</param>
        public static List<int> Pick(IReadOnlyDictionary<int, List<int>> byRegion, long seed)
        {
            var rng = new SeededRandom(seed);
            var pools = byRegion.ToDictionary(p => p.Key, p => new List<int>(p.Value));
            var chosen = new List<int>();
            var order = new[] { 1, 2, 3, 4, 5, 6, 1, 2, 3, 4, 5, 6, 1, 2, 3, 4, 5, 6 };
            foreach (var region in order)
            {
                if (chosen.Count == GameRules.DailyQuestions) break;
                if (!pools.TryGetValue(region, out var pool) || pool.Count == 0) continue;
                var i = rng.Next(pool.Count);
                chosen.Add(pool[i]);
                pool.RemoveAt(i);
            }
            return chosen;
        }
    }
}
