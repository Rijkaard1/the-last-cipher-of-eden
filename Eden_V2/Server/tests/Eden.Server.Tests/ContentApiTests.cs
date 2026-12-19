using System.Net;
using System.Net.Http.Json;
using System.Text.Json;
using Eden.Server.Data;
using Eden.Server.Data.Content;
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Mvc.Testing;
using Npgsql;

namespace Eden.Server.Tests;

/// <summary>One server for the class. Every test begins with <see cref="ResetAsync"/>, so the tests do not depend on their order.</summary>
public sealed class ContentFixture : IAsyncLifetime
{
    public NpgsqlDataSource? Data { get; private set; }
    public WebApplicationFactory<Program>? Factory { get; private set; }
    public HttpClient Client { get; private set; } = null!;
    public static readonly string ContentFolder = Path.Combine(AppContext.BaseDirectory, "content", "questions");

    public async Task InitializeAsync()
    {
        if (PlayerFixture.Connection is null) return;
        Data = NpgsqlDataSource.Create(ConnectionStrings.ToNpgsql(PlayerFixture.Connection));
        await WipeAsync();
        Factory = new WebApplicationFactory<Program>().WithWebHostBuilder(b =>
        {
            b.UseEnvironment("Testing");
            b.UseSetting("ConnectionStrings:Default", PlayerFixture.Connection);
            b.UseSetting("Database:MigrateOnStart", "false");
            b.UseSetting("Content:ImportOnStart", "false");
            b.UseSetting("RateLimits:AnonymousPerMinute", "100000");
        });
        Client = Factory.CreateClient();
    }

    public async Task WipeAsync()
    {
        await using var cmd = Data!.CreateCommand("DROP SCHEMA public CASCADE; CREATE SCHEMA public;");
        await cmd.ExecuteNonQueryAsync();
    }

    /// <summary>An empty database, built by the migrations and filled with the shipped content (version 1, nothing released).</summary>
    public async Task ResetAsync()
    {
        await WipeAsync();
        await new MigrationRunner(Data!, Microsoft.Extensions.Logging.Abstractions.NullLogger<MigrationRunner>.Instance).RunAsync(Path.Combine(AppContext.BaseDirectory, "migrations"));
        await new ContentImporter(Data!).ImportAsync(QuestionFileReader.ReadFolder(ContentFolder), ContentImporter.ReadManifest(ContentFolder));
    }

    public async Task DisposeAsync()
    {
        Factory?.Dispose();
        if (Data is not null) await Data.DisposeAsync();
    }
}

[Collection("database")]
public sealed class ContentApiTests(ContentFixture fx) : IClassFixture<ContentFixture>
{
    private static readonly string Folder = ContentFixture.ContentFolder;
    private static readonly Lazy<ContentPackage> Shipped = new(() => QuestionFileReader.ReadFolder(Folder));
    private static int ShippedCount(string language) => Shipped.Value.Languages.Single(l => l.Language == language).Questions.Count;

    private async Task<T> Scalar<T>(string sql, params (string Name, object Value)[] args)
    {
        await using var cmd = fx.Data!.CreateCommand(sql);
        foreach (var (n, v) in args) cmd.Parameters.AddWithValue(n, v);
        return (T)(await cmd.ExecuteScalarAsync())!;
    }

    private async Task<JsonElement> Get(string path, HttpStatusCode expected = HttpStatusCode.OK)
    {
        var response = await fx.Client.GetAsync("/api/v1" + path);
        Assert.Equal(expected, response.StatusCode);
        return await response.Content.ReadFromJsonAsync<JsonElement>();
    }

    private async Task Release(string code) { await using var cmd = fx.Data!.CreateCommand("UPDATE languages SET is_released = true WHERE code = @c"); cmd.Parameters.AddWithValue("c", code); await cmd.ExecuteNonQueryAsync(); }

    // ---- the import when the server starts ----------------------------------------------------------------------------------------

