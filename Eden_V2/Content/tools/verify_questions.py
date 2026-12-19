#!/usr/bin/env python3
"""Checks the question files of version 2 (step Q3 of the question plan).

    python verify_questions.py                    # every language, rules and real compilers
    python verify_questions.py --lang python java # some languages
    python verify_questions.py --static           # rules only, no program is run
    python verify_questions.py --strict           # warnings also give a failing exit code

Two kinds of check (Design/Eden_V2_Question_Plan.md, sections 7 and 8):

  1. RULES (no program is run): formal English, four distinct choices, a hint and an explanation, a short code box,
     the place of the correct answer, a correct answer that is not always the longest, duplicates, the type of the
     question, the tag close_choices.
  2. PROGRAMS: the code box is run with the real compiler or interpreter and the result is compared with the correct
     choice. How a question is checked is decided by its entry in Content/verify/<language>.json; a question
     without an entry is checked by what its text says ("What does this code print?", "Why does this code not
     compile?", "What does this query return?"), and every other question is marked "review" (a person reads it).

Entries of Content/verify/<language>.json  ("checks": { "<question id>": { ... } }):

    {"mode": "stdout"}                          run the code box; the output must be the correct choice
    {"mode": "stdout", "expected": "3 4"}       ... or this text
    {"mode": "compile_fails"}                   the code must not compile (or, for an interpreter, must not start)
    {"mode": "runtime_fails"}                   it must compile and then fail when it runs
    {"mode": "sql", "expected": "Leo"}          run a query on the tables written in the comment header of the code box
    {"mode": "sql", "setup": "CREATE TABLE ...;"}   SQL that is run first (a table that only the text of the question describes); "setup" works in every mode for SQL
    {"mode": "substitute", "find": "___", "expected": "4"}
                                                fill in the blank / replace a line: put each choice in place of `find`;
                                                the correct choice must give `expected` (or only run when it is omitted);
                                                each wrong choice must fail or give another output
    {"mode": "template", "template": "for i in ...\n{choice}", "expected": "1 2"}
                                                the choices are pieces of code: put each choice into the template
    {"mode": "order", "expected": "5"}          put the lines in the correct order and run them
    {"mode": "review", "by": "name"}            no program can check it; a person has read it

Scorpion programs ("scorpionPrograms", verify key "scorpions") use the same checks with a required passcode and at least three errors.
Code Fixer programs ("fixerPrograms" in the question file; "fixers": { "<title>": {"expected": "...", "setup": "..."} } in the verify file):
  the program with every right fix must print `expected`; the broken program, each wrong line left alone and each wrong fix must fail or print
  something else (so every wrong line is really wrong and every wrong fix is really wrong).

Exit code: 0 when there is no error, 1 when there is at least one error (with --strict also a warning), 2 when a tool is missing.
"""
import argparse
import concurrent.futures as cf
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.normpath(os.path.join(HERE, ".."))
LANGUAGES = ["python", "java", "csharp", "javascript", "typescript", "php", "cpp", "rust", "sql"]
EXE = ".exe" if os.name == "nt" else ""
RUN_TIMEOUT = 20
COMPILE_TIMEOUT = 90


# ---------------------------------------------------------------------------------------------------------------------
# Results
# ---------------------------------------------------------------------------------------------------------------------
class Issue:
    def __init__(self, level, lang, qid, rule, message):
        self.level, self.lang, self.qid, self.rule, self.message = level, lang, qid, rule, message

    def __str__(self):
        where = f"{self.lang} #{self.qid}" if self.qid is not None else self.lang
        return f"{self.level.upper():7} {where}: [{self.rule}] {self.message}"


class Outcome:
    """What happened when a program was compiled and run."""

    def __init__(self, compiled, ran_ok, stdout="", stderr="", stage="run"):
        self.compiled, self.ran_ok, self.stdout, self.stderr, self.stage = compiled, ran_ok, stdout, stderr, stage

    @property
    def failed(self):
        return not (self.compiled and self.ran_ok)

    def short(self):
        text = (self.stderr or self.stdout or "").strip().splitlines()
        return (text[0] if text else "")[:160]


# ---------------------------------------------------------------------------------------------------------------------
# Rules (no program is run)
# ---------------------------------------------------------------------------------------------------------------------
CONTRACTION = re.compile(r"\b(?:\w+n't|it's|that's|what's|there's|let's|you're|they're|we're|I'm|you'll|we'll|they'll|can't|won't|don't)\b", re.I)
BANNED_CHOICE = re.compile(r"all of the above|none of the above|both a and b", re.I)
ERRORISH = re.compile(r"\b(error|exception|does not compile|doesn't compile|not compile|crash|panic|fails?|throws?|undefined behaviou?r)\b", re.I)
NOTHING = re.compile(r"^(nothing|no output|nothing is printed|nothing is printed\.?)$", re.I)
MAX_CODE_LINES = 12


