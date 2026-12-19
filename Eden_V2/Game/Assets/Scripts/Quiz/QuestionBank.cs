using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.Json;
using Eden.Client;
using Eden.Core;

namespace Eden.Game
{
    /// <summary>The question file of one language (the file format of Content/questions/&lt;language&gt;.json), with what the rules need to know about each question.</summary>
    public sealed class QuestionBank
    {
        public sealed class Entry
        {
            public QuestionFile File { get; set; } = new QuestionFile();
            public QuestionFacts Facts { get; set; } = new QuestionFacts();
            /// <summary>The slice plays questions with choices (lines to put in order come with their own screen later).</summary>
            public bool HasChoices => File.Choices != null && File.Choices.Count > 0;
        }

        private sealed class Document
        {
            public string Language { get; set; } = "";
            public List<QuestionFile> Questions { get; set; } = new List<QuestionFile>();
            public List<FixerProgramFile> FixerPrograms { get; set; } = new List<FixerProgramFile>();
        }

        public string Language { get; private set; } = "";
        public IReadOnlyList<Entry> All { get; private set; } = new List<Entry>();
        /// <summary>The Code Fixer programs of the language (15 in the first release), in the order of the file.</summary>
        public IReadOnlyList<FixerEntry> FixerPrograms { get; private set; } = new List<FixerEntry>();

        public static QuestionBank Load(string path)
        {
            var document = JsonSerializer.Deserialize<Document>(File.ReadAllText(path), new JsonSerializerOptions { PropertyNameCaseInsensitive = true })
                           ?? throw new InvalidDataException("The question file is empty: " + path);
            return new QuestionBank
            {
                Language = document.Language,
                All = document.Questions.Select(q => new Entry { File = q, Facts = ToFacts(q) }).ToList(),
                // the id of a program is its place in the file: it only has to be different for each program of one run (the server finds a program by its title)
                FixerPrograms = document.FixerPrograms.Select((p, i) => new FixerEntry { File = p, Facts = ToFacts(p, i + 1) }).ToList(),
            };
        }

        /// <summary>The number of a difficulty name of the content files: Beginner 1, Amateur 2, Professional 3, Legend 4.</summary>
        public static int DifficultyNumber(string name) => name switch
        {
            "Beginner" => 1, "Amateur" => 2, "Professional" => 3, "Legend" => 4,
            _ => throw new InvalidDataException("Unknown difficulty: " + name),
        };

        public static ProgramFacts ToFacts(FixerProgramFile p, int id) => new ProgramFacts
        {
            Id = id, Kind = "fixer", Difficulty = DifficultyNumber(p.Difficulty), LineCount = p.Lines.Count,
            Errors = p.Errors.Select(e => new ProgramErrorFacts { Line = e.Line, FixCount = e.FixChoices.Count, CorrectFix = e.CorrectFixIndex }).ToList(),
        };

        public static QuestionFacts ToFacts(QuestionFile q)
        {
            var orderLines = q.Choices == null && q.Lines != null;
            return new QuestionFacts
            {
                Id = q.Id, RegionId = q.Region, IsOrderLines = orderLines, ChoiceCount = q.Choices?.Count ?? 0,
                CorrectIndex = q.CorrectIndex ?? 0, CorrectOrder = q.CorrectOrder?.ToArray(),
            };
        }

        public IEnumerable<Entry> Region(int regionId) => All.Where(e => e.Facts.RegionId == regionId).OrderBy(e => e.Facts.Id);
    }
}
