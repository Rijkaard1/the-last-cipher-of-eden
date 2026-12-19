using System.Net;
using System.Net.Http.Json;
using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using Eden.Server.Data;
using Eden.Server.Domain;
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Mvc.Testing;
using Npgsql;

namespace Eden.Server.Tests;

[CollectionDefinition("database", DisableParallelization = true)]
public class DatabaseCollection;

/// <summary>The server with a real database. One server for the whole class; every test makes its own players (random keys, random names).</summary>
public sealed class PlayerFixture : IAsyncLifetime
{
    public static readonly string? Connection = Environment.GetEnvironmentVariable("EDEN_TEST_DB");
    public WebApplicationFactory<Program>? Factory { get; private set; }
    public NpgsqlDataSource? Data { get; private set; }
    public HttpClient Client { get; private set; } = null!;

    public async Task InitializeAsync()
    {
        if (Connection is null) return;
        Data = NpgsqlDataSource.Create(ConnectionStrings.ToNpgsql(Connection));
        await using (var cmd = Data.CreateCommand("DROP SCHEMA public CASCADE; CREATE SCHEMA public;")) await cmd.ExecuteNonQueryAsync();
        Factory = new WebApplicationFactory<Program>().WithWebHostBuilder(b =>
        {
            b.UseEnvironment("Testing");
            b.UseSetting("ConnectionStrings:Default", Connection);
            b.UseSetting("Content:ImportOnStart", "false");   // these tests are about players
            b.UseSetting("RateLimits:LoginFailuresPer10Minutes", "5");
            // the limits of an address are shared by all tests here (the test server has one address), so they are high; RateLimitTests tests them
            b.UseSetting("RateLimits:ProfileCreatePerHour", "100000");
            b.UseSetting("RateLimits:AccountPerHour", "100000");
            b.UseSetting("RateLimits:LoginPerMinute", "100000");
            b.UseSetting("RateLimits:UnknownKeyPerMinute", "100000");
            b.UseSetting("RateLimits:PlayerPerMinute", "100000");
            b.UseSetting("RateLimits:AnonymousPerMinute", "100000");
        });
        Client = Factory.CreateClient();   // starts the server, which builds the database
    }

    public async Task DisposeAsync()
    {
        Factory?.Dispose();
        if (Data is not null) await Data.DisposeAsync();
    }
}

[Collection("database")]
public sealed class PlayerApiTests(PlayerFixture fx) : IClassFixture<PlayerFixture>
{
    private HttpClient Http => fx.Client;

    private static string NewKey() => Convert.ToBase64String(RandomNumberGenerator.GetBytes(32)).TrimEnd('=').Replace('+', '-').Replace('/', '_');
    private static string NewName() => "P" + Guid.NewGuid().ToString("N")[..10];
    private const string Password = "correct horse battery";

    private async Task<(HttpStatusCode Status, JsonElement Body, HttpResponseMessage Response)> Call(HttpMethod method, string path, string? key, object? body = null, string? version = "2.0.0")
    {
        var request = new HttpRequestMessage(method, "/api/v1" + path);
        if (key is not null) request.Headers.TryAddWithoutValidation("Authorization", "Bearer " + key);
        if (version is not null) request.Headers.TryAddWithoutValidation("X-Client-Version", version);
        if (body is not null) request.Content = JsonContent.Create(body);
        var response = await Http.SendAsync(request);
        var text = await response.Content.ReadAsStringAsync();
        return (response.StatusCode, text.Length > 0 ? JsonDocument.Parse(text).RootElement.Clone() : default, response);
    }

    private async Task<(string Key, JsonElement Me)> NewPlayer(string? name = null)
    {
        var key = NewKey();
        var (status, body, _) = await Call(HttpMethod.Post, "/me", key, new { name = name ?? NewName() });
        Assert.Equal(HttpStatusCode.Created, status);
        return (key, body);
    }

    private async Task<(string Key, JsonElement Me, string Username)> NewPlayerWithAccount()
    {
        var (key, me) = await NewPlayer();
        var username = "u" + Guid.NewGuid().ToString("N")[..10];
        var (status, _, _) = await Call(HttpMethod.Post, "/me/account", key, new { username, password = Password });
        Assert.Equal(HttpStatusCode.OK, status);
        return (key, me, username);
    }

