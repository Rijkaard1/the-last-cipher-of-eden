# Question coverage report

Made by `Content/plan/coverage.py` from `blueprint.json` and `Content/questions/*.json`. Do not edit by hand.

## Per language

| Language | Wave | Questions now | Target | Usable as filed (region and topic match) | Usable if re-sorted (topic match only) | Still to write (after re-sorting) |
|---|---|---|---|---|---|---|
| python | 1 | 55 | 250 | 53 | 53 | 197 |
| java | 1 | 55 | 250 | 55 | 55 | 195 |
| csharp | 1 | 55 | 250 | 53 | 53 | 197 |
| javascript | 2 | 55 | 250 | 55 | 55 | 195 |
| typescript | 2 | 55 | 250 | 55 | 55 | 195 |
| php | 2 | 55 | 250 | 51 | 51 | 199 |
| cpp | 3 | 55 | 250 | 54 | 54 | 196 |
| rust | 3 | 55 | 250 | 52 | 52 | 198 |
| sql | 3 | 55 | 250 | 55 | 55 | 195 |
| **All 9** |  | **495** | **2250** | **483** | **483** | **1767** |

Both usable numbers are upper bounds: each question still has to be reread against the quality rules, and a question moved to another region may need a harder or easier wording.

## Per region and language (have / usable / target)

| Language | R0 | R1 | R2 | R3 | R4 | R5 | R6 |
|---|---|---|---|---|---|---|---|
| python | 5 / 5 / 10 | 9 / 9 / 40 | 7 / 7 / 40 | 28 / 26 / 40 | 0 / 0 / 40 | 2 / 2 / 40 | 4 / 4 / 40 |
| java | 6 / 6 / 10 | 14 / 14 / 40 | 9 / 9 / 40 | 24 / 24 / 40 | 1 / 1 / 40 | 0 / 0 / 40 | 1 / 1 / 40 |
| csharp | 7 / 7 / 10 | 11 / 11 / 40 | 8 / 8 / 40 | 27 / 25 / 40 | 1 / 1 / 40 | 0 / 0 / 40 | 1 / 1 / 40 |
| javascript | 9 / 9 / 10 | 15 / 15 / 40 | 6 / 6 / 40 | 20 / 20 / 40 | 2 / 2 / 40 | 1 / 1 / 40 | 2 / 2 / 40 |
| typescript | 7 / 7 / 10 | 4 / 4 / 40 | 12 / 12 / 40 | 24 / 24 / 40 | 4 / 4 / 40 | 4 / 4 / 40 | 0 / 0 / 40 |
| php | 10 / 10 / 10 | 9 / 9 / 40 | 6 / 6 / 40 | 24 / 20 / 40 | 1 / 1 / 40 | 2 / 2 / 40 | 3 / 3 / 40 |
| cpp | 7 / 7 / 10 | 11 / 11 / 40 | 11 / 11 / 40 | 21 / 20 / 40 | 2 / 2 / 40 | 2 / 2 / 40 | 1 / 1 / 40 |
| rust | 9 / 9 / 10 | 11 / 11 / 40 | 9 / 9 / 40 | 24 / 21 / 40 | 1 / 1 / 40 | 1 / 1 / 40 | 0 / 0 / 40 |
| sql | 10 / 10 / 10 | 4 / 4 / 40 | 1 / 1 / 40 | 2 / 2 / 40 | 2 / 2 / 40 | 21 / 21 / 40 | 15 / 15 / 40 |

## Question types (all languages together)

| Type | Have | Target | Missing |
|---|---|---|---|
| multiple_choice | 201 | 540 | 339 |
| quick | 39 | 108 | 69 |
| fill_blank | 0 | 378 | 378 |
| predict_output | 0 | 486 | 486 |
| find_error | 99 | 360 | 261 |
| order_lines | 0 | 126 | 126 |
| correct_module | 46 | 72 | 26 |
| correct_loop | 32 | 54 | 22 |
| correct_data_structure | 78 | 126 | 48 |

## Quality of the questions that exist

- Position of the correct answer (A to D): A: 25%, B: 25%, C: 25%, D: 24% (even would be 25% each)
- Correct answer is also the longest choice: 51% (chance alone is about 25%)
- Questions with a hint: 100%
