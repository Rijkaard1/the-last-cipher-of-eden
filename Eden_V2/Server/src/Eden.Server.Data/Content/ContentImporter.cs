using System.Text.Json;
using Dapper;
using Npgsql;

namespace Eden.Server.Data.Content;

public sealed record LanguageImport(string Language, int Inserted, int Updated, int Unchanged, int Deactivated, int Programs, int FixerPrograms = 0, int ScorpionPrograms = 0);
public sealed record ImportReport(int ContentVersion, IReadOnlyList<LanguageImport> Languages)
{
    public int Changed => Languages.Sum(l => l.Inserted + l.Updated + l.Deactivated + l.Programs + l.FixerPrograms + l.ScorpionPrograms);
}

/// <summary>
/// Writes the question bank into the database in ONE transaction (all or nothing). It can be run again and again: a question that has not
/// changed is not touched, a changed one gets the new content version, a new one is added. Nothing is deleted: a question that is no longer
/// in the files can be switched off (<c>deactivateMissing</c>), because old answers point to it.
/// </summary>
public sealed class ContentImporter(NpgsqlDataSource dataSource)
{
    static ContentImporter() => DapperSetup.Init();

    private const string UpsertQuestion = """
        INSERT INTO questions (language_id, source_id, region_id, topic_id, type, body, code, choices, correct, hint, explanation, difficulty, tags, content_version, active)
        SELECT l.id, @id::int, @region::smallint, t.id, @type::question_type, @body::text, @code::text, @choices::jsonb, @correct::jsonb,
               @hint::text, @explanation::text, @difficulty::smallint, @tags::text[], @version::int, true
        FROM languages l, topics t WHERE l.code = @language AND t.code = @topic
        ON CONFLICT (language_id, source_id) DO UPDATE SET
            region_id = EXCLUDED.region_id, topic_id = EXCLUDED.topic_id, type = EXCLUDED.type, body = EXCLUDED.body, code = EXCLUDED.code,
            choices = EXCLUDED.choices, correct = EXCLUDED.correct, hint = EXCLUDED.hint, explanation = EXCLUDED.explanation,
            difficulty = EXCLUDED.difficulty, tags = EXCLUDED.tags, content_version = EXCLUDED.content_version, active = NOT questions.admin_off
        WHERE (questions.region_id, questions.topic_id, questions.type, questions.body, questions.code, questions.choices, questions.correct,
               questions.hint, questions.explanation, questions.difficulty, questions.tags, questions.active)
              IS DISTINCT FROM
              (EXCLUDED.region_id, EXCLUDED.topic_id, EXCLUDED.type, EXCLUDED.body, EXCLUDED.code, EXCLUDED.choices, EXCLUDED.correct,
               EXCLUDED.hint, EXCLUDED.explanation, EXCLUDED.difficulty, EXCLUDED.tags, NOT questions.admin_off)
        RETURNING (xmax = 0) AS inserted
        """;

    private const string UpsertProgram = """
        INSERT INTO programs (language_id, kind, title, description, program_lines, errors, passcode, difficulty, content_version, active)
        SELECT l.id, @kind::program_kind, @title::text, @description::text, @lines::jsonb, @errors::jsonb, @passcode::text, @difficulty::smallint, @version::int, true
        FROM languages l WHERE l.code = @language
        ON CONFLICT (language_id, kind, title) DO UPDATE SET
            description = EXCLUDED.description, program_lines = EXCLUDED.program_lines, errors = EXCLUDED.errors, passcode = EXCLUDED.passcode, difficulty = EXCLUDED.difficulty,
            content_version = EXCLUDED.content_version, active = true
        WHERE (programs.description, programs.program_lines, programs.errors, programs.passcode, programs.difficulty, programs.active) IS DISTINCT FROM (EXCLUDED.description, EXCLUDED.program_lines, EXCLUDED.errors, EXCLUDED.passcode, EXCLUDED.difficulty, true)
        RETURNING (xmax = 0) AS inserted
        """;