def levenshtein(a, b):
    if a == b:
        return 0
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def check_rules(lang, q, blueprint=None):
    """The rules of section 7 that belong to one question."""
    out = []
    qid = q["id"]
    qtype = q.get("type", "")
    ordering = qtype == "OrderLines"
    choices = q.get("lines" if ordering else "choices") or []

    def add(level, rule, message):
        out.append(Issue(level, lang, qid, rule, message))

    texts = [q.get("text", ""), q.get("explanation", ""), q.get("hint", "") or ""] + ([] if ordering else list(choices))
    for t in texts:
        m = CONTRACTION.search(t)
        if m:
            add("warning", "formal-english", f"contraction '{m.group(0)}'")
            break
    if not (q.get("hint") or "").strip():
        add("warning", "hint-missing", "the question has no hint (decision D5)")
    if not (q.get("explanation") or "").strip():
        add("error", "explanation-missing", "the question has no explanation")

    if ordering:
        if not 3 <= len(choices) <= 8:
            add("error", "order-lines", "OrderLines needs 3 to 8 lines")
        order = q.get("correctOrder") or []
        if sorted(order) != list(range(len(choices))):
            add("error", "order-lines", "correctOrder must hold every number once")
        elif order == list(range(len(choices))):
            add("error", "order-lines", "the lines are shown in the correct order already")
    else:
        if len(choices) != 4:
            add("warning", "choices", f"{len(choices)} choices; the plan wants 4")
        if len({c.strip() for c in choices}) != len(choices):
            add("error", "choices", "two choices are the same")
        if any(BANNED_CHOICE.search(c) for c in choices):
            add("error", "choices", "a choice says 'all of the above' or similar")
        idx = q.get("correctIndex")
        if not isinstance(idx, int) or not 0 <= idx < len(choices):
            add("error", "choices", "correctIndex does not point to a choice")

    code = q.get("code") or ""
    if "\t" in code:
        add("warning", "code-style", "the code box has a tab; indent with spaces")
    if len(code.splitlines()) > MAX_CODE_LINES:
        add("warning", "code-length", f"the code box has {len(code.splitlines())} lines; the plan allows {MAX_CODE_LINES}")
    if qtype == "FillBlank" and "___" not in code:
        add("error", "fill-blank", "a FillBlank question needs the blank '___' in its code")
    if qtype == "PredictOutput" and not code.strip():
        add("error", "predict-output", "a PredictOutput question needs a code box")

    tags = q.get("tags") or []
    if "close_choices" in tags and not ordering and len(choices) > 1:
        far = max(levenshtein(a.strip(), b.strip()) for i, a in enumerate(choices) for b in choices[i + 1:])
        if far > 3:
            add("error", "close-choices", f"tagged close_choices, but two choices differ by {far} characters (3 at most)")

    if blueprint is not None and q.get("region") is not None and q.get("topic"):
        plan = blueprint["regions"].get(str(q["region"]))
        if plan:
            topics = plan["sqlTopics"] if lang == "sql" else plan["topics"]
            if q["topic"] not in topics:
                add("warning", "blueprint", f"topic '{q['topic']}' is not in the plan of region {q['region']}")
    return out


def check_file_rules(lang, questions):
    """Rules about the file as a whole: balance of positions, the longest choice, duplicates."""
    out = []
    mc = [q for q in questions if q.get("type") != "OrderLines" and q.get("choices")]
    n = len(mc)
    if n >= 20:
        pos = Counter(q["correctIndex"] for q in mc)
        slack = 0.03 if n >= 200 else 0.08
        for i, letter in enumerate("ABCD"):
            share = pos[i] / n
            if abs(share - 0.25) > slack:
                out.append(Issue("warning", lang, None, "position",
                                 f"the correct answer is {letter} in {share:.0%} of the questions (about 25% is wanted, plus or minus {slack:.0%})"))
        # strictly longer than every other choice (equal lengths, as in 10 and 15, are not a hint)
        longest = sum(1 for q in mc if len(q["choices"][q["correctIndex"]]) > max(len(c) for i, c in enumerate(q["choices"]) if i != q["correctIndex"]))
        if longest / n > 0.35:
            out.append(Issue("warning", lang, None, "longest-choice",
                             f"the correct answer is strictly the longest choice in {longest / n:.0%} of the questions (more than 35%; chance alone gives about 25%)"))
    seen = {}
    for q in questions:
        key = (q.get("text", "").strip().lower(), (q.get("code") or "").strip())
        if key in seen:
            out.append(Issue("error", lang, q["id"], "duplicate", f"the same text and code as question #{seen[key]}"))
        else:
            seen[key] = q["id"]
    return out


def check_cross_language(files):
    """The same text with the same code in two languages (rule 9). The text alone may repeat when the code differs."""
    out = []
    by_key = defaultdict(list)
    for lang, questions in files.items():
        for q in questions:
            code = (q.get("code") or "").strip()
            if code:
                by_key[(q.get("text", "").strip().lower(), code)].append((lang, q["id"]))
    for (_, _), where in by_key.items():
        if len({w[0] for w in where}) > 1:
            out.append(Issue("warning", "all", None, "duplicate-language", "the same text and code in " + ", ".join(f"{l} #{i}" for l, i in where)))
    return out


# ---------------------------------------------------------------------------------------------------------------------
# How a question is checked
# ---------------------------------------------------------------------------------------------------------------------
def infer_mode(lang, q):
    """What a question without an entry is checked by (the questions of version 1 have no entries)."""
    if q.get("type") in ("OrderLines", "FillBlank"):
        return {"mode": "review", "auto": True}
    text = q.get("text", "")
    code = q.get("code") or ""
    if not code.strip():
        return {"mode": "review", "auto": True}
    if lang == "sql":
        if re.search(r"\b(does|do)\b.*\b(query|queries|statement)\b.*\b(return|give|show|print)", text, re.I) or re.search(r"what is the result|which (names?|rows?|values?|players?|teams?)\b.*(return|show)", text, re.I):
            return {"mode": "sql", "auto": True}
        if re.search(r"fails?\b|error|wrong", text, re.I) and re.search(r"\bINSERT|CREATE|UPDATE|DELETE\b", code):
            return {"mode": "review", "auto": True}
        return {"mode": "review", "auto": True}
    if re.search(r"what (does|will) (this|the) (code|program|snippet|function|class|loop|script)[^?]*\b(print|output|display|show|return)", text, re.I) \
            or re.search(r"what is (printed|the output|displayed)", text, re.I):
        return {"mode": "stdout", "auto": True}
    if re.search(r"(not|n't) (compile|run)|does not compile|compile error|compiler (reject|refuse)|will not compile", text, re.I):
        return {"mode": "compile_fails", "auto": True}
    if re.search(r"compiles?,? but|\bcrash(?:es)?\b|throws? an? |\bpanic", text, re.I):
        return {"mode": "runtime_fails", "auto": True}
    return {"mode": "review", "auto": True}


