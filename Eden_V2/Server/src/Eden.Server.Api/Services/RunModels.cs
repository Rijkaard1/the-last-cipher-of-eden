using System.Text.Json;

namespace Eden.Server.Api.Services;

/// <summary>One finished run as the game sends it (openapi.yaml, RunSubmission). The game never says which answers were right or how many points they gave.</summary>
public sealed class RunSubmission
{
    public Guid Id { get; set; }
    public string? Mode { get; set; }
    public string? Language { get; set; }
    public int? RegionId { get; set; }
    public int? Band { get; set; }
    public Guid? ClassId { get; set; }
    public string? DailyDate { get; set; }
    public Guid? DuelId { get; set; }
    public DateTimeOffset? StartedAt { get; set; }
    public DateTimeOffset? FinishedAt { get; set; }
    public string? Result { get; set; }
    public string? ClientVersion { get; set; }
    public int? ContentVersion { get; set; }
    public int? ClientScore { get; set; }
    public int? BugsAtEnd { get; set; }
    public Dictionary<string, int>? Claims { get; set; }
    public List<AnswerSubmission>? Answers { get; set; }
}

public sealed class AnswerSubmission
{
    public int Seq { get; set; }
    public int? QuestionId { get; set; }
    public string? ProgramKind { get; set; }
    public string? ProgramTitle { get; set; }
    /// <summary>The index of the answer, the order of the lines, or for a program {line, fix}; null when the time ran out.</summary>
    public JsonElement Given { get; set; }
    public int TimeMs { get; set; }
    public bool UsedHint { get; set; }
    public string? PowerUp { get; set; }
}

public sealed record AnswerResultBody(int Seq, bool IsCorrect, int Points, bool BugAdded);

public sealed record RunResultBody(Guid Id, string Status, string? RejectReason, int Score, int XpEarned, int CoinsEarned, int? LeveledUpTo, string? NewRank,
    int? BoardPosition, IReadOnlyList<object> NewAchievements, IReadOnlyList<AnswerResultBody> Answers, MeBody Player,
    [property: System.Text.Json.Serialization.JsonIgnore(Condition = System.Text.Json.Serialization.JsonIgnoreCondition.WhenWritingNull)] DuelBody? Duel = null);

public sealed class SavePayload
{
    public string? Language { get; set; }
    public int? RegionId { get; set; }
    public int? Bugs { get; set; }
    public JsonElement State { get; set; }
    public DateTimeOffset? UpdatedAt { get; set; }
}

public sealed record SaveBody(string Language, int RegionId, int Bugs, JsonElement State, DateTimeOffset UpdatedAt);

public sealed class SyncItem
{
    public int OutboxId { get; set; }
    public string? Kind { get; set; }
    public JsonElement Payload { get; set; }
}

public sealed class SyncRequest
{
    public List<SyncItem>? Items { get; set; }
}

public sealed record SyncLineResult(int OutboxId, string Status, string? Code, object? Result);
public sealed record SyncResponse(IReadOnlyList<SyncLineResult> Results, MeBody Player);

public sealed record RunSummaryBody(Guid Id, string Mode, string Language, string Result, int Score, DateTimeOffset FinishedAt, bool Verified);
public sealed record HistoryPage(IReadOnlyList<RunSummaryBody> Runs, string? NextCursor);
public sealed record TopicStatBody(string Topic, int Answered, int Correct, decimal AccuracyPercent, decimal AverageSeconds);
public sealed record StatsBody(string Language, IReadOnlyList<TopicStatBody> Topics, string? WeakestTopic);
public sealed record InventoryBody(string ItemCode, string Kind, int Quantity);