    private async Task<T> Scalar<T>(string sql, params (string Name, object Value)[] args)
    {
        await using var cmd = fx.Data!.CreateCommand(sql);
        foreach (var (n, v) in args) cmd.Parameters.AddWithValue(n, v);
        return (T)(await cmd.ExecuteScalarAsync())!;
    }

    private async Task Run(string sql, params (string Name, object Value)[] args)
    {
        await using var cmd = fx.Data!.CreateCommand(sql);
        foreach (var (n, v) in args) cmd.Parameters.AddWithValue(n, v);
        await cmd.ExecuteNonQueryAsync();
    }

    private static string Code(JsonElement body) => body.GetProperty("code").GetString()!;

    // ---- first contact ---------------------------------------------------------------------------------------------------------

    [FactIfDb]
    public async Task First_contact_makes_a_profile_and_sending_it_again_returns_the_same_one()
    {
        var key = NewKey();
        var (status, me, _) = await Call(HttpMethod.Post, "/me", key, new { name = "Paing_" + Guid.NewGuid().ToString("N")[..4] });
        Assert.Equal(HttpStatusCode.Created, status);
        Assert.Matches("^[A-Z2-9]{8}$", me.GetProperty("friendCode").GetString());
        Assert.Equal("player", me.GetProperty("role").GetString());
        Assert.Equal(1, me.GetProperty("level").GetInt32());
        Assert.Equal(100, me.GetProperty("xpForNextLevel").GetInt32());
        Assert.Equal(0, me.GetProperty("coins").GetInt32());
        Assert.Equal("Beginner", me.GetProperty("rank").GetString());
        Assert.False(me.GetProperty("hasAccount").GetBoolean());
        Assert.Equal("story,practice,daily,class", string.Join(",", me.GetProperty("unlockedModes").EnumerateArray().Select(x => x.GetString())));

        var (again, same, _) = await Call(HttpMethod.Post, "/me", key, new { name = "Other_name" });
        Assert.Equal(HttpStatusCode.OK, again);
        Assert.Equal(me.GetProperty("id").GetString(), same.GetProperty("id").GetString());
        Assert.NotEqual("Other_name", same.GetProperty("name").GetString());   // the profile that exists is returned unchanged
    }

    [FactIfDb]
    public async Task Only_the_hash_of_the_key_is_stored()
    {
        var (key, me) = await NewPlayer();
        var id = Guid.Parse(me.GetProperty("id").GetString()!);
        Assert.Equal(PlayerRules.HashKey(key), await Scalar<string>("SELECT key_hash FROM player_keys WHERE player_id = @id", ("id", id)));
        Assert.Equal(0, await Scalar<int>("SELECT count(*)::int FROM player_keys WHERE key_hash = @k", ("k", key)));
    }

    [FactIfDb]
    public async Task A_bad_first_contact_is_refused_with_the_field_that_is_wrong()
    {
        var (s1, b1, _) = await Call(HttpMethod.Post, "/me", NewKey(), new { name = "a b" });
        Assert.Equal(HttpStatusCode.UnprocessableEntity, s1);
        Assert.Equal("validation_failed", Code(b1));
        Assert.Equal(PlayerRules.NameMessage, b1.GetProperty("fields").GetProperty("name").GetString());

        var (s2, b2, _) = await Call(HttpMethod.Post, "/me", NewKey(), new { name = "Admin_01" });
        Assert.Equal(HttpStatusCode.UnprocessableEntity, s2);
        Assert.Equal("name_not_allowed", Code(b2));

        var (s3, b3, _) = await Call(HttpMethod.Post, "/me", null, new { name = NewName() });
        Assert.Equal(HttpStatusCode.UnprocessableEntity, s3);
        Assert.True(b3.GetProperty("fields").TryGetProperty("authorization", out _));

        var (s4, _, _) = await Call(HttpMethod.Post, "/me", "too-short", new { name = NewName() });
        Assert.Equal(HttpStatusCode.UnprocessableEntity, s4);

        var request = new HttpRequestMessage(HttpMethod.Post, "/api/v1/me") { Content = new StringContent("{ not json", Encoding.UTF8, "application/json") };
        request.Headers.TryAddWithoutValidation("Authorization", "Bearer " + NewKey());
        request.Headers.TryAddWithoutValidation("X-Client-Version", "2.0.0");
        var response = await Http.SendAsync(request);
        Assert.Equal(HttpStatusCode.UnprocessableEntity, response.StatusCode);
    }

