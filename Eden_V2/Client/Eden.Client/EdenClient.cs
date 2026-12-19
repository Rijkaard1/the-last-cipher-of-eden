using System;
using System.Collections.Generic;
using System.Linq;
using System.Net.Http;
using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using System.Text.RegularExpressions;
using System.Threading;
using System.Threading.Tasks;
using Eden.Client.Storage;

namespace Eden.Client
{
    public sealed class EdenClientOptions
    {
        /// <summary>The address of the API with /api/v1, for example https://eden-server.onrender.com/api/v1.</summary>
        public string BaseUrl { get; set; } = "http://localhost:8080/api/v1";
        public string ClientVersion { get; set; } = "2.0.0";
        /// <summary>For tests: a handler that talks to a server in the same process.</summary>
        public HttpMessageHandler? Handler { get; set; }
        public TimeSpan RequestTimeout { get; set; } = TimeSpan.FromSeconds(15);
        /// <summary>The first call (/health) waits long, because a sleeping server needs about a minute to wake.</summary>
        public TimeSpan WakeTimeout { get; set; } = TimeSpan.FromSeconds(60);
        public Func<DateTimeOffset>? Clock { get; set; }
        /// <summary>The name that the player typed in the name box. A name box that was skipped leaves it empty: the game then makes a name such as Coder_4821.</summary>
        public string? InitialName { get; set; }
    }

    /// <summary>The answer of a read call: from the server, or the last one that was kept when the server could not be reached.</summary>
    public sealed class Cached<T> where T : class
    {
        public Cached(T value, bool fromCache, DateTimeOffset fetchedAt) { Value = value; FromCache = fromCache; FetchedAt = fetchedAt; }
        public T Value { get; }
        public bool FromCache { get; }
        public DateTimeOffset FetchedAt { get; }
    }

    /// <summary>What a run did when the server checked it.</summary>
    public sealed class SyncedRun
    {
        public Guid Id { get; set; }
        public RunResult Result { get; set; } = new RunResult();
        public string? Message { get; set; }
    }

    public sealed class SyncRefusal
    {
        public string Kind { get; set; } = "";
        public string Code { get; set; } = "";
        public string Message { get; set; } = "";
        /// <summary>The payload that was refused (for a purchase: the item code, so the game can take the item back).</summary>
        public string Payload { get; set; } = "";
    }

    public enum SyncStop { None, Offline, UpdateRequired, Banned, RateLimited, ServerFailed }

    public sealed class SyncReport
    {
        /// <summary>The server was reached.</summary>
        public bool Online { get; set; }
        public SyncStop Stopped { get; set; }
        public int? RetryAfterSeconds { get; set; }
        public int Sent { get; set; }
        public int Remaining { get; set; }
        public List<SyncedRun> Runs { get; } = new List<SyncedRun>();
        public List<SyncRefusal> Refused { get; } = new List<SyncRefusal>();
        /// <summary>Languages whose save on the server was newer: the server's save replaced the local one.</summary>
        public List<string> SaveConflicts { get; } = new List<string>();
        public List<PurchaseResult> Purchases { get; } = new List<PurchaseResult>();
        /// <summary>The name that the player chose was refused by the server; the game must ask for another.</summary>
        public bool NameRefused { get; set; }
    }

    public sealed class ConnectResult
    {
        public bool Online { get; set; }
        public bool UpdateRequired { get; set; }
        /// <summary>The server has newer questions than the game stored (call <see cref="EdenClient.DownloadQuestionsAsync"/> and then <see cref="EdenClient.SetContentVersion"/>).</summary>
        public bool ContentUpdateAvailable { get; set; }
        public ServerStatus? Status { get; set; }
        public SyncReport Sync { get; set; } = new SyncReport();
    }

    public static class NameRules
    {
        private static readonly Regex Pattern = new Regex(@"\A[A-Za-z0-9_]{3,20}\z", RegexOptions.Compiled);
        public const string Message = "Please use 3 to 20 letters, digits or underscores.";
        public static bool IsValid(string? name) => name != null && Pattern.IsMatch(name);
    }

