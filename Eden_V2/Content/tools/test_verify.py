"""Tests of verify_questions.py.  Run:  python test_verify.py   (the tests that need a compiler skip themselves when it is missing)."""
import copy
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verify_questions as vq  # noqa: E402


def mc(id=1, text="What does this code print?", code="print(1 + 1)", choices=("1", "2", "3", "4"), correct=1, **extra):
    q = {"id": id, "region": 1, "topic": "arithmetic", "difficulty": "Beginner", "type": "MultipleChoice", "text": text, "code": code,
         "choices": list(choices), "correctIndex": correct, "hint": "Add the numbers.", "explanation": "One plus one is two."}
    q.update(extra)
    return q


def rules(q, lang="python"):
    return {(i.level, i.rule) for i in vq.check_rules(lang, q)}


def program(q, entry, lang="python"):
    status, issues = vq.check_program(lang, q, entry, {})
    return status, [i.rule for i in issues]


class RuleTests(unittest.TestCase):
    def test_a_good_question_has_no_issue(self):
        self.assertEqual(rules(mc()), set())

    def test_hint_and_explanation(self):
        self.assertIn(("warning", "hint-missing"), rules(mc(hint="")))
        self.assertIn(("error", "explanation-missing"), rules(mc(explanation=" ")))

    def test_formal_english(self):
        self.assertIn(("warning", "formal-english"), rules(mc(explanation="It doesn't work.")))

    def test_choices(self):
        self.assertIn(("error", "choices"), rules(mc(choices=("1", "1", "2", "3"))))
        self.assertIn(("error", "choices"), rules(mc(choices=("1", "2", "3", "All of the above"))))
        self.assertIn(("warning", "choices"), rules(mc(choices=("1", "2", "3"))))
        self.assertIn(("error", "choices"), rules(mc(correct=7)))

    def test_code_box(self):
        self.assertIn(("warning", "code-length"), rules(mc(code="\n".join("x = %d" % i for i in range(13)))))
        self.assertIn(("warning", "code-style"), rules(mc(code="if True:\n\tpass")))

    def test_new_types(self):
        self.assertIn(("error", "fill-blank"), rules(mc(type="FillBlank", code="x = 1")))
        self.assertNotIn(("error", "fill-blank"), rules(mc(type="FillBlank", code="x = ___")))
        self.assertIn(("error", "predict-output"), rules(mc(type="PredictOutput", code="")))

    def test_order_lines(self):
        q = {"id": 5, "type": "OrderLines", "text": "Put the lines in order.", "lines": ["b", "a", "c"], "correctOrder": [1, 0, 2], "hint": "h", "explanation": "e"}
        self.assertEqual(rules(q), set())
        self.assertIn(("error", "order-lines"), rules({**q, "correctOrder": [0, 1, 2]}))
        self.assertIn(("error", "order-lines"), rules({**q, "correctOrder": [0, 1, 1]}))

    def test_close_choices_tag(self):
        near = mc(choices=("count", "counts", "Count", "cont"), correct=0, tags=["close_choices"])
        self.assertNotIn(("error", "close-choices"), rules(near))
        far = mc(choices=("count", "something else entirely", "x", "y"), correct=0, tags=["close_choices"])
        self.assertIn(("error", "close-choices"), rules(far))

    def test_levenshtein(self):
        self.assertEqual(vq.levenshtein("kitten", "sitting"), 3)
        self.assertEqual(vq.levenshtein("", "abc"), 3)
        self.assertEqual(vq.levenshtein("same", "same"), 0)

    def test_position_and_longest_choice_over_a_file(self):
        qs = [mc(id=i, choices=("a", "bb", "c", "d"), correct=1) for i in range(1, 41)]   # always B and always the longest
        rules_found = {i.rule for i in vq.check_file_rules("python", qs)}
        self.assertIn("position", rules_found)
        self.assertIn("longest-choice", rules_found)
        self.assertIn("duplicate", {i.rule for i in vq.check_file_rules("python", [mc(id=1), mc(id=2)])})

    def test_cross_language_duplicate(self):
        found = vq.check_cross_language({"python": [mc(id=1)], "php": [mc(id=9)]})
        self.assertEqual(len(found), 1)
        self.assertEqual(vq.check_cross_language({"python": [mc(id=1)], "php": [mc(id=9, code="echo 1 + 1;")]}), [])