    [FactIfDb]
    public async Task An_old_game_or_no_version_gets_426()
    {
        var (s1, b1, _) = await Call(HttpMethod.Post, "/me", NewKey(), new { name = NewName() }, version: "1.9.0");
        Assert.Equal((HttpStatusCode)426, s1);
        Assert.Equal("client_too_old", Code(b1));
        var (s2, _, _) = await Call(HttpMethod.Post, "/me", NewKey(), new { name = NewName() }, version: null);
        Assert.Equal((HttpStatusCode)426, s2);
    }

    // ---- the key check -----------------------------------------------------------------------------------------------------------

    [FactIfDb]
    public async Task A_call_without_a_known_key_gets_401_unknown_key()
    {
        foreach (var key in new string?[] { null, NewKey(), "short" })
        {
            var (status, body, _) = await Call(HttpMethod.Get, "/me", key);
            Assert.Equal(HttpStatusCode.Unauthorized, status);
            Assert.Equal("unknown_key", Code(body));
        }
    }

    [FactIfDb]
    public async Task A_known_key_reads_the_profile_and_changes_the_name()
    {
        var (key, me) = await NewPlayer();
        var (status, got, _) = await Call(HttpMethod.Get, "/me", key);
        Assert.Equal(HttpStatusCode.OK, status);
        Assert.Equal(me.GetProperty("id").GetString(), got.GetProperty("id").GetString());

        var (s2, renamed, _) = await Call(HttpMethod.Put, "/me/name", key, new { name = "NewName_7" });
        Assert.Equal(HttpStatusCode.OK, s2);
        Assert.Equal("NewName_7", renamed.GetProperty("name").GetString());
        var (s3, _, _) = await Call(HttpMethod.Put, "/me/name", key, new { name = "x" });
        Assert.Equal(HttpStatusCode.UnprocessableEntity, s3);
    }

    [FactIfDb]
    public async Task A_banned_player_is_refused_everywhere()
    {
        var (key, me) = await NewPlayer();
        await Run("UPDATE players SET banned_at = now() WHERE id = @id", ("id", Guid.Parse(me.GetProperty("id").GetString()!)));
        var (s1, b1, _) = await Call(HttpMethod.Get, "/me", key);
        Assert.Equal(HttpStatusCode.Forbidden, s1);
        Assert.Equal("player_banned", Code(b1));
        var (s2, b2, _) = await Call(HttpMethod.Post, "/me", key, new { name = NewName() });
        Assert.Equal(HttpStatusCode.Forbidden, s2);
        Assert.Equal("player_banned", Code(b2));
    }

    // ---- the optional account -------------------------------------------------------------------------------------------------

    [FactIfDb]
    public async Task A_player_adds_an_account_and_the_password_is_stored_only_as_a_hash()
    {
        var (key, me) = await NewPlayer();
        var username = "Acc_" + Guid.NewGuid().ToString("N")[..8];
        var (status, body, _) = await Call(HttpMethod.Post, "/me/account", key, new { username, password = Password });
        Assert.Equal(HttpStatusCode.OK, status);
        Assert.True(body.GetProperty("hasAccount").GetBoolean());
        Assert.Equal(username, body.GetProperty("username").GetString());
        Assert.Equal(me.GetProperty("id").GetString(), body.GetProperty("id").GetString());   // the same profile: nothing is lost

        var stored = await Scalar<string>("SELECT password_hash FROM players WHERE id = @id", ("id", Guid.Parse(me.GetProperty("id").GetString()!)));
        Assert.StartsWith("$argon2id$v=19$m=19456,t=2,p=1$", stored);
        Assert.DoesNotContain(Password, stored);

        var (again, ab, _) = await Call(HttpMethod.Post, "/me/account", key, new { username = username + "x", password = Password });
        Assert.Equal(HttpStatusCode.Conflict, again);
        Assert.Equal("already_has_account", Code(ab));
    }

