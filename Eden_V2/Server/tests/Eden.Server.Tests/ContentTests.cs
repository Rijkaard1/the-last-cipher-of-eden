using System.Text.RegularExpressions;
using Eden.Server.Data.Content;

namespace Eden.Server.Tests;

public class QuestionFileReaderTests
{
    private static ContentPackage Read(string json, bool legacy = false)
    {
        var package = new ContentPackage();
        QuestionFileReader.ReadJson(json, "python.json", package, legacy);
        return package;
    }

    private static string Q(string body = "", string id = "1") =>
        $$"""{ "id": {{id}}, "region": 2, "topic": "loops", "difficulty": "Amateur", "type": "MultipleChoice", "text": "How many times does the loop run?", "code": "", "choices": ["2", "3", "4"], "correctIndex": 1, "hint": "", "explanation": "range(3) gives three numbers." {{body}} }""";

    private static string File(params string[] questions) => "{ \"language\": \"Python\", \"questions\": [" + string.Join(",", questions) + "] }";

    [Fact]
    public void A_good_question_is_read_with_its_region_topic_and_answer()
    {
        var package = Read(File(Q()));
        Assert.False(package.HasErrors);
        var q = Assert.Single(package.Languages.Single().Questions);
        Assert.Equal(("python", 1, 2, "loops", 2), (q.Language, q.Id, q.Region, q.Topic, q.Difficulty));
        Assert.Equal("1", q.CorrectJson);
        Assert.Equal(["2", "3", "4"], q.Choices);
        Assert.Null(q.Code);   // an empty code is no code
    }

    [Theory]
    [InlineData("{ \"id\": 1, \"topic\": \"loops\", \"type\": \"QuickQuestion\", \"text\": \"t\", \"choices\": [\"a\",\"b\"], \"correctIndex\": 0, \"explanation\": \"e\" }", "The region is missing.")]
    [InlineData("{ \"id\": 1, \"region\": 1, \"type\": \"QuickQuestion\", \"text\": \"t\", \"choices\": [\"a\",\"b\"], \"correctIndex\": 0, \"explanation\": \"e\" }", "The topic is missing.")]
    [InlineData("{ \"id\": 1, \"region\": 9, \"topic\": \"loops\", \"type\": \"QuickQuestion\", \"text\": \"t\", \"choices\": [\"a\",\"b\"], \"correctIndex\": 0, \"explanation\": \"e\" }", "The region must be 0 to 6.")]
    [InlineData("{ \"id\": 1, \"region\": 1, \"topic\": \"cooking\", \"type\": \"QuickQuestion\", \"text\": \"t\", \"choices\": [\"a\",\"b\"], \"correctIndex\": 0, \"explanation\": \"e\" }", "The topic 'cooking' is not known.")]
    [InlineData("{ \"id\": 1, \"region\": 1, \"topic\": \"sql_joins\", \"type\": \"QuickQuestion\", \"text\": \"t\", \"choices\": [\"a\",\"b\"], \"correctIndex\": 0, \"explanation\": \"e\" }", "A topic that begins with sql_ can be used only in the SQL file.")]
    [InlineData("{ \"id\": 1, \"region\": 1, \"topic\": \"loops\", \"type\": \"Riddle\", \"text\": \"t\", \"choices\": [\"a\",\"b\"], \"correctIndex\": 0, \"explanation\": \"e\" }", "The type 'Riddle' is not supported.")]
    [InlineData("{ \"id\": 1, \"region\": 1, \"topic\": \"loops\", \"type\": \"QuickQuestion\", \"text\": \"t\", \"choices\": [\"a\",\"b\"], \"correctIndex\": 2, \"explanation\": \"e\" }", "correctIndex does not point to a choice.")]
    [InlineData("{ \"id\": 1, \"region\": 1, \"topic\": \"loops\", \"type\": \"QuickQuestion\", \"text\": \"t\", \"choices\": [\"a\",\"a\"], \"correctIndex\": 0, \"explanation\": \"e\" }", "Two choices are the same.")]
    [InlineData("{ \"id\": 1, \"region\": 1, \"topic\": \"loops\", \"type\": \"QuickQuestion\", \"text\": \"t\", \"choices\": [\"a\"], \"correctIndex\": 0, \"explanation\": \"e\" }", "A question needs 2 to 6 choices.")]
    [InlineData("{ \"id\": 1, \"region\": 1, \"topic\": \"loops\", \"type\": \"QuickQuestion\", \"text\": \"t\", \"choices\": [\"a\",\"b\"], \"correctIndex\": 0, \"explanation\": \"\" }", "Every question needs an explanation.")]
    [InlineData("{ \"id\": 0, \"region\": 1, \"topic\": \"loops\", \"type\": \"QuickQuestion\", \"text\": \"t\", \"choices\": [\"a\",\"b\"], \"correctIndex\": 0, \"explanation\": \"e\" }", "The id must be a number of 1 or more.")]
    public void A_bad_question_is_refused_with_the_reason(string question, string message)
    {
        var package = Read(File(question));
        Assert.True(package.HasErrors);
        Assert.Contains(package.Issues, i => i.IsError && i.Message == message);
        Assert.Empty(package.Languages.Single().Questions);
    }