class InferenceTests(unittest.TestCase):
    def mode(self, text, code="x", lang="python", **kw):
        return vq.infer_mode(lang, mc(text=text, code=code, **kw))["mode"]

    def test_modes_from_the_text(self):
        self.assertEqual(self.mode("What does this code print?"), "stdout")
        self.assertEqual(self.mode("Why does this code not compile?"), "compile_fails")
        self.assertEqual(self.mode("This code compiles, but what goes wrong when it runs?"), "runtime_fails")
        self.assertEqual(self.mode("What goes wrong when this code runs?"), "review")   # PHP only warns, so it is not a crash
        self.assertEqual(self.mode("What does this query return?", lang="sql"), "sql")
        self.assertEqual(self.mode("Which loop is best?"), "review")
        self.assertEqual(self.mode("What does this code print?", code=""), "review")
        self.assertEqual(vq.infer_mode("python", mc(type="OrderLines"))["mode"], "review")


class WrapperTests(unittest.TestCase):
    def test_units_are_split_at_depth_zero(self):
        units = vq.top_level_units('static int f() { return 1; }\nint x = 2;\nif (x > 1) { x++; } else { x--; }\nvar s = "a;b}";')
        self.assertEqual(len(units), 4)

    def test_java_types_go_outside_and_methods_inside(self):
        files, name = vq.wrap_java('class A { int v() { return 1; } }\nstatic int twice(int x) { return x * 2; }\nSystem.out.println(twice(new A().v()));')
        src = files["Main.java"]
        self.assertEqual(name, "Main")
        self.assertLess(src.index("class A"), src.index("public class Main"))
        self.assertGreater(src.index("static int twice"), src.index("public class Main"))
        self.assertLess(src.index("static int twice"), src.index("public static void main"))
        self.assertGreater(src.index("System.out.println"), src.index("public static void main"))

    def test_marker_splits_declarations_from_the_main_body(self):
        files, _ = vq.wrap_java('static String kind(int x) { return "int"; }\n\n// in main:\nSystem.out.println(kind(5));')
        src = files["Main.java"]
        self.assertLess(src.index("static String kind"), src.index("public static void main"))
        self.assertGreater(src.index("System.out.println"), src.index("public static void main"))

    def test_a_whole_program_is_kept(self):
        files, name = vq.wrap_java("public class Hello { public static void main(String[] a) { System.out.println(1); } }")
        self.assertEqual((list(files), name), (["Hello.java"], "Hello"))
        self.assertIn("int main()", vq.wrap_cpp("int main() { return 0; }")["main.cpp"])
        self.assertEqual(vq.wrap_rust('fn main() { println!("x"); }')["main.rs"].count("fn main"), 1)

    def test_csharp_cpp_and_rust(self):
        cs = vq.wrap_csharp('record P(int X);\nstatic int Sq(int n) => n * n;\nConsole.WriteLine(Sq(3));')["Program.cs"]
        self.assertLess(cs.index("record P"), cs.index("class Program"))
        self.assertGreater(cs.index("static int Sq"), cs.index("class Program"))
        cpp = vq.wrap_cpp('struct A { int v = 1; };\nint twice(int x) { return 2 * x; }\nstd::cout << twice(A{}.v);')["main.cpp"]
        self.assertLess(cpp.index("struct A"), cpp.index("int main"))
        self.assertLess(cpp.index("int twice"), cpp.index("int main"))
        self.assertGreater(cpp.index("std::cout"), cpp.index("int main"))
        rs = vq.wrap_rust('struct S;\nfn f() -> i32 { 3 }\nlet x = f();\nprintln!("{}", x);')["main.rs"]
        self.assertLess(rs.index("fn f()"), rs.index("fn main"))
        self.assertGreater(rs.index("let x"), rs.index("fn main"))

    def test_sql_header_becomes_a_table(self):
        prog = vq.sql_program("-- players\n-- id | name | score\n-- 1 | Mia | 90\n-- 2 | Tom | NULL\n\nSELECT name FROM players;")
        self.assertIn("CREATE TABLE players (id, name, score);", prog)
        self.assertIn("INSERT INTO players VALUES (1, 'Mia', 90);", prog)
        self.assertIn("INSERT INTO players VALUES (2, 'Tom', NULL);", prog)
        self.assertIn("SELECT name FROM players;", prog)


