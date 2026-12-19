"""Exhaustive regression check for the 27 first-release Scorpion programs.

Every alternative in this set is runnable. Batch the 125 variants of each
program to avoid starting a compiler for every combination. The usual
verify_questions.py checks still run the individual repairs in isolation.
"""
import itertools
import unittest

import verify_questions as vq


def variants(program):
    # -1 leaves the broken line in place. The other indices select a fix.
    for indices in itertools.product(range(-1, 4), repeat=len(program["errors"])):
        lines = program["lines"].copy()
        for index, error in zip(indices, program["errors"]):
            if index >= 0:
                lines[error["line"] - 1] = error["fixChoices"][index]
        yield indices, "\n".join(lines)


def batch(lang, snippets):
    """The shipped snippets each print one number. SQL may return no row."""
    if lang == "sql":
        # Keep empty results in their original positions.
        return "\n.print END\n".join(snippets)
    if lang == "python":
        return "\n".join(snippets)
    terminator = {"cpp": "std::cout << std::endl;", "php": "echo PHP_EOL;"}.get(lang, "")
    blocks = "\n".join("{\n" + snippet + "\n" + terminator + "\n}" for snippet in snippets)
    headers = {
        "java": "public class Main { public static void main(String[] args) {",
        "csharp": "using System;\nclass Program { static void Main() {",
        "cpp": "#include <bits/stdc++.h>\nint main() {",
        "rust": "fn main() {",
    }
    if lang not in headers:
        return blocks
    closing = "}}" if lang in ("java", "csharp") else "}"
    return headers[lang] + "\n" + blocks + "\n" + closing


class ScorpionCombinations(unittest.TestCase):
    def test_only_the_correct_combination_prints_the_passcode(self):
        for lang in vq.LANGUAGES:
            programs, _ = vq.load_fixers(lang, "scorpion")
            self.assertEqual(len(programs), 3, lang)
            for program in programs:
                with self.subTest(language=lang, title=program["title"]):
                    self.assertEqual(len(program["errors"]), 3)
                    cases, snippets = zip(*variants(program))
                    result = vq.execute(lang, batch(lang, snippets))
                    self.assertFalse(result.failed, result.short())
                    outputs = result.stdout.split("END") if lang == "sql" else result.stdout.splitlines()
                    self.assertEqual(len(outputs), len(cases))
                    matches = [case for case, output in zip(cases, outputs) if output.strip() == program["passcode"]]
                    solution = tuple(e["correctFixIndex"] for e in program["errors"])
                    self.assertEqual(matches, [solution])


if __name__ == "__main__":
    unittest.main()
