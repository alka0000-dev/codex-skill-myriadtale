"""From a checkout: python -B path/to/observe.py. Uses only the local package."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
import more_itertools as mi  # noqa: E402

data = {}


class Source:
    def __init__(self, items):
        self.items = iter(items)
        self.log = []

    def __iter__(self):
        self.log.append("iter")
        return self

    def __next__(self):
        self.log.append("next")
        return next(self.items)


def capture(name, source, run):
    steps = []
    try:
        run(steps)
    except Exception as e:
        steps.append([type(e).__name__, str(e)])
    data[name] = [steps, source.log]


def chunks(name, fn, size, strict, items):
    src = Source(items)

    def run(log):
        result = fn(src if name == 'chunked' else items, size, strict=strict)
        log.append(['created', src.log.copy()])
        for item in result:
            log.append([item, src.log.copy()])
        log.append('done')
    capture(f'{name}/{size}/{strict}/{len(items)}', src, run)


def single(name, fn, items, custom):
    src = Source(items)

    class Odd:
        def __repr__(self):
            src.log.append('repr')
            return 'odd'

    if items == ['odd']:
        src.items = iter([Odd(), 1, 2])

    def run(log):
        kw = {}
        if custom:
            kw['too_long'] = RuntimeError('over')
            if name == 'only':
                kw['default'] = 0
            else:
                kw['too_short'] = LookupError('under')
        log.append(fn(src, **kw))
    capture(f'{name}/{items}/{custom}', src, run)


def split(items, limit):
    src = Source(items)

    def predicate(x):
        src.log.append(['pred', x])
        if x == 9:
            raise LookupError('pred')
        return x == 1

    def run(log):
        for part in mi.split_after(src, predicate, maxsplit=limit):
            log.append([part, src.log.copy()])
        log.append('done')
    capture(f'split_after/{items}/{limit}', src, run)


def ordered(items, reverse, strict):
    src = Source(items)

    def key(x):
        src.log.append(['key', str(x)])
        if x == 9:
            raise TypeError('key')
        return x

    def run(log):
        log.append(mi.is_sorted(src, key=key, reverse=reverse, strict=strict))
    capture(f'is_sorted/{items}/{reverse}/{strict}', src, run)


for func in [mi.chunked, mi.sliced]:
    for n in [None, 0, 2]:
        for flag in [True, False]:
            for values in [[], [0, 1], [1, 2, 3]]:
                chunks(func.__name__, func, n, flag, values)
for func in [mi.one, mi.only]:
    for values in [[], [None], [False], [1, 2, 3], ['odd']]:
        for flag in [True, False]:
            single(func.__name__, func, values, flag)
for values in [[], [1], [0, 1, 1, 2], [1, 2, 9], [0, 0]]:
    for limit in [-1, 0, 1, 2]:
        split(values, limit)
for values in [[], [0], [1, 1], [2, 1, 9], [1, 2, 9], [0, float('nan'), 1]]:
    for rev in [True, False]:
        for flag in [True, False]:
            ordered(values, rev, flag)
assert len(data) == 100
print(json.dumps(data, sort_keys=True))