    /// <summary>
    /// The online layer of the game. It keeps the player key and a small database on this computer, writes every result there first, and sends it to the server when the
    /// server can be reached. The server's numbers (level, XP, coins) always replace the local ones.
    /// </summary>
    public sealed class EdenClient : IDisposable
    {
        private readonly EdenClientOptions _options;
        private readonly IClientStore _store;
        private readonly EdenHttp _http;
        private readonly SemaphoreSlim _syncLock = new SemaphoreSlim(1, 1);
        private readonly Func<DateTimeOffset> _now;

        private EdenClient(EdenClientOptions options, IClientStore store)
        {
            _options = options;
            _store = store;
            _now = options.Clock ?? (() => DateTimeOffset.UtcNow);
            _http = new EdenHttp(options.BaseUrl, options.ClientVersion, options.Handler);
        }

        /// <summary>Opens the game's database. The first start makes the player key (and a name, if the name box was skipped); nothing is sent to the server yet.</summary>
        public static EdenClient Open(EdenClientOptions options, IClientStore store)
        {
            var client = new EdenClient(options, store);
            if (store.GetProfile() == null) client.NewPlayer(options.InitialName);
            return client;
        }

        // ------------------------------------------------------------------------------------------------------------------ the player on this computer
        private ProfileRow Me => _store.GetProfile()!;
        public ProfileRow Profile => _store.GetProfile()!;
        public int PendingCount => _store.OutboxCount();
        public IClientStore Store => _store;

        private void NewPlayer(string? name)
        {
            var key = Convert.ToBase64String(RandomBytes(32)).TrimEnd('=').Replace('+', '-').Replace('/', '_');
            _store.SaveProfile(new ProfileRow
            {
                PlayerKey = key, Name = NameRules.IsValid(name) ? name! : GeneratedName(), NameSynced = false, UpdatedAt = _now(),
            });
        }

        private static byte[] RandomBytes(int count)
        {
            var bytes = new byte[count];
            using (var rng = RandomNumberGenerator.Create()) rng.GetBytes(bytes);
            return bytes;
        }

        private static string GeneratedName()
        {
            var bytes = RandomBytes(4);
            return "Coder_" + (BitConverter.ToUInt32(bytes, 0) % 90000 + 10000).ToString(System.Globalization.CultureInfo.InvariantCulture);
        }

        /// <summary>Changes the name at once on this computer; the server learns it at the next sync.</summary>
        public void SetName(string name)
        {
            if (!NameRules.IsValid(name)) throw new ArgumentException(NameRules.Message, nameof(name));
            var p = Me;
            if (p.Name == name) return;
            p.Name = name; p.NameSynced = false; p.UpdatedAt = _now();
            _store.SaveProfile(p);
        }

        private void ApplyMe(MeBody me, bool takeName = true)
        {
            var p = Me;
            p.PlayerId = me.Id.ToString(); p.FriendCode = me.FriendCode; p.Username = me.HasAccount ? me.Username : null; p.Role = me.Role;
            p.Level = me.Level; p.Xp = me.Xp; p.XpForNext = me.XpForNextLevel; p.Coins = me.Coins; p.Rank = me.Rank; p.CostumeCode = me.CostumeCode;
            p.DuelRating = me.DuelRating; p.DailyStreak = me.DailyStreak; p.UnlockedModes = me.UnlockedModes.Count > 0 ? me.UnlockedModes : p.UnlockedModes;
            p.Introduced = true;
            if (takeName && p.NameSynced) p.Name = me.Name;
            if (p.Name == me.Name) p.NameSynced = true;
            p.UpdatedAt = _now();
            _store.SaveProfile(p);
        }

        // ------------------------------------------------------------------------------------------------------------------ calls
        private async Task<string> CallAsync(HttpMethod method, string path, object? body, CancellationToken ct, TimeSpan? timeout = null, bool introduce = true)
        {
            if (introduce && !Me.Introduced) await IntroduceAsync(ct).ConfigureAwait(false);
            var json = body == null ? null : body is string text ? text : Json.Write(body);
            try
            {
                return (await _http.SendAsync(method, path, Me.PlayerKey, json, timeout ?? _options.RequestTimeout, ct).ConfigureAwait(false)).Body;
            }
            catch (EdenApiException e) when (e.Code == "unknown_key" && introduce)
            {
                // the server does not know this key (a new database, or a profile deleted by the team): introduce the player again, then repeat the call once
                var p = Me; p.Introduced = false; _store.SaveProfile(p);
                await IntroduceAsync(ct).ConfigureAwait(false);
                return (await _http.SendAsync(method, path, Me.PlayerKey, json, timeout ?? _options.RequestTimeout, ct).ConfigureAwait(false)).Body;
            }
        }

