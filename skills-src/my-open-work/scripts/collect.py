#!/usr/bin/env python3
"""my-open-work collect.py, build 2026-12-19.1. ASD-STE100.

Read-only collector for the skill my-open-work. It reads the config, the
watched folders and (optional) GitHub with gh, and prints the open work.
It changes nothing: no write, no git fetch, commit or push, no gh write.

Usage: collect.py [--config PATH] [--since YYYY-MM-DD] [--json]
  --config  default $MY_OPEN_WORK_CONFIG or ~/.config/my-open-work/config.md
  --since   default: the date of the newest plan file, or 3 days ago
"""
import datetime as dt, fnmatch, glob, json, os, re, subprocess, sys

BUILD = '2026-12-19.1'
SECRET = re.compile(r'sk-ant-|\bsk-[A-Za-z0-9]{20,}|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_|\b(?:AKIA|ASIA)[0-9A-Z]{16}\b|'
                    r'-----BEGIN [A-Z ]*PRIVATE KEY|(?i:password|passwd|secret|api[_-]?key|token)\s*[:=]\s*\S{8,}')
HANDOFF = re.compile(r'^(HANDOFF.*|.*-HANDOFF.*)\.md$', re.I)
DECIDE = re.compile(r'Decide D-\d{8}-\d+|\b[A-Z]{2,3} decides\b|\bask the user\b', re.I)
REPLACED = re.compile(r'\b(replaced on|do not run this file|superseded)\b', re.I)
NEXT = re.compile(r'^#+\s*(next step|next steps|next|work for the next session)\b', re.I)
SKIP = {'.git', 'node_modules', '.venv', 'venv', '__pycache__', 'Claude outputs', 'sources'}
MAXDEPTH = 3


def clean(s, n=200):
    s = ' '.join(str(s).split())
    return '[line hidden: it looks like a secret]' if SECRET.search(s) else (s[:n] + ('...' if len(s) > n else ''))


def run(cmd, cwd=None, timeout=20):
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
        return r.returncode, r.stdout.strip()
    except Exception:
        return 1, ''


def config(path):
    c = {'watch': [], 'github': 'no', 'checklists': 'queue.md, TODO*.md, PENDING*.md', 'handoff_days': '14', 'plan_folder': ''}
    for line in open(path, encoding='utf-8'):
        m = re.match(r'^\s*([a-z_]+)\s*=\s*(.*?)\s*(#.*)?$', line)
        if not m: continue
        k, v = m.group(1), m.group(2)
        if k == 'watch': c['watch'].append(os.path.expanduser(v))
        else: c[k] = os.path.expanduser(v)
    c['checklists'] = [p.strip() for p in c['checklists'].split(',') if p.strip()]
    c['handoff_days'] = int(c['handoff_days'] or 14)
    return c


def walk(root):
    base = root.rstrip('/').count('/')
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP and not x.startswith('.')]
        if d.count('/') - base >= MAXDEPTH: dirs[:] = []
        yield d, files


def git_info(folder, since):
    rc, top = run(['git', '-C', folder, 'rev-parse', '--show-toplevel'])
    if rc: return None
    _, branch = run(['git', '-C', top, 'branch', '--show-current'])
    _, st = run(['git', '-C', top, 'status', '--porcelain'])
    rc, ahead = run(['git', '-C', top, 'rev-list', '--count', '@{u}..HEAD'])
    _, last = run(['git', '-C', top, 'log', '-1', '--format=%cs %h'])
    _, remote = run(['git', '-C', top, 'remote', 'get-url', 'origin'])
    _, recent = run(['git', '-C', top, 'log', f'--since={since}', '--format=%cs %h %s', '-n', '10'])
    return {'repo': top, 'branch': branch, 'uncommitted': len([l for l in st.splitlines() if l.strip()]),
            'unpushed': int(ahead) if rc == 0 and ahead.isdigit() else None, 'last_commit': last,
            'github': (re.search(r'github\.com[:/]([^/]+/[^/.]+)', remote or '') or [None, None])[1],
            'commits_since': [clean(l, 120) for l in recent.splitlines()]}


