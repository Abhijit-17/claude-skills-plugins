# Job: Friction log (during and after an agent task)

Written in ASD-STE100. Use this job during agent work on a repo that the user wants to keep easy for agents. Friction is what slows an agent but is not the task: a slow or flaky test, an unrelated failing test, missing seed data, a missing script, a wrong doc, a bug outside the task. People fix friction because it annoys them; agents do not, unless told.

## Where friction goes

Ask one time for each repo: GitHub issues, the tracker, or a local folder (for example `friction/`). Use only that place. Record the answer in the repo's agent notes (AGENTS.md or CLAUDE.md), in one line.

## Steps

1. During the task: when something slows the task, note it in one line, and continue the task.
2. At the end of the task: review the notes. Ask: what made this hard, and how much of the context was not needed?
3. For each real friction point, look for an open issue on the same point first, and add to it. Else file one issue: what happened, steps to repeat, cost (time, retries, tokens if known), a first analysis, and a label: `friction`, or `product-decision` if a person must decide.
4. Do not fix friction in the same task. Exception: it blocks the task. Then fix the smallest thing, and say so in the summary.
5. Report the issues filed in the task summary.

Later, a separate agent fixes the friction issues. When the same friction comes back, use steps 1 to 6 of SKILL.md to turn it into a check.
