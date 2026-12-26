"""Run only on a temporary copy of upstream with the candidate tests."""

from pathlib import Path
import json
import subprocess
import sys


def variants():
    for suffix in ["", "_info"]:
        for locked in [True, False]:
            name = ("_cached_locked" if locked else "_cached_unlocked") + suffix
            if locked:
                change = (
                    "return cache.setdefault(k, v)",
                    "cache.setdefault(k, v)\n                return v",
                )
            else:
                change = ("cache[k] = v", "return cache.setdefault(k, v)")
            yield name + "/race", "_decorators", name, *change
            yield (
                name + "/reject",
                "_decorators",
                name,
                "except ValueError:",
                "except OverflowError:",
            )
    for cls in ["TTLCache", "TLRUCache"]:
        yield cls + "/message", "__init__", cls + ".popitem", "%s is empty", "%s empty"
        yield cls + "/expire", "__init__", cls + ".popitem", "self.expire(time)", "pass"
    for name in ["fifo_cache", "lfu_cache", "lru_cache"]:
        yield name + "/direct", "func", name, "(128), 128", "(127), 127"
        yield (
            name + "/typed",
            "func",
            name,
            "_cache({}, None, typed)",
            "_cache({}, None, False)",
        )


def run():
    import ast

    detected = {}
    for label, mod, scope, old, new in variants():
        p = Path("src/cachetools", mod + ".py")
        original = p.read_bytes()
        src = original.decode()
        node = ast.parse(src)
        for part in scope.split("."):
            node = next(n for n in node.body if getattr(n, "name", None) == part)
        block = ast.get_source_segment(src, node)
        assert block.count(old) == 1 and src.count(block) == 1
        try:
            changed = src.replace(block, block.replace(old, new))
            compile(changed, str(p), "exec")
            p.write_bytes(changed.encode())
            proc = subprocess.run(
                [sys.executable, "-B", "-m", "unittest", "-q"],
                capture_output=True,
                text=True,
                timeout=10,
            )
            bad = [
                line
                for line in proc.stderr.splitlines()
                if line.startswith(("FAIL:", "ERROR:"))
            ]
            assert (
                proc.returncode == 0 or bad
            ) and "FailedTest" not in proc.stderr, proc.stderr
            detected[label] = bad
        finally:
            p.write_bytes(original)
    assert len(detected) == 18
    return detected


if __name__ == "__main__":
    print(json.dumps(run()))
