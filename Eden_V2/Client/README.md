# Client

The online layer of the game (phase 3 of `../V2_Track.md`): `Eden.Client`, a plain C# library (.NET Standard 2.1, C# 9, no Unity code) that the 3D game will use unchanged.
It keeps the player key and a small database on the computer, writes every result there first, and sends it to the server when the server can be reached.
The screens (name box, Settings, profile page, board screens) are built in phase 4, in the 3D game, on top of this library.

| Path | What it is |
|------|------------|
| `Eden.Client/EdenClient.cs` | The one class that the game uses: first start, connect, sync, the account, cloud save, reads, friends, Duels, classes |
| `Eden.Client/EdenHttp.cs` | The calls on the wire: headers, time limits, and the turning of a failure into an offline or an API error |
| `Eden.Client/Errors.cs` | `EdenApiException`, `EdenOfflineException`, and the formal English sentence for every code of the server and every reason for the rejection of a run |
| `Eden.Client/Models.cs` | The answers of the server and the run that the game sends (plain classes, so Unity can read them) |
| `Eden.Client/Storage/` | `IClientStore`, `SqliteClientStore` and `ClientSchema.cs` (the small database, as C# text: Unity does not carry files inside a library) |
| `Eden.Client/Plugins/` | The DLLs that Unity needs (System.Text.Json, Microsoft.Data.Sqlite, SQLitePCLRaw, and the native SQLite for Windows in `x86_64`) |
| `Eden.Client/package.json`, `Eden.Client.asmdef`, `Directory.Build.props` | Unity reads this folder as the package `com.eden.client`; `bin` and `obj` of a normal build go to `Eden_V2/.build` so that Unity does not compile their files |
| `Eden.Client.Tests/` | 36 tests: 12 need nothing, 24 run the client against the real server (the same program that Render runs) in the same process |

## How the game uses it

```csharp
var client = EdenClient.Open(new EdenClientOptions { BaseUrl = "https://<name>.onrender.com/api/v1", InitialName = nameFromTheNameBox }, new SqliteClientStore(pathOfTheFile));

var connect = await client.ConnectAsync();        // /health (up to 60 s), /status, then everything that waits is sent; never throws when offline
if (connect.UpdateRequired) { /* show: please update the game */ }
if (connect.ContentUpdateAvailable) { var slice = await client.DownloadQuestionsAsync("python", client.ContentVersion); /* write the files */ client.SetContentVersion(slice.ContentVersion); }

client.QueueRun(run);                              // a finished run: written at once, sent at the next sync
var result = await client.SubmitRunAsync(run);     // a Duel, a class run or the Daily Challenge: the answer at once (null if it had to wait)
client.QueueSave("python", regionId, bugs, stateJson);   // cloud save; the newer save wins
var board = await client.GetLeaderboardAsync("survival", "python");   // board.FromCache is true when the server could not be reached
```

- **Offline first.** Nothing the player does needs the server. `ConnectAsync`/`SyncAsync` can be called at any time; two calls at once do not send twice.
- **The server's numbers win.** After every sync the level, XP, coins, rank and unlocked modes of the profile are the server's. The game never tells the server a score: it sends answers, and the server replays them with the same `Eden.Core` rules.
- **A run is safe to send twice** (it has an id made by the game). A sync that dies in the middle is repeated and the server gives the same answers.
- **If the server has forgotten the player** (a new database), the client introduces the key again and sends the results.
- **A name that the server refuses** is reported (`NameRefused`) so that the game asks again; the game keeps working with a made-up name (`Coder_48213`).
- **A purchase the shop refuses** comes back in `SyncReport.Refused` with the payload, so the game takes the item back.
- **The account is optional.** `AddAccountAsync` (Protect my progress), `LoginAsync` (I already have an account; `local_progress_exists` asks before the progress of this computer is replaced), `LogoutAsync`, `ChangePasswordAsync`, `DeleteMyDataAsync`.
- **The player key** is made on the first start (256 random bits) and lives only in the SQLite file. It is sent only in the `Authorization` header, never in an address or a log. The password is never stored.
- **Formal English.** Every message that the player may read (`Exception.Message`, `SyncedRun.Message`) is formal English with no contractions.

## Tests

```powershell
cd Eden_V2\Client
dotnet test EdenClient.sln                         # 12 tests run, 24 are skipped without a database
$env:EDEN_TEST_DB = "Host=127.0.0.1;Port=54329;Username=postgres;Password=postgres;Database=postgres;Pooling=false;SSL Mode=Disable"
dotnet test EdenClient.sln                         # all 36 (the tests rebuild the schema "public": use a database made for the tests; PGlite from Server/tests/pgtest works)
```

## Inside Unity (checked on 19 December 2026)

The library compiles in Unity 6000.6.9f1 and works there: SQLite (the native `e_sqlite3.dll`, SQLite 3.53), System.Text.Json and HTTP all run in the Editor and in the built Windows game (Mono). The game of phase 4 sent a run to the real server through it (see `../Game/README.md`). Two points to remember: **do not wait for a task on the main thread of Unity** (`task.Wait()` blocks the continuation that Unity wants to run there; use `await`, or `Task.Run`), and the DLLs of `Plugins` are the netstandard2.0 builds, copied by hand from the NuGet packages; if the versions in `Eden.Client.csproj` change, copy them again.

## Risks that were for phase 4 (Unity)

- **SQLite in Unity.** The library uses `Microsoft.Data.Sqlite.Core` with the native SQLite of `SQLitePCLRaw.bundle_e_sqlite3` 3.x (the 2.1.x bundle has SQLite older than 3.50.2: CVE-2025-6965). Unity needs the native library for Windows in `Assets/Plugins`. All storage is behind `IClientStore`, so if this gives trouble only `SqliteClientStore` changes.
- **System.Text.Json in Unity.** It is a NuGet package (with dependencies), not part of Unity; use NuGetForUnity, or copy the DLLs. All JSON is in `Json` (EdenHttp.cs) and the models, so a change to Newtonsoft is small.
- **Not run in Unity yet.** The tests run on .NET 10. A first build inside the Unity project is the first task of phase 4.
