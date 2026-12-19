using System.Net;
using System.Net.Http.Json;
using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using System.Text.RegularExpressions;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.AspNetCore.Routing;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.AspNetCore.Routing.Patterns;
using Microsoft.AspNetCore.Http;
using Microsoft.AspNetCore.Hosting;

namespace Eden.Server.Tests;

/// <summary>
/// Step S7: the security tests of section 18 of the server design, and the contract test (the routes of the server are the calls of openapi.yaml).
/// They run against a real PostgreSQL, like the call tests.
/// </summary>
[Collection("database")]
public sealed partial class SecurityTests(RunFixture fx) : IClassFixture<RunFixture>
{
    private static string NewKey() => Convert.ToBase64String(RandomNumberGenerator.GetBytes(32)).TrimEnd('=').Replace('+', '-').Replace('/', '_');
    private static readonly DateTimeOffset Start = DateTimeOffset.UtcNow.AddMinutes(-30).ToOffset(TimeSpan.FromHours(7));

    private async Task<(HttpStatusCode Status, JsonElement Body)> Call(HttpMethod method, string path, string? key, object? body = null, HttpClient? client = null, string? version = "2.0.0")
    {
        var request = new HttpRequestMessage(method, "/api/v1" + path);
        if (key is not null) request.Headers.TryAddWithoutValidation("Authorization", "Bearer " + key);
        if (version is not null) request.Headers.TryAddWithoutValidation("X-Client-Version", version);
        if (body is not null) request.Content = body is string text ? new StringContent(text, Encoding.UTF8, "application/json") : JsonContent.Create(body);
        var response = await (client ?? fx.Client).SendAsync(request);
        var content = await response.Content.ReadAsStringAsync();
        return (response.StatusCode, content.Length > 0 && content[0] is '{' or '[' ? JsonDocument.Parse(content).RootElement.Clone() : default);
    }

    private sealed record Player(string Key, Guid Id, string FriendCode, string Name);

    private async Task<Player> NewPlayer(string? role = null)
    {
        var key = NewKey();
        var name = "P" + Guid.NewGuid().ToString("N")[..10];
        var (status, me) = await Call(HttpMethod.Post, "/me", key, new { name });
        Assert.Equal(HttpStatusCode.Created, status);
        var player = new Player(key, Guid.Parse(me.GetProperty("id").GetString()!), me.GetProperty("friendCode").GetString()!, name);
        if (role is not null) await Run("UPDATE players SET role = @r::player_role WHERE id = @p", ("r", role), ("p", player.Id));
        return player;
    }

    private async Task Run(string sql, params (string Name, object Value)[] args)
    {
        await TestRetry.Async(async () =>
        {
            await using var cmd = fx.Data!.CreateCommand(sql);
            foreach (var (n, v) in args) cmd.Parameters.AddWithValue(n, v);
            await cmd.ExecuteNonQueryAsync();
        });
    }

    private async Task<T> Scalar<T>(string sql, params (string Name, object Value)[] args)
    {
        await using var cmd = fx.Data!.CreateCommand(sql);
        foreach (var (n, v) in args) cmd.Parameters.AddWithValue(n, v);
        return (T)(await cmd.ExecuteScalarAsync())!;
    }

    // ---------------------------------------------------------------------------------------------------------------- the contract
    /// <summary>One call of the server: its method and its path with the parameters written as {} and the type of each parameter.</summary>
    private sealed record Route(string Method, string Path, string Template)
    {
        public override string ToString() => Method + " " + Path;
    }

    private IEnumerable<Route> ServerRoutes() =>
        fx.Factory!.Services.GetRequiredService<EndpointDataSource>().Endpoints.OfType<RouteEndpoint>()
            .Where(e => e.RoutePattern.RawText!.StartsWith("/api/v1/", StringComparison.Ordinal))
            .SelectMany(e => (e.Metadata.GetMetadata<HttpMethodMetadata>()?.HttpMethods ?? []).Select(m => new Route(m, Normalize(e.RoutePattern.RawText!["/api/v1".Length..]), e.RoutePattern.RawText!["/api/v1".Length..])))
            .Where(r => r.Method is "GET" or "POST" or "PUT" or "DELETE")
            .Distinct();

