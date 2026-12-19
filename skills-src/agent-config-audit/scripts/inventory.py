#!/usr/bin/env python3
"""agent-config-audit inventory.py, build 2026-12-19.1. ASD-STE100.

Read the Claude Code settings and MCP configs of the user and of one project,
and print what the audit needs, with every secret removed: permission mode,
allow, ask and deny rules, hooks, MCP servers, sandbox, transcript retention,
env variable NAMES (never values), and the names of skills, agents and plugins.
The agent reads these files only through this script.

Usage: inventory.py [--project DIR] [--home DIR] [--json]
  --project DIR  the repo to audit (default: the current folder)
  --home DIR     the user config folder (default: $CLAUDE_CONFIG_DIR or ~/.claude)
"""
import json, os, re, sys
sys.dont_write_bytecode = True  # no __pycache__ in the skill folder
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _secrets import redact, redact_env  # noqa: E402

NET = re.compile(r'\b(curl|wget|npx|uvx|pipx|pip3? install|npm (?:i|install)|bunx|iwr|Invoke-WebRequest)\b|https?://')
BROAD = re.compile(r'^(Bash|Bash\(\*\)|Bash\(\S+ \*\)|Read|Edit|Write|WebFetch|WebFetch\(domain:\*\))$')


def load(path):
    try:
        with open(path, encoding='utf-8') as f: return json.load(f), None
    except FileNotFoundError: return None, None
    except Exception as e: return None, f'cannot read ({type(e).__name__})'


def url(u):
    """Keep the scheme, the host and the path. Drop user, password and query."""
    m = re.match(r'^([a-z][a-z0-9+.\-]*://)(?:[^@/]*@)?([^/?#]*)([^?#]*)', str(u or ''))
    return (m.group(1) + m.group(2) + m.group(3) + (' [query removed]' if '?' in str(u) else '')) if m else redact(str(u))


def mcp(servers, source):
    out = []
    for name, s in (servers or {}).items():
        s = s or {}
        cmd = ' '.join([str(s.get('command') or '')] + [str(a) for a in s.get('args') or []]).strip()
        e = {'name': name, 'source': source, 'type': s.get('type') or ('http' if s.get('url') else 'stdio')}
        if cmd: e['command'] = redact(cmd)
        if s.get('url'): e['url'] = url(s['url'])
        if s.get('env'): e['env'] = redact_env(s['env'])
        if s.get('headers'): e['headers'] = {k: '[value hidden]' for k in s['headers']}
        flags = []
        if cmd and NET.search(cmd): flags.append('downloads or runs code from the network')
        if e['type'] != 'stdio': flags.append('remote server')
        if flags: e['flags'] = flags
        out.append(e)
    return out


def settings(path, source):
    s, err = load(path)
    if err: return {'file': path, 'source': source, 'error': err}
    if s is None: return None
    p = s.get('permissions') or {}
    r = {'file': path, 'source': source}
    for k in ('defaultMode', 'disableBypassPermissionsMode', 'denyInsteadOfPrompting', 'additionalDirectories'):
        if k in p: r[k] = p[k]
    for k in ('allow', 'ask', 'deny'):
        if p.get(k): r[k] = [redact(str(x)) for x in p[k]]
    r['broad_allow'] = [x for x in r.get('allow', []) if BROAD.match(x)]
    r['allow_with_secret'] = [x for x in r.get('allow', []) if '[REDACTED' in x]
    for k in ('model', 'enableAllProjectMcpServers', 'enabledMcpjsonServers', 'cleanupPeriodDays', 'disableAllHooks', 'sandbox'):
        if k in s: r[k] = json.loads(redact(json.dumps(s[k])))
    if s.get('env'): r['env'] = redact_env(s['env'])
    hooks = []
    for ev, groups in (s.get('hooks') or {}).items():
        for g in groups if isinstance(groups, list) else []:
            for h in (g or {}).get('hooks', []):
                c = redact(str(h.get('command') or h.get('url') or ''))
                e = {'event': ev, 'matcher': g.get('matcher', '*'), 'type': h.get('type'), 'command': c}
                if h.get('onFailure'): e['onFailure'] = h['onFailure']
                if NET.search(c): e['flag'] = 'downloads or runs code from the network'
                hooks.append(e)
    if hooks: r['hooks'] = hooks
    if s.get('mcpServers'): r['mcpServers'] = mcp(s['mcpServers'], source)
    return r


def names(folder):
    try: return sorted(n for n in os.listdir(folder) if not n.startswith('.'))
    except OSError: return []


def main():
    a = sys.argv[1:]
    proj = os.path.abspath(os.path.expanduser(a[a.index('--project') + 1])) if '--project' in a else os.getcwd()
    home = os.path.expanduser(a[a.index('--home') + 1]) if '--home' in a else (
        os.environ.get('CLAUDE_CONFIG_DIR') or os.path.expanduser('~/.claude'))
    R = {'project': proj, 'settings': [], 'mcp': [], 'not_checked': []}
    for path, src in ((os.path.join(home, 'settings.json'), 'user'),
                      (os.path.join(proj, '.claude', 'settings.json'), 'project'),
                      (os.path.join(proj, '.claude', 'settings.local.json'), 'local')):
        r = settings(path, src)
        if r and r.get('error'): R['not_checked'].append(f"{path}: {r['error']}")
        elif r: R['settings'].append(r)
    cj, err = load(os.path.join(os.path.dirname(home.rstrip('/')), '.claude.json'))
    if err: R['not_checked'].append(f'~/.claude.json: {err}')
    if cj:
        R['mcp'] += mcp(cj.get('mcpServers'), 'user (~/.claude.json)')
        R['mcp'] += mcp(((cj.get('projects') or {}).get(proj) or {}).get('mcpServers'), 'local (~/.claude.json, this project)')
    pj, err = load(os.path.join(proj, '.mcp.json'))
    if err: R['not_checked'].append(f'.mcp.json: {err}')
    if pj: R['mcp'] += mcp(pj.get('mcpServers'), 'project (.mcp.json)')
    R['skills'] = {'user': names(os.path.join(home, 'skills')), 'project': names(os.path.join(proj, '.claude', 'skills'))}
    R['agents'] = {'user': names(os.path.join(home, 'agents')), 'project': names(os.path.join(proj, '.claude', 'agents'))}
    R['plugins_folder'] = names(os.path.join(home, 'plugins'))
    print(json.dumps(R, indent=1, ensure_ascii=False))


if __name__ == '__main__':
    main()
