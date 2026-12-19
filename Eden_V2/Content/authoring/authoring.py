"""Helpers to write the questions of one language slot by slot (step Q6 of the question plan).

A file such as python/r4.py says, for each slot of the spine, the question for that slot:

    from authoring import Q, OL
    Q("R4-01", "Which statement describes a class?", right="A plan for making objects", wrong=["...", "...", "..."],
      hint="...", why="...")

`build.py <language>` reads every file of the folder, puts the old questions into their slots (assign_old.py), writes
the new ones into ../questions/<language>.json (ids 100 + region * 100 + slot number) and the verify entries into
../verify/<language>.json. The correct answer is given first; build.py moves it to a place that keeps A to D equally used.
After a build run  python ../tools/verify_questions.py --lang <language>.
"""
import re

FILE_TYPE = {"quick": "QuickQuestion", "multiple_choice": "MultipleChoice", "fill_blank": "FillBlank", "predict_output": "PredictOutput",
             "find_error": "FindError", "correct_module": "CorrectModule", "correct_loop": "CorrectLoop",
             "correct_data_structure": "CorrectDataStructure", "order_lines": "OrderLines"}
DIFFICULTY_NAME = {1: "Beginner", 2: "Amateur", 3: "Professional", 4: "Legend"}
ITEMS = {}
FIXERS = []
SCORPIONS = []


def _add(item):
    if item["slot"] in ITEMS:
        raise ValueError(f"the slot {item['slot']} is written twice")
    ITEMS[item["slot"]] = item


def Q(slot, text, right, wrong, hint, why, code="", out=None, verify=None, find=None, d=None, tags=None):
    """One question with choices.
    right, wrong   the correct choice and the three wrong ones
    hint, why      the hint and the explanation (formal English)
    code           the code box ('___' marks the blank of a fill-in-the-blank question)
    out            the output of the program when the blank is filled with the correct choice (fill_blank, and find_error with find)
    find           find_error that asks for the fixing line: the buggy line in the code that the choices replace
    verify         an entry for Content/verify/<language>.json, when the text does not decide it (see tools/verify_questions.py)
    d              the difficulty, when it is not the one of the slot"""
    _add({"slot": slot, "kind": "choice", "text": text, "right": right, "wrong": list(wrong), "hint": hint, "why": why, "code": code,
          "out": out, "verify": verify, "find": find, "d": d, "tags": tags or []})


def OL(slot, text, lines, hint, why, out=None, verify=None, d=None):
    """A question that asks to put lines in order. `lines` are written in the CORRECT order; build.py scrambles them.
    out is the output of the program when the lines are in the correct order; for steps that are not a program give
    verify={"mode": "review", "by": "name"}."""
    _add({"slot": slot, "kind": "order", "text": text, "lines": list(lines), "hint": hint, "why": why, "out": out, "verify": verify, "d": d})


def FX(title, about, d, correct, errors, out, setup=None):
    """A Code Fixer program (a short program with one to three wrong lines; the player finds each wrong line and chooses its fix).
    title     the name of the program (unique in the language)
    about     one sentence that says what the program should do, in formal English
    d         the difficulty, 1 to 4
    correct   the lines of the CORRECT program (at most 14)
    errors    one E(...) for each wrong line, 1 to 3
    out       what the correct program prints (the checker runs it)
    setup     SQL that is run first (SQL only)"""
    FIXERS.append({"title": title, "about": about, "d": d, "correct": list(correct), "errors": list(errors), "out": out, "setup": setup})


def SC(title, about, correct, errors, passcode, setup=None):
    """Chapter 6 program. Supply the repaired lines, at least three E entries and the printed passcode."""
    SCORPIONS.append({"title": title, "about": about, "correct": list(correct), "errors": list(errors),
                      "out": passcode, "setup": setup})


def E(line, broken, wrong, why, hint):
    """One wrong line of a repair program. line is the number of the line (1 = first), broken is the wrong line as the player
    sees it, wrong are the three wrong fixes (the right fix is the line of the correct program)."""
    return {"line": line, "broken": broken, "wrong": list(wrong), "why": why, "hint": hint}


def type_name(slot_type):
    return FILE_TYPE[slot_type]


def clean(text):
    return re.sub(r"\s+$", "", text.replace("\r", ""))


# The standard table of the SQL questions (plan/spine_sql.txt): shown as a comment above the query and read by the checker as a table.
PLAYERS = ("-- players\n-- id | name | score | team\n-- 1  | Mia  | 90    | Red\n-- 2  | Leo  | 75    | Blue\n"
           "-- 3  | Ana  | 90    | Red\n-- 4  | Tom  | NULL  | Blue\n\n")
# The second table, for the joins: described in the text of the question and made by the verify entry ("setup")
TEAMS_SETUP = "CREATE TABLE teams (name, base); INSERT INTO teams VALUES ('Red', 'Mars'); INSERT INTO teams VALUES ('Blue', 'Moon');"
# The same table as SQL statements, for the questions in which the lines of a query are put in order (verify entry "setup")
PLAYERS_SQL = ("CREATE TABLE players (id, name, score, team); INSERT INTO players VALUES (1, 'Mia', 90, 'Red'); "
               "INSERT INTO players VALUES (2, 'Leo', 75, 'Blue'); INSERT INTO players VALUES (3, 'Ana', 90, 'Red'); "
               "INSERT INTO players VALUES (4, 'Tom', NULL, 'Blue');")
# A fifth player whose team is not in the table teams (for the LEFT JOIN questions); the header shows him, the setup inserts him
PLAYERS5 = PLAYERS.rstrip("\n") + "\n-- 5  | Zed  | 60    | Green\n\n"
ZED_SETUP = "INSERT INTO players VALUES (5, 'Zed', 60, 'Green');"
BASES_SETUP = "CREATE TABLE bases (name, km); INSERT INTO bases VALUES ('Mars', 225); INSERT INTO bases VALUES ('Moon', 384);"
