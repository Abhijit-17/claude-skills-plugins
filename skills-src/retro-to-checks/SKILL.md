---
name: retro-to-checks
description: After an agent or a person makes a mistake that a written rule (CLAUDE.md, AGENTS.md, a style guide, review notes) did not prevent, turn that rule into a deterministic check (lint rule, pre-commit hook, CI step), so the same mistake cannot happen again. Use when the user says "retro", "this happened again", "add a check so Claude stops doing X", "make this a lint rule", or after an agent breaks a rule that is already written down, even if the user does not ask for a check by name.
license: MIT
metadata:
  build: "2026-11-22.1"
  source: "x.com/mattpocockuk/status/2099859946053533933; related talk youtube.com/watch?v=O_zcc6Xl12g (Lauren Tan: each agent mistake becomes a lint rule); approved as content-triage Proposal S-20261114-6"
---

# Retro to checks

A written rule asks an agent to remember. A check makes the mistake fail the build. Agents read many rules and forget some; a linter does not forget. This skill turns one rule that failed into the smallest machine check. Written in ASD-STE100.

## Rules

1. **Show before you write.** Show each new or changed file (rule, hook, CI step, steering file) and wait for the yes.
2. **Keep the user's work safe.** Show the failure on a fixture file or in a temporary git worktree. Never revert the user's changes, never disable or weaken an existing check, never use `--no-verify`.
3. **One mistake, one check.** Do not add a batch of speculative rules. Each check has a real mistake behind it.

## Step 1. Describe the mistake and the rule that failed

Write 3 lines: what happened (file, commit or PR), the rule that should have prevented it (quote the line and its file: CLAUDE.md, AGENTS.md, a style guide, review notes), and why it slipped (the rule is vague, hidden in a long file, or not read at that step). If no written rule exists, write the rule first in one sentence.

## Step 2. Decide if a machine can check it

A rule is machine-checkable when a program can see the violation in the code, the diff, the file layout or the commit (a forbidden call, a missing file next to another file, an import across layers, a commit without a field).

- If yes: go to step 3.
- If no, and the repo has `.claude/verify/CHECKLIST.md` (from verify-skill-setup): propose one checklist item (Trigger, Check, Source).
- If no, and there is no checklist: say so, keep the written rule, and stop. A false check is worse than none.

A rule can be partly checkable. Then check the part that a machine can see, and keep a short written rule for the rest. Tell the user which part is which.

## Step 3. Choose the smallest check

Use the tools that the repo already has before you add a new tool. Choose the earliest place that catches the mistake:

| Kind of rule | Prefer |
|---|---|
| A code pattern (forbidden call, API, import) | The repo's linter: an ESLint `no-restricted-syntax` or custom rule, Ruff, Checkstyle or PMD, Semgrep |
| Architecture (layers, packages, module edges) | ArchUnit (Java), dependency-cruiser (JS/TS), import-linter (Python) |
| Files that must go together (a migration and its rollback, a route and its test) | A short script in the pre-commit hook or CI |
| Commit or PR content | A commit-msg hook or a CI step |

Set it as an error, not a warning: agents do not stop for warnings. Keep it fast (seconds), so it can run in pre-commit. Write a clear message: what is wrong, the rule, and how to fix it.

Show the user: the check, where it runs (editor/lint, pre-commit, CI), and its message.

## Step 4. Prove the check

1. Run it on a fixture or worktree with the mistake: it must fail with the message.
2. Run it on the fixed code and on the full repo: it must pass. If it flags old code, show the list and ask: fix them, or add the old cases to an explicit baseline file. Never ignore them silently.
3. If the repo has the verify Stop hook (`.claude/hooks/verify-stop.sh`), add the check to its fast checks.

If a tool is not installed and cannot be installed (no network), say so, give the exact command to run, and prove what you can (for example the same pattern with `grep` on the fixture).

## Step 5. Shorten the written rule

After the check passes and the user agrees: remove the rule from the steering file, or shorten it to one line that links to the check (for example "No System.out in services: enforced by checkstyle rule NoSystemOut"). Long steering files hide rules; a rule that a machine enforces needs no paragraph.

## Done

Report: the mistake, the check and where it runs, the fail and pass results, the old cases found, and the steering-file change.
