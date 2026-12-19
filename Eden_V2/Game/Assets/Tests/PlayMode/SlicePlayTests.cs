using System;
using System.Collections;
using System.IO;
using Eden.Core;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.TestTools;

namespace Eden.Game.Tests
{
    /// <summary>The scene of the slice, played by calling what the keys call: walk to a gate, open it, answer, open the next gate, finish the stage.</summary>
    public class SlicePlayTests
    {
        private GameFlow _flow = null!;
        private float _now;
        private string _database = "";

        [UnitySetUp]
        public IEnumerator Load()
        {
            _database = Path.Combine(Path.GetTempPath(), "eden_play_" + Guid.NewGuid().ToString("N") + ".db");
            Environment.SetEnvironmentVariable("EDEN_DB", _database);
            Environment.SetEnvironmentVariable("EDEN_SERVER", "http://127.0.0.1:9/api/v1");   // no server: the game must work offline
            yield return SceneManager.LoadSceneAsync("Main");
            yield return null;
            _flow = UnityEngine.Object.FindFirstObjectByType<GameFlow>();
            Assert.IsNotNull(_flow, "The scene has no GameFlow.");
            _flow.Clock = () => _now;
        }

        [TearDown]
        public void Clean()
        {
            Environment.SetEnvironmentVariable("EDEN_DB", null);
            Environment.SetEnvironmentVariable("EDEN_SERVER", null);
        }

        private void Walk(int gate)
        {
            var controller = _flow.Player!.GetComponent<CharacterController>();
            controller.enabled = false;
            _flow.Player.transform.position = _flow.Gates[gate].transform.position + new Vector3(0, 0.1f, -2.5f);
            controller.enabled = true;
        }

        private void AnswerGate(int wrongOn = -1)
        {
            for (var n = 0; n < StageSession.QuestionsPerGate; n++)
            {
                Assert.AreEqual(FlowState.Asking, _flow.State);
                _now += 6f;
                var right = _flow.Session!.Current!.Facts.CorrectIndex;
                var feedback = _flow.Choose(n == wrongOn ? (right + 1) % _flow.Session.Current.Facts.ChoiceCount : right);
                Assert.IsNotNull(feedback);
                Assert.AreEqual(n != wrongOn, feedback!.Correct);
                _flow.Continue();
            }
        }

        [UnityTest]
        public IEnumerator The_player_opens_two_gates_with_six_questions_and_finishes_the_stage_offline()
        {
            yield return null;
            Assert.AreEqual(FlowState.Exploring, _flow.State);
            Assert.IsNull(_flow.OpenableGate(), "The player starts far from the first gate.");
            Assert.IsFalse(_flow.TryOpenGate());

            Walk(0);
            Assert.AreSame(_flow.Gates[0], _flow.OpenableGate());
            Assert.IsTrue(_flow.TryOpenGate());
            Assert.IsTrue(_flow.Player!.Frozen, "The player cannot walk while a question is on the screen.");
            _now += 0.1f;
            Assert.IsNull(_flow.Choose(1), "An answer in 0.1 seconds is ignored.");
            AnswerGate();
            Assert.IsTrue(_flow.Gates[0].IsOpen);
            Assert.AreEqual(FlowState.Exploring, _flow.State);
            Assert.IsFalse(_flow.Player.Frozen);
            Assert.IsNull(_flow.OpenableGate(), "The second gate is far.");

            Walk(1);
            Assert.IsTrue(_flow.TryOpenGate());
            AnswerGate(wrongOn: 1);
            Assert.AreEqual(FlowState.StageDone, _flow.State);
            Assert.IsTrue(_flow.Gates[1].IsOpen);
            Assert.AreEqual(1, _flow.Session!.Snapshot.StagesCleared);
            Assert.AreEqual(1, _flow.Session.Snapshot.CorrectAnswers - 4);   // five right answers and one wrong
            Assert.AreEqual(1, _flow.Session.Snapshot.Bugs);

            // the run is written to the database of the game; the server is not there, so it waits in the outbox
            var deadline = Time.realtimeSinceStartup + 90;
            while (!_flow.ServerTried && Time.realtimeSinceStartup < deadline) yield return null;
            Assert.IsTrue(_flow.ServerTried);
            Assert.IsNull(_flow.ServerResult);
            Assert.AreEqual(1, _flow.Online!.Client.PendingCount);
            Assert.AreEqual(6, _flow.Submission!.Answers.Count);
            Assert.AreEqual(_flow.Session.Snapshot.Score, _flow.Submission.ClientScore);

            // R plays the stage again
            _flow.NewStage();
            Assert.AreEqual((FlowState.Exploring, 0), (_flow.State, _flow.Session!.Answered));
            Assert.IsFalse(_flow.Gates[0].IsOpen);
        }

        [UnityTest]
        public IEnumerator The_time_that_runs_out_counts_as_a_wrong_answer_and_the_gate_waits_for_the_player()
        {
            yield return null;
            Walk(0);
            Assert.IsTrue(_flow.TryOpenGate());
            _now += _flow.Session!.TimeLimitMs / 1000f + 1f;
            yield return null;   // the game notices that the time is over
            Assert.AreEqual(FlowState.Feedback, _flow.State);
            Assert.IsTrue(_flow.LastFeedback!.TimedOut);
            Assert.AreEqual(1, _flow.Session.Snapshot.Bugs);
        }
    }
}
