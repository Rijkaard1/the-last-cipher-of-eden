using System;
using System.Collections.Generic;
using System.Linq;
using Eden.Client;
using Eden.Core;

namespace Eden.Game
{
    /// <summary>What the player is shown after an answer.</summary>
    public sealed class AnswerFeedback
    {
        public bool Correct { get; set; }
        public bool TimedOut { get; set; }
        public int RightIndex { get; set; }
        public string Explanation { get; set; } = "";
        public LiveSnapshot Snapshot { get; set; } = new LiveSnapshot();
        public int PointsGained { get; set; }
    }

    /// <summary>
    /// One stage of the Story in chapter 1: six questions in two gates of three (section 3 of the Game Design Document). The answers go into a <see cref="LiveRun"/>, which
    /// is the replay that the server uses, so the score on the screen is the score that the server will give. Plain C#: no Unity code, so it is tested without a scene.
    /// </summary>
    public sealed class StageSession
    {
        public const int Gates = 2;
        public const int QuestionsPerGate = GameRules.QuestionsPerStage / Gates;

        private readonly List<QuestionBank.Entry> _questions;
        private readonly LiveRun _run;
        private readonly string _language;

        public StageSession(QuestionBank bank, int regionId, Random random)
        {
            Region = Regions.Get(regionId);
            _language = bank.Language;
            // the six questions are drawn from the chapter; the order is mixed so that a second play is not the same
            var pool = bank.Region(regionId).Where(e => e.HasChoices).OrderBy(_ => random.Next()).Take(GameRules.QuestionsPerStage).ToList();
            if (pool.Count < GameRules.QuestionsPerStage) throw new InvalidOperationException($"Chapter {regionId} has {pool.Count} questions with choices; a stage needs {GameRules.QuestionsPerStage}.");
            _questions = pool;
            _run = new LiveRun(GameRules.Story, regionId);
        }

        public RegionRule Region { get; }
        public int Answered => _run.Count;
        public int Total => _questions.Count;
        public bool Complete => Answered == Total || _run.Snapshot.Ended;
        public LiveSnapshot Snapshot => _run.Snapshot;
        public QuestionBank.Entry? Current => Answered < Total && !_run.Snapshot.Ended ? _questions[Answered] : null;
        public int GateOfCurrent => Answered / QuestionsPerGate;
        public int NumberInGate => Answered % QuestionsPerGate + 1;
        /// <summary>The first question of the next gate has not been asked yet: the gate is between two parts.</summary>
        public bool AtGateBoundary => Answered % QuestionsPerGate == 0;
        public int TimeLimitMs => Region.TimeLimitMs;
        /// <summary>The question that was answered last (the screen still shows it while the feedback is shown), and what was chosen.</summary>
        public QuestionBank.Entry? Last => Answered > 0 ? _questions[Answered - 1] : null;
        public int LastChoice { get; private set; } = -1;

        /// <summary>The player chose an answer (0 to 3), or the time ran out (-1). <paramref name="timeMs"/> is the time since the question was shown.</summary>
        public AnswerFeedback Answer(int choice, int timeMs)
        {
            var entry = Current ?? throw new InvalidOperationException("There is no question to answer.");
            var before = _run.Snapshot.Score;
            LastChoice = choice;
            var snapshot = _run.Answer(entry.Facts, choice, Math.Min(timeMs, TimeLimitMs));
            if (snapshot.Refused != null) throw new InvalidOperationException("The answer was refused: " + snapshot.Refused);
            return new AnswerFeedback
            {
                Correct = snapshot.LastCorrect, TimedOut = choice < 0, RightIndex = entry.Facts.CorrectIndex, Explanation = entry.File.Explanation,
                Snapshot = snapshot, PointsGained = snapshot.Score - before,
            };
        }

        /// <summary>The run as the server wants it. Nothing in it says which answers were right or what they scored.</summary>
        public RunSubmission ToSubmission(DateTimeOffset startedAt, DateTimeOffset finishedAt, int? contentVersion)
        {
            var snapshot = _run.Snapshot;
            return new RunSubmission
            {
                Mode = GameRules.Story, Language = _language, RegionId = Region.Id, StartedAt = startedAt, FinishedAt = finishedAt, Result = snapshot.Result,
                BugsAtEnd = snapshot.Bugs, ClientScore = snapshot.Score, ContentVersion = contentVersion,
                Answers = _run.Answers.Select(a => new AnswerSubmission
                {
                    Seq = a.Seq, QuestionId = a.Question!.Id, Given = a.GivenIndex < 0 ? null : (object)a.GivenIndex, TimeMs = a.TimeMs, UsedHint = a.UsedHint,
                }).ToList(),
            };
        }
    }
}
