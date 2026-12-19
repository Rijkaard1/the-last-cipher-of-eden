# The Last Cipher of Eden - Project Track

DTI413 Innovation Project, Kasem Bundit University

Last updated: 17 December 2026

Team: Paing Htoo Kyaw, Kaung Htoo Tint, Htin Lin Aung, Linn Thant

---

## 1. Where we are

| Part | Status |
|------|--------|
| Report: Abstract | Done |
| Report: Chapter 1 | Done and reviewed (confirmed 6 December 2026) |
| Design diagrams (use case, sequence, activity, class) | Done and updated to match the finished game |
| Logo | Done |
| Game: rules | Done and tested (rules test: all checks pass) |
| Game: questions | All 9 languages done: 495 questions (55 each) and 9 final programs, every answer checked with the real language; each play draws a different mix |
| Game: screens | All screens done and tested in Unity |
| Game: pause, leave question, final-challenge hint | Done and tested in Unity |
| Game: sound and music | Done and tested in Unity |
| Game: characters | All chosen and in the game: briefing, language screen, questions, map, cell, story scenes, endings |
| Game: story scenes and endings | Done and tested in Unity |
| Windows build and player testing | Done: tested on other computers, full screen and other screen sizes, and with students (20 November 2026) |
| Android build and phone testing | Done: APK built; tested on Android (confirmed 6 December 2026) |

The adventures for all 9 languages can be played from the main menu to the victory or defeat ending inside the
Unity editor, with the characters, story scenes, sound and music.

---

## 2. Done so far

### 2.1 Report

- [x] Abstract (PDF, 2 pages)
- [x] Abstract + Chapter 1 (PDF, 10 pages): background, objectives, scope, development details,
      benefits, budget, methodology, timeline
- [x] Logo as a faded background on every page of both PDFs
- [x] Style rules applied: normal font, only the game name in bold, no italics, no "Mr.",
      member IDs lined up

### 2.2 Design

- [x] Use case diagram, sequence diagrams (start adventure, answer a question, final challenge),
      activity diagram of the whole game, class diagram (Mermaid code)
- [x] Logo: Cipher Wheel, exported as PNG (8 sizes), ICO and SVG

### 2.3 Game rules (C#, tested outside Unity)

- [x] One language per adventure, chosen from 9
- [x] 4 levels: Beginner 12, Amateur 10, Professional 8, Legend 5 questions
- [x] Timer per question: 40, 30, 25, 20 seconds; running out counts as wrong
- [x] Hints in Professional and Legend (one per question), and one free hint in the final challenge
      (a wrong line turns gold with a clue)
- [x] Bug cell: wrong answer +1 Bug; 3 correct in a row -1 Bug (only while a Bug is in the cell);
      5 Bugs = game over; Bugs stay in the cell from level to level
- [x] Final challenge: wrong fix = mistake (3 allowed, the 4th = bad ending);
      picking a line with no error = +1 Bug
- [x] Pause: the timer stops; resuming never starts a timer that was not running
- [x] Rules test (`Tools/RulesTest`): all checks pass for all 9 question files

### 2.4 Game content

| Language | Questions | Final program passcode | Checked with |
|----------|-----------|------------------------|--------------|
| Python | 55 | HOPE-5040 | Python |
| Java | 55 | HOPE-1024 | javac (JDK 25) |
| C# | 55 | HOPE-1296 | C# compiler (.NET 11) |
| JavaScript | 55 | HOPE-720 | Node.js |
| TypeScript | 55 | HOPE-120 | tsc (strict) and Node.js |
| C++ | 55 | HOPE-64 | g++ (C++20) |
| Rust | 55 | HOPE-840 | rustc (edition 2021) |
| SQL | 55 | HOPE-512 | SQLite |
| PHP | 55 | HOPE-729 | PHP 8.5 |

- [x] Every question has an explanation; every Professional and Legend question has a hint
- [x] A different mix in every play: each level has 5 extra questions (17, 15, 13, 10 = 55 per language);
      each play shuffles the level and draws 12, 10, 8 or 5 of them (rules test: 20 plays are not all the same)
- [x] Python now has its own checker script too (`python_questions.py`), like the other 8 languages
- [x] Every error in every final program has a clue for the final-challenge hint (36 clues)
- [x] All game text is formal English (in `GameText.cs`)

