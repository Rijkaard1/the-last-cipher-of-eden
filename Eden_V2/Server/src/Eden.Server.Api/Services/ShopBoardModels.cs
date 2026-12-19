namespace Eden.Server.Api.Services;

public sealed record NewAchievementBody(string Code, string Name, int CoinReward);

public sealed record ShopItemBody(string Code, string Kind, string Name, int Price, int Owned, int? MaxCarry);
public sealed record PurchaseBody(string ItemCode, int Quantity, int Coins, IReadOnlyList<NewAchievementBody> NewAchievements);
public sealed class PurchaseRequest
{
    public Guid ClientId { get; set; }
    public string? ItemCode { get; set; }
}
public sealed class CostumeRequest
{
    public string? CostumeCode { get; set; }
}

public sealed record BoardEntryBody(int Position, string Name, int Level, int Score, int? Answers, int? TotalTimeMs);
public sealed record BoardMeBody(int Position, int Score, int? Answers);
public sealed record BoardBody(string Mode, string Language, int Band, string Scope, IReadOnlyList<BoardEntryBody> Entries, BoardMeBody? Me);

public sealed record DailyBody(int DailyId, DateOnly Date, string Language, IReadOnlyList<int> QuestionIds, bool AlreadyPlayed, int? MyScore, int Streak);

public sealed record AchievementBody(string Code, string Name, string Description, string Group, int CoinReward, DateTimeOffset? EarnedAt, long? Progress, long? Target);