    [FactIfDb]
    public async Task The_server_imported_all_the_shipped_questions_and_the_9_final_programs_when_it_started()
    {
        await fx.WipeAsync();
        using (var server = new WebApplicationFactory<Program>().WithWebHostBuilder(b =>
        {
            b.UseEnvironment("Testing");
            b.UseSetting("ConnectionStrings:Default", PlayerFixture.Connection!);   // migrations and the content import are on by default
        })) server.CreateClient();
        Assert.Equal(Shipped.Value.QuestionCount, await Scalar<int>("SELECT count(*)::int FROM questions"));
        Assert.Equal(ShippedCount("python"), await Scalar<int>("SELECT count(*)::int FROM questions q JOIN languages l ON l.id = q.language_id WHERE l.code = 'python'"));
        Assert.Equal(9, await Scalar<int>("SELECT count(*)::int FROM programs WHERE kind = 'final'"));
        Assert.Equal(0, await Scalar<int>("SELECT count(*)::int FROM questions WHERE content_version <> 1 OR NOT active"));
        Assert.Equal("HOPE-5040", await Scalar<string>("SELECT p.passcode FROM programs p JOIN languages l ON l.id = p.language_id WHERE l.code = 'python' AND p.kind = 'final'"));
        Assert.StartsWith("The Boss Bug", await Scalar<string>("SELECT p.description FROM programs p JOIN languages l ON l.id = p.language_id WHERE l.code = 'python' AND p.kind = 'final'"));
        Assert.Equal(Shipped.Value.Languages.Sum(l => l.FixerPrograms.Count), await Scalar<int>("SELECT count(*)::int FROM programs WHERE kind = 'fixer'"));
        Assert.Equal(0, await Scalar<int>("SELECT count(*)::int FROM languages WHERE is_released"));   // the manifest releases nothing yet
    }

    [FactIfDb]
    public async Task Importing_the_same_files_again_changes_nothing()
    {
        await fx.ResetAsync();
        var package = QuestionFileReader.ReadFolder(Folder);
        var report = await new ContentImporter(fx.Data!).ImportAsync(package, ContentImporter.ReadManifest(Folder));
        Assert.Equal(0, report.Changed);
        Assert.All(report.Languages, l => Assert.Equal(ShippedCount(l.Language), l.Unchanged));
        Assert.Equal(Shipped.Value.QuestionCount, await Scalar<int>("SELECT count(*)::int FROM questions"));
    }

    [FactIfDb]
    public async Task A_changed_question_gets_the_new_version_and_the_others_keep_theirs()
    {
        await fx.ResetAsync();
        var package = QuestionFileReader.ReadFolder(Folder);
        package.Languages.Single(l => l.Language == "java").Questions.Single(q => q.Id == 7).Explanation += " (corrected)";
        var report = await new ContentImporter(fx.Data!).ImportAsync(package, new ContentManifest { ContentVersion = 2, Note = "A correction" });

        Assert.Equal(1, report.Changed);
        Assert.Equal(1, report.Languages.Single(l => l.Language == "java").Updated);
        Assert.Equal(1, await Scalar<int>("SELECT count(*)::int FROM questions WHERE content_version = 2"));
        Assert.Equal(2, await Scalar<int>("SELECT count(*)::int FROM content_versions"));

        await Release("java");
        var since1 = await Get("/content/questions/java?since=1");
        Assert.Equal(2, since1.GetProperty("contentVersion").GetInt32());
        var only = Assert.Single(since1.GetProperty("questions").EnumerateArray().ToList());
        Assert.Equal(7, only.GetProperty("id").GetInt32());
        Assert.EndsWith("(corrected)", only.GetProperty("explanation").GetString());
        Assert.Equal(JsonValueKind.Null, since1.GetProperty("finalChallenge").ValueKind);   // the program did not change
        Assert.Equal(ShippedCount("java"), (await Get("/content/questions/java")).GetProperty("questions").GetArrayLength());
    }