    [FactIfDb]
    public async Task An_account_is_refused_for_a_weak_password_or_a_username_in_use()
    {
        var (key, _) = await NewPlayer();
        var (s1, b1, _) = await Call(HttpMethod.Post, "/me/account", key, new { username = "ok_name", password = "12345678" });
        Assert.Equal(HttpStatusCode.UnprocessableEntity, s1);
        Assert.True(b1.GetProperty("fields").TryGetProperty("password", out _));
        var (s2, b2, _) = await Call(HttpMethod.Post, "/me/account", key, new { username = "bad name", password = Password });
        Assert.Equal(HttpStatusCode.UnprocessableEntity, s2);
        Assert.True(b2.GetProperty("fields").TryGetProperty("username", out _));

        var (_, _, taken) = await NewPlayerWithAccount();
        var (otherKey, _) = await NewPlayer();
        var (s3, b3, _) = await Call(HttpMethod.Post, "/me/account", otherKey, new { username = taken.ToUpperInvariant(), password = Password });
        Assert.Equal(HttpStatusCode.Conflict, s3);
        Assert.Equal("username_taken", Code(b3));
    }

    [FactIfDb]
    public async Task Logging_in_on_another_computer_adds_its_key_to_the_same_profile()
    {
        var (key1, me, username) = await NewPlayerWithAccount();
        var key2 = NewKey();   // a computer that has never talked to the server
        var (status, body, _) = await Call(HttpMethod.Post, "/auth/login", key2, new { username = username.ToUpperInvariant(), password = Password });
        Assert.Equal(HttpStatusCode.OK, status);
        Assert.Equal(me.GetProperty("id").GetString(), body.GetProperty("id").GetString());

        Assert.Equal(HttpStatusCode.OK, (await Call(HttpMethod.Get, "/me", key2)).Status);   // the new computer works
        Assert.Equal(HttpStatusCode.OK, (await Call(HttpMethod.Get, "/me", key1)).Status);   // and so does the old one
    }

    [FactIfDb]
    public async Task A_wrong_password_and_an_unknown_username_get_the_same_answer()
    {
        var (_, _, username) = await NewPlayerWithAccount();
        var (s1, b1, _) = await Call(HttpMethod.Post, "/auth/login", NewKey(), new { username, password = "wrong password" });
        var (s2, b2, _) = await Call(HttpMethod.Post, "/auth/login", NewKey(), new { username = "nobody_" + Guid.NewGuid().ToString("N")[..8], password = "wrong password" });
        Assert.Equal(HttpStatusCode.Unauthorized, s1);
        Assert.Equal(HttpStatusCode.Unauthorized, s2);
        Assert.Equal("invalid_credentials", Code(b1));
        Assert.Equal(b1.ToString(), b2.ToString());
    }

    [FactIfDb]
    public async Task Five_wrong_passwords_stop_the_tries_for_that_username_for_a_while()
    {
        var (_, _, username) = await NewPlayerWithAccount();
        for (var i = 0; i < 5; i++)
            Assert.Equal(HttpStatusCode.Unauthorized, (await Call(HttpMethod.Post, "/auth/login", NewKey(), new { username, password = "wrong password " + i })).Status);
        var (status, body, response) = await Call(HttpMethod.Post, "/auth/login", NewKey(), new { username, password = Password });   // even the right one waits
        Assert.Equal((HttpStatusCode)429, status);
        Assert.Equal("rate_limited", Code(body));
        Assert.InRange(body.GetProperty("retryAfterSeconds").GetInt32(), 1, 600);
        Assert.True(response.Headers.Contains("Retry-After"));
    }

    [FactIfDb]
    public async Task A_fresh_profile_of_this_computer_is_replaced_without_asking_if_it_has_no_progress()
    {
        var (_, me, username) = await NewPlayerWithAccount();
        var (freshKey, fresh) = await NewPlayer();
        var (status, body, _) = await Call(HttpMethod.Post, "/auth/login", freshKey, new { username, password = Password });
        Assert.Equal(HttpStatusCode.OK, status);
        Assert.Equal(me.GetProperty("id").GetString(), body.GetProperty("id").GetString());
        Assert.Equal(0, await Scalar<int>("SELECT count(*)::int FROM players WHERE id = @id", ("id", Guid.Parse(fresh.GetProperty("id").GetString()!))));
    }

