# Deployment, operation and demonstration of the server

For the team. The design is in `../Design/Eden_V2_Server_Design.pdf` (sections 15, 16 and 18). **Nothing is deployed yet**: no Render resource exists,
and the Dockerfile has never been built (Docker is not installed on the development computer). What *was* checked: `dotnet publish` gives the same folder that the
Dockerfile copies (the program, `migrations/` with the five database scripts, `content/` with the question files), and that published program ran against a real PostgreSQL
(start-up, scripts, import, all calls, the load test below). So the first deploy is expected to work, but the first build on Render is the real test.

## 1. First deploy to Render

1. Put the project in a git repository on GitHub (the root of the repository is the folder that holds `Eden_V2`; `render.yaml` uses paths that start with `Eden_V2/`).
   Copy `Eden_V2/Server/render.yaml` to the **root** of the repository (Render looks for it there) or paste its two resources in the dashboard.
2. In the Render dashboard: **New, Blueprint**, choose the repository. Render creates the database `eden-db` and the web service `eden-server`.
   The setting `ConnectionStrings__Default` is filled from the database by the Blueprint; it is the only secret and is in no file.
3. Wait for the build (the first one takes several minutes). Then open `https://<name>.onrender.com/api/v1/health`: it must answer `{"status":"ok"}`.
   `/api/v1/health/db` answers `ok` only when the database answers; `/api/v1/status` shows the content version and the released languages.
4. The server applies the database scripts and imports the question files by itself when it starts (the logs say `Content version 1 ...`).
5. **The first administrator.** Nobody can be made an administrator by a call. The administrator opens the game (or calls `POST /me`) once, reads the friend code on the profile page,
   and the team runs one statement on the database (Render dashboard, the database, *Connect*, then any SQL client):
   `UPDATE players SET role = 'admin' WHERE friend_code = 'THE_CODE';`
   An administrator is a player like the others: keep the key of that player in a file that is not in git. (Names with the words *admin*, *staff*, *eden* and some others are refused for players.)
6. Release the languages that are ready: put them in `Content/manifest.json` under `releasedLanguages` and deploy again. Until then a language gets 422 `language_not_released`.

Environment variables of the web service (all have a default except the database):

| Variable | Meaning |
|----------|---------|
| `ConnectionStrings__Default` | The database (a Npgsql text or the `postgresql://` URL that Render gives). Without it the server starts, `/health` answers and every other call answers 503 |
| `Game__MinClientVersion` | Games older than this get 426 (default 2.0.0) |
| `Game__UnlockAll` | `true` opens every mode and every language for a demonstration. **False for real players** |
| `Database__MigrateOnStart`, `Content__ImportOnStart` | Both true by default |
| `RateLimits__...` | The limits of section 15.1 of the design (`ProfileCreatePerHour`, `AccountPerHour`, `LoginPerMinute`, `LoginFailuresPer10Minutes`, `UnknownKeyPerMinute`, `RunsPerMinute`, `PlayerPerMinute`, `AnonymousPerMinute`, `FriendRequestsPerDay`, `WrongClassCodesPer10Minutes`) |

The limits are kept in the memory of one server, so the service must run as **one instance** (the free plan does).
Render puts its own proxy in front of the server; the server reads the address of the player from `X-Forwarded-For` for the limits.

## 2. Free-plan facts to check on the day (from the design, section 16.2)

- The free web service sleeps after 15 minutes without a call and needs about a minute to wake. The game shows *Connecting...* and plays offline.
- The free database expires 30 days after it is created (14 days of grace) and holds 1 GB. **Before real players and before the demonstration**, move it to a paid plan,
  or take a backup (section 4) and make a new database from it. Check Render's current rules: they change.

## 3. Checks that run without a server

```powershell
cd Eden_V2\Server
dotnet test EdenServer.sln                 # 140 tests of the Core and 117 of the server (the other 124 are skipped without a database)
```

With a database (a real PostgreSQL, or the small PGlite server in `tests/pgtest`), all server tests run, including the security tests and the backup tests:

```powershell
$env:EDEN_TEST_DB = "Host=127.0.0.1;Port=5432;Username=postgres;Password=...;Database=eden_test;Pooling=false;SSL Mode=Disable"
$env:EDEN_TEST_DB_REAL = "true"            # only for a real PostgreSQL (not PGlite): it also runs the 4 backup tests
dotnet test EdenServer.sln                 # the tests DROP and rebuild the schema "public": use an empty database made for the tests
```

Result on 19 December 2026: all 241 server tests pass on a real PostgreSQL 19; 237 pass on PGlite (the 4 backup tests are skipped there).

PGlite serves one connection at a time. It is good enough for the call tests, but **not** for concurrent work (calls that overlap give 503 there). The load test and any test of
locks need a real PostgreSQL.

## 4. Backup and restore (no `pg_dump` needed)

