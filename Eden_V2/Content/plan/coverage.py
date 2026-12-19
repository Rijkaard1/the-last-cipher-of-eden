"""Compares the question files in ../questions with blueprint.json and writes coverage_report.md.

Run:  python coverage.py        (from this folder; no packages needed)
The 'reusable now' number counts a question as usable only when its region AND topic are what the
blueprint wants and the blueprint slot is not yet full. Types are checked separately because the
files of version 1 have no fill_blank or predict_output questions.
"""
import json, collections, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
BP = json.load(open(os.path.join(HERE, "blueprint.json"), encoding="utf-8"))
TYPE_FILE_TO_BP = {"MultipleChoice": "multiple_choice", "FindError": "find_error", "CorrectModule": "correct_module",
                   "CorrectLoop": "correct_loop", "CorrectDataStructure": "correct_data_structure",
                   "QuickQuestion": "quick", "OrderLines": "order_lines", "FillBlank": "fill_blank",
                   "PredictOutput": "predict_output"}
TYPES = ["multiple_choice", "quick", "fill_blank", "predict_output", "find_error", "order_lines",
         "correct_module", "correct_loop", "correct_data_structure"]


def load(lang):
    path = os.path.join(HERE, "..", "questions", lang + ".json")
    if not os.path.exists(path):
        return []
    return json.load(open(path, encoding="utf-8"))["questions"]


def topics_for(region, lang):
    r = BP["regions"][str(region)]
    return r["sqlTopics"] if lang == "sql" else r["topics"]


def main():
    out = []
    w = out.append
    langs = BP["languages"]
    grand_need = grand_have = grand_reuse = grand_resort = 0
    type_have = collections.Counter(); type_need = collections.Counter()
    quality = collections.Counter()
    w("# Question coverage report\n")
    w("Made by `Content/plan/coverage.py` from `blueprint.json` and `Content/questions/*.json`. Do not edit by hand.\n")
    w("## Per language\n")
    w("| Language | Wave | Questions now | Target | Usable as filed (region and topic match) | Usable if re-sorted (topic match only) | Still to write (after re-sorting) |")
    w("|---|---|---|---|---|---|---|")
    detail = []
    for lang in langs:
        wave = next(k for k, v in BP["waves"].items() if lang in v)
        qs = load(lang)
        need = have_ok = 0
        rows = []
        need_topic = collections.Counter()
        for reg in range(7):
            need_topic.update(topics_for(reg, lang))
        have_topic = collections.Counter(q["topic"] for q in qs)
        resort = sum(min(have_topic[t], c) for t, c in need_topic.items())
        for reg in range(7):
            plan = topics_for(reg, lang)
            want = BP["regions"][str(reg)]["count"]
            have = collections.Counter(q["topic"] for q in qs if q["region"] == reg)
            ok = sum(min(have[t], c) for t, c in plan.items())
            need += want; have_ok += ok
            rows.append((reg, want, sum(have.values()), ok))
        w(f"| {lang} | {wave} | {len(qs)} | {need} | {have_ok} | {resort} | {need - resort} |")
        grand_need += need; grand_have += len(qs); grand_reuse += have_ok; grand_resort += resort
        detail.append((lang, rows))
        for q in qs:
            type_have[TYPE_FILE_TO_BP.get(q["type"], q["type"])] += 1
            quality["hint"] += bool(q.get("hint"))
            if q["type"] == "OrderLines":   # no choices: not counted for the place or the length of the answer
                quality["hint_questions"] += 1
                continue
            quality["questions"] += 1
            quality[f"correctIndex{q['correctIndex']}"] += 1
            ch = q["choices"]
            quality["correct_is_longest"] += len(ch[q["correctIndex"]]) > max(l for i, l in enumerate(map(len, ch)) if i != q["correctIndex"])
    w(f"| **All 9** |  | **{grand_have}** | **{grand_need}** | **{grand_reuse}** | **{grand_resort}** | **{grand_need - grand_resort}** |\n")
    w("Both usable numbers are upper bounds: each question still has to be reread against the quality rules, and a question moved to another region may need a harder or easier wording.\n")
    w("## Per region and language (have / usable / target)\n")
    w("| Language | " + " | ".join(f"R{r}" for r in range(7)) + " |")
    w("|---|" + "---|" * 7)
    for lang, rows in detail:
        w(f"| {lang} | " + " | ".join(f"{h} / {ok} / {want}" for _, want, h, ok in rows) + " |")
    w("")
    w("## Question types (all languages together)\n")
    for reg in BP["regions"].values():
        for t, c in reg["types"].items():
            type_need[t] += c * len(langs)
    w("| Type | Have | Target | Missing |")
    w("|---|---|---|---|")
    for t in TYPES:
        w(f"| {t} | {type_have[t]} | {type_need[t]} | {max(0, type_need[t] - type_have[t])} |")
    w("")
    n = quality["questions"] or 1
    w("## Quality of the questions that exist\n")
    w(f"- Position of the correct answer (A to D): {', '.join(f'{c}: {quality[f'correctIndex{i}'] * 100 // n}%' for i, c in enumerate('ABCD'))} (even would be 25% each)")
    w(f"- Correct answer is strictly the longest choice: {quality['correct_is_longest'] * 100 // n}% (more than 35% is a warning; chance alone is about 25%)")
    w(f"- Questions with a hint: {quality['hint'] * 100 // (n + quality['hint_questions'])}%")
    open(os.path.join(HERE, "coverage_report.md"), "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
    print("\n".join(out))

    # the blueprint must add up
    bad = 0
    for k, r in BP["regions"].items():
        for name in ("topics", "sqlTopics", "types", "difficulty"):
            s = sum(r[name].values())
            if s != r["count"]:
                print(f"BLUEPRINT ERROR region {k} {name} adds to {s}, not {r['count']}"); bad += 1
    sys.exit(1 if bad else 0)


main()
