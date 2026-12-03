using System;
using Eden.Core;
using UnityEngine;

namespace Eden.Game
{
    /// <summary>
    /// Connects the rules (Eden.Core.GameSession) to Unity. It sits on the "Game" object in the
    /// scene. The screens call its methods and listen to its events.
    ///
    /// Order of calls during play:
    ///   StartAdventure -> LevelStarted -> EnterLevel -> QuestionReady -> BeginQuestion
    ///   -> SubmitAnswer (or the time runs out) -> AnswerResolved -> Continue
    ///   -> QuestionReady again, or LevelCompleted -> NextLevel -> LevelStarted ...
    ///   After the Legend level NextLevel raises FinalStarted instead; from there the
    ///   final challenge screen (FinalUI) works with the Session directly.
    /// </summary>
    public class GameManager : MonoBehaviour
    {
        public static GameManager Instance { get; private set; }

        public GameSession Session { get; private set; }
        public bool IsPaused { get; private set; }

        public event Action<Difficulty> LevelStarted;       // show the level introduction
        public event Action<Question> QuestionReady;        // show the warning card for this question
        public event Action<float> TimerChanged;            // seconds left
        public event Action<AnswerResult> AnswerResolved;   // show Correct / Wrong and the bug counter
        public event Action<Difficulty> LevelCompleted;     // show the map reward
        public event Action<FinalChallenge> FinalStarted;   // show the Boss Bug's program
        public event Action<GameState> GameEnded;           // game over during the levels (5 bugs)

        private void Awake()
        {
            if (Instance != null && Instance != this)
            {
                Destroy(gameObject);
                return;
            }
            Instance = this;
            DontDestroyOnLoad(gameObject);

            // On a phone the screen must not dim or lock while the player reads a question.
            if (Application.isMobilePlatform) Screen.sleepTimeout = SleepTimeout.NeverSleep;
        }

        private void Update()
        {
            TestKeys();   // TEST ONLY - remove this line together with the TEST ONLY block below

            if (Session == null || IsPaused || Session.State != GameState.Playing) return;
            if (!Session.Timer.IsRunning) return;

            bool timeUp = Session.Timer.Tick(Time.deltaTime);
            if (TimerChanged != null) TimerChanged(Session.Timer.TimeLeft);
            if (timeUp && AnswerResolved != null) AnswerResolved(Session.TimeUp());
            else if (timeUp) Session.TimeUp();
        }

        /// <summary>Called after the player chooses a language.</summary>
        public bool StartAdventure(Language language)
        {
            var bank = QuestionLoader.Load(language);
            if (bank == null) return false;

            Session = new GameSession(bank);
            Session.Start();
            IsPaused = false;
            if (LevelStarted != null) LevelStarted(Session.Level);
            return true;
        }

        /// <summary>Called when the player leaves the level introduction.</summary>
        public void EnterLevel()
        {
            if (QuestionReady != null) QuestionReady(Session.CurrentQuestion);
        }

        /// <summary>Called when the player closes the warning card: the timer starts.</summary>
        public void BeginQuestion() { Session.BeginQuestion(); }

        public string UseHint() { return Session.UseHint(); }

        public void SubmitAnswer(int choiceIndex)
        {
            if (Session.State != GameState.Playing) return;
            var result = Session.SubmitAnswer(choiceIndex);
            if (AnswerResolved != null) AnswerResolved(result);
        }

        /// <summary>Called when the player has read the Correct / Wrong result.</summary>
        public void Continue()
        {
            switch (Session.State)
            {
                case GameState.Playing:
                    if (QuestionReady != null) QuestionReady(Session.CurrentQuestion);
                    break;
                case GameState.LevelComplete:
                    if (LevelCompleted != null) LevelCompleted(Session.Level);
                    break;
                case GameState.GameOver:
                    if (GameEnded != null) GameEnded(GameState.GameOver);
                    break;
            }
        }

        /// <summary>Called when the player closes the map reward.</summary>
        public void NextLevel()
        {
            if (GameRules.IsLastLevel(Session.Level))
            {
                Session.StartFinalChallenge();
                if (FinalStarted != null) FinalStarted(Session.Final);
            }
            else
            {
                Session.NextLevel();
                if (LevelStarted != null) LevelStarted(Session.Level);
            }
        }

        public FixResult SelectLine(int lineNumber) { return Session.SelectLine(lineNumber); }

        public FixResult SubmitFix(int lineNumber, int fixIndex) { return Session.SubmitFix(lineNumber, fixIndex); }

        public void PauseGame()
        {
            IsPaused = true;
            if (Session != null) Session.Timer.Pause();
        }

        public void ResumeGame()
        {
            IsPaused = false;
            if (Session != null && Session.State == GameState.Playing) Session.Timer.Resume();
        }

        /// <summary>Starts again from the Beginner level with the same language.</summary>
        public void RestartGame()
        {
            if (Session != null) StartAdventure(Session.Language);
        }

        /// <summary>The player went back to the main menu: the adventure is dropped.</summary>
        public void AbandonAdventure()
        {
            Session = null;
            IsPaused = false;
        }

        public void ExitGame() { Application.Quit(); }

        // ==================== TEST ONLY: remove before the game is released ====================
        //   F7  = skip to the next question screen (to look at every question quickly).
        //         On a question: it counts as correct and the next question opens at once.
        //         On a warning card or result: the waiting question opens at once.
        //         After the last question of a level the map is shown.
        //   F9  = finish the current level with every remaining answer correct (goes to the map)
        //   F8  = give a wrong answer to the question on screen (5 of them = game over)
        //   F10 = jump straight to the Boss Bug (finishes all remaining levels)
        //   F11 / F12 in the final program: solve it / lose it (in FinalUI, to watch the endings)
        // To remove: delete this block, the TestKeys() line at the top of Update(),
        // the TestShowQuestion line in QuestionUI.Start(),
        // and the TEST ONLY block in FinalUI.
        public event Action TestShowQuestion;   // QuestionUI opens the current question

        private void TestKeys()
        {
            if (Session == null || IsPaused || Session.State != GameState.Playing) return;

            if (Input.GetKeyDown(KeyCode.F7))
            {
                if (Session.Timer.IsRunning)   // the question is on screen: skip it
                    Session.SubmitAnswer(Session.CurrentQuestion.correctIndex);

                if (Session.State == GameState.Playing)
                {
                    if (TestShowQuestion != null) TestShowQuestion();
                }
                else if (Session.State == GameState.LevelComplete && LevelCompleted != null)
                {
                    LevelCompleted(Session.Level);
                }
            }
            else if (Input.GetKeyDown(KeyCode.F9))
            {
                TestFinishLevel();
                if (LevelCompleted != null) LevelCompleted(Session.Level);
            }
            else if (Input.GetKeyDown(KeyCode.F10))
            {
                TestFinishLevel();
                while (!GameRules.IsLastLevel(Session.Level))
                {
                    Session.NextLevel();
                    TestFinishLevel();
                }
                NextLevel();   // after Legend this starts the final challenge
            }
            else if (Input.GetKeyDown(KeyCode.F8) && Session.Timer.IsRunning)
            {
                var q = Session.CurrentQuestion;
                SubmitAnswer((q.correctIndex + 1) % q.choices.Length);
            }
        }

        private void TestFinishLevel()
        {
            while (Session.State == GameState.Playing)
                Session.SubmitAnswer(Session.CurrentQuestion.correctIndex);
        }
        // ==================== end of TEST ONLY ====================
    }
}