def norm(text):
    return re.sub(r"\s+", " ", text.replace("\r", "")).strip()


# ---------------------------------------------------------------------------------------------------------------------
# Wrapping a snippet into a program
# ---------------------------------------------------------------------------------------------------------------------
MAIN_MARKER = re.compile(r"^[ \t]*(?://|#|--)[ \t]*in main:?[ \t]*$", re.I | re.M)


def top_level_units(code):
    """Splits C-like code into units at brace depth 0: a unit ends at ';' or at the '}' that closes depth 0.
    Preprocessor lines (#include) are units of their own. Strings and comments are skipped."""
    units, cur, depth, i, n = [], [], 0, 0, len(code)

    def flush():
        text = "".join(cur).strip("\n")
        if text.strip():
            units.append(text)
        cur.clear()

    def next_word(pos):
        m = re.compile(r"\s*([A-Za-z_;.),]+)").match(code, pos)
        return m.group(1) if m else ""

    while i < n:
        c = code[i]
        if depth == 0 and c == "#" and (not cur or "".join(cur).strip() == "") and not code.startswith("#[", i) and not code.startswith("#!", i):
            end = code.find("\n", i)
            end = n if end < 0 else end
            flush()
            cur.append(code[i:end])
            flush()
            i = end + 1
            continue
        if code.startswith("//", i):
            end = code.find("\n", i)
            end = n if end < 0 else end
            cur.append(code[i:end])
            i = end
            continue
        if code.startswith("/*", i):
            end = code.find("*/", i + 2)
            end = n if end < 0 else end + 2
            cur.append(code[i:end])
            i = end
            continue
        if c == '"' or (c == "'" and re.match(r"'(?:\\.|[^\\'])'", code[i:i + 6])):
            j = i + 1
            while j < n and code[j] != c:
                j += 2 if code[j] == "\\" else 1
            cur.append(code[i:j + 1])
            i = j + 1
            continue
        cur.append(c)
        if c in "{([":
            depth += 1
        elif c in "})]":
            depth -= 1
            if depth == 0 and c == "}":
                if next_word(i + 1) not in ("else", "catch", "finally", "while", ";", ".", ")", ","):
                    flush()
        elif c == ";" and depth == 0:
            flush()
        i += 1
    flush()
    return units


JAVA_TYPE = re.compile(r"^(?:@\w+(?:\([^)]*\))?\s*)*(?:(?:public|private|protected|static|final|abstract|sealed|non-sealed|strictfp)\s+)*(?:class|interface|enum|record)\b")
CS_TYPE = re.compile(r"^(?:\[[^\]]*\]\s*)*(?:(?:public|private|protected|internal|static|sealed|abstract|partial|readonly)\s+)*(?:class|interface|enum|record|struct|delegate)\b")
METHOD = re.compile(r"^(?:@\w+(?:\([^)]*\))?\s*|\[[^\]]*\]\s*)*(?:(?:public|private|protected|internal|static|final|abstract|override|virtual|async|synchronized|unsafe)\s+)*"
                    r"(?!(?:return|new|throw|await|yield|else|if|for|foreach|while|switch|using|lock|try|do|var|let)\b)[\w<>\[\],.?]+(?:\s*<[^>]*>)?\s+\w+\s*(?:<[^>]*>)?\s*\([^;{=]*\)\s*(?:=>|\{|where\b|throws\b)", re.S)
MEMBER_MOD = re.compile(r"^(?:@\w+\s*)*(?:public|private|protected|internal|static)\b")
# a C++ function whose type has a scope or several words: std::vector<int> f(int n) {   long long f(int n) {   const std::string& f() {
CPP_FUNC = re.compile(r"^(?:(?:static|inline|constexpr|const|unsigned|long|short|signed)\s+)*[\w:]+(?:\s*<[^;{}()]*>)?(?:::\w+)*[\s*&]+\w+(?:::\w+)*\s*\([^;{=]*\)\s*(?:const\s*)?(?:noexcept\s*)?\{")
STATEMENT_START = re.compile(r"^(?:if|for|foreach|while|switch|try|do|using|lock)\b")


def split_marker(code):
    m = MAIN_MARKER.search(code)
    if not m:
        return None, code
    return code[:m.start()], code[m.end():]


def classify_cstyle(unit, lang):
    text = unit.strip()
    if text.startswith("#"):
        return "import"
    first = text.lstrip()
    # leading comments belong to the unit
    first = re.sub(r"^(?:\s*//[^\n]*\n|\s*/\*.*?\*/)+", "", first, flags=re.S).lstrip()
    if lang == "java" and first.startswith("import "):
        return "import"
    if lang == "csharp" and re.match(r"using\s+[\w.]+\s*;", first):
        return "import"
    if lang == "cpp" and re.match(r"using\s+", first):
        return "type"
    if lang == "java" and JAVA_TYPE.match(first):
        return "type"
    if lang == "csharp" and CS_TYPE.match(first):
        return "type"
    if lang == "cpp" and re.match(r"(?:template\b|struct\b|class\b|enum\b|union\b|namespace\b|typedef\b|using\b|inline\b|constexpr\b[^=;(]*\(|static\b[^=;(]*\()", first):
        return "type"
    if STATEMENT_START.match(first):
        return "stmt"
    if METHOD.match(first):
        return "cppfunc" if lang == "cpp" else "member"
    if lang == "cpp" and CPP_FUNC.match(first):
        return "cppfunc"
    if lang in ("java", "csharp") and MEMBER_MOD.match(first):
        return "member"
    return "stmt"