        private async Task<T> CallAsync<T>(HttpMethod method, string path, object? body, CancellationToken ct) where T : class =>
            Json.Read<T>(await CallAsync(method, path, body, ct).ConfigureAwait(false));

        /// <summary>First contact (POST /me): the server makes the profile for this key, or returns the one that it has.</summary>
        private async Task IntroduceAsync(CancellationToken ct, SyncReport? report = null)
        {
            for (var attempt = 0; ; attempt++)
            {
                try
                {
                    var answer = await _http.SendAsync(HttpMethod.Post, "me", Me.PlayerKey, Json.Write(new { name = Me.Name }), _options.RequestTimeout, ct).ConfigureAwait(false);
                    ApplyMe(Json.Read<MeBody>(answer.Body), takeName: false);
                    return;
                }
                catch (EdenApiException e) when (attempt == 0 && (e.Code == "name_not_allowed" || e.Code == "validation_failed") && e.Fields != null && e.Fields.ContainsKey("name"))
                {
                    // the server refused the name: use a made-up name, and tell the game to ask the player again
                    if (report != null) report.NameRefused = true;
                    var p = Me; p.Name = GeneratedName(); p.NameSynced = false; _store.SaveProfile(p);
                }
            }
        }

        // ------------------------------------------------------------------------------------------------------------------ connect and sync
        /// <summary>
        /// The start of an online session (section 10 of the server design): /health first (a sleeping server is given up to a minute), then /status (is the game too old?
        /// are there newer questions?), then the sync of everything that waits. If the server cannot be reached the game simply goes on offline.
        /// </summary>
        public async Task<ConnectResult> ConnectAsync(CancellationToken ct = default)
        {
            var result = new ConnectResult();
            try
            {
                await _http.SendAsync(HttpMethod.Get, "health", null, null, _options.WakeTimeout, ct).ConfigureAwait(false);
                result.Status = Json.Read<ServerStatus>((await _http.SendAsync(HttpMethod.Get, "status", null, null, _options.RequestTimeout, ct).ConfigureAwait(false)).Body);
            }
            catch (EdenOfflineException) { result.Sync.Stopped = SyncStop.Offline; result.Sync.Remaining = PendingCount; return result; }
            result.Online = true;

            if (CompareVersions(_options.ClientVersion, result.Status.MinClientVersion) < 0)
            {
                result.UpdateRequired = true;
                result.Sync.Online = true; result.Sync.Stopped = SyncStop.UpdateRequired; result.Sync.Remaining = PendingCount;
                return result;
            }
            result.ContentUpdateAvailable = result.Status.ContentVersion > ContentVersion;
            result.Sync = await SyncAsync(ct).ConfigureAwait(false);
            return result;
        }

        /// <summary>The content version of the question files that the game has stored (0 when it has none).</summary>
        public int ContentVersion => int.TryParse(_store.GetMeta("content_version"), out var v) ? v : 0;

        /// <summary>The game calls this after it has stored the questions that it downloaded.</summary>
        public void SetContentVersion(int version) => _store.SetMeta("content_version", version.ToString(System.Globalization.CultureInfo.InvariantCulture));

        public static int CompareVersions(string a, string b)
        {
            Version Parse(string s) => Version.TryParse(s, out var v) ? v : new Version(0, 0);
            return Parse(a).CompareTo(Parse(b));
        }

