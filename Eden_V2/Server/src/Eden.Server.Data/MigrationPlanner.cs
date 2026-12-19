namespace Eden.Server.Data;

/// <summary>One numbered database script. <see cref="Version"/> is the name that is written in the table schema_migrations.</summary>
public sealed record MigrationScript(string Version, string FileName);

/// <summary>
/// Decides which scripts to run. It is a pure function, so it is tested without a database.
/// The first versions have a history: schema_postgres.sql and seed_postgres.sql are version 001, and migration 002 creates the
/// table schema_migrations and records all three of them itself. Every later script (003 and up) records itself in the runner.
/// </summary>
public static class MigrationPlanner
{
    public static readonly IReadOnlyList<MigrationScript> Known =
    [
        new("001_schema_postgres", "schema_postgres.sql"),
        new("001_seed_postgres", "seed_postgres.sql"),
        new("002_server_support", "002_server_support.sql"),
        new("003_content_support", "003_content_support.sql"),
    ];

    /// <param name="hasMigrationTable">The table schema_migrations exists.</param>
    /// <param name="hasPlayersTable">The table players exists (so the database already has the first schema).</param>
    /// <param name="applied">The versions written in schema_migrations.</param>
    /// <param name="available">All scripts that are shipped with the server, in order.</param>
    public static IReadOnlyList<MigrationScript> Plan(bool hasMigrationTable, bool hasPlayersTable,
        IReadOnlySet<string> applied, IReadOnlyList<MigrationScript> available)
    {
        var plan = new List<MigrationScript>();
        foreach (var script in available)
        {
            if (hasMigrationTable)
            {
                if (!applied.Contains(script.Version)) plan.Add(script);
            }
            else if (hasPlayersTable)
            {
                // an older database with the first schema but no list of migrations: only what came after 001 is missing
                if (!script.Version.StartsWith("001_", StringComparison.Ordinal)) plan.Add(script);
            }
            else
            {
                plan.Add(script);   // an empty database: everything
            }
        }
        return plan;
    }

    /// <summary>The known scripts, then every later file named NNN_name.sql (NNN above 002) in the folder, in order.</summary>
    public static IReadOnlyList<MigrationScript> Discover(string folder)
    {
        var list = new List<MigrationScript>(Known);
        if (Directory.Exists(folder))
        {
            var later = Directory.GetFiles(folder, "*.sql")
                .Select(Path.GetFileName)
                .Where(n => n is not null && n.Length > 4 && char.IsDigit(n[0]) && char.IsDigit(n[1]) && char.IsDigit(n[2]) && n[3] == '_')
                .Where(n => string.CompareOrdinal(n![..3], "003") > 0)
                .OrderBy(n => n, StringComparer.Ordinal);
            foreach (var n in later) list.Add(new MigrationScript(Path.GetFileNameWithoutExtension(n)!, n!));
        }
        return list;
    }
}