def wrap_java(code):
    if re.search(r"\bpublic\s+static\s+void\s+main\s*\(", code):
        name = (re.search(r"public\s+(?:final\s+)?class\s+(\w+)", code) or re.search(r"class\s+(\w+)", code)).group(1)
        return {"Main.java" if name == "Main" else name + ".java": code}, name
    head, body = split_marker(code)
    units = top_level_units(head if head is not None else code)
    imports, types, members, stmts = [], [], [], []
    for u in units:
        kind = classify_cstyle(u, "java")
        (imports if kind == "import" else types if kind == "type" else members if kind == "member" else stmts).append(u)
    body_text = "\n".join(stmts) + ("\n" + body if head is not None else "")
    source = "\n".join(imports) + "\nimport java.util.*;\nimport java.util.function.*;\nimport java.util.stream.*;\n" + "\n".join(types) + \
             "\npublic class Main {\n" + "\n".join(members) + "\n    public static void main(String[] args) throws Exception {\n" + body_text + "\n    }\n}\n"
    return {"Main.java": source}, "Main"


def wrap_csharp(code):
    if re.search(r"\bstatic\s+(?:void|int|async\s+Task)\s+Main\s*\(", code):
        return {"Program.cs": code}
    head, body = split_marker(code)
    units = top_level_units(head if head is not None else code)
    imports, types, members, stmts = [], [], [], []
    for u in units:
        kind = classify_cstyle(u, "csharp")
        (imports if kind == "import" else types if kind == "type" else members if kind == "member" else stmts).append(u)
    body_text = "\n".join(stmts) + ("\n" + body if head is not None else "")
    source = "\n".join(imports) + "\nusing System;\nusing System.Collections.Generic;\nusing System.Linq;\nusing System.Text;\nusing System.Threading.Tasks;\n" + \
             "\n".join(types) + "\nclass Program {\n" + "\n".join(members) + "\n    static void Main() {\n" + body_text + "\n    }\n}\n"
    return {"Program.cs": source}


def wrap_cpp(code):
    if re.search(r"\bint\s+main\s*\(", code):
        return {"main.cpp": code}
    head, body = split_marker(code)
    units = top_level_units(head if head is not None else code)
    top, stmts = [], []
    for u in units:
        kind = classify_cstyle(u, "cpp")
        (top if kind in ("import", "type", "cppfunc") else stmts).append(u)
    body_text = "\n".join(stmts) + ("\n" + body if head is not None else "")
    source = "#include <bits/stdc++.h>\n" + "\n".join(top) + "\nint main() {\n" + body_text + "\n    return 0;\n}\n"
    return {"main.cpp": source}


RUST_ITEM = re.compile(r"^(?:#\[[^\]]*\]\s*)*(?:pub(?:\([^)]*\))?\s+)?(?:fn|struct|enum|impl|trait|use|mod|const|static|type|extern|macro_rules!|unsafe\s+impl|unsafe\s+fn|async\s+fn)\b")


def wrap_rust(code):
    if re.search(r"\bfn\s+main\s*\(", code):
        return {"main.rs": code}
    head, body = split_marker(code)
    units = top_level_units(head if head is not None else code)
    items, stmts = [], []
    for u in units:
        first = re.sub(r"^(?:\s*//[^\n]*\n)+", "", u).lstrip()
        (items if RUST_ITEM.match(first) else stmts).append(u)
    body_text = "\n".join(stmts) + ("\n" + body if head is not None else "")
    source = "#![allow(unused)]\n" + "\n".join(items) + "\nfn main() {\n" + body_text + "\n}\n"
    return {"main.rs": source}


# ---------------------------------------------------------------------------------------------------------------------
# Running programs
# ---------------------------------------------------------------------------------------------------------------------
def run_cmd(cmd, cwd, timeout, stdin=None):
    try:
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, input=stdin, encoding="utf-8", errors="replace")
        return p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired:
        return 124, "", "timed out after %d seconds" % timeout
    except FileNotFoundError as e:
        return 127, "", f"tool not found: {e}"


TOOLS = {
    "python": ["python"], "javascript": ["node"], "typescript": ["tsc", "node"], "php": ["php"], "java": ["javac", "java"],
    "csharp": ["dotnet"], "cpp": ["g++"], "rust": ["rustc"], "sql": ["sqlite3"],
}


def missing_tools(langs):
    missing = []
    for lang in langs:
        for tool in TOOLS[lang]:
            if shutil.which(tool) is None and not (tool == "python" and sys.executable):
                missing.append(f"{lang}: {tool}")
    return missing


