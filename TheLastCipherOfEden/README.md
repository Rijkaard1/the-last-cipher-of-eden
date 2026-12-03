# The Last Cipher of Eden

2D programming-language adventure quiz game. Unity 6000.6.9f1, C#, Windows, offline.

## Open the project

1. Open Unity Hub.
2. Choose **Add > Add project from disk** and select this `TheLastCipherOfEden` folder.
3. Open it with Unity 6000.6.9f1.
4. In the Project window open `Assets/Scenes/Main.unity`, then press **Play**.

## Screens built so far

| Screen | Script |
|--------|--------|
| Main menu, How to Play, briefing (story, instructions, warning), language choice, level introduction | `UIManager` |
| Warning card before each question | `QuestionUI` |
| Question: timer, bug counter, streak, code box, four answers, hint, result | `QuestionUI` |
| Map after each level, game over | `QuestionUI` |
| Boss Bug introduction, final challenge (click a wrong line, choose its fix), victory and bad ending | `FinalUI` |

All 9 languages have their question files.

## Characters in the briefing

The three briefing pages are told by the characters (`BriefingScene`, `Assets/Scripts/UI/BriefingScene.cs`):

| Page | Who | What happens |
|------|-----|--------------|
| The Story | The Coder, sad | He slides in from the left and tells the story in a speech bubble |
| How the Adventure Works | The Coder | His face changes and a new bubble pops open |
| Warning | The Coder, worried, and the Byte Spider | The spider drops down on its thread, sways, and explains mistakes and game over |

The words are in `GameText` (`BriefingBodies`, `WarningCoder`, `WarningSpider`).

Byte Spiders elsewhere:

| Screen | What |
|--------|------|
| Choose Your Language | Three grinning spiders (`bug_evil`) in the corners: one hangs on a thread and sways, two peek in and bob (`IdleMotion`) |
| Question and final challenge | The bug counter shows 5 small spiders (`bug_icon`): full colour for a Bug in the cell, faint for an empty place |

Reactions on the question screen (`ReactionUI`, words in `GameText`):

| When | Who | What |
|------|-----|------|
| A wrong answer, or the time runs out | The Byte Spider (`bug_evil`) | Drops down on its web between the two columns, says "Boy... be careful." and one more line, sways, and climbs back up |
| Three correct in a row drive a Bug out | The Coder (`boy_happy`) | Rises from the bottom-left corner and praises the player, then slides back down |

Each reaction stays about three seconds; the next question hides it at once. All game text is formal English.

The map and her cell:

| Screen | What |
|--------|------|
| Map after each level | The Treasure Map for that point of the adventure (`map_after_beginner` ... `map_after_legend`); it pops in (`PopIn`) |
| Level introduction and warning card | Her cell with the current number of Byte Spiders on it (`cell_0` ... `cell_5`) |
| Map (the Coder) | He says "You have done it! ..." and walks along the route to the next stop (`MapWalker`) |

Story scenes (`StoryUI`, words in `GameText.ProfessionalScene` and `GameText.BossScene`):

| When | What happens |
|------|--------------|
| Before the Professional level | The Coder, serious, explains that the last two levels are harder; then he smiles: a hint is available for every question |
| After the Legend level | The happy Coder believes Eden is saved; the screen goes black and the Overlord speaks in the dark; the Overlord appears (evil grin) and talks with the panicking Coder; the shivering Coder asks the player for help; black again while the Overlord explains the final program; READY TO GO |
| The final program | The Overlord peeks from the bottom-right corner, says he is watching, and warns after each mistake (`BossWatcher`) |
| Victory | The confident Coder throws a white power ball; the injured Overlord gives the passcode; the Coder walks to her cell on the map, types the passcode, the cell opens; they hug under a red heart; the victory screen pops in |
| Defeat (five Bugs, or the fourth wrong fix) | The Coder panics, then cries; the Overlord says she can never be saved; the game over or bad ending screen, with spider webs and Byte Spiders |

The ending pictures are drawn by `Characters/make_ending_art.py` (the open cell by `Characters/cell_options/make_cells.py`).
The pictures are PNG files in `Assets/Art/Characters`. They are made from the SVG drawings in the
`Characters` folder (next to this project) with:

```bash
python Characters/export_png.py
```

## Pause and leaving an adventure

| What | How it works |
|------|--------------|
| Pause | The Pause button (bottom-left) or Esc, on every screen of an adventure that is still going. The timer stops and the screen behind is covered, so the question cannot be read while paused. |
| Resume | Resume or Esc. The timer goes on from where it stopped. |
| Back to Menu during an adventure | From the pause screen or the level introduction. It first asks "Leave the Adventure?": Leave drops the adventure, Stay goes back. |
| Main Menu on an ending screen | No question: the adventure is already over. |

