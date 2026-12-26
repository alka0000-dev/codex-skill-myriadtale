import json
import runpy
import sys
import tempfile
import unittest
from pathlib import Path, PurePosixPath, PureWindowsPath
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
CODE = 'const root = document.getElementById("root");'


class RedactionTests(unittest.TestCase):
    @patch.object(Path, "home", return_value=PurePosixPath("/root"))
    def test_result_cleanup_preserves_identifiers(self, home):
        script = ROOT / "scripts/sanitize-results.py"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "answer.md"
            path.write_text(CODE + "\n/root/file", encoding="utf-8")
            with patch.object(sys, "path", [str(script.parent), *sys.path]), patch.object(sys, "argv", [str(script), "--result-dir", tmp]):
                runpy.run_path(str(script), run_name="__main__")
            self.assertEqual(path.read_text(encoding="utf-8"), CODE + "\n<USER_HOME>/file")

    def test_runner_and_judge_preserve_code_and_mask_paths(self):
        for script in ("run-large-feature-evals.py", "run-large-feature-judges.py"):
            sanitize = runpy.run_path(str(ROOT / "large-feature/scripts" / script))["sanitize_text"]
            with self.subTest(script=script), patch.object(Path, "home", return_value=PurePosixPath("/root")):
                text = CODE + "\n/rooted /root/file /root/work/a"
                self.assertEqual(sanitize(text, [("/root/work", "<WORK>")]),
                                 CODE + "\n/rooted <USER_HOME>/file <WORK>/a")
            with patch.object(Path, "home", return_value=PureWindowsPath(r"C:\Users\root")):
                text = json.dumps([r"C:\Users\root\a", "C:/Users/root/b", "root"])
                self.assertEqual(json.loads(sanitize(text, [])), [r"<USER_HOME>\a", "<USER_HOME>/b", "root"])
