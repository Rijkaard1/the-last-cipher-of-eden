using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using Microsoft.Data.Sqlite;

namespace Eden.Client.Storage
{
    /// <summary>The small database of the game in a SQLite file (<c>client_schema.sql</c>). One connection, used by one call at a time.</summary>
    public sealed class SqliteClientStore : IClientStore
    {
        private readonly SqliteConnection _db;
        private readonly object _lock = new object();

        /// <param name="path">The file, or <c>:memory:</c> (for tests: the database is gone when the store is disposed).</param>
        static SqliteClientStore() => SQLitePCL.Batteries_V2.Init();

        public SqliteClientStore(string path)
        {
            var isNew = path == ":memory:" || !File.Exists(path);
            _db = new SqliteConnection(new SqliteConnectionStringBuilder { DataSource = path, Mode = SqliteOpenMode.ReadWriteCreate }.ToString());
            _db.Open();
            Exec("PRAGMA foreign_keys = ON;");
            if (path != ":memory:") Exec("PRAGMA journal_mode = WAL;");   // a crash in the middle of a write does not damage the file
            if (isNew || Scalar("SELECT count(*) FROM sqlite_master WHERE name = 'meta'") == 0) Exec(ClientSchema.Sql);
        }

        private static string Time(DateTimeOffset t) => t.ToString("o", CultureInfo.InvariantCulture);
        private static DateTimeOffset ParseTime(string s) => DateTimeOffset.Parse(s, CultureInfo.InvariantCulture, DateTimeStyles.RoundtripKind);

        private void Exec(string sql, params (string, object?)[] args)
        {
            using var cmd = Command(sql, args);
            cmd.ExecuteNonQuery();
        }

        private long Scalar(string sql, params (string, object?)[] args)
        {
            using var cmd = Command(sql, args);
            return Convert.ToInt64(cmd.ExecuteScalar(), CultureInfo.InvariantCulture);
        }

        private SqliteCommand Command(string sql, (string, object?)[] args)
        {
            var cmd = _db.CreateCommand();
            cmd.CommandText = sql;
            foreach (var (name, value) in args) cmd.Parameters.AddWithValue(name, value ?? DBNull.Value);
            return cmd;
        }

        // ---- profile
        public ProfileRow? GetProfile()
        {
            lock (_lock)
            {
                using var cmd = Command("SELECT player_key, player_id, friend_code, name, name_synced, introduced, username, role, level, xp, xp_for_next, coins, rank, costume_code, duel_rating, daily_streak, unlocked_modes, updated_at FROM profile WHERE id = 1", new (string, object?)[0]);
                using var r = cmd.ExecuteReader();
                if (!r.Read()) return null;
                return new ProfileRow
                {
                    PlayerKey = r.GetString(0), PlayerId = r.IsDBNull(1) ? null : r.GetString(1), FriendCode = r.IsDBNull(2) ? null : r.GetString(2), Name = r.GetString(3),
                    NameSynced = r.GetInt32(4) == 1, Introduced = r.GetInt32(5) == 1, Username = r.IsDBNull(6) ? null : r.GetString(6), Role = r.GetString(7),
                    Level = r.GetInt32(8), Xp = r.GetInt32(9), XpForNext = r.GetInt32(10), Coins = r.GetInt32(11), Rank = r.GetString(12), CostumeCode = r.IsDBNull(13) ? null : r.GetString(13),
                    DuelRating = r.GetInt32(14), DailyStreak = r.GetInt32(15), UnlockedModes = new List<string>(r.GetString(16).Split(new[] { ',' }, StringSplitOptions.RemoveEmptyEntries)),
                    UpdatedAt = ParseTime(r.GetString(17)),
                };
            }
        }