    [FactIfDb]
    public async Task A_question_that_is_left_out_is_switched_off_not_deleted_and_the_game_is_told_to_remove_it()
    {
        await fx.ResetAsync();
        var package = QuestionFileReader.ReadFolder(Folder);
        var file = package.Languages.Single(l => l.Language == "rust");
        file.Questions.RemoveAll(q => q.Id == 55);
        await new ContentImporter(fx.Data!).ImportAsync(package, new ContentManifest { ContentVersion = 3 }, deactivateMissing: true);

        Assert.Equal(ShippedCount("rust"), await Scalar<int>("SELECT count(*)::int FROM questions q JOIN languages l ON l.id = q.language_id WHERE l.code = 'rust'"));   // still there
        Assert.False(await Scalar<bool>("SELECT active FROM questions q JOIN languages l ON l.id = q.language_id WHERE l.code = 'rust' AND source_id = 55"));

        await Release("rust");
        var slice = await Get("/content/questions/rust?since=2");
        Assert.Equal(55, Assert.Single(slice.GetProperty("removed").EnumerateArray().ToList()).GetInt32());
        Assert.Equal(0, slice.GetProperty("questions").GetArrayLength());
        Assert.Equal(ShippedCount("rust") - 1, (await Get("/content/questions/rust")).GetProperty("questions").GetArrayLength());

        // putting it back switches it on again
        await new ContentImporter(fx.Data!).ImportAsync(QuestionFileReader.ReadFolder(Folder), new ContentManifest { ContentVersion = 4 });
        Assert.True(await Scalar<bool>("SELECT active FROM questions q JOIN languages l ON l.id = q.language_id WHERE l.code = 'rust' AND source_id = 55"));
    }

    [FactIfDb]
    public async Task Files_with_errors_are_not_imported()
    {
        await fx.ResetAsync();
        var package = QuestionFileReader.ReadFolder(Folder);
        package.Issues.Add(new ContentIssue(true, "x", "broken"));
        var before = await Scalar<int>("SELECT count(*)::int FROM content_versions");
        await Assert.ThrowsAsync<InvalidOperationException>(() => new ContentImporter(fx.Data!).ImportAsync(package, new ContentManifest { ContentVersion = 9 }));
        Assert.Equal(before, await Scalar<int>("SELECT count(*)::int FROM content_versions"));
    }

    [FactIfDb]
    public async Task A_failure_in_the_middle_undoes_the_whole_import()
    {
        await fx.ResetAsync();
        var package = QuestionFileReader.ReadFolder(Folder);
        package.Languages.Single(l => l.Language == "php").Questions.Single(q => q.Id == 3).Explanation += " (changed)";
        package.Languages.Add(new LanguageContent { Language = "klingon", Questions = [new QuestionDef { Id = 1, Language = "klingon", Region = 1, Topic = "loops", Type = "QuickQuestion", Text = "t", Explanation = "e", Choices = ["a", "b"] }] });
        await Assert.ThrowsAsync<InvalidOperationException>(() => new ContentImporter(fx.Data!).ImportAsync(package, new ContentManifest { ContentVersion = 20 }));
        Assert.DoesNotContain("(changed)", await Scalar<string>("SELECT explanation FROM questions q JOIN languages l ON l.id = q.language_id WHERE l.code = 'php' AND source_id = 3"));
        Assert.Equal(0, await Scalar<int>("SELECT count(*)::int FROM content_versions WHERE version = 20"));
    }

    // ---- GET /content/questions/{language} --------------------------------------------------------------------------------------------

    [FactIfDb]
    public async Task A_language_that_is_not_released_is_refused_and_an_unknown_one_is_not_found()
    {
        await fx.ResetAsync();
        var body = await Get("/content/questions/csharp", HttpStatusCode.UnprocessableEntity);
        Assert.Equal("language_not_released", body.GetProperty("code").GetString());
        var unknown = await Get("/content/questions/cobol", HttpStatusCode.NotFound);
        Assert.Equal("not_found", unknown.GetProperty("code").GetString());
        var bad = await Get("/content/questions/python?since=-1", HttpStatusCode.UnprocessableEntity);
        Assert.True(bad.GetProperty("fields").TryGetProperty("since", out _));
    }