def write_files(folder, files):
    for name, text in files.items():
        with open(os.path.join(folder, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)


_DOTNET_LOCK = threading.Semaphore(2)


def execute(lang, code):
    """Compiles and runs one program (a snippet is wrapped first). Never raises."""
    folder = tempfile.mkdtemp(prefix="eden_vq_")
    try:
        if lang == "python":
            write_files(folder, {"main.py": code})
            rc, out, err = run_cmd([sys.executable, "-I", "main.py"], folder, RUN_TIMEOUT)
            return Outcome(True, rc == 0, out, err)
        if lang == "javascript":
            write_files(folder, {"main.js": code})
            rc, out, err = run_cmd(["node", "main.js"], folder, RUN_TIMEOUT)
            return Outcome(True, rc == 0, out, err)
        if lang == "php":
            write_files(folder, {"main.php": code if code.lstrip().startswith("<?php") else "<?php\n" + code})
            rc, out, err = run_cmd(["php", "-d", "display_errors=stderr", "-d", "error_reporting=E_ALL", "main.php"], folder, RUN_TIMEOUT)
            return Outcome(True, rc == 0, out, err)
        if lang == "typescript":
            write_files(folder, {"main.ts": code})
            rc, out, err = run_cmd([shutil.which("tsc"), "--target", "es2020", "--module", "commonjs", "--strict", "--lib", "es2020,dom",
                                    "--noEmitOnError", "--outDir", "out", "main.ts"], folder, COMPILE_TIMEOUT)
            if rc != 0:
                return Outcome(False, False, out, err or out, "compile")
            rc, out, err = run_cmd(["node", os.path.join("out", "main.js")], folder, RUN_TIMEOUT)
            return Outcome(True, rc == 0, out, err)
        if lang == "java":
            files, name = wrap_java(code)
            write_files(folder, files)
            rc, out, err = run_cmd(["javac", "-nowarn", "-d", "out", *files.keys()], folder, COMPILE_TIMEOUT)
            if rc != 0:
                return Outcome(False, False, out, err or out, "compile")
            rc, out, err = run_cmd(["java", "-cp", "out", name], folder, RUN_TIMEOUT)
            return Outcome(True, rc == 0, out, err)
        if lang == "csharp":
            files = wrap_csharp(code)
            write_files(folder, files)
            with _DOTNET_LOCK:
                rc, out, err = run_cmd(["dotnet", "run", "--no-launch-profile", "Program.cs"], folder, COMPILE_TIMEOUT + RUN_TIMEOUT)
            text = (out or "") + (err or "")
            if rc != 0 and re.search(r"error CS\d+", text):
                return Outcome(False, False, out, text, "compile")
            out = "\n".join(l for l in (out or "").splitlines() if not re.search(r": warning CS\d+", l))   # build warnings come on stdout
            return Outcome(True, rc == 0, out, err)
        if lang == "cpp":
            files = wrap_cpp(code)
            write_files(folder, files)
            rc, out, err = run_cmd(["g++", "-std=c++20", "-w", "-o", "main" + EXE, "main.cpp"], folder, COMPILE_TIMEOUT)
            if rc != 0:
                return Outcome(False, False, out, err or out, "compile")
            rc, out, err = run_cmd([os.path.join(folder, "main" + EXE)], folder, RUN_TIMEOUT)
            return Outcome(True, rc == 0, out, err)
        if lang == "rust":
            files = wrap_rust(code)
            write_files(folder, files)
            rc, out, err = run_cmd(["rustc", "--edition", "2021", "-A", "warnings", "-o", "main" + EXE, "main.rs"], folder, COMPILE_TIMEOUT)
            if rc != 0:
                return Outcome(False, False, out, err or out, "compile")
            rc, out, err = run_cmd([os.path.join(folder, "main" + EXE)], folder, RUN_TIMEOUT)
            return Outcome(True, rc == 0, out, err)
        if lang == "sql":
            rc, out, err = run_cmd(["sqlite3", "-batch", "-bail", ":memory:"], folder, RUN_TIMEOUT, stdin=code)
            return Outcome(rc == 0 or True, rc == 0, out, err)
        return Outcome(False, False, "", f"no runner for {lang}", "setup")
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def sql_program(code):
    """The comment header '-- players / -- id | name | score' becomes a table with rows; the rest is the query."""
    lines = code.splitlines()
    setup, rest, table, cols = [], [], None, None
    for line in lines:
        m = re.match(r"^\s*--\s*(.*)$", line)
        if not m:
            rest.append(line)
            continue
        body = m.group(1).strip()
        if not body:
            continue
        if "|" not in body:
            table, cols = body, None
            continue
        cells = [c.strip() for c in body.split("|")]
        if table and cols is None:
            cols = cells
            setup.append(f"CREATE TABLE {table} ({', '.join(cols)});")
        elif table:
            vals = []
            for c in cells:
                if c.upper() == "NULL":
                    vals.append("NULL")
                elif re.fullmatch(r"-?\d+(?:\.\d+)?", c):
                    vals.append(c)
                else:
                    vals.append("'" + c.replace("'", "''") + "'")
            setup.append(f"INSERT INTO {table} VALUES ({', '.join(vals)});")
        else:
            rest.append(line)
    return ".mode list\n.separator ' '\n.nullvalue NULL\n" + "\n".join(setup) + "\n.headers off\n" + "\n".join(rest) + "\n"


# ---------------------------------------------------------------------------------------------------------------------
# Checking one question by running its code
# ---------------------------------------------------------------------------------------------------------------------
def correct_text(q):
    return q["choices"][q["correctIndex"]]


def expects_failure(choice):
    return bool(ERRORISH.search(choice)) and not re.search(r"\bwithout\b.*error|no error", choice, re.I)


def check_program(lang, q, entry, cache):
    """Returns (status, issues). status: pass, fail, review, skip."""
    qid, issues = q["id"], []
    mode = entry["mode"]
    code = q.get("code") or ""

    def run(c):
        if lang == "sql" and entry.get("setup"):
            c = entry["setup"].rstrip() + "\n" + c   # SQL that is run first, for example a second table that the text describes (all modes)
        key = (lang, c)
        if key not in cache:
            cache[key] = execute(lang, sql_program(c) if lang == "sql" else c)
        return cache[key]

    def fail(rule, message):
        issues.append(Issue("error", lang, qid, rule, message))
        return "fail", issues

    if mode == "review":
        return "review", issues

    if mode in ("stdout", "sql"):
        expected = entry.get("expected")
        if expected is None and q.get("choices") and isinstance(q.get("correctIndex"), int):
            expected = correct_text(q)
        if expected is None:
            return fail("program", "no expected output")
        res = run(code)
        want_fail = expects_failure(expected) and "expected" not in entry
        if want_fail:
            if not res.failed and not (lang == "sql" and not res.ran_ok):
                return fail("program", f"the correct choice says an error ('{expected}') but the program printed '{norm(res.stdout)[:60]}'")
            return "pass", issues
        if res.failed:
            return fail("program", f"expected '{expected}' but the program failed at {res.stage}: {res.short()}")
        got = norm(res.stdout)
        want = "" if NOTHING.match(expected.strip()) else norm(expected)
        if got != want:
            return fail("program", f"the program prints '{got[:80]}' but the correct choice is '{expected}'")
        # no other choice may be right as well
        if "expected" not in entry and q.get("choices"):
            others = [c for i, c in enumerate(q["choices"]) if i != q["correctIndex"] and norm(c) == got]
            if others:
                return fail("ambiguous", f"another choice, '{others[0]}', is also the output")
        return "pass", issues

    if mode == "compile_fails":
        res = run(code)
        if not res.failed:
            return fail("program", "the code compiles and runs, but the question says it does not")
        if res.stage == "run" and lang in ("java", "csharp", "cpp", "rust", "typescript"):
            return fail("program", f"the code compiles; it fails only when it runs: {res.short()}")
        return "pass", issues

    if mode == "runtime_fails":
        res = run(code)
        if not res.compiled:
            return fail("program", f"the code does not compile, but the question says it compiles: {res.short()}")
        if res.ran_ok:
            return fail("program", "the code runs without a failure, but the question says it crashes")
        return "pass", issues

    if mode == "template":
        # the choices are pieces of code: put each one into the program text of the entry
        template = entry.get("template", "")
        if "{choice}" not in template:
            return fail("program", "the template has no {choice}")
        mode, entry = "substitute", {**entry, "find": "{choice}"}
        code = template

    if mode == "substitute":
        find = entry.get("find", "___")
        if find not in code:
            return fail("program", f"the text to replace ('{find}') is not in the code box")
        good = run(code.replace(find, correct_text(q)))
        if good.failed:
            return fail("program", f"with the correct choice the program fails at {good.stage}: {good.short()}")
        if "expected" in entry and norm(good.stdout) != norm(entry["expected"]):
            return fail("program", f"with the correct choice the program prints '{norm(good.stdout)[:60]}', not '{entry['expected']}'")
        for i, c in enumerate(q["choices"]):
            if i == q["correctIndex"]:
                continue
            res = run(code.replace(find, c))
            if not res.failed and norm(res.stdout) == norm(good.stdout):
                return fail("ambiguous", f"the wrong choice '{c}' gives the same result as the correct one")
        return "pass", issues

    if mode == "order":
        lines = q.get("lines") or []
        order = q.get("correctOrder") or []
        if sorted(order) != list(range(len(lines))):
            return fail("program", "correctOrder is not a permutation of the lines")
        solved = run("\n".join(lines[i] for i in order))
        if solved.failed:
            return fail("program", f"the lines in the correct order fail at {solved.stage}: {solved.short()}")
        if "expected" in entry and norm(solved.stdout) != norm(entry["expected"]):
            return fail("program", f"in the correct order the program prints '{norm(solved.stdout)[:60]}', not '{entry['expected']}'")
        shown = run("\n".join(lines))
        if not shown.failed and norm(shown.stdout) == norm(solved.stdout):
            issues.append(Issue("warning", lang, qid, "order-lines", "the lines in the order shown give the same result as the correct order"))
        return "pass", issues

    return fail("program", f"unknown mode '{mode}'")


# ---------------------------------------------------------------------------------------------------------------------
# Files
# ---------------------------------------------------------------------------------------------------------------------
# ---------------------------------------------------------------------------------------------------------------------
# Code Fixer programs (questions/<language>.json "fixerPrograms", expected output in verify/<language>.json "fixers")
# ---------------------------------------------------------------------------------------------------------------------
MAX_FIXER_LINES = 14


def fixer_lines(p, wrong=None):
    """The lines of the program with every wrong line fixed. wrong = (line, text) puts that text at the line instead of the right fix."""
    lines = list(p["lines"])
    for e in p["errors"]:
        lines[e["line"] - 1] = e["fixChoices"][e["correctFixIndex"]]
    if wrong:
        lines[wrong[0] - 1] = wrong[1]
    return lines


def check_fixer_rules(lang, p, kind="fixer"):
    """The rules of one repair program (no program is run)."""
    issues = []
    title = p.get("title") or ""

    def err(rule, message, level="error"):
        issues.append(Issue(level, lang, kind + " " + title, rule, message))

    lines, errors = p.get("lines") or [], p.get("errors") or []
    if not title.strip():
        err(kind + "-title", "the title is empty")
    if kind == "scorpion":
        if len(lines) < 3 or len(errors) < 3:
            err("scorpion-errors", "the program needs at least three wrong lines")
        if not isinstance(p.get("passcode"), str) or not p["passcode"].strip():
            err("scorpion-passcode", "the passcode must be nonempty text")
        if "difficulty" in p:
            err("scorpion-difficulty", "a Scorpion program has no difficulty")
    else:
        if not 3 <= len(lines) <= MAX_FIXER_LINES:
            err(kind + "-size", f"the program has {len(lines)} lines; it needs 3 to {MAX_FIXER_LINES}")
        if not 1 <= len(errors) <= 3:
            err(kind + "-errors", f"the program has {len(errors)} wrong lines; it needs 1 to 3")
        if p.get("difficulty") not in ("Beginner", "Amateur", "Professional", "Legend"):
            err(kind + "-difficulty", "the difficulty must be Beginner, Amateur, Professional or Legend")
    if not (p.get("description") or "").strip():
        err(kind + "-text", "the description is empty")
    if any(len(l) > 70 for l in lines):
        err(kind + "-width", "a line is longer than 70 characters and may not fit the screen", "warning")
    seen = set()
    for e in errors:
        n = e.get("line", 0)
        choices = e.get("fixChoices") or []
        if not 1 <= n <= len(lines):
            err(kind + "-line", f"an error points to line {n}, which is not in the program")
            continue
        if n in seen:
            err(kind + "-line", f"line {n} has two errors")
        seen.add(n)
        if len(choices) != 4 or len(set(choices)) != 4:
            err(kind + "-choices", f"line {n} needs four different fix choices")
        if not isinstance(e.get("correctFixIndex"), int) or not 0 <= e["correctFixIndex"] < len(choices):
            err(kind + "-choices", f"line {n}: correctFixIndex does not point to a fix")
            continue
        if lines[n - 1] in choices:
            err(kind + "-choices", f"line {n}: a fix choice is the wrong line itself")
        if any("\n" in c or "\r" in c or not c.strip() for c in choices):
            err(kind + "-choices", f"line {n}: a fix must be one line")
        if not (e.get("hint") or "").strip() or not (e.get("explanation") or "").strip():
            err(kind + "-text", f"line {n} needs a hint and an explanation")
        for field in (e.get("explanation") or "", e.get("hint") or "", p.get("description") or ""):
            m = CONTRACTION.search(field)
            if m:
                err("formal-english", f"line {n}: the text has a contraction ('{m.group(0)}')", "warning")
                break
        if any(BANNED_CHOICE.search(c) for c in choices):
            err(kind + "-choices", f"line {n}: a fix choice says 'all/none of the above'")
    return issues


def check_fixer(lang, p, entry, cache, kind="fixer"):
    """Runs one repair program: the repaired program must print the expected output; the broken program, and every program with one
    wrong line left or one wrong fix, must fail or print something else. Returns (status, issues)."""
    issues = []
    title = p["title"]

    def fail(rule, message):
        issues.append(Issue("error", lang, kind + " " + title, rule, message))

    def run(lines):
        c = "\n".join(lines)
        if lang == "sql" and entry.get("setup"):
            c = entry["setup"].rstrip() + "\n" + c
        key = (lang, c)
        if key not in cache:
            cache[key] = execute(lang, sql_program(c) if lang == "sql" else c)
        return cache[key]

    expected = entry.get("expected")
    if expected is None:
        fail(kind + "-program", "the verify file has no expected output for this program")
        return "fail", issues
    if kind == "scorpion" and (not expected or p.get("passcode") != expected):
        fail("scorpion-passcode", "the passcode does not match the expected output")
        return "fail", issues
    want = norm(expected) if kind == "scorpion" or not NOTHING.match(expected.strip()) else ""

    def differs(res):
        return res.failed or norm(res.stdout) != want

    good = run(fixer_lines(p))
    if good.failed:
        fail(kind + "-program", f"the repaired program fails at {good.stage}: {good.short()}")
        return "fail", issues
    if norm(good.stdout) != want:
        fail(kind + "-program", f"the repaired program prints '{norm(good.stdout)[:60]}', not '{expected}'")
        return "fail", issues
    if not differs(run(p["lines"])):
        fail(kind + "-program", "the broken program already prints the expected output")
    for e in p["errors"]:
        n = e["line"]
        if not differs(run(fixer_lines(p, (n, p["lines"][n - 1])))):
            fail(kind + "-program", f"line {n} is not really wrong: the program is right with that line as it is")
        for i, c in enumerate(e["fixChoices"]):
            if i != e["correctFixIndex"] and not differs(run(fixer_lines(p, (n, c)))):
                fail("ambiguous", f"line {n}: the wrong fix '{c}' also gives the right output")
    return ("fail" if issues else "pass"), issues


def load_fixers(lang, kind="fixer"):
    """(the Code Fixer programs of the question file, their entries in the verify file)"""
    path = os.path.join(CONTENT, "questions", lang + ".json")
    programs = []
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            programs = json.load(f).get(kind + "Programs", [])
    vpath = os.path.join(CONTENT, "verify", lang + ".json")
    entries = {}
    if os.path.exists(vpath):
        with open(vpath, encoding="utf-8") as f:
            entries = json.load(f).get(kind + "s", {})
    return programs, entries


def load_questions(lang):
    path = os.path.join(CONTENT, "questions", lang + ".json")
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        return json.load(f)["questions"]


def load_entries(lang):
    path = os.path.join(CONTENT, "verify", lang + ".json")
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f).get("checks", {})