        public void SaveProfile(ProfileRow p)
        {
            lock (_lock)
                Exec(@"INSERT INTO profile (id, player_key, player_id, friend_code, name, name_synced, introduced, username, role, level, xp, xp_for_next, coins, rank, costume_code, duel_rating, daily_streak, unlocked_modes, updated_at)
                       VALUES (1, @key, @pid, @fc, @name, @ns, @intro, @user, @role, @level, @xp, @next, @coins, @rank, @costume, @rating, @streak, @modes, @at)
                       ON CONFLICT (id) DO UPDATE SET player_key = @key, player_id = @pid, friend_code = @fc, name = @name, name_synced = @ns, introduced = @intro, username = @user, role = @role,
                           level = @level, xp = @xp, xp_for_next = @next, coins = @coins, rank = @rank, costume_code = @costume, duel_rating = @rating, daily_streak = @streak, unlocked_modes = @modes, updated_at = @at",
                    ("@key", p.PlayerKey), ("@pid", p.PlayerId), ("@fc", p.FriendCode), ("@name", p.Name), ("@ns", p.NameSynced ? 1 : 0), ("@intro", p.Introduced ? 1 : 0), ("@user", p.Username),
                    ("@role", p.Role), ("@level", p.Level), ("@xp", p.Xp), ("@next", p.XpForNext), ("@coins", p.Coins), ("@rank", p.Rank), ("@costume", p.CostumeCode),
                    ("@rating", p.DuelRating), ("@streak", p.DailyStreak), ("@modes", string.Join(",", p.UnlockedModes)), ("@at", Time(p.UpdatedAt)));
        }

        // ---- outbox
        public long Enqueue(string kind, string payloadJson, DateTimeOffset now)
        {
            lock (_lock)
            {
                Exec("INSERT INTO outbox (kind, payload, created_at) VALUES (@k, @p, @t)", ("@k", kind), ("@p", payloadJson), ("@t", Time(now)));
                return Scalar("SELECT last_insert_rowid()");
            }
        }

        public IReadOnlyList<OutboxRow> PeekOutbox(int max)
        {
            lock (_lock)
            {
                var list = new List<OutboxRow>();
                using var cmd = Command("SELECT id, kind, payload, created_at, attempts, last_error FROM outbox ORDER BY id LIMIT @max", new (string, object?)[] { ("@max", max) });
                using var r = cmd.ExecuteReader();
                while (r.Read())
                    list.Add(new OutboxRow { Id = r.GetInt64(0), Kind = r.GetString(1), Payload = r.GetString(2), CreatedAt = ParseTime(r.GetString(3)), Attempts = r.GetInt32(4), LastError = r.IsDBNull(5) ? null : r.GetString(5) });
                return list;
            }
        }

        public int OutboxCount() { lock (_lock) return (int)Scalar("SELECT count(*) FROM outbox"); }
        public void RemoveOutbox(long id) { lock (_lock) Exec("DELETE FROM outbox WHERE id = @id", ("@id", id)); }
        public void MarkAttempt(long id, string error) { lock (_lock) Exec("UPDATE outbox SET attempts = attempts + 1, last_error = @e WHERE id = @id", ("@id", id), ("@e", error)); }
        public void ClearOutbox() { lock (_lock) Exec("DELETE FROM outbox"); }

        // ---- run log
        public void LogRun(RunLogRow row)
        {
            lock (_lock)
                Exec(@"INSERT INTO run_log (id, mode, language, result, score, started_at, state, reason) VALUES (@id, @m, @l, @r, @s, @t, @st, @re)
                       ON CONFLICT (id) DO NOTHING",
                    ("@id", row.Id.ToString()), ("@m", row.Mode), ("@l", row.Language), ("@r", row.Result), ("@s", row.Score), ("@t", Time(row.StartedAt)), ("@st", row.State), ("@re", row.Reason));
        }

        public void UpdateRun(Guid id, string state, int score, string? reason)
        {
            lock (_lock) Exec("UPDATE run_log SET state = @st, score = @s, reason = @re WHERE id = @id", ("@id", id.ToString()), ("@st", state), ("@s", score), ("@re", reason));
        }

        public IReadOnlyList<RunLogRow> RunLog(int max)
        {
            lock (_lock)
            {
                var list = new List<RunLogRow>();
                using var cmd = Command("SELECT id, mode, language, result, score, started_at, state, reason FROM run_log ORDER BY started_at DESC, id LIMIT @max", new (string, object?)[] { ("@max", max) });
                using var r = cmd.ExecuteReader();
                while (r.Read())
                    list.Add(new RunLogRow { Id = Guid.Parse(r.GetString(0)), Mode = r.GetString(1), Language = r.GetString(2), Result = r.GetString(3), Score = r.GetInt32(4), StartedAt = ParseTime(r.GetString(5)), State = r.GetString(6), Reason = r.IsDBNull(7) ? null : r.GetString(7) });
                return list;
            }
        }