    [FactIfDb]
    public async Task A_profile_of_this_computer_with_progress_is_replaced_only_when_the_player_agrees()
    {
        var (_, me, username) = await NewPlayerWithAccount();
        var (localKey, local) = await NewPlayer();
        var localId = Guid.Parse(local.GetProperty("id").GetString()!);
        await Run("UPDATE players SET xp = 50, coins = 20 WHERE id = @id", ("id", localId));

        var (s1, b1, _) = await Call(HttpMethod.Post, "/auth/login", localKey, new { username, password = Password });
        Assert.Equal(HttpStatusCode.Conflict, s1);
        Assert.Equal("local_progress_exists", Code(b1));
        Assert.Equal(1, await Scalar<int>("SELECT count(*)::int FROM players WHERE id = @id", ("id", localId)));   // nothing was deleted

        var (s2, b2, _) = await Call(HttpMethod.Post, "/auth/login", localKey, new { username, password = Password, replaceLocal = true });
        Assert.Equal(HttpStatusCode.OK, s2);
        Assert.Equal(me.GetProperty("id").GetString(), b2.GetProperty("id").GetString());
        Assert.Equal(0, await Scalar<int>("SELECT count(*)::int FROM players WHERE id = @id", ("id", localId)));
    }

    [FactIfDb]
    public async Task A_profile_keeps_at_most_5_keys_and_the_one_used_longest_ago_goes()
    {
        var (key1, me, username) = await NewPlayerWithAccount();
        var id = Guid.Parse(me.GetProperty("id").GetString()!);
        var keys = new List<string> { key1 };
        for (var i = 0; i < 5; i++)
        {
            var k = NewKey();
            Assert.Equal(HttpStatusCode.OK, (await Call(HttpMethod.Post, "/auth/login", k, new { username, password = Password })).Status);
            keys.Add(k);
        }
        Assert.Equal(5, await Scalar<int>("SELECT count(*)::int FROM player_keys WHERE player_id = @id", ("id", id)));
        Assert.Equal(HttpStatusCode.Unauthorized, (await Call(HttpMethod.Get, "/me", keys[0])).Status);   // the oldest computer must log in again
        Assert.Equal(HttpStatusCode.OK, (await Call(HttpMethod.Get, "/me", keys[5])).Status);
    }

    [FactIfDb]
    public async Task Logging_out_removes_only_this_computer_and_a_profile_without_an_account_cannot_log_out()
    {
        var (key1, _, username) = await NewPlayerWithAccount();
        var key2 = NewKey();
        await Call(HttpMethod.Post, "/auth/login", key2, new { username, password = Password });

        Assert.Equal(HttpStatusCode.NoContent, (await Call(HttpMethod.Post, "/auth/logout", key2)).Status);
        Assert.Equal(HttpStatusCode.Unauthorized, (await Call(HttpMethod.Get, "/me", key2)).Status);
        Assert.Equal(HttpStatusCode.OK, (await Call(HttpMethod.Get, "/me", key1)).Status);

        var (noAccountKey, _) = await NewPlayer();
        var (status, body, _) = await Call(HttpMethod.Post, "/auth/logout", noAccountKey);
        Assert.Equal(HttpStatusCode.Conflict, status);
        Assert.Equal("no_account", Code(body));
        Assert.Equal(HttpStatusCode.OK, (await Call(HttpMethod.Get, "/me", noAccountKey)).Status);   // the profile was not lost
    }