    [Fact]
    public void All_the_problems_are_listed_not_only_the_first()
    {
        var package = Read(File(Q(id: "1").Replace("\"correctIndex\": 1", "\"correctIndex\": 7"), Q(id: "2").Replace("MultipleChoice", "Riddle"), Q(id: "3")));
        Assert.Equal(2, package.Issues.Count(i => i.IsError));
        Assert.Single(package.Languages.Single().Questions);
    }

    [Fact]
    public void The_same_id_twice_is_an_error() =>
        Assert.Contains(Read(File(Q(id: "5"), Q(id: "5"))).Issues, i => i.IsError && i.Message == "This id is used twice.");

    [Fact]
    public void A_file_of_version_1_has_no_region_or_topic_and_is_read_in_legacy_mode()
    {
        var v1 = """{ "language": "Python", "questions": [ { "id": 1, "difficulty": "Beginner", "type": "QuickQuestion", "text": "Which function shows text on the screen?", "code": "", "choices": ["echo()", "print()"], "correctIndex": 1, "hint": "", "explanation": "print() displays text." } ] }""";
        Assert.True(Read(v1).HasErrors);
        var legacy = Read(v1, legacy: true);
        Assert.False(legacy.HasErrors);
        LegacyPlacement.Apply(legacy);
        var q = legacy.Languages.Single().Questions.Single();
        Assert.Equal("printing", q.Topic);
        Assert.Equal(0, q.Region);   // a Beginner question about printing opens the prologue
    }

    [Theory]
    [InlineData("FillBlank", "fill_blank")]
    [InlineData("PredictOutput", "predict_output")]
    public void The_types_fill_blank_and_predict_output_are_accepted(string type, string database)
    {
        var package = Read(File(Q().Replace("MultipleChoice", type)));
        Assert.False(package.HasErrors);
        Assert.Equal(type, package.Languages.Single().Questions.Single().Type);
        Assert.Equal(database, ContentCatalog.TypeToDatabase[type]);
        Assert.Equal(type, ContentCatalog.DatabaseToType[database]);
    }

    [Fact]
    public void A_tag_is_read_written_and_read_again()
    {
        var package = Read(File(Q(", \"tags\": [\"close_choices\"]")));
        Assert.False(package.HasErrors);
        var q = package.Languages.Single().Questions.Single();
        Assert.Equal(["close_choices"], q.Tags);
        var written = ContentWriter.ToJson(package.Languages.Single());
        Assert.Contains("\"tags\": [", written);
        Assert.Equal(["close_choices"], Read(written).Languages.Single().Questions.Single().Tags);
        Assert.Empty(Read(File(Q())).Languages.Single().Questions.Single().Tags);
        Assert.DoesNotContain("tags", ContentWriter.ToJson(Read(File(Q())).Languages.Single()));   // a question without tags writes none
    }

