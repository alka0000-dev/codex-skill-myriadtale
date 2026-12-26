"""Compare saved candidates with their own inputs, under Python 3.10."""
import difflib
import json
import sys

import check
import extended
import probe


def score(k):
    repeat = k in 'ABCDEFMNO'
    original = extended.files('inputs' if repeat else 'new')
    delta = extended.files(k)
    tests = [s for n, s in delta.items() if n.startswith('test_')]
    changes = [line for n, old in original.items() if n in delta and n.endswith('.py')
               for line in difflib.ndiff(old.splitlines(), delta[n].splitlines())]
    data = dict(added=sum(s.startswith('+ ') for s in changes),
                removed=sum(s.startswith('- ') for s in changes),
                test_lines=sum(len(t.splitlines()) for t in tests),
                chars=len(delta['report.md'].strip()))
    if repeat:
        outcomes = check.evaluate(check.ROOT / k)
        data['failed'] = {n:d['failed'] for n,d in outcomes.items() if d['failed']}
        details = probe.measure(k) if tests else dict(detected=[],iter_calls=probe.iterations(original | delta))
        data.update(details)
        data['hits'] = len(set(details['detected']) - {'quota','await','export','no_wait'})
    else:
        data.update(extended.measure(k))
        data['hits'] = len(data['detected'])
    return data


if __name__ == '__main__':
    print(json.dumps({k:score(k) for k in sys.argv[1:] or 'ABCDEFGHIJKLMNOPQR'},indent=2))
