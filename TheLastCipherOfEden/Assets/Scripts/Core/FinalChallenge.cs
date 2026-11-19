using System;

namespace Eden.Core
{
    /// <summary>One wrong line of the Boss Bug's program, as written in the JSON file.</summary>
    [Serializable]
    public class ProgramError
    {
        public int line;               // line number in the program (1 = first line)
        public string[] fixChoices;    // possible replacements for that line
        public int correctFixIndex;    // position of the right fix in fixChoices
        public string explanation;
        public string hint;            // a clue for the final-challenge hint; it must not give the fix away

        [NonSerialized] public bool isFixed;
    }

    /// <summary>The final program of one language, as written in the JSON file.</summary>
    [Serializable]
    public class FinalChallengeData
    {
        public string title;
        public string description;
        public string[] lines;         // the program with its errors, one entry per line
        public ProgramError[] errors;
        public string passcode;        // what the fixed program prints
    }

    public enum FixResult
    {
        NeedsFix,        // the selected line really has an error: show its fix choices
        Fixed,           // right fix for a wrong line
        WrongFix,        // the line is wrong but this fix is not the right one (costs a mistake)
        LineIsFine,      // the player picked a line that has no error (adds a bug to the cell)
        AlreadyFixed     // nothing happens
    }

    /// <summary>
    /// The last task: fix every error in the program to reveal the passcode.
    /// A wrong fix is a mistake: 3 are allowed, one more and the challenge is failed.
    /// Picking a line that has no error adds a bug to the cell instead (see GameSession).
    /// One free hint points to a line that still has an error and gives a clue about it.
    /// </summary>
    public class FinalChallenge
    {
        private readonly FinalChallengeData data;
        private readonly string[] currentLines;

        public int Mistakes { get; private set; }
        public int MaxMistakes { get { return GameRules.MaxFinalMistakes; } }

        /// <summary>Hints still available in this challenge.</summary>
        public int HintsLeft { get; private set; }

        /// <summary>The line the last hint pointed to, or -1 when no hint was used.</summary>
        public int HintedLine { get; private set; }

        public FinalChallenge(FinalChallengeData data)
        {
            if (data == null) throw new ArgumentNullException("data");
            this.data = data;
            currentLines = (string[])data.lines.Clone();
            foreach (var e in data.errors) e.isFixed = false;
            HintsLeft = GameRules.FinalHints;
            HintedLine = -1;
        }

        /// <summary>
        /// Uses one hint: returns the first line (from the top) that still has an error, with its clue.
        /// Returns null when no hint is left or the challenge is over. A hint costs nothing.
        /// </summary>
        public ProgramError UseHint()
        {
            if (HintsLeft <= 0 || IsFailed || IsAllFixed) return null;

            ProgramError first = null;
            foreach (var e in data.errors)
                if (!e.isFixed && (first == null || e.line < first.line)) first = e;
            if (first == null) return null;

            HintsLeft--;
            HintedLine = first.line;
            return first;
        }

        public string Title { get { return data.title; } }
        public string Description { get { return data.description; } }

        /// <summary>The program as it looks now (fixed lines show their corrected code).</summary>
        public string[] Lines { get { return currentLines; } }

        public int ErrorCount { get { return data.errors.Length; } }

        public int FixedCount
        {
            get
            {
                int n = 0;
                foreach (var e in data.errors) if (e.isFixed) n++;
                return n;
            }
        }

        public bool IsAllFixed { get { return FixedCount == ErrorCount; } }
        public bool IsFailed { get { return Mistakes > GameRules.MaxFinalMistakes; } }

        /// <summary>The error on a line, or null when that line is fine.</summary>
        public ProgramError GetError(int lineNumber)
        {
            foreach (var e in data.errors)
                if (e.line == lineNumber) return e;
            return null;
        }

        /// <summary>The player says a line is wrong. For a fine line, GameSession adds a bug to the cell.</summary>
        public FixResult SelectLine(int lineNumber)
        {
            if (IsFailed || IsAllFixed) return FixResult.AlreadyFixed;

            var error = GetError(lineNumber);
            if (error == null) return FixResult.LineIsFine;
            return error.isFixed ? FixResult.AlreadyFixed : FixResult.NeedsFix;
        }

        /// <summary>The player picks a fix for a wrong line.</summary>
        public FixResult CheckFix(int lineNumber, int fixIndex)
        {
            if (IsFailed || IsAllFixed) return FixResult.AlreadyFixed;

            var error = GetError(lineNumber);
            if (error == null) return FixResult.LineIsFine;
            if (error.isFixed) return FixResult.AlreadyFixed;

            if (fixIndex != error.correctFixIndex)
            {
                Mistakes++;
                return FixResult.WrongFix;
            }

            error.isFixed = true;
            currentLines[lineNumber - 1] = error.fixChoices[fixIndex];
            return FixResult.Fixed;
        }

        /// <summary>The passcode, or null while the program still has errors.</summary>
        public string RevealPasscode()
        {
            return IsAllFixed && !IsFailed ? data.passcode : null;
        }
    }
}
