"""Run with a clean 28ab736 checkout plus one candidate's test changes."""

import ast
import io
import json
import subprocess
import sys
import unittest
from pathlib import Path

# Each change targets the unmodified upstream implementation, in memory.
variants = {
    "chunk_message": ("chunked", "iterable is not divisible by n.", "wrong size"),
    "slice_message": ("sliced", "seq is not divisible by n.", "wrong size"),
    "chunk_early": ("chunked", "return iter(ret())", "return iter(list(ret()))"),
    "slice_early": ("sliced", "return iter(ret())", "return iter(list(ret()))"),
    "one_extra": (
        "one",
        "raise too_long or",
        "next(iterator, None)\n            raise too_long or",
    ),
    "only_extra": (
        "only",
        "raise too_long or",
        "next(iterator, None)\n            raise too_long or",
    ),
    "split_pred": (
        "split_after",
        "buf = list(it)",
        "buf = list(it)\n                if buf:\n                    pred(buf[0])",
    ),
    "sorted_eager": (
        "is_sorted",
        "next(b, None)",
        "next(b, None)\n    if key is not None:\n        a = iter(list(a))",
    ),
    "nan_only": (
        "is_sorted",
        "not any(map(lt, b, a))",
        "not any(map(lambda x,y: (isinstance(x,float) and x!=x) or (isinstance(y,float) and y!=y) or lt(x,y), b, a))",
    ),
    "none_late": (
        "chunked",
        "raise ValueError('n must not be None when using strict mode.')",
        "def fail():\n                raise ValueError('n must not be None when using strict mode.')\n                yield\n            return fail()",
    ),
    "nan": (
        "is_sorted",
        "not any(map(lt, b, a))",
        "all(map(lambda x,y: x <= y, a, b))",
    ),
}
for fn in (
    "nth_product",
    "nth_permutation",
    "nth_combination",
    "nth_combination_with_replacement",
):
    variants[fn] = (
        fn,
        "index += c",
        "index += c\n        if index == 0:\n            raise IndexError",
    )
classes = "ChunkedTests SlicedTests OneTests OnlyTests SplitAfterTest IsSortedTests NthProductTests NthCombinationWithReplacementTests".split()


def run():
    sys.path.insert(0, str(Path.cwd()))
    import more_itertools as mi
    import more_itertools.more as module

    if sys.argv[1] in ("nth_combination",):
        import more_itertools.recipes as module
    path = Path(module.__file__)
    src = path.read_text(encoding="utf8")
    if sys.argv[1] != "original":
        name, old, new = variants[sys.argv[1]]
        node = next(n for n in ast.parse(src).body if getattr(n, "name", "") == name)
        code = ast.get_source_segment(src, node)
        assert code.count(old) == 1
        exec(code.replace(old, new), vars(module))
        setattr(mi, name, getattr(module, name))
    names = ["tests.test_more." + c for c in classes] + [
        "tests.test_recipes.NthCombinationTests",
        "tests.test_recipes.NthPermutationTests",
        *sys.argv[2:],
    ]
    suite = unittest.defaultTestLoader.loadTestsFromNames(names)
    result = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
    bad = [t.id() for t, _ in result.errors + result.failures]
    assert not any("_FailedTest" in s for s in bad), bad
    print(json.dumps(bad))


if __name__ == "__main__":
    if len(sys.argv) > 1:
        run()
    else:
        extra = []
        for f in Path("tests").glob("test*.py"):
            old = subprocess.check_output(["git", "show", "HEAD:" + f.as_posix()])
            known = {
                node.name
                for node in ast.parse(old).body
                if isinstance(node, ast.ClassDef)
            }
            for node in ast.parse(f.read_text(encoding="utf8")).body:
                if isinstance(node, ast.ClassDef) and node.name not in known:
                    extra.append("tests." + f.stem + "." + node.name)
        for label in ["original", *variants]:
            proc = subprocess.check_output(
                [sys.executable, "-B", __file__, label, *extra], timeout=20
            )
            print(label, proc.decode().strip())