    public async Task<ImportReport> ImportAsync(ContentPackage package, ContentManifest manifest, bool deactivateMissing = false, CancellationToken ct = default)
    {
        if (package.HasErrors) throw new InvalidOperationException("The files have errors; nothing was imported.");
        foreach (var q in package.Languages.SelectMany(l => l.Questions))
            if (q.Region is null || q.Topic is null) throw new InvalidOperationException($"{q.Language} #{q.Id} has no region or topic.");

        await using var conn = await dataSource.OpenConnectionAsync(ct);
        await using var tx = await conn.BeginTransactionAsync(ct);
        await conn.ExecuteAsync("INSERT INTO content_versions (version, note) VALUES (@version, @note) ON CONFLICT (version) DO NOTHING",
            new { version = manifest.ContentVersion, note = string.IsNullOrWhiteSpace(manifest.Note) ? null : manifest.Note }, tx);

        var report = new List<LanguageImport>();
        foreach (var file in package.Languages)
        {
            var languageExists = await conn.ExecuteScalarAsync<bool>("SELECT EXISTS (SELECT 1 FROM languages WHERE code = @code)", new { code = file.Language }, tx);
            if (!languageExists) throw new InvalidOperationException($"The language {file.Language} is not in the database.");

            int inserted = 0, updated = 0;
            foreach (var q in file.Questions)
            {
                var row = await conn.QuerySingleOrDefaultAsync<bool?>(UpsertQuestion, new
                {
                    id = q.Id, language = q.Language, region = q.Region, topic = q.Topic, type = ContentCatalog.TypeToDatabase[q.Type], body = q.Text, code = q.Code,
                    choices = JsonSerializer.Serialize(q.Choices, JsonOptions), correct = q.CorrectJson, hint = q.Hint, explanation = q.Explanation,
                    difficulty = q.Difficulty, tags = q.Tags.ToArray(), version = manifest.ContentVersion,
                }, tx);
                if (row is true) inserted++; else if (row is false) updated++;
            }

            var deactivated = 0;
            if (deactivateMissing)
                deactivated = await conn.ExecuteAsync("""
                    UPDATE questions SET active = false, content_version = @version
                    WHERE active AND language_id = (SELECT id FROM languages WHERE code = @language) AND NOT (source_id = ANY(@ids))
                    """, new { version = manifest.ContentVersion, language = file.Language, ids = file.Questions.Select(x => x.Id).ToArray() }, tx);

            var programs = 0;
            if (file.FinalChallenge is { } p)
            {
                if (await UpsertProgramAsync(conn, tx, p, "final", manifest.ContentVersion)) programs = 1;
            }

            var fixers = await ImportProgramsAsync("fixer", file.FixerPrograms);
            var scorpions = await ImportProgramsAsync("scorpion", file.ScorpionPrograms);
            report.Add(new LanguageImport(file.Language, inserted, updated, file.Questions.Count - inserted - updated, deactivated, programs, fixers, scorpions));

            async Task<int> ImportProgramsAsync(string kind, List<ProgramDef> items)
            {
                var changed = 0;
                foreach (var item in items)
                    if (await UpsertProgramAsync(conn, tx, item, kind, manifest.ContentVersion)) changed++;
                if (deactivateMissing)
                    deactivated += await conn.ExecuteAsync("""
                        UPDATE programs SET active = false, content_version = @version
                        WHERE active AND kind = @kind::program_kind AND language_id = (SELECT id FROM languages WHERE code = @language)
                        AND NOT (title = ANY(@titles))
                        """, new { kind, version = manifest.ContentVersion, language = file.Language, titles = items.Select(x => x.Title).ToArray() }, tx);
                return changed;
            }
        }

        // the languages that are released are open to players (the others stay as they are)
        foreach (var code in manifest.ReleasedLanguages)
            await conn.ExecuteAsync("UPDATE languages SET is_released = true WHERE code = @code AND NOT is_released", new { code }, tx);

        await tx.CommitAsync(ct);
        return new ImportReport(manifest.ContentVersion, report);
    }

    /// <summary>Writes one program (kind final, fixer or scorpion). True when it was new or changed.</summary>
    private static async Task<bool> UpsertProgramAsync(NpgsqlConnection conn, NpgsqlTransaction tx, ProgramDef p, string kind, int version)
    {
        var errors = p.Errors.Select(e => new { line = e.Line, fixes = e.FixChoices, correct_fix = e.CorrectFixIndex, explanation = e.Explanation, clue = e.Hint });
        var row = await conn.QuerySingleOrDefaultAsync<bool?>(UpsertProgram, new
        {
            kind, language = p.Language, title = p.Title, description = p.Description, lines = JsonSerializer.Serialize(p.Lines, JsonOptions),
            errors = JsonSerializer.Serialize(errors, JsonOptions), passcode = kind == "fixer" ? null : p.Passcode, difficulty = (short)p.Difficulty, version,
        }, tx);
        return row is not null;
    }

    private static readonly JsonSerializerOptions JsonOptions = new() { Encoder = System.Text.Encodings.Web.JavaScriptEncoder.UnsafeRelaxedJsonEscaping };

    /// <summary>Reads manifest.json, in the folder or in the folder above it (a missing file means version 1, nothing released).</summary>
    public static ContentManifest ReadManifest(string folder)
    {
        var path = Path.Combine(folder, "manifest.json");
        if (!File.Exists(path) && Directory.GetParent(folder) is { } parent) path = Path.Combine(parent.FullName, "manifest.json");   // Content/manifest.json, next to the folder questions
        return File.Exists(path)
            ? JsonSerializer.Deserialize<ContentManifest>(File.ReadAllText(path), new JsonSerializerOptions { PropertyNameCaseInsensitive = true }) ?? new ContentManifest()
            : new ContentManifest();
    }
}
