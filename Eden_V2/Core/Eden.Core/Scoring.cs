using System;

namespace Eden.Core
{
    /// <summary>
    /// Every formula of score, XP and coins, with whole numbers only (rounding half up), so that the game and the server always get the same result.
    /// Times are in milliseconds; the difficulty multiplier is in tenths.
    /// </summary>
    public static class Scoring
    {
        /// <summary>round(50 x time left / time limit).</summary>
        public static int TimeBonus(int limitMs, int timeMs)
        {
            if (limitMs <= 0) return 0;
            var left = Math.Max(0, limitMs - timeMs);
            return (100 * left + limitMs) / (2 * limitMs);
        }

        /// <summary>
        /// The points of a correct answer: round((100 + time bonus) x multiplier) + the streak bonus.
        /// <paramref name="streakAfter"/> is the length of the streak counting this answer (the first correct answer after a wrong one is 1),
        /// so the bonus is 10, 20, 30, 40 and then 50 at most.
        /// </summary>
        public static int AnswerPoints(int limitMs, int timeMs, int multiplierTenths, int streakAfter)
        {
            var basePoints = ((100 + TimeBonus(limitMs, timeMs)) * multiplierTenths + 5) / 10;
            return basePoints + Math.Min(GameRules.StreakBonusStep * streakAfter, GameRules.StreakBonusMax);
        }

        /// <summary>The XP of a correct answer: round(10 x multiplier) + round(5 x time left / time limit).</summary>
        public static int AnswerXp(int limitMs, int timeMs, int multiplierTenths)
        {
            var speed = 0;
            if (limitMs > 0)
            {
                var left = Math.Max(0, limitMs - timeMs);
                speed = (10 * left + limitMs) / (2 * limitMs);
            }
            return multiplierTenths + speed;
        }

        /// <summary>The coins of a correct answer: 2, or 3 if it took less than half of the time.</summary>
        public static int AnswerCoins(int limitMs, int timeMs) => limitMs > 0 && timeMs * 2 < limitMs ? 3 : 2;

        /// <summary>
        /// The coins of the Daily Challenge: 50, and 10 more for every earlier day of the streak, up to +70. <paramref name="streakDays"/> is the number of days in a row
        /// counting today, so the first day gives 50, the second 60 and the eighth day and later 120.
        /// </summary>
        public static int DailyCoins(int streakDays) =>
            GameRules.DailyCoins + Math.Min(GameRules.DailyStreakCoinsStep * Math.Max(0, streakDays - 1), GameRules.DailyStreakCoinsMax);

        /// <summary>The score of the leaderboard of Survival: the number of questions answered, then the points.</summary>
        public static int SurvivalBoardScore(int answers, int points) => answers * 1_000_000 + Math.Min(points, 999_999);
    }
}
