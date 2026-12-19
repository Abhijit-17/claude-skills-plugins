# Job: Context diet

Make the fixed context of each request smaller: the tool, skill and feature definitions that Claude Code sends every time. Written in ASD-STE100.

## Facts to know first (docs, checked 2026-12-19)

- Tool search is on by default on supported models. MCP tool definitions are then deferred: only their names enter the context until Claude uses one.
- With tool search on, a bare-name deny rule (for example `"NotebookEdit"`) blocks the tool, but **the tool definitions in the request do not change**. So a deny list can save no tokens. A scoped rule such as `Bash(rm *)` never changes the definitions.
- Skill descriptions load at session start; the full skill loads only when it is used.
- A change to the set of tool definitions mid-session breaks the prompt cache. Make diet changes between sessions.

## Steps

1. **Measure.** Ask the user to start a new session and run `/context`, and to paste the result. Note the total and the size of each group (system prompt, tools, MCP tools, skills, memory files).
2. **Read what is there.** Read `~/.claude/settings.json`, the project `.claude/settings.json` and `.claude/settings.local.json`. List the flags, `permissions.deny` rules and `skillOverrides` that are already there. Keep all of them (rule 4 of SKILL.md).
3. **Test the deny rule effect** before you propose a deny list: with the user's yes, add one bare-name deny rule for a tool that no workflow needs, start a new session, and run `/context` again. If the tools group did not get smaller, propose no deny list in this job. Remove the test rule if the user wants.
4. **Make a table** of the largest groups and items: size, what it does, and which of the user's skills, hooks, scheduled tasks or workflows use it. Ask the user about each item that you are not sure of.
5. **Propose changes**, only for what the user does not use:
   - feature flags: `disableBundledSkills`, `disableWorkflows`, `disableRemoteControl`, `disableClaudeAiConnectors`, `enableArtifact` = `false` (`disableArtifact` is deprecated);
   - `skillOverrides` for single skills: `"name-only"`, `"user-invocable-only"` or `"off"`;
   - MCP servers that the user does not need: turn them off in `/mcp`;
   - bare-name deny rules only if step 3 showed a saving.
   Mark and keep each item that a skill, a hook, a scheduled task or a multi-agent run needs. For example, AskUserQuestion, SendMessage, CronCreate and PushNotification can be in use by the user's own workflows: ask for each one.
6. **Change, after a yes** (rule 3 of SKILL.md): diff, backup, write.
7. **Measure again.** Ask the user to start a new session and run `/context`. Compare with step 1 and report the saving in tokens and as a share.

No logging proxy: it would write each full request (code, CLAUDE.md, secrets in the context) to disk. `/context` gives enough for this job.
