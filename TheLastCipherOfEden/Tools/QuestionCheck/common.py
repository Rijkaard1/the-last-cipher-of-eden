"""
Shared checks for the question files of The Last Cipher of Eden.

A language script (for example csharp_questions.py) lists its questions with q() and its final
program, and gives a Runner that knows how to compile and run that language. build() then:
  - checks the level pools (5 more than one play asks, for a different mix), 4 different choices, hints, and that every snippet fits the code box,
  - runs every "What does this print?" snippet and compares the output with the marked answer,
  - makes sure every "does not compile" snippet really fails with the expected error,
  - makes sure every "crashes" snippet really throws the expected error,
  - checks that the broken final program fails, the fixed one prints the passcode,
    and no single wrong fix also prints the passcode,
and only when everything passes writes Assets/Resources/Questions/<file>.json.
"""
import json
import os
import shutil
import tempfile

# Size of the code areas on screen (see EdenSceneBuilder).
MAX_CODE_COLS, MAX_CODE_LINES = 55, 12     # question code box
MAX_FINAL_COLS, MAX_FINAL_LINES = 50, 16   # final program rows (55 already touches the box edge)
LEVEL_COUNTS = {"Beginner": 12, "Amateur": 10, "Professional": 8, "Legend": 5}   # asked in one play
POOL_EXTRA = 5   # each level has 5 more questions than one play asks, so every play gets a different mix
MAX_ANSWER_CHARS = 80                      # an answer button holds about two lines
MAIN_MARK = "// in main:\n"   # in a snippet, the part after this line runs inside main()


class Questions:
    def __init__(self):
        self.items = []

    def q(self, difficulty, qtype, text, choices, correct, explanation, code="", hint="",
          run=None, statics="", no_compile=None, whole=False):
        """
        run         expected output of the snippet, or "!Name" when it must crash with error Name.
        statics     methods or types placed next to main() when the snippet is run. When the
                    snippet itself has a MAIN_MARK line, only the part after it goes into main().
        no_compile  text that must appear in the compiler error (the snippet must not compile).
        whole       the snippet is a method or type, not statements: it is placed next to main().
        """
        self.items.append(dict(difficulty=difficulty, type=qtype, text=text, code=code,
                               choices=choices, correctIndex=correct, hint=hint,
                               explanation=explanation, _run=run, _statics=statics,
                               _no_compile=no_compile, _whole=whole))


class Runner:
    """Override wrap() and compile_run() for each language."""
    final_name = "Cipher"

    def wrap(self, name, body, statics):
        raise NotImplementedError

    def compile_run(self, workdir, name, source):
        """Returns (compiled, compiler_errors, stdout, stderr)."""
        raise NotImplementedError