    [FactIfDb]
    public async Task Changing_the_password_removes_the_keys_of_the_other_computers()
    {
        var (key1, _, username) = await NewPlayerWithAccount();
        var key2 = NewKey();
        await Call(HttpMethod.Post, "/auth/login", key2, new { username, password = Password });

        Assert.Equal(HttpStatusCode.Unauthorized, (await Call(HttpMethod.Put, "/me/password", key1, new { currentPassword = "wrong one", newPassword = "another long password" })).Status);
        Assert.Equal(HttpStatusCode.UnprocessableEntity, (await Call(HttpMethod.Put, "/me/password", key1, new { currentPassword = Password, newPassword = "12345678" })).Status);
        Assert.Equal(HttpStatusCode.NoContent, (await Call(HttpMethod.Put, "/me/password", key1, new { currentPassword = Password, newPassword = "another long password" })).Status);

        Assert.Equal(HttpStatusCode.OK, (await Call(HttpMethod.Get, "/me", key1)).Status);
        Assert.Equal(HttpStatusCode.Unauthorized, (await Call(HttpMethod.Get, "/me", key2)).Status);
        Assert.Equal(HttpStatusCode.Unauthorized, (await Call(HttpMethod.Post, "/auth/login", NewKey(), new { username, password = Password })).Status);
        Assert.Equal(HttpStatusCode.OK, (await Call(HttpMethod.Post, "/auth/login", NewKey(), new { username, password = "another long password" })).Status);
    }

    // ---- deleting ------------------------------------------------------------------------------------------------------------------

    [FactIfDb]
    public async Task Delete_my_data_removes_the_player_and_its_keys()
    {
        var (key, me) = await NewPlayer();
        var id = Guid.Parse(me.GetProperty("id").GetString()!);
        Assert.Equal(HttpStatusCode.NoContent, (await Call(HttpMethod.Delete, "/me", key)).Status);
        Assert.Equal(HttpStatusCode.Unauthorized, (await Call(HttpMethod.Get, "/me", key)).Status);
        Assert.Equal(0, await Scalar<int>("SELECT (SELECT count(*) FROM players WHERE id = @id)::int + (SELECT count(*) FROM player_keys WHERE player_id = @id)::int", ("id", id)));
    }

    [FactIfDb]
    public async Task A_profile_with_an_account_needs_the_password_to_delete()
    {
        var (key, me, _) = await NewPlayerWithAccount();
        Assert.Equal(HttpStatusCode.Unauthorized, (await Call(HttpMethod.Delete, "/me", key)).Status);
        Assert.Equal(HttpStatusCode.Unauthorized, (await Call(HttpMethod.Delete, "/me", key, new { password = "wrong one" })).Status);
        Assert.Equal(HttpStatusCode.OK, (await Call(HttpMethod.Get, "/me", key)).Status);   // still there
        Assert.Equal(HttpStatusCode.NoContent, (await Call(HttpMethod.Delete, "/me", key, new { password = Password })).Status);
        Assert.Equal(0, await Scalar<int>("SELECT count(*)::int FROM players WHERE id = @id", ("id", Guid.Parse(me.GetProperty("id").GetString()!))));
    }

    // ---- teachers and the administrator ---------------------------------------------------------------------------------------------

    [FactIfDb]
    public async Task A_teacher_code_makes_a_teacher_once()
    {
        var code = "TEACH" + Guid.NewGuid().ToString("N")[..6].ToUpperInvariant();
        await Run("INSERT INTO teacher_codes (code, expires_at) VALUES (@c, now() + interval '14 days')", ("c", code));
        var (key1, _) = await NewPlayer();
        var (status, body, _) = await Call(HttpMethod.Post, "/me/teacher", key1, new { code = code.ToLowerInvariant() });   // any case
        Assert.Equal(HttpStatusCode.OK, status);
        Assert.Equal("teacher", body.GetProperty("role").GetString());

        var (key2, _) = await NewPlayer();
        var (s2, b2, _) = await Call(HttpMethod.Post, "/me/teacher", key2, new { code });   // used already
        Assert.Equal(HttpStatusCode.UnprocessableEntity, s2);
        Assert.Equal("teacher_code_invalid", Code(b2));
    }

    [FactIfDb]
    public async Task An_ended_or_unknown_or_badly_written_teacher_code_is_refused()
    {
        var ended = "ENDED" + Guid.NewGuid().ToString("N")[..6].ToUpperInvariant();
        await Run("INSERT INTO teacher_codes (code, created_at, expires_at) VALUES (@c, now() - interval '20 days', now() - interval '6 days')", ("c", ended));
        var (key, _) = await NewPlayer();
        foreach (var code in new[] { ended, "NOSUCHCODE1", "bad code!", "" })
        {
            var (status, body, _) = await Call(HttpMethod.Post, "/me/teacher", key, new { code });
            Assert.Equal(HttpStatusCode.UnprocessableEntity, status);
            Assert.Equal("teacher_code_invalid", Code(body));
        }
    }

