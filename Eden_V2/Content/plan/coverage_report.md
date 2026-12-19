# Question coverage report

Made by `Content/plan/coverage.py` from `blueprint.json` and `Content/questions/*.json`. Do not edit by hand.

## Per language

| Language | Wave | Questions now | Target | Usable as filed (region and topic match) | Usable if re-sorted (topic match only) | Still to write (after re-sorting) |
|---|---|---|---|---|---|---|
| python | 1 | 253 | 250 | 250 | 250 | 0 |
| java | 1 | 55 | 250 | 55 | 55 | 195 |
| csharp | 1 | 55 | 250 | 53 | 53 | 197 |
| javascript | 2 | 55 | 250 | 55 | 55 | 195 |
| typescript | 2 | 55 | 250 | 55 | 55 | 195 |
| php | 2 | 55 | 250 | 51 | 51 | 199 |
| cpp | 3 | 55 | 250 | 54 | 54 | 196 |
| rust | 3 | 55 | 250 | 52 | 52 | 198 |
| sql | 3 | 55 | 250 | 55 | 55 | 195 |
| **All 9** |  | **693** | **2250** | **680** | **680** | **1570** |

Both usable numbers are upper bounds: each question still has to be reread against the quality rules, and a question moved to another region may need a harder or easier wording.

## Per region and language (have / usable / target)

| Language | R0 | R1 | R2 | R3 | R4 | R5 | R6 |
|---|---|---|---|---|---|---|---|
| python | 10 / 10 / 10 | 40 / 40 / 40 | 40 / 40 / 40 | 43 / 40 / 40 | 40 / 40 / 40 | 40 / 40 / 40 | 40 / 40 / 40 |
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
| multiple_choice | 240 | 540 | 300 |
| quick | 47 | 108 | 61 |
| fill_blank | 42 | 378 | 336 |
| predict_output | 54 | 486 | 432 |
| find_error | 129 | 360 | 231 |
| order_lines | 14 | 126 | 112 |
| correct_module | 48 | 72 | 24 |
| correct_loop | 34 | 54 | 20 |
| correct_data_structure | 85 | 126 | 41 |

## Quality of the questions that exist

- Position of the correct answer (A to D): A: 25%, B: 24%, C: 25%, D: 24% (even would be 25% each)
- Correct answer is strictly the longest choice: 36% (more than 35% is a warning; chance alone is about 25%)
- Questions with a hint: 100%