    [FactIfDb]
    public async Task A_released_language_is_given_in_the_question_file_format()
    {
        await fx.ResetAsync();
        await Release("python");
        var body = await Get("/content/questions/Python");   // any case
        Assert.Equal("python", body.GetProperty("language").GetString());
        Assert.Equal(0, body.GetProperty("since").GetInt32());
        var questions = body.GetProperty("questions").EnumerateArray().ToList();
        Assert.Equal(ShippedCount("python"), questions.Count);
        Assert.Equal(Shipped.Value.Languages.Single(l => l.Language == "python").Questions.Select(q => q.Id).OrderBy(x => x), questions.Select(q => q.GetProperty("id").GetInt32()));

        var q5 = questions.Single(q => q.GetProperty("id").GetInt32() == 5);
        Assert.Equal("CorrectLoop", q5.GetProperty("type").GetString());
        Assert.Equal("Beginner", q5.GetProperty("difficulty").GetString());
        Assert.Equal("loops", q5.GetProperty("topic").GetString());
        Assert.Equal("for i in range(5):", q5.GetProperty("choices")[q5.GetProperty("correctIndex").GetInt32()].GetString());
        Assert.InRange(q5.GetProperty("region").GetInt32(), 0, 6);

        var program = body.GetProperty("finalChallenge");
        Assert.Equal("HOPE-5040", program.GetProperty("passcode").GetString());
        Assert.StartsWith("The Boss Bug", program.GetProperty("description").GetString());
        var first = program.GetProperty("errors")[0];
        Assert.Equal(1, first.GetProperty("line").GetInt32());
        Assert.Equal("import math", first.GetProperty("fixChoices")[first.GetProperty("correctFixIndex").GetInt32()].GetString());
    }

    [FactIfDb]
    public async Task The_code_fixer_programs_are_imported_and_given_to_the_game()
    {
        await fx.ResetAsync();
        await Release("python");
        var expected = Shipped.Value.Languages.Single(l => l.Language == "python").FixerPrograms;
        Assert.NotEmpty(expected);
        Assert.Equal(expected.Count, await Scalar<int>("SELECT count(*)::int FROM programs p JOIN languages l ON l.id = p.language_id WHERE l.code = 'python' AND p.kind = 'fixer'"));
        Assert.Equal(0, await Scalar<int>("SELECT count(*)::int FROM programs WHERE kind = 'fixer' AND passcode IS NOT NULL"));

        var body = await Get("/content/questions/python");
        var fixers = body.GetProperty("fixerPrograms").EnumerateArray().ToList();
        Assert.Equal(expected.Count, fixers.Count);
        var first = fixers.Single(f => f.GetProperty("title").GetString() == expected[0].Title);
        Assert.Equal(expected[0].Lines, first.GetProperty("lines").EnumerateArray().Select(x => x.GetString()!).ToList());
        Assert.Equal("Beginner", first.GetProperty("difficulty").GetString());
        var error = first.GetProperty("errors")[0];
        Assert.Equal(expected[0].Errors[0].FixChoices[expected[0].Errors[0].CorrectFixIndex], error.GetProperty("fixChoices")[error.GetProperty("correctFixIndex").GetInt32()].GetString());
        Assert.Equal("HOPE-5040", body.GetProperty("finalChallenge").GetProperty("passcode").GetString());   // the final program is not mixed up with them

        // a program that is left out is switched off and the game is told its title
        var package = QuestionFileReader.ReadFolder(Folder);
        var file = package.Languages.Single(l => l.Language == "python");
        var removed = file.FixerPrograms[^1].Title;
        file.FixerPrograms.RemoveAt(file.FixerPrograms.Count - 1);
        await new ContentImporter(fx.Data!).ImportAsync(package, new ContentManifest { ContentVersion = 2, Note = "A fixer program was removed" }, deactivateMissing: true);
        var since1 = await Get("/content/questions/python?since=1");
        Assert.Empty(since1.GetProperty("fixerPrograms").EnumerateArray());
        Assert.Equal(removed, Assert.Single(since1.GetProperty("removedFixerPrograms").EnumerateArray().ToList()).GetString());
    }

