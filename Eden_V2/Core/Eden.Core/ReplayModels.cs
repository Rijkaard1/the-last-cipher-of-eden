using System.Collections.Generic;

namespace Eden.Core
{
    /// <summary>What the replay needs to know about a question of the bank (the server reads it from the database, the game from its files).</summary>
    public sealed class QuestionFacts
    {
        public int Id { get; set; }
        public int RegionId { get; set; }
        public bool IsOrderLines { get; set; }
        public int ChoiceCount { get; set; }
        public int CorrectIndex { get; set; }
        public int[]? CorrectOrder { get; set; }
    }

    public sealed class ProgramErrorFacts
    {
        public int Line { get; set; }
        public int FixCount { get; set; }
        public int CorrectFix { get; set; }
    }

    /// <summary>The program and repair choices resolved from the content bank.</summary>
    public sealed class ProgramFacts
    {
        public int Id { get; set; }
        public string Kind { get; set; } = "final";
        public int Difficulty { get; set; } = 1;
        public int LineCount { get; set; }
        public List<ProgramErrorFacts> Errors { get; set; } = new List<ProgramErrorFacts>();
    }

    /// <summary>One line of the answer log, with the question already looked up.</summary>
    public sealed class ReplayAnswer
    {
        public int Seq { get; set; }
        public QuestionFacts? Question { get; set; }
        public ProgramFacts? Program { get; set; }
        /// <summary>The choice of the player (0, 1, 2 ...), or -1 when the time ran out.</summary>
        public int GivenIndex { get; set; } = -1;
        /// <summary>For lines to put in order: the order of the player; null or empty when the time ran out.</summary>
        public int[]? GivenOrder { get; set; }
        /// <summary>For a repair attempt: the line that the player accused (1 = first line), and the fix chosen for it (-1 when none).</summary>
        public int ProgramLine { get; set; }
        public int ProgramFix { get; set; } = -1;
        public bool ProgramTimedOut { get; set; }
        public int TimeMs { get; set; }
        public bool UsedHint { get; set; }
        public string? PowerUp { get; set; }
    }

    public sealed class ReplayInput
    {
        public string Mode { get; set; } = "";
        public int RegionId { get; set; }
        public int Band { get; set; }
        /// <summary>What the game says happened: won, lost, finished or abandoned. The replay must end the same way.</summary>
        public string ClaimedResult { get; set; } = "";
        public int? ClaimedBugs { get; set; }
        /// <summary>The time between the start and the end of the run, in milliseconds.</summary>
        public long DurationMs { get; set; }
        /// <summary>Pop-up Flies that the game says were caught (Time Attack: 5 seconds each). The log of answers cannot prove them.</summary>
        public int ClaimedFlies { get; set; }
        /// <summary>Survival: how many different questions the pool has. A question may be asked again only after the whole pool was used.</summary>
        public int PoolSize { get; set; } = int.MaxValue;
        /// <summary>Daily, Duel and Class: how many questions the fixed set has (0 = the number of the mode: 10 for a Daily Challenge and a Duel). A run must answer all of them to be finished.</summary>
        public int ExpectedQuestions { get; set; }
        public List<ReplayAnswer> Answers { get; set; } = new List<ReplayAnswer>();
    }

    public sealed class AnswerOutcome
    {
        public int Seq { get; set; }
        public bool IsCorrect { get; set; }
        public bool TimedOut { get; set; }
        public int Points { get; set; }
        public bool BugAdded { get; set; }
    }

    public sealed class ReplayResult
    {
        public bool Accepted { get; set; } = true;
        /// <summary>The reason why the run is rejected (section 8.2 of the server design), or null.</summary>
        public string? RejectReason { get; set; }
        public int RejectSeq { get; set; }
        public string Result { get; set; } = "";
        public int Score { get; set; }
        public int Xp { get; set; }
        public int Coins { get; set; }
        public int BugsAtEnd { get; set; }
        public int CorrectAnswers { get; set; }
        public int WrongAnswers { get; set; }
        public int StagesCleared { get; set; }
        /// <summary>Stages in which all 6 answers were right.</summary>
        public int PerfectStages { get; set; }
        /// <summary>The longest run of correct answers in a row.</summary>
        public int LongestStreak { get; set; }
        /// <summary>Bugs that left the cage (3 correct in a row, or a general defeated): they count for the achievement Bug Hunter.</summary>
        public int BugsRemoved { get; set; }
        /// <summary>Hints used (free, or paid with the Extra Hint).</summary>
        public int HintsUsed { get; set; }
        /// <summary>Correct answers that took less than 3 seconds.</summary>
        public int FastCorrect { get; set; }
        public bool RegionCleared { get; set; }
        public bool GeneralDefeated { get; set; }
        public int FixerProgramsCompleted { get; set; }
        public int ScorpionProgramsCompleted { get; set; }
        public bool FinalProgramFixed { get; set; }
        public List<AnswerOutcome> Answers { get; } = new List<AnswerOutcome>();
        /// <summary>How many times each power-up was used, so the server can check that the player owns them.</summary>
        public Dictionary<string, int> PowerUpsUsed { get; } = new Dictionary<string, int>();
        /// <summary>The Pop-up Flies that count (the claim, cut to the limit).</summary>
        public int FliesCounted { get; set; }
        public bool FliesCapped { get; set; }
    }

    /// <summary>The reasons for rejection that the replay can give (the others are given by the server).</summary>
    public static class RejectReasons
    {
        public const string BadSequence = "bad_sequence";
        public const string TooManyAnswers = "too_many_answers";
        public const string WrongRegion = "wrong_region";
        public const string DuplicateQuestion = "duplicate_question";
        public const string TooFast = "too_fast";
        public const string TooSlow = "too_slow";
        public const string TimelineImpossible = "timeline_impossible";
        public const string ReplayMismatch = "replay_mismatch";
        public const string PowerUpNotAllowed = "power_up_not_allowed";
        public const string HintNotAllowed = "hint_not_allowed";
        public const string BadAnswer = "bad_answer";
        public const string ModeNotSupported = "mode_not_supported";
    }
}
