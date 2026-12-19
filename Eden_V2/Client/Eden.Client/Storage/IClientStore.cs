using System;
using System.Collections.Generic;

namespace Eden.Client.Storage
{
    /// <summary>The profile on this computer (one row). The player key is the only secret.</summary>
    public sealed class ProfileRow
    {
        public string PlayerKey { get; set; } = "";
        public string? PlayerId { get; set; }
        public string? FriendCode { get; set; }
        public string Name { get; set; } = "";
        /// <summary>False while a new name has not yet reached the server.</summary>
        public bool NameSynced { get; set; }
        /// <summary>True after the server has accepted the first contact (POST /me).</summary>
        public bool Introduced { get; set; }
        public string? Username { get; set; }
        public string Role { get; set; } = "player";
        public int Level { get; set; } = 1;
        public int Xp { get; set; }
        public int XpForNext { get; set; } = 100;
        public int Coins { get; set; }
        public string Rank { get; set; } = "Beginner";
        public string? CostumeCode { get; set; }
        public int DuelRating { get; set; } = 1000;
        public int DailyStreak { get; set; }
        public List<string> UnlockedModes { get; set; } = new List<string> { "story", "practice", "daily", "class" };
        public DateTimeOffset UpdatedAt { get; set; }
        public bool HasAccount => Username != null;
    }

    public sealed class OutboxRow
    {
        public long Id { get; set; }
        public string Kind { get; set; } = "";
        public string Payload { get; set; } = "";
        public DateTimeOffset CreatedAt { get; set; }
        public int Attempts { get; set; }
        public string? LastError { get; set; }
    }

    public sealed class SaveRow
    {
        public string Language { get; set; } = "";
        public int RegionId { get; set; }
        public int Bugs { get; set; }
        /// <summary>JSON.</summary>
        public string State { get; set; } = "{}";
        public DateTimeOffset UpdatedAt { get; set; }
        public DateTimeOffset? SyncedAt { get; set; }
    }

    public sealed class RunLogRow
    {
        public Guid Id { get; set; }
        public string Mode { get; set; } = "";
        public string Language { get; set; } = "";
        public string Result { get; set; } = "";
        public int Score { get; set; }
        public DateTimeOffset StartedAt { get; set; }
        /// <summary>pending (not yet checked by the server), verified or rejected.</summary>
        public string State { get; set; } = "pending";
        public string? Reason { get; set; }
    }

    /// <summary>
    /// Everything that the game keeps on its own computer. One implementation (SQLite) is written; the interface is there so that only that file changes if SQLite
    /// is hard to use in Unity. The calls are short and synchronous.
    /// </summary>
    public interface IClientStore : IDisposable
    {
        ProfileRow? GetProfile();
        void SaveProfile(ProfileRow profile);

        long Enqueue(string kind, string payloadJson, DateTimeOffset now);
        IReadOnlyList<OutboxRow> PeekOutbox(int max);
        int OutboxCount();
        void RemoveOutbox(long id);
        void MarkAttempt(long id, string error);
        void ClearOutbox();

        void LogRun(RunLogRow row);
        void UpdateRun(Guid id, string state, int score, string? reason);
        IReadOnlyList<RunLogRow> RunLog(int max);

        SaveRow? GetSave(string language);
        IReadOnlyList<SaveRow> Saves();
        void PutSave(SaveRow save);

        string? GetCache(string key, out DateTimeOffset fetchedAt);
        void PutCache(string key, string json, DateTimeOffset fetchedAt);

        string? GetMeta(string key);
        void SetMeta(string key, string value);

        string? GetSetting(string key);
        void SetSetting(string key, string value);

        /// <summary>Drops what this computer has played (the saves, the outbox, the run log and the kept answers), but keeps the key and the settings.</summary>
        void ClearLocalProgress();

        /// <summary>Forgets the player on this computer: the profile, the saves, the outbox, the log and the cache. The settings stay.</summary>
        void ForgetPlayer();
    }
}
