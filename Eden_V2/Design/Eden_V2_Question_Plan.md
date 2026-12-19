# Question Plan - The Last Cipher of Eden, Version 2

First draft, 19 December 2026. Decisions D1 to D6 were accepted on 19 December 2026 (section 10).

Files: the target shape is `Content/plan/blueprint.json`; `Content/plan/coverage.py` compares it with the real
question files and writes `Content/plan/coverage_report.md`. Run it after every batch of questions.

---

## 1. The target

| Item | Per language | All 9 languages |
|------|-------------:|----------------:|
| Prologue questions (region 0) | 10 | 90 |
| Region questions (regions 1 to 6, 40 each) | 240 | 2,160 |
| **Questions** | **250** | **2,250** |
| Code Fixer programs (first release 15 each, then 30; D6) | 15, later 30 | 135, later 270 |
| Final program (already imported) | 1 | 9 |
| Scorpion programs (chapter 6 general) | 3 | 27 |

A Story run draws 24 of the 40 questions of a region (18 for the three stages, 6 for the general's fight) and 5 of the
10 of the Prologue, so two plays are never the same.

## 2. Where we start (from `coverage_report.md`)

- 495 questions exist (55 for each language), all from version 1. Their region and topic were guessed by a program
  and are wrong in many places: version 1 had four levels, version 2 has six regions.
- Filed as they are, only **149** fit the blueprint (region and topic match). If they are re-sorted by topic,
  **483** can be reused. That leaves about **1,767 to write** (about 195 for each language).
- Almost nothing exists for the middle and late regions. Regions 4 (classes) and 5 (searching, errors) are
  almost empty: across all languages there are only 8 questions on classes, 4 on inheritance and 1 on searching.
- Three question types have **no** question yet: fill in the blank (378 needed), predict the output (486) and put the
  lines in order (126). The 270 Code Fixer programs were also still to be made (at the start of the plan; since 19 Dec 2026 all questions and the first 135 programs exist).
- Quality problems found in the existing 495 (they must be fixed when a question is reused):

| Check | Found | Wanted |
|-------|-------|--------|
| Correct answer is choice D | 14% | about 25% |
| Correct answer is also the longest choice | 51% | about 25% |
| Question has a hint | 41% | 100% |
| Same text in more than one language file | 37 texts | allowed only if the code differs |

Players can learn to pick "the longest one" or avoid D. The new questions must not teach that.

## 3. What each region asks (one language, 40 questions)

The topic codes are the ones the server already knows (`ContentCatalog.TopicHomeRegion`).

| Region | Topics (most languages) | SQL topics | Time | Difficulty (1 to 4) |
|--------|-------------------------|------------|------|---------------------|
| 0 Prologue (10) | printing 4, variables 3, conditions 3 | sql_select 10 | 45 s | 1 x10 |
| 1 Garden Gate | variables 10, data_types 10, arithmetic 12, printing 8 | sql_select 40 | 40 s | 1 x24, 2 x16 |
| 2 River of Loops | conditions 18, loops 22 | sql_order 20, sql_select 20 | 36 s | 1 x6, 2 x26, 3 x8 |
| 3 Library of Functions | functions 12, strings 10, collections 10, order_lines 8 | sql_functions 24, sql_select 8, order_lines 8 | 32 s | 2 x12, 3 x22, 4 x6 |
| 4 Tower of Objects | classes 14, inheritance 12, encapsulation 14 | sql_joins 30, sql_select 10 | 28 s | 2 x6, 3 x24, 4 x10 |
| 5 Data Tunnels | sorting 10, searching 8, errors 10, data_handling 12 | sql_aggregates 24, sql_subqueries 16 | 25 s | 2 x4, 3 x22, 4 x14 |
| 6 Bug Fortress | debugging 14, security 8, advanced 10, fixing_code 8 | sql_modify 18, sql_security 14, fixing_code 8 | 22 s | 3 x8, 4 x32 |

## 4. Types of question

| Region | Types (count of 40; region 0 of 10) |
|--------|--------------------------------------|
| 0 | quick 4, multiple choice 4, predict output 2 |
| 1 | multiple choice 12, quick 6, fill blank 8, predict output 8, find error 4, correct module 2 |
| 2 | multiple choice 10, predict output 10, fill blank 8, find error 6, correct loop 4, quick 2 |
| 3 | order lines 8, multiple choice 8, predict output 8, fill blank 6, find error 4, correct data structure 4, correct module 2 |
| 4 | multiple choice 10, predict output 8, fill blank 8, find error 6, correct data structure 4, order lines 2, correct module 2 |
| 5 | predict output 10, multiple choice 8, find error 8, fill blank 6, correct data structure 4, order lines 2, correct loop 2 |
| 6 | find error 12, multiple choice 8, predict output 8, fill blank 6, order lines 2, correct module 2, correct data structure 2 |

Totals for the 9 languages: predict output 486, multiple choice 540, fill blank 378, find error 360, order lines 126,
correct data structure 126, quick 108, correct module 72, correct loop 54. In words: the player reads and predicts
code more than recalls facts, which gives the game more depth than the four levels of version 1.

## 5. Special pools for the generals

The fight uses 6 of the 24 questions of the draw, so the pool of 40 must contain enough questions for each rule.

| General | Rule | What the pool of 40 needs |
|---------|------|---------------------------|
| Typo Moth (1) | Answers differ by one letter | At least 10 questions whose four choices differ by one letter or symbol (names, keywords, small typos) |
| Loop Worm (2) | The timer restarts once | Nothing special |
| Scroll Beetle (3) | Two hit points come from ordering lines | The 8 `order_lines` questions, each of 4 to 6 lines; a draw takes 2 |
| Crown Wasp (4) | No hints | Nothing special; the hint text is simply not shown |
| Leak Slug (5) | The timer shrinks | Nothing special |
| Zero-Day Scorpion (6) | Fix a whole program | Three programs per language, each with three wrong lines and a numeric passcode |

The Typo Moth needs a marker, because the draw has to find those questions (decision D3).

## 6. Language notes

| Language | What changes |
|----------|--------------|
| Python, Java, C#, JavaScript, TypeScript, PHP, C++ | The plan as written. TypeScript questions in regions 4 and 6 should use types, interfaces and `unknown` where they differ from JavaScript |
| Rust | No classes: region 4 uses structs with `impl`, traits for "inheritance", and privacy (`pub`) for encapsulation. Region 5 may add ownership and `Result` for the topic `errors` |
| SQL | Its own topic list (section 3). Regions 1 and 4 have a single main topic, so the questions must vary by table and by clause, not repeat. "Put the lines in order" means putting the clauses of a query in order. Predict the output means the rows returned |
| C++ | Region 4 uses classes and `virtual`; region 5 the standard library containers; region 6 pointers and memory |

Each question names the language only through its code, so a student can see how the same idea differs.

## 7. Quality rules for every question

1. **Formal English**, including the explanation and hint (the game text rule).
2. Exactly **one correct choice**; no "all of the above".
3. Four choices, all of similar length; the correct one is strictly the longest choice in no more than 35% of the questions of a file (chance alone gives about 25%; equal lengths do not count).
4. The correct answer is placed in A, B, C, D equally often in each file (25% each, plus or minus 3%).
5. Wrong choices must be mistakes a student really makes, not jokes.
6. Every question has an **explanation** (one or two sentences) and a **hint**. The hint must help without giving the answer.
7. The code box is no longer than 12 lines (the screen). No tabs; indent with spaces.
8. A question must not be answerable only by knowing a trick of one version of the language.
9. The same text may appear in two languages only when the code differs.
10. The question tests the topic of its region; a harder question is marked 3 or 4, not moved to another region.

## 8. How the questions are made and checked

Every answer is checked with the real compiler or interpreter. The tools are installed on this computer: Python, Node.js,
`tsc`, Java (`javac`), .NET, PHP, `g++`, `rustc` and SQLite.

| Type | Check |
|------|-------|
| Predict output | Run the code box; the output must equal the correct choice; every other choice must differ |
| Fill in the blank | Put the correct choice in the blank: the program must compile and give the output in the explanation. Put each wrong choice in: it must fail or give a different output |
| Find error / correct module / loop / data structure | The code with the correct choice must compile and run; the code with each wrong choice must fail or behave differently |
| Order lines | Put the lines in the correct order: the program runs. A second order must be wrong (not a different valid program) |
| Multiple choice and quick (facts) | Reviewed by hand; no program is possible |
| Code Fixer and Scorpion programs | The repaired program prints the expected output. The broken version and every single incorrect repair must fail or give a different output. Only Scorpion requires a passcode among these two kinds. |
| Finale | A separate final program prints the passcode for the cage. |

The checker is `Content/tools/verify_questions.py` (see its `README.md`). Each question gets one extra line in
`Content/verify/<language>.json` that says how it is checked (`stdout`, `compiles`, `fails`, `review`) and the expected
output. The shipped question file does not change. A language cannot be released until every question passes and
`coverage.py` shows no missing slot.

Writing method (to keep the 9 languages consistent): first write the **spine**, a list of 250 short concepts, one for each
slot of the blueprint (for example "R2, loops, predict output: how many times `range(3)` runs"). The spine is written once
for the seven general languages and then adapted for Rust and SQL. Each language then fills the same slots with its own
syntax. This gives equal difficulty across languages, makes the Daily Challenge and Duels fair between languages, and keeps the
topic statistics comparable.

## 9. Order of work

| Step | What | Output |
|------|------|--------|
| Q1 | Decide D1 to D6 (section 10) | Decisions in this file |
| Q2 | Importer: accept `FillBlank` and `PredictOutput` (D2); add the Typo Moth marker `tags` (D3). **Done 19 Dec 2026** (migration 005) | Server change, tests |
| Q3 | Write the checker `verify_questions.py` (in `Content/tools`) and the `verify` files. **Done 19 Dec 2026**: 249 of the 495 old questions are checked by running their code, with no error; the other 246 are marked review | Checker passes on the old questions |
| Q4 | Re-sort the reusable questions by topic and fix their quality (answer positions, length, hints). **Done 19 Dec 2026**: 483 of 495 questions sit in a planned slot, the answers are balanced (25% each), every question has a hint; the longest-choice bias of the old questions (44 to 60%) is left, because the new questions dilute it (section 7, rule 3) | Files updated |
| Q5 | Write the spine for the 250 slots. **Done 19 Dec 2026**: `Content/plan/spine_general.txt` and `spine_sql.txt` (250 concept slots each, checked against the blueprint by `spine.py`; 12 slots of region 1 are marked `close_choices` for the Typo Moth) | `Content/plan/spine_*.txt` |
| Q6 | **Wave 1**: Python, then Java and C# (about 600 new questions). **Wave 1 done 19 Dec 2026: Python, Java and C#** (198, 197 and 199 new questions; every slot filled; 165, 176 and 177 questions checked by running their code, of which 35, 39 and 39 check only the behaviour of the code) | 3 languages released |
| Q7 | **Wave 2 completed 19 Dec 2026.** JavaScript, TypeScript and PHP gained 199, 196 and 200 questions. Each language fills 250 slots, including 15 for the Typo Moth. The checker ran 167, 171 and 170 questions respectively, including 14, 17 and 12 behaviour-only checks. All three passed with zero errors and warnings. | Human review and release pending |
| Q8 | **Wave 3 complete (19 Dec 2026).** C++ completed 19 Dec 2026 with 201 new questions, 250 filled slots, six extras and 15 Typo Moth questions (177 of 256 checked by execution, 18 of them behaviour only; 79 for review). **Rust completed 19 Dec 2026** with 197 new questions, 250 filled slots, two extras (ids 39 and 45) and 15 Typo Moth questions (177 of 252 checked by execution, 41 of them behaviour only; 75 for review); zero errors and warnings. **SQL completed 19 Dec 2026** with 202 new questions, 250 filled slots, seven extras (ids 39, 43, 45, 47, 49, 52, 54) (188 of 257 checked by execution, 30 of them behaviour only; 69 for review); zero errors and warnings. All 2,250 slots are filled. | Human review and release pending. |
| Q9 | Code Fixer and Scorpion programs | **First-release content complete, 19 Dec 2026.** All nine languages have 15 Code Fixer and 3 Scorpion programs each. Code Fixer and Chapter 6 Scorpion scoring and server replay are complete. The Unity screens and expansion to 30 Code Fixer programs per language remain open. |
| Q10 | Playtest with students; correct the questions that are too hard or too easy using the real statistics | Content version 2 |

Rough size: about 1,770 questions plus 300 programs (status 19 Dec 2026: all 2,250 question slots and the first 135 Code Fixer programs are written and checked). The time for a wave is not estimated yet; measure it on Python
(Q6) and then plan the other two. This is the biggest risk in the tracker; the waves make sure that something complete
is always playable.

Until a language is released, its version 1 files stay playable in the old four levels (the rule in the design document).

## 10. Decisions (all accepted on 19 December 2026)

| # | Question | Decision |
|---|----------|----------|
| D1 | Accept the numbers of sections 1, 3 and 4 (250 for each language)? | **Accepted.** Yes; if time is short, drop to 30 for each of regions 1 to 6 first (about 190 for each language) |
| D2 | `FillBlank` and `PredictOutput` are in the database but the importer rejects them. Add them to `ContentCatalog.TypeToDatabase`? | **Accepted.** Yes; they use choices like multiple choice, so only one line of code and two tests |
| D3 | How to mark the Typo Moth questions (one-letter differences) | **Accepted.** A new optional field `"tags": ["close_choices"]` in the question file; the database gets one column. Alternative: a new topic. |
| D4 | The three waves: Python, Java, C# first; JavaScript, TypeScript, PHP; then C++, Rust, SQL | **Accepted.** Accept (it is the proposal of the design document) |
| D5 | Should a hint be required for every question, even in the regions where hints are sold in the shop? | **Accepted.** Yes: the Extra Hint power-up needs text to show |
| D6 | The 30 Code Fixer programs for each language: 270 is large. Make 15 for each language first | **Accepted.** Yes, 15 for each language in the first release |

## 11. What the plan does not do

- The source files for steps Q5 to Q9 are in `Content/plan` and `Content/authoring`.
- The topics of the blueprint follow the server's list of topics. If a topic must be added or renamed, change
  `ContentCatalog.cs` and `blueprint.json` together.
- The Language Guardians and other optional extras do not need questions.

## 12. Chapter 6 program format (19 December 2026)

The separate `scorpion` kind keeps the three fortress programs independent of the Overlord finale. The language file holds a `scorpionPrograms` array. Each program has a unique title within its kind and language, a description, broken lines, a passcode and at least three wrong lines. Each repair has four choices, one correct index, a hint and an explanation. The three current puzzles are The Gate Relay, The Watchtower and The Twin Locks. SQL uses grouped readings for The Watchtower. The other languages use consecutive readings.

This content specification supersedes the one-error description in the first game design draft. After 18 Chapter 6 questions, the server requires three different programs in the selected language. Each fully repaired program takes two hit points. The passcode is the output of a repaired program. The server checks each line and choice against the stored repairs.

The following rules need a playtest. Each program shares one 45-second clock across all attempts. Freeze extends that clock once by ten seconds. Each correct line earns Chapter 6 rewards once using the remaining program time. A wrong choice, a click on a sound line or a timeout counts as a Story mistake. A timeout restarts the same program clock and keeps repaired lines fixed. Test whether students can read the program and make all three repairs in 45 seconds.
