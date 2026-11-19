using System;
using System.Collections.Generic;

namespace Eden.Core
{
    /// <summary>Holds all questions of the chosen language and hands them out level by level.</summary>
    public class QuestionBank
    {
        private readonly QuestionSet set;
        private readonly Random random;

        public QuestionBank(QuestionSet set, int? seed = null)
        {
            if (set == null) throw new ArgumentNullException("set");
            this.set = set;
            random = seed.HasValue ? new Random(seed.Value) : new Random();
        }

        public Language Language
        {
            get { return (Language)Enum.Parse(typeof(Language), set.language, true); }
        }

        public FinalChallengeData FinalChallengeData
        {
            get { return set.finalChallenge; }
        }

        /// <summary>All questions written for one level, in file order.</summary>
        public List<Question> GetAll(Difficulty level)
        {
            var result = new List<Question>();
            foreach (var q in set.questions)
                if (q.Difficulty == level) result.Add(q);
            return result;
        }

        /// <summary>
        /// The questions for one play of a level: shuffled, and cut to the number the
        /// rules ask for (12, 10, 8 or 5). If the file has extra questions, each play
        /// gets a different mix.
        /// </summary>
        public List<Question> DrawLevel(Difficulty level)
        {
            var pool = GetAll(level);
            int needed = GameRules.QuestionCount(level);
            if (pool.Count < needed)
                throw new InvalidOperationException(
                    set.language + " has only " + pool.Count + " " + level + " questions, " + needed + " are needed.");

            for (int i = pool.Count - 1; i > 0; i--)
            {
                int j = random.Next(i + 1);
                var tmp = pool[i];
                pool[i] = pool[j];
                pool[j] = tmp;
            }
            return pool.GetRange(0, needed);
        }
    }
}
