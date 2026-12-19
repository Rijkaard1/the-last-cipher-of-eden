# Game

The 3D Unity project for version 2 (Unity 6000.6.9f1, URP, Windows). Phase 4 of `../V2_Track.md`: the **vertical slice**.

## What the slice is

One walk through the whole loop of the game, in grey boxes and placeholder shapes (the real low-poly art comes in phase 5):

1. Eden Village: a path, trees and walls. The Coder (a placeholder: a blue capsule with a head) and a Byte Spider (a placeholder: purple body, eight legs) that watches the player.
2. **Two gates in a row.** Walk to a gate, press **E**: its three questions of chapter 1 appear (the stage of the Story: 2 gates of 3 questions).
3. A question has a timer (the time limit of the chapter), a code box and four answers: click one or press **1** to **4**. After the answer: the right answer, the explanation, the points. **Space** goes on. A wrong answer or an empty timer puts a Bug in the cage; 3 right answers in a row take one out; the fifth Bug loses the stage.
4. After the third question the gate opens. After the sixth, the stage is done: the screen shows the score, XP and coins.
5. The run is written to the small database of the game and sent to the server (`Eden.Client`). The numbers on the result screen are the **server's** when it answers; offline the run waits and is sent later. **R** plays the stage again.

Walking: **WASD** or the arrow keys. Hold the right mouse button and move the mouse to turn the camera.

## Code Fixer (the second mode in the game)

In the village press **C**. A run is ten programs, from the easiest to the hardest. Select the line that has an error (click it, or move with the **Up** and **Down** keys and press **Enter**), then choose one of its four replacements (click it, or press **1** to **4**). A repaired line shows its new text and the explanation. A wrong replacement, or a line that has no error, is a mistake; the third mistake ends the run. **Esc** goes back to the lines, and from the lines it leaves the mode (a run that has begun is kept as an abandoned run). **R** plays again after a run. There are no hints, power-ups or Bugs in this mode.

The rules are `Quiz/FixerSession` (plain C#, on `LiveRun.Repair`, so the score on the screen is the score of the server's replay). `Play/FixerFlow` joins it to the keys, the clock and the online service, and `UI/FixerUI` builds the screen. The run is sent as `code_fixer` with the title of each program, the line (from 1) and the fix (from 0). The server opens the mode after Chapter 3; a test server needs `Game__UnlockAll=true`, and without it the result screen says that the mode is not open yet.

The built game plays the mode by itself against a server: `EdenSlice.exe -eden-autoplay-fixer -eden-result result.json` (add `-eden-screenshots <folder>`, and no `-nographics`, for pictures). Result of 19 December 2026 against a real local server on PGlite: 10 programs, 2 mistakes, **score 2910 on the screen and 2910 from the server**, verified (an earlier run: 3580 and 3580).

## The rules are not in this project

| What | Where |
|------|-------|
| The scoring, the Bug cage, the replay of a run | `../Core/Eden.Core`, read by Unity as the package `com.eden.core` (`file:` in `Packages/manifest.json`). The server uses the same files. `LiveRun` plays the run again after every answer with the replay of the server, so the score on the screen is the score that the server gives |
| The player key, the SQLite database, the outbox, the sync | `../Client/Eden.Client` (package `com.eden.client`, with its DLLs in `Eden.Client/Plugins`) |
| The questions | `../Content/questions/python.json`, copied to `Assets/StreamingAssets/questions` by **Eden, Sync shared files** (the copy is not in git) |

The game code is in `Assets/Scripts` (assembly `Eden.Game`): `Quiz/StageSession` (a stage in plain C#), `Quiz/GameFlow` (joins the stage to the scene, the screen and the online service), `UI/GameUI` (the screen, built from code), `Online/OnlineService`, `Play/` (controller, camera, gate, spider, `AutoPlay`). The scene is **built from code** by `Assets/Editor/SceneBuilder.cs` (menu **Eden, Build the slice scene**), so it can be made again and reviewed as text.

## Commands

The Editor needs Unity Hub to be signed in with an active license (Personal is enough). From `Eden_V2`:

```powershell
$unity = "C:\Program Files\Unity\Hub\Editor\6000.6.9f1\Editor\Unity.exe"
$game  = "$PWD\Game"
& $unity -batchmode -nographics -quit -projectPath $game -executeMethod Eden.GameEditor.SceneBuilder.BuildMainScene   # (re)make the scene
& $unity -batchmode -nographics -projectPath $game -runTests -testPlatform EditMode -testResults edit.xml             # 61 tests
& $unity -batchmode -nographics -projectPath $game -runTests -testPlatform PlayMode -testResults play.xml             # 6 tests (run Eden, Sync shared files first)
& $unity -batchmode -nographics -quit -projectPath $game -executeMethod Eden.GameEditor.BuildTool.BuildWindows        # Game\Build\Windows\EdenSlice.exe
```

- The 47 EditMode tests run inside Unity: the **41 fixtures** of `Core/fixtures` (the very same files as the server's tests), the question file, a stage, SQLite and the client going offline.
- The 2 PlayMode tests load the scene and play it through the same calls as the keys: two gates, six questions, the offline outbox, the timer that runs out.
- **The built game plays itself against a server:** `EdenSlice.exe -batchmode -nographics -eden-autoplay -eden-result result.json`, with `EDEN_SERVER=https://.../api/v1` (default `http://localhost:8080/api/v1`) and `EDEN_DB=<file>` for the database. Add `-eden-screenshots <folder>` and no `-nographics` to make pictures of the main moments.
  Result of 19 December 2026 against the real server and a real PostgreSQL: the six answers were sent, the server verified the run, **score 755 on the screen and 755 from the server**, XP 100, coins 25, nothing left in the outbox.

## Known limits of the slice

- The art is placeholder (boxes and primitive shapes); the Coder and the Byte Spider are **not** the approved designs. Finished art goes in only when the team says so (phase 5).
- Only multiple-choice questions are asked (lines to put in order, hints, power-ups, the general's fight and the finale come with phases 6 to 8). The language is Python only. Code Fixer has its gameplay screen but no board screen yet.
- No name box, Settings or profile screen yet (the client library has the logic; the screens come next). The player gets a made-up name (`Coder_48213`) and the friend code shows in the corner.
- The server address comes from `EDEN_SERVER` or the player setting `eden_server`; the default is the server on this computer. Nothing is deployed to Render yet.
- No sound. Tested only on Windows, only in the Editor and in the Mono player.
