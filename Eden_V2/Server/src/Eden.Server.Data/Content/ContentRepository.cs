using System.Text.Json;
using Dapper;
using Npgsql;

namespace Eden.Server.Data.Content;

/// <summary>A question as the game reads it (the question-file format of Appendix A).</summary>
public sealed record QuestionOut(int Id, int Region, string Topic, string Difficulty, string Type, string Text, string Code,
    string[]? Choices, int? CorrectIndex, string[]? Lines, int[]? CorrectOrder, string Hint, string Explanation, string[] Tags);

public sealed record ProgramErrorOut(int Line, string[] FixChoices, int CorrectFixIndex, string Explanation, string Hint);
/// <summary>A program as the game reads it. A final or Scorpion program has a passcode and no difficulty; a Code Fixer program has a difficulty and no passcode.</summary>
public sealed record ProgramOut(string Title, string Description, string[] Lines, ProgramErrorOut[] Errors, string? Passcode, string? Difficulty = null);

public sealed record ContentSlice(string Language, int ContentVersion, int Since, List<QuestionOut> Questions, List<int> Removed, ProgramOut? FinalChallenge,
    List<ProgramOut> FixerPrograms, List<string> RemovedFixerPrograms, List<ProgramOut> ScorpionPrograms, List<string> RemovedScorpionPrograms);

public sealed record LanguageInfo(string Code, bool IsReleased);

/// <summary>Reads the question bank for GET /content/questions/{language}.</summary>
public sealed class ContentRepository(NpgsqlDataSource dataSource)
{
    static ContentRepository() => DapperSetup.Init();

    private sealed class QuestionRow
    {
        public int SourceId { get; set; }
        public int Region { get; set; }
        public string Topic { get; set; } = "";
        public int Difficulty { get; set; }
        public string Type { get; set; } = "";
        public string Body { get; set; } = "";
        public string? Code { get; set; }
        public string? ChoicesJson { get; set; }
        public string CorrectJson { get; set; } = "0";
        public string? Hint { get; set; }
        public string Explanation { get; set; } = "";
        public string[] Tags { get; set; } = [];
        public bool Active { get; set; }
    }

    private sealed class ProgramRow
    {
        public string Kind { get; set; } = "";
        public string Title { get; set; } = "";
        public string Description { get; set; } = "";
        public string LinesJson { get; set; } = "[]";
        public string ErrorsJson { get; set; } = "[]";
        public string? Passcode { get; set; }
        public int Difficulty { get; set; }
        public bool Active { get; set; }
    }

    public async Task<LanguageInfo?> FindLanguageAsync(string code)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        return await conn.QuerySingleOrDefaultAsync<LanguageInfo>("SELECT code, is_released FROM languages WHERE code = @code", new { code });
    }

    /// <summary>Everything of one language that is newer than the content version <paramref name="since"/>.</summary>
    public async Task<ContentSlice> GetSliceAsync(string language, int since)
    {
        await using var conn = await dataSource.OpenConnectionAsync();
        var version = await conn.ExecuteScalarAsync<int>("SELECT coalesce(max(version), 0) FROM content_versions");

        var rows = (await conn.QueryAsync<QuestionRow>("""
            SELECT q.source_id, q.region_id AS region, t.code AS topic, q.difficulty, q.type::text AS type, q.body, q.code,
                   q.choices::text AS choices_json, q.correct::text AS correct_json, q.hint, q.explanation, q.tags, q.active
            FROM questions q
            JOIN languages l ON l.id = q.language_id
            JOIN topics t ON t.id = q.topic_id
            WHERE l.code = @language AND q.content_version > @since
            ORDER BY q.source_id
            """, new { language, since })).ToList();

        var questions = new List<QuestionOut>();
        var removed = new List<int>();
        foreach (var r in rows)
        {
            if (!r.Active) { removed.Add(r.SourceId); continue; }
            questions.Add(ToOut(r));
        }

        var program = await conn.QuerySingleOrDefaultAsync<ProgramRow>("""
            SELECT p.title, p.description, p.program_lines::text AS lines_json, p.errors::text AS errors_json, p.passcode
            FROM programs p JOIN languages l ON l.id = p.language_id
            WHERE l.code = @language AND p.kind = 'final' AND p.active AND p.content_version > @since
            ORDER BY p.id LIMIT 1
            """, new { language, since });

        var rowsByKind = (await conn.QueryAsync<ProgramRow>("""
            SELECT p.kind::text AS kind, p.title, p.description, p.program_lines::text AS lines_json, p.errors::text AS errors_json,
                   p.passcode, p.difficulty, p.active
            FROM programs p JOIN languages l ON l.id = p.language_id
            WHERE l.code = @language AND p.kind IN ('fixer', 'scorpion') AND p.content_version > @since
            ORDER BY p.id
            """, new { language, since })).ToLookup(r => r.Kind);
        var fixers = rowsByKind["fixer"].Where(r => r.Active)
            .Select(r => ToOut(r, ContentCatalog.DifficultyNames.GetValueOrDefault(r.Difficulty, r.Difficulty.ToString()))).ToList();
        var scorpions = rowsByKind["scorpion"].Where(r => r.Active).Select(r => ToOut(r)).ToList();
        List<string> RemovedTitles(string kind) => rowsByKind[kind].Where(r => !r.Active).Select(r => r.Title).ToList();

        return new ContentSlice(language, version, since, questions, removed, program is null ? null : ToOut(program),
            fixers, RemovedTitles("fixer"), scorpions, RemovedTitles("scorpion"));
    }

    private static QuestionOut ToOut(QuestionRow r)
    {
        var type = ContentCatalog.DatabaseToType.GetValueOrDefault(r.Type, r.Type);
        var strings = r.ChoicesJson is null ? [] : JsonSerializer.Deserialize<string[]>(r.ChoicesJson)!;
        var difficulty = ContentCatalog.DifficultyNames.GetValueOrDefault(r.Difficulty, r.Difficulty.ToString());
        return type == "OrderLines"
            ? new QuestionOut(r.SourceId, r.Region, r.Topic, difficulty, type, r.Body, r.Code ?? "", null, null, strings, JsonSerializer.Deserialize<int[]>(r.CorrectJson), r.Hint ?? "", r.Explanation, r.Tags)
            : new QuestionOut(r.SourceId, r.Region, r.Topic, difficulty, type, r.Body, r.Code ?? "", strings, int.Parse(r.CorrectJson), null, null, r.Hint ?? "", r.Explanation, r.Tags);
    }

    private static ProgramOut ToOut(ProgramRow r, string? difficulty = null)
    {
        using var doc = JsonDocument.Parse(r.ErrorsJson);
        var errors = doc.RootElement.EnumerateArray().Select(e => new ProgramErrorOut(
            e.GetProperty("line").GetInt32(), e.GetProperty("fixes").EnumerateArray().Select(x => x.GetString()!).ToArray(),
            e.GetProperty("correct_fix").GetInt32(), e.TryGetProperty("explanation", out var ex) ? ex.GetString() ?? "" : "",
            e.TryGetProperty("clue", out var cl) ? cl.GetString() ?? "" : "")).ToArray();
        return new ProgramOut(r.Title, r.Description, JsonSerializer.Deserialize<string[]>(r.LinesJson)!, errors, r.Passcode, difficulty);
    }
}
