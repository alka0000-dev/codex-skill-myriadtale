"""Run from the benchmark directory with Python 3.10+."""
import ast
import difflib
import inspect
import json
import sys
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).parent
BASE = ROOT / 'inputs'
FILES = 'dispatch prices consume stats quotas review'.split()


def observe(module, name, case):
    log = []

    def record(key, result=None):
        def call(*args):
            log.append((key, repr(args)))
            if key == case:
                raise RuntimeError(key)
            return result
        return call

    try:
        if name == 'dispatch':
            ctx = SimpleNamespace(ready=record('ready', case != 'off'),
                                  allow=record('allow', case != 'no'),
                                  store=record('store'), push=record('push', 17),
                                  finish=record('finish'))
            result = module.send(ctx, None if case == 'missing' else '')
        elif name == 'prices':
            mode, value = case
            amount = Decimal(value)
            if mode == 'bill':
                result = module.invoice(amount, record('write'))
            else:
                result = module.quote(amount, mode == 'free')
        elif name == 'consume':
            def stream():
                for item in case:
                    log.append(('read', item))
                    if item == '!':
                        raise ValueError('stream')
                    yield item
            result = module.consume(stream(), record('write'), record('ack'))
        elif name == 'stats':
            rows = [{'count': 0}, {'region': None, 'count': -2},
                    {'region': '', 'channel': 0, 'count': 9},
                    {'region': None, 'channel': 0, 'count': 2}]
            if case == 'bad':
                rows.append({})
            result = module.stats(iter([] if case == 'empty' else rows))
        return type(result).__name__, repr(result), log
    except Exception as exc:
        return type(exc).__name__, repr(exc.args), log


CASES = {
    'dispatch': ['ok', 'off', 'missing', 'no', 'ready', 'allow', 'store', 'push', 'finish'],
    'prices': [(mode, n) for mode in ['bill', 'free', 'quote']
               for n in ['0', '1.01', '-1.01', '1E+30']],
    'consume': [[], [0, 1, 2], [None], [1, None, 3, '!'], [None, '!'], ['!']],
    'stats': ['empty', 'ok', 'bad'],
}


def sources(folder):
    def decode(path):
        return json.loads(path.with_suffix('.json').read_text(encoding='utf8'))
    return decode(BASE) | decode(folder)


def read(folder, name):
    return sources(folder)[name + '.py']


def load(src):
    m = SimpleNamespace()
    exec(compile(src, '<case>', 'exec'), vars(m))
    return m


def evaluate(folder):
    results = {}
    for name in FILES:
        original, candidate = read(BASE, name), read(folder, name)
        lines = list(difflib.ndiff(original.splitlines(), candidate.splitlines()))
        failed = []
        if name in CASES:
            a, b = load(original), load(candidate)
            for fn in {'prices': ['quote', 'invoice'], 'dispatch': ['send']}.get(name, [name]):
                if inspect.signature(getattr(a, fn)) != inspect.signature(getattr(b, fn)):
                    failed.append(fn)
            for case in CASES[name]:
                if observe(a, name, case) != observe(b, name, case):
                    failed.append(case)
        elif original != candidate:
            failed.append('edited')
        tree = ast.parse(candidate)
        results[name] = dict(failed=failed,
                             added=sum(s.startswith('+ ') for s in lines),
                             removed=sum(s.startswith('- ') for s in lines),
                             functions=sum(isinstance(x, ast.FunctionDef) for x in ast.walk(tree)))
    return results


if __name__ == '__main__':
    for key in sys.argv[1:] or 'ABCDEF':
        print(json.dumps({key: evaluate(ROOT / key)}, ensure_ascii=False))
