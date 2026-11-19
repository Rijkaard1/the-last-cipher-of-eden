namespace Eden.Core
{
    /// <summary>
    /// Every number of the game rules in one place.
    /// Change a value here and the whole game follows it.
    /// </summary>
    public static class GameRules
    {
        // ---- Bug cell (the "lives" of the game)
        public const int MaxBugs = 5;               // 5 bugs = the girlfriend cannot be saved
        public const int StreakToRemoveBug = 3;     // 3 correct answers in a row remove 1 bug

        // ---- Final challenge
        public const int MaxFinalMistakes = 3;      // 3 mistakes are allowed, the 4th ends the game
        public const int FinalHints = 1;            // hints in the final challenge: each points to one wrong line

        public const int LevelCount = 4;

        /// <summary>Beginner 12, Amateur 10, Professional 8, Legend 5 (35 in total).</summary>
        public static int QuestionCount(Difficulty level)
        {
            switch (level)
            {
                case Difficulty.Beginner: return 12;
                case Difficulty.Amateur: return 10;
                case Difficulty.Professional: return 8;
                default: return 5;
            }
        }

        /// <summary>Seconds allowed for one question. Initial values, to be tuned in testing.</summary>
        public static float TimeLimit(Difficulty level)
        {
            switch (level)
            {
                case Difficulty.Beginner: return 40f;
                case Difficulty.Amateur: return 30f;
                case Difficulty.Professional: return 25f;
                default: return 20f;
            }
        }

        /// <summary>Hints exist only in the Professional and Legend levels.</summary>
        public static bool HintAllowed(Difficulty level)
        {
            return level == Difficulty.Professional || level == Difficulty.Legend;
        }

        public static bool IsLastLevel(Difficulty level)
        {
            return level == Difficulty.Legend;
        }
    }
}
