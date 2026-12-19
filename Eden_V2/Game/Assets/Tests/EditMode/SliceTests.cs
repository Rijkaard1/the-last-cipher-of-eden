using System;
using System.IO;
using System.Linq;
using System.Text.Json;
using System.Threading.Tasks;
using Eden.Client;
using Eden.Client.Storage;
using Eden.Core;
using NUnit.Framework;
using UnityEngine;

namespace Eden.Game.Tests
{
    /// <summary>The logic of the slice and the online library, inside Unity (no scene): the questions, the stage, the run that goes to the server, and SQLite.</summary>
    public class SliceTests
    {
        private static string PythonFile => Path.GetFullPath(Path.Combine(Application.dataPath, "..", "..", "Content", "questions", "python.json"));

        [Test]
        public void The_question_file_of_Python_is_read_and_chapter_1_has_enough_questions_for_a_stage()
        {
            var bank = QuestionBank.Load(PythonFile);
            Assert.AreEqual("python", bank.Language);
            Assert.GreaterOrEqual(bank.All.Count, 40);
            var stage = bank.Region(1).Where(e => e.HasChoices).ToList();
            Assert.GreaterOrEqual(stage.Count, GameRules.QuestionsPerStage);
            Assert.IsTrue(stage.All(e => e.Facts.ChoiceCount >= 2 && e.Facts.CorrectIndex < e.Facts.ChoiceCount));
        }

        [Test]
        public void A_stage_played_well_scores_what_the_server_will_score_and_goes_into_a_run()
        {
            var session = new StageSession(QuestionBank.Load(PythonFile), 1, new System.Random(7));
            Assert.AreEqual(6, session.Total);
            Assert.AreEqual(0, session.Answered);
            Assert.IsTrue(session.AtGateBoundary);
            for (var i = 0; i < 6; i++)
            {
                var feedback = session.Answer(session.Current!.Facts.CorrectIndex, 9000 + i * 1000);
                Assert.IsTrue(feedback.Correct);
                Assert.Greater(feedback.PointsGained, 0);
            }
            Assert.IsTrue(session.Complete);
            Assert.AreEqual(1, session.Snapshot.StagesCleared);
            Assert.AreEqual(0, session.Snapshot.Bugs);

            var start = DateTimeOffset.UtcNow.AddMinutes(-3);
            var run = session.ToSubmission(start, start.AddMinutes(3), null);
            Assert.AreEqual("story", run.Mode);
            Assert.AreEqual("python", run.Language);
            Assert.AreEqual(1, run.RegionId);
            Assert.AreEqual("abandoned", run.Result);
            Assert.AreEqual(6, run.Answers.Count);
            // the replay of the server accepts the run and gives the score that the game showed
            var input = new ReplayInput { Mode = "story", RegionId = 1, ClaimedResult = run.Result, ClaimedBugs = run.BugsAtEnd, DurationMs = 180000 };
            var facts = QuestionBank.Load(PythonFile).All.ToDictionary(e => e.Facts.Id, e => e.Facts);
            foreach (var a in run.Answers) input.Answers.Add(new ReplayAnswer { Seq = a.Seq, Question = facts[a.QuestionId!.Value], GivenIndex = (int)(a.Given ?? -1), TimeMs = a.TimeMs });
            var server = RunReplay.Run(input);
            Assert.IsTrue(server.Accepted, server.RejectReason);
            Assert.AreEqual(session.Snapshot.Score, server.Score);
            // nothing in the run says which answer was right or what it scored
            var json = JsonSerializer.Serialize(run, new JsonSerializerOptions { PropertyNamingPolicy = JsonNamingPolicy.CamelCase });
            StringAssert.DoesNotContain("isCorrect", json);
            StringAssert.DoesNotContain("points", json.ToLowerInvariant().Replace("clientscore", ""));
        }

        [Test]
        public void Five_wrong_answers_fill_the_cage_and_the_stage_is_lost()
        {
            var session = new StageSession(QuestionBank.Load(PythonFile), 1, new System.Random(3));
            for (var i = 0; i < 5; i++) session.Answer((session.Current!.Facts.CorrectIndex + 1) % session.Current.Facts.ChoiceCount, 6000);
            Assert.AreEqual("lost", session.Snapshot.Result);
            Assert.IsTrue(session.Complete);
            Assert.AreEqual(5, session.Snapshot.Bugs);
            Assert.IsNull(session.Current);
        }

        [Test]
        public void Time_that_runs_out_is_a_wrong_answer_and_a_stage_needs_questions_with_choices()
        {
            var session = new StageSession(QuestionBank.Load(PythonFile), 1, new System.Random(1));
            var feedback = session.Answer(-1, session.TimeLimitMs);
            Assert.IsTrue(feedback.TimedOut);
            Assert.AreEqual(1, session.Snapshot.Bugs);
            // a chapter with fewer than six questions that have choices cannot make a stage (the real files have 10 or more in every chapter, so a small file is used)
            var small = Path.Combine(Path.GetTempPath(), "eden_small_" + Guid.NewGuid().ToString("N") + ".json");
            File.WriteAllText(small, "{\"language\":\"python\",\"questions\":[{\"id\":1,\"region\":1,\"type\":\"MultipleChoice\",\"text\":\"x\",\"choices\":[\"a\",\"b\"],\"correctIndex\":0}]}");
            try { Assert.Throws<InvalidOperationException>(() => new StageSession(QuestionBank.Load(small), 1, new System.Random(1))); }
            finally { File.Delete(small); }
        }

        [Test]
        public void SQLite_works_inside_Unity_and_the_client_goes_on_offline()
        {
            using var store = new SqliteClientStore(":memory:");
            Assert.IsNull(store.GetProfile());
            store.Enqueue("run", "{\"id\":1}", DateTimeOffset.UtcNow);
            Assert.AreEqual(1, store.OutboxCount());

            var path = Path.Combine(Path.GetTempPath(), "eden_unity_" + Guid.NewGuid().ToString("N") + ".db");
            try
            {
                using var online = new OnlineService(path, "http://127.0.0.1:9/api/v1");   // nothing listens on this port
                Assert.AreEqual(43, online.Client.Profile.PlayerKey.Length);
                Assert.IsTrue(NameRules.IsValid(online.Client.Profile.Name));
                // (not on the main thread: waiting for a task there would block the continuation that Unity wants to run on that very thread)
                var task = Task.Run(() => online.ConnectAsync());
                Assert.IsTrue(task.Wait(TimeSpan.FromSeconds(90)), "The connection to a closed port did not end.");
                Assert.AreEqual(OnlineState.Offline, online.State);
                StringAssert.StartsWith("Offline", online.StatusText);
            }
            finally
            {
                Microsoft.Data.Sqlite.SqliteConnection.ClearAllPools();
                foreach (var f in new[] { path, path + "-wal", path + "-shm" }) if (File.Exists(f)) File.Delete(f);
            }
        }
    }
}
