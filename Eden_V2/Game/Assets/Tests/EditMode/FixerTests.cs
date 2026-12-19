using System;
using System.IO;
using System.Linq;
using System.Text.Json;
using Eden.Client;
using Eden.Core;
using NUnit.Framework;
using UnityEngine;

namespace Eden.Game.Tests
{
    /// <summary>The mode Code Fixer without a scene: the programs of the nine languages, one run of ten programs, the mistakes, and the run that goes to the server.</summary>
    public class FixerTests
    {
        private static readonly string[] Languages = { "python", "java", "csharp", "javascript", "typescript", "php", "cpp", "rust", "sql" };

        private static string ContentFile(string language) => Path.GetFullPath(Path.Combine(Application.dataPath, "..", "..", "Content", "questions", language + ".json"));
        private static QuestionBank Bank(string language = "python") => QuestionBank.Load(ContentFile(language));

        /// <summary>Plays one whole program with the right fixes, five seconds for each attempt.</summary>
        private static void Repair(FixerSession session)
        {
            foreach (var error in session.Current.File.Errors)
            {
                Assert.IsNull(session.SelectLine(error.Line, 5000), "A line with an error only opens its fixes.");
                Assert.AreEqual(error.Line, session.SelectedLine);
                session.ChooseFix(error.CorrectFixIndex, 5000);
            }
            Assert.IsTrue(session.ProgramRepaired);
        }

        private static (int line, int fix) Wrong(FixerSession session)
        {
            var error = session.Current.File.Errors.First(e => !session.IsRepaired(e.Line));
            return (error.Line, (error.CorrectFixIndex + 1) % error.FixChoices.Count);
        }

        private static int SoundLine(FixerSession session) =>
            Enumerable.Range(1, session.Current.File.Lines.Count).First(l => !session.Current.IsFaulty(l) && session.CanSelect(l));

        [Test]
        public void The_programs_of_all_nine_languages_fit_the_screen_and_the_rules()
        {
            foreach (var language in Languages)
            {
                var bank = Bank(language);
                Assert.AreEqual(language, bank.Language);
                Assert.AreEqual(15, bank.FixerPrograms.Count, language);
                Assert.AreEqual(15, bank.FixerPrograms.Select(p => p.File.Title).Distinct().Count(), language + ": the titles are different");
                Assert.AreEqual(15, bank.FixerPrograms.Select(p => p.Facts.Id).Distinct().Count(), language + ": the ids are different");
                foreach (var program in bank.FixerPrograms)
                {
                    var label = $"{language}: {program.File.Title}";
                    Assert.LessOrEqual(program.File.Lines.Count, FixerUI.MaxLines, label + " has more lines than the screen shows.");
                    Assert.IsTrue(program.Facts.Difficulty is >= 1 and <= 4, label);
                    Assert.IsTrue(program.Facts.Errors.Count is >= 1 and <= 3, label);
                    Assert.AreEqual("fixer", program.Facts.Kind);
                    foreach (var error in program.File.Errors)
                    {
                        Assert.AreEqual(4, error.FixChoices.Count, label);
                        Assert.IsTrue(error.CorrectFixIndex is >= 0 and < 4, label);
                        Assert.IsTrue(error.Line >= 1 && error.Line <= program.File.Lines.Count, label);
                        Assert.IsNotEmpty(program.File.Lines[error.Line - 1].Trim(), label + ": a wrong line cannot be blank, because blank lines are not offered.");
                        Assert.IsNotEmpty(error.Explanation, label);
                    }
                }
            }
        }

        [Test]
        public void A_run_has_ten_different_programs_from_the_easiest_to_the_hardest()
        {
            var session = new FixerSession(Bank(), new System.Random(11));
            Assert.AreEqual(10, session.Total);
            Assert.AreEqual(10, session.Programs.Select(p => p.File.Title).Distinct().Count());
            CollectionAssert.IsOrdered(session.Programs.Select(p => p.Facts.Difficulty));
            Assert.AreEqual(1, session.ProgramNumber);
            Assert.AreEqual(0, session.Attempts);
            // another draw is another set or another order
            var other = new FixerSession(Bank(), new System.Random(12));
            Assert.AreNotEqual(string.Join("|", session.Programs.Select(p => p.File.Title)), string.Join("|", other.Programs.Select(p => p.File.Title)));
        }

        [Test]
        public void A_bank_with_too_few_programs_cannot_make_a_run()
        {
            var path = Path.Combine(Path.GetTempPath(), "eden_few_" + Guid.NewGuid().ToString("N") + ".json");
            System.IO.File.WriteAllText(path, "{\"language\":\"python\",\"questions\":[],\"fixerPrograms\":[]}");
            try { Assert.Throws<InvalidOperationException>(() => new FixerSession(QuestionBank.Load(path), new System.Random(1))); }
            finally { System.IO.File.Delete(path); }
        }