def build(language, file_name, questions, final, runner):
    problems = []

    def fail(msg):
        problems.append(msg)
        print("  FAIL  " + msg)

    items = questions.items
    for d, n in LEVEL_COUNTS.items():
        got = sum(1 for x in items if x["difficulty"] == d)
        if got != n + POOL_EXTRA:
            fail(f"{d} has {got} questions, needs {n + POOL_EXTRA} ({n} per play + {POOL_EXTRA} for the mix)")

    work = tempfile.mkdtemp(prefix="eden_" + file_name + "_")
    try:
        for i, x in enumerate(items, 1):
            x["id"] = i
            tag = f"Q{i}"
            if len(set(x["choices"])) != 4:
                fail(f"{tag}: needs 4 different choices")
            if any(len(c) > MAX_ANSWER_CHARS for c in x["choices"]):
                fail(f"{tag}: an answer is longer than {MAX_ANSWER_CHARS} characters (too long for its button)")
            if x["difficulty"] in ("Professional", "Legend") and not x["hint"]:
                fail(f"{tag}: needs a hint")
            lines = x["code"].splitlines()
            if len(lines) > MAX_CODE_LINES or any(len(l) > MAX_CODE_COLS for l in lines):
                fail(f"{tag}: code is too big for the code box")
            if x["_run"] is None and not x["_no_compile"]:
                continue

            if x["_whole"]:
                body, statics = "", x["code"]
            elif MAIN_MARK in x["code"]:
                body = x["code"].split(MAIN_MARK)[-1]
                statics = x["_statics"]
            else:
                body, statics = x["code"], x["_statics"]
            compiled, errors, out, err = runner.compile_run(work, tag, runner.wrap(tag, body, statics))

            if x["_no_compile"]:
                if compiled or x["_no_compile"] not in errors:
                    fail(f"{tag}: expected the compile error '{x['_no_compile']}', got: {errors[:300]}")
                else:
                    print(f"  ok    {tag}: does not compile ({x['_no_compile']})")
                continue
            if not compiled:
                fail(f"{tag}: does not compile:\n{errors}")
                continue
            want = x["_run"]
            if want.startswith("!") and len(want) > 1:
                if want[1:] in err:
                    print(f"  ok    {tag}: crashes with {want[1:]}")
                else:
                    fail(f"{tag}: expected {want[1:]}, got stdout={out!r} stderr={err[:200]!r}")
            elif out != want:
                fail(f"{tag}: prints {out!r}, expected {want!r}")
            elif x["type"] == "MultipleChoice" and out.replace("\n", " ") != x["choices"][x["correctIndex"]]:
                # output printed on several lines is shown in one answer, separated by spaces
                fail(f"{tag}: output {out!r} is not the marked answer {x['choices'][x['correctIndex']]!r}")
            else:
                print(f"  ok    {tag}: prints {out!r}")

        # ---- final program
        f = final
        if len(f["lines"]) > MAX_FINAL_LINES or any(len(l) > MAX_FINAL_COLS for l in f["lines"]):
            fail("the final program is too big for the screen")
        for e in f["errors"]:
            if len(e["fixChoices"]) != 4 or len(set(e["fixChoices"])) != 4:
                fail(f"final line {e['line']}: needs 4 different fixes")
            if any(len(c) > MAX_FINAL_COLS for c in e["fixChoices"]):
                fail(f"final line {e['line']}: a fix is too long for the screen")
            if not f["lines"][e["line"] - 1].strip():
                fail(f"final line {e['line']}: an error cannot be on a blank line")
            hint = e.get("hint", "")
            if not hint.strip():
                fail(f"final line {e['line']}: needs a hint (a clue for the final-challenge hint)")
            elif len(hint) > 110:
                fail(f"final line {e['line']}: the hint is too long for the feedback area (110 characters at most)")
            elif any(c.strip() and c.strip() in hint for c in [e["fixChoices"][e["correctFixIndex"]]]):
                fail(f"final line {e['line']}: the hint gives the whole fix away")
        name = runner.final_name
        compiled, errors, out, err = runner.compile_run(work, name, "\n".join(f["lines"]) + "\n")
        if compiled and out == f["passcode"]:
            fail("the broken final program already prints the passcode")
        fixed = list(f["lines"])
        for e in f["errors"]:
            fixed[e["line"] - 1] = e["fixChoices"][e["correctFixIndex"]]
        compiled, errors, out, err = runner.compile_run(work, name, "\n".join(fixed) + "\n")
        if not compiled or out != f["passcode"]:
            fail(f"the fixed final program should print {f['passcode']}, got {out!r} {errors[:300]} {err[:300]}")
        else:
            print(f"  ok    the fixed final program prints {out}")
        wrong_ok = True
        for e in f["errors"]:
            for k, choice in enumerate(e["fixChoices"]):
                if k == e["correctFixIndex"]:
                    continue
                attempt = list(fixed)
                attempt[e["line"] - 1] = choice
                compiled, errors, out, err = runner.compile_run(work, name, "\n".join(attempt) + "\n")
                if compiled and out == f["passcode"]:
                    wrong_ok = False
                    fail(f"final line {e['line']}: the wrong fix {choice.strip()!r} also prints the passcode")
        if wrong_ok:
            print("  ok    every wrong fix in the final program fails")
    finally:
        shutil.rmtree(work, ignore_errors=True)

    if problems:
        print(f"{len(problems)} PROBLEM(S): {file_name}.json was not written")
        return 1
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    dest = os.path.join(root, "Assets", "Resources", "Questions", file_name + ".json")
    data = {"language": language,
            "questions": [{k: x[k] for k in ("id", "difficulty", "type", "text", "code", "choices",
                                              "correctIndex", "hint", "explanation")} for x in items],
            "finalChallenge": final}
    with open(dest, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    print(f"ALL {language.upper()} CHECKS PASSED, wrote {os.path.relpath(dest, root)}")
    return 0