    private static string Normalize(string path) => ParameterPattern().Replace(path, "{}");

    [GeneratedRegex(@"\{[^}]+\}")] private static partial Regex ParameterPattern();

    private static string OpenApiPath()
    {
        for (var dir = new DirectoryInfo(AppContext.BaseDirectory); dir is not null; dir = dir.Parent)
        {
            var candidate = Path.Combine(dir.FullName, "openapi.yaml");
            if (File.Exists(candidate)) return candidate;
            candidate = Path.Combine(dir.FullName, "Server", "openapi.yaml");
            if (File.Exists(candidate)) return candidate;
        }
        throw new FileNotFoundException("openapi.yaml was not found above the test folder.");
    }

    /// <summary>The calls of the contract. The file is read as text (the paths are the lines with two spaces and a slash, the methods the lines with four spaces).</summary>
    private static IReadOnlyList<Route> ContractRoutes()
    {
        var routes = new List<Route>();
        string? path = null;
        var inPaths = false;
        foreach (var line in File.ReadAllLines(OpenApiPath()))
        {
            if (line.StartsWith("paths:", StringComparison.Ordinal)) { inPaths = true; continue; }
            if (inPaths && line.Length > 0 && line[0] != ' ') break;   // the next top-level key ("components:")
            var p = Regex.Match(line, @"^  (/\S*):\s*$");
            if (p.Success) { path = p.Groups[1].Value; continue; }
            var m = Regex.Match(line, @"^    (get|post|put|delete):\s*$");
            if (m.Success && path is not null) routes.Add(new Route(m.Groups[1].Value.ToUpperInvariant(), Normalize(path), path));
        }
        return routes;
    }

    [FactIfDb]
    public void The_routes_of_the_server_are_the_calls_of_the_contract()
    {
        var contract = ContractRoutes().Select(r => r.ToString()).Order().ToList();
        var server = ServerRoutes().Select(r => r.ToString()).Order().ToList();
        Assert.Equal(52, contract.Count);
        Assert.Equal(string.Join('\n', contract), string.Join('\n', server));   // a difference is shown as two lists
    }

    // ---------------------------------------------------------------------------------------------------------------- keys
    /// <summary>The calls that need no key (or send the key themselves): everything else must answer 401 without one.</summary>
    private static readonly HashSet<string> OpenCalls =
    [
        "GET /health", "GET /health/db", "GET /status", "GET /content/questions/{}", "GET /leaderboards/{}/{}",
        "POST /me",            // the key is the profile that it introduces (a missing key is 422)
        "POST /auth/login",    // the same
    ];

    private static string Fill(string template) => Regex.Replace(template, @"\{(\w+)(?::(\w+))?\}", m => m.Groups[2].Value switch
    {
        "guid" => Guid.NewGuid().ToString(),
        "int" => "1",
        _ => m.Groups[1].Value switch { "friendCode" => "ZZZZZZZZ", "language" => "python", "mode" => "survival", _ => "x" },
    });

    [FactIfDb]
    public async Task Every_call_that_needs_a_player_answers_401_without_a_key_and_with_a_bad_key()
    {
        var checkedCalls = 0;
        foreach (var route in ServerRoutes().Where(r => !OpenCalls.Contains(r.Method + " " + r.Path)))
        {
            var path = Fill(route.Template);
            var body = route.Method is "POST" or "PUT" ? "{}" : null;
            foreach (var key in new string?[] { null, "short", new string('!', 43), NewKey() })   // none, too short, wrong characters, a key that nobody has
            {
                var (status, answer) = await Call(new HttpMethod(route.Method), path, key, body);
                Assert.True(status == HttpStatusCode.Unauthorized, $"{route} with the key '{key}' gave {(int)status}");
                Assert.Equal("unknown_key", answer.GetProperty("code").GetString());
            }
            checkedCalls++;
        }
        Assert.True(checkedCalls >= 40, "the list of calls is too short: " + checkedCalls);
    }

