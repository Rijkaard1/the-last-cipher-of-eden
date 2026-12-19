using System.Net;
using System.Net.Http.Json;
using System.Text.Json;
using Eden.Server.Data;
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.Extensions.Logging.Abstractions;
using Npgsql;

namespace Eden.Server.Tests;

/// <summary>
/// PGlite serves one connection at a time and sometimes closes a socket while the next one is opening (this never happens with a real PostgreSQL and a pool).
/// The set-up steps of the tests are written so that they can be repeated, so they are tried again.
/// </summary>
public static class TestRetry
{
    public static async Task Async(Func<Task> action, int attempts = 4)
    {
        for (var attempt = 1; ; attempt++)
        {
            try { await action(); return; }
            catch (Exception e) when (attempt < attempts && e is ObjectDisposedException or Npgsql.NpgsqlException or IOException or InvalidOperationException)
            {
                await Task.Delay(300 * attempt);
            }
        }
    }
}

/// <summary>
/// A test that needs the real PostgreSQL protocol: COPY streams, and calls that overlap. PGlite cannot do these. It runs when EDEN_TEST_DB holds a connection string AND
/// EDEN_TEST_DB_REAL is true (a PostgreSQL server, not PGlite).
/// </summary>
public sealed class FactIfRealPostgresAttribute : FactAttribute
{
    public FactIfRealPostgresAttribute()
    {
        if (string.IsNullOrWhiteSpace(Environment.GetEnvironmentVariable("EDEN_TEST_DB")))
            Skip = "Set EDEN_TEST_DB to run the database tests.";
        else if (!string.Equals(Environment.GetEnvironmentVariable("EDEN_TEST_DB_REAL"), "true", StringComparison.OrdinalIgnoreCase))
            Skip = "This test needs a real PostgreSQL (PGlite cannot stream COPY): set EDEN_TEST_DB_REAL=true with a PostgreSQL in EDEN_TEST_DB.";
    }
}

/// <summary>A test that needs a database. It runs when the variable EDEN_TEST_DB holds a connection string, and is skipped otherwise.</summary>
public sealed class FactIfDbAttribute : FactAttribute
{
    public FactIfDbAttribute()
    {
        if (string.IsNullOrWhiteSpace(Environment.GetEnvironmentVariable("EDEN_TEST_DB")))
            Skip = "Set EDEN_TEST_DB (see Server/tests/pgtest/start.js) to run the database tests.";
    }
}

/// <summary>
/// The server against a real database (PGlite as a server, or any empty PostgreSQL). The database is emptied first.
/// All tests are in one class, so they run one after the other (PGlite serves one connection at a time).
/// </summary>
[Collection("database")]
public sealed class DatabaseIntegrationTests : IAsyncLifetime
{
    private static readonly string? Connection = Environment.GetEnvironmentVariable("EDEN_TEST_DB");
    private NpgsqlDataSource? _data;

    public async Task InitializeAsync() => await InitializeCore();
    public async Task DisposeAsync() { if (_data is not null) await _data.DisposeAsync(); }

    private async Task InitializeCore()
    {
        if (Connection is null) return;
        _data = NpgsqlDataSource.Create(ConnectionStrings.ToNpgsql(Connection));
        await using var cmd = _data.CreateCommand("DROP SCHEMA public CASCADE; CREATE SCHEMA public;");
        await cmd.ExecuteNonQueryAsync();
    }

    private static string MigrationFolder => Path.Combine(AppContext.BaseDirectory, "migrations");

    [FactIfDb]
    public async Task The_runner_builds_an_empty_database_and_a_second_run_does_nothing()
    {
        var runner = new MigrationRunner(_data!, NullLogger<MigrationRunner>.Instance);
        var first = await runner.RunAsync(MigrationFolder);
        Assert.Equal(["001_schema_postgres", "001_seed_postgres", "002_server_support", "003_content_support", "004_social_support", "005_question_tags", "006_scorpion_programs"], first);

        await using (var cmd = _data!.CreateCommand("SELECT version FROM schema_migrations ORDER BY version"))
        await using (var reader = await cmd.ExecuteReaderAsync())
        {
            var versions = new List<string>();
            while (await reader.ReadAsync()) versions.Add(reader.GetString(0));
            Assert.Equal(["001_schema_postgres", "001_seed_postgres", "002_server_support", "003_content_support", "004_social_support", "005_question_tags", "006_scorpion_programs"], versions);
        }

        Assert.Empty(await runner.RunAsync(MigrationFolder));

        await using var count = _data.CreateCommand("SELECT (SELECT count(*) FROM information_schema.tables WHERE table_schema = 'public' AND table_type = 'BASE TABLE')::int, (SELECT count(*) FROM languages)::int");
        await using var r = await count.ExecuteReaderAsync();
        await r.ReadAsync();
        Assert.Equal(28 + 1, r.GetInt32(0));   // 28 tables of the schema and schema_migrations
        Assert.Equal(9, r.GetInt32(1));        // the fixed data is there
    }

    [FactIfDb]
    public async Task The_server_applies_the_scripts_itself_and_answers_health_db_and_status()
    {
        await using (var cmd = _data!.CreateCommand("DROP SCHEMA public CASCADE; CREATE SCHEMA public;")) await cmd.ExecuteNonQueryAsync();

        await using var factory = new WebApplicationFactory<Program>().WithWebHostBuilder(b =>
        {
            b.UseEnvironment("Testing");
            b.UseSetting("ConnectionStrings:Default", Connection!);
            b.UseSetting("Content:ImportOnStart", "false");
        });
        var client = factory.CreateClient();   // starting the server runs the migrations

        var health = await client.GetAsync("/api/v1/health/db");
        Assert.Equal(HttpStatusCode.OK, health.StatusCode);

        var response = await client.GetAsync("/api/v1/status");
        Assert.Equal(HttpStatusCode.OK, response.StatusCode);
        var body = await response.Content.ReadFromJsonAsync<JsonElement>();
        Assert.Equal(1, body.GetProperty("contentVersion").GetInt32());
        Assert.Equal("2.0.0", body.GetProperty("minClientVersion").GetString());
        Assert.EndsWith("+07:00", body.GetProperty("serverTime").GetString());
        Assert.Equal(DateOnly.FromDateTime(DateTime.UtcNow.AddHours(7)).ToString("yyyy-MM-dd"), body.GetProperty("dailyDate").GetString());
        Assert.Equal(JsonValueKind.Array, body.GetProperty("releasedLanguages").ValueKind);
    }
}

