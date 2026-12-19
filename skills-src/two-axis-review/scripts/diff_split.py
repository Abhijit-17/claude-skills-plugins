#!/usr/bin/env python3
"""two-axis-review diff_split.py, build 2026-12-19.1. ASD-STE100.

Count the added and removed lines of a change, split into product code, test
code, docs and other files. Read-only (git diff --numstat).

Usage: diff_split.py <fixed point>   (for example main, origin/main, HEAD~3)
"""
import re, subprocess, sys

TEST = re.compile(r'(^|/)(tests?|__tests__|spec|specs|e2e|testdata|fixtures)/|(_test|\.test|\.spec|Test|Tests|IT)\.[A-Za-z]+$|(^|/)test_[^/]+$')
DOCS = re.compile(r'\.(md|mdx|rst|txt|adoc)$|(^|/)docs?/', re.I)


def kind(path):
    if TEST.search(path): return 'test'
    if DOCS.search(path): return 'docs'
    if re.search(r'\.(lock|sum)$|package-lock\.json$|(^|/)(dist|build|vendor)/', path): return 'other'
    return 'product'


def main():
    if len(sys.argv) != 2: sys.exit(__doc__)
    r = subprocess.run(['git', 'diff', '--numstat', f'{sys.argv[1]}...HEAD'], capture_output=True, text=True)
    if r.returncode: sys.exit(r.stderr.strip() or 'git diff failed')
    tot = {}
    for line in r.stdout.splitlines():
        a, d, path = line.split('\t', 2)
        k = kind(path.split(' => ')[-1].rstrip('}'))
        t = tot.setdefault(k, [0, 0, 0])
        t[0] += int(a) if a.isdigit() else 0; t[1] += int(d) if d.isdigit() else 0; t[2] += 1
    if not tot: sys.exit('The diff is empty.')
    print(f'Diff {sys.argv[1]}...HEAD (diff_split.py 2026-12-19.1)')
    for k in ('product', 'test', 'docs', 'other'):
        if k in tot: print(f'- {k}: +{tot[k][0]} -{tot[k][1]} in {tot[k][2]} files')


if __name__ == '__main__':
    main()
