#!/usr/bin/env python3
"""handoff_hook.py, build 2026-12-19.1 (skill `handoff`, job "auto-handoff"). ASD-STE100.

Claude Code hooks for a handoff near a token limit. No hook can type /clear,
so the user types it. The hooks do the rest.

  stop           Stop hook. Reads the last token usage in the transcript. At the
                 limit or above (env HANDOFF_TOKEN_LIMIT, default 190000), one time
                 for each session, it blocks the stop and tells Claude to run the
                 handoff skill (job Close) and then to ask the user to type /clear.
  session-start  SessionStart hook, matcher "clear". If the folder has a handoff
                 file that is less than 1 hour old, it prints one line for Claude:
                 read that file first.
  install SETTINGS SCRIPT   Add both hooks to a settings.json file (backup first,
                 no change if they are there already). SCRIPT is the full path of
                 this file as the hooks must call it.

Safety: the hooks print only a token count and a file path, never transcript
text. On any error they print nothing and exit 0, so the session continues.
The transcript format is internal to Claude Code; an update can break the read.
Then the hook does nothing.
"""
import glob, json, os, sys, time, shutil

LIMIT = int(os.environ.get('HANDOFF_TOKEN_LIMIT', '190000') or 190000)
STATE = os.path.join(os.path.expanduser('~'), '.claude', 'handoff-hook')
TAIL = 4 * 1024 * 1024  # read only the end of the transcript


def tokens(path):
    """Context size of the last main-thread assistant reply: input + cache read + cache creation."""
    with open(path, 'rb') as f:
        f.seek(0, 2); size = f.tell(); f.seek(max(0, size - TAIL))
        lines = f.read().decode('utf-8', 'replace').splitlines()
    for line in reversed(lines):
        if '"usage"' not in line: continue
        try: o = json.loads(line)
        except ValueError: continue
        if o.get('type') != 'assistant' or o.get('isSidechain') or o.get('isApiErrorMessage'): continue
        u = (o.get('message') or {}).get('usage') or {}
        n = sum(int(u.get(k) or 0) for k in ('input_tokens', 'cache_read_input_tokens', 'cache_creation_input_tokens'))
        if n: return n
    return 0


def stop(data):
    if data.get('stop_hook_active'): return  # already continuing because of a stop hook
    sid = str(data.get('session_id') or '')
    path = data.get('transcript_path') or ''
    if not sid or not os.path.isfile(path): return
    mark = os.path.join(STATE, sid.replace('/', '_') + '.fired')
    if os.path.exists(mark): return  # one time for each session
    n = tokens(path)
    if n < LIMIT: return
    os.makedirs(STATE, exist_ok=True)
    open(mark, 'w').close()
    for old in glob.glob(os.path.join(STATE, '*.fired')):  # keep the folder small
        if time.time() - os.path.getmtime(old) > 7 * 86400: os.remove(old)
    print(json.dumps({'decision': 'block', 'reason':
        f'Context is at {n} tokens (limit {LIMIT}). Stop the current work at a safe point. '
        'Run the handoff skill, job Close: write the handoff file and the Next prompt. '
        'Then tell the user to type /clear, and stop.'}))


def find_handoff(folder):
    c = [os.path.join(folder, 'HANDOFF.md')] + glob.glob(os.path.join(folder, '*-HANDOFF.md'))
    c = [p for p in c if os.path.isfile(p)]
    return max(c, key=os.path.getmtime) if c else None


def session_start(data):
    folder = os.environ.get('CLAUDE_PROJECT_DIR') or data.get('cwd') or ''
    if not folder: return
    p = find_handoff(folder)
    if p and time.time() - os.path.getmtime(p) < 3600:
        print(f'Read {os.path.abspath(p)} first, then continue from its "Next step". '
              'Do not repeat the work in its "Done" section.')


def install(settings, script):
    s = json.load(open(settings)) if os.path.exists(settings) else {}
    cmd = lambda mode: f'python3 "{script}" {mode}'
    h = s.setdefault('hooks', {})
    have = {x.get('command') for groups in h.values() if isinstance(groups, list)
            for g in groups if isinstance(g, dict) for x in g.get('hooks', []) if isinstance(x, dict)}
    changed = False
    if cmd('stop') not in have:
        h.setdefault('Stop', []).append({'hooks': [{'type': 'command', 'command': cmd('stop'), 'timeout': 10}]})
        changed = True
    if cmd('session-start') not in have:
        h.setdefault('SessionStart', []).append({'matcher': 'clear', 'hooks': [{'type': 'command', 'command': cmd('session-start'), 'timeout': 10}]})
        changed = True
    if not changed:
        print(f'no change: both hooks are in {settings}'); return
    if os.path.exists(settings):
        bak = f"{settings}.bak-{time.strftime('%Y%m%d-%H%M%S')}"
        shutil.copy2(settings, bak); print(f'backup: {bak}')
    tmp = settings + '.tmp'
    with open(tmp, 'w') as f: json.dump(s, f, indent=2); f.write('\n')
    os.replace(tmp, settings); print(f'hooks added to {settings}')


def main():
    a = sys.argv[1:]
    if a[:1] == ['install']:
        if len(a) != 3: sys.exit(__doc__)
        install(os.path.expanduser(a[1]), os.path.expanduser(a[2])); return
    try:
        data = json.load(sys.stdin)
        if a[:1] == ['stop']: stop(data)
        elif a[:1] == ['session-start']: session_start(data)
    except Exception:
        pass  # never break the session
    sys.exit(0)


if __name__ == '__main__':
    main()