    [FactIfDb]
    public async Task An_administrator_sets_a_temporary_password_and_the_player_can_log_in_with_it()
    {
        var (adminKey, admin) = await NewPlayer();
        await Run("UPDATE players SET role = 'admin' WHERE id = @id", ("id", Guid.Parse(admin.GetProperty("id").GetString()!)));
        var (playerKey, player, username) = await NewPlayerWithAccount();
        var friendCode = player.GetProperty("friendCode").GetString()!;

        var (forbidden, fb, _) = await Call(HttpMethod.Post, $"/admin/players/{friendCode}/reset-password", playerKey);   // a player is not an administrator
        Assert.Equal(HttpStatusCode.Forbidden, forbidden);
        Assert.Equal("forbidden", Code(fb));

        var (status, body, _) = await Call(HttpMethod.Post, $"/admin/players/{friendCode}/reset-password", adminKey);
        Assert.Equal(HttpStatusCode.OK, status);
        var temporary = body.GetProperty("temporaryPassword").GetString()!;
        Assert.Equal(12, temporary.Length);

        Assert.Equal(HttpStatusCode.Unauthorized, (await Call(HttpMethod.Post, "/auth/login", NewKey(), new { username, password = Password })).Status);   // the old password is gone
        Assert.Equal(HttpStatusCode.OK, (await Call(HttpMethod.Post, "/auth/login", NewKey(), new { username, password = temporary })).Status);
    }

    [FactIfDb]
    public async Task A_reset_needs_an_existing_player_with_an_account()
    {
        var (adminKey, admin) = await NewPlayer();
        await Run("UPDATE players SET role = 'admin' WHERE id = @id", ("id", Guid.Parse(admin.GetProperty("id").GetString()!)));
        var (_, noAccount) = await NewPlayer();

        var (s1, b1, _) = await Call(HttpMethod.Post, $"/admin/players/{noAccount.GetProperty("friendCode").GetString()}/reset-password", adminKey);
        Assert.Equal(HttpStatusCode.Conflict, s1);
        Assert.Equal("no_account", Code(b1));
        Assert.Equal(HttpStatusCode.NotFound, (await Call(HttpMethod.Post, "/admin/players/ZZZZZZZZ/reset-password", adminKey)).Status);
        Assert.Equal(HttpStatusCode.NotFound, (await Call(HttpMethod.Post, "/admin/players/bad/reset-password", adminKey)).Status);
    }
}

/// <summary>The limits of section 15.1, with small numbers. Each test uses its own server, so the counters start at zero.</summary>
[Collection("database")]
public sealed class RateLimitTests
{
    private static string NewKey() => Convert.ToBase64String(RandomNumberGenerator.GetBytes(32)).TrimEnd('=').Replace('+', '-').Replace('/', '_');

    private static WebApplicationFactory<Program> Server(params (string Key, string Value)[] limits) => new WebApplicationFactory<Program>().WithWebHostBuilder(b =>
    {
        b.UseEnvironment("Testing");
        b.UseSetting("ConnectionStrings:Default", PlayerFixture.Connection!);
        b.UseSetting("Database:MigrateOnStart", "false");   // the database was built by the other tests of the collection
        foreach (var (k, v) in limits) b.UseSetting("RateLimits:" + k, v);
    });

    private static async Task EnsureDatabase()
    {
        // this class may be the first of the collection: build the database with a server that has no limits in the way
        await using var data = NpgsqlDataSource.Create(ConnectionStrings.ToNpgsql(PlayerFixture.Connection!));
        await using var cmd = data.CreateCommand("SELECT to_regclass('public.players') IS NOT NULL");
        if ((bool)(await cmd.ExecuteScalarAsync())!) return;
        await new MigrationRunner(data, Microsoft.Extensions.Logging.Abstractions.NullLogger<MigrationRunner>.Instance).RunAsync(Path.Combine(AppContext.BaseDirectory, "migrations"));
    }

