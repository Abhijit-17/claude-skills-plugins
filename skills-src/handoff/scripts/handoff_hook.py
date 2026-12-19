#!/usr/bin/env python3
"""handoff_hook.py, build 2026-12-19.3 (skill `handoff`, job "auto-handoff"). ASD-STE100.

Claude Code hooks for a handoff near a token limit. No hook can type /clear,
so the user types it. The hooks do the rest.

  stop           Stop hook. Reads the last token usage in the transcript. At the
                 limit or above (env HANDOFF_TOKEN_LIMIT, default 190000), one time
                 for each session, it blocks the stop and tells Claude to run the
                 handoff skill (job Close) and then to ask the user to type /clear.
  session-start  SessionStart hook, matcher "clear". It uses the file that the
                 Close job recorded for this folder (see record), if that file is
                 less than 1 hour old. Else, if the folder has HANDOFF.md or
                 *-HANDOFF.md less than 1 hour old, it uses the newest one. It
                 prints one line for Claude: read that file first.
  record FOLDER FILE   Called by the Close job. Writes the folder and the full
                 path of its handoff file to ~/.claude/handoff-hook/last.json, so
                 a handoff in a subfolder (for example handoffs/) is found.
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


def record(folder, path):
    """Close job: remember the handoff file of this folder (a subfolder file is not found by a search)."""
    folder, path = os.path.realpath(folder), os.path.realpath(path)
    if not os.path.isfile(path): sys.exit(f'no such file: {path}')
    os.makedirs(STATE, exist_ok=True)
    tmp = os.path.join(STATE, 'last.json.tmp')
    with open(tmp, 'w') as f: json.dump({'folder': folder, 'file': path, 'time': int(time.time())}, f)
    os.replace(tmp, os.path.join(STATE, 'last.json'))
    print(f'recorded: {path}')


def recorded(folder):
    """The file that the Close job recorded for this folder, or None."""
    try: r = json.load(open(os.path.join(STATE, 'last.json')))
    except Exception: return None
    p = r.get('file') or ''
    if r.get('folder') != os.path.realpath(folder) or not os.path.isfile(p): return None
    return p


def session_start(data):
    folder = os.environ.get('CLAUDE_PROJECT_DIR') or data.get('cwd') or ''
    if not folder: return
    p = recorded(folder)
    if not p or time.time() - os.path.getmtime(p) >= 3600:
        p = find_handoff(folder)  # the search of build 2026-12-19.1, top folder only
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
    if a[:1] == ['record']:
        if len(a) != 3: sys.exit(__doc__)
        record(os.path.expanduser(a[1]), os.path.expanduser(a[2])); return
    try:
        data = json.load(sys.stdin)
        if a[:1] == ['stop']: stop(data)
        elif a[:1] == ['session-start']: session_start(data)
    except Exception:
        pass  # never break the session
    sys.exit(0)


if __name__ == '__main__':
    main()
