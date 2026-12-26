"""Replay saved candidates from a clean, local checkout."""

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from mutations import run

here = Path(__file__).resolve().parent
rev = "c403f9f4185e58090b904c1915345b9ba46d5a08"
py = [sys.executable, "-B"]


def cmd(*args):
    p = subprocess.run(args, capture_output=True, text=True, timeout=60)
    if p.returncode:
        raise RuntimeError(p.stdout[-500:] + p.stderr[-1000:])
    return p.stdout + p.stderr


def tests():
    out = cmd(*py, "-m", "unittest", "-q")
    assert "OK" in out
    return int(re.search(r"Ran (\d+) tests", out)[1])


def measure(base, key, ref):
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "repo"
        shutil.copytree(
            base, path, ignore=shutil.ignore_patterns(".git", "__pycache__")
        )
        before = Path.cwd()
        os.chdir(path)
        try:
            if key != "base":
                cmd(
                    "git",
                    "apply",
                    "--whitespace=error",
                    here / "candidates" / f"{key}.patch",
                )
            lint = subprocess.run(
                ["ruff", "check", "--no-cache", "--ignore", "F401", "src", "tests"],
                capture_output=True,
                text=True,
            )
            assert lint.returncode in (0, 1)
            cmd(*py, "setup.py", "-q", "bdist_wheel")
            assert len(list(Path("dist").glob("*.whl"))) == 1
            n = tests()
            obs = json.loads(cmd(*py, here / "observe.py"))
            assert obs.keys() == ref.keys()
            diffs = [k for k in ref if ref[k] != obs[k]]
            shutil.rmtree("src")
            shutil.copytree(base / "src", "src")
            assert tests() == n
            detected = run()
            return dict(
                wheel=True,
                lint=not lint.returncode,
                lint_log=lint.stdout,
                tests=n,
                diffs=diffs,
                detected=detected,
                kills=sum(map(bool, detected.values())),
            )
        finally:
            os.chdir(before)


if __name__ == "__main__":
    base = Path(sys.argv[1]).resolve()
    assert cmd("git", "-C", base, "rev-parse", "HEAD").strip() == rev
    assert not cmd("git", "-C", base, "status", "--porcelain").strip()
    tools = os.environ.get("PYTHONPATH", "")
    os.environ["PYTHONPATH"] = str(base / "src") + os.pathsep + tools
    ref = json.loads(cmd(*py, here / "observe.py"))
    os.environ["PYTHONPATH"] = "src" + os.pathsep + tools
    for key in sys.argv[2:] or ["base", *"ABCDEF"]:
        print(json.dumps({key: measure(base, key, ref)}), flush=True)