    [Theory]
    [InlineData(", \"tags\": [\"funny\"]", "The tag 'funny' is not known.")]
    [InlineData(", \"tags\": [\"close_choices\", \"close_choices\"]", "The tag 'close_choices' is written twice.")]
    [InlineData(", \"tags\": \"close_choices\"", "tags must be a list of text.")]
    [InlineData(", \"tags\": [3]", "The tag '' is not known.")]
    public void A_wrong_tag_is_an_error(string body, string message)
    {
        var package = Read(File(Q(body)));
        Assert.Contains(package.Issues, i => i.IsError && i.Message == message);
    }

    [Fact]
    public void Close_choices_does_not_fit_lines_to_put_in_order()
    {
        const string order = """{ "id": 9, "region": 3, "topic": "order_lines", "type": "OrderLines", "text": "Put the lines in the right order.", "lines": ["print(total)", "total = a + 3", "a = 2"], "correctOrder": [2, 1, 0], "tags": ["close_choices"], "explanation": "A value must exist before it is used." }""";
        Assert.Contains(Read(File(order)).Issues, i => i.IsError && i.Message.StartsWith("close_choices does not fit"));
    }

    [Fact]
    public void A_contraction_is_a_warning_not_an_error()
    {
        var package = Read(File(Q().Replace("How many times does the loop run?", "Why doesn't the loop stop?")));
        Assert.False(package.HasErrors);
        Assert.Contains(package.Issues, i => !i.IsError && i.Message.Contains("doesn't"));
    }

    [Fact]
    public void Lines_must_be_put_in_order_with_every_number_once()
    {
        const string good = """{ "id": 9, "region": 3, "topic": "order_lines", "type": "OrderLines", "text": "Put the lines in the right order.", "lines": ["print(total)", "total = a + 3", "a = 2"], "correctOrder": [2, 1, 0], "explanation": "A value must exist before it is used." }""";
        var ok = Read(File(good));
        Assert.False(ok.HasErrors);
        Assert.Equal("[2,1,0]", ok.Languages.Single().Questions.Single().CorrectJson);
        Assert.Equal(3, ok.Languages.Single().Questions.Single().Choices.Count);
        Assert.True(Read(File(good.Replace("[2, 1, 0]", "[2, 1, 1]"))).HasErrors);
        Assert.True(Read(File(good.Replace("[2, 1, 0]", "[2, 1]"))).HasErrors);
    }

    [Fact]
    public void An_unknown_language_and_broken_json_are_refused()
    {
        Assert.Contains(Read("{ \"language\": \"Cobol\", \"questions\": [] }").Issues, i => i.IsError);
        Assert.True(Read("{ not json").HasErrors);
        Assert.True(Read("[1,2]").HasErrors);
        Assert.True(Read("{ \"language\": \"Python\" }").HasErrors);
    }

    private const string Program = """
        "finalChallenge": { "title": "The Last Cipher", "description": "Find every wrong line.", "passcode": "HOPE-5040",
          "lines": ["a", "b", "c", "d"],
          "errors": [
            { "line": 1, "fixChoices": ["x", "y"], "correctFixIndex": 1, "explanation": "e", "hint": "h" },
            { "line": 2, "fixChoices": ["x", "y"], "correctFixIndex": 0, "explanation": "e", "hint": "h" },
            { "line": 4, "fixChoices": ["x", "y", "z"], "correctFixIndex": 2, "explanation": "e", "hint": "h" } ] }
        """;

    [Fact]
    public void A_final_program_is_read_and_checked()
    {
        var package = Read("{ \"language\": \"Python\", \"questions\": [" + Q() + "], " + Program + " }");
        Assert.False(package.HasErrors);
        var p = package.Languages.Single().FinalChallenge!;
        Assert.Equal("HOPE-5040", p.Passcode);
        Assert.Equal(3, p.Errors.Count);
        Assert.Equal(2, p.Errors[2].CorrectFixIndex);
    }

    [Theory]
    [InlineData("\"line\": 4,", "\"line\": 9,")]                         // a line that is not in the program
    [InlineData("\"correctFixIndex\": 2", "\"correctFixIndex\": 5")]      // a fix that does not exist
    [InlineData("\"passcode\": \"HOPE-5040\"", "\"passcode\": \"\"")]     // no passcode
    [InlineData("\"line\": 2,", "\"line\": 1,")]                          // two errors on one line
    public void A_bad_final_program_is_refused(string from, string to)
    {
        var json = "{ \"language\": \"Python\", \"questions\": [" + Q() + "], " + Program.Replace(from, to) + " }";
        Assert.True(Read(json).HasErrors);
    }

