using System.Net;
using System.Net.Http.Json;
using System.Security.Cryptography;
using System.Text.Json;
using Eden.Server.Data;
using Eden.Server.Data.Content;
using Microsoft.AspNetCore.Hosting;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.Logging;
using Microsoft.AspNetCore.Mvc.Testing;
using Npgsql;

namespace Eden.Server.Tests;

/// <summary>
/// A server with a real database, the shipped content and 30 more questions for each region of Python (ids 1000 + 100 x region + 0 to 29),
/// because the shipped files do not yet have the 24 questions that a region needs. In the synthetic questions the right answer is always number 1.
/// </summary>
public sealed class RunFixture : IAsyncLifetime
{
    public NpgsqlDataSource? Data { get; private set; }
    public WebApplicationFactory<Program>? Factory { get; private set; }
    public HttpClient Client { get; private set; } = null!;
    /// <summary>Every log line (message, exception and scope) that the server wrote, so a test can check that no key or body was logged.</summary>
    public CapturedLogs Logs { get; } = new();

    public static int Q(int region, int i) => 1000 + region * 100 + i;

    public async Task InitializeAsync()
    {
        if (PlayerFixture.Connection is null) return;
        Data = NpgsqlDataSource.Create(ConnectionStrings.ToNpgsql(PlayerFixture.Connection));
        await TestRetry.Async(async () =>
        {
            await using (var cmd = Data.CreateCommand("DROP SCHEMA public CASCADE; CREATE SCHEMA public;")) await cmd.ExecuteNonQueryAsync();
            await new MigrationRunner(Data, Microsoft.Extensions.Logging.Abstractions.NullLogger<MigrationRunner>.Instance).RunAsync(Path.Combine(AppContext.BaseDirectory, "migrations"));
        });

        var package = QuestionFileReader.ReadFolder(ContentFixture.ContentFolder);
        var topics = new[] { "printing", "variables", "loops", "functions", "classes", "sorting", "debugging" };
        var python = package.Languages.Single(l => l.Language == "python");
        for (var region = 0; region <= 6; region++)
            for (var i = 0; i < 30; i++)
                python.Questions.Add(new QuestionDef
                {
                    Id = Q(region, i), Language = "python", Region = region, Topic = topics[region], Difficulty = 1, Type = "MultipleChoice",
                    Text = $"Question {i} of region {region}?", Choices = ["a", "b", "c", "d"], CorrectJson = "1", Explanation = "Because.",
                });
        await TestRetry.Async(() => new ContentImporter(Data).ImportAsync(package, new ContentManifest { ContentVersion = 1 }));

        Factory = new WebApplicationFactory<Program>().WithWebHostBuilder(b =>
        {
            b.UseEnvironment("Testing");
            b.UseSetting("ConnectionStrings:Default", PlayerFixture.Connection);
            b.UseSetting("Database:MigrateOnStart", "false");
            b.UseSetting("Content:ImportOnStart", "false");
            b.ConfigureServices(services => services.AddSingleton<ILoggerProvider>(Logs));
            foreach (var limit in new[] { "ProfileCreatePerHour", "AccountPerHour", "LoginPerMinute", "UnknownKeyPerMinute", "PlayerPerMinute", "AnonymousPerMinute", "RunsPerMinute" })
                b.UseSetting("RateLimits:" + limit, "100000");
        });
        Client = Factory.CreateClient();
    }

    public async Task DisposeAsync()
    {
        Factory?.Dispose();
        if (Data is not null) await Data.DisposeAsync();
    }
}

/// <summary>A logger that keeps what it is given.</summary>
public sealed class CapturedLogs : ILoggerProvider, ILogger, ISupportExternalScope
{
    private readonly System.Collections.Concurrent.ConcurrentQueue<string> _lines = new();
    private IExternalScopeProvider _scopes = new LoggerExternalScopeProvider();

    public IReadOnlyList<string> Lines => _lines.ToArray();
    public ILogger CreateLogger(string categoryName) => this;
    public void SetScopeProvider(IExternalScopeProvider scopeProvider) => _scopes = scopeProvider;
    public bool IsEnabled(LogLevel logLevel) => true;
    public IDisposable? BeginScope<TState>(TState state) where TState : notnull => _scopes.Push(state);
    public void Dispose() { }

    public void Log<TState>(LogLevel logLevel, EventId eventId, TState state, Exception? exception, Func<TState, Exception?, string> formatter)
    {
        var scopes = new System.Text.StringBuilder();
        _scopes.ForEachScope((scope, builder) => builder.Append(scope).Append(' '), scopes);
        // the structured values too (a value that is not in the message text could still be written by a JSON logger)
        var values = state is IEnumerable<KeyValuePair<string, object?>> pairs ? string.Join(' ', pairs.Select(p => p.Key + "=" + p.Value)) : "";
        _lines.Enqueue($"{formatter(state, exception)} {values} {exception} {scopes}");
    }
}

[Collection("database")]
public sealed class RunApiTests(RunFixture fx) : IClassFixture<RunFixture>
{
    private static string NewKey() => Convert.ToBase64String(RandomNumberGenerator.GetBytes(32)).TrimEnd('=').Replace('+', '-').Replace('/', '_');
    // the game sends Bangkok time (+07:00), so the tests do too
    private static readonly DateTimeOffset Start = DateTimeOffset.UtcNow.AddMinutes(-30).ToOffset(TimeSpan.FromHours(7));

    private async Task<(HttpStatusCode Status, JsonElement Body)> Call(HttpMethod method, string path, string? key, object? body = null)
    {
        var request = new HttpRequestMessage(method, "/api/v1" + path);
        if (key is not null) request.Headers.TryAddWithoutValidation("Authorization", "Bearer " + key);
        request.Headers.TryAddWithoutValidation("X-Client-Version", "2.0.0");
        if (body is not null) request.Content = JsonContent.Create(body);
        var response = await fx.Client.SendAsync(request);
        var text = await response.Content.ReadAsStringAsync();
        return (response.StatusCode, text.Length > 0 ? JsonDocument.Parse(text).RootElement.Clone() : default);
    }

    private sealed record Player(string Key, Guid Id);

