#!/usr/bin/env python3
"""merge-risk-score regrets.py, build 2026-12-19.1. ASD-STE100.

Read-only. List the merged changes on the main branch (its first-parent line)
since a date, mark each as agent or human, find the regrets (reverts and fixes)
traced to each change, and print the regret-free merge rate.

Usage: regrets.py --since YYYY-MM-DD [--branch main] [--window 14]
                  [--agent-rule REGEX] [--human-rule REGEX] [--json]
  --agent-rule  default: a Co-Authored-By line for Claude or Codex, a [bot] author, or a branch claude/ or codex/
  --human-rule  if given, a change that matches neither rule is "unknown";
                if not given, every change that is not agent counts as human
Certain regret: a revert of the change, or a fix that names its commit or PR.
Probable regret: a fix in the window that changes a file of the change.
"""
import datetime as dt, json, re, subprocess, sys

BUILD = '2026-12-19.1'
KIND = re.compile(r'^(feat|fix|docs|refactor|test|tests|chore|perf|build|ci|style)(\([^)]*\))?!?:', re.I)
FIX = re.compile(r'^(fix|hotfix)(\([^)]*\))?!?:|\b(hot ?fix|fix(es|ed)?)\b', re.I)
DOCS = re.compile(r'\.(md|txt|rst)$|(^|/)docs?/', re.I)
SEP, END = '\x1f', '\x1e'


def git(*a):
    r = subprocess.run(['git'] + list(a), capture_output=True, text=True)
    if r.returncode: sys.exit(r.stderr.strip() or f'git {a[0]} failed')
    return r.stdout


def arg(a, k, d=None):
    return a[a.index(k) + 1] if k in a else d


def commits(branch, since):
    out = git('log', '--first-parent', branch, f'--since={since}', f'--format=%H{SEP}%cI{SEP}%an{SEP}%ae{SEP}%s{SEP}%b{END}')
    res = []
    for rec in out.split(END):
        rec = rec.strip('\n')
        if not rec: continue
        h, date, an, ae, s, b = (rec.split(SEP) + [''] * 6)[:6]
        files = [f for f in git('diff-tree', '--no-commit-id', '--name-only', '-r', '-m', '--first-parent', h).splitlines() if f]
        m = re.search(r'Merge pull request #(\d+) from (\S+)', s) or re.search(r'\(#(\d+)\)\s*$', s)
        pr = m.group(1) if m else None
        br = m.group(2).split('/', 1)[-1] if m and m.lastindex == 2 else ''
        title = b.strip().splitlines()[0] if s.startswith('Merge pull request') and b.strip() else s
        res.append({'sha': h, 'date': dt.datetime.fromisoformat(date), 'author': an, 'email': ae, 'subject': s,
                    'title': title, 'body': b, 'files': files, 'pr': pr, 'branch': br})
    return sorted(res, key=lambda c: c['date'])