    [FactIfDb]
    public async Task A_key_in_the_address_or_in_another_header_is_not_a_key()
    {
        var p = await NewPlayer();
        foreach (var (name, value) in new[] { ("X-Api-Key", p.Key), ("X-Player-Key", p.Key), ("Cookie", "key=" + p.Key), ("Authorization", p.Key), ("Authorization", "Basic " + p.Key) })
        {
            var request = new HttpRequestMessage(HttpMethod.Get, "/api/v1/me");
            request.Headers.TryAddWithoutValidation("X-Client-Version", "2.0.0");
            request.Headers.TryAddWithoutValidation(name, value);
            Assert.Equal(HttpStatusCode.Unauthorized, (await fx.Client.SendAsync(request)).StatusCode);
        }
        var inAddress = new HttpRequestMessage(HttpMethod.Get, "/api/v1/me?key=" + p.Key);
        inAddress.Headers.TryAddWithoutValidation("X-Client-Version", "2.0.0");
        Assert.Equal(HttpStatusCode.Unauthorized, (await fx.Client.SendAsync(inAddress)).StatusCode);
    }

    [FactIfDb]
    public async Task The_player_is_never_taken_from_the_request()
    {
        var a = await NewPlayer(); var b = await NewPlayer();
        // a body or an address that names another player changes nothing: the key decides
        var (_, me) = await Call(HttpMethod.Get, $"/me?playerId={b.Id}&id={b.Id}", a.Key);
        Assert.Equal(a.Id.ToString(), me.GetProperty("id").GetString());
        await Call(HttpMethod.Put, "/me/name", a.Key, new { name = "Renamed" + Guid.NewGuid().ToString("N")[..6], playerId = b.Id, id = b.Id });
        Assert.StartsWith("P", await Scalar<string>("SELECT name FROM players WHERE id = @p", ("p", b.Id)));

        // another player's run, Duel and class are not shown to exist
        var run = Guid.NewGuid();
        var (created, _) = await Call(HttpMethod.Post, "/runs", a.Key, new Dictionary<string, object?>
        {
            ["id"] = run, ["mode"] = "practice", ["language"] = "python", ["regionId"] = 1, ["result"] = "finished", ["clientVersion"] = "2.0.0", ["startedAt"] = Start,
            ["finishedAt"] = Start.AddSeconds(60), ["answers"] = new[] { new { seq = 1, questionId = RunFixture.Q(1, 0), given = 1, timeMs = 5000, usedHint = false } },
        });
        Assert.Equal(HttpStatusCode.Created, created);
        Assert.Equal(HttpStatusCode.OK, (await Call(HttpMethod.Get, $"/runs/{run}", a.Key)).Status);
        Assert.Equal(HttpStatusCode.NotFound, (await Call(HttpMethod.Get, $"/runs/{run}", b.Key)).Status);

        // the same run id from another player is refused, and the first run stays the first player's
        var (stolen, body) = await Call(HttpMethod.Post, "/runs", b.Key, new Dictionary<string, object?>
        {
            ["id"] = run, ["mode"] = "practice", ["language"] = "python", ["regionId"] = 1, ["result"] = "finished", ["clientVersion"] = "2.0.0", ["startedAt"] = Start,
            ["finishedAt"] = Start.AddSeconds(60), ["answers"] = new[] { new { seq = 1, questionId = RunFixture.Q(1, 0), given = 1, timeMs = 5000, usedHint = false } },
        });
        Assert.Equal((HttpStatusCode.Conflict, "run_id_taken"), (stolen, body.GetProperty("code").GetString()));
        Assert.Equal(a.Id, await Scalar<Guid>("SELECT player_id FROM runs WHERE id = @r", ("r", run)));
    }

