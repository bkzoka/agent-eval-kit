import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agent_eval import Case, MockAgent, evaluate, load_cases

EXAMPLES = Path(__file__).resolve().parent.parent / "examples" / "cases.json"


class TestCaseCheck(unittest.TestCase):
    def test_contains_case_insensitive_by_default(self):
        self.assertTrue(Case("a", "q", "Brasília").check("capital: brasília."))

    def test_exact(self):
        case = Case("a", "q", "4", match="exact")
        self.assertTrue(case.check(" 4 "))
        self.assertFalse(case.check("4 apples"))

    def test_regex_and_case_sensitive(self):
        self.assertTrue(Case("a", "q", r"\d+", match="regex").check("answer 42"))
        self.assertFalse(Case("a", "q", "Hello", case_sensitive=True).check("hello"))

    def test_unknown_match_mode_raises(self):
        with self.assertRaises(ValueError):
            Case("a", "q", "x", match="fuzzy").check("x")


class TestEvaluate(unittest.TestCase):
    def test_score_and_failures(self):
        cases = [Case("ok", "2+2?", "4"), Case("bad", "capital?", "Paris")]
        report = evaluate(cases, MockAgent({"2+2?": "4"}))
        self.assertEqual((report.passed, report.failed, report.total), (1, 1, 2))
        self.assertEqual(report.score, 0.5)
        self.assertEqual(report.failures[0].case.id, "bad")
        self.assertIn("FAIL [bad]", report.summary())

    def test_agent_exception_is_a_failure_not_a_crash(self):
        def broken(_question):
            raise RuntimeError("boom")

        report = evaluate([Case("x", "q", "a")], broken)
        self.assertEqual(report.failed, 1)
        self.assertIn("RuntimeError: boom", report.failures[0].error)

    def test_empty_cases_score_zero(self):
        self.assertEqual(evaluate([], MockAgent()).score, 0.0)

    def test_load_example_cases(self):
        cases = load_cases(EXAMPLES)
        self.assertEqual(len(cases), 4)
        self.assertEqual(cases[0].id, "capital")


if __name__ == "__main__":
    unittest.main()
