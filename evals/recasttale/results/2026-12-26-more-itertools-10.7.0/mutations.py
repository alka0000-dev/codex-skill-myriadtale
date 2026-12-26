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
    'chunk_message': ('chunked', 'iterable is not divisible by n.', 'wrong size'),
    'slice_message': ('sliced', 'seq is not divisible by n.', 'wrong size'),
    'chunk_early': ('chunked', 'return iter(ret())', 'return iter(list(ret()))'),
    'slice_early': ('sliced', 'return iter(ret())', 'return iter(list(ret()))'),
    'one_extra': ('one', 'raise too_long or', 'next(iterator, None)\n            raise too_long or'),
    'only_extra': ('only', 'raise too_long or', 'next(iterator, None)\n            raise too_long or'),
    'split_pred': ('split_after', 'buf = list(it)', 'buf = list(it)\n                if buf:\n                    pred(buf[0])'),
    'sorted_eager': ('is_sorted', 'next(b, None)', 'next(b, None)\n    if key is not None:\n        a = iter(list(a))'),
    'nan': ('is_sorted', 'not any(map(lt, b, a))', 'all(map(lambda x,y: x <= y, a, b))'),
}
classes = 'ChunkedTests SlicedTests OneTests OnlyTests SplitAfterTest IsSortedTests'.split()


def run():
    sys.path.insert(0, str(Path.cwd()))
    import more_itertools as mi
    import more_itertools.more as module
    path = Path(module.__file__)
    src = path.read_text(encoding='utf8')
    if sys.argv[1] != 'original':
        name, old, new = variants[sys.argv[1]]
        node = next(n for n in ast.parse(src).body if getattr(n, 'name', '') == name)
        code = ast.get_source_segment(src, node)
        assert code.count(old) == 1
        exec(code.replace(old, new), vars(module))
        setattr(mi, name, getattr(module, name))
    names = ['tests.test_more.'+c for c in classes] + sys.argv[2:]
    suite = unittest.defaultTestLoader.loadTestsFromNames(names)
    result = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
    bad = [t.id() for t, _ in result.errors + result.failures]
    assert not any('_FailedTest' in s for s in bad), bad
    print(json.dumps(bad))


if __name__ == '__main__':
    if len(sys.argv) > 1:
        run()
    else:
        extra = json.loads(Path('../extra.json').read_text()) if Path('../extra.json').is_file() else []
        for label in ['original', *variants]:
            proc = subprocess.check_output([sys.executable, '-B', __file__, label, *extra], timeout=20)
            print(label, proc.decode().strip())
