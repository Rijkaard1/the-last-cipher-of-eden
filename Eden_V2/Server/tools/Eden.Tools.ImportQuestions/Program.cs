using Eden.Server.Data;
using Eden.Server.Data.Content;
using Npgsql;

// The question importer (section 17 of the server design).
//
//   check       <folder>                       read and check the files of version 2; nothing is written
//   convert-v1  <v1 folder> <v2 folder>        read the files of version 1 and write files of version 2 with a provisional region and topic
//   import      <folder> [--connection TEXT] [--version N] [--deactivate-missing] [--no-migrate]
//                                              check the files, apply the database scripts if needed, then write the bank (one transaction)
//
// The database address is --connection or the variable ConnectionStrings__Default (a Npgsql text or a postgresql:// URL).
// The content version is --version or the one in <folder>/manifest.json. Questions that changed get the new version: raise it with every release.

return await Run(args);

static async Task<int> Run(string[] args)
{
    if (args.Length < 2) return Usage();
    var command = args[0];
    var folder = args[1];

    switch (command)
    {
        case "check":
        {
            var package = QuestionFileReader.ReadFolder(folder);
            return Report(package, summary: true);
        }
        case "convert-v1":
        {
            if (args.Length < 3) return Usage();
            var package = QuestionFileReader.ReadFolder(folder, legacy: true);
            if (Report(package, summary: false) != 0) return 1;
            LegacyPlacement.Apply(package);
            ContentWriter.WriteFolder(package, args[2]);
            Console.WriteLine($"Wrote {package.Languages.Count} files with {package.QuestionCount} questions to {args[2]}.");
            Console.WriteLine("The region and the topic of every question are PROVISIONAL (a guess from the difficulty, the type and the words). Review them.");
            return 0;
        }
        case "import":
        {
            var package = QuestionFileReader.ReadFolder(folder);
            if (Report(package, summary: true) != 0) return 1;
            var manifest = ContentImporter.ReadManifest(folder);
            if (Option(args, "--version") is { } v) manifest.ContentVersion = int.Parse(v);
            var connection = Option(args, "--connection") ?? Environment.GetEnvironmentVariable("ConnectionStrings__Default");
            if (string.IsNullOrWhiteSpace(connection)) { Console.Error.WriteLine("Give the database with --connection or the variable ConnectionStrings__Default."); return 2; }

            await using var data = NpgsqlDataSource.Create(ConnectionStrings.ToNpgsql(connection));
            if (!args.Contains("--no-migrate"))
            {
                // an empty database gets its tables first (the same runner as the server uses; nothing happens if it is up to date)
                var applied = await new MigrationRunner(data, Microsoft.Extensions.Logging.Abstractions.NullLogger<MigrationRunner>.Instance)
                    .RunAsync(Path.Combine(AppContext.BaseDirectory, "migrations"));
                if (applied.Count > 0) Console.WriteLine("Database scripts applied: " + string.Join(", ", applied));
            }
            var report = await new ContentImporter(data).ImportAsync(package, manifest, args.Contains("--deactivate-missing"));
            Console.WriteLine($"Imported into content version {report.ContentVersion}:");
            foreach (var l in report.Languages)
                Console.WriteLine($"  {l.Language,-11} new {l.Inserted,3}   changed {l.Updated,3}   unchanged {l.Unchanged,3}   switched off {l.Deactivated,3}   final program {(l.Programs > 0 ? "written" : "unchanged")}   fixers written {l.FixerPrograms}   Scorpions written {l.ScorpionPrograms}");
            return 0;
        }
        default:
            return Usage();
    }
}

static int Report(ContentPackage package, bool summary)
{
    foreach (var issue in package.Issues.OrderByDescending(i => i.IsError)) Console.WriteLine(issue);
    if (package.HasErrors) { Console.WriteLine($"{package.Issues.Count(i => i.IsError)} errors. Nothing was written."); return 1; }
    if (summary) Coverage(package);
    return 0;
}

// how many questions each region has in each language (the design wants 24 in each of the regions 1 to 6)
static void Coverage(ContentPackage package)
{
    Console.WriteLine($"{package.Languages.Count} languages, {package.QuestionCount} questions, {package.Languages.Count(l => l.FinalChallenge is not null)} final programs, {package.Languages.Sum(l => l.FixerPrograms.Count)} Code Fixer programs, {package.Languages.Sum(l => l.ScorpionPrograms.Count)} Scorpion programs. Questions in each region:");
    Console.WriteLine("  language       0    1    2    3    4    5    6");
    foreach (var l in package.Languages.OrderBy(l => l.Language))
        Console.WriteLine($"  {l.Language,-11}" + string.Concat(Enumerable.Range(0, 7).Select(r => $"{l.Questions.Count(q => q.Region == r),5}")));
    var thin = package.Languages.Sum(l => Enumerable.Range(1, 6).Count(r => l.Questions.Count(q => q.Region == r) < 24));
    if (thin > 0) Console.WriteLine($"  {thin} of {package.Languages.Count * 6} (language, region) pairs have fewer than the 24 questions that a region needs: more questions must be written.");
}

static string? Option(string[] args, string name)
{
    var i = Array.IndexOf(args, name);
    return i >= 0 && i + 1 < args.Length ? args[i + 1] : null;
}

static int Usage()
{
    Console.Error.WriteLine("Usage:\n  check <folder>\n  convert-v1 <v1 folder> <v2 folder>\n  import <folder> [--connection TEXT] [--version N] [--deactivate-missing] [--no-migrate]");
    return 2;
}
