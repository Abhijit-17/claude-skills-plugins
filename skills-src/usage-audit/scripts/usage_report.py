#!/usr/bin/env python3
"""usage-audit usage_report.py, build 2026-12-19.3. ASD-STE100.

Reads the Claude Code transcripts (~/.claude/projects/**/*.jsonl) and prints
NUMBERS ONLY: estimated cost by model, main chat against sub-agents, cache
reads against fresh input and cache writes, the largest sessions, mid-session
model switches, and cache rebuilds after an idle gap. It never prints message
text, file paths inside messages, or tool input.

Usage: usage_report.py [--days N] [--root DIR] [--json] [--by-project] [--last N]
  --days N       period, default 7 (by the timestamp of each request)
  --root DIR     default ~/.claude/projects (or $CLAUDE_CONFIG_DIR/projects)
  --json         print the raw numbers as JSON
  --by-project   name the project folder of each large session (folder name only)
  --last N       one row for each of the last N main sessions (job Setting compare)

The dollar figures use list prices (references/settings.md, 2026-12-19). On a
subscription they are not a bill; they only rank the causes.
"""
import datetime as dt, glob, json, os, sys
from collections import defaultdict

BUILD = '2026-12-19.3'
# model prefix: (input $/MTok, output $/MTok, cache-read multiplier)
PRICES = [('claude-fable', 8.0, 40.0, 0.025), ('claude-mythos', 8.0, 40.0, 0.025),
          ('claude-opus', 4.0, 20.0, 0.05), ('claude-sonnet', 2.0, 10.0, 0.05),
          ('claude-haiku', 0.10, 0.50, 0.1)]
UNKNOWN = (4.0, 20.0, 0.1)
MAIN_TTL, SUB_TTL = 3600, 300   # seconds; subscription defaults (prompt-caching docs)

def price(model):
    for p, i, o, r in PRICES:
        if (model or '').startswith(p): return i, o, r
    return UNKNOWN

def cost(model, u):
    i, o, r = price(model)
    cc = u.get('cache_creation') or {}
    w1h = cc.get('ephemeral_1h_input_tokens')
    w5m = cc.get('ephemeral_5m_input_tokens')
    cw = u.get('cache_creation_input_tokens') or 0
    if w1h is None and w5m is None: w5m, w1h = cw, 0
    w1h, w5m = w1h or 0, w5m or 0
    parts = {'input': (u.get('input_tokens') or 0) * i,
             'cache_write': w5m * i * 1.25 + w1h * i * 2.0,
             'cache_read': (u.get('cache_read_input_tokens') or 0) * i * r,
             'output': (u.get('output_tokens') or 0) * o}
    return {k: v / 1e6 for k, v in parts.items()}

def ts(s):
    try: return dt.datetime.fromisoformat(s.replace('Z', '+00:00'))
    except Exception: return None

def requests(root, since):
    """Yield one record per API response (deduplicated by message id). Numbers only."""
    seen = set()
    for path in glob.glob(os.path.join(root, '**', '*.jsonl'), recursive=True):
        sub_file = os.sep + 'subagents' + os.sep in path
        project = os.path.relpath(path, root).split(os.sep)[0]
        try: f = open(path, encoding='utf-8', errors='replace')
        except OSError: continue
        with f:
            for line in f:
                if '"usage"' not in line: continue
                try: o = json.loads(line)
                except ValueError: continue
                if o.get('type') != 'assistant' or o.get('isApiErrorMessage'): continue
                m = o.get('message') or {}
                u = m.get('usage') or {}
                if not u: continue
                model = m.get('model') or ''
                if model.startswith('<'): continue   # synthetic lines
                key = m.get('id') or (o.get('requestId'), o.get('uuid'))
                if key in seen: continue
                seen.add(key)
                t = ts(o.get('timestamp') or '')
                if not t or t < since: continue
                sub = bool(o.get('isSidechain')) or sub_file
                yield {'t': t, 'model': model, 'u': u, 'sub': sub, 'project': project,
                       'session': (o.get('sessionId') or path) + ('#' + os.path.basename(path) if sub_file else '')}

