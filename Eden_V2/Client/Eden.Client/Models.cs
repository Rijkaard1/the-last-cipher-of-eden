using System;
using System.Collections.Generic;
using System.Text.Json;

namespace Eden.Client
{
    // The shapes of the answers of the server (Server/openapi.yaml). Plain classes with get and set, so Unity can read them (C# 9, no records).

    public sealed class ServerStatus
    {
        public DateTimeOffset ServerTime { get; set; }
        public string MinClientVersion { get; set; } = "";
        public int ContentVersion { get; set; }
        public string DailyDate { get; set; } = "";
        public List<string> ReleasedLanguages { get; set; } = new List<string>();
    }

    /// <summary>The profile as the server knows it (and as the game keeps it in its own database).</summary>
    public sealed class MeBody
    {
        public Guid Id { get; set; }
        public string Name { get; set; } = "";
        public string FriendCode { get; set; } = "";
        public string? Username { get; set; }
        public bool HasAccount { get; set; }
        public string Role { get; set; } = "player";
        public int Level { get; set; }
        public int Xp { get; set; }
        public int XpForNextLevel { get; set; }
        public int Coins { get; set; }
        public string Rank { get; set; } = "";
        public string? CostumeCode { get; set; }
        public int DuelRating { get; set; }
        public int DailyStreak { get; set; }
        public List<string> UnlockedModes { get; set; } = new List<string>();
    }

    public sealed class AnswerResult
    {
        public int Seq { get; set; }
        public bool IsCorrect { get; set; }
        public int Points { get; set; }
        public bool BugAdded { get; set; }
    }

    public sealed class NewAchievement
    {
        public string Code { get; set; } = "";
        public string Name { get; set; } = "";
        public int CoinReward { get; set; }
    }

    /// <summary>What the server decided about one run: the score, XP and coins are the server's, never the game's.</summary>
    public sealed class RunResult
    {
        public Guid Id { get; set; }
        public string Status { get; set; } = "";   // verified or rejected
        public string? RejectReason { get; set; }
        public int Score { get; set; }
        public int XpEarned { get; set; }
        public int CoinsEarned { get; set; }
        public int? LeveledUpTo { get; set; }
        public string? NewRank { get; set; }
        public int? BoardPosition { get; set; }
        public List<NewAchievement> NewAchievements { get; set; } = new List<NewAchievement>();
        public List<AnswerResult> Answers { get; set; } = new List<AnswerResult>();
        public MeBody? Player { get; set; }
        public DuelBody? Duel { get; set; }
        public bool Verified => Status == "verified";
    }

    // ---- what the game sends

    public sealed class AnswerSubmission
    {
        public int Seq { get; set; }
        public int? QuestionId { get; set; }
        public string? ProgramKind { get; set; }
        public string? ProgramTitle { get; set; }
        /// <summary>The index of the answer, the order of the lines (an array), or for a program {line, fix}; null when the time ran out.</summary>
        public object? Given { get; set; }
        public int TimeMs { get; set; }
        public bool UsedHint { get; set; }
        public string? PowerUp { get; set; }
    }

    /// <summary>One finished run. The game never says which answers were right or how many points they gave.</summary>
    public sealed class RunSubmission
    {
        public Guid Id { get; set; } = Guid.NewGuid();
        public string Mode { get; set; } = "";
        public string Language { get; set; } = "";
        public int? RegionId { get; set; }
        public int? Band { get; set; }
        public Guid? ClassId { get; set; }
        public string? DailyDate { get; set; }
        public Guid? DuelId { get; set; }
        public DateTimeOffset StartedAt { get; set; }
        public DateTimeOffset? FinishedAt { get; set; }
        public string Result { get; set; } = "finished";
        public string ClientVersion { get; set; } = "";
        public int? ContentVersion { get; set; }
        public int? ClientScore { get; set; }
        public int? BugsAtEnd { get; set; }
        public Dictionary<string, int>? Claims { get; set; }
        public List<AnswerSubmission> Answers { get; set; } = new List<AnswerSubmission>();
    }

