#!/usr/bin/env python3
"""python build.py <language>   (run from this folder or anywhere)
Puts the old questions into their slots, adds the new questions of authoring/<language>/*.py and writes the question file and the
verify file of the language. It can be run again: the new questions are replaced, never added twice."""
import importlib.util
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(CONTENT, "plan"))
sys.path.insert(0, os.path.join(CONTENT, "tools"))
import authoring  # noqa: E402
from authoring import ITEMS, FIXERS, SCORPIONS, DIFFICULTY_NAME, type_name  # noqa: E402
import assign_old  # noqa: E402
from resort_questions import read, write, ORDER_DEPENDENT  # noqa: E402


def load_items(language):
    folder = os.path.join(HERE, language)
    for name in sorted(os.listdir(folder)):
        if name.endswith(".py") and not name.startswith("_"):
            spec = importlib.util.spec_from_file_location(f"authoring_{language}_{name[:-3]}", os.path.join(folder, name))
            spec.loader.exec_module(importlib.util.module_from_spec(spec))


def new_id(slot):
    return 100 + int(slot[1]) * 100 + int(slot[3:])


def build_programs(language, source, *, scorpion=False):
    """Distribute correct fixes across A to D independently for each program kind."""
    programs, checks = [], {}
    counts = [0, 0, 0, 0]
    for f in source:
        if f["title"] in checks:
            raise ValueError(f"Duplicate program title: {f['title']}")
        lines = list(f["correct"])
        errors = []
        for e in sorted(f["errors"], key=lambda e: e["line"]):
            right = f["correct"][e["line"] - 1]
            lines[e["line"] - 1] = e["broken"]
            choices = [right] + e["wrong"]
            least = min(counts)
            target = random.Random(f"{language}:{f['title']}:{e['line']}").choice([i for i in range(4) if counts[i] == least])
            choices[0], choices[target] = choices[target], choices[0]
            counts[target] += 1
            errors.append({"line": e["line"], "fixChoices": choices, "correctFixIndex": target, "explanation": e["why"], "hint": e["hint"]})
        many = len(errors) > 1
        about = f["about"].strip()
        description = f"{about} Find the wrong line{'s' if many else ''} and choose the right fix{'es' if many else ''}."
        extra = {"passcode": f["out"]} if scorpion else {"difficulty": DIFFICULTY_NAME[f["d"]]}
        programs.append({"title": f["title"], "description": description, **extra, "lines": lines, "errors": errors})
        checks[f["title"]] = {"expected": f["out"], **({"setup": f["setup"]} if f["setup"] else {})}
    return programs, checks


