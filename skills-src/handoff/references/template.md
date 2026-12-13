# HANDOFF.md template

Use these 12 sections in this order. Leave a section out only if it is empty, except Goal, State, Next step and Next prompt. Keep the file under about 80 lines.

```markdown
# HANDOFF
Folder: <full path>
Machine: <name the user uses, for example home Mac>
Last agent: <Claude | Codex | other>
Updated: <YYYY-MM-DD HH:MM, time zone>
Status: in progress | blocked | done

## Goal
<one or two sentences: what the user asked for>
Done means: <a result that a command or a list can check>

## State
- Branch: <name>   Last commit: <short hash> <message>
- Uncommitted changes: <none | full paths>

## Done (do not redo)
- <finished and verified work, with the proof: commit, test, file>

## Next step
<the one next action, specific enough to start at once>

## Read order
1. <full path or URL> : <why>

## Decisions and constraints
- <decision, and why>

## Do not
- <traps, commands that failed, things the user said no to>

## How to check
- <command> : <expected result>

## Suggested skills
- <skill name> : <when to load it>. Without it: <the method in one line>

## Next prompt
    <paste-ready prompt, see references/close.md>

## Log
- <date-time> <agent> <machine>: <what happened>
```

Notes:
- "Done means" and the stop rules of a start prompt (references/start-prompt.md) go into Goal and Decisions and constraints.
- Mark files that exist only in a cloud sandbox: "(sandbox only, not reachable)".
