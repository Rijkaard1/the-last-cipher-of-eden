using System;
using System.Collections.Generic;

namespace Eden.Core
{
    /// <summary>The level and the rank of a player, and the modes that are open.</summary>
    public static class Progression
    {
        /// <summary>XP needed to go from level L to level L + 1 (the same as the database function xp_for_next_level).</summary>
        public static int XpForNextLevel(int level) => 100 + 50 * (level - 1);

        /// <summary>
        /// Adds XP. The XP of a player is the XP inside the current level (it starts again from the rest at every level-up), so the profile can show
        /// a progress bar with <see cref="XpForNextLevel"/>. At level 50 the XP stays 0.
        /// </summary>
        public static void AddXp(int level, int xp, int gained, out int newLevel, out int newXp)
        {
            newLevel = level;
            newXp = xp + gained;
            while (newLevel < GameRules.MaxLevel && newXp >= XpForNextLevel(newLevel))
            {
                newXp -= XpForNextLevel(newLevel);
                newLevel++;
            }
            if (newLevel >= GameRules.MaxLevel) newXp = 0;
        }

        /// <summary>
        /// The rank (1 to 8: Beginner ... Legend) after a run. Winning region 1 to 6 of the Story gives rank 2 to 7; winning the finale gives
        /// rank 8. The rank never goes down.
        /// </summary>
        public static int RankAfter(int currentRank, string mode, int regionId, string result)
        {
            if (mode != GameRules.Story || result != "won") return currentRank;
            var earned = regionId >= 1 && regionId <= 6 ? regionId + 1 : regionId == 7 ? 8 : 1;
            return Math.Max(currentRank, earned);
        }

        /// <summary>
        /// The modes that a player may play, from the Story regions that were won. Story, Practice, Daily Challenge and Class Mode are open at the start;
        /// Time Attack opens when chapter 2 is finished, Code Fixer after chapter 3, Duel after 4, Survival after 5, Boss Rush when the Overlord is defeated.
        /// </summary>
        public static IReadOnlyList<string> UnlockedModes(ISet<int> wonRegions, bool unlockAll)
        {
            var modes = new List<string> { "story", "practice" };
            if (unlockAll || wonRegions.Contains(2)) modes.Add("time_attack");
            if (unlockAll || wonRegions.Contains(5)) modes.Add("survival");
            if (unlockAll || wonRegions.Contains(7)) modes.Add("boss_rush");
            if (unlockAll || wonRegions.Contains(3)) modes.Add(GameRules.CodeFixer);
            modes.Add("daily");
            if (unlockAll || wonRegions.Contains(4)) modes.Add("duel");
            modes.Add("class");
            return modes;
        }
    }
}
