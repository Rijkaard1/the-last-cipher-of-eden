# The Last Cipher of Eden - Version 2 Track

DTI413 Innovation Project, Kasem Bundit University

Started: 18 December 2026. Last updated: 19 December 2026. **A short map for a new person or agent is `HANDOFF.md`.**

Team: Paing Htoo Kyaw, Kaung Htoo Tint, Htin Lin Aung, Linn Thant

Version 1 (the 2D game that was presented) stays in `TheLastCipherOfEden` and is described in `Project_Track.md`
in the folder above. This file tracks version 2 only. Everything new for version 2 lives in this folder, `Eden_V2`.

---

## 1. Why version 2, and what we decided

After the presentation the instructor said the game is too small: 4 levels (Beginner, Amateur, Professional,
Legend) and a final program are not enough. The game must be 3D, with more steps, more modes and more features.
The diagrams also received feedback (the comments are to be pasted and added in section 9).

| Decision | Choice | Date |
|----------|--------|------|
| Look | Low-poly 3D models; the quiz opens as a screen inside a 3D world | 18 Dec 2026 |
| Data | Online server with a database (runs, leaderboards, profiles); the game still works offline | 18 Dec 2026 |
| Accounts | **Optional.** Nobody has to open an account to play: the game makes a secret player key by itself and the server stores only its hash. A player may add a username and password later ("Protect my progress") to recover the profile on another computer. Friends use a friend code | 18 Dec 2026 |
| Time | **Bangkok date and time (UTC+7)** for the Daily Challenge, today/week boards and daily limits; the server writes times with +07:00 | 18 Dec 2026 |
| Platform | Windows only for now (Android paused) | 18 Dec 2026 |
| Deadline | No pressure ("we have enough time") | 18 Dec 2026 |
| Hosting | Render (web service from a Docker image, and Render PostgreSQL) | 18 Dec 2026 |
| Cast | 17 characters approved | 18 Dec 2026 |
| Story subtitles | Style A, the cinematic bar | 18 Dec 2026 |
| Rules we keep | See section 8 | - |

---

## 2. Where we are

