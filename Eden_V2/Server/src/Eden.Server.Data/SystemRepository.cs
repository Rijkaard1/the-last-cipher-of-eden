using Npgsql;

namespace Eden.Server.Data;

public sealed record ContentInfo(int ContentVersion, IReadOnlyList<string> ReleasedLanguages);

/// <summary>The small reads that the System calls need (health and status).</summary>
public sealed class SystemRepository(NpgsqlDataSource dataSource)
{
    /// <summary>True when the database answers a trivial query.</summary>
    public async Task<bool> PingAsync(CancellationToken ct = default)
    {
        await using var cmd = dataSource.CreateCommand("SELECT 1");
        return (int)(await cmd.ExecuteScalarAsync(ct))! == 1;
    }

    public async Task<ContentInfo> GetContentInfoAsync(CancellationToken ct = default)
    {
        await using var cmd = dataSource.CreateCommand(
            "SELECT coalesce((SELECT max(version) FROM content_versions), 0), " +
            "       coalesce((SELECT array_agg(code ORDER BY id) FROM languages WHERE is_released), ARRAY[]::text[])");
        await using var reader = await cmd.ExecuteReaderAsync(ct);
        await reader.ReadAsync(ct);
        return new ContentInfo(reader.GetInt32(0), reader.GetFieldValue<string[]>(1));
    }
}
