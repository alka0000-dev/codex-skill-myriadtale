import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "forward-holdout/scripts"


class ForwardReviewTests(unittest.TestCase):
    def prepare(self, root, runs):
        (root / "manifest.json").write_text(
            json.dumps({"runs_per_condition": runs}), encoding="utf-8"
        )
        return subprocess.run(
            [sys.executable, "-B", SCRIPTS / "prepare-forward-review.py", "--result-dir", root],
            capture_output=True, text=True, encoding="utf-8",
        )

    def setup_runs(self, root, runs):
        for mode in ("baseline", "refinetale"):
            for run in range(1, runs + 1):
                raw = root / "raw/behavior/01" / mode / f"run-{run}"
                raw.mkdir(parents=True)
                (raw / "final.md").write_text("answer", encoding="utf-8")
                (raw / "diff.patch").write_text("+code", encoding="utf-8")
                (raw / "verification.json").write_text(json.dumps({
                    "command": ["test"], "returncode": 0, "timed_out": False,
                    "stdout": "", "stderr": "",
                }), encoding="utf-8")

    def test_manifest_controls_packet_mapping_and_schema(self):
        for runs in (1, 3, 4, 14):
            with self.subTest(runs=runs), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                self.setup_runs(root, runs)
                result = self.prepare(root, runs)
                self.assertEqual(result.returncode, 0, result.stderr)
                review = root / "review"
                schema = json.loads((review / "score-schema.json").read_text(encoding="utf-8"))
                candidates = schema["properties"]["candidates"]
                labels = candidates["items"]["properties"]["id"]["enum"]
                count = runs * 2
                self.assertEqual(candidates["minItems"], count)
                self.assertEqual(candidates["maxItems"], count)
                self.assertEqual(len(set(labels)), count)
                fixture = review / "fixture-01"
                mapping = json.loads((fixture / "mapping.json").read_text(encoding="utf-8"))
                self.assertEqual(list(mapping), labels)
                prompt = (fixture / "prompt.md").read_text(encoding="utf-8")
                size = "six" if runs == 3 else str(count)
                self.assertIn(f"grading {size} anonymized", prompt)
                self.assertEqual(prompt.count("## Candidate "), count)
                for label in labels:
                    self.assertIn(f"## Candidate {label}\n", prompt)

    def test_mismatched_run_slots_are_rejected_even_if_count_matches(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.setup_runs(root, 3)
            raw = root / "raw/behavior/01"
            (raw / "baseline/run-3").rename(raw / "refinetale/run-4")
            result = self.prepare(root, 3)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("fixture 01", result.stderr)

    def test_invalid_runs_rejected_before_evaluation(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run(
                [sys.executable, "-B", SCRIPTS / "run-forward-evals.py",
                 "--runs", "0", "--result-dir", tmp],
                capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 2)
            self.assertIn("--runs", result.stderr)
