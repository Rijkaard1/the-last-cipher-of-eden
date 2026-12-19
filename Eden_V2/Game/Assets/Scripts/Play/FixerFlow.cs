using System;
using System.Threading.Tasks;
using Eden.Client;
using Eden.Core;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Eden.Game
{
    public enum FixerStep
    {
        /// <summary>The mode is not open: the player is walking in the village.</summary>
        Off,
        /// <summary>The program is on the screen and the player selects a line.</summary>
        Lines,
        /// <summary>A line with an error is selected and the player chooses one of its four fixes.</summary>
        Fixes,
        /// <summary>The result of an attempt is shown: an explanation, or the reason why the run ended.</summary>
        Feedback,
        /// <summary>The run is over and its result is shown.</summary>
        Done,
    }

    public enum NoticeTone { Neutral, Good, Bad }

    /// <summary>
    /// The mode Code Fixer in the game: it joins <see cref="FixerSession"/> (the rules, in Eden.Core) to the screen (<see cref="FixerUI"/>), the keys and the online service. The public
    /// methods are what the keys and buttons call, and what the tests call. The key C in the village opens it; Esc leaves it (a run that has begun is kept as an abandoned run).
    /// </summary>
    public sealed class FixerFlow : MonoBehaviour
    {
        public GameFlow Flow = null!;

        public FixerSession? Session { get; private set; }
        public FixerStep Step { get; private set; } = FixerStep.Off;
        public FixerFeedback? LastFeedback { get; private set; }
        /// <summary>A short line under the program: why the last attempt failed, or what to do next. Formal English.</summary>
        public string Notice { get; private set; } = "";
        /// <summary>How the screen colours the notice: red for a mistake, green for a repair.</summary>
        public NoticeTone Tone { get; private set; } = NoticeTone.Neutral;
        /// <summary>The line that the arrow keys have reached (counted from 1).</summary>
        public int CursorLine { get; private set; } = 1;
        public RunSubmission? Submission { get; private set; }
        public RunResult? ServerResult { get; private set; }
        public bool ServerTried { get; private set; }
        public bool LeftEarly { get; private set; }

        public event Action? Changed;

        private float _lastAttemptAt;
        private DateTimeOffset _startedAt;

        public static FixerFlow Create(GameFlow flow)
        {
            var fixer = flow.gameObject.AddComponent<FixerFlow>();
            fixer.Flow = flow;
            FixerUI.Create(fixer);
            return fixer;
        }

        private float Now => Flow.Clock();

        /// <summary>Opens Code Fixer from the village: a new run of ten programs.</summary>
        public bool Begin()
        {
            if (Step != FixerStep.Off || Flow.State != FlowState.Exploring || Flow.Bank == null) return false;
            if (Flow.Bank.FixerPrograms.Count < GameRules.FixerPrograms)
            {
                // the question file in StreamingAssets is older than the programs: the menu Eden, Sync shared files copies the new one
                Debug.LogWarning($"Code Fixer needs {GameRules.FixerPrograms} programs, and the question file has {Flow.Bank.FixerPrograms.Count}. Use the menu Eden, Sync shared files.");
                return false;
            }
            StartRun();
            Flow.EnterFixer();
            Notify();
            return true;
        }

        private void StartRun()
        {
            Session = new FixerSession(Flow.Bank!, new System.Random());
            LastFeedback = null; Submission = null; ServerResult = null; ServerTried = false; LeftEarly = false;
            _startedAt = DateTimeOffset.UtcNow;
            ShowProgram();
        }

        private void ShowProgram()
        {
            Step = FixerStep.Lines;
            Notice = "Select the line that has an error."; Tone = NoticeTone.Neutral;
            _lastAttemptAt = Now;
            CursorLine = FirstSelectable(1, 1);
        }

        /// <summary>The player selects a line, by a click or by the cursor. A line that has an error opens its four fixes. A line that has no error is a mistake.</summary>
        public bool SelectLine(int line)
        {
            var session = Session;
            if (session == null || Step is not (FixerStep.Lines or FixerStep.Fixes) || !session.CanSelect(line)) return false;
            var faulty = session.Current.IsFaulty(line);
            var ms = Mathf.RoundToInt((Now - _lastAttemptAt) * 1000f);
            if (!faulty && ms < GameRules.MinAnswerMs) return false;   // nobody can read a program and answer in 0.3 seconds: the click is ignored
            CursorLine = line;
            var feedback = session.SelectLine(line, ms);
            if (feedback == null)
            {
                Step = FixerStep.Fixes;
                Notice = $"Choose the right replacement for line {line}."; Tone = NoticeTone.Neutral;
            }
            else
            {
                _lastAttemptAt = Now;
                Attempted(feedback);
            }
            Notify();
            return true;
        }

        /// <summary>The player chooses a fix (0 to 3) for the selected line.</summary>
        public bool ChooseFix(int fix)
        {
            var session = Session;
            if (session == null || Step != FixerStep.Fixes || session.SelectedLine == 0) return false;
            var choices = session.Current.ErrorAt(session.SelectedLine)!.FixChoices;
            if (fix < 0 || fix >= choices.Count || session.WasWrongFix(session.SelectedLine, fix)) return false;
            var ms = Mathf.RoundToInt((Now - _lastAttemptAt) * 1000f);
            if (ms < GameRules.MinAnswerMs) return false;
            _lastAttemptAt = Now;
            Attempted(session.ChooseFix(fix, ms));
            Notify();
            return true;
        }

        private void Attempted(FixerFeedback feedback)
        {
            LastFeedback = feedback;
            Tone = feedback.Mistake ? NoticeTone.Bad : NoticeTone.Good;
            var session = Session!;
            var mistakes = $"Mistake {session.Mistakes} of {session.MistakesAllowed}.";
            switch (feedback.Outcome)
            {
                case FixerOutcome.SoundLine:
                    Notice = $"Line {feedback.Line} has no error. {mistakes}"; Step = FixerStep.Lines; break;
                case FixerOutcome.WrongFix:
                    Notice = $"That is not the right replacement. {mistakes} Choose another replacement, or select a different line."; Step = FixerStep.Fixes; break;
                case FixerOutcome.Repaired:
                    Notice = $"Correct. Line {feedback.Line} is repaired. You earned {feedback.PointsGained} points."; Step = FixerStep.Feedback; break;
                case FixerOutcome.ProgramRepaired:
                    Notice = $"Correct. Line {feedback.Line} is repaired and the program is complete. You earned {feedback.PointsGained} points and 25 coins."; Step = FixerStep.Feedback; break;
            }
            // a mistake that ends the run is shown with the reason, and the run goes on to its result when the player presses Space
            if (session.Complete)
            {
                if (feedback.Mistake) Notice += " The third mistake ends this run.";
                Step = FixerStep.Feedback;
            }
        }

        /// <summary>After the explanation: the next line of the program, the next program, or the result of the run.</summary>
        public bool Continue()
        {
            var session = Session;
            if (session == null || Step != FixerStep.Feedback) return false;
            if (session.Complete) Finish(false);
            else if (session.ProgramRepaired) { session.NextProgram(); ShowProgram(); }
            else { Step = FixerStep.Lines; Notice = "Select the next line that has an error."; Tone = NoticeTone.Neutral; CursorLine = FirstSelectable(CursorLine, 1); }
            Notify();
            return true;
        }

        /// <summary>The key Esc: from the choice of a fix back to the lines; from the lines out of the mode (a run that has begun is kept, as abandoned).</summary>
        public bool Leave()
        {
            var session = Session;
            if (session == null) return false;
            switch (Step)
            {
                case FixerStep.Fixes:
                    session.ClearSelection(); Step = FixerStep.Lines; Notice = "Select the line that has an error."; Tone = NoticeTone.Neutral; break;
                case FixerStep.Lines:
                    if (session.Attempts == 0) Close();
                    else Finish(true);
                    break;
                case FixerStep.Done: Close(); break;
                default: return false;
            }
            Notify();
            return true;
        }

        /// <summary>The key R after a run: ten new programs.</summary>
        public bool PlayAgain()
        {
            if (Step != FixerStep.Done) return false;
            StartRun();
            Notify();
            return true;
        }

        private void Finish(bool early)
        {
            var session = Session!;
            LeftEarly = early;
            Submission = session.ToSubmission(_startedAt, DateTimeOffset.UtcNow, null);
            Step = FixerStep.Done;
            _ = SendAsync(Submission);
        }

        private void Close()
        {
            Step = FixerStep.Off;
            Flow.ExitFixer();
        }

        private async Task SendAsync(RunSubmission submission)
        {
            try { if (Flow.Online != null) ServerResult = await Flow.Online.SendRunAsync(submission); }
            catch (Exception e)
            {
                if (this == null) return;
                Debug.LogWarning("The result could not be sent now: " + e.Message);
            }
            if (this == null) return;
            ServerTried = true;
            Notify();
        }

        private int FirstSelectable(int from, int direction)
        {
            var session = Session!;
            var count = session.Current.File.Lines.Count;
            for (var step = 0; step < count; step++)
            {
                var line = ((from - 1 + step * direction) % count + count) % count + 1;
                if (session.CanSelect(line)) return line;
            }
            return Mathf.Clamp(from, 1, count);
        }

        private void Notify() { Changed?.Invoke(); Flow.NotifyChanged(); }

        private void Update()
        {
            var keys = Keyboard.current;
            if (keys == null || Flow == null) return;
            var session = Session;
            switch (Step)
            {
                case FixerStep.Off:
                    if (keys.cKey.wasPressedThisFrame) Begin();
                    break;
                case FixerStep.Lines when session != null:
                    if (keys.downArrowKey.wasPressedThisFrame) { CursorLine = FirstSelectable(CursorLine + 1, 1); Changed?.Invoke(); }
                    else if (keys.upArrowKey.wasPressedThisFrame) { CursorLine = FirstSelectable(CursorLine - 1, -1); Changed?.Invoke(); }
                    else if (keys.enterKey.wasPressedThisFrame || keys.spaceKey.wasPressedThisFrame || keys.eKey.wasPressedThisFrame) SelectLine(CursorLine);
                    else if (keys.escapeKey.wasPressedThisFrame) Leave();
                    break;
                case FixerStep.Fixes:
                    if (keys.digit1Key.wasPressedThisFrame) ChooseFix(0);
                    else if (keys.digit2Key.wasPressedThisFrame) ChooseFix(1);
                    else if (keys.digit3Key.wasPressedThisFrame) ChooseFix(2);
                    else if (keys.digit4Key.wasPressedThisFrame) ChooseFix(3);
                    else if (keys.escapeKey.wasPressedThisFrame || keys.backspaceKey.wasPressedThisFrame) Leave();
                    break;
                case FixerStep.Feedback:
                    if (keys.spaceKey.wasPressedThisFrame || keys.enterKey.wasPressedThisFrame) Continue();
                    break;
                case FixerStep.Done:
                    if (keys.rKey.wasPressedThisFrame) PlayAgain();
                    else if (keys.escapeKey.wasPressedThisFrame) Leave();
                    break;
            }
        }
    }
}
