using Eden.Server.Data;

namespace Eden.Server.Tests;

public class ConnectionStringTests
{
    [Fact]
    public void A_Render_url_becomes_an_Npgsql_text()
    {
        var text = ConnectionStrings.ToNpgsql("postgresql://eden_user:p%40ss%2Fword@dpg-abc123:5432/eden_db");
        Assert.Contains("Host=dpg-abc123", text);
        Assert.Contains("Port=5432", text);
        Assert.Contains("Database=eden_db", text);
        Assert.Contains("Username=eden_user", text);
        Assert.Contains("Password=p@ss/word", text);   // the code of the url is decoded
    }

    [Fact]
    public void A_text_in_the_Npgsql_form_is_kept() =>
        Assert.Equal("Host=localhost;Database=x", ConnectionStrings.ToNpgsql("Host=localhost;Database=x"));
}

public class MigrationPlannerTests
{
    private static readonly IReadOnlySet<string> None = new HashSet<string>();
    private static string[] Versions(IReadOnlyList<MigrationScript> p) => p.Select(s => s.Version).ToArray();

    [Fact]
    public void An_empty_database_gets_all_scripts_in_order() =>
        Assert.Equal(["001_schema_postgres", "001_seed_postgres", "002_server_support", "003_content_support"],
            Versions(MigrationPlanner.Plan(false, false, None, MigrationPlanner.Known)));

    [Fact]
    public void A_database_with_the_first_schema_but_no_list_gets_only_what_came_after_001() =>
        Assert.Equal(["002_server_support", "003_content_support"], Versions(MigrationPlanner.Plan(false, true, None, MigrationPlanner.Known)));

    [Fact]
    public void A_database_that_is_up_to_date_gets_nothing()
    {
        var applied = new HashSet<string>(MigrationPlanner.Known.Select(k => k.Version));
        Assert.Empty(MigrationPlanner.Plan(true, true, applied, MigrationPlanner.Known));
    }

    [Fact]
    public void Only_the_scripts_that_are_missing_are_run()
    {
        var all = MigrationPlanner.Known.Append(new("004_friend_notes", "004_friend_notes.sql")).ToList();
        var applied = new HashSet<string>(MigrationPlanner.Known.Select(k => k.Version));
        Assert.Equal(["004_friend_notes"], Versions(MigrationPlanner.Plan(true, true, applied, all)));
    }

    [Fact]
    public void Later_numbered_files_in_the_folder_are_found_in_order()
    {
        var dir = Directory.CreateTempSubdirectory("eden_mig_").FullName;
        try
        {
            foreach (var f in new[] { "005_b.sql", "004_a.sql", "003_content_support.sql", "002_server_support.sql", "schema_postgres.sql", "notes.txt", "12_x.sql" })
                File.WriteAllText(Path.Combine(dir, f), "-- x");
            var found = MigrationPlanner.Discover(dir);
            Assert.Equal(["001_schema_postgres", "001_seed_postgres", "002_server_support", "003_content_support", "004_a", "005_b"], Versions(found));
        }
        finally { Directory.Delete(dir, true); }
    }

    [Fact]
    public void The_scripts_of_the_Database_folder_are_shipped_next_to_the_program()
    {
        var folder = Path.Combine(AppContext.BaseDirectory, "migrations");
        foreach (var script in MigrationPlanner.Known)
            Assert.True(File.Exists(Path.Combine(folder, script.FileName)), script.FileName + " is missing in " + folder);
    }
}