class ProgramTests(unittest.TestCase):
    """These run real programs; Python is always there because it runs the tests."""

    def test_the_correct_answer_passes(self):
        self.assertEqual(program(mc(), {"mode": "stdout"}), ("pass", []))

    def test_a_wrong_correct_answer_fails(self):
        status, found = program(mc(correct=2), {"mode": "stdout"})
        self.assertEqual((status, found), ("fail", ["program"]))

    def test_an_ambiguous_question_fails(self):
        q2 = mc(code="print(2)", choices=("2", "two", "3", "4"), correct=0)
        self.assertEqual(program(q2, {"mode": "stdout"})[0], "pass")
        q3 = mc(code="print(2)", choices=("2", " 2", "3", "4"), correct=0)
        self.assertEqual(program(q3, {"mode": "stdout"}), ("fail", ["ambiguous"]))

    def test_an_error_choice_means_the_program_must_fail(self):
        broken = mc(code='print(1 +)', choices=("1", "An error", "2", "None"), correct=1)
        self.assertEqual(program(broken, {"mode": "stdout"})[0], "pass")
        working = mc(code="print(1)", choices=("1", "An error", "2", "None"), correct=1)
        self.assertEqual(program(working, {"mode": "stdout"})[0], "fail")

    def test_nothing_is_printed(self):
        q = mc(code="x = 1", choices=("1", "Nothing", "x", "None"), correct=1)
        self.assertEqual(program(q, {"mode": "stdout"})[0], "pass")

    def test_compile_fails_and_runtime_fails(self):
        self.assertEqual(program(mc(code="print(1 +)"), {"mode": "compile_fails"})[0], "pass")
        self.assertEqual(program(mc(code="print(1)"), {"mode": "compile_fails"})[0], "fail")
        self.assertEqual(program(mc(code="print(1 / 0)"), {"mode": "runtime_fails"})[0], "pass")
        self.assertEqual(program(mc(code="print(1)"), {"mode": "runtime_fails"})[0], "fail")

    def test_fill_the_blank(self):
        q = mc(type="FillBlank", code="x = ___\nprint(x * 2)", choices=("4", "'ab'", "None", "[]"), correct=0)
        self.assertEqual(program(q, {"mode": "substitute", "find": "___", "expected": "8"})[0], "pass")
        wrong = {**q, "correctIndex": 2}
        self.assertEqual(program(wrong, {"mode": "substitute", "find": "___"})[0], "fail")
        twin = {**q, "choices": ["4", "2 + 2", "None", "[]"]}   # two choices give the same output
        self.assertEqual(program(twin, {"mode": "substitute", "find": "___"}), ("fail", ["ambiguous"]))
        self.assertEqual(program(q, {"mode": "substitute", "find": "###"})[0], "fail")

    def test_the_choices_are_pieces_of_code(self):
        q = mc(code="", choices=("for i in range(3): print(i)", "for i in range(1, 3): print(i)", "for i in range(4): print(i)", "print(3)"), correct=0)
        entry = {"mode": "template", "template": "{choice}", "expected": "0 1 2"}
        self.assertEqual(program(q, entry)[0], "pass")
        self.assertEqual(program({**q, "correctIndex": 2}, entry)[0], "fail")
        self.assertEqual(program(q, {"mode": "template", "template": "no marker"})[0], "fail")

    @unittest.skipUnless(__import__("shutil").which("sqlite3"), "sqlite3 is missing")
    def test_sql_setup_is_run_first_in_every_mode(self):
        code = "-- players\n-- id | name\n-- 1 | Mia\n-- 2 | Leo\n\nSELECT name FROM players ___;"
        q = mc(code=code, choices=("WHERE id = 1", "WHERE id = 2", "WHERE id > 0", "ORDER BY id"), correct=0)
        entry = {"mode": "substitute", "find": "___", "expected": "Mia", "setup": "CREATE TABLE teams (name); INSERT INTO teams VALUES ('Red');"}
        self.assertEqual(program(q, entry, lang="sql")[0], "pass")
        q2 = mc(code="SELECT name FROM teams;", choices=("Red", "Blue", "Mia", "None"), correct=0)
        self.assertEqual(program(q2, {"mode": "sql", "setup": "CREATE TABLE teams (name); INSERT INTO teams VALUES ('Red');"}, lang="sql")[0], "pass")
        self.assertEqual(program(q2, {"mode": "template", "template": "SELECT {choice} FROM teams;", "expected": "Red", "setup": "CREATE TABLE teams (name); INSERT INTO teams VALUES ('Red');"}, lang="sql")[0], "fail")

    def test_put_the_lines_in_order(self):
        q = {"id": 3, "type": "OrderLines", "text": "Put the lines in order.", "lines": ["print(a + 1)", "a = 2"], "correctOrder": [1, 0], "hint": "h", "explanation": "e"}
        self.assertEqual(program(q, {"mode": "order", "expected": "3"})[0], "pass")
        self.assertEqual(program({**q, "correctOrder": [0, 1]}, {"mode": "order"})[0], "fail")

    def test_review_is_not_a_check(self):
        self.assertEqual(program(mc(code=""), {"mode": "review"})[0], "review")