def load_blueprint():
    path = os.path.join(CONTENT, "plan", "blueprint.json")
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def verify_language(lang, questions, entries, run_programs, jobs, blueprint, fixers=(), fixer_entries=None, scorpions=(), scorpion_entries=None):
    issues, stats = [], Counter()
    groups = [("fixer", fixers, fixer_entries or {}), ("scorpion", scorpions, scorpion_entries or {})]
    for q in questions:
        issues += check_rules(lang, q, blueprint)
    issues += check_file_rules(lang, questions)
    stats["questions"] = len(questions)
    for kind, programs, checks in groups:
        stats[kind + "s"] = len(programs)
        titles = Counter(p.get("title", "") for p in programs)
        for p in programs:
            issues += check_fixer_rules(lang, p, kind)
            if kind == "scorpion" and p.get("passcode") != checks.get(p.get("title"), {}).get("expected"):
                issues.append(Issue("error", lang, kind + " " + p.get("title", "?"), "scorpion-passcode",
                                    "the passcode must match the expected output in the verify file"))
        for t, count in titles.items():
            if count > 1:
                issues.append(Issue("error", lang, kind + " " + t, kind + "-title", "this title is used twice"))
        for t in checks.keys() - titles.keys():
            issues.append(Issue("warning", lang, kind + " " + t, "verify-entry", "there is no program for this entry"))
    if not run_programs:
        return issues, stats
    cache = {}
    todo = []
    for q in questions:
        entry = entries.get(str(q["id"])) or infer_mode(lang, q)
        if entry["mode"] == "review":
            stats["review" if entry.get("auto") else "reviewed"] += 1
            continue
        todo.append((q, entry))
    with cf.ThreadPoolExecutor(max_workers=jobs) as pool:
        repairs = {pool.submit(check_fixer, lang, p, checks.get(p.get("title"), {}), cache, kind): (kind, p)
                   for kind, programs, checks in groups for p in programs}
        for fut in cf.as_completed(repairs):
            kind, p = repairs[fut]
            try:
                status, found = fut.result()
            except Exception as e:
                status, found = "fail", [Issue("error", lang, kind + " " + p.get("title", "?"), "checker", f"the checker failed: {e!r}")]
            stats[kind + "s-" + status] += 1
            issues += found
        futures = {pool.submit(check_program, lang, q, entry, cache): (q, entry) for q, entry in todo}
        for fut in cf.as_completed(futures):
            q, entry = futures[fut]
            try:
                status, found = fut.result()
            except Exception as e:  # a fault of the checker must not hide the other results
                status, found = "fail", [Issue("error", lang, q["id"], "checker", f"the checker failed: {e!r}")]
            stats[status + ("-auto" if entry.get("auto") else "")] += 1
            if status == "pass" and (entry["mode"] in ("compile_fails", "runtime_fails") or (entry["mode"] in ("stdout", "sql") and "expected" in entry)):
                stats["behaviour"] += 1   # the code behaves as the question says, but the answer choice itself is not compared with a result
            issues += found
    unknown = [k for k in entries if not any(str(q["id"]) == k for q in questions)]
    for k in unknown:
        issues.append(Issue("warning", lang, int(k) if k.isdigit() else None, "verify-entry", "the verify file has an entry for a question that does not exist"))
    return issues, stats


