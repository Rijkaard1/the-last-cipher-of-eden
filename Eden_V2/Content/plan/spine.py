#!/usr/bin/env python3
"""The spine of the question bank (step Q5 of the question plan).

The spine is a list of concept slots, one for each question of one language: 250 slots for the general languages
(`spine_general.txt`, used for Python, Java, C#, JavaScript, TypeScript, PHP, C++ and, with the notes, Rust) and 250 for SQL
(`spine_sql.txt`). A slot says WHICH idea a question tests (topic, type, difficulty and the concept); each language then writes
its own question for the slot in its own syntax, so every language has the same ideas at the same difficulty.

    python spine.py skeleton     # makes the two files with a TODO in every concept (refuses to overwrite)
    python spine.py check        # checks both files against blueprint.json and spine_matrix.json; writes spine.json
    python spine.py status       # how many concepts are written
    python spine.py fill python  # how many slots of the spine a language file fills (step Q6)

Line format of the files:  R4-07 | classes | predict_output | 3 | the concept, in one or two sentences
(region and number, topic, type, difficulty 1 to 4, concept). Lines that start with # and empty lines are ignored.
A Rust note may follow the concept after the marker  [rust: ...]  and a mark for the Typo Moth after  [close_choices]
(at least 10 slots of region 1 must carry it: the four answers of the question differ by one letter or symbol).
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TYPE_RANK = {"quick": 0, "multiple_choice": 1, "fill_blank": 2, "correct_module": 3, "correct_loop": 3, "correct_data_structure": 3,
             "predict_output": 4, "find_error": 5, "order_lines": 6}
PROFILES = {"general": "spine_general.txt", "sql": "spine_sql.txt"}
LINE = re.compile(r"^(R[0-6])-(\d{2})\s*\|\s*([a-z_]+)\s*\|\s*([a-z_]+)\s*\|\s*([1-4])\s*\|\s*(.+?)\s*$")


def load(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return json.load(f)


def make_slots(profile, blueprint, matrix):
    """The slots of one profile: (region, number, topic, type, difficulty)."""
    slots = []
    for r in range(7):
        mat = matrix[profile][str(r)]
        topics = list(mat)
        cells = [(topic, typ) for topic in topics for typ, n in mat[topic].items() for _ in range(n)]
        # difficulty: the simple types get the low numbers, the hard types the high numbers
        order = sorted(range(len(cells)), key=lambda i: (TYPE_RANK[cells[i][1]], topics.index(cells[i][0]), i))
        diff = {}
        counts = blueprint["regions"][str(r)]["difficulty"]
        pos = 0
        for level in sorted(counts, key=int):
            for _ in range(counts[level]):
                diff[order[pos]] = int(level)
                pos += 1
        # the list is written topic by topic, the simple types of a topic first
        listing = sorted(range(len(cells)), key=lambda i: (topics.index(cells[i][0]), TYPE_RANK[cells[i][1]], i))
        for n, i in enumerate(listing, 1):
            slots.append((r, n, cells[i][0], cells[i][1], diff[i]))
    return slots


def skeleton():
    bp, mx = load("blueprint.json"), load("spine_matrix.json")
    for profile, fname in PROFILES.items():
        path = os.path.join(HERE, fname)
        if os.path.exists(path):
            print(f"{fname} exists; not overwritten")
            continue
        lines = [f"# Spine of the question bank, profile '{profile}' (step Q5). One line for each question of one language.",
                 "# Format: R<region>-<number> | topic | type | difficulty | concept.   Run: python spine.py check", ""]
        last = None
        for r, n, topic, typ, d in make_slots(profile, bp, mx):
            if r != last:
                lines += ["", f"# ---- Region {r}: {bp['regions'][str(r)]['name']} ----"]
                last = r
            lines.append(f"R{r}-{n:02d} | {topic} | {typ} | {d} | TODO")
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines).strip("\n") + "\n")
        print(f"{fname} written")


def read_spine(profile):
    path = os.path.join(HERE, PROFILES[profile])
    rows, errors = [], []
    with open(path, encoding="utf-8") as f:
        for no, line in enumerate(f, 1):
            line = line.rstrip("\n")
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            m = LINE.match(line)
            if not m:
                errors.append(f"{PROFILES[profile]} line {no}: not in the format 'R4-07 | topic | type | 3 | concept'")
                continue
            concept = m.group(6)
            tags = ["close_choices"] if "[close_choices]" in concept else []
            rust = re.search(r"\[rust:\s*([^\]]+)\]", concept)
            concept = re.sub(r"\s*\[(?:close_choices|rust:[^\]]*)\]", "", concept).strip()
            rows.append({"id": f"R{m.group(1)[1]}-{m.group(2)}", "region": int(m.group(1)[1]), "topic": m.group(3), "type": m.group(4),
                         "difficulty": int(m.group(5)), "concept": concept, "tags": tags, "rust": rust.group(1).strip() if rust else "", "line": no})
    return rows, errors


def check(write=True):
    bp, mx = load("blueprint.json"), load("spine_matrix.json")
    problems, spine = [], {}
    for profile in PROFILES:
        rows, errors = read_spine(profile)
        problems += errors
        spine[profile] = rows
        ids = [r["id"] for r in rows]
        for dup in {i for i in ids if ids.count(i) > 1}:
            problems.append(f"{profile}: the id {dup} is used twice")
        want = {(r, n, t, ty, d) for r, n, t, ty, d in make_slots(profile, bp, mx)}
        have = {(r["region"], int(r["id"][3:]), r["topic"], r["type"], r["difficulty"]) for r in rows}
        for slot in sorted(want - have):
            problems.append(f"{profile}: the slot R{slot[0]}-{slot[1]:02d} ({slot[2]}, {slot[3]}, difficulty {slot[4]}) is missing or different")
        for slot in sorted(have - want):
            problems.append(f"{profile}: R{slot[0]}-{slot[1]:02d} ({slot[2]}, {slot[3]}, difficulty {slot[4]}) is not a slot of the blueprint")
        for r in rows:
            if r["concept"] == "TODO":
                continue
            if len(r["concept"]) < 25:
                problems.append(f"{profile} {r['id']}: the concept is too short to be useful")
            if re.search(r"\b(?:\w+n't|it's|let's)\b", r["concept"], re.I):
                problems.append(f"{profile} {r['id']}: use formal English in the concept (no contraction)")
        texts = {}
        for r in rows:
            key = re.sub(r"[^a-z0-9 ]", "", r["concept"].lower())
            if r["concept"] != "TODO" and key in texts:
                problems.append(f"{profile}: {r['id']} has the same concept as {texts[key]}")
            texts.setdefault(key, r["id"])
        # the Typo Moth (region 1) needs at least 10 questions whose answers differ by one letter or symbol
        tagged = [r for r in rows if r["tags"]]
        if sum(1 for r in tagged if r["region"] == 1) < 10:
            problems.append(f"{profile}: region 1 needs at least 10 slots marked [close_choices] for the Typo Moth (it has {sum(1 for r in tagged if r['region'] == 1)})")
        for r in tagged:
            if r["type"] == "order_lines":
                problems.append(f"{profile} {r['id']}: [close_choices] does not fit order_lines")
        # marginals against the blueprint
        for r in range(7):
            plan = bp["regions"][str(r)]
            mine = [x for x in rows if x["region"] == r]
            tkey = "sqlTopics" if profile == "sql" else "topics"
            for name, field in (("topics", "topic"), ("types", "type"), ("difficulty", "difficulty")):
                got = {}
                for x in mine:
                    got[str(x[field])] = got.get(str(x[field]), 0) + 1
                exp = plan[tkey if name == "topics" else name]
                if got != {str(k): v for k, v in exp.items()}:
                    problems.append(f"{profile} region {r}: {name} are {got}, the blueprint wants {exp}")
    if write and not problems:
        with open(os.path.join(HERE, "spine.json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump({"note": "Made by spine.py check from spine_general.txt and spine_sql.txt. Do not edit by hand.",
                       **{p: [{k: v for k, v in r.items() if k != "line"} for r in rows] for p, rows in spine.items()}}, f, indent=1, ensure_ascii=False)
            f.write("\n")
    return problems, spine


FILE_TYPE_TO_SLOT = {"QuickQuestion": "quick", "MultipleChoice": "multiple_choice", "FindError": "find_error", "CorrectModule": "correct_module",
                     "CorrectLoop": "correct_loop", "CorrectDataStructure": "correct_data_structure", "OrderLines": "order_lines",
                     "FillBlank": "fill_blank", "PredictOutput": "predict_output"}


def fill(language):
    """Compares a question file with the spine: for every region, topic and type, how many slots are filled."""
    profile = "sql" if language == "sql" else "general"
    spine = json.load(open(os.path.join(HERE, "spine.json"), encoding="utf-8"))[profile]
    questions = json.load(open(os.path.join(HERE, "..", "questions", language + ".json"), encoding="utf-8"))["questions"]
    want = {}
    for r in spine:
        want[(r["region"], r["topic"], r["type"])] = want.get((r["region"], r["topic"], r["type"]), 0) + 1
    have = {}
    for q in questions:
        k = (q["region"], q["topic"], FILE_TYPE_TO_SLOT[q["type"]])
        have[k] = have.get(k, 0) + 1
    short = {k: want[k] - have.get(k, 0) for k in want if have.get(k, 0) < want[k]}
    extra = {k: have[k] - want.get(k, 0) for k in have if have[k] > want.get(k, 0)}
    print(f"{language}: {len(questions)} questions for {len(spine)} slots; slots without a question: {sum(short.values())}; questions beyond the slots: {sum(extra.values())}")
    for k, n in sorted(short.items()):
        print(f"   missing {n} x region {k[0]} {k[1]} {k[2]}")
    for k, n in sorted(extra.items()):
        print(f"   extra   {n} x region {k[0]} {k[1]} {k[2]}")
    return not short


def status():
    problems, spine = check(write=False)
    for profile, rows in spine.items():
        done = sum(1 for r in rows if r["concept"] != "TODO")
        print(f"{profile}: {done} of {len(rows)} concepts written")
        for r in range(7):
            mine = [x for x in rows if x["region"] == r]
            print(f"   region {r}: {sum(1 for x in mine if x['concept'] != 'TODO')} of {len(mine)}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    if cmd == "skeleton":
        skeleton()
    elif cmd == "status":
        status()
    elif cmd == "fill":
        sys.exit(0 if fill(sys.argv[2]) else 1)
    elif cmd == "check":
        problems, _ = check()
        todo = sum(1 for rows in _.values() for r in rows if r["concept"] == "TODO")
        for p in problems[:60]:
            print("PROBLEM", p)
        print(f"{len(problems)} problems" + (f", {todo} concepts still TODO" if todo else ""))
        sys.exit(1 if problems else 0)
    else:
        sys.exit("usage: spine.py skeleton | check | status | fill <language>")
