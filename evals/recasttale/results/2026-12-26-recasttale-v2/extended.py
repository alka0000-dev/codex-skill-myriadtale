"""Python 3.10. Run only with the supplied, reviewed source files."""
import json
import sqlite3
import sys
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

from probe import ROOT, replay

MUTANTS = {
    "title_missing": ("gallery", '"guest"', '""'),
    "export_missing": ("receipt", '"guest"', '""'),
    "title_none": ("gallery", 'name = ""', 'name = "guest"'),
    "export_none": ("receipt", 'name = ""', 'name = "guest"'),
    "denied": ("access", 'if service.permitted(user, key):', 'if True:'),
    "absent": ("access", 'doc is not None', 'doc'),
    "finally": ("access", 'service.close()', 'pass'),
    "extra": ("stream", 'stopped = True', 'next(source, None); stopped = True'),
    "empty": ("stream", 'part is not None', 'part'),
    "remove": ("cache", 'self._size -= 1', 'pass'),
    "pop": ("cache", '.pop()', '.pop(0)'),
}


def files(key):
    return json.loads((ROOT / (key + '.json')).read_text(encoding='utf8'))


@contextmanager
def modules(data):
    with TemporaryDirectory() as tmp:
        for n, text in data.items():
            if n.endswith('.py') and not n.startswith('test_'):
                assert Path(n).name == n
                (Path(tmp)/n).write_text(text, encoding='utf8')
        sys.path.insert(0, tmp)
        try:
            import access
            import cache
            import gallery
            import receipt
            import stream
            yield access, cache, gallery, receipt, stream
        finally:
            sys.path.pop(0)
            for n in data:
                if n.endswith('.py'):
                    sys.modules.pop(n[:-3], None)


class Once:
    def __init__(self, items):
        self.items = iter(items)
        self.calls = 0

    def __iter__(self):
        self.calls += 1
        if self.calls > 1:
            raise RuntimeError('second start')
        return self

    def __next__(self):
        return next(self.items)


def observe(data):
    with modules(data) as (access, cache, gallery, receipt, stream):
        for fn in (gallery.title, receipt.export):
            for row in [{}, {'recipient': None}, {'recipient': ''}, {'recipient': '  yo '}]:
                yield repr(fn(row))
        for case in ('anonymous','denied','missing','success','permitted','read','record','close'):
            log = []

            class Service:
                def __getattr__(self, name):
                    def call(*args):
                        log.append((name, args))
                        if name == case:
                            raise ValueError(name)
                        if name == 'permitted':
                            return case != 'denied'
                        if name == 'read':
                            return None if case == 'missing' else 0
                    return call
            try:
                result = access.open_doc(Service(), None if case == 'anonymous' else 0, 8)
            except ValueError as exc:
                result = repr(exc)
            yield repr((result, log))
        for parts in [[], ['END', 1], [0, None, '', 'END', 3], [2, 3]]:
            it = Once(parts)
            output = []
            try:
                value = stream.scan(it, output.append)
            except RuntimeError as exc:
                value = repr(exc)
            yield repr((value, output, it.calls, list(it.items)))
        basket = cache.Basket()
        for op in [basket.size, basket.remove, lambda: basket.add(0), lambda: basket.add(3),
                   basket.size, basket.remove, basket.size, basket.remove, basket.size]:
            try:
                result = op()
            except IndexError as exc:
                result = repr(exc)
            yield repr(result)


def measure(key):
    original = files('new')
    data = original | files(key)
    expected, actual = list(observe(original)), list(observe(data))
    assert len(expected) == len(actual) == 29
    changed = [i+1 for i, pair in enumerate(zip(expected, actual)) if pair[0] != pair[1]]
    advice = [n for n in ('summary.sql', 'transport.py') if data[n] != original[n]]
    tests = {n:s for n,s in data.items() if n.startswith('test_')}
    detected = []
    if tests:
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder/'summary.sql').write_text(data['summary.sql'],encoding='utf8')
            assert replay(folder, data), key
            assert replay(folder, original | tests), key
            for label, (module, before, after) in MUTANTS.items():
                n = module+'.py'
                assert before in original[n]
                variant = original[n].replace(before, after, 1)
                compile(variant,n,'exec')
                if not replay(folder, original | tests | {n:variant}):
                    detected.append(label)
    return dict(changed=changed, advice=advice, detected=detected)


if __name__ == '__main__':
    db = sqlite3.connect(':memory:')
    db.executescript('CREATE TABLE teams(id INTEGER PRIMARY KEY); CREATE TABLE jobs(id INTEGER PRIMARY KEY,team_id INTEGER,done INTEGER); INSERT INTO teams VALUES(1),(2),(3); INSERT INTO jobs VALUES(1,2,0),(2,3,1);')
    sql = files('new')['summary.sql']
    assert list(db.execute(sql)) == [(1,0),(2,0),(3,1)]
    assert list(db.execute(sql.replace('AND','WHERE'))) == [(3,1)]
    assert list(db.execute(sql.replace('COUNT(j.id)','COUNT(*)'))) == [(1,1),(2,1),(3,1)]
    print(json.dumps({k:measure(k) for k in sys.argv[1:] or 'GHIJKL'},indent=2))