The pause screen is `PauseUI` (`Assets/Scripts/UI/PauseUI.cs`).

## Sound

| Sound | When |
|-------|------|
| `click` | Every button |
| `correct` / `wrong` | After an answer, and after a fix in the final challenge (a wrong fix or a line with no error is `wrong`) |
| `bug_out` | Three correct in a row drive a Bug out of the cell |
| `clock_tick` / `clock_tock` | A soft tick-tock every second while a question's timer runs |
| `tick` | Each of the last 5 seconds of the timer (louder and higher) |
| `time_up` | The time ran out: three quick alarm beeps (instead of `wrong`) |
| `level_complete` | The map after a level |
| `boss` | The Boss Bug appears |
| `victory` / `defeat` | The good ending / game over and the bad ending |
| `overlord_laugh` | The Overlord laughs while he talks to the Coder, and in the defeat scene |
| `power_ball` | The final program is solved: the Coder holds the white power ball and it charges up |
| `ball_throw` / `ball_hit` | The power ball flies at the Overlord (a whoosh) / it hits him with the white flash |
| `overlord_growl` | The power ball hits the Overlord: he is injured |
| `step` / `hop` | The Coder's footsteps on the map / his small hop when he reaches the next stop |
| `tension` / `hint_unlock` | The Professional scene: the hardest part begins / a hint for every question from now on |
| `key_beep` / `access_granted` | Each letter of the passcode / the whole passcode is accepted |
| `cell_open` / `eden_saved` | Her cell opens / the fanfare: she is free |
| `laugh` | The Coder and the girl laugh happily while they hug (a natural, breathy voice: her quick giggle, his lower laugh) |
| `battle_won` | The Overlord is beaten: a lone horn over quiet strings and wind, minor turning to major at the end |
| `spider_scurry` | A Byte Spider on the language screen is tapped: its little legs skitter away |
| `defeat_scene` | A deep bell tolls when the defeat scene begins |
| `girl_cry` | The girl cries on the game over and bad ending screens |
| `music_main` | Menus, Beginner and Amateur: calm (loops) |
| `music_professional` | Professional: steadier and more serious (loops) |
| `music_legend` | Legend: faster and darker (loops) |
| `music_boss` | The final Boss Bug: drums, the most intense (loops) |

The music grows with the difficulty and changes with a short fade when the next level begins.
The music is quieter while the game is paused and stops on the ending screens.
Sound On/Off: the button on the main menu or the pause screen, or the M key. The choice is saved.

All sounds are made by our own script, so there is no licence to worry about:

```bash
python Tools/SoundMaker/make_sounds.py
```

It writes the WAV files to `Assets/Resources/Sounds`. To use a different sound, replace the WAV file
with another one of the same name. The code is in `AudioManager` (`Assets/Scripts/Game/AudioManager.cs`).

Pictures of the screens (new look, 20 November 2026) are in the `Screenshots` folder; the pictures of the
older look, before the characters were added, are in `Screenshots/Old_Look`.

The scene is created by the menu command **Eden > Build Main Scene**
(`Assets/Editor/EdenSceneBuilder.cs`). Running it again replaces `Main.unity`, so change the
layout in that script, or stop using the command once you edit the scene by hand.
The words on the screens are in `Assets/Scripts/UI/GameText.cs`.

## Folders

| Folder | What is inside |
|--------|----------------|
| `Assets/Scripts/Core` | The game rules in plain C#. No Unity code, so they can be tested alone. |
| `Assets/Scripts/Game` | Unity scripts that connect the rules to the game (`GameManager`, `QuestionLoader`). |
| `Assets/Scripts/UI` | The screens: `UIManager`, `QuestionUI`, `FinalUI` and the screen text (`GameText`). |
| `Assets/Editor` | The tool that builds the main scene. |
| `Assets/Fonts`, `Assets/Art/UI` | Fonts (with their licences), the logo and the round box images. |
| `Assets/Resources/Questions` | One question file per language. `python.json` is the test (beta) language. |
| `Tools/RulesTest` | A small program that checks the rules and the question files without Unity. |

## The rules (all numbers are in `Assets/Scripts/Core/GameRules.cs`)

