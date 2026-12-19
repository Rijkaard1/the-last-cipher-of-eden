# Question checker

`verify_questions.py` checks the question files in `../questions` (step Q3 of `Design/Eden_V2_Question_Plan.md`).
It needs only Python 3. To run programs it also needs the real tools: `node`, `tsc`, `php`, `javac` and `java`, `dotnet`,
`g++`, `rustc` and `sqlite3` (all installed on the development computer).

```
python verify_questions.py                       # every language: rules and programs, writes ../verify/verify_report.md
python verify_questions.py --lang python java    # some languages
python verify_questions.py --static              # rules only, runs no program (a second or two)
python verify_questions.py --strict              # a warning also gives a failing exit code
python test_verify.py                            # the tests of the checker itself (45 tests)
python test_scorpion_combinations.py             # all 3,375 combinations for the current Chapter 6 programs
```

What it does:

* **Rules** (every question): formal English, 4 different choices, no "all of the above", a hint, an explanation, a code box of
  12 lines or fewer, the blank `___` of a fill-in-the-blank question, the order of an ordering question, the tag
  `close_choices` (the choices differ by 3 characters at most), the topic belongs to the region in `../plan/blueprint.json`.
  For a whole file: the place of the correct answer (A to D), the correct answer that is also the longest, duplicates, the
  same text and code in two languages.
* **Programs**: the code box is wrapped into a program if needed (for Java, C#, C++ and Rust the line `// in main:` separates the
  declarations from the statements), compiled and run, and the result is compared with the correct choice. A choice such as
  "An error" means that the program must fail. Another choice with the same output is an error (two correct answers).
* **How a question is checked** comes from its entry in `../verify/<language>.json`, or, without an entry, from its text:
  "What does this code print?" (run it), "Why does this code not compile?" (it must not compile), "This code compiles, but ..."
  (it must fail when it runs), "What does this query return?" (SQL on the table in the comment header). Every other question
  is marked *review*: a person reads it. The modes `stdout`, `sql`, `compile_fails`, `runtime_fails`, `substitute` (fill in the
  blank, or replace a line), `order` (put the lines in order) and `review` are described at the top of the script.

The checker also tests Code Fixer and Scorpion programs. Each repaired program must print its expected output. The original program, each broken line left in place alone and every individual incorrect choice must fail or print a different result. Scorpion programs must have a matching passcode and at least three errors. The normal checker tests one incorrect choice at a time.

Run `python test_scorpion_combinations.py` for the current Chapter 6 set. Each line has five states, the original line or one of four choices. The test checks all 125 combinations per program and requires exactly one solution. It batches the variants into one execution per program. This extra test assumes the current three-error puzzles have runnable alternatives and single numeric outputs. A future puzzle with syntax errors among its choices would need isolated execution.

Writing new questions (step Q6) is described in `../authoring/README.md`.

Other scripts (step Q4):

* `resort_questions.py` put the questions into the region and topic slots of `../plan/blueprint.json` and balanced the place of the correct answer (`--dry-run` shows what it would do; a second run changes nothing; the log is `../plan/resort_log.json`).
* `set_hints.py <language> <hints.json>` adds hints (`{"<id>": "<hint>"}`) to a question file; `--replace` overwrites existing hints.

Errors stop a language from being released; warnings are listed in the report and are fixed in step Q4 (re-sorting and quality).
