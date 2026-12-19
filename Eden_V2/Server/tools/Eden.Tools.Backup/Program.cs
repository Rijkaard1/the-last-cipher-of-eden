using Eden.Server.Data;
using Npgsql;

// The backup of the database (section 16 of the server design). It does not need pg_dump.
//
//   backup  --out <file.zip>  [--connection TEXT]          copy every table into one zip file (one consistent snapshot; the game can go on)
//   inspect --in <file.zip>                                show what is in a backup; the database is not touched
//   restore --in <file.zip>  --yes  [--connection TEXT]    EMPTY the tables of the database and load the backup (all or nothing)
//
// The database address is --connection or the variable ConnectionStrings__Default (a Npgsql text or a postgresql:// URL); it is never printed.
// A restore needs a database that the server has built: start the server once on it (it applies the database scripts), stop it, then restore.
// The file holds names and the hashes of keys and passwords of all players: keep it private and never put it in git.

return await Run(args);

static async Task<int> Run(string[] args)
{
    if (args.Length < 1) return Usage();
    switch (args[0])
    {
        case "backup":
        {
            var path = Option(args, "--out");
            if (path is null) return Usage();
            if (File.Exists(path)) { Console.Error.WriteLine($"{path} exists already. Choose another name: a backup is never overwritten."); return 2; }
            await using var data = Open(args);
            if (data is null) return 2;
            BackupManifest manifest;
            try
            {
                await using var file = new FileStream(path, FileMode.CreateNew, FileAccess.Write);
                manifest = await DatabaseBackup.BackupAsync(data, file);
            }
            catch { if (File.Exists(path)) File.Delete(path); throw; }   // no half file stays
            Print(manifest);
            Console.WriteLine($"Written {path} ({new FileInfo(path).Length / 1024} KB). It holds personal data: keep it private.");
            return 0;
        }
        case "inspect":
        {
            var path = Option(args, "--in");
            if (path is null) return Usage();
            await using var file = File.OpenRead(path);
            Print(DatabaseBackup.ReadManifest(file));
            return 0;
        }
        case "restore":
        {
            var path = Option(args, "--in");
            if (path is null) return Usage();
            await using var file = new FileStream(path, FileMode.Open, FileAccess.Read);
            var manifest = DatabaseBackup.ReadManifest(file);
            Print(manifest);
            await using var data = Open(args);
            if (data is null) return 2;
            var target = new NpgsqlConnectionStringBuilder(data.ConnectionString);
            Console.WriteLine($"Target: {target.Host}:{target.Port}, database {target.Database}");
            if (!args.Contains("--yes"))
            {
                Console.Error.WriteLine("A restore EMPTIES the tables of this database first. Check the target above, then repeat the command with --yes.");
                return 2;
            }
            file.Position = 0;
            await DatabaseBackup.RestoreAsync(data, file);
            Console.WriteLine("Restored. Start the server again; players use their own keys as before.");
            return 0;
        }
        default:
            return Usage();
    }
}

static NpgsqlDataSource? Open(string[] args)
{
    var connection = Option(args, "--connection") ?? Environment.GetEnvironmentVariable("ConnectionStrings__Default");
    if (string.IsNullOrWhiteSpace(connection)) { Console.Error.WriteLine("Give the database with --connection or the variable ConnectionStrings__Default."); return null; }
    return NpgsqlDataSource.Create(ConnectionStrings.ToNpgsql(connection));
}

static void Print(BackupManifest m)
{
    Console.WriteLine($"Backup of {m.CreatedAt:yyyy-MM-dd HH:mm:ss} UTC, scripts: {string.Join(", ", m.Migrations)}");
    foreach (var t in m.Tables.Where(t => t.Rows > 0)) Console.WriteLine($"  {t.Name,-22} {t.Rows,8} rows");
    Console.WriteLine($"  {m.Tables.Count} tables, {m.Tables.Sum(t => t.Rows)} rows in all");
}

static string? Option(string[] args, string name)
{
    var i = Array.IndexOf(args, name);
    return i >= 0 && i + 1 < args.Length ? args[i + 1] : null;
}

static int Usage()
{
    Console.Error.WriteLine("""
        backup  --out <file.zip>  [--connection TEXT]
        inspect --in <file.zip>
        restore --in <file.zip>  --yes  [--connection TEXT]
        """);
    return 2;
}
