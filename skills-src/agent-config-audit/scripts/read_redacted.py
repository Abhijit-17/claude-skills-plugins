#!/usr/bin/env python3
"""agent-config-audit read_redacted.py, build 2026-12-19.1. ASD-STE100.

Print a config file or a transcript with every secret replaced by
[REDACTED: kind]. Use it when the audit needs the text of one file (a hook
script, a settings file, a skill, one transcript). For a transcript (.jsonl)
it prints only the type of each line and the commands and file paths of tool
calls, not the conversation text.

Usage: read_redacted.py FILE [--max-lines N]   (default 400 lines)
"""
import json, os, sys
sys.dont_write_bytecode = True  # no __pycache__ in the skill folder
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _secrets import redact  # noqa: E402


def transcript(f, limit):
    n = 0
    for i, line in enumerate(f, 1):
        try: o = json.loads(line)
        except ValueError: continue
        m = o.get('message') or {}
        content = m.get('content') if isinstance(m, dict) else None
        for c in content if isinstance(content, list) else []:
            if isinstance(c, dict) and c.get('type') == 'tool_use':
                ti = c.get('input') or {}
                what = ti.get('command') or ti.get('file_path') or ti.get('url') or ''
                print(f'{i}: tool_use {c.get("name")}: {redact(str(what))[:300]}')
                n += 1
                if n >= limit: print(f'... stopped at {limit} lines'); return


def main():
    a = sys.argv[1:]
    limit = int(a[a.index('--max-lines') + 1]) if '--max-lines' in a else 400
    if not a or a[0].startswith('--'): sys.exit(__doc__)
    path = os.path.expanduser(a[0])
    with open(path, encoding='utf-8', errors='replace') as f:
        if path.endswith('.jsonl'): transcript(f, limit); return
        for i, line in enumerate(f, 1):
            if i > limit: print(f'... stopped at {limit} lines'); return
            print(redact(line.rstrip('\n')))


if __name__ == '__main__':
    main()
