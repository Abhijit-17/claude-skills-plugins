---
name: retro-to-checks
description: After an agent or a person makes a mistake that a written rule (CLAUDE.md, AGENTS.md, a style guide, review notes) did not prevent, turn that rule into a deterministic check (architecture rule, type, lint rule, test, pre-commit hook, CI step), prove it on the real past mistake, and make it a gate, so the same mistake cannot happen again. Use when the user says "retro", "this happened again", "add a check so Claude stops doing X", "make this a lint rule", "turn this AGENTS.md rule into a test", asks for an ArchUnit or Spring Modulith test for a written rule, or after an agent breaks a rule that is already written down, even if the user does not ask for a check by name. Also use it to audit all agent-facing text of a repo and keep only the lines that help, to mine past review comments and incidents for rules, to clean up the code comments of a folder (comment triage), or to log friction during agent work.
license: MIT
metadata:
  build: "2026-12-20.1"
  source: "x.com/mattpocockuk/status/2099859946053533933; related talk youtube.com/watch?v=O_zcc6Xl12g (Lauren Tan: each agent mistake becomes a lint rule); approved as content-triage Proposal S-20261114-6. Build 2026-12-13.1: guard order and proof on a past bug after x.com/RayFernando1337/status/2124222002076733869 (S-20261122-2); architecture tests for AGENTS.md rules after youtube.com/watch?v=meQlaQiM6jY and github.com/danvega/agents-md-archunit (Dan Vega, S-20261124-1). Build 2026-12-19.1: job Text audit after x.com/poteto/status/2128593148456898836 and 2128595523787431957 (S-20261204-1, merged in place of the skill context-text-ablation); job Review history after youtube.com/watch?v=Hs6nyeN5-bw (Aviator, S-20261205-1) and youtube.com/watch?v=EBh4TtQi7Qs (Uber, S-20261211-1); job Friction log after youtube.com/watch?v=Zo4hSRXD1Ww (Kent C. Dodds, S-20261203-1, merged in place of the skill agent-friction-log). Build 2026-12-20.1: job Comment triage after x.com/mattpocockuk/status/2123798388227403983 and the pstack skill no-comments of github.com/cursor/plugins (S-20261122-1, merged in place of the skill comment-triage)"
---

# Retro to checks

A written rule asks an agent to remember. A check makes the mistake fail the build. Agents read many rules and forget some; a linter does not forget. A rule in AGENTS.md is a request; a test that fails the build is the check. This skill turns one rule that failed into the strongest guard that fits, proves it on the real past mistake, and makes it a gate. Written in ASD-STE100.

## Rules

1. **Show before you write.** Show each new or changed file (rule, type, test, hook, CI step, steering file) and wait for the yes.
2. **Keep the user's work safe.** Show the failure on a fixture file or in a temporary git worktree. Never revert the user's changes, never disable or weaken an existing check, never use `--no-verify`. Never delete or replace a test without the user's yes. Never delete or replace a test that guards security or legal behavior.
3. **One mistake, one check.** Do not add a batch of speculative rules. Each check has a real mistake behind it.
4. **Prove it on the real mistake.** Each new check must fail on the code of the past mistake and pass on the fix. If it does not catch the real mistake, do not keep it.
5. **One guard, one change.** Make one verifiable commit (or pull request) for each guard.

## Jobs

| The user wants | Do |
|---|---|
| A check for one rule that failed | Steps 1 to 8 below |
| An audit of all agent-facing text of a repo: which lines help, which a check can replace | [references/text-audit.md](references/text-audit.md) |
| Many rules from past review comments, incidents and reverts | [references/review-history.md](references/review-history.md) |
| A clean-up of the code comments in one folder or module | [references/comment-triage.md](references/comment-triage.md) |
| A log of friction during and after an agent task | [references/friction-log.md](references/friction-log.md) |

## Step 1. Describe the mistake and the rule that failed

Write 3 lines: what happened (file, commit or PR), the rule that should have prevented it (quote the line and its file: CLAUDE.md, AGENTS.md, a style guide, review notes), and why it slipped (the rule is vague, hidden in a long file, or not read at that step). If no written rule exists, write the rule first in one sentence.

Then read the history: the git log, past bug-fix commits and review comments. List the mistakes that repeat, and find the commits where this mistake happened before. You need at least one real occurrence (commit and its fix) for the proof in step 5. If the user did not name one mistake, show the list of repeated mistakes and let the user choose one.

## Step 2. Decide if a machine can check it

A rule is machine-checkable when a program can see the violation in the code, the diff, the file layout, the commit, or the behavior of the running app (a forbidden call, a missing file next to another file, an import across layers, a commit without a field, a route that is open without a login).

- If yes: go to step 3.
- If no, and the repo has `.claude/verify/CHECKLIST.md` (from verify-skill-setup): propose one checklist item (Trigger, Check, Source).
- If no, and there is no checklist: say so, keep the written rule, and stop. A false check is worse than none.

