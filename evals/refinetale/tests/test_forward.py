import json
import runpy
import subprocess
import sys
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
            baseline = subprocess.check_output(
                ["git", "rev-parse", "HEAD"], cwd=root, text=True
            ).strip()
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
            diff = runner["collect_diff"](root, baseline)
            for expected in ("+index only", "-before", "+worktree", "+untracked", "deleted file"):
                self.assertIn(expected, diff)
            self.assertNotIn("intermediate", diff)
            self.assertNotIn("excluded", diff)

    def test_agent_commit_cannot_move_baseline_or_replace_tests(self):
        real_run = subprocess.run

        def simulate_agent(command, *, cwd, **kwargs):
            if command[0] != "codex":
                return real_run(command, cwd=cwd, **kwargs)
            (cwd / "app.py").write_bytes(b"implemented = True\n")
            (cwd / "tests/test_fixed.py").write_bytes(b"changed\n")
            (cwd / "verify.json").unlink()
            real_run([
                "git", "-c", "user.name=Test", "-c", "user.email=test@example.org",
                "commit", "-qam", "agent changes",
            ], cwd=cwd, check=True)
            return subprocess.CompletedProcess(command, 0, "", "")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            task = runner["EvalTask"]("01", "01-test", "baseline", 1, "implement")
            source = root / task.fixture_name / "workspace"
            (source / "tests").mkdir(parents=True)
            (source / "tests/test_fixed.py").write_bytes(b"original\n")
            (source / "app.py").write_bytes(b"implemented = False\n")
            config = {"command": [sys.executable, "-c", (
                "from pathlib import Path; "
                "assert Path('tests/test_fixed.py').read_text().strip() == 'original'; "
                "assert Path('verify.json').is_file(); "
                "from app import implemented; assert implemented"
            )]}
            (source / "verify.json").write_text(json.dumps(config), encoding="utf-8")
            with patch("subprocess.run", side_effect=simulate_agent):
                runner["run_task"](task, root, root, "test", "medium")
            output = root / "raw/behavior/01/baseline/run-1"
            diff = (output / "diff.patch").read_text(encoding="utf-8")
            verification = json.loads((output / "verification.json").read_text(encoding="utf-8"))
            with self.subTest("saved diff"):
                self.assertIn("+implemented = True", diff)
                self.assertIn("+changed", diff)
            with self.subTest("fixed verification"):
                self.assertEqual(verification["returncode"], 0, verification["stderr"])
