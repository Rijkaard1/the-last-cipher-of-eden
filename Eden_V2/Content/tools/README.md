# Question checker

`verify_questions.py` checks the question files in `../questions` (step Q3 of `Design/Eden_V2_Question_Plan.md`).
It needs only Python 3. To run programs it also needs the real tools: `node`, `tsc`, `php`, `javac` and `java`, `dotnet`,
`g++`, `rustc` and `sqlite3` (all installed on the development computer).

```
python verify_questions.py                       # every language: rules and programs, writes ../verify/verify_report.md
python verify_questions.py --lang python java    # some languages
python verify_questions.py --static              # rules only, runs no program (a second or two)
python verify_questions.py --strict              # a warning also gives a failing exit code
python test_verify.py                            # the tests of the checker itself (31 tests)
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

Writing new questions (step Q6) is described in `../authoring/README.md`.

Other scripts (step Q4):

* `resort_questions.py` put the questions into the region and topic slots of `../plan/blueprint.json` and balanced the place of the correct answer (`--dry-run` shows what it would do; a second run changes nothing; the log is `../plan/resort_log.json`).
* `set_hints.py <language> <hints.json>` adds hints (`{"<id>": "<hint>"}`) to a question file; `--replace` overwrites existing hints.

Errors stop a language from being released; warnings are listed in the report and are fixed in step Q4 (re-sorting and quality).