    private static readonly string Scorpion = Program.Replace("\"finalChallenge\": ", "")
        .Replace("[\"x\", \"y\", \"z\"]", "[\"x\", \"y\"]")
        .Replace("[\"x\", \"y\"]", "[\"x\", \"y\", \"z\", \"w\"]");

    private static ContentPackage ReadScorpions(string programs) =>
        Read($$"""{ "language": "Python", "questions": [{{Q()}}], "scorpionPrograms": {{programs}} }""");

    [Fact]
    public void Scorpion_programs_have_their_own_titles_and_need_three_repairs()
    {
        var package = ReadScorpions($"[{Scorpion}]");
        Assert.False(package.HasErrors);
        var file = Assert.Single(package.Languages);
        Assert.Null(file.FinalChallenge);
        Assert.Empty(file.FixerPrograms);
        Assert.Equal("HOPE-5040", Assert.Single(file.ScorpionPrograms).Passcode);
        Assert.True(ReadScorpions($"[{Scorpion}, {Scorpion}]").HasErrors);
        Assert.True(ReadScorpions("null").HasErrors);
        Assert.True(ReadScorpions("[null]").HasErrors);
        var two = Scorpion[..Scorpion.LastIndexOf('{')].TrimEnd().TrimEnd(',') + "] }";
        Assert.Contains(ReadScorpions($"[{two}]").Issues, i => i.Message.Contains("at least 3 wrong lines"));
    }

    [Theory]
    [InlineData("\"HOPE-5040\"", "\" \"")]
    [InlineData("\"passcode\"", "\"difficulty\": \"Legend\", \"passcode\"")]
    [InlineData("\"hint\": \"h\"", "\"hint\": \"\"")]
    [InlineData("\"z\", \"w\"", "\"z\"")]
    [InlineData("\"w\"", "\"x\"")]
    [InlineData("\"w\"", "\"a\"")]
    [InlineData("\"line\": 2", "\"line\": 1")]
    [InlineData("\"correctFixIndex\": 2", "\"correctFixIndex\": 4")]
    public void A_bad_scorpion_program_is_refused(string from, string to)
    {
        Assert.Contains(from, Scorpion);
        Assert.True(ReadScorpions("[" + Scorpion.Replace(from, to) + "]").HasErrors);
    }

    private const string Fixer = """
        { "title": "The Missing Colon", "description": "This program should print Hot. Find the wrong line and choose the right fix.", "difficulty": "Beginner",
          "lines": ["t = 31", "if t > 30", "    print(\"Hot\")"],
          "errors": [ { "line": 2, "fixChoices": ["if t = 30:", "if t > 30:", "if t > 30;", "if (t > 30)"], "correctFixIndex": 1, "explanation": "A colon opens the block.", "hint": "Look at the end of the line." } ] }
        """;

    private static ContentPackage ReadFixers(string fixers) => Read("{ \"language\": \"Python\", \"questions\": [" + Q() + "], \"fixerPrograms\": [" + fixers + "] }");

    [Fact]
    public void A_code_fixer_program_is_read_and_checked()
    {
        var package = ReadFixers(Fixer);
        Assert.False(package.HasErrors, string.Join("\n", package.Issues));
        var f = package.Languages.Single().FixerPrograms.Single();
        Assert.Equal("The Missing Colon", f.Title);
        Assert.Equal(1, f.Difficulty);
        Assert.Equal("", f.Passcode);
        Assert.Equal(1, f.Errors.Single().CorrectFixIndex);
        Assert.Null(package.Languages.Single().FinalChallenge);
    }