    [FactIfDb]
    public async Task Scorpion_changes_are_isolated_and_removals_can_be_reversed()
    {
        await fx.ResetAsync();
        await Release("python");
        var package = QuestionFileReader.ReadFolder(Folder);
        var file = package.Languages.Single(l => l.Language == "python");
        var importer = new ContentImporter(fx.Data!);
        var removed = file.ScorpionPrograms[^1];
        file.ScorpionPrograms.RemoveAt(file.ScorpionPrograms.Count - 1);
        file.ScorpionPrograms[0].Description += " Check the result.";
        var report = await importer.ImportAsync(package, new ContentManifest { ContentVersion = 2 }, deactivateMissing: true);
        Assert.Equal(2, report.Changed);
        Assert.Equal(1, report.Languages.Single(l => l.Language == "python").ScorpionPrograms);
        var delta = await Get("/content/questions/python?since=1");
        var updated = Assert.Single(delta.GetProperty("scorpionPrograms").EnumerateArray());
        Assert.Equal(file.ScorpionPrograms[0].Description, updated.GetProperty("description").GetString());
        Assert.Equal(removed.Title, Assert.Single(delta.GetProperty("removedScorpionPrograms").EnumerateArray()).GetString());
        Assert.Empty(delta.GetProperty("fixerPrograms").EnumerateArray());
        Assert.Empty(delta.GetProperty("removedFixerPrograms").EnumerateArray());
        Assert.False(delta.TryGetProperty("finalChallenge", out var finale) && finale.ValueKind == JsonValueKind.Object);

        file.ScorpionPrograms.Add(removed);
        report = await importer.ImportAsync(package, new ContentManifest { ContentVersion = 3 });
        Assert.Equal(1, report.Changed);
        var restored = await Get("/content/questions/python?since=2");
        Assert.Equal(removed.Title, Assert.Single(restored.GetProperty("scorpionPrograms").EnumerateArray()).GetProperty("title").GetString());
        Assert.Empty(restored.GetProperty("removedScorpionPrograms").EnumerateArray());
    }

    [FactIfDb]
    public async Task Everything_the_game_needs_to_check_an_answer_is_in_the_content_of_every_language()
    {
        await fx.ResetAsync();
        foreach (var code in ContentCatalog.LanguageCodes) await Release(code);
        foreach (var code in ContentCatalog.LanguageCodes)
        {
            var body = await Get("/content/questions/" + code);
            Assert.Equal(ShippedCount(code), body.GetProperty("questions").GetArrayLength());
            Assert.All(body.GetProperty("questions").EnumerateArray(), q =>
            {
                if (q.GetProperty("type").GetString() == "OrderLines")
                    Assert.Equal(q.GetProperty("lines").GetArrayLength(), q.GetProperty("correctOrder").GetArrayLength());   // lines to put in order have no choices
                else
                {
                    var choices = q.GetProperty("choices").GetArrayLength();
                    Assert.InRange(q.GetProperty("correctIndex").GetInt32(), 0, choices - 1);
                }
                Assert.False(string.IsNullOrWhiteSpace(q.GetProperty("explanation").GetString()));
            });
            Assert.True(body.GetProperty("finalChallenge").GetProperty("errors").GetArrayLength() >= 3);
            var expected = Shipped.Value.Languages.Single(l => l.Language == code).ScorpionPrograms;
            var scorpions = body.GetProperty("scorpionPrograms").EnumerateArray().ToList();
            Assert.Equal(3, scorpions.Count);
            foreach (var p in expected)
            {
                var actual = scorpions.Single(row => row.GetProperty("title").GetString() == p.Title);
                Assert.Equal(p.Passcode, actual.GetProperty("passcode").GetString());
                Assert.Equal(p.Lines, actual.GetProperty("lines").EnumerateArray().Select(x => x.GetString()!));
                Assert.Equal(p.Errors.Count, actual.GetProperty("errors").GetArrayLength());
                foreach (var error in actual.GetProperty("errors").EnumerateArray())
                {
                    var e = p.Errors.Single(x => x.Line == error.GetProperty("line").GetInt32());
                    Assert.Equal(e.CorrectFixIndex, error.GetProperty("correctFixIndex").GetInt32());
                    Assert.Equal(e.FixChoices, error.GetProperty("fixChoices").EnumerateArray().Select(x => x.GetString()!));
                    Assert.Equal(e.Hint, error.GetProperty("hint").GetString());
                    Assert.Equal(e.Explanation, error.GetProperty("explanation").GetString());
                }
            }
        }
    }

    [FactIfDb]
    public async Task Lines_to_put_in_order_are_given_with_their_right_order()
    {
        await fx.ResetAsync();
        var package = new ContentPackage();
        package.Languages.Add(new LanguageContent
        {
            Language = "python",
            Questions =
            [
                new QuestionDef { Id = 900, Language = "python", Region = 3, Topic = "order_lines", Difficulty = 2, Type = "OrderLines", Text = "Put the lines in the right order.",
                    Choices = ["print(total)", "total = a + 3", "a = 2"], CorrectJson = "[2,1,0]", Explanation = "A value must exist before it is used." },
            ],
        });
        await new ContentImporter(fx.Data!).ImportAsync(package, new ContentManifest { ContentVersion = 30 });
        await Release("python");
        var q = (await Get("/content/questions/python?since=29")).GetProperty("questions")[0];
        Assert.Equal("OrderLines", q.GetProperty("type").GetString());
        Assert.Equal("a = 2", q.GetProperty("lines")[2].GetString());
        Assert.Equal([2, 1, 0], q.GetProperty("correctOrder").EnumerateArray().Select(x => x.GetInt32()).ToArray());
        Assert.Equal(JsonValueKind.Null, q.GetProperty("correctIndex").ValueKind);
    }

