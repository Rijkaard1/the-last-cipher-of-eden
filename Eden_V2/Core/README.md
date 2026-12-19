# Core

The rules of the game as plain C# with **no Unity code and no web or database code**. The Unity game of version 2 and the server use the same files, so
they can never disagree about a score. (The game of version 1 has its own `Core` folder and stays untouched.)

| Folder | What it is |
|--------|------------|
| `Eden.Core/` | The library (.NET Standard 2.1 and C# 9, which Unity 6 can read): `GameRules` (every number), `Regions` (the same table as in the database), `BugCage`, `Scoring`, `Progression` (levels, ranks, the modes that are open), `DailyDraw` (the 10 questions of the Daily Challenge from a seed), `QuestionSets` (the fixed sets of a Duel and of a class), `DuelRules` (the winner of a Duel, the Elo step, and how Rook plays his side), `LiveRun` (a run that is played now: after every answer it plays the whole log again with the replay of the server, so the screen shows the score that the server will give), `Achievements` (the rules of the 30 achievements), and `RunReplay`, which plays a run again from its answer log and gives the score, XP, coins and Bugs, or the reason why the run is refused |
| `Eden.Core.Tests/` | 179 tests: the formulas, the cage, the power-ups, the rules of the generals, the clock of Time Attack, the table of regions against `Database/seed_postgres.sql`, and every file of `fixtures/` |
| `fixtures/` | 46 JSON files. Each is a run (the questions, the answers, the times) and what must come out. The numbers were worked out by hand; the working is in the `note` of each file. The tests of the Unity project are to run the very same files |

```
dotnet test Eden.Core.Tests
```

The server calls `RunReplay.Run` (see `../Server`, section 8 and 9.1.1 of `../Design/Eden_V2_Server_Design.pdf`). The modes that are checked so far are the Story
(Prologue, regions 1 to 6 and the finale), Practice, Time Attack, Survival, Code Fixer, the Daily Challenge, Duels and Class Mode.

## Chapter 6 Scorpion

After 18 distinct fortress questions, use `LiveRun.Repair` with kind `scorpion` and a stable program ID. The three programs may come in any order. Each must be fully repaired before starting the next. Each completed program takes two hit points and increments `ScorpionProgramsCompleted`. Use the standard Story win, loss and abandonment results.

Send elapsed milliseconds since the previous attempt, including time spent on mistakes. Each program has one 45-second clock. Free hints and Story power-ups apply. Freeze adds ten seconds once per clock. Each new correct line earns Chapter 6 points, XP and coins using the time left on that clock. Mistakes use the Story Bug cage. Use `LiveRun.TimeoutProgram` for the final interval at expiry, even if that interval is shorter than 300 ms. The server allows the usual one-second early tolerance for timeouts and three seconds of late tolerance for the clock as a whole. After expiry only a timeout can restart the same puzzle. Repaired lines stay fixed. See [the worked win](fixtures/story_scorpion_win.json).

## Code Fixer

Use `LiveRun.Repair` for each attempt. Resolve the title to a stable, distinct program ID within the run and set `ProgramFacts.Kind` to `fixer`. Lines start at 1. Fix indices start at 0. Use -1 in Core for a click on a line without an error. The wire format omits `fix` for that click.

A run finishes on the tenth fully repaired program or the third mistake. A wrong choice or selecting a sound line costs one mistake and resets the streak. The player may retry a wrong choice. Every faulty line must be fixed exactly once before moving to a different program. The order of repairs within one program is free. The replay refuses a repeated program, further attempts after the end, or logs above 80 attempts.

The design specifies 25 coins per completed program. The following scoring choices are provisional until playtesting. Each correct line uses the first four region multipliers with no speed bonus. The streak adds 10 points for the first correct line, rising by 10 to a cap of 50. It carries across programs. There are no hints, power-ups or Bugs in this mode.

| Program difficulty | Base points per correct line | XP per correct line |
|---|---:|---:|
| Beginner | 100 | 10 |
| Amateur | 120 | 12 |
| Professional | 140 | 14 |
| Legend | 160 | 16 |

An abandoned run keeps earned points, XP and coins. Only finished runs enter the board. The Code Fixer 50 achievement counts fully repaired programs across verified runs, including those finished before an early exit.