        [Test]
        public void Ten_repaired_programs_finish_the_run_and_the_replay_of_the_server_gives_the_same_score()
        {
            var bank = Bank();
            var session = new FixerSession(bank, new System.Random(5));
            for (var n = 0; n < 10; n++)
            {
                Assert.IsFalse(session.Complete);
                Assert.AreEqual(n + 1, session.ProgramNumber);
                Repair(session);
                if (n < 9) Assert.IsTrue(session.NextProgram());
            }
            var s = session.Snapshot;
            Assert.IsTrue(session.Complete);
            Assert.AreEqual("finished", s.Result);
            Assert.AreEqual(10, s.FixerProgramsCompleted);
            Assert.AreEqual(250, s.Coins, "25 coins for each program");
            Assert.AreEqual(0, session.Mistakes);
            Assert.IsFalse(session.NextProgram(), "There is no eleventh program.");
            Assert.IsFalse(session.CanSelect(1));

            var start = DateTimeOffset.UtcNow.AddMinutes(-9);
            var run = session.ToSubmission(start, start.AddMinutes(9), null);
            Assert.AreEqual("code_fixer", run.Mode);
            Assert.AreEqual("python", run.Language);
            Assert.AreEqual("finished", run.Result);
            Assert.IsNull(run.RegionId);
            Assert.AreEqual(session.Programs.Sum(p => p.File.Errors.Count), run.Answers.Count);
            Assert.IsTrue(run.Answers.All(a => a.ProgramKind == "fixer" && a.QuestionId == null && !string.IsNullOrEmpty(a.ProgramTitle) && a.TimeMs == 5000));

            // the replay of the server accepts the run, looks the programs up by title, and gives the score that the game showed
            var byTitle = bank.FixerPrograms.ToDictionary(p => p.File.Title, p => p.Facts);
            var input = new ReplayInput { Mode = "code_fixer", ClaimedResult = run.Result, DurationMs = 9 * 60 * 1000 };
            foreach (var a in run.Answers)
            {
                var given = (System.Collections.Generic.Dictionary<string, int>)a.Given!;
                input.Answers.Add(new ReplayAnswer { Seq = a.Seq, Program = byTitle[a.ProgramTitle!], ProgramLine = given["line"], ProgramFix = given.TryGetValue("fix", out var fix) ? fix : -1, TimeMs = a.TimeMs });
            }
            var server = RunReplay.Run(input);
            Assert.IsTrue(server.Accepted, server.RejectReason);
            Assert.AreEqual("finished", server.Result);
            Assert.AreEqual(s.Score, server.Score);
            Assert.AreEqual(s.Coins, server.Coins);
            Assert.AreEqual(10, server.FixerProgramsCompleted);
        }

        [Test]
        public void A_wrong_fix_is_a_mistake_that_resets_the_streak_and_the_player_may_try_another_fix()
        {
            var session = new FixerSession(Bank(), new System.Random(2));
            var first = session.Current.File.Errors[0];
            session.SelectLine(first.Line, 4000);
            var (_, wrongFix) = Wrong(session);
            var wrong = session.ChooseFix(wrongFix, 4000);
            Assert.AreEqual(FixerOutcome.WrongFix, wrong.Outcome);
            Assert.IsTrue(wrong.Mistake);
            Assert.AreEqual(0, wrong.PointsGained);
            Assert.AreEqual(1, session.Mistakes);
            Assert.AreEqual(first.Line, session.SelectedLine, "The line stays selected, so that the player can try another fix.");
            Assert.IsTrue(session.WasWrongFix(first.Line, wrongFix));
            Assert.Throws<InvalidOperationException>(() => session.ChooseFix(wrongFix, 4000), "The same wrong fix is not offered again.");
            Assert.AreEqual(1, session.Mistakes);

            var right = session.ChooseFix(first.CorrectFixIndex, 4000);
            Assert.IsTrue(right.Outcome is FixerOutcome.Repaired or FixerOutcome.ProgramRepaired);
            Assert.Greater(right.PointsGained, 0);
            Assert.AreEqual(first.Explanation, right.Explanation);
            Assert.IsTrue(session.IsRepaired(first.Line));
            Assert.AreEqual(first.FixChoices[first.CorrectFixIndex], session.DisplayLine(first.Line), "The repaired line shows its new text.");
            Assert.IsFalse(session.CanSelect(first.Line), "A repaired line cannot be selected again.");
            Assert.AreEqual(1, session.Snapshot.Streak);
            Assert.AreEqual(1, session.Mistakes);
        }

