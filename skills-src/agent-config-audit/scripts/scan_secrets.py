#!/usr/bin/env python3
"""agent-config-audit scan_secrets.py, build 2026-12-19.2. ASD-STE100.

Search files for secrets and report FILE, LINE and KIND only. It never prints
a secret value, not even a part of it.

Usage: scan_secrets.py PATH [PATH ...] [--max-mb N]
  PATH      a file or a folder (folders are searched; .git and node_modules are skipped)
  --max-mb  skip files larger than N MB (default 50)

In a git repo it also checks that .claude/settings.local.json and .env files
are ignored by git. Exit code: 0 no finding, 1 findings, 2 usage error.
"""
import os, re, subprocess, sys

sys.dont_write_bytecode = True  # no __pycache__ in the skill folder
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _secrets import RX  # noqa: E402  shared patterns
SKIP_DIRS = {'.git', 'node_modules', '.venv', 'venv', '__pycache__', '.gradle', 'target', 'build', 'dist'}
CHECK_IGNORED = re.compile(r'(^|/)(\.claude/settings\.local\.json|\.env(\.[^/]*)?)$')
EXAMPLE = re.compile(r'\.env\.(example|sample|template)$')

def files(paths):
    for p in paths:
        if os.path.isfile(p): yield p
        elif os.path.isdir(p):
            for root, dirs, fs in os.walk(p):
                dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
                for f in fs: yield os.path.join(root, f)

def is_text(path):
    try:
        with open(path, 'rb') as f: return b'\0' not in f.read(4096)
    except OSError: return False

def scan(path):
    """Yield (line number, kind). Never the value."""
    with open(path, encoding='utf-8', errors='replace') as f:
        for n, line in enumerate(f, 1):
            for kind, rx in RX:  # all kinds on the line, so a real key next to a signed URL is not hidden
                if rx.search(line): yield n, kind

def git_root(path):
    try:
        r = subprocess.run(['git', '-C', os.path.dirname(os.path.abspath(path)) or '.', 'rev-parse', '--show-toplevel'],
                           capture_output=True, text=True, timeout=10)
        return r.stdout.strip() if r.returncode == 0 else None
    except Exception: return None

def not_ignored(path):
    root = git_root(path)
    if not root: return False
    r = subprocess.run(['git', '-C', root, 'check-ignore', '-q', os.path.relpath(os.path.abspath(path), root)],
                       capture_output=True, timeout=10)
    return r.returncode != 0

def main():
    a = sys.argv[1:]
    max_mb = 50
    if '--max-mb' in a:
        i = a.index('--max-mb'); max_mb = float(a[i + 1]); del a[i:i + 2]
    paths = [os.path.expanduser(p) for p in a]
    if not paths: sys.exit(__doc__)
    found, skipped, unread, count = {}, [], [], 0
    for p in files(paths):
        count += 1
        try: size = os.path.getsize(p)
        except OSError: unread.append(p); continue
        if size > max_mb * 1024 * 1024: skipped.append(p); continue
        if not is_text(p): continue
        try:
            for n, kind in scan(p): found.setdefault(p, []).append((n, kind))
        except OSError: unread.append(p)
    unignored = [p for p in files(paths) if CHECK_IGNORED.search(p.replace(os.sep, '/'))
                 and not EXAMPLE.search(p) and not_ignored(p)]
    print(f'scan_secrets.py 2026-12-19.2: {count} files searched; values are never shown')
    for p, hits in sorted(found.items()):
        by_line = {}
        for n, k in hits: by_line.setdefault(n, []).append(k)
        shown = [f'line {n}: {", ".join(ks)}' for n, ks in list(by_line.items())[:10]]
        more = f'; and {len(by_line) - 10} more lines' if len(by_line) > 10 else ''
        print(f'- {p}: ' + '; '.join(shown) + more)
    for p in unignored: print(f'- NOT IGNORED BY GIT: {p} (add it to .gitignore; if git tracks it, remove it from the index and rotate its secrets)')
    for p in skipped: print(f'- not checked (larger than {max_mb:g} MB): {p}')
    for p in unread: print(f'- not checked (cannot read): {p}')
    if not found and not unignored: print('No finding.')
    sys.exit(1 if found or unignored else 0)

if __name__ == '__main__':
    main()
