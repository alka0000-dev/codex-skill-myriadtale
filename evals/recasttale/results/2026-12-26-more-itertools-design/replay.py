"""Re-evaluate trusted patches with a local upstream clone and flit_core 3.12.0."""

import json
from audit import audit
import re
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
REV = "28ab73678adc39eacc2610bd67c1c4a37def6c28"
PY = [sys.executable, "-B"]


def cmd(cwd, *args):
    result = subprocess.run(
        args, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120
    )
    output = result.stdout.decode("utf8", "replace")
    if result.returncode:
        raise RuntimeError((args, output[-1800:]))
    return output


def observe(repo):
    return json.loads(cmd(repo, *PY, HERE / "observe.py"))


def mutations(repo):
    return {
        label: json.loads(values)
        for label, values in (
            line.split(" ", 1)
            for line in cmd(repo, *PY, HERE / "mutations.py").splitlines()
        )
    }


def replay(base, key, reference):
    with TemporaryDirectory() as tmp:
        repo = Path(tmp) / "repo"
        cmd(
            tmp,
            "git",
            "clone",
            "-q",
            "--no-local",
            "--no-checkout",
            str(base),
            str(repo),
        )
        cmd(repo, "git", "checkout", "-q", "--detach", REV)
        if key != "base":
            patch = HERE / "candidates" / f"{key}.patch"
            cmd(repo, "git", "apply", "--index", str(patch))
        cmd(repo, "git", "diff", "--cached", "--check")
        cmd(repo, *PY, "-m", "compileall", "-q", "more_itertools", "tests")
        cmd(repo, *PY, "-m", "flit_core.wheel")
        lint = subprocess.run(
            ["ruff", "check", "--no-cache", "more_itertools", "tests"],
            cwd=repo,
            capture_output=True,
            text=True,
        )
        assert lint.returncode in (0, 1), lint.stderr
        tests = cmd(repo, *PY, "-m", "unittest", "discover", "-s", "tests", "-q")
        summary = re.search(r"Ran (\d+) tests .*?\s+OK \(skipped=(\d+)\)", tests)
        assert summary, tests[-500:]
        current = observe(repo)
        diffs = {n: [reference[n], v] for n, v in current.items() if reference[n] != v}
        checks = audit(repo)
        stat = cmd(repo, "git", "diff", "--cached", "--numstat")
        # Revert only the disposable checkout's package, retaining the test delta.
        cmd(
            repo,
            "git",
            "restore",
            "--source=HEAD",
            "--staged",
            "--worktree",
            "more_itertools",
        )
        detected = mutations(repo)
        assert not detected["original"]
        return dict(
            audit=checks,
            tests=int(summary[1]),
            skipped=int(summary[2]),
            numstat=stat.splitlines(),
            diffs=diffs,
            detected=detected,
            wheel=True,
            lint=not lint.returncode,
            lint_log=lint.stdout,
            compile=True,
        )


if __name__ == "__main__":
    base = Path(sys.argv[1]).resolve()
    assert cmd(base, "git", "rev-parse", "HEAD").strip() == REV
    assert not cmd(base, "git", "status", "--porcelain").strip()
    reference = observe(base)
    for key in sys.argv[2:] or ["base", *"ABCDEF"]:
        print(json.dumps({key: replay(base, key, reference)}), flush=True)