    private async Task<Player> NewPlayer()
    {
        var key = NewKey();
        var (status, me) = await Call(HttpMethod.Post, "/me", key, new { name = "P" + Guid.NewGuid().ToString("N")[..10] });
        Assert.Equal(HttpStatusCode.Created, status);
        return new Player(key, Guid.Parse(me.GetProperty("id").GetString()!));
    }

    private async Task Run(string sql, params (string Name, object Value)[] args)
    {
        await using var cmd = fx.Data!.CreateCommand(sql);
        foreach (var (n, v) in args) cmd.Parameters.AddWithValue(n, v);
        await cmd.ExecuteNonQueryAsync();
    }

    private async Task<T> Scalar<T>(string sql, params (string Name, object Value)[] args)
    {
        await using var cmd = fx.Data!.CreateCommand(sql);
        foreach (var (n, v) in args) cmd.Parameters.AddWithValue(n, v);
        return (T)(await cmd.ExecuteScalarAsync())!;
    }

    /// <summary>The player has won these regions of the Story (written straight in the database, so the test does not need to play them).</summary>
    private async Task Unlock(Player p, params int[] regions)
    {
        foreach (var region in regions)
            await Run("""
                INSERT INTO runs (id, player_id, mode_id, language_id, region_id, started_at, result, client_version, verified)
                VALUES (gen_random_uuid(), @p, (SELECT id FROM modes WHERE code = 'story'), (SELECT id FROM languages WHERE code = 'python'), @r, now() - interval '2 days', 'won', '2.0.0', true)
                """, ("p", p.Id), ("r", region));
    }

    private static object A(int seq, int qid, int? given, int ms, string? powerUp = null, bool hint = false) => new { seq, questionId = qid, given, timeMs = ms, usedHint = hint, powerUp };

    private static Dictionary<string, object?> RunBody(Guid id, string mode, int? region, string result, IEnumerable<object> answers, int band = 0, int minutesAgo = 0, int? bugs = null, object? claims = null, int durationSeconds = 600) => new()
    {
        ["id"] = id, ["mode"] = mode, ["language"] = "python", ["regionId"] = region, ["band"] = band, ["result"] = result, ["clientVersion"] = "2.0.0",
        ["contentVersion"] = 1, ["bugsAtEnd"] = bugs, ["claims"] = claims,
        ["startedAt"] = Start.AddMinutes(-minutesAgo), ["finishedAt"] = Start.AddMinutes(-minutesAgo).AddSeconds(durationSeconds), ["answers"] = answers,
    };

    private static IEnumerable<object> Right(int region, int count, int ms = 40000, int from = 0, int seq0 = 1) =>
        Enumerable.Range(0, count).Select(i => A(seq0 + i, RunFixture.Q(region, from + i), 1, ms));

    private async Task<JsonElement> Post(Player p, object run, HttpStatusCode expected = HttpStatusCode.Created)
    {
        var (status, body) = await Call(HttpMethod.Post, "/runs", p.Key, run);
        Assert.Equal(expected, status);
        return body;
    }

    // ---- a run is checked and paid -----------------------------------------------------------------------------------------------------

    [FactIfDb]
    public async Task A_practice_run_is_recomputed_and_pays_what_the_rules_say()
    {
        var p = await NewPlayer();
        var id = Guid.NewGuid();
        // the numbers of the fixture practice_three_correct: 148 + 145 + 130 = 423 points, 37 xp halved to 19, no coins
        var run = RunBody(id, "practice", 1, "finished", new[] { A(1, RunFixture.Q(1, 0), 1, 10000), A(2, RunFixture.Q(1, 1), 1, 20000), A(3, RunFixture.Q(1, 2), 1, 40000) }, durationSeconds: 80);
        var result = await Post(p, run);
        Assert.Equal("verified", result.GetProperty("status").GetString());
        Assert.Equal(423, result.GetProperty("score").GetInt32());
        Assert.Equal(19, result.GetProperty("xpEarned").GetInt32());
        Assert.Equal(0, result.GetProperty("coinsEarned").GetInt32());
        Assert.Equal(new[] { 148, 145, 130 }, result.GetProperty("answers").EnumerateArray().Select(a => a.GetProperty("points").GetInt32()).ToArray());
        Assert.Equal(19, result.GetProperty("player").GetProperty("xp").GetInt32());

        // the same run again: 200, the same answer, nothing counted twice
        var again = await Post(p, run, HttpStatusCode.OK);
        Assert.Equal(423, again.GetProperty("score").GetInt32());
        var (_, me) = await Call(HttpMethod.Get, "/me", p.Key);
        Assert.Equal(19, me.GetProperty("xp").GetInt32());
        Assert.Equal(1, await Scalar<int>("SELECT count(*)::int FROM runs WHERE id = @id", ("id", id)));

        // the run can be read back
        var (status, back) = await Call(HttpMethod.Get, $"/runs/{id}", p.Key);
        Assert.Equal(HttpStatusCode.OK, status);
        Assert.Equal(3, back.GetProperty("answers").GetArrayLength());
    }

    [FactIfDb]
    public async Task What_the_game_says_about_the_score_is_ignored()
    {
        var p = await NewPlayer();
        var run = RunBody(Guid.NewGuid(), "practice", 1, "finished", Right(1, 3, 40000), durationSeconds: 200);
        run["clientScore"] = 999999;
        var result = await Post(p, run);
        Assert.Equal(110 + 120 + 130, result.GetProperty("score").GetInt32());
    }