    public sealed class SaveBody
    {
        public string Language { get; set; } = "";
        public int RegionId { get; set; }
        public int Bugs { get; set; }
        public JsonElement State { get; set; }
        public DateTimeOffset UpdatedAt { get; set; }
    }

    // ---- reads

    public sealed class BoardEntry
    {
        public int Position { get; set; }
        public string Name { get; set; } = "";
        public int Level { get; set; }
        public int Score { get; set; }
        public int? Answers { get; set; }
        public int? TotalTimeMs { get; set; }
    }

    public sealed class BoardMe
    {
        public int Position { get; set; }
        public int Score { get; set; }
        public int? Answers { get; set; }
    }

    public sealed class Board
    {
        public string Mode { get; set; } = "";
        public string Language { get; set; } = "";
        public int Band { get; set; }
        public string Scope { get; set; } = "";
        public List<BoardEntry> Entries { get; set; } = new List<BoardEntry>();
        public BoardMe? Me { get; set; }
    }

    public sealed class Daily
    {
        public int DailyId { get; set; }
        public string Date { get; set; } = "";
        public string Language { get; set; } = "";
        public List<int> QuestionIds { get; set; } = new List<int>();
        public bool AlreadyPlayed { get; set; }
        public int? MyScore { get; set; }
        public int Streak { get; set; }
    }

    public sealed class Friend
    {
        public string Name { get; set; } = "";
        public string FriendCode { get; set; } = "";
        public int Level { get; set; }
    }

    public sealed class FriendLists
    {
        public List<Friend> Friends { get; set; } = new List<Friend>();
        public List<Friend> Received { get; set; } = new List<Friend>();
        public List<Friend> Sent { get; set; } = new List<Friend>();
    }

    public sealed class DuelBody
    {
        public Guid Id { get; set; }
        public string Role { get; set; } = "";
        public string Challenger { get; set; } = "";
        public string? Opponent { get; set; }
        public bool IsGhost { get; set; }
        public string Language { get; set; } = "";
        public int Band { get; set; }
        public string Status { get; set; } = "";
        public DateTimeOffset CreatedAt { get; set; }
        public DateTimeOffset ExpiresAt { get; set; }
        public List<int> QuestionIds { get; set; } = new List<int>();
        public int? MyScore { get; set; }
        public int? MyTimeMs { get; set; }
        public int? OpponentScore { get; set; }
        public int? OpponentTimeMs { get; set; }
        public string? Outcome { get; set; }
        public string? Winner { get; set; }
        public int? RatingChange { get; set; }
    }

    public sealed class ClassInfo
    {
        public Guid Id { get; set; }
        public string Code { get; set; } = "";
        public string Name { get; set; } = "";
        public string Language { get; set; } = "";
        public int RegionFrom { get; set; }
        public int RegionTo { get; set; }
        public int QuestionCount { get; set; }
        public DateTimeOffset? Deadline { get; set; }
        public bool Closed { get; set; }
        public List<int> QuestionIds { get; set; } = new List<int>();
        public int Members { get; set; }
        public string Role { get; set; } = "";
        public string Teacher { get; set; } = "";
        public int? MyRuns { get; set; }
        public int? MyBestScore { get; set; }
        public List<NewAchievement>? NewAchievements { get; set; }
    }

    public sealed class ClassCreate
    {
        public string Name { get; set; } = "";
        public string Language { get; set; } = "";
        public int RegionFrom { get; set; }
        public int RegionTo { get; set; }
        public int QuestionCount { get; set; } = 10;
        public DateTimeOffset? Deadline { get; set; }
    }

    public sealed class StudentResult
    {
        public string Name { get; set; } = "";
        public int Runs { get; set; }
        public int BestScore { get; set; }
        public int Answers { get; set; }
        public int CorrectAnswers { get; set; }
        public decimal? AccuracyPercent { get; set; }
    }

    public sealed class HardQuestion
    {
        public int QuestionId { get; set; }
        public string Text { get; set; } = "";
        public int Answers { get; set; }
        public decimal CorrectPercent { get; set; }
    }

