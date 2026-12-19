using System.IO.Compression;
using System.Text;
using System.Text.Json;
using Dapper;
using Npgsql;

namespace Eden.Server.Data;

/// <summary>What a backup file says about itself (the file <c>manifest.json</c> inside the zip).</summary>
public sealed class BackupManifest
{
    public string Format { get; set; } = DatabaseBackup.FormatName;
    public DateTimeOffset CreatedAt { get; set; }
    /// <summary>The numbered scripts that had been applied to the database (table schema_migrations).</summary>
    public List<string> Migrations { get; set; } = new();
    /// <summary>For each table, in the order in which it can be loaded (a table after the tables that it refers to).</summary>
    public List<BackupTable> Tables { get; set; } = new();
}

public sealed class BackupTable
{
    public string Name { get; set; } = "";
    public List<string> Columns { get; set; } = new();
    public long Rows { get; set; }
}

/// <summary>
/// A copy of the whole database without <c>pg_dump</c> (the tool is not on the computers of the team, and Render's free database has no backup of its own).
/// Every table is written as a CSV file inside one zip, read in ONE snapshot, so the copy is consistent while the game is played. A restore empties the tables of the
/// target and loads the files. The file holds names, hashes of keys and hashes of passwords: keep it private, and never put it in git.
/// </summary>
public static class DatabaseBackup
{
    public const string FormatName = "eden-backup-1";
    private const string ManifestEntry = "manifest.json";
    private static readonly JsonSerializerOptions Json = new() { WriteIndented = true };

    private static string Quote(string identifier) => "\"" + identifier.Replace("\"", "\"\"") + "\"";

    private sealed record Link(string Tbl, string Refers);

    /// <summary>The tables of the public schema (not <c>schema_migrations</c>) in an order that puts a table after the tables that it refers to.</summary>
    internal static async Task<List<string>> TablesInLoadOrderAsync(NpgsqlConnection conn, NpgsqlTransaction? tx)
    {
        var tables = (await conn.QueryAsync<string>("SELECT tablename FROM pg_tables WHERE schemaname = 'public' AND tablename <> 'schema_migrations' ORDER BY tablename", transaction: tx)).ToList();
        var links = (await conn.QueryAsync<Link>("""
            SELECT c.conrelid::regclass::text AS tbl, c.confrelid::regclass::text AS refers
            FROM pg_constraint c JOIN pg_namespace n ON n.oid = c.connamespace
            WHERE c.contype = 'f' AND n.nspname = 'public' AND c.conrelid <> c.confrelid
            """, transaction: tx)).Where(l => tables.Contains(l.Tbl) && tables.Contains(l.Refers)).ToList();

        var ordered = new List<string>();
        var remaining = new List<string>(tables);
        while (remaining.Count > 0)
        {
            var ready = remaining.Where(t => links.Where(l => l.Tbl == t).All(l => ordered.Contains(l.Refers))).ToList();
            if (ready.Count == 0) throw new InvalidOperationException("The tables refer to each other in a circle: " + string.Join(", ", remaining));
            ordered.AddRange(ready);
            remaining.RemoveAll(ready.Contains);
        }
        return ordered;
    }

    public static async Task<BackupManifest> BackupAsync(NpgsqlDataSource dataSource, Stream zipOut)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        // one snapshot for the whole copy: what is written in the meantime is not in it, and nothing in it is half written
        await using var tx = await conn.BeginTransactionAsync(System.Data.IsolationLevel.RepeatableRead);
        await conn.ExecuteAsync("SET TRANSACTION READ ONLY", transaction: tx);

        var manifest = new BackupManifest { CreatedAt = DateTimeOffset.UtcNow };
        manifest.Migrations = (await conn.QueryAsync<string>("SELECT version FROM schema_migrations ORDER BY version", transaction: tx)).ToList();
        using var zip = new ZipArchive(zipOut, ZipArchiveMode.Create, leaveOpen: true);

        foreach (var table in await TablesInLoadOrderAsync(conn, tx))
        {
            var columns = (await conn.QueryAsync<string>(
                "SELECT column_name FROM information_schema.columns WHERE table_schema = 'public' AND table_name = @table ORDER BY ordinal_position", new { table }, tx)).ToList();
            var rows = await conn.ExecuteScalarAsync<long>($"SELECT count(*) FROM {Quote(table)}", transaction: tx);
            var entry = zip.CreateEntry(table + ".csv", CompressionLevel.Optimal);
            await using (var writer = new StreamWriter(entry.Open(), new UTF8Encoding(false)))
            using (var reader = await conn.BeginTextExportAsync($"COPY (SELECT {string.Join(", ", columns.Select(Quote))} FROM {Quote(table)}) TO STDOUT (FORMAT csv, HEADER true)"))
            {
                var buffer = new char[64 * 1024];
                int read;
                while ((read = await reader.ReadAsync(buffer, 0, buffer.Length)) > 0) await writer.WriteAsync(buffer, 0, read);
            }
            manifest.Tables.Add(new BackupTable { Name = table, Columns = columns, Rows = rows });
        }
        await tx.CommitAsync();

