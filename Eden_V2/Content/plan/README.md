# Question plan files

| File | What it is |
|------|------------|
| `blueprint.json` | The target of the question bank: 250 questions for each language, with the topics, types and difficulty of every region |
| `coverage.py`, `coverage_report.md` | Compares the blueprint with the real question files (`python coverage.py`) |
| `resort_log.json` | What step Q4 changed when it put the old questions into the blueprint |
| `spine_matrix.json` | Step Q5: for each region, how many slots of each type each topic gets (a table that adds up to the blueprint) |
| `spine_general.txt` | **The spine of the general languages**: 250 concept slots (Python, Java, C#, JavaScript, TypeScript, PHP, C++, Rust). Edit this file |
| `spine_sql.txt` | The spine of SQL: 250 concept slots, with the standard tables of the examples |
| `spine.py`, `spine.json` | `python spine.py check` checks both spine files against the blueprint and writes `spine.json`; `status` shows how many concepts are written; `skeleton` makes empty files (it never overwrites) |
| `test_spine.py` | Tests of `spine.py` |
| `assign_old.py`, `assigned_<language>.json` | Step Q6: puts the old questions of a language into free slots of the spine (used by `../authoring/build.py`) |

How the spine is used (step Q6): for a language, take the slots of the spine in order, and for each slot write one question in the
syntax of that language (or reuse an old question that has the same idea), with the same topic, type and difficulty. Then run
`../tools/verify_questions.py`.