    // ---------------------------------------------------------------------------------------------------------------- what the game cannot decide
    [FactIfDb]
    public async Task A_player_cannot_give_himself_a_role_coins_or_a_level_with_extra_fields()
    {
        var key = NewKey();
        var (status, me) = await Call(HttpMethod.Post, "/me", key, new { name = "Mass" + Guid.NewGuid().ToString("N")[..6], role = "admin", coins = 99999, level = 50, xp = 5000, duelRating = 4000, bannedAt = (string?)null });
        Assert.Equal(HttpStatusCode.Created, status);
        var id = Guid.Parse(me.GetProperty("id").GetString()!);
        await Call(HttpMethod.Put, "/me/name", key, new { name = "Mass" + Guid.NewGuid().ToString("N")[..6], role = "admin", coins = 99999 });
        await Call(HttpMethod.Put, "/me/profile", key, new { costumeCode = (string?)null, role = "admin", coins = 99999 });
        await Call(HttpMethod.Post, "/me/teacher", key, new { code = "AAAAAAAAAAAA", role = "admin" });   // a code that does not exist

        var (_, after) = await Call(HttpMethod.Get, "/me", key);
        Assert.Equal(("player", 0, 1, 1000), (after.GetProperty("role").GetString(), after.GetProperty("coins").GetInt32(), after.GetProperty("level").GetInt32(), after.GetProperty("duelRating").GetInt32()));
        Assert.Equal(0, await Scalar<int>("SELECT xp FROM players WHERE id = @p", ("p", id)));

        // a run cannot bring its own score, XP or coins
        var (created, run) = await Call(HttpMethod.Post, "/runs", key, new Dictionary<string, object?>
        {
            ["id"] = Guid.NewGuid(), ["mode"] = "practice", ["language"] = "python", ["regionId"] = 1, ["result"] = "finished", ["clientVersion"] = "2.0.0", ["startedAt"] = Start,
            ["finishedAt"] = Start.AddSeconds(60), ["clientScore"] = 999999, ["score"] = 999999, ["xpEarned"] = 99999, ["coinsEarned"] = 99999,
            ["answers"] = new[] { new { seq = 1, questionId = RunFixture.Q(1, 0), given = 0, timeMs = 5000, usedHint = false } },   // a wrong answer
        });
        Assert.Equal(HttpStatusCode.Created, created);
        Assert.Equal((0, 0, 0), (run.GetProperty("score").GetInt32(), run.GetProperty("xpEarned").GetInt32(), run.GetProperty("coinsEarned").GetInt32()));
        Assert.Equal(0, await Scalar<int>("SELECT coins FROM players WHERE id = @p", ("p", id)));
    }

    [FactIfDb]
    public async Task A_teacher_code_never_makes_an_administrator()
    {
        var admin = await NewPlayer("admin"); var player = await NewPlayer();
        var (_, made) = await Call(HttpMethod.Post, "/admin/teacher-codes", admin.Key);
        await Call(HttpMethod.Post, "/me/teacher", player.Key, new { code = made.GetProperty("code").GetString() });
        Assert.Equal("teacher", await Scalar<string>("SELECT role::text FROM players WHERE id = @p", ("p", player.Id)));
        Assert.Equal(HttpStatusCode.Forbidden, (await Call(HttpMethod.Post, "/admin/teacher-codes", player.Key)).Status);   // a teacher is not an administrator
        Assert.Equal("admin", await Scalar<string>("SELECT role::text FROM players WHERE id = @p", ("p", admin.Id)));
    }

    // ---------------------------------------------------------------------------------------------------------------- text from the player
    private static readonly string[] Nasty =
    [
        "x'; DROP TABLE players; --", "' OR '1'='1", "\"; DELETE FROM runs; --", "1; SELECT pg_sleep(5)", "%27%20OR%201%3D1", "\\'; --", "' UNION SELECT key_hash FROM player_keys --",
        "../../etc/passwd", "<script>alert(1)</script>", "\u0000", "{{7*7}}", "${jndi:ldap://x}",
    ];

