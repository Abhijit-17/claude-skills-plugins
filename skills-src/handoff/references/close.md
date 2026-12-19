# Job: Close (end of session or switch)

## Steps

1. Stop at a safe point. Do not leave a file half edited.
2. Write the handoff file again as one whole file, in the order of `template.md`. Take the facts that are still true from the old file and from this session. Drop each section that is not in the template, and merge each fact into its template section (one "Decisions and constraints", one "Next step"; a fact in "Done" is not repeated in "State"). Exception: a folder with its own handoff format keeps its own sections (SKILL.md rule 3). If the user said what the next session will do, write for that.
3. Write the Next prompt (below) into its section.
3a. In Claude Code, when the auto-handoff hooks are in the user's settings (job Auto-handoff setup), record the handoff file for the hook: `python3 "<this skill's folder>/scripts/handoff_hook.py" record "<project folder>" "<full path of the handoff file>"`. The project folder is the folder where Claude Code started. After `/clear`, the hook then names this file, also when it is in a subfolder such as `handoffs/`. Skip this step in other harnesses.
4. Commit as in `checkpoint.md` step 4, when the folder is a git repo. Do not push unless the user or the repo rules say so.
5. In a claude.ai Project chat, save a copy of the handoff to the Project.
6. With no work folder: write `handoff-<topic>-<YYYY-MM-DD>.md`. On a local machine, put it where the user says, or in the temp folder (`$TMPDIR`, else `/tmp`) and give the full path. In a cloud sandbox, send the file to the user.
7. If the work is done, set "Status: done". The user decides if the file stays.
8. Give the user the Next prompt in one code block, and say where the file is.

## Next prompt

The prompt must work in any harness (Claude Code, Codex, claude.ai, Cowork), also when the next agent does not have this skill. Do not rely on chat history. Shape:

```
Continue the work in <full folder path>.
1. Read <full path of the handoff file> first, then the files in its "Read order".
2. Check the state: <commands from "How to check" and git status>. The last commit is <hash or "the handoff commit">. If the result does not match "State", tell me the difference before you change files.
3. Continue from "Next step": <the next step, in one sentence>.
Done means: <from Goal>.
Stop and ask me only if: a choice has no clear answer; a step is destructive (delete data, force-push, change anything outside the folder); a change is outside the goal.
Keep the handoff file current after each step that changes files. If you have the handoff skill, load it.
End the run with three headings: Blocked on me, Changed, Found.
```

Rules for the prompt:
- Full paths only. No secrets.
- If the next agent works on another machine, say which folder to open there, and do not ask it to copy files between machines.
- Keep it under about 15 lines. The handoff file holds the detail.