    [FactIfDb]
    public async Task A_clean_story_region_pays_stages_the_general_xp_levels_and_a_rank_and_opens_modes()
    {
        var p = await NewPlayer();
        // the numbers of the fixture story_region1_clean: 4000 points, 565 xp, 228 coins
        var result = await Post(p, RunBody(Guid.NewGuid(), "story", 1, "won", Right(1, 24), bugs: 0, durationSeconds: 1000));
        Assert.Equal(4000, result.GetProperty("score").GetInt32());
        Assert.Equal(565, result.GetProperty("xpEarned").GetInt32());
        Assert.Equal(228, result.GetProperty("coinsEarned").GetInt32());
        Assert.Equal(4, result.GetProperty("leveledUpTo").GetInt32());     // 100 + 150 + 200 = 450 paid, 115 are left in level 4
        Assert.Equal("Apprentice", result.GetProperty("newRank").GetString());
        var player = result.GetProperty("player");
        // 228 coins of the run, and the achievements Garden Keeper 50, Perfect Stage 30, Flawless Region 100 and Streak 10 30 on top
        Assert.Equal((4, 115, 438), (player.GetProperty("level").GetInt32(), player.GetProperty("xp").GetInt32(), player.GetProperty("coins").GetInt32()));
        Assert.Equal(4, result.GetProperty("newAchievements").GetArrayLength());
        Assert.Equal(250, player.GetProperty("xpForNextLevel").GetInt32());
        Assert.DoesNotContain("time_attack", player.GetProperty("unlockedModes").EnumerateArray().Select(x => x.GetString()));

        // winning region 2 opens Time Attack
        var second = await Post(p, RunBody(Guid.NewGuid(), "story", 2, "won", Right(2, 24, 36000), bugs: 0, durationSeconds: 1000));
        Assert.Contains("time_attack", second.GetProperty("player").GetProperty("unlockedModes").EnumerateArray().Select(x => x.GetString()));
        Assert.Equal("Amateur", second.GetProperty("newRank").GetString());
    }

    [FactIfDb]
    public async Task A_lost_story_run_pays_nothing_for_the_wrong_answers_and_keeps_the_rank()
    {
        var p = await NewPlayer();
        var wrong = Enumerable.Range(0, 5).Select(i => A(i + 1, RunFixture.Q(3, i), 0, 5000));
        var result = await Post(p, RunBody(Guid.NewGuid(), "story", 3, "lost", wrong, bugs: 5, durationSeconds: 60));
        Assert.Equal("verified", result.GetProperty("status").GetString());
        Assert.Equal((0, 0, 0), (result.GetProperty("score").GetInt32(), result.GetProperty("xpEarned").GetInt32(), result.GetProperty("coinsEarned").GetInt32()));
        Assert.Equal(JsonValueKind.Null, result.GetProperty("newRank").ValueKind);
        Assert.All(result.GetProperty("answers").EnumerateArray(), a => Assert.False(a.GetProperty("isCorrect").GetBoolean()));
    }

    [FactIfDb]
    public async Task The_final_program_is_checked_from_the_attempts()
    {
        var p = await NewPlayer();
        var package = QuestionFileReader.ReadFolder(ContentFixture.ContentFolder);
        var program = package.Languages.Single(l => l.Language == "python").FinalChallenge!;
        var attempts = program.Errors.Select((e, i) => (object)new
        {
            seq = i + 1, programKind = "final", programTitle = program.Title, given = new { line = e.Line, fix = e.CorrectFixIndex }, timeMs = 3000, usedHint = false, powerUp = (string?)null,
        }).ToList();
        var result = await Post(p, RunBody(Guid.NewGuid(), "story", 7, "won", attempts, bugs: 0, durationSeconds: 120));
        Assert.Equal(1000 + 200 * 3, result.GetProperty("score").GetInt32());   // no mistake: all 3 are unused
        Assert.Equal(1000, result.GetProperty("xpEarned").GetInt32());
        Assert.Equal("Legend", result.GetProperty("newRank").GetString());
        Assert.Contains("boss_rush", result.GetProperty("player").GetProperty("unlockedModes").EnumerateArray().Select(x => x.GetString()));
    }

    private static readonly Lazy<LanguageContent> Python = new(() =>
        QuestionFileReader.ReadFolder(ContentFixture.ContentFolder).Languages.Single(l => l.Language == "python"));

    private static object Attempt(int seq, string title, object? given, string kind = "fixer", int ms = 3000) =>
        new { seq, programKind = kind, programTitle = title, given, timeMs = ms };

    private static object[] Repairs(int count) => Python.Value.FixerPrograms.Take(count)
        .SelectMany(program => program.Errors.Select(e => (program.Title, e.Line, e.CorrectFixIndex)))
        .Select((e, i) => Attempt(i + 1, e.Title, new { line = e.Line, fix = e.CorrectFixIndex })).ToArray();

    private static object[] Fortress() => Right(6, 18, 22000).Concat(Python.Value.ScorpionPrograms
        .SelectMany(program => program.Errors.Select(e => (program.Title, e.Line, e.CorrectFixIndex)))
        .Select((e, i) => Attempt(19 + i, e.Title, new { line = e.Line, fix = e.CorrectFixIndex }, "scorpion", 15000))).ToArray();

    [FactIfDb]
    public async Task Chapter_six_pays_for_three_whole_programs_once_and_awards_Master()
    {
        var p = await NewPlayer();
        var id = Guid.NewGuid();
        var run = RunBody(id, "story", 6, "won", Fortress(), bugs: 0);
        var result = await Post(p, run);
        Assert.Equal("verified", result.GetProperty("status").GetString());
        Assert.Equal(7450, result.GetProperty("score").GetInt32());
        Assert.Equal(880, result.GetProperty("xpEarned").GetInt32());
        Assert.Equal(237, result.GetProperty("coinsEarned").GetInt32());
        Assert.Equal("Master", result.GetProperty("newRank").GetString());
        Assert.Contains(result.GetProperty("newAchievements").EnumerateArray(), a => a.GetProperty("code").GetString() == "fortress_breaker");
        Assert.Equal(9, await Scalar<int>("""
            SELECT count(*)::int FROM run_answers a JOIN programs p ON p.id = a.program_id
            WHERE a.run_id = @id AND p.kind = 'scorpion' AND a.question_id IS NULL AND a.is_correct AND NOT a.bug_added
            """, ("id", id)));
        Assert.Equal(0, await Scalar<int>("SELECT count(*)::int FROM player_counters WHERE player_id = @p AND counter = 'fixer_programs_completed' AND value > 0", ("p", p.Id)));
        var again = await Post(p, run, HttpStatusCode.OK);
        Assert.Empty(again.GetProperty("newAchievements").EnumerateArray());
        Assert.Equal(result.GetProperty("player").GetProperty("coins").GetInt32(), again.GetProperty("player").GetProperty("coins").GetInt32());
    }

