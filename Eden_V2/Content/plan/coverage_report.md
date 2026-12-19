# Question coverage report

Made by `Content/plan/coverage.py` from `blueprint.json` and `Content/questions/*.json`. Do not edit by hand.

## Per language

| Language | Wave | Questions now | Target | Usable as filed (region and topic match) | Usable if re-sorted (topic match only) | Still to write (after re-sorting) |
|---|---|---|---|---|---|---|
| python | 1 | 253 | 250 | 250 | 250 | 0 |
| java | 1 | 252 | 250 | 250 | 250 | 0 |
| csharp | 1 | 254 | 250 | 250 | 250 | 0 |
| javascript | 2 | 254 | 250 | 250 | 250 | 0 |
| typescript | 2 | 251 | 250 | 250 | 250 | 0 |
| php | 2 | 255 | 250 | 250 | 250 | 0 |
| cpp | 3 | 55 | 250 | 54 | 54 | 196 |
| rust | 3 | 55 | 250 | 52 | 52 | 198 |
| sql | 3 | 55 | 250 | 55 | 55 | 195 |
| **All 9** |  | **1684** | **2250** | **1661** | **1661** | **589** |

Both usable numbers are upper bounds: each question still has to be reread against the quality rules, and a question moved to another region may need a harder or easier wording.

## Per region and language (have / usable / target)

| Language | R0 | R1 | R2 | R3 | R4 | R5 | R6 |
|---|---|---|---|---|---|---|---|
| python | 10 / 10 / 10 | 40 / 40 / 40 | 40 / 40 / 40 | 43 / 40 / 40 | 40 / 40 / 40 | 40 / 40 / 40 | 40 / 40 / 40 |
| java | 11 / 10 / 10 | 40 / 40 / 40 | 40 / 40 / 40 | 41 / 40 / 40 | 40 / 40 / 40 | 40 / 40 / 40 | 40 / 40 / 40 |
| csharp | 11 / 10 / 10 | 41 / 40 / 40 | 40 / 40 / 40 | 42 / 40 / 40 | 40 / 40 / 40 | 40 / 40 / 40 | 40 / 40 / 40 |
| javascript | 11 / 10 / 10 | 43 / 40 / 40 | 40 / 40 / 40 | 40 / 40 / 40 | 40 / 40 / 40 | 40 / 40 / 40 | 40 / 40 / 40 |
| typescript | 11 / 10 / 10 | 40 / 40 / 40 | 40 / 40 / 40 | 40 / 40 / 40 | 40 / 40 / 40 | 40 / 40 / 40 | 40 / 40 / 40 |
| php | 12 / 10 / 10 | 43 / 40 / 40 | 40 / 40 / 40 | 40 / 40 / 40 | 40 / 40 / 40 | 40 / 40 / 40 | 40 / 40 / 40 |
| cpp | 7 / 7 / 10 | 11 / 11 / 40 | 11 / 11 / 40 | 21 / 20 / 40 | 2 / 2 / 40 | 2 / 2 / 40 | 1 / 1 / 40 |
| rust | 9 / 9 / 10 | 11 / 11 / 40 | 9 / 9 / 40 | 24 / 21 / 40 | 1 / 1 / 40 | 1 / 1 / 40 | 0 / 0 / 40 |
| sql | 10 / 10 / 10 | 4 / 4 / 40 | 1 / 1 / 40 | 2 / 2 / 40 | 2 / 2 / 40 | 21 / 21 / 40 | 15 / 15 / 40 |

## Question types (all languages together)

| Type | Have | Target | Missing |
|---|---|---|---|
| multiple_choice | 434 | 540 | 106 |
| quick | 87 | 108 | 21 |
| fill_blank | 252 | 378 | 126 |
| predict_output | 324 | 486 | 162 |
| find_error | 281 | 360 | 79 |
| order_lines | 84 | 126 | 42 |
| correct_module | 65 | 72 | 7 |
| correct_loop | 44 | 54 | 10 |
| correct_data_structure | 113 | 126 | 13 |

## Quality of the questions that exist

- Position of the correct answer (A to D): A: 25%, B: 24%, C: 24%, D: 24% (even would be 25% each)
- Correct answer is strictly the longest choice: 26% (more than 35% is a warning; chance alone is about 25%)
- Questions with a hint: 100%