### 2.5 Game screens (Unity 6000.6.9f1)

- [x] Main menu (with Sound On/Off), How to Play, briefing (story, how it works, warning)
- [x] Language choice, level introduction, warning card before each question
- [x] Question screen: timer, bug counter, streak, code box under the question, answers (second lines
      lined up with the first), hint, result
- [x] Map after each level, final challenge (click a wrong line, choose its fix, one hint)
- [x] Victory, bad ending and game over screens (Main Menu and Try Again)
- [x] Pause button and Esc, the pause screen, "Leave the Adventure?" question
- [x] Look: Orbitron, Chakra Petch and JetBrains Mono fonts, round corners, logo in the top-left corner

### 2.6 Sound and music (all made by our own script, no downloaded files)

- [x] Effects: click, correct, wrong, a Bug driven out, level complete, Boss Bug, victory, defeat
- [x] Timer: tick-tock every second, louder in the last 5 seconds, an alarm when the time runs out
- [x] Music that grows with the difficulty: calm (menus, Beginner, Amateur), Professional, Legend, Boss
- [x] Sound On/Off: main menu, pause screen and the M key (the choice is saved)
- [x] Story and endings: the Overlord laughs while he talks to the Coder and in the defeat scene, and growls
      when the power ball hits him; a keypad beep for each letter of the passcode and an "access granted"
      sound; the cell opens with metal clanks and the Eden saved fanfare; the Coder and the girl laugh while
      they hug; a deep bell tolls when the defeat scene begins; the girl cries on the defeat screens
      (voices made by our script too)

### 2.7 Characters and art (all drawn for the project in the logo's colours)

- [x] The Coder (hero), the Girl of Eden, the Byte Spider (the Bugs), the Overlord (the Boss Bug)
- [x] Faces: the Coder normal, sad, worried, happy, serious, panicking, confident, crying;
      the girl normal, sad, happy; the Overlord with an evil grin and injured
- [x] Her cell: "The Cipher Cage on the Firewall", one picture for each number of Bugs (0 to 5), and open
- [x] The Treasure Map, the white power ball, the red heart, the hug, a spider web
- [x] The rescue scene's castle: the Firewall Dungeon (`Characters/castle`, chosen from 4 in `castle_options`),
      with her cage redrawn to fill its gate (`Characters/cell/cell_gate*.svg`)
- [x] Fixed after testing: the map screen showed a white box (the scene asked for map pictures that were
      never exported; it now uses `map_route_*`), and the hug was redrawn so both faces show and the arms
      go round each other properly
- [x] All characters on one page: `Characters/Eden_Characters.html` (copy in `The Last Cipher of Eden`)

### 2.8 Characters in the game

- [x] Briefing told by the characters: the sad Coder tells the story, the Coder explains how it works,
      the worried Coder and the Byte Spider (dropping on its thread) give the warning
- [x] Language screen: three Byte Spiders grin evilly from the corners
- [x] Tap (or click) a Byte Spider on the language screen and it runs away: the top one climbs up its thread,
      the corner ones scurry out of their corners, then they creep back a few seconds later (`ShooSpider`, 3 December 2026)
- [x] Bug counter: small Byte Spiders (full colour = a Bug in the cell, faint = empty)
- [x] Wrong answer: the Byte Spider drops on its web: "Boy... be careful."
- [x] Three correct in a row: the happy Coder rises from the corner and praises the player
- [x] Level introduction and warning card: her cell with the current number of Byte Spiders (she is sad)
- [x] Map: the Coder says "You have done it! ..." and walks to the next stop
- [x] Before the Professional level: the Coder, serious, explains the last two levels, then smiles about hints
- [x] After the Legend level: the happy Coder, the darkness, the Overlord's voice, their conversation, the
      shivering Coder asking for help, the Overlord's rules in the dark, READY TO GO
- [x] Final program: the Overlord peeks from the corner and warns after each mistake
- [x] Victory: the power ball, the injured Overlord gives the passcode, the walk to her cell, the passcode is
      typed, the cell opens, the hug and the red heart, the victory screen pops in
- [x] Defeat: the Coder panics and cries, the Overlord says she can never be saved; webs and Byte Spiders
      on the defeat screens

