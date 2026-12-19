# Job: Text audit (all agent-facing text of a repo)

Written in ASD-STE100. Use this job when the user wants to know which lines of the agent-facing text help: CLAUDE.md, AGENTS.md, `.claude/rules/`, skills in the repo, and spec docs that agents read. The rules of SKILL.md apply. Nothing is deleted before the user says yes.

## Step T1. Inventory

List every agent-facing text file with its size (lines and characters). Sort each claim of each file into one group, and show the table:

- **Restates the code or the types.** Propose to delete it.
- **Checkable.** A program can see a violation. Propose a check through steps 2 to 6 of SKILL.md. The user chooses which claims to convert (rule 3: one check at a time). A claim with no past mistake gets its proof on a fixture that breaks the rule (step 5); say so in the report.
- **Judgment.** A machine cannot check it. Keep it only if it is short.

## Step T2. Prune on a branch

On a new branch: add the checks that the user chose, and propose the deletions as one list. Delete only the lines that the user approves. Then shorten the root files to what the checks cannot catch (step 7 of SKILL.md).

## Step T3. Optional: blind ablation test

This step runs many full agent tasks. Before it, show the cost estimate and ask the user to go on. Offer a small first pass.

1. With the user, choose 1 or 2 real tasks, write a rubric that a program or a judge can apply, and write the prune rule before any run (for example: drop the larger text set unless its median score beats the smaller set by 2 points or more).
2. Make clean worktrees that differ only in the text: A all current text, B domain text only, C minimal root text only. Small first pass: A and C, 2 runs each. Full test: A, B and C, 3 runs each.
3. Run each task in a fresh, isolated session for each worktree. Record which text files each run opened, not only which files were present.
4. Grade the diffs and the built results blind (no branch names, commit IDs or notes), with a separate judge and with automated probe tests where possible.

## Step T4. Report

Report the scores, the files that no run opened, and where the text helped or hurt. Propose the deletions that fail the prune rule as one pull request. Turn each failure that repeats into a check, not into new text.
