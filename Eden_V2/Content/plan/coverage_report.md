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
| cpp | 3 | 256 | 250 | 250 | 250 | 0 |
| rust | 3 | 252 | 250 | 250 | 250 | 0 |
| sql | 3 | 257 | 250 | 250 | 250 | 0 |
| **All 9** |  | **2284** | **2250** | **2250** | **2250** | **0** |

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
| cpp | 11 / 10 / 10 | 44 / 40 / 40 | 40 / 40 / 40 | 41 / 40 / 40 | 40 / 40 / 40 | 40 / 40 / 40 | 40 / 40 / 40 |
| rust | 11 / 10 / 10 | 41 / 40 / 40 | 40 / 40 / 40 | 40 / 40 / 40 | 40 / 40 / 40 | 40 / 40 / 40 | 40 / 40 / 40 |
| sql | 11 / 10 / 10 | 40 / 40 / 40 | 40 / 40 / 40 | 40 / 40 / 40 | 40 / 40 / 40 | 43 / 40 / 40 | 43 / 40 / 40 |

## Question types (all languages together)

| Type | Have | Target | Missing |
|---|---|---|---|
| multiple_choice | 555 | 540 | 0 |
| quick | 108 | 108 | 0 |
| fill_blank | 378 | 378 | 0 |
| predict_output | 486 | 486 | 0 |
| find_error | 370 | 360 | 0 |
| order_lines | 126 | 126 | 0 |
| correct_module | 74 | 72 | 0 |
| correct_loop | 54 | 54 | 0 |
| correct_data_structure | 133 | 126 | 0 |

## Quality of the questions that exist

- Position of the correct answer (A to D): A: 25%, B: 24%, C: 24%, D: 24% (even would be 25% each)
- Correct answer is strictly the longest choice: 25% (more than 35% is a warning; chance alone is about 25%)
- Questions with a hint: 100%
