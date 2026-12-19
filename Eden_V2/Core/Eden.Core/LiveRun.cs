using System;
using System.Collections.Generic;
using System.Linq;

namespace Eden.Core
{
    /// <summary>The state of a run that is being played, as the game shows it (score, Bugs, streak). It is the state that the server will calculate from the same answers.</summary>
    public sealed class LiveSnapshot
    {
        public int Score { get; set; }
        public int Xp { get; set; }
        public int Coins { get; set; }
        public int Bugs { get; set; }
        public int Streak { get; set; }
        public int LongestStreak { get; set; }
        public int CorrectAnswers { get; set; }
        public int WrongAnswers { get; set; }
        public int StagesCleared { get; set; }
        public int FixerProgramsCompleted { get; set; }
        public int ScorpionProgramsCompleted { get; set; }
        /// <summary>won, lost, finished or abandoned (abandoned while the run goes on).</summary>
        public string Result { get; set; } = "abandoned";
        /// <summary>The run is over (the region was cleared, or the fifth Bug came): no more answers are taken.</summary>
        public bool Ended { get; set; }
        /// <summary>The answer that was just offered was refused (for example too_fast), and was not added. Null when it was taken.</summary>
        public string? Refused { get; set; }
        public bool LastCorrect { get; set; }

        public LiveSnapshot Clone() => (LiveSnapshot)MemberwiseClone();
    }

    /// <summary>
    /// A run that is played now, answer by answer. It does not calculate anything of its own: after every answer it plays the whole log again with <see cref="RunReplay"/>, the
    /// same code that the server uses, so the score that the game shows is the score that the server will give (and a change of the rules cannot make them differ).
    /// A run has at most a few hundred answers, so playing it again is cheap.
    /// </summary>
    public sealed class LiveRun
    {
        private readonly List<ReplayAnswer> _answers = new List<ReplayAnswer>();
        private LiveSnapshot _snapshot;

        public LiveRun(string mode, int regionId, int band = 0)
        {
            Mode = mode; RegionId = regionId; Band = band;
            _snapshot = Compute(_answers);
        }

        public string Mode { get; }
        public int RegionId { get; }
        public int Band { get; }
        public IReadOnlyList<ReplayAnswer> Answers => _answers;
        public LiveSnapshot Snapshot => _snapshot;
        public int Count => _answers.Count;

        private ReplayInput Input(IReadOnlyList<ReplayAnswer> answers, string claimed) => new ReplayInput
        {
            Mode = Mode, RegionId = RegionId, Band = Band, ClaimedResult = claimed,
            DurationMs = answers.Sum(a => (long)a.TimeMs) + GameRules.TimelineSlackMs,   // the clock of the run is not known here: the answers cannot take longer than the run
            Answers = answers.ToList(),
        };

        private LiveSnapshot Compute(IReadOnlyList<ReplayAnswer> answers)
        {
            var result = RunReplay.Run(Input(answers, "abandoned"));
            // a run that is going on is "abandoned" until it ends; the replay then says replay_mismatch against that claim, and its numbers are the ones that we want
            var streak = 0;
            for (var i = result.Answers.Count - 1; i >= 0 && result.Answers[i].IsCorrect; i--) streak++;
            var ended = result.Result is "won" or "lost" or "finished";
            return new LiveSnapshot
            {
                Score = result.Score, Xp = result.Xp, Coins = result.Coins, Bugs = result.BugsAtEnd, Streak = streak, LongestStreak = result.LongestStreak,
                CorrectAnswers = result.CorrectAnswers, WrongAnswers = result.WrongAnswers, StagesCleared = result.StagesCleared, Result = result.Result == "" ? "abandoned" : result.Result, Ended = ended,
                FixerProgramsCompleted = result.FixerProgramsCompleted,
                ScorpionProgramsCompleted = result.ScorpionProgramsCompleted,
                LastCorrect = result.Answers.Count > 0 && result.Answers[result.Answers.Count - 1].IsCorrect,
            };
        }

        /// <summary>
        /// Adds the answer to a multiple-choice question (<paramref name="givenIndex"/> -1 when the time ran out) or to lines to put in order (<paramref name="givenOrder"/>).
        /// An answer that the rules would refuse (under 0.3 s, after the time limit plus 3 s, a choice that does not exist) is not added; <see cref="LiveSnapshot.Refused"/> says why.
        /// </summary>
        public LiveSnapshot Answer(QuestionFacts question, int givenIndex, int timeMs, int[]? givenOrder = null, bool usedHint = false, string? powerUp = null)
        {
            return Add(new ReplayAnswer { Question = question, GivenIndex = givenIndex, GivenOrder = givenOrder, TimeMs = timeMs, UsedHint = usedHint, PowerUp = powerUp });
        }

        /// <summary>Submit the one-based line and zero-based fix, or -1 for a click on a sound line.</summary>
        public LiveSnapshot Repair(ProgramFacts program, int line, int fix, int timeMs, bool usedHint = false, string? powerUp = null) =>
            Add(new ReplayAnswer { Program = program, ProgramLine = line, ProgramFix = fix, TimeMs = timeMs, UsedHint = usedHint, PowerUp = powerUp });

        /// <summary>Record the remaining elapsed time since the last attempt when a Scorpion clock expires.</summary>
        public LiveSnapshot TimeoutProgram(ProgramFacts program, int timeMs) =>
            Add(new ReplayAnswer { Program = program, ProgramTimedOut = true, TimeMs = timeMs });

        private LiveSnapshot Add(ReplayAnswer answer)
        {
            if (_snapshot.Ended) return With(_snapshot, RejectReasons.TooManyAnswers);
            answer.Seq = _answers.Count + 1;
            var next = new List<ReplayAnswer>(_answers) { answer };
            var check = RunReplay.Run(Input(next, "abandoned"));
            if (!check.Accepted && check.RejectReason != RejectReasons.ReplayMismatch) return With(_snapshot, check.RejectReason);
            _answers.Add(answer);
            _snapshot = Compute(_answers);
            return _snapshot;
        }

        private static LiveSnapshot With(LiveSnapshot s, string? refused)
        {
            var copy = s.Clone();
            copy.Refused = refused;
            return copy;
        }

        /// <summary>The run as it goes to the server (and to the check of the game's own tests): the answers, and the result that the replay gave.</summary>
        public ReplayInput ToInput(long durationMs) => new ReplayInput
        {
            Mode = Mode, RegionId = RegionId, Band = Band, ClaimedResult = _snapshot.Result, ClaimedBugs = _snapshot.Bugs, DurationMs = durationMs, Answers = _answers.ToList(),
        };
    }
}