**19 December 2026.** The latest gameplay change pushed to `v2` is [`064478f`](https://github.com/Rijkaard1/the-last-cipher-of-eden/commit/064478fd063258c72873e1839d28152d27972bf1). The server validates Code Fixer and the Chapter 6 Scorpion fight. Offline sync passed for all 135 Code Fixer and 27 Scorpion programs across nine languages.

| Latest checks | Passed | Scope |
|---|---:|---|
| Core | 179 | Includes 46 shared replay fixtures |
| Server | 273 of 277 | PGlite. Four backup tests require standalone PostgreSQL |
| Client | 39 | Includes 27 tests against the server in the same process |
| Unity | 61 EditMode and 6 PlayMode | After the Code Fixer screen (19 Dec 2026), with the current Python bank and 46 fixtures |

The [question plan](Design/Eden_V2_Question_Plan.md) covers the bank and review backlog. The [handoff](HANDOFF.md#11-what-to-do-next-suggested-order) lists the remaining work. No languages have been released and no Render deployment has been made.

| Phase | What | Status |
|-------|------|--------|
| 0 | Freeze version 1 and set up | Done (commit, tag `v1.0-2d-presented`, branch `v2`, pushed) |
| 1 | Design on paper (design document, story, database, server, question plan, diagrams) | Characters, story, design document, database, server and question plan done (first drafts); world map, 3D art direction and the updated diagrams (with the instructor's feedback) to do |
| 2 | Server and database | Done (S1 to S7); not yet deployed to Render |
| 3 | Online layer: the client library `Client/Eden.Client` (player key, offline outbox, sync, account, cloud save, boards, friends, Duels, classes) | Library integrated in the Unity slice. Full account, social and leaderboard screens remain open. |
| 4 | 3D vertical slice (one room, one gate, one question) | Done: built, tested, and played by hand (grey boxes, placeholder shapes); see `Game/README.md` |
| 5 | Low-poly art (characters, environments) | All 17 character designs settled (the Coder and the Girl are faithful 3D copies; the user still to confirm they match) |
| 6 | Story and questions (6 chapters, about 2,250 questions) | Question tools and all three waves complete (nine languages with 250 slots each, 2,284 questions). Code Fixer (135) and Scorpion (27) content and server replay complete. Unity chapters, dialogue and fights remain open. |
| 7 | The 9 modes | Server validation covers eight modes, including Code Fixer. The Code Fixer gameplay screen is built in Unity. Boss Rush validation, the Code Fixer board screen and the other Unity mode screens remain open. |
| 8 | Progression features (coins, XP, shop, power-ups, achievements, statistics) | Server support in place. Unity screens and two achievement rules remain open. |
| 9 | Polish (music, effects, settings) | To do |
| 10 | Testing and the Windows build | Automated checks and slice build complete. Final regression tests, student playtests and tests on other computers remain open. |
| 11 | Report, diagrams, ERD, presentation | To do |

---

## 3. The work, phase by phase

### Phase 0: Freeze version 1 and set up

- [x] Decisions made (section 1)
- [x] `Eden_V2` folder created; this tracker made
- [x] Commit the pending version 1 changes (commit `8ad41ca`, 19 Dec 2026)
- [x] Tag the presented 2D game in git as `v1.0-2d-presented` (on `8ad41ca`)
- [x] Create the `v2` branch (from `main` at `8ad41ca`).
- [x] Commit `Eden_V2` on `v2` (`523d4c5`) and push the branch.

### Phase 1: Design on paper

- [x] 17 characters approved and all 17 designed in low-poly 3D (section 4)
- [x] Subtitle style chosen
- [x] Game Design Document v2, first draft (22 pages): `Design/Eden_V2_Game_Design.pdf` (core rules, progression and scoring, 3D world, questions, generals, 9 modes, economy, online, UI, audio, technical design, testing, plan). Numbers are first values; open decisions are in its section 16
- [x] Story bible, first draft (27 pages): `Design/Eden_V2_Story.pdf` (world, 17 characters, prologue, 6 chapters, finale, endings, modes, dialogue samples, scene list). To review; the optional parts are marked Proposal in it
- [ ] World map: one 3D area for each chapter
- [x] Database design: `Design/Eden_V2_Database_Design.pdf` (19 pages) and the real, tested scripts in `Database/` (28 PostgreSQL tables, with optional accounts, the game's SQLite database, 11 queries, 7 ERD pictures). [x] The server design: `Server/openapi.yaml` (52 calls, validated) and `Design/Eden_V2_Server_Design.pdf` (now 34 pages); it added migration `Database/002_server_support.sql`. [x] **Optional account and Bangkok time** applied to the database, API and all three design PDFs on 18 Dec 2026 (111 database checks pass)
- [x] Question plan, first draft: `Design/Eden_V2_Question_Plan.md`, `Content/plan/blueprint.json` (250 questions for each language: topics, types and difficulty for each region, SQL on its own list) and `Content/plan/coverage.py`. [x] Decisions D1 to D6 accepted (19 Dec 2026). [x] Q2 importer done (see the log). [x] Q3 checker done and [x] Q4 re-sort and quality done (see the log). [x] Q5 spine done. [x] Q6 wave 1 done: Python, Java and C# (see the log). [x] Q7 wave 2 done (JavaScript, TypeScript and PHP). [x] Q8 C++ and Rust done. [x] Q8 SQL. [x] Q9 first-release Code Fixer and Scorpion content. [ ] Q10 playtest
- [ ] 3D art direction document (palette, proportions, eye rule)
- [ ] Updated diagrams (use case, class, activity, sequence, ERD), including the feedback

### Phase 2: Server and database (`Server/`, `Database/`)

- [x] Choose the hosting service: Render
The steps follow section 19 of `Design/Eden_V2_Server_Design.pdf`. S1 through S7 record the original milestones. Section 2 gives the latest test totals.

- [x] Tables written and tested (see `Database/schema_postgres.sql` and migration `002_server_support.sql`)
- [x] The API contract: `Server/openapi.yaml`
- [x] S1 Skeleton: solution, `/health`, `/health/db`, `/status`, error shape, Dockerfile, migration runner (38 tests + 2 against a real PostgreSQL pass). [ ] Deployed to Render (Docker image not yet built; waits for the go-ahead to create Render resources)
- [x] S2 Players: `POST /me` (the game introduces itself with its player key), the key check on every call, name, teacher code, delete my data; the optional account (add, log in, log out, change password, reset by an administrator; Argon2id); rate limits. 99 tests pass (29 against a real PostgreSQL)
- [x] S3 Content. The importer and `GET /content/questions/{language}` support 2,284 questions, 135 Code Fixer programs, 27 Scorpion programs and 9 finales. Migrations 003, 005 and 006 cover content, question tags and the separate `scorpion` kind.
- [x] S4 Core and runs. `Core/Eden.Core` replays runs for `POST /runs` and `POST /sync`. The server also supports `GET /runs/{id}`, history, statistics, inventory, saves and mode unlocks. Eight modes have server validation, including Story through the finale. See phases 6 and 7.
- [x] S5 Boards, Daily Challenge, shop, achievements: `GET /leaderboards/{mode}/{language}` (all, today, week, friends), the Daily Challenge (`GET /daily/{language}`, its board, runs of mode `daily`, streak), `GET /shop`, `POST /shop/purchases`, `PUT /me/profile` (costume), `GET /me/achievements` and the rules of the 30 achievements (24 were earnable at S5). 117 Core tests and 194 server tests pass (80 against a real PostgreSQL)
- [x] S6 Friends, Duels, classes, administration: `POST/GET /friends`, accept, remove, block (20 requests a day); Duels against a friend or the ghost of Rook (`POST/GET/DELETE /duels`; the result is a run with `duelId`; Elo step of 24, 100 coins for the first 3 wins of a Bangkok day); classes (`POST/GET /classes`, join with the code, results, CSV export, close, leave; a run with `classId`); administration (teacher codes, ban, switch a question off, list of rejected and flagged runs). `Eden.Core` has the rules of a Duel and the draw of a fixed set, and the run checker now checks the modes Duel and Class Mode. Migration `004_social_support.sql`. 140 Core tests and 220 server tests pass (106 against a real PostgreSQL); Duelist, Rival Friend and Teacher's Pet became earnable at S6 (27 of 30)
- [x] S7 Hardening: 14 security tests and a contract test (the routes of the server are the 52 calls of `openapi.yaml`); the load test `Server/loadtest/load.mjs` (100 players, 200 readers: 1,602 calls, 0 problems on a computer); backup and restore without `pg_dump` (`Eden.Tools.Backup`); `ops/` (demonstration setup, keep-alive, purge of runs older than two years); `Server/DEPLOYMENT.md`. Two real faults found and fixed (a null character gave 503; a name ending with a new line passed the server and failed the database). 140 Core tests and 241 server tests pass on a real PostgreSQL 19. [ ] Deployed to Render, built with Docker, load test against Render: not done

### Phase 3: Online layer in the game

- [x] **Decision (19 Dec 2026):** the online layer is a plain C# library, `Client/Eden.Client` (.NET Standard 2.1, no Unity code), and not code inside the 2D game of version 1: that game has the version 1 rules and question files, and will be replaced by the 3D game. The screens move to phase 4.
- [x] Local SQLite cache so the game works offline and sends results later: `SqliteClientStore` behind `IClientStore`; the outbox, the run log, saves, and the last answer of every read call
- [x] The logic of the name box (a skipped box gives `Coder_48213`; a name that the server refuses is reported), Protect my progress, I already have an account (with the question before the progress of the computer is replaced), log out, change password, delete my data, profile with the friend code, run history, statistics. [ ] The screens themselves (phase 4)
- [x] Reading the boards (all, today, week, friends), the Daily Challenge, friends, Duels, classes, achievements, shop and inventory, with the last answer kept for offline. [ ] The screens (phase 4)
- [x] Cloud save. The newer save wins and another computer pulls the saves on login. The Unity slice uses `Eden.Client` with SQLite and System.Text.Json.
- [x] Verify queued runs against the server in all nine languages for Code Fixer and Chapter 6 Scorpion.

### Phase 4: 3D vertical slice (`Game/`)

- [x] New Unity 3D project (URP) in `Game/` (Unity 6000.6.9f1, URP 17.6; made from the URP template in batch mode)
- [x] Third-person controller (WASD, new Input System), follow camera (right mouse turns it), interaction (E at a gate)
- [x] One room (Eden Village in grey boxes) with the Coder and a Byte Spider as PLACEHOLDER shapes (the approved designs are not in the game: they go in only when the team says so), and two gates that open the quiz (3 questions each = one stage of the Story). Built from code by `Editor/SceneBuilder.cs`
- [x] The original Unity slice used `Eden.Core` and `Eden.Client` as local packages. All 41 fixtures available then passed in Unity. The slice passed 47 EditMode tests and 2 PlayMode tests.
- [x] Ran **Eden > Sync shared files** and retested Unity with the current Python bank and the shared fixtures (19 Dec 2026): 61 EditMode and 6 PlayMode tests pass.
- [x] Windows build (`Game/Build/Windows/EdenSlice.exe`, 102 MB). The build plays itself with `-eden-autoplay` against a real server: 6 answers sent, verified, score 755 on the screen and 755 from the server. [x] Played by hand by the user on 19 Dec 2026 (walk, E, 1-4, Space, R): it looked and worked well

### Phase 5: Low-poly art

- [x] Options sheets for the 13 new characters (`Characters3D`)
- [x] 3D versions of the Coder and the Girl (same designs as the 2D ones); [x] new designs for the Byte Spider (The Web Weaver) and the Overlord (The Spider King) chosen
- [ ] Models, rigs and animations for all 17
- [ ] Environments: Eden Village, 6 chapter areas, the Overlord's tower
- [ ] Subtitle screen (Style A) built in Unity

### Phase 6: Story and questions

- [ ] Dialogue system and cutscenes
- [ ] 6 chapters with 3 stages and a mini-boss each; prologue and finale
- [ ] Build Unity screens for fill in the blank, put lines in order, predict the output and find the bug.
- [x] Question bank with 250 slots per language. **Done for all 9 languages** (Python, Java, C#, JavaScript, TypeScript, PHP, C++, Rust, SQL: 250 slots each, 2,284 questions, checked by running the code where a program can check it); a human review of the fact questions and of the AI-written hints and explanations is still open
- [x] Code Fixer programs, first release: **135 written and checked (15 for each of the 9 languages)**: format `fixerPrograms` in the question files, server import and content call, checker (`check_fixer`), `authoring/<language>/fixers.py`. [ ] The 30 for each language (270 in all) come later. [ ] A human review of the hints and explanations of the programs.
- [x] Zero-Day Scorpion content. All 27 Chapter 6 programs use `scorpionPrograms`, three per language with a passcode and three repairs each. Migration 006, import, download and client model included.
- [x] Chapter 6 Scorpion scoring, server validation and offline sync for all 27 programs.
- [ ] Build the Chapter 6 Scorpion fight in Unity. Review the player feedback and test the timer with students.
- [ ] All game text in formal English

### Phase 7: Modes

- [x] Code Fixer scoring, `POST /runs` validation, offline sync, points leaderboard and Code Fixer 50 achievement.
- [ ] Add Boss Rush server validation, the last of the nine modes.
- [x] Code Fixer gameplay screen in Unity (key C, ten programs, mistakes, explanations, result from the server; see the log of 19 Dec 2026). [ ] The Code Fixer leaderboard screen.
- [ ] Complete the Unity screens for Story, Practice, Time Attack, Survival, Boss Rush, Daily Challenge, Duel and Class Mode.

### Phase 8: Progression features

- [x] Server support for progression, shop, inventory, statistics and boards. Code Fixer 50 brings the implemented achievement rules to 28 of 30.
- [ ] Complete the `eden_reborn` and `boss_rusher` achievement rules.
- [ ] Unity screens for coins, XP, player level, shop and costumes
- [ ] Unity controls for 50/50, Freeze, Shield, Extra Hint and Streak Saver
- [ ] Achievements, statistics page, friends leaderboard
- [ ] Settings: volume, graphics, key bindings

### Phase 9: Polish

- [ ] Music for each chapter (extend the sound maker), footsteps, effects
- [ ] Loading screen, camera and light effects, speed on the Windows build

### Phase 10: Testing and build

- [x] Run the Core rules and database checks for the Q9 milestones.
- [ ] Repeat the suites for the final build, including all four backup tests on standalone PostgreSQL.
- [ ] Playtests with students and a short feedback form
- [ ] Windows build tested on other computers
- [ ] Keep the F7 to F12 test keys until demonstration day

### Phase 11: Documents

- [ ] Report chapters 2 and 3, diagrams, ERD, the Design presentation and its script
- [ ] Demo script and a short backup video

---

## 4. Characters (17)

Eye rule: the Byte Spider and the regular enemies have 1 red eye, mini-bosses have 2, the Overlord has 3.
Each character is a low-poly options sheet in `Characters3D/<name>_options/`. Nothing is in the game yet.

| Character | Role | Choice |
|-----------|------|--------|
| The Coder | Hero | **3D made, same design as the 2D Coder** (`Characters3D/coder_options`); confirm it matches |
| The Girl of Eden | Locked in the cage | **3D made, same design as the 2D Girl** (`Characters3D/girl_options`); confirm it matches |
| The Byte Spider | Regular enemy and question gate | New design, **chosen: design 2, The Web Weaver** (`Characters3D/byte_spider_options`) |
| The Overlord | Final boss, 3 red eyes | New design, **chosen: design 1, The Spider King** (`Characters3D/overlord_options`) |
| The Keeper of Eden | Mentor, gives the quest | Design 1, The Gold-Robed Sage |
| Nibble | Companion that gives hints | Design 1, The Lantern Bot |
| Mira the Merchant | Shop | Design 3, The Stall Keeper |
| Rook | Rival, Duel mode | Design 3, The Hacker Rival |
| Professor Syntax | Host of Practice and Class Mode | Design 4, The Wizard Teacher |
| Typo Moth | Mini-boss, chapter 1 | Design 3, The Glitch Moth |
| Loop Worm | Mini-boss, chapter 2 | Design 2, The Coil Serpent |
| Scroll Beetle | Mini-boss, chapter 3 | Design 4, The Stack Beetle |
| Crown Wasp | Mini-boss, chapter 4 | Design 4, The Knight Wasp |
| Leak Slug | Mini-boss, chapter 5 | Design 4, The RAM Slug |
| Zero-Day Scorpion | Mini-boss, chapter 6 | Design 4, The Countdown Scorpion |
| Glitch Beetle | Regular enemy, patrols | Design 2, The Pixel Beetle |
| Pop-up Fly | Regular enemy, Time Attack and Survival | Design 3, The Bubble Fly |

Optional extras not decided yet: nine Language Guardians (one mascot for each language), the First Coder (a
story twist figure), six costumes for the Coder in the shop.

---

## 5. Campaign: about 26 steps (proposal, to confirm in the design document)

The four old names stay as ranks the player earns. The ladder has 8 ranks: Beginner, Apprentice, Amateur,
Skilled, Professional, Expert, Master, Legend.

| Part | Place | Teaches | Mini-boss and twist |
|------|-------|---------|---------------------|
| Prologue | Eden Village | Tutorial | - |
| Chapter 1 | The Garden Gate | Variables, data types | Typo Moth: answers differ by one letter |
| Chapter 2 | The River of Loops | Conditions, loops | Loop Worm: the timer restarts once |
| Chapter 3 | The Library of Functions | Functions, strings, collections | Scroll Beetle: put the lines in order |
| Chapter 4 | The Tower of Objects | Classes (SQL: joins) | Crown Wasp: no hints |
| Chapter 5 | The Data Tunnels | Algorithms, errors (SQL: aggregates) | Leak Slug: the timer shrinks |
| Chapter 6 | The Bug Fortress | Debugging, advanced, security | Zero-Day Scorpion requires three separate programs after 18 questions. Each program has a 45-second clock and takes two hit points when repaired. |
| Finale | The Overlord's Tower | Final program | The Overlord |

Each chapter: 3 stages and a mini-boss, so about 4 steps; 6 chapters, a prologue and a finale give about 26.

---

## 6. Modes (9)

| Mode | What it is | Online |
|------|------------|--------|
| Story | The full campaign with saves | Cloud save |
| Practice | Choose language and topic, no Bugs, explanation after every answer (host: Professor Syntax) | No |
| Time Attack | Most correct answers in 3 minutes | Leaderboard |
| Survival | Endless, harder each round, ends at 5 Bugs | Leaderboard |
| Boss Rush | All the bosses in a row | Leaderboard |
| Code Fixer | Repair up to ten programs. The third mistake ends the run. | Finished runs rank by language and points |
| Daily Challenge | The same 10 questions for everyone each day | Daily leaderboard |
| Duel | Same questions as another player; compare score and time (rival: Rook) | Yes |
| Class Mode | A teacher makes a class code; students join; the teacher sees results | Yes |

If time is short, cut Duel and Class Mode first, then Code Fixer.

---

## 7. Technical plan

```
Unity client (Windows)  <--HTTPS/JSON-->  ASP.NET Core Web API  <-->  PostgreSQL
        |
  local SQLite cache (play offline, send results later)
```

- The rules in `Core` (bug cell, timer, final challenge) stay plain C# and keep their tests.
- The client can download questions and programs by language, use local content offline and queue runs for later sync.
- No account is needed to play; an optional account (username and password) recovers the profile on another computer. No e-mail, no real name. Keys are stored only as SHA-256 hashes and passwords only as Argon2id hashes.
- The server replays the answer log and computes rewards from stored questions and programs. It caps claims such as world coins that the log cannot verify.

---

## 8. Rules we keep

- Character art is designed as options sheets first and is **not added to Unity until the user says so**.
- All text players read is **formal English**, including character speech.
- Palette: navy `#14182b`, button blue `#2e3763`, gold `#c9a24b`, red `#d1495b`, cream `#e8e2cf`, skin `#e8b88a`.
  Enemies are violet `#3a2d52` with gold circuit lines and red eyes.
- The **F7 to F12 test keys stay** until demonstration day.
- Version 1 stays untouched as the safe fallback.

---

## 9. Open questions and notes

- [ ] Paste the diagram feedback from the presentation, so each comment is placed in a phase.
- [x] Hosting: **Render** (decided 18 December 2026). To remember: a free web service sleeps after 15 minutes and wakes in about a minute; a free database expires after 30 days (14 days of grace) and holds 1 GB; ASP.NET Core runs there as a Docker image. Plan: free while building, paid database before real players and the demonstration.
- [x] Complete all three language waves, including C++, Rust and SQL in wave 3.
- [ ] Interface in Thai as well as English? (game text rule says formal English)
- [ ] Optional extras: Language Guardians, the First Coder, Coder costumes: keep or drop?
- [ ] The Glitch Beetle and the Glitch Moth share the word "Glitch". Kept for now; rename to "Patrol Beetle" if wanted.
- [x] Use the shared spine, the authoring scripts and the execution checker to produce and check the 2,250 planned questions.

Risks: the 3D art workload; the speed of a 3D game on weaker computers; too many modes for the time (see
section 6); keeping the question quality while the number grows.

---

## 10. Where things are (inside the DTI413 Project folder)

| What | Where |
|------|-------|
| This tracker | `Eden_V2/V2_Track.md` |
| Current status, setup and next steps | `Eden_V2/HANDOFF.md` |
| Overview of this folder | `Eden_V2/README.md` |
| Low-poly character sheets (open the HTML files by double-click) | `Eden_V2/Characters3D/<name>_options/<Name>_Options.html` |
| Character designs and sheet builder | `Eden_V2/Characters3D/src`, `build_sheet.js` (how-to in its `README.md`) |
| The story of version 2 (PDF) and the script that builds it | `Eden_V2/Design/Eden_V2_Story.pdf`, `Design/build_story_pdf.py`; the pictures in it are in `Design/Story_Art` |
| Game Design Document (PDF) and its builder | `Eden_V2/Design/Eden_V2_Game_Design.pdf`, `Design/build_gdd_pdf.py` |
| Question plan, blueprint and coverage report | `Eden_V2/Design/Eden_V2_Question_Plan.md`, `Eden_V2/Content/plan` |
| Other design documents (to come) | `Eden_V2/Design` |
| Unity project and playable Windows slice | `Eden_V2/Game` |
| Server design (PDF) and its builder | `Eden_V2/Design/Eden_V2_Server_Design.pdf`, `Design/build_server_pdf.py` |
| The API contract (OpenAPI) | `Eden_V2/Server/openapi.yaml` |
| Client library (phase 3) | `Eden_V2/Client` (`EdenClient.sln`, see its README) |
| Server code (S1 to S7 done) | `Eden_V2/Server` (`EdenServer.sln`, see its README) |
| Question files of version 2 (questions, `fixerPrograms`, `scorpionPrograms`, `finalChallenge`) | `Eden_V2/Content` (`questions/<language>.json`, `manifest.json`); the sources are `Content/authoring/<language>/r0..r6.py`, `fixers.py` and `scorpions.py`; the checker is `Content/tools/verify_questions.py` |
| Shared rules (game and server) | `Eden_V2/Core` (`Eden.Core`, tests, `fixtures/`) |
| Database scripts, tests and ERD pictures | `Eden_V2/Database` (start with its `README.md`) |
| Database design (PDF) and its builder | `Eden_V2/Design/Eden_V2_Database_Design.pdf`, `Design/build_db_pdf.py` |
| Version 1 game and tracker | `TheLastCipherOfEden`, `Project_Track.md` |

---

## 11. Log

- **18 Dec 2026**: Instructor feedback received. Plan agreed: 3D low-poly, online server, Windows only, more
  steps, modes and features. 17-character cast approved. Subtitles Style A chosen. Options sheets made and
  chosen for the Keeper, Nibble, Mira, the six mini-bosses, Rook, Professor Syntax, the Glitch Beetle and the
  Pop-up Fly. `Eden_V2` folder and this tracker created.
- **18 Dec 2026**: Story bible first draft written as a PDF (`Design/Eden_V2_Story.pdf`).
- **18 Dec 2026**: The Coder and the Girl of Eden made in 3D with the same design as in 2D. Four new design options each made for the Byte Spider and the Overlord (the user wants new designs for them).
- **18 Dec 2026**: Byte Spider = design 2, The Web Weaver; Overlord = design 1, The Spider King. The story PDF was rebuilt with all 17 low-poly pictures. Next: 3D models, rigs and animations (phase 5), the game design document and the database design (phase 1).
- **18 Dec 2026**: Game Design Document v2 first draft written as a PDF (`Design/Eden_V2_Game_Design.pdf`).
- **18 Dec 2026**: Database designed: PostgreSQL schema (29 tables), seed data, the game's SQLite schema, 11 queries, 7 ERD pictures and a 17-page design document. Tested with PGlite and SQLite: 82 checks pass.
- **18 Dec 2026**: Hosting decided: Render. The design documents were updated with the points to watch.
- **18 Dec 2026**: Server designed: `Server/openapi.yaml` (50 calls, validated), the 24-page `Design/Eden_V2_Server_Design.pdf` (how a run is checked, login, sync, boards, Duels, classes, security, Render, order of work S1 to S7). Migration `Database/002_server_support.sql` added for what the design found missing (93 database checks pass). The new open decisions are in section 20 of the server design.
- **18 Dec 2026**: Two decisions: **no accounts** (no sign-up, no password, no log-in; the game makes a secret player key and introduces itself with `POST /me`; friends by friend code; teachers by teacher code) and **Bangkok date and time**. Applied to `schema_postgres.sql` (27 tables: `accounts` and `refresh_tokens` removed, `players.id`, key hash, name, friend code; functions `bangkok_today()`, `bangkok_day_start()`, `bangkok_week_start()`), `queries.sql` (Q4 from 00:00 Bangkok), `schema_sqlite.sql`, the 4 test files (102 checks pass), the 7 ERD pictures, `Server/openapi.yaml` (47 calls on 39 paths, validated) and the Game, Database and Server design PDFs (rebuilt).
- **18 Dec 2026**: Decision changed after seeing the cost of "no accounts at all" (a lost save file loses the profile): **an account is optional**. The game still starts with no sign-up; Settings has "Protect my progress" (`POST /me/account`) and "I already have an account" (`POST /auth/login`, which adds the key of the computer to the profile). Applied to `schema_postgres.sql` (28 tables: `players` has an optional unique username and password hash, new `player_keys`), `schema_sqlite.sql`, the tests (111 checks pass), the ERD, `Server/openapi.yaml` (52 calls on 44 paths, validated) and the three design PDFs (Server 27 pages, Database 19, Game 22). Lost passwords: an administrator sets a temporary password.
- **18 Dec 2026**: Decided: a lost password is reset by an administrator with a temporary password, after a supervisor checks who the player is (no e-mail). The server design (section 20) and the database design were rebuilt.
- **18 Dec 2026**: **S1 done**: `Server/EdenServer.sln` (.NET 10; projects Domain, Data, Api, Tests). `GET /api/v1/health`, `/health/db`, `/status` (Bangkok time, content version, released languages), the one error shape with request ids, 256 KB limit, version gate, JSON logs, migration runner that builds an empty database from `Database/` scripts (tested against PGlite over the real PostgreSQL protocol). `Dockerfile` and `render.yaml` written but not built or deployed (no Docker on this computer; no Render resources created).
- **18 Dec 2026**: **S2 done**: players, the player-key check, the optional account and rate limits. 9 new calls in `Server/` (`POST /me`, `GET/DELETE /me`, `PUT /me/name`, `POST /me/teacher`, `POST /me/account`, `PUT /me/password`, `POST /auth/login`, `POST /auth/logout`, `POST /admin/players/{friendCode}/reset-password`). Argon2id passwords, SHA-256 key hashes, 5 keys for each profile, login limits (10 a minute for an address, 5 wrong passwords in 10 minutes for a username), limits for unknown keys and for new profiles. 99 tests pass; the 29 that need a database run against PGlite over the real PostgreSQL protocol. Decisions made while building: a profile without an account cannot log out; at login a fresh profile of this computer is replaced without asking only if it has no progress (no run, XP, coins or teacher role).
- **18 Dec 2026**: **S3 done**: `Eden_V2/Content/` holds the 495 questions of version 1 as files of version 2, each with a region and a topic (a provisional guess made by `convert-v1`; to be corrected by hand and replaced by the real question plan). The importer checks every file (lists all problems), writes in one transaction and can be run again safely; the server imports the files when it starts. `GET /content/questions/{language}?since=N` gives the new and changed questions, the switched-off ones (`removed`) and the final program. A language that is not released gets 422. Migration 003 adds `programs.description`. All 54 pairs of language and region have fewer than the 24 questions a region needs: many more questions must be written.
- **18 Dec 2026**: **S4 done**: `Core/Eden.Core` is the new home of the rules (plain C#, .NET Standard 2.1, shared by the game and the server; the game of version 1 is untouched): Bug cage, scoring, XP, levels, ranks, unlocks, and `RunReplay`, which plays a run from its answer log. 31 fixtures with hand-worked numbers. The server checks a run in the steps of its design (known run, shape, content, timeline, replay, rights, one transaction), keeps a refused run with its reason, and pays only the checked score, XP and coins; it adds `POST /runs`, `GET /runs/{id}`, `POST /sync`, `GET /me/history`, `/me/stats`, `/me/inventory`, the cloud saves, and the modes that open when chapters are won. Decisions made on the way are listed in section 9.1.1 of the server design. Stage 4 modes checked so far: Story, Practice, Time Attack, Survival. 88 Core tests and 173 server tests pass.
- **18 Dec 2026**: **S5 done**: the shop (one transaction with the player's row locked; the id of the game makes a purchase safe to send twice), the leaderboards (the position is a row number; a key is not needed to read; Survival splits answers and points), the Daily Challenge (a set made by the first call of the day from a seed; checked by date, by set and once; coins 50 + 10 for each earlier day of the streak, up to +70), and the achievements (rules in `Eden.Core`, counters in `player_counters`, granted in the same transaction as the run or the purchase). Not yet earnable: Eden Reborn, Boss Rusher, Code Fixer 50, Duelist, Rival Friend, Teacher's Pet. A real bug was found by testing with the game's time zone: a run sent with +07:00 was refused by the database (Npgsql takes only offset 0); it is fixed and the tests now send +07:00. 117 Core tests and 194 server tests pass.
- **18 Dec 2026**: **S6 done**: friends, Duels, classes and administration. 20 calls that were only in the contract are now real. Friends: a request is one row, accepting adds the opposite row, two requests make a friendship, a block can only be lifted by the player who set it, 20 requests a day. Duels: the 10 questions are drawn when the Duel is made (5 from each of the two regions of the band) and kept; the result is a run with `duelId`, checked like the Daily Challenge; when the second run is verified the Duel is decided in the same transaction (winner by score then time, Elo step with factor 24 for friends, none for Rook; 100 coins for the first 3 wins of a Bangkok day); Rook's side is played from the seed and his numbers are kept. Classes: a teacher makes a class with 5 to 50 fixed questions spread over chapters 1 to 6; students join with the 6-character code; a class run must answer the whole set; the teacher sees one line for each student, the 10 questions missed most, and a CSV file. Administration: teacher codes of 14 days, ban and unban, a question switched off stays off after the importer runs again (`questions.admin_off`), the list of rejected and flagged runs. Found while building: a first idea of `DELETE /friends` would have let a blocked player lift the block, so a block can be removed only by its owner; and the importer would have switched a question on again at the next start, which migration 004 prevents. 140 Core tests (41 fixtures) and 220 server tests (106 against a real PostgreSQL) pass; `openapi.yaml` is still valid (52 calls on 44 paths); the server design PDF was rebuilt (33 pages). Next: S7 (load test, security tests, backup, the demonstration setup) and the deployment to Render.
- **19 Dec 2026**: **S7 done** (except the deployment). Security: 14 tests against a real PostgreSQL (every call that needs a player answers 401 without or with a bad key; a key in the address or another header is not a key; extra fields give no role, coins or level; SQL and other attack texts in 20 calls never give 500 and the tables stay; broken, huge and deeply nested JSON; no key, password, body or key hash in a log line; no CORS or cookie; the limits) and a contract test (the 52 routes of the server are the 52 calls of `openapi.yaml`). Two real faults found by them: a text with a null character gave 503 (now 422, and every PostgreSQL data exception is 422), and a name that ended with a new line passed the .NET check but failed the database check (the patterns now end with `\z`). Load test: `Server/loadtest/load.mjs`; PGlite cannot run overlapping calls, so a real PostgreSQL 19 was used (the npm package `embedded-postgres`, installed outside the project): 100 players with 2 runs and 200 readers, 1,602 calls, no error, slowest 95th percentile 482 ms (a burst of 100 new profiles), board 337 ms; not yet against Render. The whole test suite was also run on that PostgreSQL: all 241 server tests pass. Backup: `Eden.Tools.Backup` (backup, inspect, restore; one snapshot, all-or-nothing restore, no pg_dump), `ops/purge_old_runs.sql`, `ops/demo_setup.mjs`, `ops/keepalive.ps1`, and `Server/DEPLOYMENT.md` (first deploy, free-plan facts, backup, load test, the demonstration, what can go wrong). Server design PDF rebuilt (34 pages, with section 18.1). Still to do: create the Render resources, build the Docker image, run the load test and the demonstration setup against Render. Next: phase 3, the online layer in the game.
- **19 Dec 2026**: Decided: the story is not shortened. For the demonstration on the last day a separate route of about 15 minutes is planned (Prologue, one stage and general of a middle chapter, the finale, then boards, class results and the ghost Duel), using the test keys and `Game__UnlockAll`.
- **19 Dec 2026**: **Phase 3: the client library** `Client/Eden.Client` (see its README). `EdenClient` makes the player key on the first start, keeps a small SQLite database (profile, outbox, saves, run log, the last answer of every read call), connects (`/health` with up to 60 seconds for a sleeping server, `/status`, newer questions), and syncs up to 20 results at a time in order; the server's level, XP and coins replace the local ones. Handled and tested against the real server: first contact, a skipped or refused name, a game that is too old, runs played offline and sent later, 25 runs in batches, a run sent twice, a run that is rejected (with a formal reason), a server that dies in the middle of a sync or whose answer is lost, a server that has forgotten the player, a banned player, saves with newer-wins, purchases that the shop refuses, an account on two computers, the question before progress is replaced, log out, delete my data, reads from the cache when offline, the Daily Challenge and Duels with an answer at once, friends, and a class from the teacher's and the student's side. 36 tests (12 need nothing; 24 use the real server and a PostgreSQL). The SQLite package of the first choice (`SQLitePCLRaw` 2.1.x) carries a SQLite with a known vulnerability (CVE-2025-6965), so the library uses the 3.x bundle. Risks for phase 4: SQLite and System.Text.Json have to be put into the Unity project (the library has not been built inside Unity yet).
- **19 Dec 2026**: **Phase 4: the vertical slice** in `Game/` (see its README). A new Unity 6000.6.9f1 URP project, with `Eden.Core` and `Eden.Client` used in place as local packages (so there is one copy of the rules, shared with the server). New `LiveRun` in `Eden.Core` plays the run again after every answer with the server's own replay. The slice: Eden Village in grey boxes, the Coder and a Byte Spider as placeholder shapes, two gates, six questions of chapter 1 (one stage), the Bug cage, the timer, feedback with the explanation, and the result of the stage from the server. The scene is built from code. Tests: 47 EditMode (41 fixtures in Unity, the question file, a stage, SQLite, the client offline) and 2 PlayMode (the scene played through the keys' own calls). The Windows build plays itself against a real server and a real PostgreSQL: score 755 on both sides. Screenshots of the build were looked at: the first version had unreadable white text on the sky and a footer on top of an answer; both were fixed. Changes to the shared libraries to make Unity read them: bin/obj moved to `.build`, `package.json` and asmdef files added, the client's schema is C# text, the client's DLLs are in `Client/Eden.Client/Plugins`. Not done: a person has not played it on a keyboard; no sound; only Python and multiple-choice questions.
- **19 Dec 2026**: Git cleanup. Version 1 changes committed on `main` (`8ad41ca`: 17 sequence diagrams, rebuilt Design_Eden deck and script, game guide, Project_Track), tagged `v1.0-2d-presented`, and the `v2` branch created from it. `Eden_V2` is not committed yet.
- **19 Dec 2026**: **Question plan started** (first draft). Counted the 495 questions of version 1 against a blueprint of 250 questions for each language (2,250 in all): only 149 fit as filed, 483 can be reused if re-sorted by topic, so about 1,767 are still to write (plus 270 Code Fixer and 27 Scorpion programs). Found: no questions yet of the types fill in the blank, predict the output and put the lines in order; almost nothing on classes, inheritance and searching; the correct answer is D in only 14% and is the longest choice in 51% (to fix when reusing); only 41% have a hint. The importer rejects `FillBlank` and `PredictOutput` although the database allows them (decision D2). Next: decide D1 to D6.
- **19 Dec 2026**: Question plan decisions D1 to D6 all accepted (250 questions for each language; `FillBlank` and `PredictOutput` in the importer; the tag `close_choices`; three waves; a hint for every question; 15 Code Fixer programs for each language first). **Step Q2 done**: `ContentCatalog` knows `FillBlank` and `PredictOutput`; a question may carry `"tags": ["close_choices"]` (read, checked, written back, imported, given by `GET /content/questions/{language}`; a changed tag counts as a changed question); new migration `Database/005_question_tags.sql` (`questions.tags text[]`) with `test_migration_005.js` (7 checks); `openapi.yaml` and the client model `QuestionFile.Tags` updated. 147 Core tests, 36 client tests and 246 server tests pass on PGlite; the 4 backup tests (they need a real PostgreSQL) were skipped, and one of them now expects migration 005. The hint rule (D5) is not enforced by the importer, because the 495 old questions would all give warnings; the checker of step Q3 will enforce it. Next: Q3, the checker `verify_questions.py`.
- **19 Dec 2026**: **Step Q3 done**: the question checker `Content/tools/verify_questions.py` (with `README.md`, `test_verify.py` with 31 tests, and `Content/verify/` for the entries and the report). It checks the rules of the plan (formal English, hint, explanation, choices, code box, blank, order, tag, topic of the region, balance of the answers, duplicates) and runs the code of a question with the real tool of its language (Python, Node.js, tsc, PHP, javac, dotnet, g++, rustc, SQLite) and compares the result with the correct choice. The old snippets are wrapped into programs (`// in main:` splits declarations from statements). Result on the 495 questions of version 1: **249 are checked by running their code and none is wrong**; 246 are marked review (no program can check them); the rules give 0 errors and 655 warnings (288 questions without a hint, 346 with a topic that is not in the plan of their region, 11 warnings about the place of the correct answer in 6 files, 9 files where the correct answer is often the longest). The tests prove that a wrong answer is found in each of the 9 languages. One SQL question needed an entry in `Content/verify/sql.json` because its text describes a second table. Next: Q4, re-sort the 483 reusable questions and fix the warnings.
- **19 Dec 2026**: **Step Q4 done**: the 495 questions of version 1 are in the slots of the blueprint. `Content/tools/resort_questions.py` moved 387 questions to the region where the plan teaches their topic (the easiest of a topic go to the earliest region; ids unchanged) and balanced the place of the correct answer (A 25%, B 25%, C 25%, D 24%; 360 questions had their choices swapped). All 288 missing hints were written (`set_hints.py`): every question now has one. One duplicate between JavaScript and TypeScript was removed. The checker still passes every program (249 run, 0 wrong) and gives 0 errors; the only warnings left are the long correct answers of the old questions (44 to 60% of them; the new questions will bring each file under 35%). **Finding**: honest sorting shows the old bank is empty exactly where the new game needs depth: region 4 (Tower of Objects) has 0 to 4 questions in each language, regions 5 and 6 have 0 to 4 (SQL: 21 and 15). The server test that wanted 5 questions in every region was changed to the prologue and regions 1 to 3, plus a new test that every question is in a region that teaches its topic. `manifest.json` stays at content version 1 until the first deployment. 147 Core, 36 client and 247 server tests pass (4 backup tests skipped). Next: Q5, the spine of 250 concept slots.
- **19 Dec 2026**: **Step Q5 done**: the spine of the question bank, `Content/plan/spine_general.txt` and `spine_sql.txt` (see `Content/plan/README.md`). Each file has 250 concept slots, one for each question of one language, with a topic, a type, a difficulty and a one-sentence concept (for example "R4-08, classes, predict_output, 3: the output of a class whose constructor sets two fields and whose method prints one of them"). The slots come from `spine_matrix.json`, a table of how many questions of each type each topic gets in each region; its row and column sums equal the blueprint, so no combination was left to chance. `spine.py check` verifies every line against the blueprint (topic, type and difficulty counts for every region, no duplicate concept, formal English, at least 10 slots of region 1 marked `[close_choices]` for the Typo Moth: 12 in each file), and 9 tests in `test_spine.py` prove that it finds a changed type, a missing line, a short concept, a contraction and a missing mark. The Rust differences (structs and traits for classes and inheritance, `Result` for errors) are written in the header of the general file and in 9 `[rust: ...]` notes. The concepts are a first draft: they say WHAT a question tests, not its wording, and some will be changed while the first language is written. Next: Q6, wave 1 (Python first), using the spine and the checker.
- **19 Dec 2026**: **Q6, wave 1: Python done.** The 250 slots of the general spine are all filled for Python: 52 of the old questions were placed in slots (some moved to a later topic: the JSON, memoisation and grid questions to region 5 and 6; 3 old questions stay as extras, so the file has 253), and **198 new questions** were written in 7 files (`Content/authoring/python/r0.py` to `r6.py`, with the helpers `authoring.py` and `build.py`). All 12 slots that need `close_choices` for the Typo Moth in region 1 are written with choices that differ by at most 3 characters. The checker runs 165 of the 253 questions with the real Python and finds **no wrong answer, no error and no warning** (88 are fact questions that no program can check: they are marked review, and I wrote their hints and explanations myself, so a person should read them). The tests of the checker prove that a flipped answer is found. The checker found real problems while the questions were written: an annotation `count: Int = 5` does not fail in Python 3.14 and later (the question was changed), and the first measure of the longest answer counted equal lengths (numbers) as a hint (it now counts only a strictly longer answer; the limit is 35%). New ids are 100 + 100 x region + slot (101 to 740); the first plan with ids from 1000 collided with the synthetic questions of the server tests, so the ids stay below 1000. The server tests were changed to match the new content: the counts come from the files, and a question to put in order is answered with its order. 147 Core, 36 client and 247 server tests pass (4 backup tests skipped). Python is ready to be released (`releasedLanguages` in `Content/manifest.json` is still empty: the release goes with the first deployment). Next: Java and C# (the same 250 slots, different syntax), using the Python questions as the model.
- **19 Dec 2026**: **Q6, wave 1: Java done.** The 250 slots of the general spine are all filled for Java: 53 old questions placed (2 stay as extras, so the file has 252) and **197 new questions** in `Content/authoring/java/r0.py` to `r6.py`, ported from the Python questions of the same slot and rewritten in Java (Scanner, String, ArrayList, HashMap, classes with `extends` and `super`, exceptions, `throw`, `final`, `StringBuilder`, lambdas). The old Java snippets and the new ones are wrapped into programs by the checker and compiled with `javac`. Result: 176 of 252 questions are checked by compiling and running their code, with **no error and no warning**; the others are 76 fact questions. A second look showed that the check is weaker than the number says for some of them: when a question asks why code fails, or gives an explicit expected output (for example how often a loop prints), the checker verifies that the code behaves as the question says but cannot compare the answer choice with a result. The report now counts those: **39 of Java's 176 and 35 of Python's 165 passes are behaviour only** (so 137 and 130 compare the answer itself). Some ports needed another idea, because Java differs: `assert` is switched off by default, so the question about stopping on a wrong value uses `throw`; there is no shadowing of a local variable inside a method, so that question uses a local variable that hides a static field; a String compared with a number does not compile instead of printing Wrong. 147 Core and 247 server tests pass (4 backup tests skipped). Next: C#.
- **19 Dec 2026**: **Q6, wave 1: C# done, so wave 1 is complete** (Python, Java, C#). C# has all 250 slots filled: 51 old questions placed (4 stay as extras, so the file has 254) and **199 new questions** in `Content/authoring/csharp/r0.py` to `r6.py`, ported from the Java questions and rewritten in C# (`Console.WriteLine`, `string`, `List<T>`, `Dictionary`, `class Dog : Animal` with `virtual`, `override` and `base`, `foreach`, `DivideByZeroException`, `int.Parse`, LINQ, `using` statements). 177 of 254 are checked by compiling and running them with `dotnet`, with **no error and no warning** (39 of those check only the behaviour; the other 77 are fact questions). Differences from Java that changed a question: C# prints `True` and `False` with a capital letter and a double such as 90.0 as `90`; a division by the constant zero is a compile error (so the exception questions use a variable); the default sort of strings depends on the culture of the computer, so the sort question uses `StringComparer.Ordinal`; the default message of an exception is already a sentence, so the question about a helpful message does not rely on the old output. The checker found one duplicate that I made (the same code in two slots), and the question was changed. 147 Core and 247 server tests pass (4 backup tests skipped). Wave 1 totals: about 594 new questions in the three languages; the work for each language went faster because the Java and C# questions are ports of the Python ones. Python, Java and C# can now be released (`releasedLanguages` is still empty until the first deployment). Next: wave 2 (JavaScript, TypeScript, PHP).
- **19 Dec 2026** — **Q7 complete.** Wave 2 adds 595 questions across 21 authoring files. JavaScript has 254 questions (199 new, 167 execution checks, 14 behaviour only), TypeScript 251 (196 new, 171 checked, 17 behaviour only) and PHP 255 (200 new, 170 checked, 12 behaviour only). All three fill 250 slots and keep all 55 legacy IDs. The allocator reserves 15 Typo Moth slots per language so that old choices cannot displace the tagged questions. A new spine test covers this rule. The strict wave 2 checker found no errors or warnings. All three builds reproduce the same files. After each language, 32 checker, 10 spine, 147 Core and 247 server tests passed. PGlite stopped after each run. Four backup tests require real PostgreSQL and were skipped. Human review is pending for 252 questions without execution checks, the AI-written explanations and hints, and 94 retained legacy difficulty labels that differ from their nearest slots. The manifest remains unreleased. Wave 3 starts with C++.
- **19 Dec 2026** — **Q8, C++ complete.** Added 201 questions in `Content/authoring/cpp/r0.py` through `r6.py`. All 250 slots are filled. The 55 legacy questions account for 49 slots and six extras. The allocator reserves all 15 Typo Moth slots, with a maximum choice distance of three characters. The C++20 checker passed 177 of 256 questions, including 18 behaviour-only checks, with zero errors or warnings. A separate run matched all 165 expected outputs. The 79 review questions, the AI-written hints and explanations and 33 legacy difficulty labels differing from their assigned slots still need human review. The rebuild was identical. All 32 checker tests, 10 spine tests, 147 Core tests and 247 server tests passed. Four backup tests require PostgreSQL and were skipped. PGlite was stopped. The bank now has 1,885 questions. Rust and SQL remain in wave 3.
- **19 Dec 2026** — **Q8, Rust complete.** A second agent finished wave 2 (JavaScript, TypeScript, PHP) and C++; this session continued with Rust. Rust gained **197 new questions** in `Content/authoring/rust/r0.py` to `r6.py` (ported from the spine concepts and the Python, Java, C# and C++ questions, rewritten in Rust): structs with `impl` blocks and associated functions for classes; traits (default methods, supertraits, `Box<dyn Trait>`) for inheritance; `mod` and `pub` for privacy; `Result`, `match`, `if let`, `unwrap`, `parse` for errors; `Drop` for the idea of finally; closures; `File`, `OpenOptions`, `read_to_string`; `HashMap`, `HashSet`, `VecDeque`. All 250 slots are filled; 53 old questions were placed (ids 39 and 45 stay as extras, so the file has 252; 31 placed old questions keep a difficulty label that differs from their slot). `rust` was added to the languages for which `plan/assign_old.py` reserves the 15 Typo Moth slots, and to `plan/test_spine.py`. The Rust checker (rustc 1.96) passed **177 of 252 questions by running them (136 answer or order checks, 41 behaviour only)**; 75 are fact questions for review; **0 errors, 0 warnings**. The checker found real faults in questions that I wrote: a bare integer array has no method `abs()` (a type is needed), two answer sets were too far apart for the Typo Moth rule (more than 3 characters), and the share of strictly longest correct answers was 36% (limit 35%), so three distractors were lengthened. Flipping the correct answer on five checked questions made the checker fail all five. 32 checker, 10 spine, 147 Core and 247 server tests pass (4 backup tests skipped; PGlite stopped); Client, standalone database and Unity tests were not run. The bank now has **2,082 questions**; **only SQL (about 195) is left** of the 2,250, then Code Fixer (135) and Scorpion (27) programs. One older fault was also fixed: Java and C# question 605 had the same text and code box (the C# code box now uses a tuple swap), so the cross-language duplicate warning is gone. All tracker files were updated (`V2_Track.md`, `HANDOFF.md`, `Design/Eden_V2_Question_Plan.md`, `Content/plan/coverage_report.md`, `Content/verify/verify_report.md`, the memory note). Next: SQL.
- **19 Dec 2026** — **Q8, SQL complete: the question bank has all 2,250 slots.** SQL gained **202 new questions** in `Content/authoring/sql/r0.py` to `r6.py` on its own spine (`select`, `where`, order and logic, functions, `DISTINCT`, joins with `teams`, aggregates and `GROUP BY`/`HAVING`, subqueries, `UPDATE`/`DELETE`/`INSERT`, transactions, constraints, SQL injection and placeholders, fixing broken scripts). 48 old questions were placed (ids 39, 43, 45, 47, 49, 52, 54 stay as extras), so the file has **257 questions**. `sql` was added to the Typo Moth reservation in `plan/assign_old.py` and `plan/test_spine.py`. The checker (SQLite 3.53) passed **188 of 257 by running them (158 answer or order checks, 30 behaviour only)**; 69 are fact questions for review; **0 errors, 0 warnings**. Checker changes: a `setup` entry (SQL run first) now works in every mode, and the dot commands are written as `.mode list`, `.separator`, `.nullvalue` in that order (`.mode` had reset the null text). Faults found by the checker in questions that I wrote: a wrong order of two players with the same score, `REPLACE` keeps the capital letter, an unreliable row order in a join (now `ORDER BY`), close choices too far apart, and a 36% share of strictly longest correct answers (limit 35%). Flipping the correct answer on seven checked questions made the checker fail all seven. The server test `ShippedContentTests` was corrected for the SQL topics `order_lines` and `fixing_code`. 33 checker, 10 spine, 147 Core and 247 server tests pass (4 backup tests skipped; PGlite stopped); Client, standalone database and Unity tests were not run. Totals: **2,284 questions in 9 languages** (all 9 x 250 slots filled). Tracker files updated. Next: human review of the fact questions and the AI-written hints; Code Fixer (135) and Scorpion (27) programs.
- **19 Dec 2026** — **Q9 started: Code Fixer programs, format and Python (15 of 135).** Format: `"fixerPrograms"` in the question file of a language (title, description, difficulty, the broken lines, 1 to 3 errors with 4 fix choices, hint and explanation, no passcode, at most 14 lines). **Server:** `QuestionFileReader` reads and checks them (1 to 3 wrong lines, exactly 4 different fixes, no fix equal to the wrong line, hint and explanation, unique title, at most 14 lines), `ContentWriter` writes them, `ContentImporter` upserts them as `programs` of kind `fixer` (passcode NULL, difficulty 1 to 4; with `deactivateMissing` a program that is left out is switched off), `GET /content/questions/{language}` returns `fixerPrograms` and `removedFixerPrograms` (documented in `openapi.yaml`), the client model has both properties. No database migration was needed (the table `programs` already had `kind fixer`). **Authoring:** `FX(...)` and `E(...)` in `authoring/authoring.py`; `build.py` writes the programs and the entry `"fixers"` of `verify/<language>.json`; `authoring/python/fixers.py` has 15 programs (5 Beginner with 1 error, 4 Amateur with 2, 3 Professional with 2 to 3, 3 Legend with 3). **Checker:** `check_fixer_rules` and `check_fixer` in `verify_questions.py`: the repaired program must print the expected output; the broken program, each wrong line left alone and each wrong fix must fail or print something else. The first run found 4 programs where I had written the broken lines as the correct program, a wrong fix that gave the right result (`return n` for the base case of a factorial, `a, b = a + b, a` in Fibonacci), and one repeated choice; all were corrected. **Result:** Python 15 of 15 programs pass with 0 errors and 0 warnings. **Tests:** 39 checker tests (6 new), 10 spine, 147 Core, 257 server (10 new: reader, round trip, import, API slice, removal; 4 backup tests skipped; PGlite stopped); Client builds, its 24 database tests were skipped in this run. **Not done:** Code Fixer programs for Java, C#, JavaScript, TypeScript, PHP, C++, Rust and SQL (15 each), Scorpion programs (27), the replay check of the mode (`programKind fixer` in `POST /runs`), the game screen. Next: the other 8 languages, one at a time.
- **19 Dec 2026** — **Q9, Java Code Fixer programs (15, total 30 of 135).** `authoring/java/fixers.py`: 5 Beginner programs with 1 wrong line (a loop that stops one number early, a missing semicolon, a `String` that holds an `int`, `==` on two texts, a method without `return`), 4 Amateur with 2 (enhanced for loop, `Map` put and get, a countdown, a class constructor that copies a parameter to itself), 3 Professional (try and catch of `ArithmeticException`, a word counter with `getOrDefault`, array index and integer division) and 3 Legend with 3 (Fibonacci, a stack class, recursive factorial). The programs are snippets, wrapped by the checker like the code boxes. The checker passed **15 of 15 at the first run with 0 errors and 0 warnings** (the Java questions are unchanged: 252, 176 passed, 76 review). 39 checker tests and the server content tests pass (the server tests that need a database were not run again). Next: JavaScript, then the other languages.
- **19 Dec 2026** — **Q9, C# Code Fixer programs (15, total 45 of 135).** `authoring/csharp/fixers.py`, the same five levels as Java but with C# faults: `foreach (int n : numbers)` instead of `in`, `Dictionary.put` instead of `Add`, `string` compared without `ToLower()`, a constructor that copies a parameter to itself, `catch (NullReferenceException)` instead of `DivideByZeroException`, `Split` without call, `Items.Append` (LINQ, changes nothing) instead of `Add`, and a `new List<string>` without brackets. Snippets, wrapped by the checker. The checker passed **15 of 15 at the first run with 0 errors and 0 warnings**; 39 checker tests pass. Next: JavaScript.
- **19 Dec 2026** — **Q9, JavaScript Code Fixer programs (15, total 60 of 135).** `authoring/javascript/fixers.py` (run with Node, whole scripts). JavaScript faults: `const` that is assigned again, `===` between a text and a number, a function without `return` (prints `undefined`), `for...in` instead of `for...of`, `add()` on an array or object, a constructor that assigns the parameter to itself, `JSON.parse(text).Age`, `try` with `finally` and no `catch`, `split` without call, `counts[word] + 1` giving `NaN`, `sort()` without a comparison function (orders numbers as texts), `Array.shift` instead of `pop`. Findings: ASI makes a missing semicolon legal, so the Beginner program uses a missing closing bracket; the Fibonacci output is joined with `join` because Node prints a long array on several lines; a numeric sort needs scores such as 9 and 100 to show the difference. The checker found one line longer than 70 characters (the average); it was split into two lines. Result: **15 of 15 pass, 0 errors, 0 warnings**; 39 checker tests pass. Next: TypeScript.
- **19 Dec 2026** — **Q9, TypeScript Code Fixer programs (15, total 75 of 135).** `authoring/typescript/fixers.py`, written like the JavaScript programs but with type annotations, so most wrong lines are compile errors of `tsc --strict`: `const total: string = price * quantity`, `answer === 5` with a string (no overlap), a function with a result type and no `return`, `for...in` (the key is a string, so `n % 2` is refused), a `string[]` assigned a method, a property that the constructor does not assign (`name = name`), and a generic `Stack<T>` whose `items: T[]` is given `{}`. The runtime faults stay as in JavaScript (`sort()` without a comparison, `counts[word] + 1` giving `NaN`, `shift` instead of `pop`). **15 of 15 pass at the first run, 0 errors, 0 warnings**; 39 checker tests pass. Next: PHP.
- **19 Dec 2026** — **Q9, PHP Code Fixer programs (15, total 90 of 135).** `authoring/php/fixers.py` (written without `<?php`, the checker adds it). PHP faults: a variable without `$` (read as an undefined constant), `+` instead of `.` to join texts, a function without `return` (prints nothing), `foreach ($numbers in $n)`, `$evens.push($n)`, `$prices->plum = 4`, key and value swapped in `foreach`, a constructor that copies `$name` to itself (uninitialised typed property), `catch (TypeError)` instead of `DivisionByZeroError`, `explode` with swapped arguments, `$scores = sort($scores)` (sort returns `true`), `[$a, $b] = [$a, $a + $b]`, `array_shift` instead of `array_pop`. Finding: an undefined array key such as `$counts[$word] + 1` only gives a warning on the error stream and the output stays right, so the Word Counter uses `?? 1` instead of `?? 0` as the wrong start value. **15 of 15 pass at the first run, 0 errors, 0 warnings**; 39 checker tests pass. Next: C++.
- **19 Dec 2026** — **Q9, C++ Code Fixer programs (15, total 105 of 135).** `authoring/cpp/fixers.py` (snippets, wrapped by the checker). C++ faults: `std::string total = price * quantity`, integer division before a `double` (`sweets / friends`), `if (score = 90)` (assignment in the condition), `for (int n in numbers)`, `map.add`, `entry.first` instead of `entry.second`, a constructor that copies a parameter to itself, `catch (const std::logic_error&)` for a `std::runtime_error`, `std::istringstream stream()` (a function declaration), `stream << word`, `std::sort` with `std::greater`, `items.front()` and `pop_front()` on a vector. Findings: a missing `return` in a function with a result is undefined behaviour in C++ (often prints the right value), so it is not used as a broken line. The first run failed 2 programs because the wrapper put `long long factorial(int n) {` and `std::vector<int> fibonacci(int n) {` inside `main`; the checker now recognises functions with a scope or two words in the type (`CPP_FUNC`, one new test; the 256 C++ questions give the same result as before: 177 passed, 79 review). **15 of 15 pass, 0 errors, 0 warnings**; 40 checker tests pass. Next: Rust.
- **19 Dec 2026** — **Q9, Rust Code Fixer programs (15, total 120 of 135).** `authoring/rust/fixers.py` (snippets, wrapped by the checker). Rust faults, almost all compile errors that rustc reports: `let` without `mut`, `String` for an `i32`, `i32 / i32` stored in an `f64`, a semicolon after the result expression of a function, `numbers.iter` without a call, `Vec::add`, `HashMap::add` and `total += fruit`, a method without `&self`, `name` instead of `self.name`, a missing `return` before `Err(...)`, a plain `a / b` where a `Result` is needed, `split` without a call, `counts.entry(word).or_insert(0) += 1` without `*`, `sort_by(|a, b| b.cmp(a))` (descending), `&self` instead of `&mut self`, `first().cloned()` instead of `pop()`, `result;` with a semicolon. Mixing `i32` and `f64` is a typical Rust fault, so there is one Beginner program for it. **15 of 15 pass at the first run, 0 errors, 0 warnings**; 40 checker tests pass. Next: SQL, the last language (15 programs); SQL programs are scripts for SQLite, so the verify entry may carry a `setup`.
- **19 Dec 2026** — **Q9, SQL Code Fixer programs (15, total 135 of 135): all Code Fixer programs of the first release are written.** `authoring/sql/fixers.py`: SQL scripts for SQLite. The tables `players` (and `teams`) are made by the `setup` entry of the verify file and described in the text of each program. Faults: a text without quotation marks, `ORDER` without `BY`, `<` instead of `>`, `= NULL` instead of `IS NULL`, `SUM(*)`, `GROUP` without `BY`, `WHERE` with an aggregate function instead of `HAVING`, a join on the wrong columns, `INSERT` without `INTO`, `UPDATE` without `SET`, `DELETE` without `WHERE`, a subquery without brackets, a normal `JOIN` that drops a player and a `WHERE` that cancels a `LEFT JOIN`, a transaction with the wrong update and `ROLLBACK`, `CHECK` without brackets, `NOT NULL` and `PRIMARY KEY` violations, and a report query with `= NOT NULL`, `HAVING COUNT(*) >= 2` and `ORDER BY best`. Findings: the SQLite shell has extra functions such as `MEDIAN`, so `MEDIAN` was not a wrong fix (the checker caught it); `==`, double-quoted names, `END` (same as `COMMIT`) and `LIKE` without a wildcard are right in SQLite, so they are not wrong fixes. **15 of 15 pass, 0 errors, 0 warnings.** **Final checks:** the full run of all nine languages: 0 errors, 0 warnings, **135 of 135 Code Fixer programs pass** (every repaired program prints the expected output; every broken program, wrong line and wrong fix fails or prints something else); 40 checker tests, 10 spine, 147 Core and 257 server tests pass (the server imports and serves all 135 programs; 4 backup tests skipped; PGlite stopped). Not done: the AI-written hints and explanations of the programs are not reviewed by a person; Scorpion programs (27); the replay check, game screen and leaderboard of the mode; the 30 programs for each language (270) are for later.
- **19 Dec 2026 — Q9, Zero-Day Scorpion content complete.** Three programs per language (27 total) ship separately from the nine finales and 135 Code Fixer programs. The Gate Relay filters digits, The Watchtower finds consecutive readings or groups SQL readings, and The Twin Locks counts unique pairs. Each has three wrong lines, four choices per line, feedback and a numeric passcode. The updated question plan supersedes the older one-error design. Migration `006_scorpion_programs` adds the `scorpion` kind. The importer, writer, content API, OpenAPI contract and client support `scorpionPrograms` and `removedScorpionPrograms`. The bank and manifest remain unreleased.
  - The first exhaustive check found that two wrong repair combinations could produce the Watchtower passcode. The sample readings were changed in all eight procedural versions. All nine Watchtower checks passed again. The new `Content/tools/test_scorpion_combinations.py` confirms one solution per puzzle across 3,375 combinations, including unchanged lines.
  - The full strict checker reported zero errors and zero warnings across the nine languages. All 27 Scorpion and 135 Code Fixer programs passed. Rebuilding gave identical files and preserved the previous questions, fixes and finales. Passed 45 checker tests, 10 spine tests, 141 database checks, 147 Core tests, 267 server tests and 37 client tests. Four backup tests were skipped because they require standalone PostgreSQL. Both PGlite instances were stopped.
  - Remaining work includes human review of the new feedback, Chapter 6 replay and the Unity fight. The timer still needs a playtest. Unity was not run. No push or deployment.
- **19 Dec 2026 — Code Fixer scoring and validation.** The shared replay checks up to 80 attempts, ten distinct programs or three mistakes, one repair per faulty line and 25 coins per completed program. Wrong choices and clicks on sound lines reset the streak. Provisional rules use the first four difficulty multipliers and the standard streak bonus per correct line, with no speed bonus, hints, power-ups or Bugs. Verified early exits retain earned rewards. Only finished runs reach the language board. The Code Fixer 50 counter tracks completed programs. The server uses the active program for the submitted language, kind and title, keeping Story finales separate.
  - All 167 Core tests passed, including four new shared fixtures (45 total). On PGlite, 270 server and 38 client tests passed, including rejected runs, repeated submissions, the achievement and offline sync of all 135 programs across nine languages. Four backup tests require standalone PostgreSQL and were skipped. PGlite was stopped. The Unity fixture reader was updated. Unity tests, game screens and scoring playtests remain open. No deployment.
- **19 Dec 2026 — Chapter 6 Scorpion replay.** Story region 6 requires 18 fortress questions followed by three distinct `scorpion` programs in the selected language. Each completed program removes two hit points. The server checks each line and fix, rejects ordinary boss questions and false wins, and awards the normal Story rewards, Master rank and Fortress Breaker achievement on victory.
  - Pending playtesting, each correct repair earns Chapter 6 rewards once using the time remaining on a shared 45-second clock. Freeze extends a clock once. A timeout counts as a Story mistake and keeps the repaired lines when the clock restarts.
  - Passed 179 Core tests including 46 shared fixtures, 273 server tests and 39 client tests. Offline sync verified the 27 programs across all nine languages. Four backup tests needed standalone PostgreSQL and were skipped. PGlite was stopped. The Unity fight and timing playtest remain open. No deployment.
- **19 Dec 2026 — Pushed all three Q9 changes to `v2`.** `876cc90` added Scorpion content and migration 006, `f3786d9` added Code Fixer scoring and validation, and `064478f` added Chapter 6 Scorpion validation. Verified `v2` and `origin/v2` at `064478f`. Updated the phase checklist, handoff and question plan. The spine check and static scan of all nine banks passed with zero problems or warnings. The bank remains unreleased. Unity screens, playtesting and human review are pending.
- **19 Dec 2026 — Unity Code Fixer gameplay screen.** The key C in the village opens the mode, a run of ten programs from the easiest to the hardest. The player selects a line (a click, or the Up and Down keys and Enter) and chooses one of four replacements (a click, or the keys 1 to 4). A wrong replacement or a line without an error is a mistake; the third mistake ends the run; a repaired line shows its new text and its explanation; Esc leaves, and a run that has begun is kept as an abandoned run. New plain C# `FixerSession` (on `LiveRun.Repair`, so the score on the screen is the score of the server's replay), `FixerFlow` (keys, clock, online service), `FixerUI` and `UiKit`, with `QuestionBank` now reading `fixerPrograms`. Tests: 9 new EditMode tests (the 135 programs of the nine languages fit the screen and the rules, a perfect run replays on the server rules to the same score, mistakes, the 0.3-second limit, the wire format) and 3 new PlayMode tests (the scene played through the methods, and through real key events and button clicks). After **Eden > Sync shared files**: 61 EditMode and 6 PlayMode pass. One older test was stale (it expected chapter 0 to have too few questions; the bank has 10): it now uses a small file. The built game plays the mode by itself (`-eden-autoplay-fixer`) against a real local server on PGlite with `Game__UnlockAll`: two runs of 10 programs, score 3580 on the screen and 3580 from the server, then 2910 and 2910, both verified, one place on the board each time; screenshots were looked at (the first layout left the code box too tall and the buttons showed an odd tint; both were fixed). Not done: the Code Fixer leaderboard screen, Thai or other languages (the screen plays the language of the bank, Python), a student playtest of the scoring, art. Against a server without `Game__UnlockAll` the mode opens only after Chapter 3, and the slice has no chapter progress, so the result screen then shows the formal message that the mode is not open yet. No deployment, not committed.