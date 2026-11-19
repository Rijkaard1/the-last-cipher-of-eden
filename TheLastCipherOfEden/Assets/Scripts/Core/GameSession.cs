using System;
using System.Collections.Generic;

namespace Eden.Core
{
    /// <summary>What happened after one answer. The screens read this to decide what to show.</summary>
    public class AnswerResult
    {
        public bool IsCorrect;
        public bool TimedOut;
        public int CorrectIndex;
        public string Explanation;
        public bool BugAdded;
        public bool BugRemoved;
        public int BugCount;
        public bool LevelCompleted;
        public bool GameOver;
    }

    /// <summary>
    /// One adventure from the language choice to the ending. This class holds the rules only:
    /// it knows nothing about screens, sounds or Unity, so it can be tested on its own.
    ///
    /// Flow: Start -> (question, answer) x N -> LevelComplete -> NextLevel ... ->
    ///       after Legend: StartFinalChallenge -> SubmitFix ... -> Victory or BadEnding.
    /// 5 bugs at any time -> GameOver.
    /// </summary>
    public class GameSession
    {
        private readonly QuestionBank bank;
        private List<Question> levelQuestions;
        private int questionIndex;
        private bool hintUsed;

        public BugCell Cell { get; private set; }
        public CountdownTimer Timer { get; private set; }
        public FinalChallenge Final { get; private set; }

        public GameState State { get; private set; }
        public Difficulty Level { get; private set; }
        public int CorrectAnswers { get; private set; }
        public int WrongAnswers { get; private set; }

        public GameSession(QuestionBank bank)
        {
            if (bank == null) throw new ArgumentNullException("bank");
            this.bank = bank;
            Cell = new BugCell();
            Timer = new CountdownTimer();
            State = GameState.NotStarted;
        }

        public Language Language { get { return bank.Language; } }

        // ------------------------------------------------------------ levels

        /// <summary>Begins the adventure at the Beginner level with an empty cell.</summary>
        public void Start()
        {
            Cell.Reset();
            CorrectAnswers = 0;
            WrongAnswers = 0;
            Final = null;
            LoadLevel(Difficulty.Beginner);
        }

        private void LoadLevel(Difficulty level)
        {
            Level = level;
            levelQuestions = bank.DrawLevel(level);
            questionIndex = 0;
            hintUsed = false;
            State = GameState.Playing;
        }

        /// <summary>After the map reward: go on to the next level. Bugs stay in the cell.</summary>
        public void NextLevel()
        {
            Require(GameState.LevelComplete);
            if (GameRules.IsLastLevel(Level))
                throw new InvalidOperationException("Legend is the last level. Call StartFinalChallenge().");
            LoadLevel(Level + 1);
        }

        // ------------------------------------------------------------ questions

        public Question CurrentQuestion
        {
            get { return State == GameState.Playing ? levelQuestions[questionIndex] : null; }
        }

        /// <summary>1 for the first question of the level.</summary>
        public int QuestionNumber { get { return questionIndex + 1; } }
        public int QuestionsInLevel { get { return GameRules.QuestionCount(Level); } }
        public float TimeLimit { get { return GameRules.TimeLimit(Level); } }
        public bool HintAvailable { get { return GameRules.HintAllowed(Level) && !hintUsed; } }

        /// <summary>Call when the player closes the warning card and the question appears.</summary>
        public void BeginQuestion()
        {
            Require(GameState.Playing);
            Timer.Start(TimeLimit);
        }

        /// <summary>The hint of the current question, or null when no hint is allowed.</summary>
        public string UseHint()
        {
            Require(GameState.Playing);
            if (!GameRules.HintAllowed(Level)) return null;
            hintUsed = true;
            return CurrentQuestion.hint;
        }

        public AnswerResult SubmitAnswer(int choiceIndex)
        {
            Require(GameState.Playing);
            return Resolve(CurrentQuestion.CheckAnswer(choiceIndex), false);
        }

        /// <summary>Time ran out: it counts as a wrong answer.</summary>
        public AnswerResult TimeUp()
        {
            Require(GameState.Playing);
            return Resolve(false, true);
        }

        private AnswerResult Resolve(bool correct, bool timedOut)
        {
            Timer.Stop();
            var q = CurrentQuestion;
            var result = new AnswerResult
            {
                IsCorrect = correct,
                TimedOut = timedOut,
                CorrectIndex = q.correctIndex,
                Explanation = q.explanation
            };

            if (correct)
            {
                CorrectAnswers++;
                result.BugRemoved = Cell.AddCorrect();
            }
            else
            {
                WrongAnswers++;
                Cell.AddBug();
                result.BugAdded = true;
            }
            result.BugCount = Cell.BugCount;

            if (Cell.IsFull)
            {
                State = GameState.GameOver;
                result.GameOver = true;
                return result;
            }

            questionIndex++;
            hintUsed = false;
            if (questionIndex >= levelQuestions.Count)
            {
                State = GameState.LevelComplete;
                result.LevelCompleted = true;
            }
            return result;
        }

        // ------------------------------------------------------------ final challenge

        /// <summary>After the Legend level: the Boss Bug hands over the broken program.</summary>
        public void StartFinalChallenge()
        {
            Require(GameState.LevelComplete);
            if (!GameRules.IsLastLevel(Level))
                throw new InvalidOperationException("The final challenge comes after the Legend level.");
            Final = new FinalChallenge(bank.FinalChallengeData);
            State = GameState.FinalChallenge;
        }

        /// <summary>The player clicks a line they think is wrong. A line with no error adds a bug.</summary>
        public FixResult SelectLine(int lineNumber)
        {
            Require(GameState.FinalChallenge);
            return AfterFix(Final.SelectLine(lineNumber));
        }

        /// <summary>The final-challenge hint: a line that still has an error, with its clue. Null when none is left.</summary>
        public ProgramError UseFinalHint()
        {
            Require(GameState.FinalChallenge);
            return Final.UseHint();
        }

        /// <summary>The player picks a fix for a wrong line.</summary>
        public FixResult SubmitFix(int lineNumber, int fixIndex)
        {
            Require(GameState.FinalChallenge);
            return AfterFix(Final.CheckFix(lineNumber, fixIndex));
        }

        /// <summary>
        /// Accusing a line that has no error puts a bug in the cell. 5 bugs is game over,
        /// here as everywhere else.
        /// </summary>
        private FixResult AfterFix(FixResult result)
        {
            if (result == FixResult.LineIsFine) Cell.AddBug();

            if (Cell.IsFull) State = GameState.GameOver;
            else if (Final.IsFailed) State = GameState.BadEnding;
            else if (Final.IsAllFixed) State = GameState.Victory;
            return result;
        }

        private void Require(GameState expected)
        {
            if (State != expected)
                throw new InvalidOperationException("This needs the state " + expected + " but the game is in " + State + ".");
        }
    }
}