| Rule | Value |
|------|-------|
| Questions per level | Beginner 12, Amateur 10, Professional 8, Legend 5 |
| Time per question | 40, 30, 25, 20 seconds (running out counts as wrong) |
| Hints | Professional and Legend only, one per question (and one in the final challenge, see below) |
| Wrong answer | +1 bug in the cell |
| 3 correct answers in a row | -1 bug (the streak only counts while a bug is in the cell) |
| 5 bugs | Game over, all progress lost |
| Bugs between levels | They stay in the cell |
| Final challenge: wrong fix | A mistake. 3 mistakes allowed, the 4th is the bad ending |
| Final challenge: picking a line with no error | +1 bug in the cell (5 bugs is still game over) |
| Final challenge: hint | One, free (no mistake, no bug). The first line that still has an error turns gold and a clue is shown |

## Main scripts

| Script | Job |
|--------|-----|
| `GameSession` | The whole flow of one adventure: levels, answers, final challenge, endings |
| `BugCell` | Bug count and the 3-in-a-row streak |
| `CountdownTimer` | Time left for the current question |
| `QuestionBank` | Gives each level its shuffled questions |
| `FinalChallenge` | The Boss Bug's program, its errors and the passcode |
| `GameManager` | Unity object that runs a `GameSession` and tells the screens what happened |
| `PauseUI` | The Pause button, the pause screen and the "Leave the Adventure?" question |
| `AudioManager` | Sound effects, music and Sound On/Off (creates itself when the game starts) |

## Test-only keys (to be removed before release)

| Key | What it does |
|-----|--------------|
| F7 | Skips to the next question screen, to look at every question quickly. On a question it counts as correct and the next question opens at once; on a warning card or result it opens the waiting question. After the last question of a level the map is shown |
| F9 | Finishes the current level with all remaining answers correct and shows the map |
| F10 | Jumps straight to the Boss Bug by finishing all remaining levels |
| F8 | Gives a wrong answer to the question on screen (use it 5 times to see game over) |
| F11 | In the final program: solves it at once (every remaining error gets its right fix); then Open the Cell plays the whole victory |
| F12 | In the final program: loses it at once (wrong fixes up to the fourth one); then Continue plays the defeat |

F7, F9 and F10 work on the level introduction, the warning card, the question or its result; F8 only on the question. They are in the
`TEST ONLY` block of `Assets/Scripts/Game/GameManager.cs` (F7 also has one line in `QuestionUI.Start()`).
F11 and F12 are in the `TEST ONLY` block of `Assets/Scripts/UI/FinalUI.cs`.

## Add questions for another language

1. Copy `Assets/Resources/Questions/python.json` and name it after the language in lower case:
   `java.json`, `csharp.json`, `javascript.json`, `typescript.json`, `cplusplus.json`,
   `rust.json`, `sql.json` or `php.json`.
2. Change `"language"` to the matching name: `Java`, `CSharp`, `JavaScript`, `TypeScript`,
   `CPlusPlus`, `Rust`, `SQL` or `PHP`.
3. Write the questions. Each one needs 4 different choices, and `correctIndex` counts from 0.
   `type` is one of `MultipleChoice`, `FindError`, `CorrectModule`, `CorrectLoop`,
   `CorrectDataStructure`, `QuickQuestion`.
4. Run the test below. It tells you if a file is missing questions or has a mistake.

## A different mix of questions in every play

Each level has 5 more questions than one play asks: 17 Beginner, 15 Amateur, 13 Professional and 10 Legend,
55 per language. When a level starts, `QuestionBank.DrawLevel()` shuffles all of that level's questions and takes
the number the rules ask for (12, 10, 8 or 5), so every play gets a different mix in a different order.
The checker scripts refuse a file whose levels do not have exactly 5 extra questions.

## Test the rules without Unity

```bash
dotnet run --project Tools/RulesTest
```

It must end with `ALL CHECKS PASSED`.

## Check the questions with the real compiler

Each question file is made by its script in `Tools/QuestionCheck` (`python_questions.py`, `java_questions.py`,
`csharp_questions.py`, `javascript_questions.py`, `typescript_questions.py`, `cplusplus_questions.py`, `rust_questions.py`, `sql_questions.py`, `php_questions.py`). Edit the questions there, not in the JSON files, then run the script
(needs Python, which also checks the Python questions, plus the language itself: a JDK, the .NET SDK, Node.js, `npm install -g typescript`, g++, rustc, sqlite3, PHP):

```bash
python Tools/QuestionCheck/csharp_questions.py
```

New languages use the shared checks in `common.py`. Each script runs every "What does this code print?" snippet with Java and compares the output with the
marked answer, makes sure the "does not compile" snippets really fail, checks that every snippet
fits the code box, and checks that the fixed final program prints the passcode while every wrong
fix does not. Only when everything passes does it write the JSON file.