def handoff(path):
    title, status, nxt, decide, replaced, grab = '', '', '', 0, False, False
    try: lines = open(path, encoding='utf-8', errors='replace').read().splitlines()[:400]
    except OSError: return None
    for l in lines:
        if not title and l.startswith('# '): title = l[2:]
        if REPLACED.search(l): replaced = True
        m = re.match(r'^\s*(?:\*\*)?Status:?(?:\*\*)?\s*:?\s*(.+)', l)
        if m and not status: status = m.group(1)
        if DECIDE.search(l): decide += 1
        if grab and l.strip() and not l.startswith('#'): nxt, grab = l, False
        if NEXT.match(l) and not nxt: grab = True
    return {'file': path, 'title': clean(title, 120), 'status': clean(status, 60), 'next': clean(nxt),
            'decide_lines': decide, 'replaced': replaced,
            'changed': dt.datetime.fromtimestamp(os.path.getmtime(path)).strftime('%Y-%m-%d')}


def folder(root, c, since):
    out = {'folder': root, 'git': [], 'handoffs': [], 'work_orders': [], 'checklists': [], 'decide': [], 'workspaces': []}
    if not os.path.isdir(root): out['error'] = 'not found'; return out
    limit = dt.datetime.now().timestamp() - c['handoff_days'] * 86400
    repos = {}
    for d, files in walk(root):
        gi = git_info(d, since) if '.git' in os.listdir(d) or d == root else None
        if gi and gi['repo'] not in repos: repos[gi['repo']] = gi
        for f in files:
            p = os.path.join(d, f)
            in_handoffs = os.path.basename(d).lower() == 'handoffs'
            if f.endswith('.md') and (HANDOFF.match(f) or in_handoffs) and os.path.getmtime(p) >= limit:
                h = handoff(p)
                if h and not h['replaced']:
                    (out['work_orders'] if in_handoffs else out['handoffs']).append(h)
            if any(fnmatch.fnmatch(f, pat) for pat in c['checklists']):
                try:
                    for i, l in enumerate(open(p, encoding='utf-8', errors='replace'), 1):
                        if re.match(r'^\s*[-*]\s*\[ \]', l): out['checklists'].append(f'{p}:{i}: {clean(l)}')
                except OSError: pass
        if 'MISSION.md' in files:  # a learning workspace (teach-from-source): report its last activity
            newest = max((os.path.getmtime(os.path.join(dd, ff)) for dd, fs in walk(d) for ff in fs), default=0)
            out['workspaces'].append({'workspace': d, 'last_change': dt.datetime.fromtimestamp(newest).strftime('%Y-%m-%d')})
        if os.path.basename(d) == 'digests':
            days = sorted(x for x in files if re.match(r'\d{4}-\d{2}-\d{2}.*\.md$', x))
            if days:
                p = os.path.join(d, days[-1])
                for i, l in enumerate(open(p, encoding='utf-8', errors='replace'), 1):
                    if 'Decide D-' in l: out['decide'].append(f'{p}:{i}: {clean(l)}')
    out['git'] = list(repos.values())
    out['handoffs'].sort(key=lambda h: h['changed'], reverse=True)
    out['work_orders'].sort(key=lambda h: h['changed'], reverse=True)
    return out