@unittest.skipUnless(all(__import__("shutil").which(t) for t in vq.TOOLS["javascript"]), "node is missing")
class SelfTestOfTheRunners(unittest.TestCase):
    """A checker that never fails is worth nothing: for every language, a right answer passes and a wrong one fails."""

    SAMPLES = {
        "javascript": ("console.log(1 + 2);", "3", "4"),
        "php": ("echo 1 + 2;", "3", "4"),
        "typescript": ("const n: number = 1 + 2;\nconsole.log(n);", "3", "4"),
        "java": ("System.out.println(1 + 2);", "3", "4"),
        "csharp": ("Console.WriteLine(1 + 2);", "3", "4"),
        "cpp": ("std::cout << 1 + 2;", "3", "4"),
        "rust": ('println!("{}", 1 + 2);', "3", "4"),
        "sql": ("SELECT 1 + 2;", "3", "4"),
        "python": ("print(1 + 2)", "3", "4"),
    }

    def test_each_language(self):
        for lang, (code, right, wrong) in self.SAMPLES.items():
            if any(__import__("shutil").which(t) is None for t in vq.TOOLS[lang] if t != "python"):
                continue
            with self.subTest(lang=lang):
                good = mc(code=code, choices=(wrong, right, "7", "8"), correct=1)
                bad = mc(code=code, choices=(wrong, right, "7", "8"), correct=0)
                self.assertEqual(vq.check_program(lang, good, {"mode": "sql" if lang == "sql" else "stdout"}, {})[0], "pass")
                self.assertEqual(vq.check_program(lang, bad, {"mode": "sql" if lang == "sql" else "stdout"}, {})[0], "fail")

    def test_a_snippet_that_does_not_compile_is_found_in_the_compiled_languages(self):
        bad = {"java": "int x = ;", "csharp": "int x = ;", "cpp": "int x = ;", "rust": "let x: i32 = ;", "typescript": "const x: number = 'a';"}
        for lang, code in bad.items():
            if any(__import__("shutil").which(t) is None for t in vq.TOOLS[lang]):
                continue
            with self.subTest(lang=lang):
                self.assertEqual(vq.check_program(lang, mc(code=code), {"mode": "compile_fails"}, {})[0], "pass")


class FilesTests(unittest.TestCase):
    def test_the_question_files_have_rules_only_warnings_or_known_errors(self):
        """The 495 questions of version 1 must not have a rule error (a wrong file would be a real fault)."""
        for lang in vq.LANGUAGES:
            questions = vq.load_questions(lang)
            if questions is None:
                continue
            for q in questions:
                errors = [i for i in vq.check_rules(lang, q) if i.level == "error"]
                self.assertEqual(errors, [], f"{lang} #{q['id']}")

    def test_the_verify_entries_point_to_existing_questions(self):
        for lang in vq.LANGUAGES:
            ids = {str(q["id"]) for q in (vq.load_questions(lang) or [])}
            for key, entry in vq.load_entries(lang).items():
                self.assertIn(key, ids, f"{lang}: entry {key}")
                self.assertIn(entry["mode"], {"stdout", "sql", "compile_fails", "runtime_fails", "substitute", "template", "order", "review"})


def fixer(**extra):
    """A Code Fixer program: the lines are the BROKEN program; the right fix of line 2 is `total = a + b`."""
    p = {"title": "T", "description": "This program should print 5.", "difficulty": "Beginner",
         "lines": ["a, b = 2, 3", "total = a - b", "print(total)"],
         "errors": [{"line": 2, "fixChoices": ["total = a * b", "total = a + b", "total = b - a", "total = a / b"], "correctFixIndex": 1,
                     "explanation": "The numbers must be added.", "hint": "Which operator adds?"}]}
    p.update(extra)
    return p


