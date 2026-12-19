#!/usr/bin/env python3
"""spotlight-index-audit spotlight_audit.py, build 2026-12-20.1. ASD-STE100.

macOS only. Read-only. Find which code, dependency, build and AI coding app
folders Spotlight indexes, count the indexed files in each with mdfind, and
sample the CPU of the Spotlight processes (mds, mds_stores, mdworker).
It never changes a setting, renames a folder, adds a marker file or touches
the index.

Usage: spotlight_audit.py [ROOT ...] [--cpu-seconds 60] [--depth 4] [--json]
  ROOT  code folders to search (default: none; app and cache folders are always checked)
  --cpu-seconds 0 skips the CPU sample
"""
import glob, json, os, re, subprocess, sys, time

BUILD = '2026-12-20.1'
# Matches every file: each file type is a kind of public.item. (kMDItemFSName == '*' gives 0: found on AB's Mac, 2026-12-20.)
ALL = "kMDItemContentTypeTree == 'public.item'"
HOME = os.path.expanduser('~')
HEAVY = {'node_modules', 'build', 'target', 'dist', '.gradle', '.venv', 'venv', 'Pods', 'DerivedData', '.next', '.turbo', '__pycache__'}
APP_DIRS = ['Library/Application Support/Claude', 'Library/Application Support/Code', 'Library/Application Support/Cursor',
            'Library/Application Support/Codex', 'Library/Application Support/ChatGPT', 'Library/Application Support/Antigravity',
            'Library/Application Support/Windsurf', 'Library/Application Support/T3 Code', 'Library/Application Support/JetBrains',
            'Library/Caches', 'Library/Developer', '.claude', '.codex', '.cursor', '.npm', '.gradle', '.m2', '.cache', '.t3',
            '.nvm', '.pub-cache', '.bun', '.yarn', '.local/share']
SPOT = re.compile(r'\b(mds|mds_stores|mdworker|mdworker_shared|corespotlightd|mdsync)\b')


def run(cmd, timeout=60):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.returncode, r.stdout.strip()
    except Exception as e:
        return 1, str(e)


def count(folder):
    rc, out = run(['mdfind', '-onlyin', folder, '-count', ALL], timeout=120)
    out = out.splitlines()[-1].strip() if out else ''
    return int(out) if rc == 0 and out.isdigit() else None


def sample_file(root):
    """A real file name in root, not in a hidden, dependency or build folder."""
    for d, dirs, files in os.walk(root):
        dirs[:] = sorted(x for x in dirs if not x.startswith('.') and x not in HEAVY)
        for f in sorted(files):
            if not f.startswith('.') and os.path.isfile(os.path.join(d, f)): return f
    return None


def self_check(root, n):
    """Stop when Spotlight finds a file by name in root but the count says 0."""
    f = sample_file(root)
    if not f or n: return None
    rc, out = run(['mdfind', '-onlyin', root, '-name', f])
    hits = [l for l in out.splitlines() if l.startswith('/')] if rc == 0 else []
    return f if hits else None


def candidates(roots, depth):
    found = []
    for rel in APP_DIRS:
        p = os.path.join(HOME, rel)
        if os.path.isdir(p): found.append(('app or cache', p))
    for root in roots:
        root = os.path.abspath(os.path.expanduser(root))
        if not os.path.isdir(root): continue
        found.append(('code root', root))
        base = root.rstrip('/').count('/')
        for d, dirs, _ in os.walk(root):
            if d.count('/') - base >= depth: dirs[:] = []; continue
            for x in list(dirs):
                if x in HEAVY:
                    found.append(('dependency or build', os.path.join(d, x))); dirs.remove(x)
                elif x == '.git':
                    dirs.remove(x)
                    rc, out = run(['git', '-C', d, 'worktree', 'list', '--porcelain'])
                    for line in out.splitlines() if rc == 0 else []:
                        w = line[9:] if line.startswith('worktree ') else ''
                        if w and os.path.abspath(w) != os.path.abspath(d) and os.path.isdir(w):
                            found.append(('git worktree', w))
                elif x.startswith('.'):
                    dirs.remove(x)
    seen, out = set(), []
    for kind, p in found:
        if p not in seen: seen.add(p); out.append((kind, p))
    return out


def cpu(seconds):
    if seconds <= 0: return None
    samples, step = [], 5
    for _ in range(max(1, seconds // step)):
        rc, out = run(['ps', '-A', '-o', '%cpu=,comm='])
        samples.append(sum(float(l.split(None, 1)[0]) for l in out.splitlines()
                           if l.strip() and SPOT.search(l.split(None, 1)[-1].rsplit('/', 1)[-1])))
        time.sleep(step)
    return round(sum(samples) / len(samples), 1)


def main():
    a = sys.argv[1:]
    if sys.platform != 'darwin' and not os.environ.get('SPOTLIGHT_AUDIT_TEST'): sys.exit('macOS only (mdfind).')
    secs = int(a[a.index('--cpu-seconds') + 1]) if '--cpu-seconds' in a else 60
    depth = int(a[a.index('--depth') + 1]) if '--depth' in a else 4
    skip = {'--cpu-seconds', '--depth'}
    roots = [x for i, x in enumerate(a) if not x.startswith('--') and (i == 0 or a[i - 1] not in skip)]
    _, status = run(['mdutil', '-s', '/'])
    rows = []
    for kind, p in candidates(roots, depth):
        n = count(p)
        if kind == 'code root':
            bad = self_check(p, n)
            if bad:
                sys.exit(f"STOP: count query is wrong. Spotlight finds '{bad}' in {p}, but the count is 0. "
                         "Do not use the results. Report this with your macOS version.")
        rows.append({'kind': kind, 'folder': p, 'indexed_files': n})
    _, apps = run(['mdfind', '-onlyin', '/Applications', '-count', "kMDItemContentType == 'com.apple.application-bundle'"])
    R = {'build': BUILD, 'spotlight_status': status, 'spotlight_cpu_percent_avg': cpu(secs),
         'applications_found': int(apps.splitlines()[-1]) if apps and apps.splitlines()[-1].strip().isdigit() else None,
         'folders': sorted([r for r in rows if r['indexed_files']], key=lambda r: -r['indexed_files']),
         'zero': [r['folder'] for r in rows if r['indexed_files'] == 0],
         'no_answer': [r['folder'] for r in rows if r['indexed_files'] is None]}
    if '--json' in a: print(json.dumps(R, indent=1)); return
    print(f"spotlight_audit.py {BUILD} · read-only · {R['spotlight_status'].splitlines()[-1] if R['spotlight_status'] else 'mdutil: no answer'}")
    if R['spotlight_cpu_percent_avg'] is not None: print(f"Spotlight processes, average CPU over {secs} s: {R['spotlight_cpu_percent_avg']}%")
    print(f"/Applications: {R['applications_found']} apps found by Spotlight (must stay above 0)\n")
    print('indexed files | kind                | folder')
    for r in R['folders']: print(f"{r['indexed_files']:>13,} | {r['kind']:<19} | {r['folder']}")
    print(f"\n{len(R['zero'])} checked folders show 0 indexed files.")
    if R['no_answer']:
        print(f"{len(R['no_answer'])} folders gave no answer (mdfind error or time limit); check them again:")
        for f in R['no_answer']: print('  ' + f)


if __name__ == '__main__':
    main()
