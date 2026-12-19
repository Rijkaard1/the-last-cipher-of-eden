using System;
using System.Collections.Generic;
using System.Linq;
using Eden.Client;
using Eden.Core;

namespace Eden.Game
{
    public enum FixerOutcome
    {
        /// <summary>The right fix for a wrong line; other wrong lines of the program are still open.</summary>
        Repaired,
        /// <summary>The right fix for the last wrong line: the program is complete.</summary>
        ProgramRepaired,
        /// <summary>A wrong fix for a wrong line. The player may try another fix.</summary>
        WrongFix,
        /// <summary>The player selected a line that has no error.</summary>
        SoundLine,
    }

    /// <summary>What the player is shown after an attempt.</summary>
    public sealed class FixerFeedback
    {
        public FixerOutcome Outcome { get; set; }
        public int Line { get; set; }
        public int PointsGained { get; set; }
        public string Explanation { get; set; } = "";
        public LiveSnapshot Snapshot { get; set; } = new LiveSnapshot();
        public bool Mistake => Outcome is FixerOutcome.WrongFix or FixerOutcome.SoundLine;
    }

    /// <summary>
    /// One run of the mode Code Fixer: ten programs, from the easiest to the hardest. In each program the player selects a line that is wrong and chooses one of four
    /// replacements. A wrong choice, or a line without an error, is a mistake; the third mistake ends the run. The attempts go into a <see cref="LiveRun"/>, the replay that the
    /// server uses, so the score on the screen is the score that the server gives. Plain C#: no Unity code, so it is tested without a scene.
    /// </summary>
    public sealed class FixerSession
    {
        private readonly List<FixerEntry> _programs;
        private readonly LiveRun _run = new LiveRun(GameRules.CodeFixer, 0);
        private readonly string _language;
        private readonly HashSet<int> _fixed = new HashSet<int>();
        private readonly Dictionary<int, HashSet<int>> _wrongFixes = new Dictionary<int, HashSet<int>>();
        private readonly HashSet<int> _soundTried = new HashSet<int>();
        private readonly Dictionary<int, string> _titles = new Dictionary<int, string>();
        private int _index;

        public FixerSession(QuestionBank bank, Random random)
        {
            _language = bank.Language;
            if (bank.FixerPrograms.Count < GameRules.FixerPrograms)
                throw new InvalidOperationException($"The language {bank.Language} has {bank.FixerPrograms.Count} Code Fixer programs; a run needs {GameRules.FixerPrograms}.");
            // ten programs are drawn, and played from the easiest to the hardest (the sort keeps the random order inside one difficulty)
            _programs = bank.FixerPrograms.OrderBy(_ => random.Next()).Take(GameRules.FixerPrograms).OrderBy(p => p.Facts.Difficulty).ToList();
            foreach (var p in _programs) _titles[p.Facts.Id] = p.File.Title;
        }

        public int Total => _programs.Count;
        /// <summary>The program that is on the screen, counted from 1.</summary>
        public int ProgramNumber => _index + 1;
        public IReadOnlyList<FixerEntry> Programs => _programs;
        /// <summary>The program on the screen. After the last program of a finished run it is still the last one.</summary>
        public FixerEntry Current => _programs[Math.Min(_index, _programs.Count - 1)];
        public LiveSnapshot Snapshot => _run.Snapshot;
        public int Attempts => _run.Count;
        public int Mistakes => _run.Snapshot.WrongAnswers;
        public int MistakesAllowed => GameRules.FixerMistakes;
        public bool Complete => _run.Snapshot.Ended;
        /// <summary>The line that the player has selected (counted from 1), or 0.</summary>
        public int SelectedLine { get; private set; }
        public bool ProgramRepaired => _fixed.Count == Current.File.Errors.Count;
        public int LinesRepaired => _fixed.Count;
        public bool IsRepaired(int line) => _fixed.Contains(line);
        public bool WasSoundTried(int line) => _soundTried.Contains(line);
        public bool WasWrongFix(int line, int fix) => _wrongFixes.TryGetValue(line, out var set) && set.Contains(fix);

        /// <summary>A line can be selected when it exists, has some text, and has not been repaired yet. Blank lines cannot hold an error and are not offered.</summary>
        public bool CanSelect(int line) =>
            !Complete && !ProgramRepaired && line >= 1 && line <= Current.File.Lines.Count && !_fixed.Contains(line) && Current.File.Lines[line - 1].Trim().Length > 0;