    [Theory]
    [InlineData("\"difficulty\": \"Beginner\"", "\"difficulty\": \"Easy\"")]                              // an unknown difficulty
    [InlineData("\"Beginner\",", "\"Beginner\", \"passcode\": \"X\",")]                                    // a Code Fixer program has no passcode
    [InlineData("\"if t > 30;\", ", "")]                                                                // three fix choices only
    [InlineData("\"if t = 30:\"", "\"if t > 30\"")]                                                       // a fix choice is the wrong line itself
    [InlineData("\"if t > 30:\", \"if t > 30;\"", "\"if t > 30:\", \"if t > 30:\"")]                     // two fix choices that are the same
    [InlineData("\"hint\": \"Look at the end of the line.\"", "\"hint\": \"\"")]                            // no hint
    [InlineData("\"errors\": [ { \"line\": 2,", "\"errors\": [ { \"line\": 7,")]                         // a line that is not in the program
    public void A_bad_code_fixer_program_is_refused(string from, string to)
    {
        Assert.Contains(from, Fixer);
        Assert.True(ReadFixers(Fixer.Replace(from, to)).HasErrors);
    }

    [Fact]
    public void A_code_fixer_program_needs_one_to_three_wrong_lines_and_a_unique_title()
    {
        var none = Fixer[..Fixer.IndexOf("\"errors\"", StringComparison.Ordinal)] + "\"errors\": [] }";
        Assert.True(ReadFixers(none).HasErrors);
        Assert.True(ReadFixers(Fixer + "," + Fixer).HasErrors);   // the same title twice
        var many = string.Join(", ", Enumerable.Range(1, 15).Select(i => "\"x" + i + "\""));
        var tooLong = Fixer.Replace("[\"t = 31\", \"if t > 30\", \"    print(\\\"Hot\\\")\"]", "[" + many + "]");
        Assert.True(ReadFixers(tooLong).HasErrors);
    }

    [Fact]
    public void Two_files_of_one_language_are_an_error()
    {
        var dir = Directory.CreateTempSubdirectory("eden_q_").FullName;
        try
        {
            System.IO.File.WriteAllText(Path.Combine(dir, "python.json"), File(Q()));
            System.IO.File.WriteAllText(Path.Combine(dir, "python2.json"), File(Q()));
            Assert.Contains(QuestionFileReader.ReadFolder(dir).Issues, i => i.IsError && i.Message.Contains("Two files"));
            Assert.True(QuestionFileReader.ReadFolder(Path.Combine(dir, "nothing")).HasErrors);
        }
        finally { Directory.Delete(dir, true); }
    }
}

/// <summary>The real files of Eden_V2/Content, as they are shipped with the server.</summary>
public class ShippedContentTests
{
    private static readonly string Folder = Path.Combine(AppContext.BaseDirectory, "content", "questions");
    private static readonly Lazy<ContentPackage> Package = new(() => QuestionFileReader.ReadFolder(Folder));

    [Fact]
    public void The_shipped_questions_and_9_final_programs_are_read_without_an_error()
    {
        Assert.False(Package.Value.HasErrors, string.Join("\n", Package.Value.Issues.Where(i => i.IsError)));
        Assert.Equal(9, Package.Value.Languages.Count);
        Assert.True(Package.Value.QuestionCount >= 495);   // the 495 of version 1 and the new questions of the waves
        Assert.All(Package.Value.Languages, l => Assert.NotNull(l.FinalChallenge));
        Assert.All(Package.Value.Languages, l =>
        {
            var ids = l.Questions.Select(q => q.Id).ToList();
            Assert.Equal(ids.Count, ids.Distinct().Count());
            Assert.All(Enumerable.Range(1, 55), id => Assert.Contains(id, ids));   // the questions of version 1 keep their ids
            Assert.All(ids, id => Assert.InRange(id, 1, 999));   // the ids from 1000 are the synthetic questions of the tests
        });
        Assert.DoesNotContain(Package.Value.Issues, i => !i.IsError);   // formal English: no contraction
    }

    [Fact]
    public void Every_question_has_a_region_a_known_topic_and_an_explanation()
    {
        Assert.All(Package.Value.Languages.SelectMany(l => l.Questions), q =>
        {
            Assert.InRange(q.Region!.Value, 0, 6);
            Assert.True(ContentCatalog.TopicHomeRegion.ContainsKey(q.Topic!), $"{q.Language} #{q.Id}: {q.Topic}");
            Assert.False(string.IsNullOrWhiteSpace(q.Explanation));
            // the SQL file uses its own topics (sql_*) and also order_lines and fixing_code of the plan; the other languages never use sql_*
            if (q.Language == "sql") Assert.True(q.Topic!.StartsWith("sql_") || q.Topic is "order_lines" or "fixing_code", $"sql #{q.Id} {q.Topic}");
            else Assert.False(q.Topic!.StartsWith("sql_"), $"{q.Language} #{q.Id} {q.Topic}");
        });
    }

