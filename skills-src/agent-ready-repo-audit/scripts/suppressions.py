#!/usr/bin/env python3
"""agent-ready-repo-audit suppressions.py, build 2026-12-19.1. ASD-STE100.

Read-only. Count the lint and type suppressions, skipped tests and workaround
markers in the files that git tracks, and the ones that commits added in the
last N days (agents copy what is new and near). Prints counts and the files
with the most hits. It changes nothing.

Usage: suppressions.py [REPO] [--days 90] [--top 5] [--json]
"""
import json, os, re, subprocess, sys
from collections import Counter, defaultdict

BUILD = '2026-12-19.1'
KINDS = [
    ('lint suppression', r'eslint-disable|biome-ignore|# ?noqa\b|pylint: ?disable|rubocop:disable|//\s*nolint|NOSONAR|@SuppressWarnings|#\[allow\(|swiftlint:disable|detekt|ktlint-disable'),
    ('type suppression', r'@ts-ignore|@ts-expect-error|@ts-nocheck|# type: ?ignore|\bas any\b|: any\b|@Suppress\("UNCHECKED|mypy: ?ignore|pyright: ?ignore'),
    ('skipped test', r'\b(it|test|describe)\.skip\(|\bx(it|describe)\(|@Disabled\b|@Ignore\b|pytest\.mark\.skip|@unittest\.skip|\bt\.Skip\('),
    ('coverage exclusion', r'istanbul ignore|c8 ignore|pragma: no cover|@Generated\b|coverage:ignore'),
    ('workaround marker', r'\b(TODO|FIXME|HACK|XXX|WORKAROUND)\b'),
]
RX = [(k, re.compile(p)) for k, p in KINDS]
SKIP = re.compile(r'(^|/)(node_modules|vendor|dist|build|target|\.venv|venv|Pods|\.gradle)/|\.(min\.js|lock|svg|png|jpe?g|gif|pdf|zip|jar)$|package-lock\.json$')


def git(repo, *a):
    r = subprocess.run(['git', '-C', repo] + list(a), capture_output=True, text=True, errors='replace')
    if r.returncode: sys.exit(r.stderr.strip() or 'git failed: is this a git repo?')
    return r.stdout


def main():
    a = sys.argv[1:]
    days = int(a[a.index('--days') + 1]) if '--days' in a else 90
    top = int(a[a.index('--top') + 1]) if '--top' in a else 5
    pos = [x for i, x in enumerate(a) if not x.startswith('--') and (i == 0 or a[i - 1] not in ('--days', '--top'))]
    repo = os.path.abspath(pos[0]) if pos else os.getcwd()
    files = [f for f in git(repo, 'ls-files').splitlines() if f and not SKIP.search(f)]
    now, per_file = Counter(), defaultdict(Counter)
    for f in files:
        p = os.path.join(repo, f)
        try:
            with open(p, 'rb') as fh:
                data = fh.read(2_000_000)
            if b'\0' in data[:4096]: continue
            text = data.decode('utf-8', 'replace')
        except OSError:
            continue
        for line in text.splitlines():
            for k, rx in RX:
                if rx.search(line): now[k] += 1; per_file[k][f] += 1
    added = Counter()
    log = git(repo, 'log', f'--since={days}.days', '-p', '-U0', '--no-color', '--format=@@@%h')
    cur = ''
    for line in log.splitlines():
        if line.startswith('+++ '): cur = line[6:] if line.startswith('+++ b/') else ''
        elif line.startswith('+') and not line.startswith('+++') and cur and not SKIP.search(cur):
            for k, rx in RX:
                if rx.search(line): added[k] += 1
    R = {'build': BUILD, 'repo': repo, 'files_scanned': len(files), 'days': days,
         'kinds': [{'kind': k, 'now': now[k], f'added_last_{days}_days': added[k],
                    'top_files': per_file[k].most_common(top)} for k, _ in KINDS]}
    if '--json' in a: print(json.dumps(R, indent=1)); return
    print(f"suppressions.py {BUILD} · {repo} · {len(files)} tracked text files · read-only")
    print(f"kind               | now  | added in the last {days} days | files with the most")
    for x in R['kinds']:
        tops = ', '.join(f'{f} ({n})' for f, n in x['top_files']) or '-'
        print(f"{x['kind']:<18} | {x['now']:>4} | {x[f'added_last_{days}_days']:>28} | {tops}")


if __name__ == '__main__':
    main()
