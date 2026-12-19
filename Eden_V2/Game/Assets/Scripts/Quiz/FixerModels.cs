using System.Collections.Generic;
using System.Linq;
using Eden.Core;

namespace Eden.Game
{
    /// <summary>One wrong line of a Code Fixer program, with its four replacements (the format of <c>fixerPrograms</c> in Content/questions/&lt;language&gt;.json).</summary>
    public sealed class FixerErrorFile
    {
        /// <summary>The number of the wrong line, counted from 1.</summary>
        public int Line { get; set; }
        public List<string> FixChoices { get; set; } = new List<string>();
        public int CorrectFixIndex { get; set; }
        public string Explanation { get; set; } = "";
        public string Hint { get; set; } = "";
    }

    public sealed class FixerProgramFile
    {
        public string Title { get; set; } = "";
        public string Description { get; set; } = "";
        public string Difficulty { get; set; } = "";
        /// <summary>The program as the player sees it: the wrong lines are already in it.</summary>
        public List<string> Lines { get; set; } = new List<string>();
        public List<FixerErrorFile> Errors { get; set; } = new List<FixerErrorFile>();
    }

    /// <summary>A Code Fixer program with what the rules of <c>Eden.Core</c> need to know about it.</summary>
    public sealed class FixerEntry
    {
        public FixerProgramFile File { get; set; } = new FixerProgramFile();
        public ProgramFacts Facts { get; set; } = new ProgramFacts();

        public FixerErrorFile? ErrorAt(int line) => File.Errors.FirstOrDefault(e => e.Line == line);
        public bool IsFaulty(int line) => ErrorAt(line) != null;
    }
}
