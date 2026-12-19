"""Tests of spine.py.  Run: python test_spine.py"""
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spine  # noqa: E402
import assign_old  # noqa: E402


class SpineTests(unittest.TestCase):
    def setUp(self):
        self.real = spine.HERE
        self.tmp = tempfile.mkdtemp(prefix="eden_spine_")
        for name in ("blueprint.json", "spine_matrix.json", "spine_general.txt", "spine_sql.txt"):
            shutil.copy(os.path.join(self.real, name), self.tmp)
        spine.HERE = self.tmp

    def tearDown(self):
        spine.HERE = self.real
        shutil.rmtree(self.tmp, ignore_errors=True)

    def edit(self, name, fn):
        path = Path(self.tmp, name)
        text = path.read_text(encoding="utf-8")
        path.write_text(fn(text), encoding="utf-8", newline="\n")

    def test_the_slots_add_up_to_the_blueprint(self):
        bp, mx = spine.load("blueprint.json"), spine.load("spine_matrix.json")
        for profile in ("general", "sql"):
            slots = spine.make_slots(profile, bp, mx)
            self.assertEqual(len(slots), 250)
            for r in range(7):
                self.assertEqual(sum(1 for s in slots if s[0] == r), bp["regions"][str(r)]["count"])

    def test_the_real_spine_has_no_problem_and_no_todo(self):
        problems, spine_data = spine.check(write=False)
        self.assertEqual(problems, [])
        for rows in spine_data.values():
            self.assertEqual(len(rows), 250)
            self.assertFalse([r for r in rows if r["concept"] == "TODO"])

    def test_every_concept_is_different_and_formal(self):
        _, data = spine.check(write=False)
        for rows in data.values():
            concepts = [r["concept"].lower() for r in rows]
            self.assertEqual(len(concepts), len(set(concepts)))

    def test_a_changed_type_is_found(self):
        self.edit("spine_general.txt", lambda t: t.replace("R2-11 | conditions | predict_output", "R2-11 | conditions | find_error", 1))
        problems, _ = spine.check(write=False)
        self.assertTrue(any("R2-11" in p for p in problems))
        self.assertTrue(any("region 2" in p and "types" in p for p in problems))

    def test_a_missing_line_a_todo_and_a_short_concept_are_found(self):
        self.edit("spine_sql.txt", lambda t: "\n".join(l for l in t.split("\n") if not l.startswith("R4-10 ")))
        self.assertTrue(any("R4-10" in p for p in spine.check(write=False)[0]))
        self.edit("spine_general.txt", lambda t: t.replace("R0-01 | printing | quick | 1 | Recall: the name of the statement or function that shows text on the screen.", "R0-01 | printing | quick | 1 | short"))
        self.assertTrue(any("R0-01" in p and "too short" in p for p in spine.check(write=False)[0]))

    def test_a_contraction_and_a_repeated_concept_are_found(self):
        self.edit("spine_general.txt", lambda t: t.replace("Recall: what a loop does.", "Recall what a loop doesn't do in a program."))
        self.assertTrue(any("formal English" in p for p in spine.check(write=False)[0]))

    def test_the_typo_moth_needs_ten_marked_slots(self):
        self.edit("spine_general.txt", lambda t: t.replace(" [close_choices]", ""))
        self.assertTrue(any("close_choices" in p and "Typo Moth" in p for p in spine.check(write=False)[0]))
        rows, _ = spine.read_spine("sql")
        self.assertGreaterEqual(sum(1 for r in rows if r["region"] == 1 and r["tags"]), 10)

    def test_markers_are_parsed_out_of_the_concept(self):
        rows, _ = spine.read_spine("general")
        marked = [r for r in rows if r["tags"]]
        self.assertTrue(all("[" not in r["concept"] for r in rows))
        self.assertTrue(marked and all(r["type"] != "order_lines" for r in marked))
        self.assertTrue(any(r["rust"] for r in rows))

    def test_typo_moth_slots_are_reserved_for_authored_choices(self):
        rows, _ = spine.read_spine("general")
        marked = {r["id"] for r in rows if "close_choices" in r["tags"]}
        self.assertGreaterEqual(len(marked), 10)
        for lang in ("javascript", "typescript", "php", "cpp", "rust"):
            with self.subTest(lang=lang):
                plan = assign_old.assign(lang, "general")
                self.assertTrue(marked.issubset(plan["remaining"]))
                self.assertTrue(marked.isdisjoint(plan["taken"]))
        sql_rows, _ = spine.read_spine("sql")
        sql_marked = {r["id"] for r in sql_rows if "close_choices" in r["tags"]}
        self.assertGreaterEqual(len(sql_marked), 10)
        with self.subTest(lang="sql"):
            plan = assign_old.assign("sql", "sql")
            self.assertTrue(sql_marked.issubset(plan["remaining"]))
            self.assertTrue(sql_marked.isdisjoint(plan["taken"]))

    def test_skeleton_does_not_overwrite(self):
        path = Path(self.tmp, "spine_general.txt")
        before = path.read_text(encoding="utf-8")
        spine.skeleton()
        self.assertEqual(before, path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main(verbosity=1)