        var manifestEntry = zip.CreateEntry(ManifestEntry, CompressionLevel.Optimal);
        await using (var writer = new StreamWriter(manifestEntry.Open(), new UTF8Encoding(false))) await writer.WriteAsync(JsonSerializer.Serialize(manifest, Json));
        return manifest;
    }

    /// <summary>Reads only the manifest of a backup (to show what is in it before anything is changed).</summary>
    public static BackupManifest ReadManifest(Stream zipIn)
    {
        using var zip = new ZipArchive(zipIn, ZipArchiveMode.Read, leaveOpen: true);
        var entry = zip.GetEntry(ManifestEntry) ?? throw new InvalidDataException("This is not a backup of the Eden server (no manifest.json).");
        using var reader = new StreamReader(entry.Open(), Encoding.UTF8);
        var manifest = JsonSerializer.Deserialize<BackupManifest>(reader.ReadToEnd()) ?? throw new InvalidDataException("The manifest is empty.");
        if (manifest.Format != FormatName) throw new InvalidDataException($"The format '{manifest.Format}' is not known (expected {FormatName}).");
        return manifest;
    }

    /// <summary>
    /// Loads a backup into a database that was built by the server's scripts (start the server once on an empty database). Everything in the tables of the target is removed
    /// first, in the same transaction: if the load fails, the target is as it was. The backup must not need a script that the target has not applied.
    /// </summary>
    public static async Task<BackupManifest> RestoreAsync(NpgsqlDataSource dataSource, Stream zipIn)
    {
        var manifest = ReadManifest(zipIn);
        zipIn.Position = 0;
        using var zip = new ZipArchive(zipIn, ZipArchiveMode.Read, leaveOpen: true);

        await using var conn = await dataSource.OpenConnectionAsync();
        await using var tx = await conn.BeginTransactionAsync();

        var applied = (await conn.QueryAsync<string>("SELECT version FROM schema_migrations", transaction: tx)).ToHashSet();
        var missing = manifest.Migrations.Where(m => !applied.Contains(m)).ToList();
        if (missing.Count > 0) throw new InvalidOperationException("The database has not applied: " + string.Join(", ", missing) + ". Start the server once on it, then restore.");

        var targetTables = await TablesInLoadOrderAsync(conn, tx);
        var backupTables = manifest.Tables.Select(t => t.Name).ToList();
        if (!targetTables.OrderBy(t => t).SequenceEqual(backupTables.OrderBy(t => t)))
            throw new InvalidOperationException("The tables of the database and of the backup differ: " + string.Join(", ", targetTables.Except(backupTables).Concat(backupTables.Except(targetTables))));

        await conn.ExecuteAsync("TRUNCATE " + string.Join(", ", targetTables.Select(Quote)) + " RESTART IDENTITY CASCADE", transaction: tx);

        foreach (var table in targetTables)   // the order of the target: a table after the tables that it refers to
        {
            var info = manifest.Tables.Single(t => t.Name == table);
            var entry = zip.GetEntry(table + ".csv") ?? throw new InvalidDataException($"The file {table}.csv is missing in the backup.");
            await using (var writer = await conn.BeginTextImportAsync($"COPY {Quote(table)} ({string.Join(", ", info.Columns.Select(Quote))}) FROM STDIN (FORMAT csv, HEADER true)"))
            using (var reader = new StreamReader(entry.Open(), Encoding.UTF8))
            {
                var buffer = new char[64 * 1024];
                int read;
                while ((read = await reader.ReadAsync(buffer, 0, buffer.Length)) > 0) await writer.WriteAsync(buffer, 0, read);
            }
            var loaded = await conn.ExecuteScalarAsync<long>($"SELECT count(*) FROM {Quote(table)}", transaction: tx);
            if (loaded != info.Rows) throw new InvalidDataException($"{table}: the backup says {info.Rows} rows, {loaded} were loaded.");
        }

        // the counters of the numbers that the database gives (the question and the Daily Challenge) go on after the highest number
        var identities = await conn.QueryAsync<(string Tbl, string Col)>("""
            SELECT c.relname AS tbl, a.attname AS col
            FROM pg_attribute a JOIN pg_class c ON c.oid = a.attrelid JOIN pg_namespace n ON n.oid = c.relnamespace
            WHERE n.nspname = 'public' AND c.relkind = 'r' AND a.attidentity <> '' AND NOT a.attisdropped
            """, transaction: tx);
        foreach (var (table, column) in identities.ToList())
            await conn.ExecuteAsync($"""
                SELECT setval(pg_get_serial_sequence('{Quote(table).Replace("'", "''")}', '{column.Replace("'", "''")}'),
                              coalesce((SELECT max({Quote(column)}) FROM {Quote(table)}), 1), (SELECT max({Quote(column)}) IS NOT NULL FROM {Quote(table)}))
                """, transaction: tx);

        await tx.CommitAsync();
        return manifest;
    }
}