def github(repos, since):
    rc, _ = run(['gh', 'auth', 'status'])
    if rc: return {'error': 'gh is missing or not signed in: GitHub was not checked'}
    def q(args):
        rc, o = run(['gh'] + args)
        try: return json.loads(o) if rc == 0 and o else []
        except ValueError: return []
    f = 'repository,number,title,updatedAt,url'
    g = {'my_prs': q(['search', 'prs', '--author=@me', '--state=open', '--json', f]),
         'review_requested': q(['search', 'prs', '--review-requested=@me', '--state=open', '--json', f]),
         'assigned_issues': q(['search', 'issues', '--assignee=@me', '--state=open', '--json', f]), 'failed_runs': []}
    for r in sorted({x for x in repos if x}):
        for run_ in q(['run', 'list', '-R', r, '--limit', '10', '--json', 'name,headBranch,conclusion,createdAt,url']):
            if run_.get('conclusion') == 'failure' and run_.get('createdAt', '') >= since:
                g['failed_runs'].append(dict(run_, repo=r))
    for k in ('my_prs', 'review_requested', 'assigned_issues'):
        g[k] = [{'repo': (x.get('repository') or {}).get('nameWithOwner'), 'number': x.get('number'),
                 'title': clean(x.get('title', ''), 120), 'updated': (x.get('updatedAt') or '')[:10], 'url': x.get('url')} for x in g[k]]
    return g


def text(R):
    o = [f"my-open-work collect.py {BUILD} · since {R['since']} · read-only"]
    for F in R['folders']:
        o.append(f"\n## {F['folder']}" + (f" ({F['error']})" if F.get('error') else ''))
        for g in F['git']:
            o.append(f"- git {g['repo']} [{g['branch']}]: {g['uncommitted']} uncommitted, "
                     f"{'?' if g['unpushed'] is None else g['unpushed']} unpushed, last commit {g['last_commit']}")
        for h in F['handoffs'][:15]:
            o.append(f"- handoff {h['file']} ({h['changed']}) status: {h['status'] or '-'} · next: {h['next'] or '-'}"
                     + (f" · {h['decide_lines']} decide lines" if h['decide_lines'] else ''))
        if F['work_orders']:
            o.append(f"- {len(F['work_orders'])} work orders in handoffs/ (changed in the last days); newest:")
            o += [f"  - {h['file']} ({h['changed']}) {h['title']}" for h in F['work_orders'][:10]]
        o += [f"- workspace {w['workspace']}: last change {w['last_change']}" for w in sorted(F['workspaces'], key=lambda w: w['last_change'], reverse=True)]
        o += [f"- open: {x}" for x in F['checklists'][:30]]
        o += [f"- {x}" for x in F['decide'][:10]]
    G = R.get('github')
    if G:
        o.append('\n## GitHub')
        if G.get('error'): o.append(f"- {G['error']}")
        else:
            for k, lab in (('review_requested', 'review requested'), ('my_prs', 'my open PR'), ('assigned_issues', 'assigned issue')):
                o += [f"- {lab}: {x['repo']}#{x['number']} {x['title']} ({x['updated']}) {x['url']}" for x in G[k]]
            o += [f"- failed CI: {x['repo']} {x.get('name')} on {x.get('headBranch')} ({x.get('createdAt', '')[:10]}) {x.get('url')}" for x in G['failed_runs']]
    return '\n'.join(o)


def main():
    a = sys.argv[1:]
    path = a[a.index('--config') + 1] if '--config' in a else (
        os.environ.get('MY_OPEN_WORK_CONFIG') or os.path.expanduser('~/.config/my-open-work/config.md'))
    if not os.path.exists(path): sys.exit(f'No config file: {path}. Do the setup step of the skill first.')
    c = config(path)
    since = a[a.index('--since') + 1] if '--since' in a else None
    if not since:
        plans = sorted(glob.glob(os.path.join(c['plan_folder'], '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9].md'))) if c['plan_folder'] else []
        since = os.path.basename(plans[-1])[:10] if plans else (dt.date.today() - dt.timedelta(days=3)).isoformat()
    R = {'build': BUILD, 'since': since, 'folders': [folder(w, c, since) for w in c['watch']]}
    if str(c['github']).lower() in ('yes', 'true', '1'):
        R['github'] = github([g['github'] for F in R['folders'] for g in F['git']], since)
    print(json.dumps(R, indent=1, ensure_ascii=False) if '--json' in a else text(R))


if __name__ == '__main__':
    main()