def main(language):
    profile = "sql" if language == "sql" else "general"
    spine = {s["id"]: s for s in json.load(open(os.path.join(CONTENT, "plan", "spine.json"), encoding="utf-8"))[profile]}
    path = os.path.join(CONTENT, "questions", language + ".json")
    data = read(path)
    # the questions written by this tool earlier are removed first (their ids are 100 and up; the old questions have 1 to 55)
    old = [q for q in data["questions"] if q["id"] < 100]
    plan = assign_old.assign(language, profile)
    by_id = {q["id"]: q for q in old}
    for slot, info in plan["taken"].items():
        q = by_id[info["question"]]
        if info.get("retype"):
            q["type"] = type_name(info["retype"])
        if info.get("moveTo"):
            q["region"], q["topic"] = info["moveTo"]
    load_items(language)
    problems = []
    for slot in ITEMS:
        if slot not in spine:
            problems.append(f"{slot} is not a slot of the spine")
        elif slot in plan["taken"] and not ITEMS[slot].get("allow_taken"):
            problems.append(f"{slot} is already filled by the old question #{plan['taken'][slot]['question']}")
    missing = [s for s in plan["remaining"] if s not in ITEMS]
    if problems:
        sys.exit("\n".join(problems))

    # new questions
    counts = [0, 0, 0, 0]
    for q in old:
        if q.get("type") != "OrderLines" and q.get("choices"):
            counts[q["correctIndex"]] += 1
    new_questions, verify = [], {}
    for slot in sorted(ITEMS, key=lambda s: (int(s[1]), int(s[3:]))):
        it, sp = ITEMS[slot], spine[slot]
        d = it["d"] or sp["difficulty"]
        base = {"id": new_id(slot), "region": sp["region"], "topic": sp["topic"], "difficulty": DIFFICULTY_NAME[d], "type": type_name(sp["type"]),
                "text": it["text"]}
        entry = None
        if it["kind"] == "order":
            rng = random.Random(f"{language}:{slot}")
            n = len(it["lines"])
            perm = list(range(n))
            while perm == list(range(n)):
                rng.shuffle(perm)
            # shown[k] is the line that is shown at place k; correctOrder[j] is the place of the j-th line of the solution
            shown = [it["lines"][i] for i in perm]
            order = [shown.index(l) if shown.count(l) == 1 else None for l in it["lines"]]
            if None in order:
                raise ValueError(f"{slot}: two lines are the same")
            q = {**base, "code": "", "lines": shown, "correctOrder": order, "hint": it["hint"], "explanation": it["why"]}
            entry = it.get("verify") or {"mode": "order", "expected": it["out"]}
        else:
            choices = [it["right"]] + it["wrong"]
            correct = 0
            fixed = any(ORDER_DEPENDENT.search(c) for c in choices) or ORDER_DEPENDENT.search(it["text"])
            if not fixed and len(choices) == 4:
                least = min(counts)
                target = random.Random(f"{language}:{slot}").choice([i for i in range(4) if counts[i] == least])
                choices[0], choices[target] = choices[target], choices[0]
                correct = target
            counts[correct] += 1
            q = {**base, "code": it["code"], "choices": choices, "correctIndex": correct, "hint": it["hint"], "explanation": it["why"]}
            if sp.get("tags"):
                q["tags"] = list(sp["tags"])
            if it["verify"]:
                entry = it["verify"]
            elif sp["type"] == "predict_output":
                entry = {"mode": "stdout"}
            elif sp["type"] == "fill_blank":
                if it["out"] is None:
                    raise ValueError(f"{slot}: a fill-in-the-blank question needs out=")
                entry = {"mode": "substitute", "find": "___", "expected": it["out"]}
            elif sp["type"] == "find_error" and it["find"]:
                entry = {"mode": "substitute", "find": it["find"], "expected": it["out"]} if it["out"] is not None else {"mode": "substitute", "find": it["find"]}
        if entry:
            verify[str(q["id"])] = entry
        new_questions.append(q)

    data["questions"] = sorted(old + new_questions, key=lambda q: q["id"])
    fixer_programs, fixer_checks = build_programs(language, FIXERS)
    scorpions, scorpion_checks = build_programs(language, SCORPIONS, scorpion=True)
    if scorpions:
        data["scorpionPrograms"] = scorpions
    else:
        data.pop("scorpionPrograms", None)
    if fixer_programs:
        data["fixerPrograms"] = fixer_programs
    else:
        data.pop("fixerPrograms", None)
    write(path, data)
    vpath = os.path.join(CONTENT, "verify", language + ".json")
    previous = json.load(open(vpath, encoding="utf-8"))["checks"] if os.path.exists(vpath) else {}
    previous = {k: v for k, v in previous.items() if int(k) < 100}
    previous.update(verify)
    os.makedirs(os.path.dirname(vpath), exist_ok=True)
    with open(vpath, "w", encoding="utf-8", newline="\n") as f:
        out = {"language": language, "checks": dict(sorted(previous.items(), key=lambda kv: int(kv[0])))}
        if fixer_checks:
            out["fixers"] = fixer_checks
        if scorpion_checks:
            out["scorpions"] = scorpion_checks
        json.dump(out, f, indent=2, ensure_ascii=False)
        f.write("\n")
    if fixer_programs:
        print(f"{language}: {len(fixer_programs)} Code Fixer programs written")
    if scorpions:
        print(f"{language}: {len(scorpions)} Scorpion programs written")
    print(f"{language}: {len(old)} old questions placed in {len(plan['taken'])} slots ({len(plan['extra'])} extra), {len(new_questions)} new questions written, "
          f"{len(missing)} slots still to write")
    if missing:
        print("still missing:", ", ".join(missing[:40]) + (" ..." if len(missing) > 40 else ""))


if __name__ == "__main__":
    main(sys.argv[1])
