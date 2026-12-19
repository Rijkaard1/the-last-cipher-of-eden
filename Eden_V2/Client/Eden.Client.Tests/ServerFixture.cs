using System.Net;
using Eden.Client;
using Eden.Client.Storage;
using Eden.Server.Data;
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Mvc.Testing;
using Npgsql;

namespace Eden.Client.Tests;

/// <summary>A test that needs the real server and a PostgreSQL (the variable EDEN_TEST_DB). It is skipped without one.</summary>
public sealed class FactIfServerAttribute : FactAttribute
{
    public FactIfServerAttribute()
    {
        if (string.IsNullOrWhiteSpace(Environment.GetEnvironmentVariable("EDEN_TEST_DB")))
            Skip = "Set EDEN_TEST_DB to a PostgreSQL (see Server/tests/pgtest/start.js) to run the tests against the real server.";
    }
}

/// <summary>
/// The real server (the same program that Render runs), started in this process on an empty database, with the shipped questions imported and every mode open.
/// The client talks to it through the in-memory handler, so there is no network and no port.
/// </summary>
public sealed class ServerFixture : IAsyncLifetime
{
    public static readonly string? Connection = Environment.GetEnvironmentVariable("EDEN_TEST_DB");
    public WebApplicationFactory<Program>? Factory { get; private set; }
    public NpgsqlDataSource? Data { get; private set; }

    /// <summary>When true, every call fails as if the network were gone.</summary>
    public bool NetworkDown { get; set; }
    /// <summary>Fails the next call that goes to this path (once), as a server that dies in the middle of a sync.</summary>
    public string? FailOnce { get; set; }
    /// <summary>The next call that goes to this path reaches the server and is done there, but the answer is lost on the way back.</summary>
    public string? LoseAnswerOnce { get; set; }

    public async Task InitializeAsync()
    {
        if (Connection is null) return;
        Data = NpgsqlDataSource.Create(ConnectionStrings.ToNpgsql(Connection));
        await using (var cmd = Data.CreateCommand("DROP SCHEMA public CASCADE; CREATE SCHEMA public;")) await cmd.ExecuteNonQueryAsync();
        Factory = new WebApplicationFactory<Program>().WithWebHostBuilder(b =>
        {
            b.UseEnvironment("Testing");
            b.UseSetting("ConnectionStrings:Default", Connection);
            b.UseSetting("Game:UnlockAll", "true");
            foreach (var limit in new[] { "ProfileCreatePerHour", "AccountPerHour", "LoginPerMinute", "UnknownKeyPerMinute", "PlayerPerMinute", "AnonymousPerMinute", "RunsPerMinute" })
                b.UseSetting("RateLimits:" + limit, "100000");
        });
        Factory.CreateClient();   // starts the server: it builds the database and imports the questions
    }

    public async Task DisposeAsync()
    {
        Factory?.Dispose();
        if (Data is not null) await Data.DisposeAsync();
    }

    /// <summary>Goes to the server, unless the test has switched the network off.</summary>
    private sealed class Switch(ServerFixture fixture, HttpMessageHandler inner) : DelegatingHandler(inner)
    {
        protected override Task<HttpResponseMessage> SendAsync(HttpRequestMessage request, CancellationToken cancellationToken)
        {
            if (fixture.NetworkDown) throw new HttpRequestException("The network is down.");
            if (fixture.FailOnce is { } path && request.RequestUri!.AbsolutePath.EndsWith(path, StringComparison.Ordinal))
            {
                fixture.FailOnce = null;
                throw new HttpRequestException("The connection was lost.");
            }
            if (fixture.LoseAnswerOnce is { } lost && request.RequestUri!.AbsolutePath.EndsWith(lost, StringComparison.Ordinal))
            {
                fixture.LoseAnswerOnce = null;
                return LoseAnswer(request, cancellationToken);
            }
            return base.SendAsync(request, cancellationToken);
        }

        private async Task<HttpResponseMessage> LoseAnswer(HttpRequestMessage request, CancellationToken cancellationToken)
        {
            await base.SendAsync(request, cancellationToken);
            throw new HttpRequestException("The answer was lost.");
        }
    }

    /// <summary>A game on a computer of its own: its own database (in memory) and its own key.</summary>
    public EdenClient NewGame(string? name = null, Func<DateTimeOffset>? clock = null, string version = "2.0.0", IClientStore? store = null) =>
        EdenClient.Open(new EdenClientOptions
        {
            BaseUrl = "http://localhost/api/v1", Handler = new Switch(this, Factory!.Server.CreateHandler()), InitialName = name, Clock = clock, ClientVersion = version,
            WakeTimeout = TimeSpan.FromSeconds(10), RequestTimeout = TimeSpan.FromSeconds(30),
        }, store ?? new SqliteClientStore(":memory:"));

    public async Task Run(string sql, params (string Name, object Value)[] args)
    {
        await using var cmd = Data!.CreateCommand(sql);
        foreach (var (n, v) in args) cmd.Parameters.AddWithValue(n, v);
        await cmd.ExecuteNonQueryAsync();
    }

    public async Task<T> Scalar<T>(string sql, params (string Name, object Value)[] args)
    {
        await using var cmd = Data!.CreateCommand(sql);
        foreach (var (n, v) in args) cmd.Parameters.AddWithValue(n, v);
        return (T)(await cmd.ExecuteScalarAsync())!;
    }
}

[CollectionDefinition("server")]
public sealed class ServerCollection : ICollectionFixture<ServerFixture> { }
