# Job: Checkpoint

A usage limit can stop the agent with no warning. A checkpoint keeps the folder true at all times, so nothing is lost.

## When

- After a step that changed files or made a decision.
- At once when a usage limit is near.
- Not after a step that only answers a question.

## Steps

1. If the folder has no handoff file, make `<folder>/HANDOFF.md` from `template.md`, with its section names and order. Do not invent other sections (for example "Repo root", "Decisions", "Next").
2. Update only the sections that changed: State, Done, Next step, Decisions and constraints, Do not, How to check, and one Log line. Remove each line that is no longer true. Update "Next prompt" only if Next step changed.
3. If the work is not ready to commit, list the files under "Uncommitted changes" and stop here.
4. In a git repo, commit the files of this step and the handoff file together, by explicit paths:
   `git -C <repo> commit --only -m "checkpoint: <step>" -- <paths>` (add new files first with `git -C <repo> add -- <new paths>`).
   If the repo has its own commit tool, use it with the same paths. Do not include files that were staged before you started. Do not push.
5. When a limit is near: stop at a safe point (no half-edited file), do the checkpoint, then do the Close job if there is time.

Keep it short. A checkpoint is not a report to the user: say one line, "Checkpoint: <file>, <commit>".
