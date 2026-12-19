# Eden_V2 Handoff

**Read this first.** It tells a new agent (or person) what version 2 of *The Last Cipher of Eden* is, what is done, what is left,
where everything is, how to run it, and what to avoid. Updated on 19 December 2026 after Q8 (all 2,250 question slots) and Q9 (135 Code Fixer and 27 Scorpion programs), including the push of Chapter 6 Scorpion validation to `v2` at [`064478f`](https://github.com/Rijkaard1/the-last-cipher-of-eden/commit/064478fd063258c72873e1839d28152d27972bf1).
The detailed tracker (decisions, check boxes, a dated log of every step) is `V2_Track.md`; this file is the short map to it.

---

## 1. The project in one minute

- A university project (DTI413 Innovation Project, Kasem Bundit University). Team: Paing Htoo Kyaw, Kaung Htoo Tint, Htin Lin Aung, Linn Thant. The user in the chat is on this team.
- **Version 1** is a finished 2D Unity game that was presented. It stays untouched in `../TheLastCipherOfEden` (and is described in `../Project_Track.md`). Git tag `v1.0-2d-presented` marks it.
- **Version 2** (this folder) answers the instructor's feedback ("too small: 4 levels and a final program"): a **3D low-poly** game with **6 regions plus a prologue and a finale (about 26 steps)**, **9 modes**, **9 programming languages**, an **online server** with a database (profiles, leaderboards, Daily Challenge, Duels, classes), and **2,284 questions** (250 planned slots per language plus 34 extras across the bank).
- The player opens gates in a 3D world by answering programming questions; wrong answers fill a Bug cage (5 Bugs end a Story run); a general (mini-boss) ends each region; the Overlord ends the game.
- Decisions: Windows only (Android paused); accounts are **optional** (the game makes a secret player key; a username and password may be added later); all online dates use **Bangkok time (UTC+7)**; hosting on **Render** (Docker web service + Render PostgreSQL); no deadline pressure.

## 2. Rules from the user that you must keep

1. **Do not commit or push unless the user asks.** The user says things like "Commit first" and "Push v2". At the end of a turn, offer the next step as one short question.
2. **All text that players read is formal English** (no contractions), including character speech, hints, explanations.
3. **Character art is designed as options sheets first and is NOT added to Unity until the user says so.** The Unity slice uses grey boxes and placeholder shapes on purpose.
4. **Keep the F7 to F12 test keys** of version 1 until demonstration day. Do not remove them.
5. **Do not create Render resources** (or deploy) until the user asks. Nothing is deployed.
6. Palette for every new character: navy `#14182b`, button blue `#2e3763`, gold `#c9a24b`, red `#d1495b`, cream `#e8e2cf`, skin `#e8b88a`; enemies violet `#3a2d52` with gold circuit lines and red eyes. Eye rule: Byte Spider and regular enemies 1 red eye, mini-bosses 2, Overlord 3.
7. Report faithfully: say what was not checked. (Example: 4 server backup tests are skipped without a real PostgreSQL; some passing checks only prove behaviour, see section 7.)
8. The user writes short commands. Answer briefly, link files, and say plainly what is done and what is not.

## 3. Git state

| Item | Value |
|------|-------|
| Remote | `https://github.com/Rijkaard1/the-last-cipher-of-eden.git` |
| `main` | frozen version 1 at `8ad41ca` (also tag `v1.0-2d-presented`) |
| `v2` | all version 2 work; tracks `origin/v2`. Q7 is `27bd2de`, C++ questions `c2f795e`, Rust questions `5fccd56`, SQL questions `c2f974d`; Code Fixer (Q9): format and Python `17f6152`, Java `01ceaa6`, C# `7e3a195`, JavaScript `79292ba`, TypeScript `e4c6c94`, PHP `e3ffcc9`, C++ `64b7d72`, Rust `0d51f20`, SQL `799a1ab` (all pushed at the time of writing) |
| Repository root | `D:\2027\Kasem Bundit\DTI413 Project` (the folder above `Eden_V2`) |
| Line endings | Windows: git prints "LF will be replaced by CRLF" warnings; they are harmless |
| Latest pushed work | `876cc90` added the Scorpion programs and migration 006. `f3786d9` added Code Fixer scoring and server validation. `064478f` added Chapter 6 Scorpion validation. All three were pushed as Rijkaard1. |
| Last branch check | `v2` and `origin/v2` matched at `064478f` on 19 December 2026. Check `git status -sb` and `git log --oneline -5` before starting new work. |

Commits before Q7 on `v2` include `523d4c5` add Eden_V2; `a091504` question plan, importer types and tags; `4406153` checker and re-sorted bank with hints; `d154180` spine and Python; `0107e4a` Java and C# and `de981bd` handoff.

## 4. Environment on the development computer

Windows 11. Shell tools: Git Bash (used for most commands) and PowerShell. Installed and used: Python 3.15, Node.js 26, Java (JDK) 25, .NET SDK 11 (projects target net10.0), g++ 15.2 (MSYS2), rustc 1.96, PHP 8.5, SQLite 3.53, TypeScript `tsc` 7.0, Unity **6000.6.9f1** (URP 17.6) under `C:\Program Files\Unity\Hub\Editor\6000.6.9f1`. **Docker is NOT installed.** Python scripts for the PDF documents need Microsoft Edge and the Pillow package.

**Database tests without installing PostgreSQL:** the server tests that need a database use PGlite (PostgreSQL inside Node.js):

```
cd Eden_V2/Server/tests/pgtest
node start.js 54329            # leave it running (start it in the background)
# in another shell:
export EDEN_TEST_DB="Host=127.0.0.1;Port=54329;Username=postgres;Password=postgres;Database=postgres;Pooling=false;SSL Mode=Disable"
cd Eden_V2/Server && dotnet test EdenServer.sln
```

Stop PGlite when you are done (find the process that listens on port 54329 and stop it). 4 backup tests need a **real** PostgreSQL and are skipped with PGlite; the backup manifest test now expects migrations 005 and 006.

## 5. Folder map (`Eden_V2`)

| Folder / file | What it holds | Start with |
|---------------|---------------|------------|
| `V2_Track.md` | Tracker: decisions, phases, check boxes, characters, modes, rules, long dated log | section 2 and the log at the end |
| `HANDOFF.md` | This file | - |
| `README.md` | Overview of the folder | - |
| `Design/` | Design documents (PDFs built by Python scripts): `Eden_V2_Game_Design.pdf` (22 pp), `Eden_V2_Story.pdf` (27 pp), `Eden_V2_Database_Design.pdf` (19 pp), `Eden_V2_Server_Design.pdf` (34 pp); and **`Eden_V2_Question_Plan.md`** (the plan of the 2,250 questions) | `Design/README.md` |
| `Content/` | The question bank and everything that makes it (section 6) | `Content/tools/README.md`, `Content/authoring/README.md`, `Content/plan/README.md` |
| `Core/` | `Eden.Core`: the shared rules in plain C# (.NET Standard 2.1): Bug cage, scoring, XP, ranks, run replay, Duel and class rules, achievements. Used by the game and the server. `fixtures/` = 46 hand-worked cases | `Core/README.md` |
| `Client/` | `Eden.Client`: the online library for the game (player key, SQLite cache, outbox, sync, account, boards, friends, Duels, classes). Plain C#, no Unity code | `Client/README.md` |
| `Server/` | ASP.NET Core Web API (`EdenServer.sln`), 52 calls in `openapi.yaml`, Dockerfile, `render.yaml`, `DEPLOYMENT.md`, load test, backup tool, question importer | `Server/README.md` |
| `Database/` | PostgreSQL schema (28 tables), migrations 002 to 006, seed, SQLite schema for the game, queries, 7 ERD pictures, PGlite tests | `Database/README.md` |
| `Game/` | The Unity 3D project (phase 4 vertical slice) | `Game/README.md` |
| `Characters3D/` | Low-poly 3D options sheets of all 17 characters (three.js, open by double-click) and the builder | `Characters3D/README.md` |

Builds go to `.build/` (ignored by git); `node_modules`, `bin`, `obj` are ignored.

## 6. The question bank and review status

### 6.1 What exists

- Target: **250 questions for each of 9 languages = 2,250** (`Content/plan/blueprint.json`): prologue 10 + regions 1 to 6 with 40 each. The Prologue uses five questions. Each chapter has 18 stage questions. Chapters 1 to 5 then use question-based fights. Chapter 6 requires three distinct `scorpion` programs in the selected language.
- Languages: `python java csharp javascript typescript php cpp rust sql` (files `Content/questions/<language>.json`). Waves (accepted): **wave 1** Python, Java, C# **done**; **wave 2** JavaScript, TypeScript, PHP **done**; **wave 3** C++, Rust and SQL **done**.
- Counts after Q8 and Q9 (every language also has 15 Code Fixer and 3 Scorpion programs)

| Language | Questions | Checked by running code | Of those, behaviour only | For review | Status |
|----------|-----------|-------------------------|--------------------------|-------------------------|--------|
| python | 253 | 165 | 35 | 88 | **all 250 slots filled** |
| java | 252 | 176 | 39 | 76 | **all 250 slots filled** |
| csharp | 254 | 177 | 39 | 77 | **all 250 slots filled** |
| javascript | 254 | 167 | 14 | 87 | **all 250 slots filled** |
| typescript | 251 | 171 | 17 | 80 | **all 250 slots filled** |
| php | 255 | 170 | 12 | 85 | **all 250 slots filled** |
| cpp | 256 | 177 | 18 | 79 | **all 250 slots filled** |
| rust | 252 | 177 | 41 | 75 | **all 250 slots filled** |
| sql | 257 | 188 | 30 | 69 | **all 250 slots filled** (own spine, `plan/spine_sql.txt`) |
| **Total** | **2,284** | **1,568** | **245** | **716** | **2,250 slots filled** |

The [checker report](Content/verify/verify_report.md) covers 1,323 answer or order checks, 245 checks of code behaviour alone and 716 questions marked for human review. The behaviour-only checks are included in the 1,568 execution checks.

There are **2,284 questions** across nine languages: **all 9 x 250 = 2,250 slots are filled** (the extra 34 questions are old version 1 questions that fit no slot). Code Fixer and Scorpion programs are separate (see 6.5).

**Q8 is complete (C++, Rust and SQL done).** SQL added 202 questions in `authoring/sql/r0.py .. r6.py` (regions: select and WHERE, order and logic, functions and DISTINCT, joins, aggregates and subqueries, changing data, security and fixing code): 48 of the 55 older questions were placed (ids 39, 43, 45, 47, 49, 52 and 54 stay as extras), the allocator reserves the Typo Moth slots for authored questions, and the file has 257 questions. The SQL checker (SQLite 3.53) passed 188 of 257 questions (158 check the answer or the line order, 30 behaviour only), 69 need review, with zero errors and warnings. The checker entry may now carry a `setup` (SQL run first) in every mode, which the join and order-lines questions use. Reproduce with `python tools/verify_questions.py --lang sql`. Rust added 197 questions in `authoring/rust/r0.py .. r6.py`: 53 of the 55 older questions were placed (ids 39 and 45 stay as extras), the allocator reserves all 15 Typo Moth slots for authored questions (`rust` was added to `plan/assign_old.py` and to the test in `plan/test_spine.py`), and 31 of the placed old questions keep a difficulty label that differs from their slot. The Rust questions use the Rust forms of the spine: structs and `impl` blocks, traits for inheritance (supertraits, default methods, trait objects), `mod` and `pub` for privacy, `Result`, `match` and `unwrap` for errors, `Drop` for cleanup (like finally), closures, and `OpenOptions`/`File` for files. The Rust checker passed 177 of 252 questions (136 check the answer or the line order, 41 behaviour only), 75 need review, with zero errors and warnings. Reproduce with `python tools/verify_questions.py --lang rust`. C++ added 201 questions across seven region files. The allocator placed 49 of the 55 older questions, retained six extras and reserved all 15 Typo Moth slots. As in Q7, the original difficulty stays on legacy questions, including 33 whose assigned slots have different levels. All new questions match their slot difficulty. Review those legacy levels and the AI-written hints, explanations and distractors before release.

The C++20 checker passed 177 questions with zero errors and warnings. Of these, 159 check answers or line order and 18 check behaviour alone. Another 79 need review. Run `python tools/verify_questions.py --lang cpp --strict` in `Content` to reproduce the latest report. C++ uses a guard before integer division by zero. A local object's destructor demonstrates cleanup during exception handling.

Q7 added **595 questions** (199 JavaScript, 196 TypeScript and 200 PHP). All 55 legacy IDs remain in each file, including 4, 1 and 5 extras respectively. New questions use the exact slot difficulty. The allocator kept the original difficulty labels on 94 legacy questions whose slots have different levels (29 JavaScript, 36 TypeScript and 29 PHP). Check these during the difficulty review. In wave 2 the allocator reserves all 15 marked region 1 slots per language for authored `close_choices` questions. Earlier waves retain their original allocations.

The wave 2 report covers 508 execution checks. Of those, 43 check behaviour alone. The other 252 questions in the bank for these languages need review, including concepts, intentionally nonterminating examples and snippets that assume external resources. A person still needs to review the AI-written hints, explanations and distractors.

To reproduce the wave 2 report, run `python tools/verify_questions.py --lang javascript typescript php --strict` from `Content`. Use `--static --no-report` for a static scan if you want to keep the execution results. The earlier wave 2 scan warned about long SQL choices before wave 3. The identical text and code in Java and C# question 605 was fixed during the Rust step (the C# code box now uses a tuple swap).

- Every question has a hint and an explanation. Answer positions are balanced (A to D about 25% each). `manifest.json`: `contentVersion` 1, `releasedLanguages` empty (release goes with the first deployment).
- Ids: version 1 questions keep ids **1 to 55**; questions written in steps Q6+ have ids `100 + 100 x region + slot number` (101 to 740). **Ids from 1000 belong to the synthetic questions of the server tests; never use them.**
- Question types in the files: `QuickQuestion, MultipleChoice, FillBlank, PredictOutput, FindError, CorrectModule, CorrectLoop, CorrectDataStructure, OrderLines`. Optional field `"tags": ["close_choices"]` (the answers differ by at most 3 characters; for the Typo Moth fight; at least 10 per language in region 1).

### 6.2 The pipeline (all in `Content/`)

| Path | Role |
|------|------|
| `plan/blueprint.json` | Target shape: topics, types and difficulty for each region (general languages and SQL) |
| `plan/spine_general.txt`, `plan/spine_sql.txt` | **The spine:** 250 concept slots each (`R4-08 \| classes \| predict_output \| 3 \| concept`). Every language fills the same slots in its own syntax. Header notes explain Rust and typed-language differences. `plan/spine.json` is generated by `plan/spine.py check` |
| `plan/spine_matrix.json` | How many questions of each type each topic gets per region (sums equal the blueprint) |
| `plan/assign_old.py`, `plan/assigned_<language>.json` | Puts the version 1 questions of a language into free slots |
| `plan/coverage.py` -> `plan/coverage_report.md` | Compares the files with the blueprint; quality numbers |
| `authoring/<language>/r0.py .. r6.py` | The **source of the new questions**: one `Q("R4-08", text, right=, wrong=[...], hint=, why=, code=, out=, verify=)` or `OL(...)` per slot. `authoring/authoring.py` (helpers), `authoring/build.py` (builder). `authoring/<language>/fixers.py` for Code Fixer and `scorpions.py` for Chapter 6 (`SC(...)`, `E(...)`) |
| `tools/verify_questions.py` | **The checker**: rules + runs the code of each question with the real compiler or interpreter and compares with the correct choice. `tools/test_verify.py` = 45 tests |
| `verify/<language>.json` | How a question is checked (modes `stdout`, `sql`, `compile_fails`, `runtime_fails`, `substitute`, `template`, `order`, `review`); `verify/verify_report.md` = the latest report |
| `tools/resort_questions.py`, `tools/set_hints.py` | One-time tools of step Q4 (re-sort, hints) |
| `questions/<language>.json` | The shipped question files (the server imports them; the game reads them) |

### 6.3 Commands

```
cd Eden_V2/Content
python plan/spine.py check                   # the spine is consistent with the blueprint (10 tests with python plan/test_spine.py)
python plan/assign_old.py rust               # step 1 for a new language: place the old questions
python authoring/build.py rust               # writes questions/rust.json + verify/rust.json from authoring/rust/*.py
python tools/verify_questions.py --lang rust # runs the code of every question; add --static for rules only
python plan/spine.py fill rust               # which slots are still empty
python plan/coverage.py                      # report for all languages
python tools/test_verify.py                  # tests of the checker (needs all language tools installed)
python tools/test_scorpion_combinations.py   # all 125 possible repairs per Scorpion program
```

`authoring/build.py` can be run again at any time (it replaces the questions it wrote). **Do not edit `questions/<language>.json` by hand for a question that came from `authoring/`**: change the `.py` file and rebuild. Old version 1 questions (ids 1 to 55) live only in the JSON.

### 6.4 How a language was written (all nine are done; this is the method, in case a language is redone)

1. `python plan/assign_old.py sql` and read `plan/spine_sql.txt` (its header gives the standard tables `players` and `teams` and the meaning of the types in SQL). **First add `sql` to the languages in `plan/assign_old.py` that reserve the Typo Moth slots** (`if language in (...)`) **and add the profile `sql` to the test `test_typo_moth_slots_are_reserved_for_authored_choices` in `plan/test_spine.py`** (that test uses the profile `general` for the other languages, so it needs a small change for SQL).
2. Create `authoring/<language>/r0.py .. r6.py`. **Use the SQL spine as the source** (the general languages have other topics for the same region; SQL slots such as `R4-08` have their own concept) and the questions of the other languages only as models for wording and structure and rewrite code, answers, hints and explanations in the syntax of the new language. For slots where the old question of the language is already placed, `build.py` refuses a second question (it tells you).
3. Run `build.py`, then the checker; fix every error. Use `verify={"mode": "template", "template": "...{choice}...", "expected": "..."}` for questions whose choices are pieces of code, `out=` for fill-in-the-blank, `find=` for "which line fixes it".
4. Slots tagged `[close_choices]` in the spine (region 1) are tagged automatically; their four choices must be within 3 characters of each other (the checker enforces it).
5. Keep the code box at 12 lines or fewer; keep the correct answer strictly longest in at most 35% of the file; formal English; never use ids from 1000.

Language notes found so far: **Python 3.14+** does not evaluate annotations (a wrong type in an annotation does not fail). **Java**: `assert` is off by default; a String compared with a number is a compile error; snippets use the marker line `// in main:` to separate method/class declarations from statements. **C#**: bool prints `True`; `90.0` prints `90`; division by a constant zero is a compile error; the default string sort depends on culture (use `StringComparer.Ordinal`). **JavaScript** array `.sort()` sorts as text by default; **TypeScript** is compiled with `tsc --strict --target es2020 --lib es2020,dom` (a compile error is a failure); **PHP** snippets are prefixed with `<?php` by the checker. **Rust**: snippets are wrapped in `fn main` (items such as `fn`, `struct`, `impl`, `trait`, `mod`, `use` go outside it); a bare integer such as `[-5, 2]` needs a type for methods like `.abs()`; a division by a constant zero is a compile error (the question about it uses `std::env::args()`); the last expression of a function has no semicolon; `println!` of `90.0_f64` prints `90`. **SQL** snippets use the comment header (`-- players`, `-- id | name | score`) as the table; run through `sqlite3`.

### 6.5 Program content and remaining work

- **SQL questions** (done). The reservation of the Typo Moth slots in `plan/assign_old.py` covers JavaScript, TypeScript, PHP, C++, Rust and SQL. SQLite quirks: it accepts `==`, a double-quoted unknown name becomes a text, aliases may be used in WHERE (so avoid that as an error question), LIKE ignores case, and `.mode list` resets `.nullvalue` (the checker writes the dot commands in the right order). The server test `ShippedContentTests` accepts the topics `order_lines` and `fixing_code` for SQL as well as `sql_*`.
- **Code Fixer programs** (Q9): 15 for each language first (135), later 30 (270). **All 9 languages are done: 15 of 15 each, 135 of 135 (first release).** The 30 for each language (270 in all) are for later. Format: `"fixerPrograms"` in `Content/questions/<language>.json` (title, description, difficulty, the BROKEN lines, 1 to 3 errors with 4 fix choices each, hint and explanation; no passcode; at most 14 lines). Author them in `Content/authoring/<language>/fixers.py` with `FX(title, about, d, correct_lines, [E(line, broken_line, [3 wrong fixes], why, hint)], out=...)` (see `authoring/python/fixers.py`; the builder writes the file and the entry `"fixers"` of `verify/<language>.json`). The checker runs the repaired program (it must print `out`), the broken program, every wrong line left alone and every wrong fix (all must fail or print something else), so a fix that also works is caught. The server reads, imports (table `programs`, kind `fixer`, passcode NULL, difficulty 1 to 4), serves (`fixerPrograms` and `removedFixerPrograms` in `GET /content/questions/{language}`, in `openapi.yaml`) and the client model has the two properties. Code Fixer scoring, server validation, offline sync and leaderboard support are complete. The Unity screens remain open. See `Core/README.md` and `Server/README.md` for the scoring choices and request format. SQL programs are scripts: the tables are made by the `setup` entry of the verify file and described in the text of the program, and the SQLite shell has extra functions such as `MEDIAN`, so do not use them as wrong fixes. Pitfalls: the C++ wrapper now also recognises functions with a scope or two words in the type (`std::vector<int> f(int n) {`, `long long f(int n) {`; `CPP_FUNC` in `verify_questions.py`); C++ code that falls off the end of a function with a result is undefined behaviour, so it is not a safe broken line; PHP prints warnings to the error stream and exits normally, so a fault that only gives a warning (for example an undefined array key) is found only if the output differs; a loop that never ends would hit the 20 s limit, so avoid wrong fixes that loop forever; a wrong fix must change the output (for example `range(0, 6)` gives the same sum as `range(1, 6)`); the lines of the CORRECT program go into `FX`, never the broken ones.
- **Zero-Day Scorpion (Q9)**. All 27 programs exist in `authoring/<language>/scorpions.py`. The eight procedural versions share feedback and objectives in `authoring/scorpion.py`. SQL uses self-contained SQLite queries. Build as usual. The builder writes `scorpionPrograms` and the verification key `scorpions`. Each program has a title, description, broken lines, three errors with four fixes per line, hints and explanations, and a numeric passcode stored as text. Migration `006_scorpion_programs` adds `scorpion` to `program_kind`. The API and client expose `scorpionPrograms` and `removedScorpionPrograms`. The finale remains a single `finalChallenge`. The first design draft says one error per program. Follow the updated question plan with at least three. Chapter 6 replay is complete. The Unity fight and timing playtest are pending.
- **Release pending.** `Content/manifest.json` still has `contentVersion` 1 and an empty `releasedLanguages` list. Human review of the AI-written hints, explanations and distractors remains open.
- The Typo Moth fight must **use the `close_choices` tag when it draws questions**; only the data exists (file, database column `questions.tags`, content call, client model). Core and game do not use it yet.

## 7. Known limits of the checker (be honest in reports)

- "Pass" means the program behaved as the question says. For questions that ask *why* code fails, or that have an explicit expected output (for example "how many times does this print Go?"), only the **behaviour** is checked, **not the answer choice** (the verify report counts them: 35 of 165 Python, 39 of 176 Java, 39 of 177 C#, 14 of 167 JavaScript, 17 of 171 TypeScript, 12 of 170 PHP, 18 of 177 C++, 41 of 177 Rust). Flipping the answer on such a question still passes.
- Questions about concepts, designs and security (no runnable code) are `review`.
- An infinite loop is not run (mark it `{"mode": "review"}`); a timeout counts as a failure (20 s run, 90 s compile).

## 8. Server, client, core, database (phases 2 and 3: done)

- **Server** (`Server/`): S1 to S7 done. 52 calls (`openapi.yaml`, validated, a test checks the routes match). Players with optional account (Argon2id), runs checked by replay of the answer log (the server never trusts the client's score), sync, saves, boards (all/today/week/friends), Daily Challenge, shop, achievements (30; 28 earnable), friends, Duels (Elo step 24; ghost of Rook), classes (teacher code, results, CSV), administration, rate limits, security tests, load test (`loadtest/load.mjs`), backup tool, `ops/`. **Not built with Docker, not deployed.** Next there: follow `Server/DEPLOYMENT.md` (needs Docker or Render's build, and the user's go-ahead).
- **Database** (`Database/`): `schema_postgres.sql` (001), `seed_postgres.sql`, migrations `002_server_support`, `003_content_support`, `004_social_support`, `005_question_tags`, `006_scorpion_programs`; the runner finds numbered scripts by name. Tests: `npm test` in `Database/` (PGlite + SQLite).
- **Core** (`Core/`): 179 tests, 46 fixtures with hand-worked numbers. It supports `OrderLines`; `FillBlank` and `PredictOutput` are choice-based so they replay like multiple choice.
- **Client** (`Client/`): 39 tests (27 run the client against the real server in-process). The screens that use it do not exist yet.

### Latest recorded checks

| Component | Latest result | Scope |
|---|---|---|
| Core | 179 passed | Includes all 46 shared fixtures |
| Server | 273 passed, 4 skipped out of 277 | PGlite. The four backup tests require standalone PostgreSQL |
| Client | 39 passed | 12 standalone and 27 in-process server tests. Offline sync covered all 135 Code Fixer and 27 Scorpion programs |
| Content and database | 45 checker tests, 10 spine tests and 141 database checks passed | Recorded during Q9 content verification. All 3,375 Scorpion repair combinations were checked |
| Unity | 61 EditMode and 6 PlayMode passed | 19 Dec 2026, after **Eden > Sync shared files**, with the Code Fixer screen (see section 9) |

### Replay and content milestones

- **Chapter 6 Scorpion replay, 19 Dec 2026.** Submit 18 fortress questions, then attempts on three distinct `scorpion` programs in Story region 6. Use `LiveRun.Repair` for a line and `LiveRun.TimeoutProgram` for expiry (`given: null`). Use elapsed milliseconds per attempt. Each whole program takes two hit points. See `Core/README.md` and `Server/README.md` for provisional timing, scoring and request examples. Passed 179 Core, 273 server and 39 client tests, including offline wins with all 27 programs. The four server backup tests require standalone PostgreSQL and were skipped. PGlite was stopped. Unity and student timing tests remain open.
- **Code Fixer replay, 19 Dec 2026.** `LiveRun.Repair` and `RunReplay` use `ProgramFacts.Kind = "fixer"` and the stored program difficulty. A run ends at ten completed programs or three mistakes. Each completed program pays 25 coins and counts toward Code Fixer 50. A finished run ranks by points at band 0. Use `programKind: "fixer"` with the exact title in `POST /runs`. The server resolves active programs by language, kind and title. Tests passed for 167 Core, 270 server and 38 client cases, including offline sync of all 135 programs across nine languages. The four backup tests require standalone PostgreSQL. PGlite was stopped. The Unity fixture reader was updated but Unity tests were not run.
- **Q9 Scorpion checks on 19 Dec 2026.** The strict checker reported zero errors and zero warnings across nine languages, with 135 of 135 Code Fixer and 27 of 27 Scorpion passes. The revised Watchtower was also checked separately in all languages. The additional `test_scorpion_combinations.py` test found exactly one solution per shipped program across 3,375 combinations. All nine builds were reproducible. All 45 checker tests, 10 spine tests, 141 database checks, 147 Core tests, 267 server tests and 37 client tests passed. The PGlite instances were stopped. Four server backup tests still need standalone PostgreSQL. No Unity test, playtest or human review of the new text was performed. The .NET build server was unavailable in the sandbox. Building each test project with `-m:1 -p:UseSharedCompilation=false` and running `dotnet test <project> --no-build -m:1` worked.
- **Q9 checks on 19 Dec 2026 (after the SQL programs).** Full run of all nine languages: 0 errors, 0 warnings, **135 of 135 Code Fixer programs pass**. 40 checker, 10 spine, 147 Core and 257 server tests passed (261 server tests: 4 backup tests skipped; PGlite stopped). The Client tests that need a database (24 of 36) were skipped in the one run of the Client; standalone database and Unity tests were not rerun.
- **Q8 SQL checks on 19 Dec 2026.** 33 checker, 10 spine, 147 Core and 247 server tests passed (4 backup tests skipped; PGlite was stopped). Flipping the correct answer on seven checked SQL questions made the checker fail all seven. Client, standalone database and Unity tests were not rerun.
- **Q8 Rust checks on 19 Dec 2026.** All 32 checker, 10 spine, 147 Core and 247 server tests passed (also after C++). PGlite was stopped. Four backup tests need real PostgreSQL and were skipped. Client, standalone database and Unity tests were not rerun.
- **Q7 checks on 19 Dec 2026.** After each language, 32 checker tests, 10 spine tests, 147 Core tests and 247 server tests passed. The four backup tests still need real PostgreSQL. PGlite was stopped after each run. Client, standalone database and Unity tests were not rerun for Q7.
- **Test counts at `0107e4a`:** Core 147 pass; Client 36 pass; Server 251 tests: 247 pass with PGlite, 4 skipped (backup, need real PostgreSQL); Database `npm test`: 72+14+11+5+13+7+14 checks; Content: 32 + 9 Python tests; Unity: 47 EditMode + 2 PlayMode (see 9).

## 9. The game (`Game/`) and the art

- **Phase 4 vertical slice is done and played by hand (19 Dec 2026):** Eden Village in grey boxes, a placeholder Coder (capsule) and Byte Spider, two gates, six chapter-1 questions in Python, Bug cage, timer, explanations, result from the server (score 755 on screen = 755 from the server), Windows build `Game/Build/Windows/EdenSlice.exe`. The Unity project uses `Core` and `Client` as local packages (`file:` in `Packages/manifest.json`), so there is one copy of the rules.
- **Unity tests were rerun on 19 Dec 2026** (61 EditMode, 6 PlayMode, all pass) after **Eden > Sync shared files**. `Assets/StreamingAssets` holds a copy of `python.json` that is *not in git*: run that menu (or `-executeMethod Eden.GameEditor.SharedFiles.Sync`) after any change of the question files, or the PlayMode tests fail because the copy has no Code Fixer programs. The slice only asks questions that have choices; `FillBlank` and `PredictOutput` have choices and show as multiple choice; `OrderLines` questions are skipped by the slice. Commands are in `Game/README.md`.
- **Code Fixer in Unity (19 Dec 2026).** The key C in the village opens it (`FixerFlow`; the rules are in `Quiz/FixerSession`, built on `LiveRun.Repair`; the screen is `UI/FixerUI`). Ten programs from the easiest to the hardest; select a line (click, or Up/Down and Enter), then one of four replacements (click, or 1 to 4); a wrong replacement or a line without an error is a mistake; the third ends the run; Esc leaves and keeps a begun run as abandoned. It plays the language of the loaded bank (Python in the slice). The server opens the mode after Chapter 3, so a test server needs `Game__UnlockAll=true`. The built game plays it with `EdenSlice.exe -eden-autoplay-fixer -eden-result r.json [-eden-screenshots dir]`; two runs against a real local server gave the same score on the screen and from the server. Not done: the board screen, other languages in the UI, a student playtest of the scoring.
- **Art:** all 17 characters are designed as low-poly sheets (`Characters3D/<name>_options/`), chosen designs listed in `V2_Track.md` section 4. The Coder and the Girl are 3D copies of the 2D designs (the user should confirm they match). **No model, rig or animation exists yet**, and none of the art may go into Unity until the user says so.

## 10. Status by phase (details in `V2_Track.md`)

| Phase | State |
|-------|-------|
| 0 Freeze v1 and set up | Done (commit, tag `v1.0-2d-presented`, branch `v2`) |
| 1 Design on paper | Characters, story, game design, database, server, question plan done. **To do:** world map (one 3D area per region), 3D art direction document, updated diagrams (use case, class, activity, sequence, ERD) **and the instructor's diagram feedback, which the user has not pasted yet** |
| 2 Server and database | Done; not deployed |
| 3 Online library | Done; screens belong to phase 4+ |
| 4 3D vertical slice | Done (placeholder art) |
| 5 Low-poly art | Designs done; models, rigs, animations, environments (village, 6 regions, tower), subtitle screen **to do** |
| 6 Story and questions | Question plan, checker, spine, all three waves done (2,250 slots, 9 languages). Code Fixer (135) and Scorpion (27) content and server replay done. Dialogue, cutscenes, 6 chapters with generals and new question screens in Unity **to do** |
| 7 The 9 modes | Server checks Story, Practice, Time Attack, Survival, Code Fixer, Daily, Duel and Class. The Code Fixer gameplay screen exists in Unity. Boss Rush validation, the Code Fixer board screen and the other Unity mode screens remain open. |
| 8 Progression (coins, XP, shop, power-ups, achievements, statistics, settings) | Server supports 28 of 30 achievement rules. `eden_reborn`, `boss_rusher` and Unity screens remain open. |
| 9 Polish (music, effects, loading) | To do |
| 10 Testing and Windows build | Automated checks and slice build complete. Final regression tests, a playtest with at least 10 students and tests on other computers remain open. |
| 11 Documents (report chapters 2 and 3, diagrams, ERD, presentation, demo script, backup video) | To do |

## 11. What to do next (suggested order)

1. **Code Fixer gameplay screen: built** (see section 9). **Next, awaiting direction:** the language leaderboard screen for Code Fixer, then the next mode screen. See the [Core scoring rules](Core/README.md#code-fixer) and [server request format](Server/README.md#code-fixer-runs).
2. **Unity verification and Story.** When requested, sync shared files and retest the Python slice and 46 fixtures. The Chapter 6 fight needs a Unity screen and a student playtest of its 45-second program timer. The remaining game work includes question types, hints, language choice, chapter areas, generals and account screens.
3. **Server.** Boss Rush is the last mode without run validation. The Typo Moth draw still needs to use `close_choices`.
4. **Content quality.** Review the 716 questions marked for review, the answer choices behind 245 behaviour-only checks, legacy difficulty labels and AI-written feedback across questions and programs. Q10 student playtesting remains open. Expanding Code Fixer to 30 programs per language is deferred.
5. **Release and art.** Wait for the user to request deployment or Unity art. Release work includes changing the manifest for reviewed languages, building the Docker image, setting up Render and testing the hosted server.
6. **Documents.** The world map, art direction, updated diagrams and phase 11 materials remain open. The instructor's diagram feedback is still needed.

## 12. Open decisions and risks

- Interface in Thai as well as English? (game text rule says formal English.)
- Keep or drop the optional extras: nine Language Guardians, the First Coder twist, six Coder costumes?
- Rename the Glitch Beetle ("Patrol Beetle") because the Glitch Moth shares the word? (kept for now)
- Diagram feedback from the instructor: not yet received.
- Risks: the amount of 3D art; speed of a 3D game on weak computers; too many modes (cut Duel and Class Mode first, then Code Fixer); question quality while the number grows (the checker and the review of fact questions are the guard).
- The demonstration (last day) will use a separate 15-minute route (Prologue, one stage and general of a middle region, finale, boards, class results, ghost Duel) with the test keys and `Game__UnlockAll`; the story is **not** shortened.

## 13. Gotchas and lessons

- Never create question ids >= 1000 (collision with server test fixtures).
- The server tests assume nothing about the number of questions any more (counts come from the files), but they do assert: every question id is 1 to 999; ids 1 to 55 exist in every language; regions 0 to 3 have questions in every language; each question is in a region that teaches its topic (`ContentCatalog.TopicHomeRegion`).
- Importer: unknown types and tags are errors; `FillBlank`/`PredictOutput` and `tags` are supported since step Q2 (migration 005).
- The checker found real faults in questions written by the agent (ambiguous blank, duplicate code in two slots, culture-dependent output). Always run it after `build.py`.
- A free Render web service sleeps after 15 minutes; a free database expires after 30 days. Use a paid database before real players or the demonstration.
- The agent starts PGlite and other background processes; stop only the ones you started.
- Windows paths contain spaces: always quote them.

## 14. Quick start for a new agent

1. Read sections 1 to 3 of this file, then the last 15 lines of the log in `V2_Track.md`.
2. `git status` and `git log --oneline -5` in `D:\2027\Kasem Bundit\DTI413 Project`; you should be on `v2`.
3. Run `python Content/plan/spine.py check` and `python Content/tools/verify_questions.py --static --quiet --no-report` (a second each) to confirm the tools work.
4. Follow the requested task. If no task was named, offer the next step from section 11. Check the work, update `V2_Track.md` and this handoff, and keep the question plan current when content or rules change. Ask before committing and separately before pushing.