        /// <summary>The text of a line as it is now: the line that the player repaired shows the right replacement.</summary>
        public string DisplayLine(int line)
        {
            if (_fixed.Contains(line) && Current.ErrorAt(line) is { } error) return error.FixChoices[error.CorrectFixIndex];
            return Current.File.Lines[line - 1];
        }

        private static FixerErrorFile? ErrorOf(FixerEntry program, int line) => program.ErrorAt(line);

        /// <summary>
        /// The player selects a line. A line with an error only opens its four fixes (no attempt is made, so the answer is null). A line without an error is an attempt that
        /// costs a mistake, and the answer says so. <paramref name="timeMs"/> is the time since the last attempt.
        /// </summary>
        public FixerFeedback? SelectLine(int line, int timeMs)
        {
            if (!CanSelect(line)) throw new InvalidOperationException($"Line {line} cannot be selected now.");
            if (Current.IsFaulty(line)) { SelectedLine = line; return null; }
            var before = _run.Snapshot.Score;
            var snapshot = _run.Repair(Current.Facts, line, -1, timeMs);
            if (snapshot.Refused != null) throw new InvalidOperationException("The attempt was refused: " + snapshot.Refused);
            _soundTried.Add(line);
            SelectedLine = 0;
            return new FixerFeedback { Outcome = FixerOutcome.SoundLine, Line = line, Snapshot = snapshot, PointsGained = snapshot.Score - before };
        }

        /// <summary>The player chooses one of the four fixes (0 to 3) for the selected line.</summary>
        public FixerFeedback ChooseFix(int fix, int timeMs)
        {
            var line = SelectedLine;
            if (line == 0 || ErrorOf(Current, line) is not { } error) throw new InvalidOperationException("No line with an error is selected.");
            if (fix < 0 || fix >= error.FixChoices.Count) throw new ArgumentOutOfRangeException(nameof(fix));
            if (WasWrongFix(line, fix)) throw new InvalidOperationException("This fix was already tried.");
            var before = _run.Snapshot.Score;
            var snapshot = _run.Repair(Current.Facts, line, fix, timeMs);
            if (snapshot.Refused != null) throw new InvalidOperationException("The attempt was refused: " + snapshot.Refused);
            if (!snapshot.LastCorrect)
            {
                if (!_wrongFixes.TryGetValue(line, out var tried)) _wrongFixes[line] = tried = new HashSet<int>();
                tried.Add(fix);
                return new FixerFeedback { Outcome = FixerOutcome.WrongFix, Line = line, Snapshot = snapshot, PointsGained = snapshot.Score - before };
            }
            _fixed.Add(line);
            SelectedLine = 0;
            return new FixerFeedback
            {
                Outcome = ProgramRepaired ? FixerOutcome.ProgramRepaired : FixerOutcome.Repaired, Line = line, Explanation = error.Explanation,
                Snapshot = snapshot, PointsGained = snapshot.Score - before,
            };
        }

        /// <summary>The player stops choosing a fix: no line is selected. This is not an attempt and costs nothing.</summary>
        public void ClearSelection() => SelectedLine = 0;

        /// <summary>After a complete program: the next one. Does nothing while the program still has wrong lines or when the run is over.</summary>
        public bool NextProgram()
        {
            if (!ProgramRepaired || Complete || _index + 1 >= _programs.Count) return false;
            _index++;
            _fixed.Clear(); _wrongFixes.Clear(); _soundTried.Clear();
            SelectedLine = 0;
            return true;
        }

        /// <summary>The run as the server wants it: the attempts in order, with the title of the program, the line and the fix. Nothing in it says which attempts were right.</summary>
        public RunSubmission ToSubmission(DateTimeOffset startedAt, DateTimeOffset finishedAt, int? contentVersion)
        {
            var snapshot = _run.Snapshot;
            return new RunSubmission
            {
                Mode = GameRules.CodeFixer, Language = _language, StartedAt = startedAt, FinishedAt = finishedAt, Result = snapshot.Result,
                BugsAtEnd = 0, ClientScore = snapshot.Score, ContentVersion = contentVersion,
                Answers = _run.Answers.Select(a => new AnswerSubmission
                {
                    Seq = a.Seq, ProgramKind = "fixer", ProgramTitle = _titles[a.Program!.Id], TimeMs = a.TimeMs,
                    // the line counts from 1 and the fix from 0; a click on a line without an error has no fix
                    Given = a.ProgramFix < 0 ? new Dictionary<string, int> { ["line"] = a.ProgramLine } : new Dictionary<string, int> { ["line"] = a.ProgramLine, ["fix"] = a.ProgramFix },
                }).ToList(),
            };
        }
    }
}