    [FactIfDb]
    public async Task Chapter_six_rejects_shortcuts_and_invalid_repairs_without_payment()
    {
        var p = await NewPlayer();
        var answers = Fortress();
        var first = Python.Value.ScorpionPrograms[0];
        var error = first.Errors[0];
        var fix = new { line = error.Line, fix = error.CorrectFixIndex };
        Task<string> Refused(params object[] attempts) => Rejected(p, RunBody(Guid.NewGuid(), "story", 6, "abandoned", answers.Take(18).Concat(attempts)));
        Assert.Equal("bad_answer", await Rejected(p, RunBody(Guid.NewGuid(), "story", 6, "won", Right(6, 24, 22000))));
        Assert.Equal("bad_answer", await Rejected(p, RunBody(Guid.NewGuid(), "story", 6, "abandoned", [Attempt(1, first.Title, fix, "scorpion")])));
        Assert.Equal("bad_answer", await Rejected(p, RunBody(Guid.NewGuid(), "story", 7, "abandoned", [Attempt(1, first.Title, fix, "scorpion")])));
        Assert.Equal("replay_mismatch", await Rejected(p, RunBody(Guid.NewGuid(), "story", 6, "won", answers.SkipLast(1))));
        Assert.Equal("unknown_program", await Refused(Attempt(19, "Missing", fix, "scorpion")));
        Assert.Equal("bad_answer", await Refused(Attempt(19, Python.Value.FinalChallenge!.Title, fix, "final")));
        Assert.Equal("bad_answer", await Refused(Attempt(19, Python.Value.FixerPrograms[0].Title, fix)));
        Assert.Equal("bad_answer", await Refused(Attempt(19, first.Title, new { line = error.Line, fix = "1" }, "scorpion")));
        Assert.Equal("bad_answer", await Refused(Attempt(19, first.Title, new { }, "scorpion", 45000)));
        Assert.Equal("bad_answer", await Refused(Attempt(19, first.Title, null, "scorpion", 43999)));
        Assert.Equal("too_slow", await Refused(answers[18], Attempt(20, first.Title, null, "scorpion", 33001)));
        Assert.Equal("bad_answer", await Refused(answers[18], Attempt(20, first.Title, fix, "scorpion")));
        Assert.Equal("duplicate_question", await Refused(answers[18], answers[19], answers[20], Attempt(22, first.Title, fix, "scorpion")));
        Assert.Equal("timeline_impossible", await Rejected(p, RunBody(Guid.NewGuid(), "story", 6, "won", answers, durationSeconds: 500)));
    }

    [FactIfDb]
    public async Task Scorpion_timeout_and_wrong_fixes_can_fill_the_cage()
    {
        var p = await NewPlayer();
        var program = Python.Value.ScorpionPrograms[0];
        var error = program.Errors[0];
        var wrong = new { line = error.Line, fix = (error.CorrectFixIndex + 1) % 4 };
        var answers = Right(6, 18, 22000).Append(Attempt(19, program.Title, null, "scorpion", 45000))
            .Concat(Enumerable.Range(20, 4).Select(seq => Attempt(seq, program.Title, wrong, "scorpion")));
        var result = await Post(p, RunBody(Guid.NewGuid(), "story", 6, "lost", answers, bugs: 5));
        Assert.Equal("verified", result.GetProperty("status").GetString());
        Assert.Equal(4400, result.GetProperty("score").GetInt32());
        Assert.All(result.GetProperty("answers").EnumerateArray().Skip(18), a => Assert.True(a.GetProperty("bugAdded").GetBoolean()));
        Assert.DoesNotContain(result.GetProperty("newAchievements").EnumerateArray(), a => a.GetProperty("code").GetString() == "fortress_breaker");
    }

    [FactIfDb]
    public async Task Code_fixer_unlocks_after_chapter_three_and_pays_each_program_once()
    {
        var p = await NewPlayer();
        var attempts = Repairs(10);
        Assert.Equal("mode_locked", await Rejected(p, RunBody(Guid.NewGuid(), "code_fixer", null, "finished", attempts)));
        await Unlock(p, 3);
        await Run("INSERT INTO player_counters (player_id, counter, value) VALUES (@p, 'fixer_programs_completed', 40)", ("p", p.Id));
        var id = Guid.NewGuid();
        var run = RunBody(id, "code_fixer", null, "finished", attempts);
        run["clientScore"] = 999999;
        var result = await Post(p, run);
        Assert.Equal("verified", result.GetProperty("status").GetString());
        // Five Beginner fixes, eight Amateur and two Professional. Base 1740, streak 100 + 11 x 50.
        Assert.Equal(2390, result.GetProperty("score").GetInt32());
        Assert.Equal(174, result.GetProperty("xpEarned").GetInt32());
        Assert.Equal(250, result.GetProperty("coinsEarned").GetInt32());
        Assert.Equal(2390, result.GetProperty("answers").EnumerateArray().Sum(a => a.GetProperty("points").GetInt32()));
        Assert.Contains(result.GetProperty("newAchievements").EnumerateArray(), a => a.GetProperty("code").GetString() == "code_fixer_50");
        Assert.True(result.GetProperty("boardPosition").GetInt32() > 0);
        Assert.Equal(15, await Scalar<int>("""
            SELECT count(*)::int FROM run_answers a JOIN programs p ON p.id = a.program_id
            WHERE a.run_id = @id AND p.kind = 'fixer' AND a.question_id IS NULL AND a.is_correct AND NOT a.bug_added
            """, ("id", id)));

        var again = await Post(p, run, HttpStatusCode.OK);
        Assert.Empty(again.GetProperty("newAchievements").EnumerateArray());
        Assert.Equal(result.GetProperty("player").GetProperty("coins").GetInt32(), again.GetProperty("player").GetProperty("coins").GetInt32());
        Assert.Equal(50L, await Scalar<long>("SELECT value FROM player_counters WHERE player_id = @p AND counter = 'fixer_programs_completed'", ("p", p.Id)));
        Assert.Equal(2390, await Scalar<int>("SELECT score FROM leaderboard_best WHERE run_id = @id AND band = 0", ("id", id)));
    }