    [FactIfDb]
    public async Task Text_with_SQL_in_it_is_refused_or_stored_as_plain_text_and_the_tables_stay()
    {
        var teacher = await NewPlayer("teacher"); var admin = await NewPlayer("admin"); var p = await NewPlayer();
        var players = await Scalar<long>("SELECT count(*) FROM players");
        await Run("UPDATE languages SET is_released = true WHERE code = 'python'");

        foreach (var text in Nasty)
        {
            var encoded = Uri.EscapeDataString(text);
            // names and codes have a format: the text is refused with 422 (or 404 for a code that does not exist), never 500
            foreach (var (method, path, key, body) in new (HttpMethod, string, string?, object?)[]
            {
                (HttpMethod.Put, "/me/name", p.Key, new { name = text }),
                (HttpMethod.Post, "/me/account", p.Key, new { username = text, password = "correct horse battery" }),
                (HttpMethod.Post, "/me/teacher", p.Key, new { code = text }),
                (HttpMethod.Post, "/friends", p.Key, new { friendCode = text }),
                (HttpMethod.Post, "/classes/join", p.Key, new { code = text }),
                (HttpMethod.Post, "/duels", p.Key, new { language = text, band = 1 }),
                (HttpMethod.Get, $"/leaderboards/{encoded}/python", p.Key, null),
                (HttpMethod.Get, $"/leaderboards/survival/{encoded}", p.Key, null),
                (HttpMethod.Get, $"/leaderboards/survival/python?scope={encoded}", p.Key, null),
                (HttpMethod.Get, $"/daily/{encoded}", p.Key, null),
                (HttpMethod.Get, $"/me/history?cursor={encoded}", p.Key, null),
                (HttpMethod.Get, $"/me/stats?language={encoded}", p.Key, null),
                (HttpMethod.Get, $"/me/saves/{encoded}", p.Key, null),
                (HttpMethod.Get, $"/content/questions/{encoded}?since={encoded}", null, null),
                (HttpMethod.Post, $"/friends/{encoded}/accept", p.Key, null),
                (HttpMethod.Post, $"/admin/players/{encoded}/ban", admin.Key, null),
                (HttpMethod.Put, $"/admin/questions/1/active?language={encoded}", admin.Key, new { active = true }),
                (HttpMethod.Get, $"/admin/runs?kind={encoded}", admin.Key, null),
                (HttpMethod.Get, $"/duels?box={encoded}", p.Key, null),
                (HttpMethod.Post, "/shop/purchases", p.Key, new { clientId = Guid.NewGuid(), itemCode = text }),
            })
            {
                if (text.Contains('\0') && path.Contains(encoded)) continue;   // a null character in an address never reaches the program (the web server refuses it)
                var (status, _) = await Call(method, path, key, body);
                Assert.True((int)status is >= 400 and < 500, $"{method} {path} with '{text}' gave {(int)status}");
            }
        }
        Assert.Equal(players, await Scalar<long>("SELECT count(*) FROM players"));
        Assert.Equal(1L, await Scalar<long>("SELECT count(*) FROM pg_tables WHERE tablename = 'classes'"));

        // text that has no format (a class name) is kept exactly as it was written, and is not run
        foreach (var text in Nasty.Where(t => t != "\u0000"))
        {
            var (status, made) = await Call(HttpMethod.Post, "/classes", teacher.Key, new { name = text.Length > 60 ? text[..60] : text, language = "python", regionFrom = 1, regionTo = 2 });
            Assert.Equal(HttpStatusCode.Created, status);
            Assert.Equal(text, made.GetProperty("name").GetString());
            var (_, same) = await Call(HttpMethod.Get, $"/classes/{made.GetProperty("id").GetString()}", teacher.Key);
            Assert.Equal(text, same.GetProperty("name").GetString());
        }
        Assert.Equal(players, await Scalar<long>("SELECT count(*) FROM players"));
    }

    [FactIfDb]
    public async Task A_name_with_a_tag_or_a_space_is_refused()
    {
        var p = await NewPlayer();
        foreach (var name in new[] { "<b>x</b>", "a b c", "ab", new string('a', 21), "name\n", "névé", "admin_x", "Eden_fan", "Rook_2" })
        {
            var (status, body) = await Call(HttpMethod.Put, "/me/name", p.Key, new { name });
            Assert.True(status == HttpStatusCode.UnprocessableEntity, $"'{name}' gave {(int)status} {body}");
        }
    }

