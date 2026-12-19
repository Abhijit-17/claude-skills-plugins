#!/usr/bin/env python3
"""db-query-index-audit sql_log_summary.py, build 2026-12-19.1. ASD-STE100.

Read a SQL log (for example Hibernate org.hibernate.SQL DEBUG lines, or any log
with one SQL statement on a line), group the statements by shape (literals and
bind values become ?, IN lists become IN (?)), count them, and mark N+1
candidates: a shape that runs N times or more in a row (in one thread, if the
log has [thread] or a traceId). Read-only. It never prints a literal value.

Usage: sql_log_summary.py LOGFILE [--repeat 5] [--top 15] [--json]
"""
import json, re, sys
from collections import Counter, defaultdict

BUILD = '2026-12-19.1'
STMT = re.compile(r'\b(select|insert|update|delete|merge)\b.*', re.I)
THREAD = re.compile(r'\[([^\]]{1,80})\]|traceId[=:]\s*([0-9a-f-]{6,})', re.I)


def shape(sql):
    s = re.sub(r"'(?:[^']|'')*'", '?', sql)              # string literals
    s = re.sub(r'\b\d+(\.\d+)?\b', '?', s)                # numbers
    s = re.sub(r'\(\s*\?(\s*,\s*\?)+\s*\)', '(?)', s)     # IN lists
    s = re.sub(r'\b(\w+)_\d+_\b', r'\1_', s)              # Hibernate aliases such as o1_0
    return ' '.join(s.split())[:400]


def main():
    a = sys.argv[1:]
    if not a or a[0].startswith('--'): sys.exit(__doc__)
    rep = int(a[a.index('--repeat') + 1]) if '--repeat' in a else 5
    top = int(a[a.index('--top') + 1]) if '--top' in a else 15
    count, runs, last = Counter(), defaultdict(int), {}
    total = 0
    for line in open(a[0], encoding='utf-8', errors='replace'):
        m = STMT.search(line)
        if not m or 'org.hibernate.orm.jdbc.bind' in line or 'binding parameter' in line: continue
        sh = shape(m.group(0)); total += 1; count[sh] += 1
        t = THREAD.search(line[:m.start()]); key = (t.group(1) or t.group(2)) if t else '-'
        prev, n = last.get(key, (None, 0))
        n = n + 1 if prev == sh else 1
        last[key] = (sh, n)
        runs[sh] = max(runs[sh], n)
    n1 = sorted(((s, r) for s, r in runs.items() if r >= rep), key=lambda x: -x[1])
    R = {'build': BUILD, 'statements': total, 'shapes': len(count),
         'top': [{'count': c, 'longest_run': runs[s], 'shape': s} for s, c in count.most_common(top)],
         'n_plus_1_candidates': [{'longest_run': r, 'count': count[s], 'shape': s} for s, r in n1]}
    if '--json' in a: print(json.dumps(R, indent=1)); return
    print(f"sql_log_summary.py {BUILD} · {total} statements · {len(count)} shapes · read-only")
    print(f"\nN+1 candidates (the same shape {rep} times or more in a row):" + ('' if n1 else ' none'))
    for x in R['n_plus_1_candidates']: print(f"  run {x['longest_run']:>4} · total {x['count']:>5} · {x['shape']}")
    print(f"\nMost frequent shapes:")
    for x in R['top']: print(f"  {x['count']:>5} · run {x['longest_run']:>4} · {x['shape']}")


if __name__ == '__main__':
    main()
