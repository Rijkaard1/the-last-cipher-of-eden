# Server

The online server for version 2 (ASP.NET Core Web API, PostgreSQL, hosted on Render). The design is explained in
`../Design/Eden_V2_Server_Design.pdf` (34 pages, first draft). Steps **S1 to S7** of the code are done (phase 2 in `../V2_Track.md`); only the deployment to Render is still to do. How to deploy, back up and demonstrate: `DEPLOYMENT.md`.

| File | What it is |
|------|------------|
| `openapi.yaml` | The contract: 52 calls on 44 paths, every body and answer, the error shape. There is no register call: the game sends its secret player key (`Authorization: Bearer`) and introduces itself with `POST /me`; an account is optional (`POST /me/account`, `POST /auth/login`). Times are Bangkok time (+07:00). Checked with an OpenAPI validator (valid) |

| Path | What it is |
|------|------------|
| `EdenServer.sln` | The solution (.NET 10, the current long-term-support version) |
| `src/Eden.Server.Domain` | Plain C#: client version, Bangkok time, the error type and codes, the rules for names, passwords and keys, friend codes, the failure throttle |
| `src/Eden.Server.Data` | Npgsql and Dapper: the connection string converter (Render gives a URL), the migration runner (applies the scripts of `../Database` with a database lock), the player queries (`PlayerRepository`). The scripts are copied next to the program when it is built |
| `src/Eden.Server.Api` | The web program: the System calls (S1: health, status; S3: `GET /content/questions/{language}`) and the player calls (S2): `POST /me` (first contact), `GET/DELETE /me`, `PUT /me/name`, `POST /me/teacher`, `POST /me/account`, `PUT /me/password`, `POST /auth/login`, `POST /auth/logout`, `POST /admin/players/{friendCode}/reset-password`), and the run calls of S4: `POST /runs`, `GET /runs/{id}`, `POST /sync`, `GET /me/history`, `/me/stats`, `/me/inventory`, `GET /me/saves`, `GET` and `PUT /me/saves/{language}`; the calls of S5: `GET /shop`, `POST /shop/purchases`, `PUT /me/profile` (the costume), `GET /leaderboards/{mode}/{language}`, `GET /daily/{language}` and `/board`, `GET /me/achievements`; and the calls of S6: `GET/POST /friends`, `POST /friends/{code}/accept`, `DELETE /friends/{code}`, `POST /friends/{code}/block`, `GET/POST /duels`, `GET/DELETE /duels/{id}`, `GET/POST /classes`, `POST /classes/join`, `GET /classes/{id}`, `/results`, `/export`, `POST /classes/{id}/close`, `DELETE /classes/{id}/members/me`, and the administrator calls under `/admin` (teacher codes, ban, switch a question off, the list of rejected and flagged runs). Also the key check, Argon2id passwords, rate limits, the one error shape, request ids, the 256 KB limit, the version gate, JSON logs |
| `../Core` | The rules and the replay of a run (`Eden.Core`), shared with the game; see its README. The server project refers to it |
| `src/Eden.Server.Data/Runs` | The question bank in memory, the writing of a checked run (one transaction, the player's row locked), history, statistics, inventory and saves |
| `src/Eden.Server.Data/Content` | The question importer: reads and checks the files, the provisional placement of the questions of version 1, the writer, the importer (one transaction) and the content queries |
| `tools/Eden.Tools.ImportQuestions` | The command line tool: `check`, `convert-v1`, `import` (see below) |
| `../Content` | The question files of version 2 (`questions/<language>.json`, 2,284 questions, 135 Code Fixer programs, 27 Scorpion programs and 9 final programs) and `manifest.json`. Copied into the server's image and imported when the server starts |
| `src/Eden.Server.Data/Social` | Friends, Duels, classes and the administrator queries (`FriendStore`, `DuelStore`, `ClassStore`, `AdminStore`); the end of a Duel (the winner, the Elo step, the coins) is `Runs/DuelResolver`, which runs inside the transaction of the run |
| `src/Eden.Server.Data/DatabaseBackup.cs` | The backup without `pg_dump`: every table as a CSV file inside one zip, in one snapshot; the restore, all or nothing |
| `tools/Eden.Tools.Backup` | The command line tool: `backup`, `inspect`, `restore` (see `DEPLOYMENT.md`) |
| `loadtest/load.mjs` | The load test (Node.js): 100 players sending runs, 200 readers of one board |
| `ops/` | `demo_setup.mjs` (prepares the demonstration), `keepalive.ps1` (keeps the free service awake), `purge_old_runs.sql` (runs are kept two years) |
| `tests/Eden.Server.Tests` | 277 tests covering the player calls, the content call, the importer, the run calls, the shop, the boards, the Daily Challenge, the achievements, friends, Duels, classes, administration, **the security tests** and the contract test against `openapi.yaml`. Four backup tests need standalone PostgreSQL |
| `tests/pgtest` | Starts PGlite (PostgreSQL inside Node.js) as a server for the database integration tests |
| `Dockerfile`, `render.yaml` | For Render. Written, **not yet built with Docker or deployed** (Docker is not installed on the development computer) |

## Chapter 6 content and runs

Migration 006 adds the separate `scorpion` kind. `GET /content/questions/{language}?since=N` returns new and changed Chapter 6 programs in `scorpionPrograms` and removed titles in `removedScorpionPrograms`. Apply changes by language, kind and title. Each program has a passcode and at least three wrong lines. The finale remains a single `finalChallenge`.

For `POST /runs` and offline sync, set `mode` to `story` and `regionId` to 6. After 18 fortress questions, submit attempts on three different active `scorpion` programs from that language. Each completed program removes two hit points. The server checks the recorded choices against the stored errors. The passcode is display output. A run with ordinary questions in the boss fight is rejected.

For example, a Python repair followed by a timeout on the same program looks like this.

```json
[
  { "seq": 19, "programKind": "scorpion", "programTitle": "The Gate Relay", "given": { "line": 4, "fix": 0 }, "timeMs": 15000 },
  { "seq": 20, "programKind": "scorpion", "programTitle": "The Gate Relay", "given": null, "timeMs": 30000 }
]
```

Use one-based lines and zero-based fixes. Omit `fix` for a click on a sound line. Report elapsed time per attempt. A timeout restarts the 45-second clock with completed lines preserved. See [the replay rules](../Core/README.md#chapter-6-scorpion).

## Code Fixer runs

After Chapter 3, use `mode` = `code_fixer` with `POST /runs` or the offline sync queue. The server looks up active programs by language, kind and exact title. It uses the stored difficulty and repairs to [replay the run](../Core/README.md#code-fixer) and ignores the submitted score. A valid attempt has this form.

```json
{
  "seq": 1,
  "programKind": "fixer",
  "programTitle": "The Short Count",
  "given": { "line": 2, "fix": 1 },
  "timeMs": 5000
}
```

Omit `questionId`. Use the one-based line number and zero-based fix index. Omit `fix` when the selected line has no error. Each attempt must take at least 300 ms. Use `finished` at ten completed programs or three mistakes and `abandoned` for earlier exits. Only finished runs enter `GET /leaderboards/code_fixer/{language}`, with band 0. A rejected run pays nothing. Reusing a run ID returns its existing result.

## Run it

```
dotnet test EdenServer.sln                               # database tests require EDEN_TEST_DB
dotnet run --project src/Eden.Server.Api                 # http://localhost:8080/api/v1/health
```

Settings are environment variables: `ConnectionStrings__Default` (a Npgsql text or a `postgresql://` URL; without it the server still starts and `/health` answers),
`PORT` (set by Render), `Game__MinClientVersion`, `Game__UnlockAll`, `Database__MigrateOnStart`.

To run the 125 database tests (and the server against a real database) without installing PostgreSQL:

```
cd tests/pgtest
npm install
node start.js            # leave it running; PGlite listens on port 54329
```

Then, in another window, set `EDEN_TEST_DB` to `Host=127.0.0.1;Port=54329;Username=postgres;Password=postgres;Database=postgres;Pooling=false;SSL Mode=Disable` and run `dotnet test EdenServer.sln`.

### The question importer

```
dotnet run --project tools/Eden.Tools.ImportQuestions -- check ../Content/questions          # read and check; prints the questions of each region
dotnet run --project tools/Eden.Tools.ImportQuestions -- import ../Content/questions --connection "<database>"
dotnet run --project tools/Eden.Tools.ImportQuestions -- convert-v1 <v1 folder> <v2 folder> # files of version 1 to files of version 2 (provisional region and topic)
```

A change of a question is published by raising `contentVersion` in `../Content/manifest.json`. See section 11.5 of the design.

Next: the deployment to Render (`DEPLOYMENT.md`), then the online layer in the game (phase 3 of the tracker).

To read the contract in a browser, paste `openapi.yaml` into any OpenAPI viewer (for example the Swagger Editor).
