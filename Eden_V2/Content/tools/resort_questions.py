#!/usr/bin/env python3
"""Step Q4 of the question plan: puts the questions of the files into the region and topic slots of the blueprint and balances
the place of the correct answer.

    python resort_questions.py --dry-run     # shows what would change, writes nothing
    python resort_questions.py               # rewrites ../questions/*.json and ../plan/resort_log.json

Rules (Design/Eden_V2_Question_Plan.md, sections 3 and 7):
  * The topic of a question stays. Its REGION is chosen from the blueprint: the easiest questions of a topic go to the earliest
    region that plans the topic, until that slot is full (the capacity is the number in the blueprint); the next ones go to the
    next region. A question that does not fit any free slot is put in the region of the topic that fits its difficulty (a slot
    may hold a few more questions than planned; a draw takes 24 of 40 anyway).
  * The ids never change (they are the source_id in the database).
  * The place of the correct answer is balanced over the file (A to D equally often). A question is moved only when its choices
    can be put in any order: not when a choice says 'above', 'both', 'none of', 'the first' and so on.
The script is deterministic and can be run again: a second run changes nothing.
"""
import argparse
import json
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.normpath(os.path.join(HERE, ".."))
LANGUAGES = ["python", "java", "csharp", "javascript", "typescript", "php", "cpp", "rust", "sql"]
DIFFICULTY = {"Beginner": 1, "Amateur": 2, "Professional": 3, "Legend": 4}
ORDER_DEPENDENT = re.compile(r"\b(above|below|both|neither|none of|all of|the first|the second|the third|the last|previous|option|choice [a-d])\b", re.I)


def read(path):
    with open(path, encoding="utf-8", newline="") as f:
        return json.loads(f.read())


def write(path, data):
    # the files of version 2 use CRLF inside and one LF at the very end; the same text as the C# writer gives
    text = json.dumps(data, indent=2, ensure_ascii=False).replace("\n", "\r\n") + "\n"
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


def difficulty_of(q):
    d = q.get("difficulty")
    return d if isinstance(d, int) else DIFFICULTY.get(d, 1)


def slots_for(blueprint, lang):
    """topic -> [[region, capacity], ...] in the order of the regions"""
    slots = {}
    for r in range(7):
        plan = blueprint["regions"][str(r)]
        for topic, cap in (plan["sqlTopics"] if lang == "sql" else plan["topics"]).items():
            slots.setdefault(topic, []).append([r, cap])
    return slots


def resort(lang, questions, blueprint):
    slots = slots_for(blueprint, lang)
    by_topic = {}
    for q in questions:
        by_topic.setdefault(q["topic"], []).append(q)
    moved = {}
    unplanned = []
    for topic, qs in by_topic.items():
        qs.sort(key=lambda q: (difficulty_of(q), q["id"]))
        if topic not in slots:
            unplanned += [q["id"] for q in qs]
            continue
        free = [[r, cap] for r, cap in slots[topic]]
        overflow = []
        for q in qs:
            spot = next((s for s in free if s[1] > 0), None)
            if spot is None:
                overflow.append(q)
                continue
            spot[1] -= 1
            moved[q["id"]] = spot[0]
        regions = [r for r, _ in slots[topic]]
        for k, q in enumerate(overflow):
            moved[q["id"]] = regions[min(len(regions) - 1, round(k * (len(regions) - 1) / max(1, len(overflow) - 1)))] if len(regions) > 1 else regions[0]
    changes = {}
    for q in questions:
        new = moved.get(q["id"], q["region"])
        if new != q["region"]:
            changes[q["id"]] = {"oldRegion": q["region"], "newRegion": new}
            q["region"] = new
    return changes, unplanned


def balance_positions(lang, questions):
    """Moves the correct answer (by a swap with the choice that is there) so that A to D are used equally often."""
    counts = [0, 0, 0, 0]
    moves = {}
    for q in sorted(questions, key=lambda x: x["id"]):
        choices = q.get("choices")
        if q.get("type") == "OrderLines" or not choices or len(choices) != 4:
            continue
        fixed = any(ORDER_DEPENDENT.search(c) for c in choices) or ORDER_DEPENDENT.search(q.get("text", ""))
        if fixed:
            counts[q["correctIndex"]] += 1
            continue
        rng = random.Random(f"{lang}:{q['id']}")
        least = min(counts)
        target = rng.choice([i for i in range(4) if counts[i] == least])
        cur = q["correctIndex"]
        if cur != target:
            choices[cur], choices[target] = choices[target], choices[cur]
            q["correctIndex"] = target
            moves[q["id"]] = {"oldIndex": cur, "newIndex": target}
        counts[target] += 1
    return moves, counts


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)
    blueprint = read(os.path.join(CONTENT, "plan", "blueprint.json"))
    log, total_region, total_moves = {}, 0, 0
    for lang in LANGUAGES:
        path = os.path.join(CONTENT, "questions", lang + ".json")
        data = read(path)
        questions = data["questions"]
        changes, unplanned = resort(lang, questions, blueprint)
        moves, counts = balance_positions(lang, questions)
        total_region += len(changes)
        total_moves += len(moves)
        log[lang] = {"regionChanges": changes, "positionMoves": moves, "unplanned": unplanned}
        shares = "  ".join(f"{c * 100 // max(1, sum(counts))}%" for c in counts)
        print(f"{lang:11} region changed {len(changes):3}   answer moved {len(moves):3}   A-D {shares}" + (f"   not in the plan: {unplanned}" if unplanned else ""))
        if not args.dry_run:
            write(path, data)
    print(f"Total: {total_region} questions changed region, {total_moves} changed the place of the answer.")
    if not args.dry_run:
        out = os.path.join(CONTENT, "plan", "resort_log.json")
        with open(out, "w", encoding="utf-8", newline="\n") as f:
            json.dump({"note": "What resort_questions.py changed. Keys are question ids.", "languages": log}, f, indent=1)
            f.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