        /// <summary>Sends the name and the results that wait, up to 20 at a time, in order. Safe to call at any time; two calls at once do not send twice.</summary>
        public async Task<SyncReport> SyncAsync(CancellationToken ct = default)
        {
            await _syncLock.WaitAsync(ct).ConfigureAwait(false);
            var report = new SyncReport();
            try
            {
                try
                {
                    if (!Me.Introduced) await IntroduceAsync(ct, report).ConfigureAwait(false);
                    if (!Me.NameSynced) await SyncNameAsync(ct, report).ConfigureAwait(false);
                    await SendOutboxAsync(report, ct).ConfigureAwait(false);
                    report.Online = true;
                }
                catch (EdenOfflineException) { report.Stopped = SyncStop.Offline; }
                catch (EdenApiException e) { Stop(report, e); report.Online = true; }
            }
            finally
            {
                report.Remaining = PendingCount;
                _syncLock.Release();
            }
            return report;
        }

        private static void Stop(SyncReport report, EdenApiException e)
        {
            switch (e.Code)
            {
                case "player_banned": report.Stopped = SyncStop.Banned; break;
                case "client_too_old": report.Stopped = SyncStop.UpdateRequired; break;
                case "rate_limited": report.Stopped = SyncStop.RateLimited; report.RetryAfterSeconds = e.RetryAfterSeconds; break;
                default: report.Stopped = SyncStop.ServerFailed; break;
            }
        }

        private async Task SyncNameAsync(CancellationToken ct, SyncReport report)
        {
            try
            {
                ApplyMe(await CallAsync<MeBody>(HttpMethod.Put, "me/name", new { name = Me.Name }, ct).ConfigureAwait(false));
            }
            catch (EdenApiException e) when (e.Code == "name_not_allowed" || (e.Code == "validation_failed" && e.Fields != null && e.Fields.ContainsKey("name")))
            {
                // keep the name that the server has; the game asks the player for another
                report.NameRefused = true;
                var theirs = await CallAsync<MeBody>(HttpMethod.Get, "me", null, ct).ConfigureAwait(false);
                var p = Me; p.Name = theirs.Name; p.NameSynced = true; _store.SaveProfile(p);
                ApplyMe(theirs);
            }
        }

        private async Task SendOutboxAsync(SyncReport report, CancellationToken ct)
        {
            while (true)
            {
                var rows = _store.PeekOutbox(20);
                if (rows.Count == 0) return;
                var body = "{\"items\":[" + string.Join(",", rows.Select(r => "{\"outboxId\":" + r.Id + ",\"kind\":\"" + r.Kind + "\",\"payload\":" + r.Payload + "}")) + "]}";
                SyncAnswer answer;
                try
                {
                    answer = Json.Read<SyncAnswer>(await CallAsync(HttpMethod.Post, "sync", body, ct).ConfigureAwait(false));
                }
                catch (EdenOfflineException) { _store.MarkAttempt(rows[0].Id, "offline"); throw; }
                if (answer.Player != null) ApplyMe(answer.Player);

                var stopHere = false;
                foreach (var line in answer.Results)
                {
                    var row = rows.FirstOrDefault(r => r.Id == line.OutboxId);
                    if (row == null) continue;
                    switch (line.Status)
                    {
                        case "done":
                            _store.RemoveOutbox(row.Id);
                            report.Sent++;
                            Done(row, line, report);
                            break;
                        case "conflict":
                            _store.RemoveOutbox(row.Id);
                            report.Sent++;
                            ConflictOfSave(row, line, report);
                            break;
                        case "rejected":
                            _store.RemoveOutbox(row.Id);
                            report.Refused.Add(new SyncRefusal { Kind = row.Kind, Code = line.Code ?? "", Message = ErrorMessages.ForCode(line.Code ?? "", 422), Payload = row.Payload });
                            if (row.Kind == "run") MarkRunRejected(row, line.Code);
                            break;
                        default:   // retry: the server failed on this line; it and the lines after it wait
                            _store.MarkAttempt(row.Id, line.Code ?? "retry");
                            report.Stopped = SyncStop.ServerFailed;
                            stopHere = true;
                            break;
                    }
                    if (stopHere) break;
                }
                if (stopHere) return;
                if (answer.Results.Count == 0) { report.Stopped = SyncStop.ServerFailed; return; }   // an answer with no result would loop for ever
            }
        }

