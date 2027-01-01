import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from eval_harness_lite.core import check_response

class CompareTests(unittest.TestCase):
    def test_string_any_of_is_not_split_into_characters(self):
        self.assertFalse(check_response({"any_of":"yes"}, "y")["passed"])
        self.assertTrue(check_response({"any_of":"yes"}, "yes!")["passed"])

    def test_cli_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            before, after = Path(tmp, "before.json"), Path(tmp, "after.json")
            before.write_text(json.dumps({"results":[{"id":"a","passed":True},{"id":"b","passed":True}]}))
            after.write_text(json.dumps({"results":[{"id":"a","passed":False},{"id":"c","passed":True}]}))
            env = dict(os.environ, PYTHONPATH=str(Path(__file__).resolve().parents[1] / "src"))
            args = [sys.executable, "-m", "eval_harness_lite.cli", "compare", str(before), str(after)]
            result = subprocess.run(args + ["--fail-on-regression"], capture_output=True, text=True, env=env)
            self.assertEqual(result.returncode, 1, result.stderr)
            report = json.loads(result.stdout)
            self.assertEqual(report["regressions"], ["a"])
            self.assertEqual(report["missing_cases"], ["b"])
            self.assertEqual(report["new_cases"], ["c"])
            self.assertEqual(subprocess.run(args, capture_output=True, env=env).returncode, 0)