### 2.9 Tested in Unity (all passed)

- [x] Final challenge and every ending (`Final_Challenge_Test.md`, including the hint)
- [x] Pause and leave question (`Pause_Test.md`), sound and music (`Sound_Test.md`)
- [x] Briefing (`Briefing_Test.md`), spiders (`Spiders_Test.md`), reactions (`Reactions_Test.md`)

---

## 3. Left to do

### 3.1 Testing in Unity

- [x] All test checklists played in Unity on 19 November 2026: everything works
- [x] Played one language several times in Unity: the questions are mixed differently each time (19 November 2026)
- [ ] Remove the test keys F7, F8, F9, F10, F11, F12 (decided 20 November 2026: kept until demonstration day)
- [x] New pictures of the screens for the report: 19 pictures in `TheLastCipherOfEden/Screenshots` (20 November 2026),
      from the briefing to the victory screen; the old pictures are kept in `Screenshots/Old_Look`
- [ ] Optional: new pictures of the screens not yet covered (main menu, How to Play, a question with code before it
      is answered, a hint, choosing a fix in the final program, the defeat scene, game over and the bad ending)

### 3.2 Sound for the new scenes

- [x] Victory and defeat: Overlord's laughs and growl, passcode, cell opening, fanfare, hug laughter,
      defeat bell, the girl crying (to be tested with `Story_Sounds_Test.md`)
- [x] The power ball charging up in the Coder's hand after the final program is solved
- [x] Final program: the Overlord now peeks in from the bottom-right corner (he covered the Pause button);
      the Show Hint and end buttons moved under the program
- [x] The ball flying (a whoosh), the white flash (a crack and a boom), the Coder's footsteps and hop on the
      map, and the Professional scene (a tense sting, then a chime for the hints), added 19 November 2026;
      heard in Unity with `Story_Sounds_Test.md`: all work (19 November 2026)
- [x] The Overlord beaten: a lone horn at the end of a hard battle (original melody, minor turning to major);
      the hug laugh remade with natural, happy girl and boy voices (19 November 2026, heard in Unity: fine)

### 3.3 Decisions


- [x] Every play gets a different mix of questions (decided 19 November 2026: 5 more per level)
- [x] The victory screen keeps both Main Menu and Try Again (decided 19 November 2026)

### 3.4 Polish

- [x] Screen changes fade in softly, and the timer number pulses with each tick in the last 5 seconds
      (19 November 2026; checked in Unity with `Polish_Test.md`: fine)
- [ ] Tune the timer values after testing with real players (later)

### 3.5 Windows build

- [x] Set the game icon to the logo (`Assets/Art/UI/eden_icon.png`, set by the build menu)
- [x] Build menu added: in Unity, **Eden > Build Windows Game** makes `Build/Windows/The Last Cipher of Eden.exe`
      (starts full screen; Alt+Enter switches to a window that can be resized) (19 November 2026)
- [x] Built the Windows version (`Build/Windows`, about 191 MB) and played it on our computer: it works well
      (19 November 2026)
- [x] Tested it on another computer (the whole `Build/Windows` folder copied) (20 November 2026)
- [x] Checked full screen and other screen sizes (20 November 2026)
- [x] Tested with students and collected their opinions (20 November 2026)
- Note: the test keys F7 to F12 still work in this build; they stay until demonstration day (see 3.1)

### 3.5a Android version (for phones)

- [x] Build menu added: in Unity, **Eden > Build Android Game (APK)** makes `Build/Android/TheLastCipherOfEden.apk`
      (landscape only, kept clear of the camera cut-out, the logo as the app icon, 64-bit and 32-bit phones,
      app ID `com.dti413.thelastcipherofeden`); the phone screen no longer dims during a question (2 December 2026)
- [x] Android Build Support installed for Unity 6000.6.9f1; Android build succeeded
- [x] APK built at `Build/Android/TheLastCipherOfEden.apk`
- [x] Tested on Android (confirmed by the project owner on 6 December 2026)
- [ ] Optional: Google Play (one-time USD 25 developer account, an upload key, and a closed test with 12 testers
      for 14 days before the public release)
- [ ] Optional: iOS (needs a Mac with Xcode and the Apple Developer Program, USD 99 a year; the Exit button must be
      hidden on iPhone)

