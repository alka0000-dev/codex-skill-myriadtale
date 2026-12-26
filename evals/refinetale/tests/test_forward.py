import json
import runpy
import subprocess
import tempfile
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


class DiffTests(unittest.TestCase):
    def test_diff_includes_index_and_worktree_but_not_skill_or_cache(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            def git(*args):
                subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)

            git("init", "-q")
            git("config", "core.autocrlf", "false")
            for name in ("staged", "partial", "deleted"):
                (root / name).write_bytes(b"before\n")
            git("add", ".")
            git("-c", "user.name=Test", "-c", "user.email=test@example.org",
                "commit", "-qm", "fixture")
            (root / "staged").write_bytes(b"index only\n")
            (root / "partial").write_bytes(b"intermediate\n")
            (root / "deleted").unlink()
            git("add", "-A")
            (root / "partial").write_bytes(b"worktree\n")
            (root / "new").write_bytes(b"untracked\n")
            for name in (".agents/skill", "nested/__pycache__/file", "cache.pyc"):
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b"excluded\n")
            diff = runner["collect_diff"](root)
            for expected in ("+index only", "-before", "+worktree", "+untracked", "deleted file"):
                self.assertIn(expected, diff)
            self.assertNotIn("intermediate", diff)
            self.assertNotIn("excluded", diff)