    [FactIfDb]
    public async Task Code_fixer_keeps_partial_rewards_but_only_finished_runs_enter_the_board()
    {
        var p = await NewPlayer();
        await Unlock(p, 3);
        var partial = await Post(p, RunBody(Guid.NewGuid(), "code_fixer", null, "abandoned", Repairs(1)));
        Assert.Equal(25, partial.GetProperty("coinsEarned").GetInt32());
        Assert.Equal(JsonValueKind.Null, partial.GetProperty("boardPosition").ValueKind);
        Assert.Equal(0, await Scalar<int>("SELECT count(*)::int FROM leaderboard_best WHERE player_id = @p", ("p", p.Id)));

        var next = Python.Value.FixerPrograms[1];
        var error = next.Errors.Single();
        var sound = Enumerable.Range(1, next.Lines.Count).First(line => line != error.Line);
        var wrong = new { line = error.Line, fix = (error.CorrectFixIndex + 1) % 4 };
        var attempts = Repairs(1).Concat(new[] { Attempt(2, next.Title, wrong), Attempt(3, next.Title, new { line = sound }), Attempt(4, next.Title, wrong) });
        var stopped = await Post(p, RunBody(Guid.NewGuid(), "code_fixer", null, "finished", attempts));
        Assert.Equal("verified", stopped.GetProperty("status").GetString());
        Assert.Equal(110, stopped.GetProperty("score").GetInt32());
        Assert.Equal(25, stopped.GetProperty("coinsEarned").GetInt32());
        Assert.True(stopped.GetProperty("boardPosition").GetInt32() > 0);
        Assert.Equal(2L, await Scalar<long>("SELECT value FROM player_counters WHERE player_id = @p AND counter = 'fixer_programs_completed'", ("p", p.Id)));
    }

    [FactIfDb]
    public async Task Code_fixer_rejects_foreign_content_invalid_attempts_and_false_finishes_without_payment()
    {
        var p = await NewPlayer();
        await Unlock(p, 3);
        var file = Python.Value;
        var first = file.FixerPrograms[0];
        var error = first.Errors.Single();
        var correct = new { line = error.Line, fix = error.CorrectFixIndex };
        Task<string> Refused(params object[] answers) => Rejected(p, RunBody(Guid.NewGuid(), "code_fixer", null, "abandoned", answers));

        Assert.Equal("unknown_program", await Refused(Attempt(1, "Missing program", correct)));
        Assert.Equal("unknown_program", await Refused(Attempt(1, file.FinalChallenge!.Title, correct)));
        Assert.Equal("unknown_program", await Refused(Attempt(1, file.ScorpionPrograms[0].Title, correct)));
        Assert.Equal("bad_answer", await Refused(Attempt(1, file.FinalChallenge.Title, correct, "final")));
        Assert.Equal("bad_answer", await Refused(A(1, 1, 1, 3000)));
        Assert.Equal("bad_answer", await Rejected(p, RunBody(Guid.NewGuid(), "story", 7, "abandoned", Repairs(1))));
        Assert.Equal("bad_answer", await Refused(Attempt(1, first.Title, new { line = "2", fix = 1 })));
        Assert.Equal("bad_answer", await Refused(Attempt(1, first.Title, new { line = error.Line, fix = "1" })));
        Assert.Equal("bad_answer", await Refused(Attempt(1, first.Title, new { line = error.Line })));
        Assert.Equal("bad_answer", await Refused(Attempt(1, first.Title, new { line = error.Line, fix = 4 })));
        Assert.Equal("too_fast", await Refused(Attempt(1, first.Title, correct, ms: 299)));
        Assert.Equal("duplicate_question", await Refused(Attempt(1, first.Title, correct), Attempt(2, first.Title, correct)));
        Assert.Equal("replay_mismatch", await Rejected(p, RunBody(Guid.NewGuid(), "code_fixer", null, "finished", Repairs(9))));
        Assert.Equal("too_many_answers", await Refused(Repairs(11)));
        var mixed = new { seq = 1, questionId = 1, programKind = "fixer", programTitle = first.Title, given = correct, timeMs = 3000 };
        var malformed = await Post(p, RunBody(Guid.NewGuid(), "code_fixer", null, "abandoned", new[] { mixed }), HttpStatusCode.UnprocessableEntity);
        Assert.Equal("validation_failed", malformed.GetProperty("code").GetString());
        Assert.Equal(0, await Scalar<int>("SELECT coins FROM players WHERE id = @p", ("p", p.Id)));
        Assert.Equal(0, await Scalar<int>("SELECT count(*)::int FROM leaderboard_best WHERE player_id = @p", ("p", p.Id)));
        Assert.Equal(0, await Scalar<int>("SELECT count(*)::int FROM player_counters WHERE player_id = @p", ("p", p.Id)));
    }

    // ---- the answers of the game are not trusted ---------------------------------------------------------------------------------------

    private async Task<string> Rejected(Player p, object run, HttpStatusCode status = HttpStatusCode.Created)
    {
        var body = await Post(p, run, status);
        Assert.Equal("rejected", body.GetProperty("status").GetString());
        Assert.Equal((0, 0, 0), (body.GetProperty("score").GetInt32(), body.GetProperty("xpEarned").GetInt32(), body.GetProperty("coinsEarned").GetInt32()));
        return body.GetProperty("rejectReason").GetString()!;
    }

    [FactIfDb]
    public async Task A_run_that_cannot_be_true_is_kept_with_its_reason_and_pays_nothing()
    {
        var p = await NewPlayer();
        var id = Guid.NewGuid();
        var run = RunBody(id, "practice", 1, "finished", new[] { A(1, RunFixture.Q(1, 0), 1, 200) });
        Assert.Equal("too_fast", await Rejected(p, run));
        var (_, me) = await Call(HttpMethod.Get, "/me", p.Key);
        Assert.Equal((0, 0), (me.GetProperty("xp").GetInt32(), me.GetProperty("coins").GetInt32()));
        Assert.False(await Scalar<bool>("SELECT verified FROM runs WHERE id = @id", ("id", id)));
        Assert.Equal("too_fast", await Scalar<string>("SELECT reject_reason FROM runs WHERE id = @id", ("id", id)));
        Assert.Equal(0, await Scalar<int>("SELECT count(*)::int FROM topic_stats WHERE player_id = @p", ("p", p.Id)));

        // sent again: the same answer
        var again = await Post(p, run, HttpStatusCode.OK);
        Assert.Equal("rejected", again.GetProperty("status").GetString());
        Assert.Equal("too_fast", again.GetProperty("rejectReason").GetString());

        // it is in the history, not verified
        var (_, history) = await Call(HttpMethod.Get, "/me/history", p.Key);
        Assert.False(history.GetProperty("runs")[0].GetProperty("verified").GetBoolean());
    }

