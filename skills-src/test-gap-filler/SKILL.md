---
name: test-gap-filler
description: Find the untested files of an existing codebase, rank them by how well an agent can test them and by how much a bug there costs, and write tests and fakes for the files that the user chooses, one branch for each file, with guardrails against weak tests. Use when unit test coverage is low and the user wants to raise it, or asks "which files need tests", "add tests to this old code" or "raise our coverage", even if the user does not name the skill. Not for new features or bug fixes (use tdd).
license: MIT
metadata:
  build: "2026-12-20.1"
  source: "youtube.com/watch?v=D_4Rn6uLdQM (Kush Agrawal, Duolingo, AI Engineer): selection score, test-files-only rule, 5 tries, 30-day wait; approved as content-triage Proposal S-20261122-3. The value column, the suspect-behaviour rule and the break test are our own."
---

# Test gap filler

Raise the coverage of old code with tests that can catch a bug. An agent takes the short path to green if you let it: it changes production code, weakens tests or adds waits. The guardrails stop that. Written in ASD-STE100.

## Guardrails

1. **Test files only.** Add or change only test, fake, mock and stub files. Never change business logic. If another file must change (a build file, production code that is hard to test), stop for that file and report it.
2. **Leave the existing tests alone.** Do not change, delete, skip or silence one.
3. **No waits.** No fixed sleep and no test that depends on time, order, the network or a shared database. Use a fake clock and a fake or a local throw-away database. Never connect to a real one.
4. **Never push and never open a pull request without a yes.**
5. **Old code can be wrong.** A test on old code records what the code does, not what it must do. If a result looks like a bug, do not assert it as correct: report it and leave that case out until the user decides.

## Step 1. Measure

Read the testing guide of the repo (CLAUDE.md, AGENTS.md, a testing document), or 2 or 3 of its good tests. Note the test framework, the fakes and the commands for build, lint, test and coverage. Run the existing tests first: if they fail, stop and report. Then run the coverage tool of the repo (for example JaCoCo for Java, the coverage option of Jest or Vitest). If there is none, propose one and wait. You can list the source files that have no test file, but say that this is an estimate.

## Step 2. Rank

Give each untested file two marks, with the reason in a few words:

- **Ease:** how sure you are that a good test can be written. High: logic with clear inputs and outputs (services, repositories, validators, mappers with rules, view models). Low: legacy or tangled files, static state, concrete singletons, very large files. Skip UI layout (snapshot tests fit better), generated code and classes that only hold data.
- **Value:** what a bug there costs. Use the git log (fix commits, many changes) and the topic (money, permissions, data that is lost).

Show the top 10, high value and high ease first. List apart the files with high value and low ease: they need a design change before tests (the codebase-design skill). **Stop: the user chooses the files.** Propose 3 files for a first run, because a small run shows how the tests fail review.

## Step 3. Write the tests for one file

1. Make a git branch for the file (for example `tests/claim-service`) from the main branch. It gets only test files.
2. List the behaviours to test at the public interface: normal cases, limits, errors. Do not test private methods.
3. Write the tests and fakes in the style of the repo. Do not mix two test frameworks in one file. Take expected values from a specification, a document or a worked example where one exists, not from a copy of the logic.
4. Run build, lint and tests. Fix your test files, at most 5 tries. Then stop, and report the file as not done.

## Step 4. Prove and check

1. **Break test.** In a scratch git worktree, break the production code in 2 or 3 places (change a limit, remove a check). At least one test must fail for each break. If none fails, the test is weak: improve it or remove it. Never commit these breaks. Remove the scratch worktree after the test. If the repo has a mutation tool (for example PIT for Java), use that.
2. **Guardrail check.** Run `git diff --name-status <main branch>`: each line must be a test, fake, mock or stub file, and no existing test is changed or deleted. Look for sleeps and skipped tests in the diff. Undo your own change that breaks a guardrail.
3. Run the new tests 3 times: the result must be the same.

## Step 5. Hand over

Make one commit for each file. Write the pull request text with the first line "Agent-written tests", then: the behaviours covered, the break test result, the suspect behaviour, coverage before and after. Show it, and push or open the pull request only after a yes. Then go to the next file.

If a reviewer rejects a file, write down the reason and do not try that file again for 30 days, unless the user asks. If the same reason comes 2 times, propose a rule or a check for it (the retro-to-checks skill, if it is installed).

## Report

A table: file, coverage before and after, tests added, break test result, status (done, not done, skipped) and why. Then the suspect behaviours, the files that need a design change, and the failure reasons that repeat.

This skill is for one session. It has no pipeline: no queue, no scheduled fan-out, no automatic fix of pull requests.
