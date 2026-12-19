"""agent-config-audit _secrets.py, build 2026-12-19.2. ASD-STE100.

Shared secret patterns and the redact function for scan_secrets.py,
inventory.py and read_redacted.py. Not run on its own.
"""
import re

KINDS = [
    ('Anthropic API key', r'sk-ant-[A-Za-z0-9_\-]{20,}'),
    ('OpenAI API key', r'\bsk-(?:proj-)?[A-Za-z0-9_\-]{32,}'),
    ('GitHub token', r'\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})'),
    # A pre-signed URL (for example Git LFS or S3 downloads) holds the key ID of the service, not of the user,
    # and a signature that expires. Report it apart, with low severity (2026-12-19.2).
    ('AWS key ID in a signed URL (service key, expires; low)', r'(?i)(?:X-Amz-)?Credential=(?:AKIA|ASIA)[0-9A-Z]{16}'),
    ('AWS access key ID', r'(?<![Cc]redential=)\b(?:AKIA|ASIA)[0-9A-Z]{16}\b'),
    ('Slack token', r'\bxox[abposr]-[A-Za-z0-9\-]{10,}'),
    ('Google API key', r'\bAIza[0-9A-Za-z_\-]{35}\b'),
    ('Private key block', r'-----BEGIN [A-Z ]*PRIVATE KEY-----'),
    ('Password in a URL', r'\b[a-z][a-z0-9+.\-]*://[^/\s:@"\']+:[^/\s@"\']{3,}@'),
    ('JSON Web Token', r'\beyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}'),
    ('Bearer token', r'(?i)\bbearer\s+[A-Za-z0-9_\-.=]{16,}'),
    ('Possible secret assignment', r'(?i)(?P<k>(?:password|passwd|pwd|secret|api[_\-]?key|access[_\-]?token|auth[_\-]?token|client[_\-]?secret)["\']?\s*[:=]\s*["\']?)(?![\s"\'$<{\[]|os\.|process\.env|getenv|env\[)[^\s"\',;]{8,}'),
]
RX = [(k, re.compile(p)) for k, p in KINDS]
SECRET_NAME = re.compile(r'(?i)(key|token|secret|passw|pwd|auth|credential|cookie|session)')


def kinds(text):
    """The kinds of secret in a text. Never the values."""
    return [k for k, rx in RX if rx.search(text)]


def redact(text):
    """Replace each secret with [REDACTED: kind]. For an assignment, keep the name."""
    for kind, rx in RX:
        if 'k' in rx.groupindex:
            text = rx.sub(lambda m: m.group('k') + f'[REDACTED: {kind}]', text)
        else:
            text = rx.sub(f'[REDACTED: {kind}]', text)
    return text


def redact_env(env):
    """Environment variables: keep the names, never the values."""
    return {k: '[value hidden]' for k in (env or {})}