        private void Done(OutboxRow row, SyncLine line, SyncReport report)
        {
            if (row.Kind == "run")
            {
                var result = JsonSerializer.Deserialize<RunResult>(line.Result.GetRawText(), Json.Options);
                if (result == null) return;
                report.Runs.Add(new SyncedRun { Id = result.Id, Result = result, Message = result.Verified ? null : ErrorMessages.ForRejection(result.RejectReason) });
                _store.UpdateRun(result.Id, result.Verified ? "verified" : "rejected", result.Score, result.RejectReason);
            }
            else if (row.Kind == "save")
            {
                var language = JsonDocument.Parse(row.Payload).RootElement.GetProperty("language").GetString()!;
                var save = _store.GetSave(language);
                if (save != null) { save.SyncedAt = _now(); _store.PutSave(save); }
            }
            else if (row.Kind == "purchase" && line.Result.ValueKind == JsonValueKind.Object)
            {
                var purchase = JsonSerializer.Deserialize<PurchaseResult>(line.Result.GetRawText(), Json.Options);
                if (purchase != null) report.Purchases.Add(purchase);
            }
        }

        private void ConflictOfSave(OutboxRow row, SyncLine line, SyncReport report)
        {
            // the save on the server is newer: the newer save wins, so the server's save replaces the local one
            var server = JsonSerializer.Deserialize<SaveBody>(line.Result.GetRawText(), Json.Options);
            if (server == null) return;
            _store.PutSave(new SaveRow { Language = server.Language, RegionId = server.RegionId, Bugs = server.Bugs, State = server.State.GetRawText(), UpdatedAt = server.UpdatedAt, SyncedAt = _now() });
            report.SaveConflicts.Add(server.Language);
        }

        private void MarkRunRejected(OutboxRow row, string? code)
        {
            using var doc = JsonDocument.Parse(row.Payload);
            if (doc.RootElement.TryGetProperty("id", out var id) && Guid.TryParse(id.GetString(), out var runId)) _store.UpdateRun(runId, "rejected", 0, code);
        }

        // ------------------------------------------------------------------------------------------------------------------ what the game writes
        /// <summary>Writes a finished run to the database and the outbox. It is sent at the next sync. Use this when the server is not needed for the result.</summary>
        public Guid QueueRun(RunSubmission run)
        {
            PrepareRun(run);
            _store.LogRun(new RunLogRow { Id = run.Id, Mode = run.Mode, Language = run.Language, Result = run.Result, StartedAt = run.StartedAt });
            _store.Enqueue("run", Json.Write(run), _now());
            return run.Id;
        }

        private void PrepareRun(RunSubmission run)
        {
            if (run.Id == Guid.Empty) run.Id = Guid.NewGuid();
            if (string.IsNullOrEmpty(run.ClientVersion)) run.ClientVersion = _options.ClientVersion;
            if (run.ContentVersion == null && ContentVersion > 0) run.ContentVersion = ContentVersion;
        }

        /// <summary>
        /// Sends a run now and returns what the server decided (a Duel, a class run or the Daily Challenge want the answer at once). If the server cannot be reached the run
        /// is queued and the answer is null. A run that the server refuses to read at all (validation_failed: a mistake of the game) is not queued: the exception is thrown.
        /// </summary>
        public async Task<RunResult?> SubmitRunAsync(RunSubmission run, CancellationToken ct = default)
        {
            PrepareRun(run);
            _store.LogRun(new RunLogRow { Id = run.Id, Mode = run.Mode, Language = run.Language, Result = run.Result, StartedAt = run.StartedAt });
            // the runs that were queued before this one are sent first (the order of the outbox is kept)
            if (PendingCount > 0)
            {
                _store.Enqueue("run", Json.Write(run), _now());
                var report = await SyncAsync(ct).ConfigureAwait(false);
                return report.Runs.FirstOrDefault(r => r.Id == run.Id)?.Result;
            }
            try
            {
                var result = Json.Read<RunResult>(await CallAsync(HttpMethod.Post, "runs", run, ct).ConfigureAwait(false));
                _store.UpdateRun(result.Id, result.Verified ? "verified" : "rejected", result.Score, result.RejectReason);
                if (result.Player != null) ApplyMe(result.Player);
                return result;
            }
            catch (EdenOfflineException) { _store.Enqueue("run", Json.Write(run), _now()); return null; }
            catch (EdenApiException e) when (e.Status >= 500 || e.Code == "rate_limited") { _store.Enqueue("run", Json.Write(run), _now()); return null; }
        }

