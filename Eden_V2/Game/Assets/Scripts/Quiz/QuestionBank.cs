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
        }

        public string Language { get; private set; } = "";
        public IReadOnlyList<Entry> All { get; private set; } = new List<Entry>();

        public static QuestionBank Load(string path)
        {
            var document = JsonSerializer.Deserialize<Document>(File.ReadAllText(path), new JsonSerializerOptions { PropertyNameCaseInsensitive = true })
                           ?? throw new InvalidDataException("The question file is empty: " + path);
            return new QuestionBank
            {
                Language = document.Language,
                All = document.Questions.Select(q => new Entry { File = q, Facts = ToFacts(q) }).ToList(),
            };
        }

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
