import unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from eval_harness_lite.core import check_response, compare_reports, run_cases

class EvalTests(unittest.TestCase):
    def test_checks(self):
        self.assertTrue(check_response({"contains": ["world"]}, "hello world")["passed"])
        self.assertTrue(check_response({"regex": r"\d+"}, "abc123")["passed"])
        self.assertFalse(check_response({"exact": "yes"}, "no")["passed"])

    def test_run_offline_cases(self):
        report = run_cases([{"id":"a","prompt":"x","response":"ok","exact":"ok"}])
        self.assertEqual(report["pass_rate"], 1.0)

    def test_compare(self):
        before = {"pass_rate": 1, "results": [{"id":"a", "passed": True}]}
        after = {"pass_rate": 0, "results": [{"id":"a", "passed": False}]}
        self.assertEqual(compare_reports(before, after)["regressions"], ["a"])

if __name__ == "__main__":
    unittest.main()

