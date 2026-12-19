# Job: Setup audit (read-only)

Written in ASD-STE100. Audit one repo, the user's machine setup, or both. Change nothing.

## Steps

1. **List what can run code.** Run `python3 "<skill folder>/scripts/inventory.py" --project <repo folder>`. It reads the user level (`~/.claude/settings.json`, `~/.claude.json` MCP servers, `~/.claude/skills/`, `~/.claude/agents/`, `~/.claude/plugins/`) and the project level (`.claude/settings.json`, `.claude/settings.local.json`, `.mcp.json`, `.claude/skills/`, `.claude/agents/`), with secrets removed. From its output, list each hook, MCP server, plugin, skill and sub-agent with its source (user, project, local, plugin, managed). Also skill and sub-agent frontmatter hooks. Flag each item that:
   - runs a command on an event of each session (for example `SessionStart`, `UserPromptSubmit`, `PreToolUse` on all tools);
   - came from a repo or a person that the user did not name as trusted;
   - downloads or runs code from the network (`curl`, `wget`, `npx`, `uvx`, `pip install`, `npm install`, a script URL).
   To read a hook script, a skill or a sub-agent file, use `scripts/read_redacted.py <file>`. If the repo is a git repo, show the commit and the author of the last change to each flagged project file (`git log -1 -- <file>`).
2. **Check approvals** (from the inventory). Flag `enableAllProjectMcpServers: true` (it approves every server in `.mcp.json` with no prompt), `defaultMode: "bypassPermissions"`, and `--dangerously-skip-permissions` in scripts or aliases.
3. **Find secrets.** Run:
   ```
   python3 "<skill folder>/scripts/scan_secrets.py" <repo folder> [~/.claude/projects] [~/.claude/settings.json]
   ```
   It reports file, line and kind, with the value masked. It checks that `.claude/settings.local.json` and `.env` files of a git repo are ignored by git. Transcripts (`~/.claude/projects/`) are plain text; `cleanupPeriodDays` sets how long they stay.
4. **Find broad allow rules.** The inventory lists them in `broad_allow` and `allow_with_secret`. In every `permissions.allow` list, flag: a bare `Bash`, `Bash(*)` or a rule with `*` before the subcommand (for example `Bash(git *)` allows every git command); rules that hold a literal credential (a "Yes, and don't ask again" approval of a command with a password in it is saved to `.claude/settings.local.json`); allow rules for `Read` or `Edit` outside the project.
5. **Check the package startup files** of the Python and Node environments that the agent uses: `.pth` files in `site-packages` that run code, `sitecustomize.py`, `usercustomize.py`, `NODE_OPTIONS` with `--require`. Compare installed package versions only with a bad-release list that the user gives or that a current advisory names. Do not guess.

## Report

Sort the findings by severity: **high** (a secret in a file that git tracks or that is public, code from the network that runs on each session, bypass mode in a shared repo), **medium** (a secret in a local file or a transcript, a broad allow rule, a project MCP server with no review), **low** (hygiene; an AWS key ID in a signed URL, `X-Amz-Credential=`, is the key ID of a service such as GitHub LFS or S3 in a link that expires: low, and nothing to rotate). For each finding give the file and line, why it matters, and one fix: rotate the key and then remove it from the file, remove or narrow the rule, add a deny rule for secret files (`Read(./.env)`, `Read(./**/*.pem)`), set a spend limit on each API key, add `.claude/settings.local.json` to `.gitignore`. Apply nothing. End with "Not checked".
