"""Run with a clean TinyDB checkout at the recorded commit."""

from pathlib import Path
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

root = Path(__file__).resolve().parent
base = Path(sys.argv[1]).resolve()
assert (
    subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=base).strip()
    == b"10644a0e07ad180c5b756aba272ee6b0dbd12df8"
)
assert not subprocess.check_output(["git", "status", "--porcelain"], cwd=base)
mutants = {
    "list twice": (
        "database",
        "return set(self.storage.read() or {})",
        "self.storage.read()\n        return set(self.storage.read() or {})",
    ),
    "drop None writes": (
        "database",
        "if data is None:\n            return",
        "if data is None:\n            self.storage.write({})\n            return",
    ),
    "drop missing writes": (
        "database",
        "if name not in data:\n            return",
        "if name not in data:\n            self.storage.write(data)\n            return",
    ),
    "drop retains handle": ("database", "del self._tables[name]", "pass"),
    "read missing writes": (
        "table",
        "            table = tables[self.name]\n        except KeyError:",
        "            table = tables[self.name]\n        except KeyError:\n            self._storage.write(tables)",
    ),
    "read None writes": (
        "table",
        "if tables is None:\n            # The database is empty\n            return {}",
        "if tables is None:\n            self._storage.write({})\n            return {}",
    ),
    "read eager name": (
        "table",
        "# Retrieve the tables from the storage",
        "_ = self.name",
    ),
    "update twice": (
        "table",
        "raw_table = tables[self.name]",
        "self._storage.read()\n            raw_table = tables[self.name]",
    ),
    "update copy empty": (
        "table",
        "tables = self._storage.read()\n\n        if tables is None:\n            # The database is empty\n            tables = {}",
        "tables = self._storage.read() or {}",
    ),
    "update get": (
        "table",
        "raw_table = tables[self.name]",
        "raw_table = tables.get(self.name, {})",
    ),
    "update stale": ("table", "self.clear_cache()", "pass"),
    "update integer keys": ("table", "str(doc_id): doc", "doc_id: doc"),
    "close skips flush": (
        "middlewares",
        "# Flush potentially unwritten data\n        self.flush()",
        "pass",
    ),
}


def evaluate(k):
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp) / "repo"
        shutil.copytree(
            base,
            repo,
            ignore=shutil.ignore_patterns(".git", "__pycache__", ".pytest_cache"),
        )
        env = dict(
            os.environ, GIT_CEILING_DIRECTORIES=tmp, PYTEST_DISABLE_PLUGIN_AUTOLOAD="1"
        )

        def run(*cmd, allowed=(0,)):
            p = subprocess.run(
                cmd,
                cwd=repo,
                env=env,
                capture_output=True,
                encoding="utf8",
                errors="replace",
            )
            assert p.returncode in allowed, (k, cmd, p.stdout[-1500:], p.stderr[-500:])
            return p.stdout

        def py(*cmd, **opts):
            return run(sys.executable, "-B", "-X", "utf8", *cmd, **opts)

        def tests(*files):
            return py(
                "-m",
                "pytest",
                "-o",
                "addopts=",
                "-q",
                "-p",
                "no:cacheprovider",
                "--tb=line",
                *files,
                allowed=(0, 1),
            )

        r = {}
        files = []
        if k != "base":
            patch = root / "candidates" / f"{k}.patch"
            run("git", "apply", "--no-index", "--whitespace=error", patch)
            files = re.findall(
                r"^\+\+\+ b/(tests/.*\.py)$", patch.read_text("utf8"), re.M
            )
            assert files
        for part in ["tinydb", "tests"]:
            counts = [0, 0]
            for f in (repo / part).glob("*.py"):
                old = base / f.relative_to(repo)
                if f.read_text("utf8") == old.read_text("utf8"):
                    continue
                d = run("git", "diff", "--no-index", "--numstat", old, f, allowed=(1,))
                counts = [x + int(y) for x, y in zip(counts, d.split()[:2])]
            r[part] = counts
        r["lint"] = py(
            "-m", "pycodestyle", "tinydb", "tests", allowed=(0, 1)
        ).splitlines()
        r["wheel"] = py(
            "-c",
            "from poetry.core.masonry.api import build_wheel; print(build_wheel('../dist'))",
        ).strip()
        r["probes"] = json.loads(py("-c", (root / "probes.py").read_text("utf8")))

        r["extra"] = json.loads(py("-c", (root / "access.py").read_text("utf8")))

        def passed():
            s = tests()
            assert "failed" not in s and "passed" in s, s[-600:]
            return int(re.search(r"(\d+) passed", s)[1])

        r["passed"] = passed()
        shutil.copytree(base / "tinydb", repo / "tinydb", dirs_exist_ok=True)
        r["before"] = passed()
        r["fail"] = {}
        for m, (module, a, b) in mutants.items():
            if k != "base" and baseline["fail"][m]:
                continue
            p = repo / "tinydb" / (module + ".py")
            orig = p.read_text("utf8")
            assert orig.count(a) == 1, m
            p.write_text(orig.replace(a, b), "utf8")
            s = tests(*files)
            ids = re.findall(r"^FAILED (\S+)", s, re.M)
            assert "ERROR " not in s and (ids or "passed" in s), s[-600:]
            r["fail"][m] = ids
            p.write_text(orig, "utf8")
        print(k, r["passed"], sum(bool(v) for v in r["fail"].values()), flush=True)
        return r


def save(k, data):
    Path(f"{k}.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", "utf8"
    )


if __name__ == "__main__":
    keys = sys.argv[2:] or ["base", *"ABCDEF"]
    if "base" in keys:
        baseline = evaluate("base")
        save("base", baseline)
        keys.remove("base")
    else:
        baseline = json.loads(Path("base.json").read_text("utf8"))
    with ThreadPoolExecutor(3) as pool:
        for k, data in zip(keys, pool.map(evaluate, keys)):
            save(k, data)
