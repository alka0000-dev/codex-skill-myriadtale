"""Run on the original and candidate worktrees. Coverage data is temporary."""
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


def audit(repo):
    with TemporaryDirectory() as tmp:
        def run(*args):
            p = subprocess.run(args, cwd=repo, stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT, timeout=100)
            out = p.stdout.decode('utf8', 'replace')
            if p.returncode:
                raise RuntimeError(out[-1000:])
            return out

        py = [sys.executable, '-B', '-m']
        run('ruff', 'format', '--check', '--no-cache', 'more_itertools', 'tests')
        run(*py, 'mypy.stubtest', 'more_itertools.more', 'more_itertools.recipes')
        db = str(Path(tmp) / 'cov')
        run(*py, 'coverage', 'run', '--data-file='+db, '--include=more_itertools/*.py',
            '-m', 'unittest', '-q')
        result = json.loads(run(*py, 'coverage', 'json', '--data-file='+db, '-o', '-'))
        return dict(stubtest=True, formatted=True, coverage=result['totals']['percent_covered'],
                    missing={n:d['missing_lines'] for n,d in result['files'].items()})


if __name__ == '__main__':
    for key in sys.argv[1:]:
        print(json.dumps({key:audit(Path(key) if key == 'base' else Path(key)/'repo')}),flush=True)
