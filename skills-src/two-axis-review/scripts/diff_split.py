#!/usr/bin/env python3
"""two-axis-review diff_split.py, build 2026-12-20.2. ASD-STE100.

Count the added and removed lines of a change, split into product code, test
code, docs and other files. Work that is not committed and untracked files
count too. Read-only (git diff --numstat). Works with git 2.23.

Usage: diff_split.py <fixed point>   (for example main, origin/main, HEAD~3)
"""
import os, re, subprocess, sys

TEST = re.compile(r'(^|/)(tests?|__tests__|spec|specs|e2e|testdata|fixtures)/|(_test|\.test|\.spec|Test|Tests|IT)\.[A-Za-z]+$|(^|/)test_[^/]+$')
DOCS = re.compile(r'\.(md|mdx|rst|txt|adoc)$|(^|/)docs?/', re.I)


def kind(path):
    if TEST.search(path): return 'test'
    if DOCS.search(path): return 'docs'
    if re.search(r'\.(lock|sum)$|package-lock\.json$|(^|/)(dist|build|vendor)/', path): return 'other'
    return 'product'


def git(*args, cwd=None):
    r = subprocess.run(['git', '-c', 'core.quotePath=false', *args], capture_output=True, text=True, errors='replace', cwd=cwd)
    if r.returncode: sys.exit(r.stderr.strip() or f'git {args[0]} failed')
    return r.stdout


def main():
    if len(sys.argv) != 2: sys.exit(__doc__)
    top = git('rev-parse', '--show-toplevel').strip()
    base = git('merge-base', sys.argv[1], 'HEAD').strip()
    tot = {}
    for line in git('diff', '--numstat', base, cwd=top).splitlines():
        a, d, path = line.split('\t', 2)
        k = kind(path.split(' => ')[-1].rstrip('}'))
        t = tot.setdefault(k, [0, 0, 0])
        t[0] += int(a) if a.isdigit() else 0; t[1] += int(d) if d.isdigit() else 0; t[2] += 1
    new = [p for p in git('ls-files', '--others', '--exclude-standard', '-z', cwd=top).split('\0') if p]
    for path in new:
        full = os.path.join(top, path)
        if os.path.islink(full) or not os.path.isfile(full): continue
        with open(full, 'rb') as f: data = f.read()
        t = tot.setdefault(kind(path), [0, 0, 0])
        t[0] += 0 if b'\0' in data[:8000] else len(data.splitlines()); t[2] += 1
    if not tot: sys.exit('No changes.')
    print(f'Changes since {sys.argv[1]}, {len(new)} untracked files included (diff_split.py 2026-12-20.2)')
    for k in ('product', 'test', 'docs', 'other'):
        if k in tot: print(f'- {k}: +{tot[k][0]} -{tot[k][1]} in {tot[k][2]} files')


if __name__ == '__main__':
    main()
