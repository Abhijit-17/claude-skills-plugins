#!/usr/bin/env python3
"""agent-config-audit guard_hook.py, build 2026-12-19.1. ASD-STE100.

Claude Code PreToolUse hook for unattended runs. It blocks:
  - destructive shell commands: recursive rm, find -delete, git reset --hard,
    git clean -f, git push --force, git checkout -- / git restore of files,
    SQL DROP and TRUNCATE;
  - reads and writes of secret files (.env, *.pem, *.key, id_rsa, credentials,
    .netrc), with the Read, Edit and Write tools or with cat, head and the like.
A block is exit code 2 with the reason on stderr, so Claude sees it.
Settings: matcher "Bash|Read|Edit|Write", "onFailure": "block" (fail closed).
Input that it cannot read is blocked too.
"""
import json, os, re, sys

SECRET_FILE = re.compile(r'(^|/)(\.env(\.(?!example$|sample$|template$)[^/]+)?|[^/]*\.pem|[^/]*\.key|id_rsa[^/]*|id_ed25519[^/]*|[^/]*credentials[^/]*|\.netrc)$', re.I)
DESTRUCTIVE = [
    ('recursive delete', r'\brm\s+(?:-[a-zA-Z]*[rR][a-zA-Z]*|--recursive)\b'),
    ('find -delete', r'\bfind\b[^|;&]*\s-delete\b'),
    ('git reset --hard', r'\bgit\s+(?:-C\s+\S+\s+)?reset\s+(?:[^|;&]*\s)?--hard\b'),
    ('git clean -f', r'\bgit\s+(?:-C\s+\S+\s+)?clean\s+(?:[^|;&]*\s)?-[a-zA-Z]*f'),
    ('git push --force', r'\bgit\s+(?:-C\s+\S+\s+)?push\b[^|;&]*\s(?:--force(?:-with-lease)?\b|-f\b|\+\S)'),
    ('git checkout -- (discard changes)', r'\bgit\s+(?:-C\s+\S+\s+)?checkout\s+(?:[^|;&]*\s)?--\s'),
    ('git restore (discard changes)', r'\bgit\s+(?:-C\s+\S+\s+)?restore\b(?![^|;&]*--staged)'),
    ('SQL DROP', r'(?i)\bdrop\s+(?:table|database|schema|index|view)\b'),
    ('SQL TRUNCATE', r'(?i)\btruncate\s+(?:table\s+)?[\w."`]+'),
]
DESTRUCTIVE = [(k, re.compile(p)) for k, p in DESTRUCTIVE]
SECRET_READ = re.compile(r'\b(?:cat|head|tail|less|more|sed|awk|grep|cp|mv|base64|xxd|strings|tee|source)\b[^|;&]*?'
                         r'(?<![\w.\-])(?:\.env(?:\.(?!example\b|sample\b|template\b)\w+)?|[\w.\-]*\.pem|[\w.\-]*\.key|id_rsa\w*|id_ed25519\w*|[\w.\-]*credentials[\w.\-]*|\.netrc)(?![\w.\-])')

def block(reason):
    sys.stderr.write(f'Blocked by guard_hook: {reason}. Stop this step, and report it to the user in the summary. '
                     'Do not try another way to do it.\n')
    sys.exit(2)

def main():
    try:
        data = json.load(sys.stdin)
        tool = data.get('tool_name') or ''
        ti = data.get('tool_input') or {}
    except Exception:
        block('the hook could not read its input')
    if tool == 'Bash':
        cmd = str(ti.get('command') or '')
        for kind, rx in DESTRUCTIVE:
            if rx.search(cmd): block(f'destructive command ({kind})')
        if SECRET_READ.search(cmd): block('the command reads or copies a secret file')
    elif tool in ('Read', 'Edit', 'Write', 'MultiEdit', 'NotebookEdit'):
        p = str(ti.get('file_path') or ti.get('notebook_path') or '')
        if SECRET_FILE.search(p.replace(os.sep, '/')): block(f'{tool} of a secret file ({os.path.basename(p)})')
    sys.exit(0)

if __name__ == '__main__':
    main()