    // ---------------------------------------------------------------------------------------------------------------- bodies
    [FactIfDb]
    public async Task A_large_or_broken_or_strange_body_is_refused_and_never_gives_500()
    {
        var p = await NewPlayer();
        var big = await Call(HttpMethod.Post, "/runs", p.Key, new string('a', 300 * 1024));
        Assert.Equal(HttpStatusCode.RequestEntityTooLarge, big.Status);

        var deep = new string('[', 5000) + new string(']', 5000);
        foreach (var body in new[]
        {
            "{", "not json", "[]", "null", "\"text\"", "123", deep, "{\"id\":\"not-a-guid\"}", "{\"answers\":[{\"timeMs\":99999999999999999999}]}",
            "{\"answers\":\"x\"}", "{\"id\":\"00000000-0000-0000-0000-000000000000\",\"answers\":[]}",
            "{\"id\":\"" + Guid.NewGuid() + "\",\"mode\":\"practice\",\"language\":\"python\",\"regionId\":1,\"result\":\"won\",\"clientVersion\":\"2.0.0\",\"startedAt\":\"2026-12-18T10:00:00+07:00\",\"answers\":[{\"seq\":1,\"questionId\":1100,\"given\":{\"a\":{\"b\":[1,2,3]}},\"timeMs\":-1}]}",
        })
            foreach (var path in new[] { "/runs", "/sync", "/me/name", "/me/account", "/shop/purchases", "/friends", "/duels", "/classes", "/classes/join" })
            {
                var (status, _) = await Call(HttpMethod.Post, path, p.Key, body);
                Assert.True((int)status is >= 400 and < 500, $"POST {path} with {body[..Math.Min(40, body.Length)]} gave {(int)status}");
            }
    }

    [FactIfDb]
    public async Task A_sync_line_of_an_unknown_kind_is_answered_as_refused_and_changes_nothing()
    {
        var p = await NewPlayer();
        var (status, body) = await Call(HttpMethod.Post, "/sync", p.Key, new { items = new object[] { new { outboxId = 1, kind = "drop_tables", payload = new { } } } });
        Assert.Equal(HttpStatusCode.OK, status);
        var line = body.GetProperty("results")[0];
        Assert.Equal(1, line.GetProperty("outboxId").GetInt32());
        Assert.NotEqual("done", line.GetProperty("status").GetString());
        Assert.Equal(1L, await Scalar<long>("SELECT count(*) FROM players WHERE id = @p", ("p", p.Id)));
    }

    // ---------------------------------------------------------------------------------------------------------------- logs, headers, limits
    [FactIfDb]
    public async Task No_key_password_or_body_is_written_to_a_log()
    {
        var secretBody = "BodyMarker" + Guid.NewGuid().ToString("N");
        var secretPassword = "PasswordMarker" + Guid.NewGuid().ToString("N");
        var key = NewKey();
        var wrongKey = NewKey();
        var username = "log" + Guid.NewGuid().ToString("N")[..8];

        await Call(HttpMethod.Post, "/me", key, new { name = "Log" + Guid.NewGuid().ToString("N")[..8] });
        await Call(HttpMethod.Post, "/me/account", key, new { username, password = secretPassword });
        await Call(HttpMethod.Post, "/auth/login", wrongKey, new { username, password = secretPassword + "x" });          // a wrong password
        await Call(HttpMethod.Post, "/auth/login", wrongKey, new { username = "nobody_here", password = secretPassword });   // an unknown username
        await Call(HttpMethod.Get, "/me", wrongKey);                                                                         // an unknown key
        await Call(HttpMethod.Put, "/me/name", key, new { name = secretBody });                                              // refused by the rules
        await Call(HttpMethod.Post, "/runs", key, "{\"note\":\"" + secretBody + "\"");                                      // a body that is not JSON
        await Call(HttpMethod.Post, "/runs", key, new string('a', 300 * 1024));                                              // too large
        await Call(HttpMethod.Post, "/friends", key, new { friendCode = secretBody });
        await Call(HttpMethod.Get, "/nothing-here", key);
        await Call(HttpMethod.Put, "/me/password", key, new { currentPassword = secretPassword + "x", newPassword = secretPassword + "y" });

        var lines = fx.Logs.Lines;
        Assert.NotEmpty(lines);   // the capture works
        foreach (var secret in new[] { key, wrongKey, secretBody, secretPassword, "Bearer " })
            Assert.DoesNotContain(lines, l => l.Contains(secret, StringComparison.Ordinal));
        Assert.DoesNotContain(lines, l => l.Contains(PlayerHash(key), StringComparison.Ordinal));   // not even the hash of a key
    }

    private static string PlayerHash(string key) => Eden.Server.Domain.PlayerRules.HashKey(key);

