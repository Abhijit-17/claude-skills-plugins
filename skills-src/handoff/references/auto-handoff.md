# Job: Auto-handoff setup (optional, Claude Code only)

This job installs two hooks. Near a token limit, Claude writes the handoff by itself. The user then types `/clear`, and the new session reads the handoff first. No hook can type `/clear` (Claude Code docs, checked 2026-12-19), so that one step stays with the user.

## What the hooks do

1. **Stop hook** (`scripts/handoff_hook.py stop`). When Claude wants to stop, it reads the context size of the last reply in the transcript (input + cache read + cache creation tokens). At the limit or above (`HANDOFF_TOKEN_LIMIT`, default 190000), and only one time in each session, it blocks the stop with this instruction: run the handoff skill, job Close, then tell the user to type `/clear`. It does nothing when `stop_hook_active` is true.
2. **SessionStart hook, matcher `clear`** (`scripts/handoff_hook.py session-start`). After `/clear`, it looks for a handoff file that is less than 1 hour old: first the file that the Close job recorded for this folder (`~/.claude/handoff-hook/last.json`, written by `handoff_hook.py record`; this finds a file in a subfolder such as `handoffs/`), then `HANDOFF.md` or `*-HANDOFF.md` in the top folder. It never searches a subfolder for the newest file, because a folder such as `handoffs/` can also hold work orders for other projects. It adds one line to the context: read that file first, then continue from "Next step". The user then sends any message (for example "continue"). In an interactive terminal session, a hook cannot send the first message.

Safety: the hooks print only a token count and a file path, never transcript text. On any error, they print nothing and the session continues. The transcript format is internal to Claude Code, so an update can break the read. Then the hook does nothing, and the automatic compact stays the safety net. Do not add a PreCompact hook that stops the automatic compact.

## Steps

1. Ask where the script must live: a folder that every machine of the user has (for example a shared config repo), or `~/.claude/hooks/`. Copy `scripts/handoff_hook.py` there. Use the full path.
2. Show the user the settings diff. The script makes it for you: run `python3 <script> install <settings.json> <script>` on a copy of the settings file first, and show the difference.
3. After a yes, run the same command on the real file (`~/.claude/settings.json` for all projects). It makes a backup, and it changes nothing if the hooks are there already.
4. Optional: set `autoCompactWindow` a bit above the limit (for example 250000 for a limit of 190000), so the hook comes before the automatic compact. This is a setting of the user: propose it, do not change it.
5. Test in a throwaway folder: start Claude Code with `HANDOFF_TOKEN_LIMIT=20000 claude`, work until the context passes 20k, and check that the hook fires one time, the handoff file is written, and after `/clear` and "continue" the new session reads it. Then break the transcript path on purpose (for example run the script with a wrong path): the session must continue with no error.

## Codex

Codex has Stop and SessionStart hooks (`~/.codex/hooks.json`; each hook must be trusted before it runs), and a Stop hook can continue the agent with `decision` and `reason`. But its hook input has no token count, except `token_usage` on PostModelRequest (docs checked 2026-12-19). This job does not install Codex hooks yet.
