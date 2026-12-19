#!/usr/bin/env python3
"""Step Q6: puts the questions that already exist in a language file into the slots of the spine.
    python assign_old.py python         # prints the plan; writes plan/assigned_<language>.json
A question takes a free slot of the same region and topic and the same type; if there is none it may take a slot of a type that
fits (a fact question may fill a multiple-choice slot). Questions that find no slot are listed as 'extra'."""
import collections, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.normpath(os.path.join(HERE, ".."))
T = {"QuickQuestion": "quick", "MultipleChoice": "multiple_choice", "FindError": "find_error", "CorrectModule": "correct_module", "CorrectLoop": "correct_loop",
     "CorrectDataStructure": "correct_data_structure", "OrderLines": "order_lines", "FillBlank": "fill_blank", "PredictOutput": "predict_output"}
FITS = {"quick": ["quick", "multiple_choice"], "multiple_choice": ["multiple_choice", "predict_output"], "predict_output": ["predict_output", "multiple_choice"],
        "find_error": ["find_error", "multiple_choice"], "correct_module": ["correct_module", "multiple_choice"],
        "correct_loop": ["correct_loop", "multiple_choice"], "correct_data_structure": ["correct_data_structure", "multiple_choice"],
        "order_lines": ["order_lines"], "fill_blank": ["fill_blank"]}

MOVES = {"functions": ["advanced", "debugging"], "collections": ["data_handling", "errors", "debugging", "advanced"], "strings": ["data_handling"],
         "loops": ["sorting", "searching"], "conditions": ["errors", "debugging"], "arithmetic": ["debugging"]}


def own_type(q):
    t = T[q["type"]]
    if t == "multiple_choice" and q.get("code") and re.search(r"(print|output|display|return)", q["text"], re.I):
        return "predict_output"
    return t

def assign(language, profile):
    with open(os.path.join(HERE, "spine.json"), encoding="utf-8") as f:
        spine = json.load(f)[profile]
    # Wave 2 and C++ write every Typo Moth slot explicitly. Legacy choices have no
    # distance guarantee. Keep the existing wave 1 assignments reproducible.
    available = spine
    if language in ("javascript", "typescript", "php", "cpp", "rust", "sql"):
        available = [s for s in spine if "close_choices" not in s.get("tags", [])]
    with open(os.path.join(CONTENT, "questions", language + ".json"), encoding="utf-8") as f:
        questions = [q for q in json.load(f)["questions"] if q["id"] < 100]
    free = collections.defaultdict(list)
    for s in available:
        free[(s["region"], s["topic"], s["type"])].append(s)
    taken, extra = {}, []
    order = sorted(questions, key=lambda q: (len(FITS[own_type(q)]) , q["id"]))
    for q in order:
        placed = False
        for t in FITS[own_type(q)]:
            k = (q["region"], q["topic"], t)
            # best slot: the nearest difficulty
            if free[k]:
                d = {"Beginner": 1, "Amateur": 2, "Professional": 3, "Legend": 4}.get(q["difficulty"], q["difficulty"]) if isinstance(q["difficulty"], str) else q["difficulty"]
                slot = min(free[k], key=lambda s: abs(s["difficulty"] - d))
                free[k].remove(slot)
                taken[slot["id"]] = {"question": q["id"], "retype": t if t != T[q["type"]] else None}
                placed = True
                break
        if not placed:
            # a question that has no slot in its own topic may move to a later topic that builds on it
            hard = {"Beginner": 1, "Amateur": 2, "Professional": 3, "Legend": 4}.get(q["difficulty"], q["difficulty"]) if isinstance(q["difficulty"], str) else q["difficulty"]
            for topic in (MOVES.get(q["topic"], []) if hard >= 3 else []):   # only a Professional or Legend question moves to a later topic
                for t in FITS[own_type(q)]:
                    cands = [s for s in available if s["topic"] == topic and s["type"] == t and s["region"] >= q["region"] and s["id"] not in taken]
                    if cands:
                        slot = min(cands, key=lambda s: (s["region"], abs(s["difficulty"] - 3)))
                        taken[slot["id"]] = {"question": q["id"], "retype": t if t != T[q["type"]] else None, "moveTo": [slot["region"], topic]}
                        placed = True
                        break
                if placed:
                    break
        if not placed:
            extra.append(q["id"])
    remaining = [s["id"] for s in spine if s["id"] not in taken]
    return {"language": language, "taken": taken, "extra": extra, "remaining": remaining}

if __name__ == "__main__":
    lang = sys.argv[1]
    result = assign(lang, "sql" if lang == "sql" else "general")
    print(lang, "slots filled by old questions:", len(result["taken"]), " extra:", result["extra"], " still to write:", len(result["remaining"]))
    with open(os.path.join(HERE, f"assigned_{lang}.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, indent=1)