    private static async Task<HttpResponseMessage> Post(HttpClient http, string path, string? key, object body)
    {
        var request = new HttpRequestMessage(HttpMethod.Post, "/api/v1" + path) { Content = JsonContent.Create(body) };
        request.Headers.TryAddWithoutValidation("X-Client-Version", "2.0.0");
        if (key is not null) request.Headers.TryAddWithoutValidation("Authorization", "Bearer " + key);
        return await http.SendAsync(request);
    }

    [FactIfDb]
    public async Task Only_a_few_profiles_can_be_made_in_an_hour_from_one_address()
    {
        await EnsureDatabase();
        using var server = Server(("ProfileCreatePerHour", "2"));
        var http = server.CreateClient();
        Assert.Equal(HttpStatusCode.Created, (await Post(http, "/me", NewKey(), new { name = "Limit_a1" })).StatusCode);
        Assert.Equal(HttpStatusCode.Created, (await Post(http, "/me", NewKey(), new { name = "Limit_a2" })).StatusCode);
        var third = await Post(http, "/me", NewKey(), new { name = "Limit_a3" });
        Assert.Equal((HttpStatusCode)429, third.StatusCode);
        Assert.True(third.Headers.Contains("Retry-After"));
        var body = await third.Content.ReadFromJsonAsync<JsonElement>();
        Assert.Equal("rate_limited", body.GetProperty("code").GetString());
        Assert.True(body.GetProperty("retryAfterSeconds").GetInt32() > 0);
    }

    [FactIfDb]
    public async Task Logins_are_limited_for_each_address()
    {
        await EnsureDatabase();
        using var server = Server(("LoginPerMinute", "2"));
        var http = server.CreateClient();
        Assert.Equal(HttpStatusCode.Unauthorized, (await Post(http, "/auth/login", NewKey(), new { username = "nobody_x", password = "wrong password" })).StatusCode);
        Assert.Equal(HttpStatusCode.Unauthorized, (await Post(http, "/auth/login", NewKey(), new { username = "nobody_x", password = "wrong password" })).StatusCode);
        Assert.Equal((HttpStatusCode)429, (await Post(http, "/auth/login", NewKey(), new { username = "nobody_x", password = "wrong password" })).StatusCode);
    }

    [FactIfDb]
    public async Task Calls_with_keys_that_the_server_does_not_know_are_limited_for_each_address()
    {
        await EnsureDatabase();
        using var server = Server(("UnknownKeyPerMinute", "3"));
        var http = server.CreateClient();
        for (var i = 0; i < 3; i++)
        {
            var request = new HttpRequestMessage(HttpMethod.Get, "/api/v1/me");
            request.Headers.TryAddWithoutValidation("Authorization", "Bearer " + NewKey());
            request.Headers.TryAddWithoutValidation("X-Client-Version", "2.0.0");
            Assert.Equal(HttpStatusCode.Unauthorized, (await http.SendAsync(request)).StatusCode);
        }
        var fourth = new HttpRequestMessage(HttpMethod.Get, "/api/v1/me");
        fourth.Headers.TryAddWithoutValidation("Authorization", "Bearer " + NewKey());
        fourth.Headers.TryAddWithoutValidation("X-Client-Version", "2.0.0");
        Assert.Equal((HttpStatusCode)429, (await http.SendAsync(fourth)).StatusCode);
    }

    [FactIfDb]
    public async Task Calls_without_a_key_are_limited_for_each_address_and_a_key_has_its_own_count()
    {
        await EnsureDatabase();
        using var server = Server(("AnonymousPerMinute", "3"), ("PlayerPerMinute", "5"));
        var http = server.CreateClient();
        for (var i = 0; i < 3; i++) Assert.Equal(HttpStatusCode.OK, (await http.GetAsync("/api/v1/health")).StatusCode);
        Assert.Equal((HttpStatusCode)429, (await http.GetAsync("/api/v1/health")).StatusCode);

        // a call with a key is counted for that key, so the address that is full does not stop it
        var key = NewKey();
        var created = await Post(http, "/me", key, new { name = "Limit_b1" });
        Assert.Equal(HttpStatusCode.Created, created.StatusCode);
    }
}
