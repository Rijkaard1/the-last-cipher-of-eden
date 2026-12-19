# Question coverage report

Made by `Content/plan/coverage.py` from `blueprint.json` and `Content/questions/*.json`. Do not edit by hand.

## Per language

| Language | Wave | Questions now | Target | Usable as filed (region and topic match) | Usable if re-sorted (topic match only) | Still to write (after re-sorting) |
|---|---|---|---|---|---|---|
| python | 1 | 55 | 250 | 21 | 53 | 197 |
| java | 1 | 55 | 250 | 14 | 55 | 195 |
| csharp | 1 | 55 | 250 | 14 | 53 | 197 |
| javascript | 2 | 55 | 250 | 18 | 55 | 195 |
| typescript | 2 | 55 | 250 | 12 | 55 | 195 |
| php | 2 | 55 | 250 | 19 | 51 | 199 |
| cpp | 3 | 55 | 250 | 11 | 54 | 196 |
| rust | 3 | 55 | 250 | 14 | 52 | 198 |
| sql | 3 | 55 | 250 | 26 | 55 | 195 |
| **All 9** |  | **495** | **2250** | **149** | **483** | **1767** |

Both usable numbers are upper bounds: each question still has to be reread against the quality rules, and a question moved to another region may need a harder or easier wording.

## Per region and language (have / usable / target)

| Language | R0 | R1 | R2 | R3 | R4 | R5 | R6 |
|---|---|---|---|---|---|---|---|
| python | 3 / 3 / 10 | 7 / 7 / 40 | 7 / 3 / 40 | 8 / 5 / 40 | 14 / 0 / 40 | 11 / 0 / 40 | 5 / 3 / 40 |
| java | 2 / 2 / 10 | 8 / 6 / 40 | 7 / 4 / 40 | 8 / 2 / 40 | 14 / 0 / 40 | 11 / 0 / 40 | 5 / 0 / 40 |
| csharp | 2 / 2 / 10 | 8 / 6 / 40 | 7 / 4 / 40 | 8 / 2 / 40 | 14 / 0 / 40 | 11 / 0 / 40 | 5 / 0 / 40 |
| javascript | 2 / 2 / 10 | 8 / 8 / 40 | 7 / 4 / 40 | 8 / 1 / 40 | 14 / 0 / 40 | 11 / 1 / 40 | 5 / 2 / 40 |
| typescript | 0 / 0 / 10 | 9 / 5 / 40 | 8 / 3 / 40 | 8 / 3 / 40 | 14 / 0 / 40 | 11 / 1 / 40 | 5 / 0 / 40 |
| php | 3 / 3 / 10 | 7 / 7 / 40 | 7 / 3 / 40 | 8 / 3 / 40 | 14 / 0 / 40 | 11 / 0 / 40 | 5 / 3 / 40 |
| cpp | 2 / 2 / 10 | 8 / 5 / 40 | 7 / 3 / 40 | 8 / 1 / 40 | 14 / 0 / 40 | 11 / 0 / 40 | 5 / 0 / 40 |
| rust | 2 / 2 / 10 | 8 / 7 / 40 | 7 / 4 / 40 | 8 / 0 / 40 | 14 / 0 / 40 | 11 / 1 / 40 | 5 / 0 / 40 |
| sql | 0 / 0 / 10 | 9 / 9 / 40 | 8 / 2 / 40 | 8 / 5 / 40 | 14 / 2 / 40 | 11 / 5 / 40 | 5 / 3 / 40 |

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

- Position of the correct answer (A to D): A: 30%, B: 32%, C: 22%, D: 14% (even would be 25% each)
- Correct answer is also the longest choice: 51% (chance alone is about 25%)
- Questions with a hint: 41%
