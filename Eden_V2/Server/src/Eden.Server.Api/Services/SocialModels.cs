using System.Text.Json.Serialization;

namespace Eden.Server.Api.Services;

// ---- friends
public sealed class FriendRequest
{
    public string? FriendCode { get; set; }
}

public sealed record FriendBody(string Name, string FriendCode, int Level);
public sealed record FriendListsBody(IReadOnlyList<FriendBody> Friends, IReadOnlyList<FriendBody> Received, IReadOnlyList<FriendBody> Sent);

// ---- Duels
public sealed class DuelCreateRequest
{
    public string? OpponentFriendCode { get; set; }
    public string? Language { get; set; }
    public int? Band { get; set; }
}

/// <summary>A Duel as one of its two players sees it. The opponent's score appears only when the Duel is finished.</summary>
public sealed record DuelBody(Guid Id, string Role, string Challenger, string? Opponent, bool IsGhost, string Language, int Band, string Status,
    DateTimeOffset CreatedAt, DateTimeOffset ExpiresAt, IReadOnlyList<int> QuestionIds, int? MyScore, int? MyTimeMs, int? OpponentScore, int? OpponentTimeMs,
    string? Outcome, string? Winner, int? RatingChange);

// ---- classes
public sealed class ClassCreateRequest
{
    public string? Name { get; set; }
    public string? Language { get; set; }
    public int? RegionFrom { get; set; }
    public int? RegionTo { get; set; }
    public int? QuestionCount { get; set; }
    public DateTimeOffset? Deadline { get; set; }
}

public sealed class ClassJoinRequest
{
    public string? Code { get; set; }
}

public sealed record ClassBody(Guid Id, string Code, string Name, string Language, int RegionFrom, int RegionTo, int QuestionCount, DateTimeOffset? Deadline, bool Closed,
    IReadOnlyList<int> QuestionIds, int Members, string Role, string Teacher, int? MyRuns, int? MyBestScore,
    [property: JsonIgnore(Condition = JsonIgnoreCondition.WhenWritingNull)] IReadOnlyList<NewAchievementBody>? NewAchievements = null);

public sealed record StudentBody(string Name, int Runs, int BestScore, int Answers, int CorrectAnswers, decimal? AccuracyPercent);
public sealed record HardQuestionBody(int QuestionId, string Text, int Answers, decimal CorrectPercent);
public sealed record ClassResultsBody(IReadOnlyList<StudentBody> Students, IReadOnlyList<HardQuestionBody> HardQuestions);

// ---- administration
public sealed record TeacherCodeBody(string Code, DateTimeOffset ExpiresAt);
public sealed class ActiveRequest
{
    public bool? Active { get; set; }
}
public sealed record AdminRunBody(Guid Id, string PlayerName, string FriendCode, string Mode, string Language, string Result, int Score, string Status, string? RejectReason, string? Flag,
    DateTimeOffset StartedAt, DateTimeOffset CreatedAt);