### 3.6 Diagrams

- [x] Updated 19 November 2026 to match the finished game (`Eden_Design_Diagrams.md`, 8 diagrams, all checked
      with Mermaid): use case (17 use cases), sequence diagrams for the start, a question, the final challenge
      with the endings, and pause; the whole-game activity diagram; two class diagrams (the game rules, and the
      screens) drawn from the real code
- [x] Every diagram as a sharp picture for the report: `Diagrams/png` (8 diagrams, plus the activity diagram in 5 stages
      and the class diagrams in 5 views), drawn from the Mermaid code by `Diagrams/render_diagrams.js` (17 December 2026)
- [x] `Eden_Design_Diagrams.docx`: a Word document with the diagrams only, 26 pages, each diagram with a short
      explanation (a full 52-page version with step-by-step tables is kept in `Diagrams/full_version`); the class
      diagrams were checked against the C# code, and `ShooSpider`, the `SpiderScurry` sound and four fields of `Beat`
      were added to them (17 December 2026)

### 3.7 Report

- [ ] Put the final diagrams, the character page and new screen pictures into the report

---

## 4. Suggested order

1. Optional: the remaining screen pictures (3.1)
2. Export the diagrams and add the final diagrams, character page and screen pictures to the report (3.6, 3.7)
3. Remove the test keys after demonstration day (3.1)

---

## 5. Where things are

| What | Where (inside the DTI413 Project folder) |
|------|------------------------------------------|
| This track (Markdown and PDF) | `Project_Track.md`, `Project_Track.pdf` (copies in `The Last Cipher of Eden`) |
| Report PDFs | `The_Last_Cipher_of_Eden_Abstract.pdf`, `The_Last_Cipher_of_Eden_Abstract_Chapter1.pdf` |
| Report template | `Cooking_Game_EN.docx` |
| Diagrams | `Eden_Design_Diagrams.md` (Mermaid code), `Eden_Design_Diagrams.html` (preview), `Eden_Design_Diagrams.docx` (the diagrams with full explanations; made by `Diagrams/build_diagrams_doc.js`) |
| Logo files | `Logo` |
| Characters (chosen designs on one page) | `Characters/Eden_Characters.html` (copy in `The Last Cipher of Eden`) |
| Character drawings and their scripts | `Characters` (SVG drawings; `export_png.py` makes the PNGs for Unity) |
| Test checklists | `*_Test.md` in the DTI413 Project folder |
| Unity game project | `TheLastCipherOfEden` |
| Game guide | `TheLastCipherOfEden/README.md` |
| Game rules (numbers) | `TheLastCipherOfEden/Assets/Scripts/Core/GameRules.cs` |
| All game text (formal English) | `TheLastCipherOfEden/Assets/Scripts/UI/GameText.cs` |
| Questions | `TheLastCipherOfEden/Assets/Resources/Questions` |
| Question sources and checkers | `TheLastCipherOfEden/Tools/QuestionCheck` (one `<language>_questions.py` for each of the 9 languages) |
| Sounds and the script that makes them | `TheLastCipherOfEden/Assets/Resources/Sounds`, `TheLastCipherOfEden/Tools/SoundMaker` |
| Character pictures used by the game | `TheLastCipherOfEden/Assets/Art/Characters` |
| Version 2 (3D, online): tracker, character sheets, design, game, server, database | `Eden_V2` (start with `Eden_V2/V2_Track.md`) |

### Useful commands

Check the rules and the question files (inside the `TheLastCipherOfEden` folder):

```
dotnet run --project Tools/RulesTest
```

Rebuild the game scene after a layout change: in Unity, menu **Eden > Build Main Scene**.

Build the Windows game: in Unity, menu **Eden > Build Windows Game** (the folder opens when it is done).

Build the Android game: in Unity, menu **Eden > Build Android Game (APK)** (needs Android Build Support).

---

## 6. Version 2 (after the presentation, started 18 December 2026)

Version 2 is tracked in its own file: `Eden_V2/V2_Track.md`. Everything new lives in the `Eden_V2` folder:
the 3D character sheets (`Eden_V2/Characters3D`), and later the design documents, the 3D game, the server and
the database. Version 1 (this game) stays unchanged as the safe fallback.