    [FactIfDb]
    public async Task The_server_sends_no_CORS_header_and_answers_a_preflight_with_no_permission()
    {
        var request = new HttpRequestMessage(HttpMethod.Options, "/api/v1/me");
        request.Headers.TryAddWithoutValidation("Origin", "https://evil.example");
        request.Headers.TryAddWithoutValidation("Access-Control-Request-Method", "GET");
        var preflight = await fx.Client.SendAsync(request);
        Assert.DoesNotContain(preflight.Headers.Select(h => h.Key), h => h.StartsWith("Access-Control-", StringComparison.OrdinalIgnoreCase));

        var p = await NewPlayer();
        var get = new HttpRequestMessage(HttpMethod.Get, "/api/v1/me");
        get.Headers.TryAddWithoutValidation("Origin", "https://evil.example");
        get.Headers.TryAddWithoutValidation("Authorization", "Bearer " + p.Key);
        get.Headers.TryAddWithoutValidation("X-Client-Version", "2.0.0");
        var response = await fx.Client.SendAsync(get);
        Assert.DoesNotContain(response.Headers.Select(h => h.Key), h => h.StartsWith("Access-Control-", StringComparison.OrdinalIgnoreCase));
        Assert.False(response.Headers.Contains("Set-Cookie"));
    }

    private WebApplicationFactory<Program> Server(params (string Key, string Value)[] limits) => new WebApplicationFactory<Program>().WithWebHostBuilder(b =>
    {
        b.UseEnvironment("Testing");
        b.UseSetting("ConnectionStrings:Default", PlayerFixture.Connection!);
        b.UseSetting("Database:MigrateOnStart", "false");
        b.UseSetting("Content:ImportOnStart", "false");
        foreach (var (k, v) in limits) b.UseSetting("RateLimits:" + k, v);
    });

    [FactIfDb]
    public async Task Runs_and_syncs_are_limited_for_each_key_together()
    {
        using var server = Server(("RunsPerMinute", "2"));
        var http = server.CreateClient();
        var a = NewKey(); var b = NewKey();
        await Call(HttpMethod.Post, "/me", a, new { name = "Lim" + Guid.NewGuid().ToString("N")[..8] }, http);
        await Call(HttpMethod.Post, "/me", b, new { name = "Lim" + Guid.NewGuid().ToString("N")[..8] }, http);

        Assert.Equal(HttpStatusCode.UnprocessableEntity, (await Call(HttpMethod.Post, "/runs", a, new { }, http)).Status);
        Assert.Equal(HttpStatusCode.UnprocessableEntity, (await Call(HttpMethod.Post, "/sync", a, new { }, http)).Status);
        var (status, body) = await Call(HttpMethod.Post, "/runs", a, new { }, http);
        Assert.Equal((HttpStatusCode)429, status);
        Assert.Equal("rate_limited", body.GetProperty("code").GetString());
        Assert.Equal((HttpStatusCode)429, (await Call(HttpMethod.Post, "/sync", a, new { }, http)).Status);
        // another player has its own count, and the other calls of the first player are not stopped
        Assert.Equal(HttpStatusCode.UnprocessableEntity, (await Call(HttpMethod.Post, "/runs", b, new { }, http)).Status);
        Assert.Equal(HttpStatusCode.OK, (await Call(HttpMethod.Get, "/me", a, null, http)).Status);
    }

    [FactIfDb]
    public async Task A_player_that_sends_too_many_calls_a_minute_is_slowed_and_others_are_not()
    {
        using var server = Server(("PlayerPerMinute", "5"));
        var http = server.CreateClient();
        var a = NewKey(); var b = NewKey();
        await Call(HttpMethod.Post, "/me", a, new { name = "Many" + Guid.NewGuid().ToString("N")[..8] }, http);   // the first of 5
        await Call(HttpMethod.Post, "/me", b, new { name = "Many" + Guid.NewGuid().ToString("N")[..8] }, http);
        for (var i = 0; i < 4; i++) Assert.Equal(HttpStatusCode.OK, (await Call(HttpMethod.Get, "/me", a, null, http)).Status);
        var (status, body) = await Call(HttpMethod.Get, "/me", a, null, http);
        Assert.Equal((HttpStatusCode)429, status);
        Assert.True(body.GetProperty("retryAfterSeconds").GetInt32() > 0);
        Assert.Equal(HttpStatusCode.OK, (await Call(HttpMethod.Get, "/me", b, null, http)).Status);
    }
}
