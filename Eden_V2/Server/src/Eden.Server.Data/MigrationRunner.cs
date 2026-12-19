using Microsoft.Extensions.Logging;
using Npgsql;

namespace Eden.Server.Data;

/// <summary>
/// Applies the numbered scripts that the database does not have yet. A database lock (pg_advisory_lock) keeps two copies of the
/// server from running them at the same moment. Every script runs in its own transaction: it is applied completely or not at all.
/// </summary>
public sealed class MigrationRunner(NpgsqlDataSource dataSource, ILogger<MigrationRunner> log)
{
    private const long LockKey = 727_001;   // any number, the same in every copy of the server

    public async Task<IReadOnlyList<string>> RunAsync(string folder, CancellationToken ct = default)
    {
        await using var conn = await dataSource.OpenConnectionAsync(ct);
        await Exec(conn, $"SELECT pg_advisory_lock({LockKey})", ct);
        try
        {
            var hasMigrations = await ScalarBool(conn, "SELECT to_regclass('public.schema_migrations') IS NOT NULL", ct);
            var hasPlayers = await ScalarBool(conn, "SELECT to_regclass('public.players') IS NOT NULL", ct);
            var applied = new HashSet<string>(StringComparer.Ordinal);
            if (hasMigrations)
            {
                await using var cmd = new NpgsqlCommand("SELECT version FROM schema_migrations", conn);
                await using var reader = await cmd.ExecuteReaderAsync(ct);
                while (await reader.ReadAsync(ct)) applied.Add(reader.GetString(0));
            }

            var plan = MigrationPlanner.Plan(hasMigrations, hasPlayers, applied, MigrationPlanner.Discover(folder));
            var done = new List<string>();
            foreach (var script in plan)
            {
                var path = Path.Combine(folder, script.FileName);
                if (!File.Exists(path)) throw new FileNotFoundException($"The script {script.FileName} is not shipped with the server.", path);
                log.LogInformation("Applying database script {Version}", script.Version);
                var sql = await File.ReadAllTextAsync(path, ct);
                await using var tx = await conn.BeginTransactionAsync(ct);
                await using (var cmd = new NpgsqlCommand(sql, conn, tx)) await cmd.ExecuteNonQueryAsync(ct);
                // migration 002 creates schema_migrations and records itself and both 001 scripts; every later script is recorded here
                if (!script.Version.StartsWith("001_", StringComparison.Ordinal) && script.Version != "002_server_support")
                {
                    await using var rec = new NpgsqlCommand("INSERT INTO schema_migrations (version) VALUES ($1) ON CONFLICT DO NOTHING", conn, tx);
                    rec.Parameters.AddWithValue(script.Version);
                    await rec.ExecuteNonQueryAsync(ct);
                }
                await tx.CommitAsync(ct);
                done.Add(script.Version);
            }
            if (done.Count == 0) log.LogInformation("The database is up to date");
            return done;
        }
        finally
        {
            await Exec(conn, $"SELECT pg_advisory_unlock({LockKey})", CancellationToken.None);
        }
    }

    private static async Task Exec(NpgsqlConnection conn, string sql, CancellationToken ct)
    {
        await using var cmd = new NpgsqlCommand(sql, conn);
        await cmd.ExecuteNonQueryAsync(ct);
    }

    private static async Task<bool> ScalarBool(NpgsqlConnection conn, string sql, CancellationToken ct)
    {
        await using var cmd = new NpgsqlCommand(sql, conn);
        return (bool)(await cmd.ExecuteScalarAsync(ct))!;
    }
}
