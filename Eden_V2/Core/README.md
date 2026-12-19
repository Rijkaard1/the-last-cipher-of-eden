# Core

The rules of the game as plain C# with **no Unity code and no web or database code**. The Unity game of version 2 and the server use the same files, so
they can never disagree about a score. (The game of version 1 has its own `Core` folder and stays untouched.)

| Folder | What it is |
|--------|------------|
| `Eden.Core/` | The library (.NET Standard 2.1 and C# 9, which Unity 6 can read): `GameRules` (every number), `Regions` (the same table as in the database), `BugCage`, `Scoring`, `Progression` (levels, ranks, the modes that are open), `DailyDraw` (the 10 questions of the Daily Challenge from a seed), `QuestionSets` (the fixed sets of a Duel and of a class), `DuelRules` (the winner of a Duel, the Elo step, and how Rook plays his side), `LiveRun` (a run that is played now: after every answer it plays the whole log again with the replay of the server, so the screen shows the score that the server will give), `Achievements` (the rules of the 30 achievements), and `RunReplay`, which plays a run again from its answer log and gives the score, XP, coins and Bugs, or the reason why the run is refused |
| `Eden.Core.Tests/` | 140 tests: the formulas, the cage, the power-ups, the rules of the generals, the clock of Time Attack, the table of regions against `Database/seed_postgres.sql`, and every file of `fixtures/` |
| `fixtures/` | 41 JSON files. Each is a run (the questions, the answers, the times) and what must come out. The numbers were worked out by hand; the working is in the `note` of each file. The tests of the Unity project are to run the very same files |

```
dotnet test Eden.Core.Tests
```

The server calls `RunReplay.Run` (see `../Server`, section 8 and 9.1.1 of `../Design/Eden_V2_Server_Design.pdf`). The modes that are checked so far are the Story
(Prologue, regions 1 to 6 and the finale), Practice, Time Attack, Survival, the Daily Challenge, Duels and Class Mode.
