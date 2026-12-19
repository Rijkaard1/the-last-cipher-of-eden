using Dapper;
using Eden.Core;
using Npgsql;
using System.Text.Json;

namespace Eden.Server.Data.Runs;

public sealed class BankQuestion
{
    public int DbId { get; init; }
    public int TopicId { get; init; }
    public int ContentVersion { get; init; }
    public bool Active { get; init; }
    public required QuestionFacts Facts { get; init; }
}

public sealed class BankProgram
{
    public int DbId { get; init; }
    public int ContentVersion { get; init; }
    public required ProgramFacts Facts { get; init; }
}

/// <summary>The question bank in memory, so that checking a run needs no question queries (section 2 of the server design).</summary>
public sealed class QuestionBank
{
    public int Version { get; init; }
    public required IReadOnlyDictionary<(string Language, int SourceId), BankQuestion> Questions { get; init; }
    public required IReadOnlyDictionary<(string Language, string Kind, string Title), BankProgram> Programs { get; init; }
    /// <summary>How many different questions Survival can draw from for each language (the active questions of the regions 1 to 6).</summary>
    public required IReadOnlyDictionary<string, int> SurvivalPool { get; init; }
    /// <summary>For each language and each region 1 to 6: the numbers (source ids) of the active questions, in order. The Daily Challenge draws from them.</summary>
    public required IReadOnlyDictionary<string, Dictionary<int, List<int>>> ActiveByRegion { get; init; }
    /// <summary>The number in the question file for a question of the database (the game and the Daily Challenge speak in these numbers).</summary>
    public required IReadOnlyDictionary<int, int> SourceIdOf { get; init; }
}

/// <summary>Loads the bank, and loads it again when the content version of the database has moved on (checked at most every 30 seconds).</summary>
public sealed class QuestionBankCache(NpgsqlDataSource dataSource, TimeProvider clock)
{
    private static readonly TimeSpan CheckEvery = TimeSpan.FromSeconds(30);
    private readonly SemaphoreSlim _gate = new(1, 1);
    private QuestionBank? _bank;
    private DateTimeOffset _checked;

    static QuestionBankCache() => DapperSetup.Init();

    public async Task<QuestionBank> GetAsync(CancellationToken ct = default)
    {
        if (_bank is not null && clock.GetUtcNow() - _checked < CheckEvery) return _bank;
        await _gate.WaitAsync(ct);
        try
        {
            if (_bank is not null && clock.GetUtcNow() - _checked < CheckEvery) return _bank;
            await using var conn = await dataSource.OpenConnectionAsync(ct);
            // the number is read first: a release that arrives while the bank is read is then seen at the next check
            var version = await conn.ExecuteScalarAsync<int>("SELECT coalesce(max(version), 0) FROM content_versions");
            if (_bank is null || _bank.Version != version || await Changed(conn)) _bank = await Load(conn, version);
            _checked = clock.GetUtcNow();
            return _bank;
        }
        finally { _gate.Release(); }
    }

    /// <summary>Forget the bank (a test, or an importer run in the same process).</summary>
    public void Invalidate() { _bank = null; }

    // a question that is switched off or corrected keeps its content version only if the importer raised it; this guards the case where it did not
    private async Task<bool> Changed(NpgsqlConnection conn) =>
        _bank is not null && await conn.ExecuteScalarAsync<long>("SELECT count(*) FROM questions") != _bank.Questions.Count;

    private sealed class QuestionRow
    {
        public int Id { get; set; }
        public string Language { get; set; } = "";
        public int SourceId { get; set; }
        public int RegionId { get; set; }
        public int TopicId { get; set; }
        public string Type { get; set; } = "";
        public int ChoiceCount { get; set; }
        public string CorrectJson { get; set; } = "0";
        public int ContentVersion { get; set; }
        public bool Active { get; set; }
    }

    private sealed class ProgramRow
    {
        public int Id { get; set; }
        public string Language { get; set; } = "";
        public string Title { get; set; } = "";
        public string Kind { get; set; } = "";
        public int Difficulty { get; set; }
        public int LineCount { get; set; }
        public string ErrorsJson { get; set; } = "[]";
        public int ContentVersion { get; set; }
    }

    private static async Task<QuestionBank> Load(NpgsqlConnection conn, int version)
    {
        var questions = new Dictionary<(string, int), BankQuestion>();
        var pool = new Dictionary<string, int>();
        var byRegion = new Dictionary<string, Dictionary<int, List<int>>>();
        var sourceIdOf = new Dictionary<int, int>();
        foreach (var r in await conn.QueryAsync<QuestionRow>("""
            SELECT q.id, l.code AS language, q.source_id, q.region_id, q.topic_id, q.type::text AS type,
                   coalesce(jsonb_array_length(q.choices), 0) AS choice_count, q.correct::text AS correct_json, q.content_version, q.active
            FROM questions q JOIN languages l ON l.id = q.language_id
            """))
        {
            var orderLines = r.Type == "order_lines";
            questions[(r.Language, r.SourceId)] = new BankQuestion
            {
                DbId = r.Id, TopicId = r.TopicId, ContentVersion = r.ContentVersion, Active = r.Active,
                Facts = new QuestionFacts
                {
                    Id = r.SourceId, RegionId = r.RegionId, IsOrderLines = orderLines, ChoiceCount = r.ChoiceCount,
                    CorrectIndex = orderLines ? 0 : int.Parse(r.CorrectJson),
                    CorrectOrder = orderLines ? JsonSerializer.Deserialize<int[]>(r.CorrectJson) : null,
                },
            };
            sourceIdOf[r.Id] = r.SourceId;
            if (r.Active && r.RegionId is >= 1 and <= 6)
            {
                pool[r.Language] = pool.GetValueOrDefault(r.Language) + 1;
                if (!byRegion.TryGetValue(r.Language, out var regions)) byRegion[r.Language] = regions = Enumerable.Range(1, 6).ToDictionary(x => x, _ => new List<int>());
                regions[r.RegionId].Add(r.SourceId);
            }
        }

        var programs = new Dictionary<(string, string, string), BankProgram>();
        foreach (var r in await conn.QueryAsync<ProgramRow>("""
            SELECT p.id, l.code AS language, p.kind::text AS kind, p.difficulty, p.title, jsonb_array_length(p.program_lines) AS line_count, p.errors::text AS errors_json, p.content_version
            FROM programs p JOIN languages l ON l.id = p.language_id WHERE p.kind IN ('final', 'fixer', 'scorpion') AND p.active
            """))
        {
            using var doc = JsonDocument.Parse(r.ErrorsJson);
            programs[(r.Language, r.Kind, r.Title)] = new BankProgram
            {
                DbId = r.Id, ContentVersion = r.ContentVersion,
                Facts = new ProgramFacts
                {
                    Id = r.Id, Kind = r.Kind, Difficulty = r.Difficulty, LineCount = r.LineCount,
                    Errors = doc.RootElement.EnumerateArray().Select(e => new ProgramErrorFacts
                    {
                        Line = e.GetProperty("line").GetInt32(), FixCount = e.GetProperty("fixes").GetArrayLength(), CorrectFix = e.GetProperty("correct_fix").GetInt32(),
                    }).ToList(),
                },
            };
        }
        foreach (var regions in byRegion.Values) foreach (var list in regions.Values) list.Sort();
        return new QuestionBank { Version = version, Questions = questions, Programs = programs, SurvivalPool = pool, ActiveByRegion = byRegion, SourceIdOf = sourceIdOf };
    }
}
