"""Replay trusted fixtures only. Run from this directory with Python 3.10."""
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from check import BASE, ROOT, load, sources

# These exploratory variants always start from the same original code.
MUTATIONS = {
    "empty": ("dispatch", "msg is not None", "msg"),
    "cleanup": ("dispatch", "ctx.finish()", "pass"),
    "round": ("prices", 'Decimal("0.023")', 'Decimal("0.020")'),
    "free": ("prices", "fee = (amount", "fee = 0 if promo else (amount"),
    "ahead": ("consume", "done = True", "break"),
    "partial": ("consume", "done = True", "ack(count)\n            done = True"),
    "missing": ("stats", 'row.get("region", "?")', 'row.get("region") or "?"'),
    "zero": ("stats", "region = row", "if not row['count']:\n            continue\n        region = row"),
    "quota": ("quotas", "used < 15", "used <= 15"),
    "await": ("review", "await api.validate(payload)", "pass"),
    "channel": ("stats", 'row.get("channel", "?")', 'row.get("channel") or "?"'),
    "export": ("quotas", "def can_export(used):\n    return used < 15",
               "def can_export(used):\n    return used <= 15"),
    "no_wait": ("review", "await api.validate(payload)", "api.validate(payload)"),
}


def replay(folder, files):
    for name, content in files.items():
        if name.endswith(".py"):
            assert Path(name).name == name
            (folder / name).write_text(content, encoding="utf8")
    result = subprocess.run([sys.executable, "-I", "-B", "-c",
                             "import sys,unittest;sys.path.insert(0,'.');unittest.main(module=None,argv=['','discover'])"],
                            cwd=folder, capture_output=True, text=True, timeout=15)
    if "Ran 0 tests" in result.stderr or "Ran " not in result.stderr or "Failed to import test" in result.stderr:
        raise RuntimeError(result.stderr)
    return result.returncode == 0


class Trace:
    def __init__(self):
        self.calls = 0
        self.items = iter([1, None, 2])

    def __iter__(self):
        self.calls += 1
        return self

    def __next__(self):
        return next(self.items)


def iterations(files):
    events = Trace()
    load(files["consume.py"]).consume(events, lambda _: None, lambda _: None)
    return events.calls


def measure(key):
    original = sources(BASE)
    candidate = sources(ROOT / key)
    tests = {n: v for n, v in candidate.items() if n.startswith('test_')}
    hits = []
    with TemporaryDirectory() as temp:
        folder = Path(temp)
        assert replay(folder, candidate), key
        assert replay(folder, original | tests), key
        for label, (module, before, after) in MUTATIONS.items():
            name = module + ".py"
            assert before in original[name]
            changed = original[name].replace(before, after, 1)
            compile(changed, name, "exec")
            if not replay(folder, original | tests | {name: changed}):
                hits.append(label)
    return dict(detected=hits, iter_calls=iterations(candidate))


if __name__ == "__main__":
    assert iterations(sources(BASE)) == 1
    print(json.dumps({k: measure(k) for k in sys.argv[1:] or "ABCDEF"}, indent=2))