def report(reqs):
    tot = defaultdict(float); by_model = defaultdict(lambda: defaultdict(float))
    who = defaultdict(float); tok = defaultdict(int); sess = defaultdict(list)
    for r in reqs:
        c = cost(r['model'], r['u']); s = sum(c.values())
        for k, v in c.items(): tot[k] += v
        by_model[r['model']]['cost'] += s; by_model[r['model']]['requests'] += 1
        who['sub-agents' if r['sub'] else 'main chat'] += s
        u = r['u']
        for k in ('input_tokens', 'cache_read_input_tokens', 'cache_creation_input_tokens', 'output_tokens'):
            tok[k] += u.get(k) or 0
        sess[r['session']].append(r)
    total = sum(tot.values()) or 1e-12
    sessions, switches, rebuilds, rebuild_cost = [], 0, 0, 0.0
    for k, rs in sess.items():
        rs.sort(key=lambda r: r['t'])
        ctx = [(r['u'].get('input_tokens') or 0) + (r['u'].get('cache_read_input_tokens') or 0)
               + (r['u'].get('cache_creation_input_tokens') or 0) for r in rs]
        models = [r['model'] for r in rs]
        sw = sum(1 for a, b in zip(models, models[1:]) if a != b) if not rs[0]['sub'] else 0
        switches += sw
        ttl = SUB_TTL if rs[0]['sub'] else MAIN_TTL
        for a, b, cb in zip(rs, rs[1:], ctx[1:]):
            cw = b['u'].get('cache_creation_input_tokens') or 0
            if (b['t'] - a['t']).total_seconds() > ttl and cb and cw > 0.5 * cb:
                rebuilds += 1; rebuild_cost += cost(b['model'], b['u'])['cache_write']
        sessions.append({'project': rs[0]['project'], 'sub': rs[0]['sub'], 'requests': len(rs),
                         'max_context': max(ctx), 'cost': sum(sum(cost(r['model'], r['u']).values()) for r in rs),
                         'model_switches': sw,
                         'hours': round((rs[-1]['t'] - rs[0]['t']).total_seconds() / 3600, 1),
                         'start': rs[0]['t'], 'minutes': round((rs[-1]['t'] - rs[0]['t']).total_seconds() / 60, 1),
                         'models': sorted({r['model'] for r in rs}),
                         'tokens': {k: sum(r['u'].get(k) or 0 for r in rs) for k in
                                    ('input_tokens', 'cache_read_input_tokens', 'cache_creation_input_tokens', 'output_tokens')}})
    sessions.sort(key=lambda s: -s['cost'])
    main = [s for s in sessions if not s['sub']]
    return {'build': BUILD, 'requests': sum(len(v) for v in sess.values()),
            'sessions_main': len(main), 'sessions_sub': len(sessions) - len(main),
            'est_cost_usd': round(total, 2),
            'cost_share': {k: round(v / total, 3) for k, v in tot.items()},
            'tokens': dict(tok),
            'by_model': {m: {'requests': int(v['requests']), 'share': round(v['cost'] / total, 3)}
                         for m, v in sorted(by_model.items(), key=lambda kv: -kv[1]['cost'])},
            'main_vs_sub': {k: round(v / total, 3) for k, v in who.items()},
            'model_switches_mid_session': switches,
            'idle_cache_rebuilds': rebuilds, 'idle_rebuild_share': round(rebuild_cost / total, 3),
            'main_sessions_over_200k_context': sum(1 for s in main if s['max_context'] > 200000),
            'top_sessions': sessions[:5], '_all': sessions}

def text(R, days, by_project):
    pct = lambda x: f'{x * 100:.0f}%'
    out = [f'Claude Code usage, last {days} days, this machine only (usage_report.py {R["build"]})',
           f'Requests: {R["requests"]}; main sessions: {R["sessions_main"]}; sub-agent runs: {R["sessions_sub"]}',
           f'Estimated cost at list price: ${R["est_cost_usd"]} (a ranking aid, not a bill)', '',
           'Cost by token type: ' + ', '.join(f'{k} {pct(v)}' for k, v in R['cost_share'].items()),
           'Tokens: ' + ', '.join(f'{k} {v:,}' for k, v in R['tokens'].items()),
           'Cost by model: ' + ', '.join(f'{m} {pct(v["share"])} ({v["requests"]} req)' for m, v in R['by_model'].items()),
           'Main chat against sub-agents: ' + ', '.join(f'{k} {pct(v)}' for k, v in R['main_vs_sub'].items()),
           f'Mid-session model switches: {R["model_switches_mid_session"]}',
           f'Cache rebuilds after an idle gap: {R["idle_cache_rebuilds"]} ({pct(R["idle_rebuild_share"])} of cost)',
           f'Main sessions with a context over 200k tokens: {R["main_sessions_over_200k_context"]}', '',
           'Largest sessions by cost:']
    for i, s in enumerate(R['top_sessions'], 1):
        name = f' {s["project"]}' if by_project else ''
        out.append(f'  {i}.{name} {"sub-agent" if s["sub"] else "main"}: {s["requests"]} req, '
                   f'max context {s["max_context"]:,}, {s["hours"]} h, model switches {s["model_switches"]}, '
                   f'${s["cost"]:.2f}')
    return '\n'.join(out)

def main():
    a = sys.argv[1:]
    days = int(a[a.index('--days') + 1]) if '--days' in a else 7
    base = os.environ.get('CLAUDE_CONFIG_DIR') or os.path.expanduser('~/.claude')
    root = a[a.index('--root') + 1] if '--root' in a else os.path.join(base, 'projects')
    if not os.path.isdir(root): sys.exit(f'No transcripts folder: {root}')
    since = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=days)
    R = report(list(requests(root, since)))
    if not R['requests']: sys.exit(f'No requests in the last {days} days under {root}')
    allsess = R.pop('_all')
    if '--last' in a:  # job "Setting compare": one row for each of the last N main sessions
        n = int(a[a.index('--last') + 1])
        rows = sorted((s for s in allsess if not s['sub']), key=lambda s: s['start'], reverse=True)[:n]
        print(f'Last {len(rows)} main sessions, newest first (usage_report.py {BUILD}); sub-agent use is not included')
        print('start (UTC)      | model calls | fresh input | cache read | cache write | output | est. $ | minutes | model')
        for s in rows:
            t = s['tokens']
            print(f"{s['start'].strftime('%Y-%m-%d %H:%M')} | {s['requests']:>11} | {t['input_tokens']:>11,} | "
                  f"{t['cache_read_input_tokens']:>10,} | {t['cache_creation_input_tokens']:>11,} | {t['output_tokens']:>6,} | "
                  f"{s['cost']:>6.2f} | {s['minutes']:>7} | {', '.join(s['models'])}"
                  + (f" | {s['project']}" if '--by-project' in a else ''))
        return
    if '--by-project' not in a:
        for s in R['top_sessions']: s.pop('project', None)
    print(json.dumps(R, default=str, indent=1) if '--json' in a else text(R, days, '--by-project' in a))

if __name__ == '__main__':
    main()
