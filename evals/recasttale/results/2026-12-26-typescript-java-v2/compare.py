"""Compare two sets of saved results, counting lines from patches."""

import json
import sys
from pathlib import Path


def test_delta(path):
    added = removed = 0
    active = False
    for line in path.read_text(encoding="utf8").splitlines():
        if line.startswith("diff --git "):
            active = False
        elif line.startswith("+++ b/"):
            active = "/test/" in line
        elif active:
            added += line.startswith("+")
            removed += line.startswith("-")
    return added, removed


def summarize(path):
    data = json.loads((path / "metrics.json").read_text(encoding="utf8"))
    for enabled in (False, True):
        keys = [k for k, v in data.items() if v.get("skill") is enabled]
        assert len(keys) == 3
        print(
            path.name, "skill", enabled, "chars", sum(data[k]["report"] for k in keys)
        )
        for lang in ("ts", "java"):
            rows = [data[k][lang] for k in keys]
            changes = [
                test_delta(path / "candidates" / f"{k}-{lang}.patch") for k in keys
            ]
            for (added, _), row in zip(changes, rows):
                assert row["test_lines"] == added
                assert row["kills"] == sum(map(bool, row["detected"].values()))
            total = sum(row["kills"] for row in rows)
            baseline = data["base"][lang]
            extra = sum(
                bool(row["detected"][tag])
                for row in rows
                for tag, failures in baseline["detected"].items()
                if not failures
            )
            print(
                lang,
                "kills",
                total,
                "extra",
                extra,
                "tests",
                sum(row["tests"] - baseline["tests"] for row in rows),
                "+/-",
                [sum(n) for n in zip(*changes)],
            )
            for judge in (0, 1):
                bits = [row["judges"][judge] for row in rows]
                print(
                    "judge",
                    judge + 1,
                    sum(b.count("1") for b in bits),
                    "placement",
                    sum(b[2] == "1" for b in bits),
                )


if __name__ == "__main__":
    for directory in sys.argv[1:] or [Path(__file__).resolve().parent]:
        summarize(Path(directory))