        /// <summary>The Story save: written here at once, sent later. The newer save (by <c>updatedAt</c>) wins when two computers have different ones.</summary>
        public void QueueSave(string language, int regionId, int bugs, string stateJson)
        {
            var now = _now();
            _store.PutSave(new SaveRow { Language = language, RegionId = regionId, Bugs = bugs, State = stateJson, UpdatedAt = now });
            using var state = JsonDocument.Parse(stateJson);
            _store.Enqueue("save", Json.Write(new { language, regionId, bugs, state = state.RootElement.Clone(), updatedAt = now }), now);
        }

        public SaveRow? GetSave(string language) => _store.GetSave(language);

        /// <summary>Reads the saves of the server (after a login on another computer, or at the start). A save that is newer than the local one replaces it. Returns the languages that changed.</summary>
        public async Task<IReadOnlyList<string>> PullSavesAsync(CancellationToken ct = default)
        {
            var saves = Json.Read<List<SaveBody>>(await CallAsync(HttpMethod.Get, "me/saves", null, ct).ConfigureAwait(false));
            var changed = new List<string>();
            foreach (var s in saves)
            {
                var local = _store.GetSave(s.Language);
                if (local != null && local.UpdatedAt >= s.UpdatedAt) continue;
                _store.PutSave(new SaveRow { Language = s.Language, RegionId = s.RegionId, Bugs = s.Bugs, State = s.State.GetRawText(), UpdatedAt = s.UpdatedAt, SyncedAt = _now() });
                changed.Add(s.Language);
            }
            return changed;
        }

        /// <summary>An order for the shop: sent at the next sync (the game makes the id, so an order sent twice counts once). Returns the id.</summary>
        public Guid QueuePurchase(string itemCode)
        {
            var id = Guid.NewGuid();
            _store.Enqueue("purchase", Json.Write(new { clientId = id, itemCode }), _now());
            return id;
        }

        public IReadOnlyList<RunLogRow> LocalRunLog(int max = 50) => _store.RunLog(max);

        // ------------------------------------------------------------------------------------------------------------------ the account (optional)
        /// <summary>Settings, Protect my progress: adds a username and a password to this profile. Needs the server.</summary>
        public async Task AddAccountAsync(string username, string password, CancellationToken ct = default) =>
            ApplyMe(await CallAsync<MeBody>(HttpMethod.Post, "me/account", new { username, password }, ct).ConfigureAwait(false));

        /// <summary>
        /// Settings, I already have an account: this computer joins the profile of the account. If this computer already has progress the server answers
        /// <c>local_progress_exists</c> (an <see cref="EdenApiException"/>): ask the player, then call again with <paramref name="replaceLocal"/> true.
        /// </summary>
        public async Task LoginAsync(string username, string password, bool replaceLocal = false, CancellationToken ct = default)
        {
            // the game may have results that nobody has sent yet: they belong to the profile that this computer had, so with replaceLocal they are dropped
            var answer = await _http.SendAsync(HttpMethod.Post, "auth/login", Me.PlayerKey, Json.Write(new { username, password, replaceLocal }), _options.RequestTimeout, ct).ConfigureAwait(false);
            var me = Json.Read<MeBody>(answer.Body);
            if (replaceLocal) _store.ClearLocalProgress();
            var p = Me;
            p.Name = me.Name; p.NameSynced = true;
            _store.SaveProfile(p);
            ApplyMe(me);
            DropCache();
            await PullSavesAsync(ct).ConfigureAwait(false);
        }

        /// <summary>Logs out of this computer: the key of this computer leaves the profile, and the player on this computer starts again with a new key.</summary>
        public async Task LogoutAsync(CancellationToken ct = default)
        {
            await CallAsync(HttpMethod.Post, "auth/logout", null, ct).ConfigureAwait(false);
            _store.ForgetPlayer();
            NewPlayer(null);
        }

        public async Task ChangePasswordAsync(string currentPassword, string newPassword, CancellationToken ct = default) =>
            await CallAsync(HttpMethod.Put, "me/password", new { currentPassword, newPassword }, ct).ConfigureAwait(false);