    [FactIfDb]
    public async Task The_reasons_of_the_server_design_are_given()
    {
        var p = await NewPlayer();
        Assert.Equal("unknown_question", await Rejected(p, RunBody(Guid.NewGuid(), "practice", 1, "finished", new[] { A(1, 99999, 1, 5000) })));
        Assert.Equal("wrong_region", await Rejected(p, RunBody(Guid.NewGuid(), "practice", 1, "finished", new[] { A(1, RunFixture.Q(2, 0), 1, 5000) })));
        Assert.Equal("duplicate_question", await Rejected(p, RunBody(Guid.NewGuid(), "story", 1, "abandoned", new[] { A(1, RunFixture.Q(1, 0), 1, 5000), A(2, RunFixture.Q(1, 0), 1, 5000) })));
        Assert.Equal("bad_sequence", await Rejected(p, RunBody(Guid.NewGuid(), "practice", 1, "finished", new[] { A(2, RunFixture.Q(1, 0), 1, 5000) })));
        Assert.Equal("replay_mismatch", await Rejected(p, RunBody(Guid.NewGuid(), "story", 1, "won", new[] { A(1, RunFixture.Q(1, 0), 1, 5000) })));
        Assert.Equal("hint_not_allowed", await Rejected(p, RunBody(Guid.NewGuid(), "story", 4, "abandoned", new[] { A(1, RunFixture.Q(4, 0), 1, 5000, hint: true) })));
        Assert.Equal("too_slow", await Rejected(p, RunBody(Guid.NewGuid(), "practice", 1, "finished", new[] { A(1, RunFixture.Q(1, 0), 1, 90000) }, durationSeconds: 300)));
        Assert.Equal("timeline_impossible", await Rejected(p, RunBody(Guid.NewGuid(), "practice", 1, "finished", Right(1, 3, 30000), durationSeconds: 20)));   // 90 s of answers in a run of 20 s
        Assert.Equal("timeline_impossible", await Rejected(p, RunBody(Guid.NewGuid(), "practice", 1, "finished", Right(1, 1, 5000), minutesAgo: 60 * 24 * 100)));   // 100 days old
    }

    [FactIfDb]
    public async Task A_mode_that_is_not_open_yet_is_refused_with_mode_locked_and_opens_with_the_chapters()
    {
        var p = await NewPlayer();
        object Make() => RunBody(Guid.NewGuid(), "time_attack", 0, "abandoned", Right(1, 2, 20000), band: 1, durationSeconds: 100);
        Assert.Equal("mode_locked", await Rejected(p, Make()));
        await Unlock(p, 2);
        var open = await Post(p, Make());
        Assert.Equal("verified", open.GetProperty("status").GetString());
    }

    [FactIfDb]
    public async Task A_bad_body_is_an_error_and_is_not_stored()
    {
        var p = await NewPlayer();
        var id = Guid.NewGuid();
        var (s1, b1) = await Call(HttpMethod.Post, "/runs", p.Key, new { id, mode = "practice", language = "python", regionId = 1, result = "finished", clientVersion = "2.0.0", startedAt = Start });   // no answers
        Assert.Equal(HttpStatusCode.UnprocessableEntity, s1);
        Assert.Equal("validation_failed", b1.GetProperty("code").GetString());
        Assert.True(b1.GetProperty("fields").TryGetProperty("answers", out _));
        Assert.Equal(0, await Scalar<int>("SELECT count(*)::int FROM runs WHERE id = @id", ("id", id)));

        var (s2, b2) = await Call(HttpMethod.Post, "/runs", p.Key, RunBody(Guid.NewGuid(), "boss_rush", null, "finished", Right(1, 1)));
        Assert.Equal(HttpStatusCode.UnprocessableEntity, s2);
        Assert.Equal("mode_not_supported", b2.GetProperty("code").GetString());

        var bad = RunBody(Guid.NewGuid(), "practice", 1, "finished", Right(1, 1));
        bad["language"] = "cobol";
        var (s3, b3) = await Call(HttpMethod.Post, "/runs", p.Key, bad);
        Assert.Equal(HttpStatusCode.UnprocessableEntity, s3);
        Assert.True(b3.GetProperty("fields").TryGetProperty("language", out _));
    }

    [FactIfDb]
    public async Task A_run_id_of_another_player_is_refused_with_409()
    {
        var a = await NewPlayer();
        var b = await NewPlayer();
        var id = Guid.NewGuid();
        await Post(a, RunBody(id, "practice", 1, "finished", Right(1, 1, 5000), durationSeconds: 30));
        var (status, body) = await Call(HttpMethod.Post, "/runs", b.Key, RunBody(id, "practice", 1, "finished", Right(1, 1, 5000), durationSeconds: 30));
        Assert.Equal(HttpStatusCode.Conflict, status);
        Assert.Equal("run_id_taken", body.GetProperty("code").GetString());
        Assert.Equal(HttpStatusCode.NotFound, (await Call(HttpMethod.Get, $"/runs/{id}", b.Key)).Status);   // another player's run is not shown to exist
    }

    // ---- power-ups and claims --------------------------------------------------------------------------------------------------------

    [FactIfDb]
    public async Task A_power_up_must_be_in_the_inventory_and_is_taken_out_when_the_run_is_verified()
    {
        var p = await NewPlayer();
        object Make() => RunBody(Guid.NewGuid(), "story", 1, "abandoned", new[] { A(1, RunFixture.Q(1, 0), 0, 5000, "shield") }, durationSeconds: 30);
        Assert.Equal("power_up_not_owned", await Rejected(p, Make()));

        await Run("INSERT INTO inventory (player_id, item_id, quantity) VALUES (@p, (SELECT id FROM items WHERE code = 'shield'), 1)", ("p", p.Id));
        var ok = await Post(p, Make());
        Assert.Equal("verified", ok.GetProperty("status").GetString());
        Assert.False(ok.GetProperty("answers")[0].GetProperty("bugAdded").GetBoolean());   // the Shield blocked the Bug
        Assert.Equal(0, await Scalar<int>("SELECT quantity::int FROM inventory WHERE player_id = @p", ("p", p.Id)));
        Assert.Equal("power_up_not_owned", await Rejected(p, Make()));   // used up
        var (_, inventory) = await Call(HttpMethod.Get, "/me/inventory", p.Key);
        Assert.Equal(0, inventory.GetArrayLength());
    }

