using Eden.Server.Domain;
using Npgsql;

namespace Eden.Server.Api.Infrastructure;

/// <summary>Holds the connection pool, if a database address was given. The server starts without one so that /health always answers.</summary>
public sealed class DatabaseGate(NpgsqlDataSource? dataSource) : IDisposable
{
    public NpgsqlDataSource? DataSource { get; } = dataSource;

    public NpgsqlDataSource Require() =>
        DataSource ?? throw ApiException.Unavailable("No database address is set (ConnectionStrings__Default).");

    public void Dispose() => DataSource?.Dispose();
}