A rule can be partly checkable. Then check the part that a machine can see, and keep a short written rule for the rest. Tell the user which part is which.

## Step 3. Choose the strongest guard that fits

Use this order. Take the first guard that can stop the mistake:

1. **Architecture:** make the wrong code impossible to write (a module boundary, a package that is not visible, an API that does not accept the wrong input).
2. **Types:** make the wrong code fail to compile.
3. **A lint rule** whose error message names the fix.
4. **A test.**

Use the tools that the repo already has before you add a new tool:

| Kind of rule | Prefer |
|---|---|
| A code pattern (forbidden call, API, import) | The repo's linter: an ESLint `no-restricted-syntax` or custom rule, Ruff, Checkstyle or PMD, Semgrep |
| Architecture (layers, packages, module edges) | ArchUnit (Java), dependency-cruiser (JS/TS), import-linter (Python) |
| Architecture test, JVM and Spring Boot | ArchUnit for package and dependency rules; Spring Modulith for module boundaries (see "A rule from AGENTS.md that the build does not check") |
| Concurrency, retry or state bugs | A model or a replay test that reproduces the past bug |
| Behavior of the running app (for example "deny by default") | A test against the running app (see below) |
| Files that must go together (a migration and its rollback, a route and its test) | A short script in the pre-commit hook or CI |
| Commit or PR content | A commit-msg hook or a CI step |

An architecture test sees structure (packages, dependencies, annotations). It cannot see behavior. For a behavior rule, write a test against the running app. Example for "deny by default": call every route without a login, and fail if a route is open that is not on the list of allowed routes. Keep that list in one file that a person edits on purpose (for example `public-routes.txt`).

Set the check as an error, not a warning: agents do not stop for warnings. Keep it fast (seconds), so it can run in pre-commit where possible. Write a clear message: what is wrong, the rule, and how to fix it.

Show the user: the guard and why a stronger guard does not fit, where it runs (compiler, editor/lint, pre-commit, CI), and its message.

## A rule from AGENTS.md that the build does not check

For a JVM or Spring Boot project:

1. Choose one written rule, for example "package by feature".
2. Write an ArchUnit test for it (or a Spring Modulith test for module boundaries).
3. Run the build (`mvn verify` or `gradle check`, or the repo's wrapper) and read the violations.
4. Optional: add checks for controller dependencies, field injection and logging, one at a time and each with a real mistake behind it (rule 3).
5. Add the test to CI (step 6), so that the rule is a check and not only a request.

## Step 4. Write the check

Write the check on a new branch or in a temporary git worktree. Show it (rule 1). Make one commit for this guard (rule 5).

## Step 5. Prove the check

1. Run it on the code of the past mistake (a worktree at the commit before the fix, or a fixture that copies the mistake): it must fail with the message.
2. Run it on the fix and on the full repo: it must pass. If it flags old code, show the list and ask: fix them, or add the old cases to an explicit baseline file. Never ignore them silently.
3. If it does not fail on the real mistake, it does not guard against that mistake. Change it or remove it. Do not keep it.

If a tool is not installed and cannot be installed (no network), say so, give the exact command to run, and prove what you can (for example the same pattern with `grep` on the fixture).

## Step 6. Make the check a gate

A check is not a gate until something outside the agent runs it.

1. **CI:** add the check to CI as a required check. Do not let it run only on the developer machine. This is the gate for every tool.
2. **Claude Code:** if the repo has the verify Stop hook (`.claude/hooks/verify-stop.sh`), add the check to its fast checks. If it has no Stop hook, propose the verify-skill-setup skill. It makes a Stop hook that runs the build and blocks the agent when it fails (one retry, then the agent can stop). Do not write a second hook here.

## Step 7. Shorten the written rule

After the check passes and the user agrees: remove the rule from the steering file, or shorten it to one line that links to the check (for example "No System.out in services: enforced by checkstyle rule NoSystemOut"). Long steering files hide rules; a rule that a machine enforces needs no paragraph.

If the steering file (AGENTS.md, CLAUDE.md) has no "done means" text, propose these lines:

- Run the checks yourself and report what they printed.
- Do not weaken a check to get a green build.
- The summary lists what changed, what was checked and what could not be checked.

## Step 8. Optional: comments and tests that pin the implementation

Do this only when the user asks, or after a yes to your proposal. Show each change first (rule 1).

- **Comments:** use [references/comment-triage.md](references/comment-triage.md).
- **Tests that pin the implementation:** propose to replace them with behavior tests (models, tests against a real database, end-to-end tests). Ask the user first. Never remove a test that guards security or legal behavior (rule 2).

## Done

Report: the mistake and its past occurrences, the guard and why it is the strongest that fits, where it runs (CI, Stop hook), the fail result on the past mistake and the pass result on the fix, the old cases found, the commits made, and the steering-file change.
