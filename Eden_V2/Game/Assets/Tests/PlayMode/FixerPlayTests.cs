using System;
using System.Collections;
using System.IO;
using System.Linq;
using Eden.Core;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;
using UnityEngine.SceneManagement;
using UnityEngine.UI;
using UnityEngine.TestTools;

namespace Eden.Game.Tests
{
    /// <summary>The mode Code Fixer in the scene, played by calling what the keys and buttons call.</summary>
    public class FixerPlayTests
    {
        private GameFlow _flow = null!;
        private FixerFlow _fixer = null!;
        private float _now;

        [UnitySetUp]
        public IEnumerator Load()
        {
            Environment.SetEnvironmentVariable("EDEN_DB", Path.Combine(Path.GetTempPath(), "eden_fixer_" + Guid.NewGuid().ToString("N") + ".db"));
            Environment.SetEnvironmentVariable("EDEN_SERVER", "http://127.0.0.1:9/api/v1");   // no server: the game must work offline
            yield return SceneManager.LoadSceneAsync("Main");
            yield return null;
            _flow = UnityEngine.Object.FindFirstObjectByType<GameFlow>();
            _flow.Clock = () => _now;
            _fixer = _flow.Fixer!;
            Assert.IsNotNull(_fixer, "The scene has no Code Fixer.");
        }

        [TearDown]
        public void Clean()
        {
            Environment.SetEnvironmentVariable("EDEN_DB", null);
            Environment.SetEnvironmentVariable("EDEN_SERVER", null);
        }

        private bool PanelShown(string name) => UnityEngine.Object.FindFirstObjectByType<FixerUI>().transform.Find("Canvas/" + name).gameObject.activeInHierarchy;

        private void RepairProgram()
        {
            foreach (var error in _fixer.Session!.Current.File.Errors)
            {
                _now += 6f;
                Assert.IsTrue(_fixer.SelectLine(error.Line));
                Assert.AreEqual(FixerStep.Fixes, _fixer.Step);
                _now += 6f;
                Assert.IsTrue(_fixer.ChooseFix(error.CorrectFixIndex));
                Assert.AreEqual(FixerStep.Feedback, _fixer.Step);
                Assert.IsTrue(_fixer.Continue());
            }
        }

        [UnityTest]
        public IEnumerator The_player_opens_Code_Fixer_repairs_ten_programs_and_the_run_waits_in_the_outbox_offline()
        {
            yield return null;
            Assert.AreEqual(FixerStep.Off, _fixer.Step);
            Assert.IsFalse(_fixer.SelectLine(1), "Nothing can be selected while the mode is closed.");
            Assert.IsTrue(_fixer.Begin());
            Assert.AreEqual(FlowState.Fixer, _flow.State);
            Assert.IsTrue(_flow.Player!.Frozen, "The player cannot walk while Code Fixer is open.");
            Assert.IsFalse(_flow.TryOpenGate(), "No gate opens while Code Fixer is open.");
            Assert.IsFalse(_fixer.Begin(), "Code Fixer is already open.");
            yield return null;
            Assert.IsTrue(PanelShown("Fixer"));

            for (var n = 0; n < 10; n++)
            {
                Assert.AreEqual(n + 1, _fixer.Session!.ProgramNumber);
                RepairProgram();
                yield return null;
            }
            Assert.AreEqual(FixerStep.Done, _fixer.Step);
            Assert.IsTrue(PanelShown("Done"));
            Assert.IsFalse(PanelShown("Fixer"));
            Assert.AreEqual("finished", _fixer.Session!.Snapshot.Result);
            Assert.AreEqual(250, _fixer.Session.Snapshot.Coins);

            var deadline = Time.realtimeSinceStartup + 90;
            while (!_fixer.ServerTried && Time.realtimeSinceStartup < deadline) yield return null;
            Assert.IsTrue(_fixer.ServerTried);
            Assert.IsNull(_fixer.ServerResult);
            Assert.AreEqual(1, _flow.Online!.Client.PendingCount);
            Assert.AreEqual("code_fixer", _fixer.Submission!.Mode);
            Assert.AreEqual("finished", _fixer.Submission.Result);
            Assert.AreEqual(_fixer.Session.Snapshot.Score, _fixer.Submission.ClientScore);

            // R plays again, and Esc returns to the village
            Assert.IsTrue(_fixer.PlayAgain());
            Assert.AreEqual((FixerStep.Lines, 0), (_fixer.Step, _fixer.Session.Attempts));
            Assert.IsTrue(_fixer.Leave(), "Leaving before any attempt closes the mode.");
            Assert.AreEqual(FixerStep.Off, _fixer.Step);
            Assert.AreEqual(FlowState.Exploring, _flow.State);
            Assert.IsFalse(_flow.Player.Frozen);
        }