        /// <summary>Delete my data: removes the profile from the server at once and completely, then forgets it here. A player with an account must give the password.</summary>
        public async Task DeleteMyDataAsync(string? password, CancellationToken ct = default)
        {
            await CallAsync(HttpMethod.Delete, "me", new { password }, ct).ConfigureAwait(false);
            _store.ForgetPlayer();
            NewPlayer(null);
        }

        /// <summary>Another player (or the same one on a new profile): every kept answer belongs to the old one, so the key of the cache changes.</summary>
        private void DropCache() => _store.SetMeta("cache_epoch", Guid.NewGuid().ToString("N"));

        // ------------------------------------------------------------------------------------------------------------------ reads (with the last answer kept for offline)
        private string CacheKey(string path) => (_store.GetMeta("cache_epoch") ?? "0") + "|" + path;

        private async Task<Cached<T>> ReadAsync<T>(string path, bool withKey, CancellationToken ct) where T : class
        {
            var key = CacheKey(path);
            try
            {
                var text = withKey
                    ? await CallAsync(HttpMethod.Get, path, null, ct).ConfigureAwait(false)
                    : (await _http.SendAsync(HttpMethod.Get, path, Me.Introduced ? Me.PlayerKey : null, null, _options.RequestTimeout, ct).ConfigureAwait(false)).Body;
                var now = _now();
                _store.PutCache(key, text, now);
                return new Cached<T>(Json.Read<T>(text), false, now);
            }
            catch (EdenOfflineException)
            {
                var kept = _store.GetCache(key, out var at);
                if (kept == null) throw;
                return new Cached<T>(Json.Read<T>(kept), true, at);
            }
        }

        /// <summary>Reads the profile from the server and replaces the local numbers (level, XP, coins, rank, modes).</summary>
        public async Task<MeBody> RefreshProfileAsync(CancellationToken ct = default)
        {
            var me = await CallAsync<MeBody>(HttpMethod.Get, "me", null, ct).ConfigureAwait(false);
            ApplyMe(me);
            return me;
        }

        public Task<Cached<Board>> GetLeaderboardAsync(string mode, string language, int? band = null, string scope = "all", CancellationToken ct = default) =>
            ReadAsync<Board>($"leaderboards/{mode}/{language}?scope={scope}" + (band.HasValue ? $"&band={band}" : ""), false, ct);

        public Task<Cached<Daily>> GetDailyAsync(string language, CancellationToken ct = default) => ReadAsync<Daily>($"daily/{language}", true, ct);
        public Task<Cached<Board>> GetDailyBoardAsync(string language, string? date = null, CancellationToken ct = default) =>
            ReadAsync<Board>($"daily/{language}/board" + (date != null ? "?date=" + date : ""), true, ct);
        public Task<Cached<FriendLists>> GetFriendsAsync(CancellationToken ct = default) => ReadAsync<FriendLists>("friends", true, ct);
        public Task<Cached<List<DuelBody>>> GetDuelsAsync(string box = "inbox", CancellationToken ct = default) => ReadAsync<List<DuelBody>>("duels?box=" + box, true, ct);
        public Task<Cached<DuelBody>> GetDuelAsync(Guid id, CancellationToken ct = default) => ReadAsync<DuelBody>("duels/" + id, true, ct);
        public Task<Cached<List<ClassInfo>>> GetClassesAsync(CancellationToken ct = default) => ReadAsync<List<ClassInfo>>("classes", true, ct);
        public Task<Cached<ClassInfo>> GetClassAsync(Guid id, CancellationToken ct = default) => ReadAsync<ClassInfo>("classes/" + id, true, ct);
        public Task<Cached<ClassResults>> GetClassResultsAsync(Guid id, CancellationToken ct = default) => ReadAsync<ClassResults>($"classes/{id}/results", true, ct);
        public Task<Cached<HistoryPage>> GetHistoryAsync(string? cursor = null, CancellationToken ct = default) =>
            ReadAsync<HistoryPage>("me/history" + (cursor != null ? "?cursor=" + Uri.EscapeDataString(cursor) : ""), true, ct);
        public Task<Cached<Stats>> GetStatsAsync(string language, CancellationToken ct = default) => ReadAsync<Stats>("me/stats?language=" + language, true, ct);
        public Task<Cached<List<Achievement>>> GetAchievementsAsync(CancellationToken ct = default) => ReadAsync<List<Achievement>>("me/achievements", true, ct);
        public Task<Cached<List<ShopItem>>> GetShopAsync(CancellationToken ct = default) => ReadAsync<List<ShopItem>>("shop", true, ct);
        public Task<Cached<List<InventoryItem>>> GetInventoryAsync(CancellationToken ct = default) => ReadAsync<List<InventoryItem>>("me/inventory", true, ct);