```powershell
$env:ConnectionStrings__Default = "<the External Database URL of Render>"
dotnet run --project Eden_V2\Server\tools\Eden.Tools.Backup -- backup --out eden_2026-12-19.zip   # one consistent snapshot; the game can go on
dotnet run --project Eden_V2\Server\tools\Eden.Tools.Backup -- inspect --in eden_2026-12-19.zip   # what is in it
```

**Restore** (a new or damaged database): start the server once on the empty database (it builds the tables), stop it, then

```powershell
dotnet run --project Eden_V2\Server\tools\Eden.Tools.Backup -- restore --in eden_2026-12-19.zip            # shows the target and refuses
dotnet run --project Eden_V2\Server\tools\Eden.Tools.Backup -- restore --in eden_2026-12-19.zip --yes      # EMPTIES the tables and loads the file; all or nothing
```

- The file has names, hashes of keys and hashes of passwords of every player: **private, never in git** (`ops/.gitignore` already ignores `*.zip`).
- Players use their own keys after a restore; nothing has to be sent to them. Anything done after the backup is lost.
- The restore refuses a database that has not applied all the scripts of the backup, or whose tables differ.
- Rehearse it once: back up, restore into a test database, start the server on it, play a run.
- The question bank can also be rebuilt from `Content/` alone: an empty database plus the server's start-up gives the questions and the fixed data. Only the players' data needs the backup.

Runs are kept for two years (section 15.2). From time to time, after a backup: `psql "$DATABASE_URL" -f ops/purge_old_runs.sql` (the statistics, XP, coins and achievements stay; the boards lose entries that point to old runs).

## 5. Load test

```powershell
cd Eden_V2\Server\loadtest
$env:BASE = "https://<name>.onrender.com/api/v1"     # a TEST server: the test makes hundreds of players
$env:RUNS_EACH = 2                                     # 100 players, a Time Attack run every minute, and a Daily Challenge each; 200 readers of one board
node load.mjs
```

It passes when no call fails and the 95th percentile of every call is under 500 ms (`MAX_P95_MS`). On a computer the limits of one address must be raised first
(the variables are in the head of `load.mjs`), and the server needs `Game__UnlockAll=true` or a released language.

**Result of 19 December 2026** (the published program and a real PostgreSQL 19 (a pre-release build from the npm package `embedded-postgres`) on the same computer, so there is no network; the numbers show the program, not Render):
100 players with 2 runs each over two minutes and 200 readers of one board, 1,602 calls, 0 problems. A second, warm run in which all 100 new profiles and all 200 readers start at the same moment (1,302 calls, 0 problems):
`POST /me` 95th percentile 240 ms, board read 190 ms, run 15 ms, every other call under 15 ms. **It has not been run against Render.** Do that with the real service after a night of sleep,
and again when the database is on its final plan.

## 6. The demonstration

**The day before:** back up the database (4). Check `/health` and `/status`. Decide whether the demonstration needs every mode open: then set `Game__UnlockAll=true`
(and set it back to `false` after the demonstration).

**An hour before:** wake the server (open `/health`). Then keep it awake:

```powershell
.\ops\keepalive.ps1 -BaseUrl https://<name>.onrender.com        # a call every 10 minutes for 4 hours
```

**Prepare the data** (once): a teacher with a class, three students, a friendship, names on the boards and one ghost Duel:

```powershell
$env:ADMIN_KEY = "<the key of the administrator>"; $env:BASE = "https://<name>.onrender.com/api/v1"
node ops\demo_setup.mjs        # prints the class code to show; writes demo_players.local.json (secret keys, not in git)
```

**During:** the teacher code for a live teacher: `POST /admin/teacher-codes` (14 days). The class code is on the screen of the script. A student joins with it.
Keep a **video of a full run** as a backup in case the network fails.

**After:** `Game__UnlockAll` back to `false`; back up again if real data was made.

## 7. What can go wrong

| Sign | Probably | What to do |
|------|----------|------------|
| Everything answers 503 `unavailable` | The database is asleep, expired or its address is wrong | `/health/db`; the logs of the service; the database page |
| 426 `client_too_old` | `Game__MinClientVersion` is higher than the game | Lower it, or update the game |
| 422 `language_not_released` | The language is not in `releasedLanguages` | Release it, or use `Game__UnlockAll` for the demonstration |
| 429 for many players | They share one address (a school): the limits count by address for new profiles | Raise `RateLimits__ProfileCreatePerHour` |
| A wrong question | | `PUT /admin/questions/{id}/active` with `{"active": false}` (and `?language=python` to use the number of the question file) |
| A player cheated or misbehaves | | `GET /admin/runs?kind=flagged`, then `POST /admin/players/{friendCode}/ban` |
| A player lost the password | | A supervisor checks who the player is, then `POST /admin/players/{friendCode}/reset-password` |