def main():
    a = sys.argv[1:]
    since = arg(a, '--since')
    if not since: sys.exit(__doc__)
    branch, window = arg(a, '--branch', 'main'), int(arg(a, '--window', '14'))
    agent = re.compile(arg(a, '--agent-rule', r'Co-Authored-By:\s*(Claude|Codex)|\[bot\]|^(claude|codex)/'), re.I | re.M)
    hr = arg(a, '--human-rule'); human = re.compile(hr, re.I | re.M) if hr else None
    allc = commits(branch, since)
    if not allc: sys.exit(f'No commits on {branch} since {since}.')
    now = dt.datetime.now(allc[-1]['date'].tzinfo)
    cut = now - dt.timedelta(days=window)
    merged = [c for c in allc if c['date'] <= cut]
    for c in allc:
        text = '\n'.join([c['author'], c['email'], c['branch'], c['subject'], c['body']])
        c['group'] = 'agent' if agent.search(text) else ('human' if not human or human.search(text) else 'unknown')
        k = KIND.match(c['title']); c['kind'] = k.group(1).lower().replace('tests', 'test') if k else 'other'
        c['regrets'] = []
    by_sha = {c['sha']: c for c in allc}
    def owner(sha):  # the first merged change that contains this commit
        if sha in by_sha: return by_sha[sha]
        for c in allc:
            if subprocess.run(['git', 'merge-base', '--is-ancestor', sha, c['sha']], capture_output=True).returncode == 0: return c
        return None
    for r in allc:
        txt = r['subject'] + '\n' + r['body']
        t = None
        m = re.search(r'This reverts commit ([0-9a-f]{7,40})', txt)
        if m: t = owner(m.group(1)); why = 'revert'
        if not t and r['title'].startswith('Revert "'):
            subj = r['title'][8:].rstrip('"'); t = next((c for c in allc if c['title'] == subj and c is not r), None); why = 'revert'
        if not t and FIX.search(r['title']):
            for c in allc:
                if c is r or c['date'] >= r['date']: continue
                if re.search(r'\b' + c['sha'][:7], txt) or (c['pr'] and re.search(rf'#{c["pr"]}\b', txt)):
                    t, why = c, 'fix names it'
        if t and t is not r:
            t['regrets'].append({'by': r['sha'][:9], 'subject': r['title'][:80], 'how': why, 'sure': 'certain'}); continue
        if FIX.search(r['title']):
            code = {f for f in r['files'] if not DOCS.search(f)}
            for c in reversed([c for c in allc if c['date'] < r['date'] and (r['date'] - c['date']).days <= window and c is not r]):
                if code & set(c['files']):
                    c['regrets'].append({'by': r['sha'][:9], 'subject': r['title'][:80], 'how': 'fix changes the same file', 'sure': 'probable'}); break
    table = {}
    for c in merged:
        cert = any(x['sure'] == 'certain' for x in c['regrets']); prob = bool(c['regrets'])
        for key in ((c['group'], c['kind']), (c['group'], 'all')):
            t = table.setdefault(key, [0, 0, 0]); t[0] += 1; t[1] += cert; t[2] += prob
    R = {'build': BUILD, 'branch': branch, 'since': since, 'window_days': window, 'agent_rule': agent.pattern,
         'human_rule': hr or '(not given: every change that is not agent counts as human)',
         'merged_changes': len(merged), 'left_out_newer_than_window': len(allc) - len(merged),
         'rates': [{'group': g, 'kind': k, 'changes': n, 'certain_regrets': c1, 'all_regrets': c2,
                    'rate_certain': round((n - c1) / n, 3), 'rate_all': round((n - c2) / n, 3),
                    'note': 'too small to decide' if n < 30 else ''} for (g, k), (n, c1, c2) in sorted(table.items())],
         'examples': [{'sha': c['sha'][:9], 'group': c['group'], 'kind': c['kind'], 'title': c['title'][:80]} for c in merged[-10:]],
         'regrets': [dict(x, change=c['sha'][:9], change_title=c['title'][:80]) for c in merged for x in c['regrets']]}
    if '--json' in a: print(json.dumps(R, indent=1)); return
    print(f"regrets.py {BUILD} · {branch} since {since} · window {window} days · read-only")
    print(f"Merged changes: {R['merged_changes']} (left out, newer than the window: {R['left_out_newer_than_window']})")
    print(f"Agent rule: {R['agent_rule']}\nHuman rule: {R['human_rule']}\n")
    print('group   | kind     | changes | certain | +probable | rate (certain) | rate (all) |')
    for x in R['rates']:
        print(f"{x['group']:<7} | {x['kind']:<8} | {x['changes']:>7} | {x['certain_regrets']:>7} | {x['all_regrets']:>9} | "
              f"{x['rate_certain']:>14.1%} | {x['rate_all']:>10.1%} | {x['note']}")
    print('\nExamples for the agent/human rule (the 10 newest merged changes):')
    for e in R['examples']: print(f"  {e['sha']} {e['group']:<7} {e['kind']:<8} {e['title']}")
    print('\nRegrets:' + ('' if R['regrets'] else ' none'))
    for x in R['regrets']: print(f"  {x['change']} {x['change_title']} <- {x['by']} ({x['how']}, {x['sure']})")


if __name__ == '__main__':
    main()
