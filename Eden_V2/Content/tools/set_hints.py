#!/usr/bin/env python3
"""Adds hints to question files:  python set_hints.py <language> <hints.json>
hints.json is {"<question id>": "<hint>", ...}. A question that already has a hint keeps it (use --replace to change that).
Every hint must be formal English and must help without giving the answer away (plan, section 7)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from resort_questions import read, write, CONTENT


def main(argv):
    replace = "--replace" in argv
    args = [a for a in argv if not a.startswith("--")]
    lang, hints_path = args[0], args[1]
    path = os.path.join(CONTENT, "questions", lang + ".json")
    data = read(path)
    hints = read(hints_path)
    by_id = {str(q["id"]): q for q in data["questions"]}
    unknown = [k for k in hints if k not in by_id]
    if unknown:
        sys.exit(f"{lang}: no question with the id {', '.join(unknown)}")
    added = 0
    for key, text in hints.items():
        q = by_id[key]
        if (q.get("hint") or "").strip() and not replace:
            continue
        q["hint"] = text.strip()
        added += 1
    write(path, data)
    missing = [q["id"] for q in data["questions"] if not (q.get("hint") or "").strip()]
    print(f"{lang}: {added} hints written, {len(missing)} questions still without a hint" + (f": {missing}" if missing else ""))


if __name__ == "__main__":
    main(sys.argv[1:])