class FixerTests(unittest.TestCase):
    def fixer_rules(self, p):
        return {(i.level, i.rule) for i in vq.check_fixer_rules("python", p)}

    def fixer_run(self, p, expected="5"):
        status, issues = vq.check_fixer("python", p, {"expected": expected}, {})
        return status, [i.rule for i in issues]

    def test_a_good_program_passes(self):
        self.assertEqual(self.fixer_rules(fixer()), set())
        self.assertEqual(self.fixer_run(fixer()), ("pass", []))

    def test_the_repaired_program_must_print_the_expected_output(self):
        self.assertEqual(self.fixer_run(fixer(), "6")[0], "fail")

    def test_a_wrong_fix_that_also_works_is_ambiguous(self):
        p = fixer()
        p["errors"][0]["fixChoices"][0] = "total = b + a"
        self.assertEqual(self.fixer_run(p), ("fail", ["ambiguous"]))

    def test_a_line_that_is_not_really_wrong_is_found(self):
        p = fixer(lines=["a, b = 2, 3", "total = a + b", "print(total)"])
        self.assertIn("fixer-program", self.fixer_run(p)[1])

    def test_the_rules(self):
        self.assertIn(("error", "fixer-errors"), self.fixer_rules(fixer(errors=[])))
        p = fixer()
        p["errors"][0]["fixChoices"][0] = "total = a - b"      # the broken line itself is a choice
        self.assertIn(("error", "fixer-choices"), self.fixer_rules(p))
        p = fixer()
        p["errors"][0]["fixChoices"][0] = "total = a + b"      # two choices that are the same
        self.assertIn(("error", "fixer-choices"), self.fixer_rules(p))
        self.assertIn(("error", "fixer-size"), self.fixer_rules(fixer(lines=["a = 1"] * 15)))
        self.assertIn(("error", "fixer-difficulty"), self.fixer_rules(fixer(difficulty="Easy")))
        p = fixer()
        p["errors"][0]["hint"] = ""
        self.assertIn(("error", "fixer-text"), self.fixer_rules(p))

    def test_the_fixer_programs_of_the_files_pass_the_rules_and_have_an_expected_output(self):
        for lang in vq.LANGUAGES:
            programs, entries = vq.load_fixers(lang)
            for p in programs:
                self.assertEqual([i for i in vq.check_fixer_rules(lang, p) if i.level == "error"], [], f"{lang} {p['title']}")
                self.assertIn(p["title"], entries, f"{lang} {p['title']}")


class ScorpionTests(unittest.TestCase):
    def setUp(self):
        programs, entries = vq.load_fixers("python", "scorpion")
        self.program = programs[0]
        self.entry = entries[self.program["title"]]

    def test_each_language_has_three_distinct_scorpion_programs_with_passcodes(self):
        for lang in vq.LANGUAGES:
            programs, entries = vq.load_fixers(lang, "scorpion")
            self.assertEqual(len(programs), 3, lang)
            self.assertEqual(len(entries), 3, lang)
            self.assertEqual({p["title"] for p in programs}, set(entries), lang)
            for p in programs:
                self.assertEqual(vq.check_fixer_rules(lang, p, "scorpion"), [], lang)
                self.assertEqual(p["passcode"], entries[p["title"]]["expected"])

    def test_requires_passcode_and_at_least_three_repairs_without_difficulty(self):
        for change, rule in [({"passcode": " "}, "scorpion-passcode"),
                             ({"errors": self.program["errors"][:2]}, "scorpion-errors"),
                             ({"difficulty": "Legend"}, "scorpion-difficulty")]:
            issues = vq.check_fixer_rules("python", {**self.program, **change}, "scorpion")
            self.assertIn(rule, [i.rule for i in issues])

    def test_passcode_and_expected_output_must_agree(self):
        self.program["passcode"] = "wrong"
        status, issues = vq.check_fixer("python", self.program, self.entry, {}, "scorpion")
        self.assertEqual(status, "fail")
        self.assertEqual(issues[0].rule, "scorpion-passcode")

    def test_checker_runs_code_even_when_passcode_matches_expected_output(self):
        self.program["passcode"] = self.entry["expected"] = "wrong"
        status, issues = vq.check_fixer("python", self.program, self.entry, {}, "scorpion")
        self.assertEqual(status, "fail")
        self.assertEqual(issues[0].rule, "scorpion-program")

    def test_an_alternate_working_fix_is_refused(self):
        error = self.program["errors"][0]
        choices = error["fixChoices"]
        right = error["correctFixIndex"]
        choices[(right + 1) % 4] = choices[right] + "  # equivalent"
        status, issues = vq.check_fixer("python", self.program, self.entry, {}, "scorpion")
        self.assertEqual(status, "fail")
        self.assertEqual([i.rule for i in issues], ["ambiguous"])


class CppFunctionTests(unittest.TestCase):
    def test_functions_with_a_scope_or_two_words_in_the_type_are_put_before_main(self):
        code = "long long twice(int n) {\n  return n * 2;\n}\nstd::vector<int> pair(int n) {\n  return {n, n};\n}\nstd::cout << twice(4) << pair(1)[0];"
        files, = [vq.wrap_cpp(code)]
        source = files["main.cpp"]
        self.assertLess(source.index("long long twice"), source.index("int main()"))
        self.assertLess(source.index("std::vector<int> pair"), source.index("int main()"))
        self.assertIn("std::cout << twice(4)", source[source.index("int main()"):])


if __name__ == "__main__":
    unittest.main(verbosity=1)
