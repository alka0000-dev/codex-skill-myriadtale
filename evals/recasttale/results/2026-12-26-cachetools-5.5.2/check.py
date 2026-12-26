"""Evaluate extra probes and Flake8 for existing candidate worktrees."""

import json
import os
from pathlib import Path
import subprocess
import sys

here = Path(__file__).resolve().parent
for key in sys.argv[1:] or ["base", *"ABCDEF"]:
    repo = Path(key) if key == "base" else Path(key) / "repo"
    cmd = [sys.executable, "-B"]
    env = dict(os.environ, PYTHONPATH="src")
    probe = subprocess.check_output(cmd + [here / "extra.py"], cwd=repo, env=env)
    lint = subprocess.run(
        cmd + ["-m", "flake8", "-j", "1", "src", "tests"],
        cwd=repo,
        text=True,
        capture_output=True,
    )
    assert lint.returncode in (0, 1) and not lint.stderr, lint.stderr
    print(
        json.dumps(
            {
                key: dict(
                    probe=json.loads(probe),
                    flake8=not lint.returncode,
                    issues=lint.stdout.splitlines(),
                )
            }
        ),
        flush=True,
    )