    [Fact]
    public void The_prologue_and_the_first_three_regions_have_questions_in_every_language()
    {
        // Step Q4 of the question plan put every question of version 1 into the region of its topic. The old questions have almost
        // nothing for regions 4 to 6 (classes, searching, debugging), so those are filled by new questions (Content/plan/coverage_report.md).
        foreach (var l in Package.Value.Languages)
            for (var region = 0; region <= 3; region++)
                Assert.True(l.Questions.Count(q => q.Region == region) >= 1, $"{l.Language} region {region}");
    }

    [Fact]
    public void Every_question_is_in_a_region_that_teaches_its_topic_or_a_later_one_than_the_prologue()
    {
        foreach (var q in Package.Value.Languages.SelectMany(l => l.Questions))
        {
            var home = ContentCatalog.TopicHomeRegion[q.Topic!];
            // the Prologue (region 0) previews printing, variables and conditions; every other question is not before the region of its topic
            Assert.True(q.Region == 0 ? q.Topic is "printing" or "variables" or "conditions" or "sql_select" : q.Region >= home, $"{q.Language} #{q.Id} {q.Topic} in region {q.Region}");
        }
    }

    [Fact]
    public void The_files_are_written_and_read_again_without_a_change()
    {
        foreach (var file in Package.Value.Languages)
        {
            var again = new ContentPackage();
            QuestionFileReader.ReadJson(ContentWriter.ToJson(file), file.FileName, again, legacy: false);
            Assert.False(again.HasErrors);
            var back = again.Languages.Single();
            Assert.Equal(file.Questions.Select(q => (q.Id, q.Region, q.Topic, q.Type, q.Text, q.Code, q.CorrectJson, q.Explanation, string.Join("|", q.Choices))),
                         back.Questions.Select(q => (q.Id, q.Region, q.Topic, q.Type, q.Text, q.Code, q.CorrectJson, q.Explanation, string.Join("|", q.Choices))));
            Assert.Equal(file.FinalChallenge!.Passcode, back.FinalChallenge!.Passcode);
            Assert.Equal(3, file.ScorpionPrograms.Count);
            Assert.Equal(System.Text.Json.JsonSerializer.Serialize(file.ScorpionPrograms),
                         System.Text.Json.JsonSerializer.Serialize(back.ScorpionPrograms));
            Assert.Equal(file.FixerPrograms.Select(f => (f.Title, f.Difficulty, string.Join("|", f.Lines), string.Join("|", f.Errors.Select(e => e.Line + ":" + e.CorrectFixIndex + ":" + string.Join("/", e.FixChoices))))),
                         back.FixerPrograms.Select(f => (f.Title, f.Difficulty, string.Join("|", f.Lines), string.Join("|", f.Errors.Select(e => e.Line + ":" + e.CorrectFixIndex + ":" + string.Join("/", e.FixChoices))))));
        }
    }

    [Fact]
    public void The_manifest_is_read()
    {
        var manifest = ContentImporter.ReadManifest(Folder);   // it is found in the folder above
        Assert.Equal(1, manifest.ContentVersion);
        Assert.Empty(manifest.ReleasedLanguages);
    }

    [Fact]
    public void The_lists_of_the_importer_are_the_same_as_the_fixed_data_of_the_database()
    {
        var seed = File.ReadAllText(Path.Combine(AppContext.BaseDirectory, "migrations", "seed_postgres.sql"));
        var topics = Regex.Matches(seed, @"\(\s*\d+,\s*'(?<code>[a-z_]+)',\s*'[^']*',\s*(?<region>\d)\)")
            .Where(m => ContentCatalog.TopicHomeRegion.ContainsKey(m.Groups["code"].Value) || m.Groups["code"].Value.Length > 0)
            .ToDictionary(m => m.Groups["code"].Value, m => int.Parse(m.Groups["region"].Value));
        foreach (var (code, home) in ContentCatalog.TopicHomeRegion) Assert.True(topics.TryGetValue(code, out var region) && region == home, code);
        Assert.Equal(29, ContentCatalog.TopicHomeRegion.Count);

        var block = seed[seed.IndexOf("INSERT INTO languages", StringComparison.Ordinal)..];
        block = block[..block.IndexOf(';')];
        var languages = Regex.Matches(block, @"\(\d,\s*'(?<code>[a-z]+)'").Select(m => m.Groups["code"].Value).ToList();
        Assert.Equal(languages.Order(), ContentCatalog.LanguageCodes.Order());
    }
}

