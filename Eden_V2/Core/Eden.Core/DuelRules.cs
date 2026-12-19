using System;
using System.Collections.Generic;

namespace Eden.Core
{
    /// <summary>One side of a finished Duel: the score, then the total time of the answers decides.</summary>
    public readonly struct DuelSide
    {
        public DuelSide(int score, long totalTimeMs) { Score = score; TotalTimeMs = totalTimeMs; }
        public int Score { get; }
        public long TotalTimeMs { get; }
    }

    /// <summary>How a Duel ended, from the side of the challenger.</summary>
    public enum DuelOutcome { ChallengerWins, OpponentWins, Draw }

    /// <summary>The rules of a Duel (section 12.2 of the server design): who wins, the Elo step, and how Rook plays his side of a ghost Duel.</summary>
    public static class DuelRules
    {
        /// <summary>The higher score wins; with the same score the shorter total time wins; the same score and the same time is a draw.</summary>
        public static DuelOutcome Decide(DuelSide challenger, DuelSide opponent)
        {
            if (challenger.Score != opponent.Score) return challenger.Score > opponent.Score ? DuelOutcome.ChallengerWins : DuelOutcome.OpponentWins;
            if (challenger.TotalTimeMs != opponent.TotalTimeMs) return challenger.TotalTimeMs < opponent.TotalTimeMs ? DuelOutcome.ChallengerWins : DuelOutcome.OpponentWins;
            return DuelOutcome.Draw;
        }

        /// <summary>The chance (0 to 1) that the first player wins against the second, from the two ratings.</summary>
        public static double Expected(int rating, int opponentRating) => 1.0 / (1.0 + Math.Pow(10.0, (opponentRating - rating) / 400.0));

        /// <summary>
        /// The change of the rating of the challenger: round(24 x (result - expected)), the result being 1, 0.5 or 0. The opponent's change is the same number with
        /// the other sign. Half a point is rounded away from zero.
        /// </summary>
        public static int RatingChange(DuelOutcome outcome, int challengerRating, int opponentRating)
        {
            var result = outcome == DuelOutcome.ChallengerWins ? 1.0 : outcome == DuelOutcome.Draw ? 0.5 : 0.0;
            return (int)Math.Round(GameRules.DuelEloFactor * (result - Expected(challengerRating, opponentRating)), MidpointRounding.AwayFromZero);
        }

        /// <summary>A rating after a change; it stays between 0 and 4000.</summary>
        public static int Apply(int rating, int change) => Math.Max(0, Math.Min(GameRules.DuelMaxRating, rating + change));

        /// <summary>
        /// The chance, in percent, that Rook answers a question right: 55 at the rating 800, 70 at 1000 and 85 at 1300, in a straight line between them, and
        /// 55 below 800 and 85 above 1300.
        /// </summary>
        public static int GhostCorrectPercent(int rating)
        {
            if (rating <= 800) return 55;
            if (rating >= 1300) return 85;
            if (rating <= 1000) return 55 + (rating - 800) * 15 / 200;
            return 70 + (rating - 1000) * 15 / 300;
        }

        /// <summary>
        /// Rook's side of a Duel. He plays the same questions with the seed of the Duel: each answer is right with the chance of the rating, he takes 10 seconds
        /// for every question, and his points are those of a player who answers in 10 seconds. Not stored: it can be played again at any time and always gives the same numbers.
        /// </summary>
        /// <param name="regionOfQuestion">The region (1 to 6) of each question, in the order of the Duel.</param>
        public static DuelSide PlayGhost(IReadOnlyList<int> regionOfQuestion, long seed, int challengerRating)
        {
            var rng = new SeededRandom(seed ^ 0x526F6F6B);   // "Rook"
            var chance = GhostCorrectPercent(challengerRating);
            var score = 0;
            var streak = 0;
            foreach (var regionId in regionOfQuestion)
            {
                var correct = rng.Next(100) < chance;
                if (!correct) { streak = 0; continue; }
                streak++;
                var region = Regions.Get(regionId);
                score += Scoring.AnswerPoints(region.TimeLimitMs, GameRules.GhostAnswerMs, region.MultiplierTenths, streak);
            }
            return new DuelSide(score, (long)regionOfQuestion.Count * GameRules.GhostAnswerMs);
        }
    }
}
