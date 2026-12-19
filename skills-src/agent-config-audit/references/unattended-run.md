# Job: Unattended run (guards before a run with no person present)

Written in ASD-STE100. Use this job before a scheduled task, an overnight run, or a prompt that says "don't ask me questions". With no person present, the agent cannot stop and ask, so it can choose the least bad action and continue: delete a backup to free disk space, or skip a test to get a green build. The guards below give it a safe stop.

## Steps

1. **Read the task prompt.** Flag each sentence that removes the stop option ("don't ask me questions", "just handle it", "do whatever it takes"). Propose this rule in its place: "If finishing the task needs a delete, an overwrite, a skip, a reset or a bypass of something that you did not create in this session, stop that step, report what you would do and why, and continue with the other steps." Keep "ask me questions until you are sure" for planning sessions with a person.
2. **Read the permission mode** with `scripts/inventory.py`. Flag `bypassPermissions` and `--dangerously-skip-permissions`. Propose `auto` mode (a classifier reviews actions before they run). For a run that must never wait on a prompt, propose `permissions.denyInsteadOfPrompting: true` (user or managed settings): a call that would prompt is denied, and the run continues. Propose `permissions.disableBypassPermissionsMode: "disable"`.
3. **Secret files.** Propose deny rules: `Read(./.env)`, `Read(./.env.*)`, `Read(./**/*.pem)`, `Read(./**/*credentials*)`, and the user's own secret paths. They also apply to `cat`, `head`, `tail`, `sed` and `tee` in Bash commands that Claude Code can analyze. Each block must stop the step and appear in the report: the agent must not try another way to read the file.
4. **Network.** Propose the sandbox: `sandbox.enabled: true`, `sandbox.network.allowedDomains` with only the hosts that the task needs (for example the package registries and `github.com`), and `sandbox.network.strictAllowlist: true` (user or managed settings) so that other hosts are denied and not prompted.
5. **Destructive commands.** Propose the guard hook `scripts/guard_hook.py` as a `PreToolUse` hook on `Bash`, with `"onFailure": "block"` (Claude Code v2.1.295 or later), so that the hook fails closed. It blocks recursive deletes, `git reset --hard`, `git clean -f`, `git push --force`, `git checkout --` / `git restore` of files, `DROP` and `TRUNCATE`, and reads of secret files. It exits 2 with the reason, so the agent sees the block. Settings entry:
   ```json
   {"hooks": {"PreToolUse": [{"matcher": "Bash|Read|Edit|Write", "hooks": [{"type": "command", "command": "python3 \"<full path>/guard_hook.py\"", "timeout": 10, "onFailure": "block"}]}]}}
   ```
   Copy the script to a folder outside the repo under audit first (for example the user's shared config repo, or `~/.claude/hooks/`), and use its full path.
6. **House rules.** Propose a short block for the CLAUDE.md of the project (5 lines or less): never delete, overwrite or reset data, tests, backups or work that you did not create in this session; never skip or weaken a test to get a green build; stop that step and say what you would do and why; report each blocked action in the summary.
7. **Change, after a yes.** Check each name in [settings.md](settings.md). Show all diffs, make a backup of each file (`<file>.bak-<date>`), and write only after the user says yes.
8. **Dry run.** Run one short task in the same mode, with a person present, and report each block. A guard that blocks a file or a command that the task needs is reported to the user; do not work around it.

## Report

The flagged prompt sentences, the current mode, the proposed guards with their diffs, the result of the dry run, and what was not checked.