        [UnityTest]
        public IEnumerator Three_mistakes_end_the_run_and_a_quick_click_is_ignored()
        {
            yield return null;
            _fixer.Begin();
            var session = _fixer.Session!;
            var sound = Enumerable.Range(1, session.Current.File.Lines.Count).First(l => !session.Current.IsFaulty(l) && session.CanSelect(l));
            var error = session.Current.File.Errors[0];
            var wrong = Enumerable.Range(0, 4).Where(i => i != error.CorrectFixIndex).ToList();

            _now += 0.1f;
            Assert.IsFalse(_fixer.SelectLine(sound), "A line without an error that is selected within 0.3 seconds is ignored.");
            Assert.AreEqual(0, session.Attempts);

            // the first mistake: a line without an error
            _now += 5f;
            Assert.IsTrue(_fixer.SelectLine(sound));
            Assert.AreEqual(FixerStep.Lines, _fixer.Step);
            StringAssert.Contains($"Line {sound} has no error. Mistake 1 of 3.", _fixer.Notice);
            Assert.AreEqual(NoticeTone.Bad, _fixer.Tone);

            // the second: a wrong fix, after which the choice stays open
            _now += 5f;
            Assert.IsTrue(_fixer.SelectLine(error.Line));
            _now += 5f;
            Assert.IsTrue(_fixer.ChooseFix(wrong[0]));
            Assert.AreEqual(FixerStep.Fixes, _fixer.Step);
            StringAssert.Contains("Mistake 2 of 3.", _fixer.Notice);
            _now += 0.1f;
            Assert.IsFalse(_fixer.ChooseFix(wrong[1]), "A fix chosen within 0.3 seconds of the last attempt is ignored.");
            Assert.AreEqual(2, session.Mistakes);
            _now += 5f;
            Assert.IsFalse(_fixer.ChooseFix(wrong[0]), "A fix that was tried is not offered again.");
            Assert.AreEqual(2, session.Mistakes);

            // the third ends the run, and the player sees why before the result
            Assert.IsTrue(_fixer.ChooseFix(wrong[1]));
            Assert.AreEqual(FixerStep.Feedback, _fixer.Step, "The mistake that ends the run is shown first.");
            StringAssert.Contains("The third mistake ends this run.", _fixer.Notice);
            Assert.IsTrue(_fixer.Continue());
            Assert.AreEqual(FixerStep.Done, _fixer.Step);
            Assert.AreEqual("finished", _fixer.Submission!.Result);
            Assert.AreEqual(3, _fixer.Submission.Answers.Count);
            Assert.AreEqual(0, _fixer.Session!.Snapshot.FixerProgramsCompleted);
            yield return null;
            Assert.IsTrue(_fixer.Leave());
            Assert.AreEqual(FlowState.Exploring, _flow.State);
        }

        [UnityTest]
        public IEnumerator Leaving_after_a_program_keeps_the_run_as_abandoned_and_Esc_in_the_fixes_goes_back_to_the_lines()
        {
            yield return null;
            _fixer.Begin();
            RepairProgram();
            var error = _fixer.Session!.Current.File.Errors[0];
            _now += 5f;
            Assert.IsTrue(_fixer.SelectLine(error.Line));
            Assert.AreEqual(FixerStep.Fixes, _fixer.Step);
            Assert.IsTrue(_fixer.Leave());
            Assert.AreEqual(FixerStep.Lines, _fixer.Step, "Esc in the choice of a fix only goes back to the lines.");
            Assert.AreEqual(0, _fixer.Session.SelectedLine);
            Assert.AreEqual(1, _fixer.Session.Snapshot.FixerProgramsCompleted);

            Assert.IsTrue(_fixer.Leave());
            Assert.AreEqual(FixerStep.Done, _fixer.Step);
            Assert.IsTrue(_fixer.LeftEarly);
            Assert.AreEqual("abandoned", _fixer.Submission!.Result);
            Assert.AreEqual(25, _fixer.Session.Snapshot.Coins);
            var deadline = Time.realtimeSinceStartup + 90;
            while (!_fixer.ServerTried && Time.realtimeSinceStartup < deadline) yield return null;
            Assert.AreEqual(1, _flow.Online!.Client.PendingCount);
            Assert.IsTrue(_fixer.Leave());
            Assert.AreEqual(FlowState.Exploring, _flow.State);
        }

        private Keyboard _keyboard = null!;

        private IEnumerator Tap(Key key)
        {
            InputSystem.QueueStateEvent(_keyboard, new KeyboardState(key));
            yield return null;
            InputSystem.QueueStateEvent(_keyboard, new KeyboardState());
            yield return null;
        }

