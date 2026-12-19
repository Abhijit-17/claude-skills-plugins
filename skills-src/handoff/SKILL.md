---
name: handoff
description: Keep work movable between agents, sessions and harnesses (Claude Code, Codex, claude.ai, Cowork). Keeps HANDOFF.md current in the work folder (checkpoint), closes a session with a short structured handoff and a paste-ready Next prompt, hands work to another project as a dated work order, and rewrites a new task into one start prompt with "Done means" and stop rules. Use when the user says "handoff", "switch", "stop here", "checkpoint", "next prompt", "hand this to another project", "write the prompt for this run", when a usage limit is near, at the start of work in a folder that has HANDOFF.md, after a step that changed files when the user's rules ask for checkpoints, or when the user asks to set up an automatic handoff near a token limit.
license: MIT
metadata:
  build: "2026-12-19.2"
  source: "Merges handoff (mattpocock/skills@7739eae, MIT), agent-switch (AB, claude.ai copy of 2026-12-13) and task-handover-prompt (content-triage S-20261123-2; claude.dev/blog/getting-the-most-out-of-opus-5-5/). Design decided with AB on 2026-12-13. Auto-handoff job (2026-12-19): AB request, handoff ContentTriage/handoffs/HANDOFF-2026-12-19-skillsplugins-auto-handoff-hook.md."
---

# Handoff

The next agent has no chat history. It has only the folder and the prompt that the user pastes. This skill keeps both ready at all times. Written in ASD-STE100.

## Rules

1. **No secrets.** Never write passwords, tokens, keys or personal data in a handoff or a prompt. If the source has one, leave it out and tell the user.
2. **The truth, now.** When you update a handoff, remove or correct each line that is no longer true. Refer to specs, ADRs, issues and commits by path or URL. Do not copy them.
3. **One file, its own format.** If the folder has its own handoff file (for example `*-HANDOFF.md` beside `MISSION.md`, or a `handoffs/` folder), use that file and that place, and keep its own sections and style. Do not convert it to `template.md`. Update the facts that changed and add a "Next prompt" section if it is missing. Never write a second handoff file.
4. **Safe commits.** Commit by explicit paths only (`git commit --only -- <paths>`), or with the repo's own commit tool. Never `git add -A`, never commit files that were staged before you started. Never push unless the user or the repo rules say so.
5. **Direction.** Never move code, data or secrets of an employer to a personal machine, repo or Project. Follow the user's own rules on this.
6. **Full paths.** Give the full path of each file and folder.
7. **Size.** Keep HANDOFF.md under about 80 lines. Keep the last 10 Log lines; merge older lines into one summary line.

## At the start of work in a folder

If the folder has HANDOFF.md (or its own handoff file):

1. Read it first, then the files in its "Read order".
2. Check it: in a git repo run `git status --short`, `git branch --show-current`, `git log -3 --oneline`, and compare with "State".
3. If they do not agree, tell the user the difference before you change files.
4. Continue from "Next step". Add one Log line: date-time, agent, machine, "took over".

## Choose the job

| When | Job | Read |
|---|---|---|
| A step changed files or made a decision, or a usage limit is near | Checkpoint | `references/checkpoint.md`, `references/template.md` |
| The user says "handoff", "switch", "stop here", or the session ends | Close | `references/close.md`, `references/template.md` |
| Work must go to another project or folder | Hand over to a project | `references/cross-project.md` |
| A new task, with no earlier session | Start prompt | `references/start-prompt.md` |
| The user asks for an automatic handoff near a token limit (Claude Code) | Auto-handoff setup | `references/auto-handoff.md` |

Read only the files of the job. Do not read the other reference files. A step that only answers a question needs no checkpoint. With no work folder (a plain chat), there is no checkpoint: use Close or Start prompt, and give the result as a file or in the reply.

## Where you run

- **Local machine** (paths like `/Users/...`, `C:\...`): the user sees the folder. Write there.
- **Cloud sandbox** (`/mnt/...`, `/home/claude`, a file-sending tool exists): write in the work folder if it is connected. Otherwise send the file to the user. Mark files that exist only in the sandbox: the next agent cannot reach them.
- **claude.ai Project chat:** at Close and at Hand over to a project, also save a copy to the Project. Never at a checkpoint (each Project change clears the cache of all its chats).

## Done

Report in 2 to 4 lines: the file written (full path), the commit (if any), and for Close or Start prompt the Next prompt in one code block.