def write_report(path, results, cross, started_static):
    lines = ["# Question check report", "",
             "Made by `Content/tools/verify_questions.py`. Do not edit by hand." + (" Rules only: no program was run." if started_static else ""), "",
             "| Language | Questions | Programs run and passed | Programs that failed | Marked review (a person reads them) | Code Fixer programs (run and passed) | Scorpion programs (run and passed) | Errors | Warnings |",
             "|---|---|---|---|---|---|---|---|---|"]
    for lang, (issues, stats) in results.items():
        passed = stats["pass"] + stats["pass-auto"]
        failed = stats["fail"] + stats["fail-auto"]
        review = stats["review"] + stats["reviewed"]
        lines.append(f"| {lang} | {stats['questions']} | {passed} | {failed} | {review} | {stats['fixers-pass']} of {stats['fixers']} | {stats['scorpions-pass']} of {stats['scorpions']} | {sum(i.level == 'error' for i in issues)} | {sum(i.level == 'warning' for i in issues)} |")
    lines.append("")
    lines.append("Programs that passed are of two kinds. For most of them the answer choice itself is compared with the result of the program. "
                 "For a question that asks why a program fails, or that gives an explicit expected output (for example 'how many times does this print Go?'), "
                 "only the behaviour of the code is checked, not the choice. Those are: " +
                 ", ".join(f"{lang} {stats['behaviour']}" for lang, (_, stats) in results.items()) + ".")
    lines.append("")
    for lang, (issues, _) in results.items():
        errs = [i for i in issues if i.level == "error"]
        if errs:
            lines += [f"## Errors in {lang}", ""] + [f"- #{i.qid} `{i.rule}`: {i.message}" for i in sorted(errs, key=lambda x: (str(x.qid), x.rule))] + [""]
    warn_by_rule = defaultdict(list)
    for lang, (issues, _) in results.items():
        for i in issues:
            if i.level == "warning":
                warn_by_rule[i.rule].append(i)
    if warn_by_rule or cross:
        lines += ["## Warnings by rule", ""]
        for rule, items in sorted(warn_by_rule.items()):
            lines.append(f"- `{rule}`: {len(items)}" + (" (" + ", ".join(sorted({i.lang for i in items})) + ")"))
        if cross:
            lines.append(f"- `duplicate-language`: {len(cross)}")
        lines.append("")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Checks the question files of version 2.")
    ap.add_argument("--lang", nargs="*", default=LANGUAGES, choices=LANGUAGES)
    ap.add_argument("--static", action="store_true", help="rules only, run no program")
    ap.add_argument("--strict", action="store_true", help="a warning also gives a failing exit code")
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--report", default=os.path.join(CONTENT, "verify", "verify_report.md"))
    ap.add_argument("--no-report", action="store_true")
    ap.add_argument("--quiet", action="store_true", help="print only the summary")
    args = ap.parse_args(argv)

    if not args.static:
        missing = missing_tools(args.lang)
        if missing:
            print("These tools are missing: " + ", ".join(missing) + "\nInstall them or use --static.", file=sys.stderr)
            return 2
    blueprint = load_blueprint()
    results, files = {}, {}
    for lang in args.lang:
        questions = load_questions(lang)
        if questions is None:
            print(f"{lang}: no question file", file=sys.stderr)
            continue
        files[lang] = questions
        results[lang] = verify_language(lang, questions, load_entries(lang), not args.static, args.jobs, blueprint, *load_fixers(lang), *load_fixers(lang, 'scorpion'))
        issues, stats = results[lang]
        e = sum(i.level == "error" for i in issues)
        w = sum(i.level == "warning" for i in issues)
        print(f"{lang:11} {stats['questions']:4} questions  pass {stats['pass'] + stats['pass-auto']:3} (behaviour only {stats['behaviour']:3})  fail {stats['fail'] + stats['fail-auto']:3}  "
              f"review {stats['review'] + stats['reviewed']:3}  errors {e:3}  warnings {w:3}" +
              (f"  fixers {stats['fixers-pass']}/{stats['fixers']}" if stats["fixers"] else "") +
              (f"  scorpions {stats['scorpions-pass']}/{stats['scorpions']}" if stats["scorpions"] else ""))
    cross = check_cross_language(files) if len(files) > 1 else []
    if not args.quiet:
        for lang, (issues, _) in results.items():
            for i in sorted(issues, key=lambda x: (x.level != "error", str(x.qid))):
                if i.level == "error":
                    print(i)
    if not args.no_report:
        os.makedirs(os.path.dirname(args.report), exist_ok=True)
        write_report(args.report, results, cross, args.static)
    errors = sum(i.level == "error" for iss, _ in results.values() for i in iss)
    warnings = sum(i.level == "warning" for iss, _ in results.values() for i in iss) + len(cross)
    print(f"Total: {errors} errors, {warnings} warnings")
    return 1 if errors or (args.strict and warnings) else 0


if __name__ == "__main__":
    sys.exit(main())