        [UnityTest]
        public IEnumerator The_keys_and_the_buttons_play_the_mode()
        {
            yield return null;
            // in the editor the keys only reach the game while the Game view has the focus; a test run has no view, so every device goes to the game
            var behaviour = InputSystem.settings.editorInputBehaviorInPlayMode;
            var background = InputSystem.settings.backgroundBehavior;
            InputSystem.settings.editorInputBehaviorInPlayMode = InputSettings.EditorInputBehaviorInPlayMode.AllDeviceInputAlwaysGoesToGameView;
            InputSystem.settings.backgroundBehavior = InputSettings.BackgroundBehavior.IgnoreFocus;   // the test run has no focus either
            _keyboard = InputSystem.AddDevice<Keyboard>();
            try
            {
                // C opens the mode
                yield return Tap(Key.C);
                Assert.AreEqual(FlowState.Fixer, _flow.State, $"current={Keyboard.current?.deviceId} test={_keyboard.deviceId} enabled={_keyboard.enabled} focused={Application.isFocused} cKey={_keyboard.cKey.isPressed}");
                Assert.AreEqual(FixerStep.Lines, _fixer.Step);
                var session = _fixer.Session!;
                var error = session.Current.File.Errors[0];

                // the arrow keys move the cursor over the lines, and Enter selects the line
                var start = _fixer.CursorLine;
                yield return Tap(Key.DownArrow);
                Assert.AreNotEqual(start, _fixer.CursorLine);
                for (var i = 0; i < 20 && _fixer.CursorLine != error.Line; i++) yield return Tap(Key.DownArrow);
                Assert.AreEqual(error.Line, _fixer.CursorLine);
                _now += 5f;
                yield return Tap(Key.Enter);
                Assert.AreEqual(FixerStep.Fixes, _fixer.Step);
                Assert.AreEqual(error.Line, session.SelectedLine);

                // the keys 1 to 4 choose the fix: a wrong one first, then the right one
                var wrong = (error.CorrectFixIndex + 1) % 4;
                _now += 5f;
                yield return Tap(Key.Digit1 + wrong);
                Assert.AreEqual(FixerStep.Fixes, _fixer.Step, "A wrong fix leaves the choice open.");
                Assert.AreEqual(1, session.Mistakes);
                _now += 5f;
                yield return Tap(Key.Digit1 + wrong);   // the same wrong fix is not offered again
                Assert.AreEqual(1, session.Mistakes);
                _now += 5f;
                yield return Tap(Key.Digit1 + error.CorrectFixIndex);
                Assert.IsTrue(session.IsRepaired(error.Line));
                Assert.AreEqual(FixerStep.Feedback, _fixer.Step);
                yield return Tap(Key.Space);
                Assert.IsTrue(_fixer.Step is FixerStep.Lines);

                // a click on a button of the screen does the same as the key
                var ui = UnityEngine.Object.FindFirstObjectByType<FixerUI>().transform;
                {
                    // (a program with one error has moved on to the next program, so the first error that is not repaired is the one to click)
                    var next = session.Current.File.Errors.First(e => !session.IsRepaired(e.Line));
                    _now += 5f;
                    ui.Find("Canvas/Fixer/CodeBack/Line" + next.Line).GetComponent<Button>().onClick.Invoke();
                    Assert.AreEqual(FixerStep.Fixes, _fixer.Step);
                    _now += 5f;
                    ui.Find("Canvas/Fixer/Fix" + next.CorrectFixIndex).GetComponent<Button>().onClick.Invoke();
                    Assert.IsTrue(session.IsRepaired(next.Line));
                    yield return Tap(Key.Space);
                }

                // Esc: out of the lines with attempts made gives the result; R plays again; Esc with no attempt closes the mode
                yield return Tap(Key.Escape);
                Assert.AreEqual(FixerStep.Done, _fixer.Step);
                Assert.IsTrue(_fixer.LeftEarly);
                yield return Tap(Key.R);
                Assert.AreEqual(FixerStep.Lines, _fixer.Step);
                yield return Tap(Key.Escape);
                Assert.AreEqual(FixerStep.Off, _fixer.Step);
                Assert.AreEqual(FlowState.Exploring, _flow.State);
                yield return Tap(Key.E);   // E in the village opens a gate only near it; the player is far
                Assert.AreEqual(FlowState.Exploring, _flow.State);
            }
            finally { InputSystem.RemoveDevice(_keyboard); InputSystem.settings.editorInputBehaviorInPlayMode = behaviour; InputSystem.settings.backgroundBehavior = background; }
        }
    }
}
