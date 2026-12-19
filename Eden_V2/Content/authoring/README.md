# Writing the questions of a language (step Q6)

For each language the questions of the spine are written slot by slot, in files such as `python/r4.py` (one file for each region).

```
from authoring import Q, OL

Q("R4-08", "What does this code print?", code="...",
  right="Rook 30", wrong=["name hp", "Hero 30", "Rook"],
  hint="...", why="...")                       # a question with choices
OL("R3-33", "Put the lines in the right order ...", ["line 1", "line 2", "line 3"], out="Strong", hint="...", why="...")
```

* The slot (`R4-08`) gives the topic, the type and the difficulty; the question must fit the concept of the slot in `../plan/spine_general.txt` (`spine_sql.txt` for SQL).
* The correct choice is written first; `build.py` moves it so that A, B, C and D are used equally often.
* `out=` is the output of the program when a blank is filled in or when the lines are in order; `verify=` is an entry for `../verify/<language>.json` for the questions that the text alone does not explain (see `../tools/verify_questions.py`).
* A slot marked `[close_choices]` in the spine gets the tag automatically: its four choices must differ by 3 characters at most.

```
python build.py python                                  # old questions into their slots, new questions written, verify entries written
python ../tools/verify_questions.py --lang python       # every program is run; rules are checked
python ../plan/spine.py fill python                     # which slots of the spine are still empty
python ../plan/coverage.py                              # the report for all languages
```

**Code Fixer programs** (Q9) are written in `<language>/fixers.py` with `FX(...)` and `E(...)` (see `python/fixers.py`): give the lines of the CORRECT program and, for each wrong line, the broken line, three wrong fixes, the explanation and the hint. `build.py` writes `fixerPrograms` into the question file and `fixers` into the verify file; the checker runs the repaired program, the broken program and every wrong fix.

**Zero-Day Scorpion** has three programs in each `<language>/scorpions.py` file. The eight procedural versions share objectives and feedback in `scorpion.py`. SQL uses self-contained queries. Supply the repaired lines, at least three `E(...)` entries and the printed passcode to `SC(...)`. Each repair needs three distinct incorrect choices, a hint and an explanation. The builder emits `scorpionPrograms` in the question file and `scorpions` in the verification file. Keep titles stable because content updates use them as keys within each language and program kind.

`build.py` can be run again at any time: the questions it wrote (ids 100 to 740, one for each slot: `100 + 100 x region + slot number`) are replaced, and the questions of version 1 (ids 1 to 55) are kept. Questions of version 1 take the free slot of their region, topic and type (`../plan/assign_old.py`); questions that find no slot stay in the file as extras.
