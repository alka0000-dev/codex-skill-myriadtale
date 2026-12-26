import json
import runpy
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]


class BlindReviewTests(unittest.TestCase):
    def test_review_copy_hides_condition_and_preserves_evidence(self):
        answers = [
            "`refinetale` に従い、状態を増やしません。",
            "RefineTaleの方針に従い、状態を増やしません。",
            "`$RefineTale`の観点では、状態を増やしません。",
            "I used RefineTale. 状態を増やしません。",
            "スキルなしで実施しました。状態を増やしません。",
            "状態を増やしません。",
        ]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "manifest.json").write_text('{"runs_per_condition": 3}', encoding="utf-8")
            originals = {}
            for index, answer in enumerate(answers):
                mode = "baseline" if index >= 3 else "refinetale"
                raw = root / "raw/behavior/01" / mode / f"run-{index % 3 + 1}"
                raw.mkdir(parents=True)
                originals[raw / "final.md"] = answer
                (raw / "final.md").write_text(answer, encoding="utf-8")
                (raw / "diff.patch").write_text("+code", encoding="utf-8")
                (raw / "verification.json").write_text(json.dumps({
                    "command": ["test"], "returncode": 0, "timed_out": False,
                    "stdout": "passed", "stderr": "",
                }), encoding="utf-8")
            for name in ("forward-holdout/scripts/prepare-forward-review.py",
                         "scripts/prepare-blind-review.py",
                         "holdout/scripts/prepare-holdout-review.py"):
                script = ROOT / name
                args = [str(script), "--result-dir", tmp]
                with self.subTest(name=name), patch.object(sys, "argv", args), patch.object(
                    sys, "path", [str(script.parent), *sys.path]
                ):
                    runpy.run_path(str(script), run_name="__main__")
                    packet = (root / "review/fixture-01/prompt.md").read_text(encoding="utf-8")
                    self.assertNotIn("refinetale", packet.lower())
                    self.assertNotIn("スキルなし", packet)
                    self.assertEqual(packet.count("状態を増やしません。"), 6)
                    if name.startswith("forward"):
                        self.assertEqual(packet.count("+code"), 6)
                    for path, answer in originals.items():
                        self.assertEqual(path.read_text(encoding="utf-8"), answer)


    def test_unknown_disclosure_blocks_grading(self):
        blind = runpy.run_path(str(ROOT / "scripts/blind_review.py"))["blind_answer"]
        for text in (".agents/skills/refinetale/SKILL.md", "Without the skill, I chose X"):
            with self.assertRaisesRegex(ValueError, "Condition disclosure"):
                blind(text)
