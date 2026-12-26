import json
import runpy
import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
runner = runpy.run_path(str(ROOT / "forward-holdout/scripts/run-forward-evals.py"))


class VerificationTests(unittest.TestCase):
    def test_timeout_keeps_json_serializable_output(self):
        for stdout, stderr, expected in [
            ("途中".encode(), b"err\xe3", ("途中", "err�")),
            (None, "partial", ("", "partial")),
        ]:
            with self.subTest(expected=expected):
                error = subprocess.TimeoutExpired(["check"], 1, stdout, stderr)
                with patch("subprocess.run", side_effect=error):
                    result = runner["run_verification"](ROOT, {"command": ["check"]})
                saved = json.loads(json.dumps(result))
                self.assertTrue(saved["timed_out"])
                self.assertIsNone(saved["returncode"])
                self.assertEqual((saved["stdout"], saved["stderr"]), expected)