        // ---- saves
        public SaveRow? GetSave(string language)
        {
            lock (_lock)
            {
                foreach (var s in ReadSaves("WHERE language = @l", ("@l", language))) return s;
                return null;
            }
        }

        public IReadOnlyList<SaveRow> Saves() { lock (_lock) return ReadSaves(""); }

        private List<SaveRow> ReadSaves(string where, params (string, object?)[] args)
        {
            var list = new List<SaveRow>();
            using var cmd = Command("SELECT language, region_id, bugs, state, updated_at, synced_at FROM saves " + where + " ORDER BY language", args);
            using var r = cmd.ExecuteReader();
            while (r.Read())
                list.Add(new SaveRow { Language = r.GetString(0), RegionId = r.GetInt32(1), Bugs = r.GetInt32(2), State = r.GetString(3), UpdatedAt = ParseTime(r.GetString(4)), SyncedAt = r.IsDBNull(5) ? (DateTimeOffset?)null : ParseTime(r.GetString(5)) });
            return list;
        }

        public void PutSave(SaveRow s)
        {
            lock (_lock)
                Exec(@"INSERT INTO saves (language, region_id, bugs, state, updated_at, synced_at) VALUES (@l, @r, @b, @s, @u, @y)
                       ON CONFLICT (language) DO UPDATE SET region_id = @r, bugs = @b, state = @s, updated_at = @u, synced_at = @y",
                    ("@l", s.Language), ("@r", s.RegionId), ("@b", s.Bugs), ("@s", s.State), ("@u", Time(s.UpdatedAt)), ("@y", s.SyncedAt.HasValue ? Time(s.SyncedAt.Value) : null));
        }

        // ---- cache, meta, settings
        public string? GetCache(string key, out DateTimeOffset fetchedAt)
        {
            lock (_lock)
            {
                using var cmd = Command("SELECT json, fetched_at FROM cache WHERE key = @k", new (string, object?)[] { ("@k", key) });
                using var r = cmd.ExecuteReader();
                if (!r.Read()) { fetchedAt = default; return null; }
                fetchedAt = ParseTime(r.GetString(1));
                return r.GetString(0);
            }
        }

        public void PutCache(string key, string json, DateTimeOffset fetchedAt)
        {
            lock (_lock)
                Exec("INSERT INTO cache (key, json, fetched_at) VALUES (@k, @j, @t) ON CONFLICT (key) DO UPDATE SET json = @j, fetched_at = @t", ("@k", key), ("@j", json), ("@t", Time(fetchedAt)));
        }

        public string? GetMeta(string key) => GetKeyValue("meta", key);
        public void SetMeta(string key, string value) => SetKeyValue("meta", key, value);
        public string? GetSetting(string key) => GetKeyValue("settings", key);
        public void SetSetting(string key, string value) => SetKeyValue("settings", key, value);

        private string? GetKeyValue(string table, string key)
        {
            lock (_lock)
            {
                using var cmd = Command("SELECT value FROM " + table + " WHERE key = @k", new (string, object?)[] { ("@k", key) });
                var value = cmd.ExecuteScalar();
                return value == null || value is DBNull ? null : (string)value;
            }
        }

        private void SetKeyValue(string table, string key, string value)
        {
            lock (_lock) Exec("INSERT INTO " + table + " (key, value) VALUES (@k, @v) ON CONFLICT (key) DO UPDATE SET value = @v", ("@k", key), ("@v", value));
        }

        public void ClearLocalProgress()
        {
            lock (_lock) { Exec("DELETE FROM saves"); Exec("DELETE FROM outbox"); Exec("DELETE FROM run_log"); Exec("DELETE FROM cache"); }
        }

        public void ForgetPlayer()
        {
            lock (_lock)
            {
                Exec("DELETE FROM profile"); Exec("DELETE FROM saves"); Exec("DELETE FROM outbox"); Exec("DELETE FROM run_log"); Exec("DELETE FROM cache");
                Exec("DELETE FROM meta WHERE key <> 'client_schema_version'");
            }
        }

        public void Dispose() { lock (_lock) _db.Dispose(); }
    }
}