        [Test]
        public void A_line_without_an_error_is_a_mistake_and_the_third_mistake_ends_the_run()
        {
            var session = new FixerSession(Bank(), new System.Random(2));
            var sound = SoundLine(session);
            var one = session.SelectLine(sound, 4000)!;
            Assert.AreEqual(FixerOutcome.SoundLine, one.Outcome);
            Assert.AreEqual(sound, one.Line);
            Assert.AreEqual(0, session.SelectedLine, "A sound line does not open any fixes.");
            Assert.IsTrue(session.WasSoundTried(sound));
            Assert.AreEqual(1, session.Mistakes);
            Assert.IsFalse(session.Complete);

            var (line, fix) = Wrong(session);
            session.SelectLine(line, 4000);
            Assert.AreEqual(FixerOutcome.WrongFix, session.ChooseFix(fix, 4000).Outcome);
            Assert.AreEqual(2, session.Mistakes);

            var other = Enumerable.Range(1, session.Current.File.Lines.Count).First(l => !session.Current.IsFaulty(l) && session.CanSelect(l) && l != sound);
            var last = session.SelectLine(other, 4000)!;
            Assert.IsTrue(last.Snapshot.Ended);
            Assert.IsTrue(session.Complete);
            Assert.AreEqual("finished", session.Snapshot.Result);
            Assert.AreEqual(3, session.Mistakes);
            Assert.AreEqual(0, session.Snapshot.FixerProgramsCompleted);
            Assert.IsFalse(session.CanSelect(line), "No line can be selected after the third mistake.");
            Assert.Throws<InvalidOperationException>(() => session.SelectLine(line, 4000));
        }

        [Test]
        public void A_blank_line_is_not_offered_and_a_run_that_stops_early_is_sent_as_abandoned_with_what_was_earned()
        {
            var session = new FixerSession(Bank(), new System.Random(9));
            for (var n = 0; n < 2; n++) { Repair(session); session.NextProgram(); }
            Assert.AreEqual(2, session.Snapshot.FixerProgramsCompleted);
            var program = session.Current;
            for (var line = 1; line <= program.File.Lines.Count; line++)
                if (program.File.Lines[line - 1].Trim().Length == 0) Assert.IsFalse(session.CanSelect(line));

            var run = session.ToSubmission(DateTimeOffset.UtcNow.AddMinutes(-2), DateTimeOffset.UtcNow, null);
            Assert.AreEqual("abandoned", run.Result);
            Assert.AreEqual(50, session.Snapshot.Coins);
            var json = JsonSerializer.Serialize(run, new JsonSerializerOptions { PropertyNamingPolicy = JsonNamingPolicy.CamelCase });
            StringAssert.Contains("\"programKind\":\"fixer\"", json);
            StringAssert.Contains("\"given\":{\"line\":", json);
            StringAssert.DoesNotContain("isCorrect", json);
        }

        [Test]
        public void An_attempt_under_a_third_of_a_second_is_refused_and_changes_nothing()
        {
            var session = new FixerSession(Bank(), new System.Random(4));
            var error = session.Current.File.Errors[0];
            session.SelectLine(error.Line, 100);   // opening the fixes is not an attempt, so it may be quick
            Assert.Throws<InvalidOperationException>(() => session.ChooseFix(error.CorrectFixIndex, 100));
            Assert.AreEqual(0, session.Attempts);
            Assert.AreEqual(0, session.Snapshot.Score);
            Assert.IsFalse(session.IsRepaired(error.Line));
            var accepted = session.ChooseFix(error.CorrectFixIndex, 400);   // 0.4 seconds is over the limit of 0.3 seconds
            Assert.IsTrue(accepted.Outcome is FixerOutcome.Repaired or FixerOutcome.ProgramRepaired);
        }

        [Test]
        public void The_wire_format_has_the_title_and_omits_the_fix_of_a_sound_line()
        {
            var session = new FixerSession(Bank(), new System.Random(2));
            session.SelectLine(SoundLine(session), 4000);
            var error = session.Current.File.Errors[0];
            session.SelectLine(error.Line, 4000);
            session.ChooseFix(error.CorrectFixIndex, 4000);
            var run = session.ToSubmission(DateTimeOffset.UtcNow.AddMinutes(-1), DateTimeOffset.UtcNow, null);
            Assert.AreEqual(2, run.Answers.Count);
            Assert.AreEqual(session.Current.File.Title, run.Answers[0].ProgramTitle);
            var sound = (System.Collections.Generic.Dictionary<string, int>)run.Answers[0].Given!;
            Assert.IsFalse(sound.ContainsKey("fix"));
            var repair = (System.Collections.Generic.Dictionary<string, int>)run.Answers[1].Given!;
            Assert.AreEqual(error.Line, repair["line"]);
            Assert.AreEqual(error.CorrectFixIndex, repair["fix"]);
        }
    }
}