    [FactIfDb]
    public async Task The_new_types_and_the_tags_are_stored_and_given_and_a_changed_tag_is_a_new_version()
    {
        await fx.ResetAsync();
        QuestionDef Make(List<string> tags) => new()
        {
            Id = 950, Language = "python", Region = 1, Topic = "variables", Difficulty = 1, Type = "FillBlank", Text = "Which word completes the line?",
            Code = "x = ___ + 1", Choices = ["x", "y", "z"], CorrectJson = "0", Hint = "Look at the name.", Explanation = "The name x is used.", Tags = tags,
        };
        var predict = new QuestionDef
        {
            Id = 951, Language = "python", Region = 1, Topic = "printing", Difficulty = 1, Type = "PredictOutput", Text = "What does the program print?",
            Code = "print(1 + 1)", Choices = ["1", "2", "11"], CorrectJson = "1", Hint = "Add the numbers.", Explanation = "The sum is two.",
        };
        LanguageContent File(List<string> tags) => new() { Language = "python", Questions = [Make(tags), predict] };
        var importer = new ContentImporter(fx.Data!);
        var first = new ContentPackage(); first.Languages.Add(File([]));
        await importer.ImportAsync(first, new ContentManifest { ContentVersion = 40 });
        await Release("python");
        var questions = (await Get("/content/questions/python?since=39")).GetProperty("questions");
        Assert.Equal("FillBlank", questions[0].GetProperty("type").GetString());
        Assert.Equal("PredictOutput", questions[1].GetProperty("type").GetString());
        Assert.Equal(0, questions[0].GetProperty("tags").GetArrayLength());

        var again = new ContentPackage(); again.Languages.Add(File([]));
        var unchanged = await importer.ImportAsync(again, new ContentManifest { ContentVersion = 41 });
        Assert.Equal(0, unchanged.Changed);   // nothing changed, so nothing gets the new version

        var tagged = new ContentPackage(); tagged.Languages.Add(File(["close_choices"]));
        var report = await importer.ImportAsync(tagged, new ContentManifest { ContentVersion = 42 });
        Assert.Equal(1, report.Languages.Single().Updated);   // only the tag changed, and that is enough
        var changed = (await Get("/content/questions/python?since=41")).GetProperty("questions");
        Assert.Equal(1, changed.GetArrayLength());
        Assert.Equal("close_choices", changed[0].GetProperty("tags")[0].GetString());
    }
}

[Collection("database")]
public sealed class ContentUnlockAllTests
{
    [FactIfDb]
    public async Task The_setting_UnlockAll_opens_the_languages_that_are_not_released_for_the_demonstration()
    {
        await using var data = NpgsqlDataSource.Create(ConnectionStrings.ToNpgsql(PlayerFixture.Connection!));
        await using (var cmd = data.CreateCommand("DROP SCHEMA public CASCADE; CREATE SCHEMA public;")) await cmd.ExecuteNonQueryAsync();
        using var factory = new WebApplicationFactory<Program>().WithWebHostBuilder(b =>
        {
            b.UseEnvironment("Testing");
            b.UseSetting("ConnectionStrings:Default", PlayerFixture.Connection!);
            b.UseSetting("Game:UnlockAll", "true");
        });
        var response = await factory.CreateClient().GetAsync("/api/v1/content/questions/cpp");
        Assert.Equal(HttpStatusCode.OK, response.StatusCode);
        Assert.Equal(QuestionFileReader.ReadFolder(ContentFixture.ContentFolder).Languages.Single(l => l.Language == "cpp").Questions.Count, (await response.Content.ReadFromJsonAsync<JsonElement>()).GetProperty("questions").GetArrayLength());
    }
}