        /// <summary>The questions of a language that are newer than <paramref name="since"/>. The game writes them to its files and then calls <see cref="SetContentVersion"/>.</summary>
        public async Task<ContentSlice> DownloadQuestionsAsync(string language, int since = 0, CancellationToken ct = default) =>
            Json.Read<ContentSlice>((await _http.SendAsync(HttpMethod.Get, $"content/questions/{language}?since={since}", null, null, _options.RequestTimeout, ct).ConfigureAwait(false)).Body);

        // ------------------------------------------------------------------------------------------------------------------ actions that need the server
        public Task SendFriendRequestAsync(string friendCode, CancellationToken ct = default) => CallAsync(HttpMethod.Post, "friends", new { friendCode }, ct);
        public Task AcceptFriendAsync(string friendCode, CancellationToken ct = default) => CallAsync(HttpMethod.Post, $"friends/{friendCode}/accept", null, ct);
        public Task RemoveFriendAsync(string friendCode, CancellationToken ct = default) => CallAsync(HttpMethod.Delete, $"friends/{friendCode}", null, ct);
        public Task BlockPlayerAsync(string friendCode, CancellationToken ct = default) => CallAsync(HttpMethod.Post, $"friends/{friendCode}/block", null, ct);

        /// <summary>A Duel against a friend, or against the ghost of Rook (no friend code). The answer holds the 10 questions.</summary>
        public Task<DuelBody> CreateDuelAsync(string language, int band, string? opponentFriendCode = null, CancellationToken ct = default) =>
            CallAsync<DuelBody>(HttpMethod.Post, "duels", new { language, band, opponentFriendCode }, ct);
        public Task DeclineDuelAsync(Guid id, CancellationToken ct = default) => CallAsync(HttpMethod.Delete, "duels/" + id, null, ct);

        public Task<ClassInfo> CreateClassAsync(ClassCreate create, CancellationToken ct = default) => CallAsync<ClassInfo>(HttpMethod.Post, "classes", create, ct);
        public Task<ClassInfo> JoinClassAsync(string code, CancellationToken ct = default) => CallAsync<ClassInfo>(HttpMethod.Post, "classes/join", new { code }, ct);
        public Task CloseClassAsync(Guid id, CancellationToken ct = default) => CallAsync(HttpMethod.Post, $"classes/{id}/close", null, ct);
        public Task LeaveClassAsync(Guid id, CancellationToken ct = default) => CallAsync(HttpMethod.Delete, $"classes/{id}/members/me", null, ct);
        public async Task<string> ExportClassCsvAsync(Guid id, CancellationToken ct = default) => await CallAsync(HttpMethod.Get, $"classes/{id}/export", null, ct).ConfigureAwait(false);

        public async Task BecomeTeacherAsync(string code, CancellationToken ct = default) => ApplyMe(await CallAsync<MeBody>(HttpMethod.Post, "me/teacher", new { code }, ct).ConfigureAwait(false));
        public async Task WearCostumeAsync(string? costumeCode, CancellationToken ct = default) => ApplyMe(await CallAsync<MeBody>(HttpMethod.Put, "me/profile", new { costumeCode }, ct).ConfigureAwait(false));

        // ------------------------------------------------------------------------------------------------------------------ settings
        public string? GetSetting(string key) => _store.GetSetting(key);
        public void SetSetting(string key, string value) => _store.SetSetting(key, value);

        public void Dispose()
        {
            _http.Dispose();
            _syncLock.Dispose();
        }
    }
}