    [FactIfDb]
    public async Task The_coins_of_the_world_are_a_claim_that_is_cut_to_what_the_region_has()
    {
        var p = await NewPlayer();
        var id = Guid.NewGuid();
        // the Prologue: 5 correct answers (3 coins at 15 s) and a claim of 500 coins from the path: only 20 are possible
        var run = RunBody(id, "story", 0, "won", Right(0, 5, 15000), bugs: 0, claims: new { worldCoins = 500 }, durationSeconds: 200);
        var result = await Post(p, run);
        Assert.Equal(15 + 20, result.GetProperty("coinsEarned").GetInt32());
        Assert.Equal("claims_capped", await Scalar<string>("SELECT flag FROM runs WHERE id = @id", ("id", id)));
        Assert.Equal("""{"worldCoins": 500}""", await Scalar<string>("SELECT claims::text FROM runs WHERE id = @id", ("id", id)));
    }

    // ---- boards, statistics, history -----------------------------------------------------------------------------------------------------

    [FactIfDb]
    public async Task Time_attack_and_survival_keep_the_best_score_in_the_board()
    {
        var a = await NewPlayer(); var b = await NewPlayer();
        await Unlock(a, 2, 5); await Unlock(b, 2, 5);

        // Time Attack, band 1: five answers of 40 s use up the clock (fixture time_attack_clock_runs_out: 650 points)
        var first = await Post(a, RunBody(Guid.NewGuid(), "time_attack", 0, "finished", Right(1, 5), band: 1, durationSeconds: 205));
        Assert.Equal(650, first.GetProperty("score").GetInt32());
        Assert.Equal(1, first.GetProperty("boardPosition").GetInt32());
        // a faster player is better: answers at 20 s give more points, and 9 of them fill the clock
        var better = await Post(b, RunBody(Guid.NewGuid(), "time_attack", 0, "finished", Right(1, 9, 20000), band: 1, durationSeconds: 190));
        Assert.True(better.GetProperty("score").GetInt32() > 650);
        Assert.Equal(1, better.GetProperty("boardPosition").GetInt32());
        // the first player plays again and scores less: the board keeps the best, and a is second
        var worse = await Post(a, RunBody(Guid.NewGuid(), "time_attack", 0, "finished", Right(1, 5, 40000, from: 10), band: 1, durationSeconds: 205));
        Assert.Equal(2, worse.GetProperty("boardPosition").GetInt32());
        Assert.Equal(650, await Scalar<int>("SELECT score FROM leaderboard_best WHERE player_id = @p AND band = 1", ("p", a.Id)));

        // Survival: five wrong answers end the run; the board score puts the number of answers first
        var wrong = Enumerable.Range(0, 5).Select(i => A(i + 1, RunFixture.Q(1, i), 0, 5000));
        var survival = await Post(a, RunBody(Guid.NewGuid(), "survival", null, "finished", wrong, bugs: 5, durationSeconds: 60));
        Assert.Equal("verified", survival.GetProperty("status").GetString());
        Assert.Equal(5_000_000, await Scalar<int>("SELECT score FROM leaderboard_best b JOIN modes m ON m.id = b.mode_id WHERE m.code = 'survival' AND b.player_id = @p", ("p", a.Id)));
    }

    [FactIfDb]
    public async Task The_answers_go_into_the_statistics_and_the_weakest_topic_needs_ten_answers()
    {
        var p = await NewPlayer();
        // 12 answers in region 1 (topic variables): 3 right, 9 wrong. Time 5 s.
        var answers = Enumerable.Range(0, 12).Select(i => A(i + 1, RunFixture.Q(1, i), i < 3 ? 1 : 0, 5000));
        await Post(p, RunBody(Guid.NewGuid(), "practice", 1, "finished", answers, durationSeconds: 100));
        var (status, stats) = await Call(HttpMethod.Get, "/me/stats?language=python", p.Key);
        Assert.Equal(HttpStatusCode.OK, status);
        var topic = stats.GetProperty("topics").EnumerateArray().Single(t => t.GetProperty("topic").GetString() == "variables");
        Assert.Equal((12, 3), (topic.GetProperty("answered").GetInt32(), topic.GetProperty("correct").GetInt32()));
        Assert.Equal(25, topic.GetProperty("accuracyPercent").GetDouble());
        Assert.Equal(5, topic.GetProperty("averageSeconds").GetDouble());
        Assert.Equal("variables", stats.GetProperty("weakestTopic").GetString());
        Assert.Equal(HttpStatusCode.UnprocessableEntity, (await Call(HttpMethod.Get, "/me/stats", p.Key)).Status);
    }

    [FactIfDb]
    public async Task The_history_comes_in_pages_of_20_newest_first()
    {
        var p = await NewPlayer();
        for (var i = 0; i < 22; i++)
            await Post(p, RunBody(Guid.NewGuid(), "practice", 1, "finished", Right(1, 1, 5000, from: i), minutesAgo: i * 2, durationSeconds: 30));
        var (_, first) = await Call(HttpMethod.Get, "/me/history", p.Key);
        Assert.Equal(20, first.GetProperty("runs").GetArrayLength());
        var cursor = first.GetProperty("nextCursor").GetString();
        Assert.False(string.IsNullOrEmpty(cursor));
        var (_, second) = await Call(HttpMethod.Get, "/me/history?cursor=" + Uri.EscapeDataString(cursor!), p.Key);
        Assert.Equal(2, second.GetProperty("runs").GetArrayLength());
        Assert.Equal(JsonValueKind.Null, second.GetProperty("nextCursor").ValueKind);
        var times = first.GetProperty("runs").EnumerateArray().Concat(second.GetProperty("runs").EnumerateArray()).Select(r => r.GetProperty("finishedAt").GetDateTimeOffset()).ToList();
        Assert.Equal(times.OrderByDescending(t => t), times);
        Assert.EndsWith("+07:00", first.GetProperty("runs")[0].GetProperty("finishedAt").GetString());
        Assert.Equal(HttpStatusCode.UnprocessableEntity, (await Call(HttpMethod.Get, "/me/history?cursor=not-a-cursor", p.Key)).Status);
    }

    // ---- saves ------------------------------------------------------------------------------------------------------------------------------------