    public sealed class ClassResults
    {
        public List<StudentResult> Students { get; set; } = new List<StudentResult>();
        public List<HardQuestion> HardQuestions { get; set; } = new List<HardQuestion>();
    }

    public sealed class Achievement
    {
        public string Code { get; set; } = "";
        public string Name { get; set; } = "";
        public string Description { get; set; } = "";
        public string Group { get; set; } = "";
        public int CoinReward { get; set; }
        public DateTimeOffset? EarnedAt { get; set; }
        public long? Progress { get; set; }
        public long? Target { get; set; }
    }

    public sealed class ShopItem
    {
        public string Code { get; set; } = "";
        public string Kind { get; set; } = "";
        public string Name { get; set; } = "";
        public int Price { get; set; }
        public int Owned { get; set; }
        public int? MaxCarry { get; set; }
    }

    public sealed class InventoryItem
    {
        public string ItemCode { get; set; } = "";
        public string Kind { get; set; } = "";
        public int Quantity { get; set; }
    }

    public sealed class RunSummary
    {
        public Guid Id { get; set; }
        public string Mode { get; set; } = "";
        public string Language { get; set; } = "";
        public string Result { get; set; } = "";
        public int Score { get; set; }
        public DateTimeOffset FinishedAt { get; set; }
        public bool Verified { get; set; }
    }

    public sealed class HistoryPage
    {
        public List<RunSummary> Runs { get; set; } = new List<RunSummary>();
        public string? NextCursor { get; set; }
    }

    public sealed class TopicStat
    {
        public string Topic { get; set; } = "";
        public int Answered { get; set; }
        public int Correct { get; set; }
        public decimal AccuracyPercent { get; set; }
        public decimal AverageSeconds { get; set; }
    }

    public sealed class Stats
    {
        public string Language { get; set; } = "";
        public List<TopicStat> Topics { get; set; } = new List<TopicStat>();
        public string? WeakestTopic { get; set; }
    }

    public sealed class PurchaseResult
    {
        public string ItemCode { get; set; } = "";
        public int Quantity { get; set; }
        public int Coins { get; set; }
        public List<NewAchievement> NewAchievements { get; set; } = new List<NewAchievement>();
    }

    public sealed class QuestionFile
    {
        public int Id { get; set; }
        public int Region { get; set; }
        public string Topic { get; set; } = "";
        public string Difficulty { get; set; } = "";
        public string Type { get; set; } = "";
        public string Text { get; set; } = "";
        public string Code { get; set; } = "";
        public List<string>? Choices { get; set; }
        public int? CorrectIndex { get; set; }
        public List<string>? Lines { get; set; }
        public List<int>? CorrectOrder { get; set; }
        public string Hint { get; set; } = "";
        public string Explanation { get; set; } = "";
        public List<string> Tags { get; set; } = new List<string>();
    }

    public sealed class ContentSlice
    {
        public string Language { get; set; } = "";
        public int ContentVersion { get; set; }
        public int Since { get; set; }
        public List<QuestionFile> Questions { get; set; } = new List<QuestionFile>();
        public List<int> Removed { get; set; } = new List<int>();
        public JsonElement FinalChallenge { get; set; }
        /// <summary>Chapter 6 programs and the titles removed since the last content version.</summary>
        public JsonElement ScorpionPrograms { get; set; }
        public List<string> RemovedScorpionPrograms { get; set; } = new List<string>();
        /// <summary>The Code Fixer programs that are newer than the version the game sent (an array), and the titles of those that were switched off.</summary>
        public JsonElement FixerPrograms { get; set; }
        public List<string> RemovedFixerPrograms { get; set; } = new List<string>();
    }

    // ---- sync

    public sealed class SyncLine
    {
        public int OutboxId { get; set; }
        public string Status { get; set; } = "";   // done, rejected, conflict or retry
        public string? Code { get; set; }
        public JsonElement Result { get; set; }
    }

    internal sealed class SyncAnswer
    {
        public List<SyncLine> Results { get; set; } = new List<SyncLine>();
        public MeBody? Player { get; set; }
    }
}
