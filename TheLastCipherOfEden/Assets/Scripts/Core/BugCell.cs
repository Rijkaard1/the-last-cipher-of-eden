namespace Eden.Core
{
    /// <summary>
    /// The girlfriend's cell. Bugs are the "lives" of the game:
    /// a wrong answer adds a bug, 3 correct answers in a row remove one,
    /// and 5 bugs mean she cannot be saved.
    /// </summary>
    public class BugCell
    {
        public int BugCount { get; private set; }
        public int CorrectStreak { get; private set; }
        public int MaxBugs { get { return GameRules.MaxBugs; } }

        public bool IsFull
        {
            get { return BugCount >= GameRules.MaxBugs; }
        }

        /// <summary>Called for a wrong answer or when the time runs out.</summary>
        public void AddBug()
        {
            if (BugCount < GameRules.MaxBugs) BugCount++;
            CorrectStreak = 0;
        }

        /// <summary>
        /// Called for a correct answer. Returns true when this answer removed a bug.
        /// The streak only counts while there is a bug to remove.
        /// </summary>
        public bool AddCorrect()
        {
            if (BugCount == 0)
            {
                CorrectStreak = 0;
                return false;
            }

            CorrectStreak++;
            if (CorrectStreak < GameRules.StreakToRemoveBug) return false;

            BugCount--;
            CorrectStreak = 0;
            return true;
        }

        public void Reset()
        {
            BugCount = 0;
            CorrectStreak = 0;
        }
    }
}