    [FactIfDb]
    public async Task A_save_is_stored_and_a_newer_save_of_the_server_is_not_overwritten()
    {
        var p = await NewPlayer();
        Assert.Equal(HttpStatusCode.NotFound, (await Call(HttpMethod.Get, "/me/saves/python", p.Key)).Status);
        var t0 = DateTimeOffset.UtcNow.AddHours(-1);
        object Save(DateTimeOffset at, int region) => new { language = "python", regionId = region, bugs = 2, state = new { mapPieces = new[] { 1, 2 } }, updatedAt = at };

        var (s1, b1) = await Call(HttpMethod.Put, "/me/saves/python", p.Key, Save(t0, 2));
        Assert.Equal(HttpStatusCode.OK, s1);
        Assert.Equal(2, b1.GetProperty("regionId").GetInt32());
        Assert.Equal(2, b1.GetProperty("state").GetProperty("mapPieces")[1].GetInt32());

        var (s2, b2) = await Call(HttpMethod.Put, "/me/saves/python", p.Key, Save(t0.AddMinutes(-10), 1));   // older: refused, the newer save of the server is the answer
        Assert.Equal(HttpStatusCode.Conflict, s2);
        Assert.Equal(2, b2.GetProperty("regionId").GetInt32());

        var (s3, _) = await Call(HttpMethod.Put, "/me/saves/python", p.Key, Save(t0.AddMinutes(10), 3));      // newer: stored
        Assert.Equal(HttpStatusCode.OK, s3);
        var (_, all) = await Call(HttpMethod.Get, "/me/saves", p.Key);
        Assert.Equal(3, all[0].GetProperty("regionId").GetInt32());

        var (s4, b4) = await Call(HttpMethod.Put, "/me/saves/python", p.Key, new { language = "python", regionId = 2, bugs = 5, state = new { }, updatedAt = t0 });   // 5 Bugs cannot be saved at a camp
        Assert.Equal(HttpStatusCode.UnprocessableEntity, s4);
        Assert.True(b4.GetProperty("fields").TryGetProperty("bugs", out _));
        Assert.Equal(HttpStatusCode.NotFound, (await Call(HttpMethod.Put, "/me/saves/cobol", p.Key, Save(t0, 1))).Status);
    }

    // ---- sync ----------------------------------------------------------------------------------------------------------------------------------------

    [FactIfDb]
    public async Task Sync_applies_the_lines_in_order_and_a_failure_of_one_line_does_not_stop_the_next()
    {
        var p = await NewPlayer();
        var goodRun = RunBody(Guid.NewGuid(), "practice", 1, "finished", Right(1, 1, 5000), durationSeconds: 30);
        var badRun = new { id = Guid.NewGuid(), mode = "practice" };   // no answers: refused for good
        var save = new { language = "python", regionId = 1, bugs = 1, state = new { }, updatedAt = DateTimeOffset.UtcNow.AddMinutes(-5) };
        var (status, body) = await Call(HttpMethod.Post, "/sync", p.Key, new
        {
            items = new object[]
            {
                new { outboxId = 11, kind = "run", payload = goodRun },
                new { outboxId = 12, kind = "run", payload = badRun },
                new { outboxId = 13, kind = "save", payload = save },
                new { outboxId = 14, kind = "purchase", payload = new { clientId = Guid.NewGuid(), itemCode = "shield" } },
                new { outboxId = 15, kind = "run", payload = goodRun },
            },
        });
        Assert.Equal(HttpStatusCode.OK, status);
        var results = body.GetProperty("results").EnumerateArray().ToList();
        Assert.Equal(new[] { "done", "rejected", "done", "rejected", "done" }, results.Select(r => r.GetProperty("status").GetString()).ToArray());   // the shield cannot be paid (no coins): refused for good, and the line after it is still applied
        Assert.Equal("insufficient_coins", results[3].GetProperty("code").GetString());
        Assert.Equal("validation_failed", results[1].GetProperty("code").GetString());
        Assert.Equal("verified", results[0].GetProperty("result").GetProperty("status").GetString());
        Assert.Equal(154, results[0].GetProperty("result").GetProperty("score").GetInt32());   // one answer at 5 s of 40 s: bonus 44, base 144, streak 10
        Assert.Equal(1, await Scalar<int>("SELECT count(*)::int FROM saves WHERE player_id = @p", ("p", p.Id)));
    }

    [FactIfDb]
    public async Task Sync_reports_a_conflict_and_refuses_more_than_20_lines()
    {
        var p = await NewPlayer();
        var newer = new { language = "python", regionId = 3, bugs = 0, state = new { }, updatedAt = DateTimeOffset.UtcNow.AddMinutes(-1) };
        var older = new { language = "python", regionId = 1, bugs = 0, state = new { }, updatedAt = DateTimeOffset.UtcNow.AddMinutes(-60) };
        await Call(HttpMethod.Put, "/me/saves/python", p.Key, newer);
        var (_, body) = await Call(HttpMethod.Post, "/sync", p.Key, new { items = new object[] { new { outboxId = 1, kind = "save", payload = older } } });
        var line = body.GetProperty("results")[0];
        Assert.Equal("conflict", line.GetProperty("status").GetString());
        Assert.Equal(3, line.GetProperty("result").GetProperty("regionId").GetInt32());   // the save of the server, so the game can ask the player

        var tooMany = Enumerable.Range(1, 21).Select(i => (object)new { outboxId = i, kind = "save", payload = older }).ToArray();
        Assert.Equal(HttpStatusCode.UnprocessableEntity, (await Call(HttpMethod.Post, "/sync", p.Key, new { items = tooMany })).Status);
        Assert.Equal(HttpStatusCode.UnprocessableEntity, (await Call(HttpMethod.Post, "/sync", p.Key, new { items = Array.Empty<object>() })).Status);
    }

    [FactIfDb]
    public async Task The_calls_of_a_player_need_a_key()
    {
        foreach (var (method, path) in new[] { (HttpMethod.Post, "/runs"), (HttpMethod.Post, "/sync"), (HttpMethod.Get, "/me/history"), (HttpMethod.Get, "/me/stats?language=python"), (HttpMethod.Get, "/me/inventory"), (HttpMethod.Get, "/me/saves") })
            Assert.Equal(HttpStatusCode.Unauthorized, (await Call(method, path, null)).Status);
    }
}


