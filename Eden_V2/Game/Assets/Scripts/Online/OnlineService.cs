using System;
using System.Linq;
using System.Net.Http;
using System.Threading.Tasks;
using Eden.Client;
using Eden.Client.Storage;

namespace Eden.Game
{
    public enum OnlineState { NotTried, Connecting, Online, Offline, UpdateRequired, Banned }

    /// <summary>
    /// The game's side of Eden.Client: opens the small database, connects when it can, and sends a finished run. The player never waits for the server: a run is written to
    /// the database first, and what the server answers (the real score) is shown when it arrives.
    /// </summary>
    public sealed class OnlineService : IDisposable
    {
        private readonly EdenClient _client;

        public OnlineService(string databasePath, string baseUrl, HttpMessageHandler? handler = null, string clientVersion = "2.0.0")
        {
            _client = EdenClient.Open(new EdenClientOptions { BaseUrl = baseUrl, ClientVersion = clientVersion, Handler = handler, WakeTimeout = TimeSpan.FromSeconds(60) }, new SqliteClientStore(databasePath));
        }

        public EdenClient Client => _client;
        public OnlineState State { get; private set; } = OnlineState.NotTried;
        public event Action? Changed;

        /// <summary>The line that the screen shows in the corner.</summary>
        public string StatusText => State switch
        {
            OnlineState.Connecting => "Connecting to the server...",
            OnlineState.Online => $"Online: {_client.Profile.Name}  (friend code {Format(_client.Profile.FriendCode)})",
            OnlineState.Offline => $"Offline: {_client.PendingCount} result(s) will be sent later.",
            OnlineState.UpdateRequired => "Please update the game to play online.",
            OnlineState.Banned => "This player has been banned.",
            _ => "",
        };

        private static string Format(string? code) => code is { Length: 8 } ? code.Substring(0, 4) + "-" + code.Substring(4) : (code ?? "");

        private void Set(OnlineState state) { State = state; Changed?.Invoke(); }

        public async Task ConnectAsync()
        {
            Set(OnlineState.Connecting);
            try
            {
                var result = await _client.ConnectAsync().ConfigureAwait(true);
                if (!result.Online) Set(OnlineState.Offline);
                else if (result.UpdateRequired) Set(OnlineState.UpdateRequired);
                else if (result.Sync.Stopped == SyncStop.Banned) Set(OnlineState.Banned);
                else Set(result.Sync.Stopped == SyncStop.Offline ? OnlineState.Offline : OnlineState.Online);
            }
            catch (Exception) { Set(OnlineState.Offline); throw; }
        }

        /// <summary>Writes the run to the database, then tries to send it. Returns what the server decided, or null when it could not be reached (the run stays in the outbox).</summary>
        public async Task<RunResult?> SendRunAsync(RunSubmission run)
        {
            _client.QueueRun(run);
            try
            {
                var report = await _client.SyncAsync().ConfigureAwait(true);
                Set(report.Online ? OnlineState.Online : OnlineState.Offline);
                return report.Runs.FirstOrDefault(r => r.Id == run.Id)?.Result;
            }
            catch (Exception) { Set(OnlineState.Offline); return null; }
        }

        public void Dispose() { _client.Dispose(); _client.Store.Dispose(); }
    }
}
