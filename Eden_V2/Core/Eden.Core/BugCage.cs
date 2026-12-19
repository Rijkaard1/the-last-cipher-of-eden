namespace Eden.Core
{
    /// <summary>
    /// The cage of Bugs: the "lives" of the game. A wrong answer adds a Bug, 3 correct answers in a row remove one (only while there is a Bug),
    /// and 5 Bugs end the run. The Shield blocks the next Bug. (The rules of version 1, kept.)
    /// </summary>
    public sealed class BugCage
    {
        public int Bugs { get; private set; }

        /// <summary>The correct answers in a row that count towards removing a Bug.</summary>
        public int RemovalStreak { get; private set; }

        public bool IsFull => Bugs >= GameRules.MaxBugs;

        /// <summary>A wrong answer or a time that ran out. Returns true when a Bug went into the cage (false: the Shield blocked it, or the cage is full).</summary>
        public bool AddWrong(bool shield, bool streakSaver)
        {
            if (!streakSaver) RemovalStreak = 0;
            if (shield || IsFull) return false;
            Bugs++;
            return true;
        }

        /// <summary>A correct answer. Returns true when it removed a Bug.</summary>
        public bool AddCorrect()
        {
            if (Bugs == 0) { RemovalStreak = 0; return false; }
            RemovalStreak++;
            if (RemovalStreak < GameRules.StreakToRemoveBug) return false;
            Bugs--;
            RemovalStreak = 0;
            return true;
        }

        public void Remove(int count)
        {
            Bugs -= count;
            if (Bugs < 0) Bugs = 0;
        }
    }
}