public class LegacyPlacementTests
{
    private static QuestionDef Q(string text, string type = "MultipleChoice", string? code = null, int difficulty = 1, string language = "python") =>
        new() { Id = 1, Language = language, Text = text, Type = type, Code = code, Difficulty = difficulty, Choices = ["a", "b"], Explanation = "e" };

    [Theory]
    [InlineData("Which loop prints the numbers 0 to 4?", "CorrectLoop", null, "loops")]
    [InlineData("You need to keep the scores of five rounds.", "CorrectDataStructure", null, "collections")]
    [InlineData("Which module gives you the square root function?", "CorrectModule", null, "functions")]
    [InlineData("This code stops working because of a missing exception handler.", "FindError", null, "errors")]
    [InlineData("What does this code print?", "MultipleChoice", "def f(n):\n    return n", "functions")]
    [InlineData("How do you sort the list in descending order?", "MultipleChoice", null, "sorting")]
    [InlineData("What does the keyword private do?", "MultipleChoice", null, "encapsulation")]
    [InlineData("Which function shows text on the screen?", "QuickQuestion", null, "printing")]
    public void The_topic_comes_from_the_type_and_the_words(string text, string type, string? code, string topic) =>
        Assert.Equal(topic, LegacyPlacement.Topic(Q(text, type, code)));

    [Theory]
    [InlineData("Which statement adds a new row to a table?", null, "sql_modify")]
    [InlineData("What does this query return?", "SELECT team, COUNT(*) FROM players GROUP BY team;", "sql_aggregates")]
    [InlineData("What does this query return?", "SELECT p.name FROM players p JOIN teams t ON t.id = p.team;", "sql_joins")]
    [InlineData("Which keyword reads rows from a table?", null, "sql_select")]
    [InlineData("This code builds a query from what the user typed. What is the danger?", null, "sql_security")]
    public void Sql_questions_get_the_sql_topics(string text, string? code, string topic) =>
        Assert.Equal(topic, LegacyPlacement.Topic(Q(text, "MultipleChoice", code, language: "sql")));

    [Fact]
    public void The_regions_fill_evenly_and_a_harder_question_never_comes_before_an_easier_region()
    {
        var file = new LanguageContent { Language = "python" };
        var id = 1;
        foreach (var (difficulty, count) in new[] { (1, 17), (2, 15), (3, 13), (4, 10) })
            for (var i = 0; i < count; i++)
                file.Questions.Add(new QuestionDef { Id = id++, Language = "python", Difficulty = difficulty, Text = "What does this code print?", Type = "MultipleChoice", Choices = ["a", "b"], Explanation = "e", Topic = i % 3 == 0 ? "loops" : i % 3 == 1 ? "functions" : "classes" });
        var package = new ContentPackage();
        package.Languages.Add(file);
        LegacyPlacement.Apply(package);

        var byRegion = file.Questions.GroupBy(q => q.Region!.Value).ToDictionary(g => g.Key, g => g.Count());
        Assert.All(Enumerable.Range(1, 6), r => Assert.InRange(byRegion[r], 4, 14));
        Assert.True(file.Questions.Where(q => q.Difficulty == 1).Max(q => q.Region) <= file.Questions.Where(q => q.Difficulty == 4).Min(q => q.Region));
        Assert.All(file.Questions.Where(q => q.Difficulty == 1), q => Assert.InRange(q.Region!.Value, 0, 2));
        Assert.All(file.Questions.Where(q => q.Difficulty == 4), q => Assert.InRange(q.Region!.Value, 5, 6));
    }
}
