---
name: tdd
description: Test-driven development. Use when the user wants to build features or fix bugs test-first, mentions "red-green-refactor", or wants integration tests.
license: MIT
metadata:
  upstream: mattpocock/skills@6634aff skills/engineering/tdd
  build: "2026-12-20.2"
  additions: "Local, not upstream (keep them at the next upstream update): section When an agent writes the code and the tests (after x.com/addyosmani/status/2133821323004760171, content-triage S-20261218-2); properties.md, the property hunt (after x.com/poteto/status/2126754224843473374, S-20261130-4, merged in place of the skill invariant-property-hunt; target choice, tool ladder, step mapping, fail-on-a-break, no weakening and the coverage record after Cursor's pstack create-formal-verification-skill, MIT, own words)"
  requires: codebase-design, two-axis-review
---

# Test-Driven Development

Read [RUNTIME.md](RUNTIME.md) first. Skip it only if you already read a RUNTIME.md with the line `Build: 2026-12-20.2` in this session. If your working folder has no code, get it (RUNTIME.md section 4) before the first test.

TDD is the red → green loop. This skill is the reference that makes that loop produce tests worth keeping: what a good test is, where tests go, the anti-patterns, and the rules of the loop. Every section applies on every cycle: consult them before and during the loop, not after.

When exploring the codebase, read `GLOSSARY.md` (if it exists; older repos may call it `CONTEXT.md`) so test names and interface vocabulary match the project's domain language, and respect ADRs in the area you're touching.

## What a good test is

Tests verify behavior through public interfaces, not implementation details. Code can change entirely; tests shouldn't. A good test reads like a specification: "user can checkout with valid cart" tells you exactly what capability exists, and it survives refactors because it doesn't care about internal structure.

See [tests.md](tests.md) for examples and [mocking.md](mocking.md) for mocking guidelines.

## Seams: where tests go

A **seam** is the public boundary you test at: the interface where you observe behavior without reaching inside. Tests live at seams, never against internals.

**Test only at pre-agreed seams.** Before writing any test, write down the seams under test and confirm them with the user. No test is written at an unconfirmed seam. You can't test everything, so agreeing the seams up front is how testing effort lands on the critical paths and complex logic instead of every edge case.

Ask: "What's the public interface, and which seams should we test?" Give each proposed seam a one-line note on what it catches and what it misses.

When the shape of that interface is itself in question (how deep the module is, where the seam belongs, what the interface should expose), load the "codebase-design" skill for the vocabulary. It is the shared source of the module, interface, depth, seam, adapter, leverage and locality terms, and it is a reference to consult, not a session to run.

## Anti-patterns

- **Implementation-coupled**: mocks internal collaborators, tests private methods, or verifies through a side channel (querying the database instead of using the interface). The tell: the test breaks when you refactor but behavior hasn't changed.
- **Tautological**: the assertion recomputes the expected value the way the code does (`expect(add(a, b)).toBe(a + b)`, a snapshot derived by hand the same way, a constant asserted equal to itself), so it passes by construction and can never disagree with the code. Expected values must come from an independent source of truth: a known-good literal, a worked example, the spec.
- **Mock drift**: a boundary mock returns, raises or writes something the real dependency never would, so the test passes against behaviour that doesn't exist. Take the mock's behaviour from an independent source of truth too: a recorded response, the dependency's docs or types, a contract test.
- **Horizontal slicing**: writing all tests first, then all implementation. Bulk tests verify _imagined_ behavior: you test the _shape_ of things rather than user-facing behavior, the tests go insensitive to real changes, and you commit to test structure before understanding the implementation. Work in **vertical slices** instead: one test → one implementation → repeat, each test a **tracer bullet** that responds to what the last cycle taught you.

## When an agent writes the code and the tests

The agent can read the request wrong and make the same error in the code and in the test. These rules make that error visible.

- **Exact examples first.** Before the first test, write input and output pairs for each limit, and get the user's yes. Example: an order of 100 costs 100; an order of 101 costs 90.90.
- **Bug: reproduce first.** Write a test that fails because of the bug. Only then write the fix.
- **Big change: freeze the contract.** Agree on the end-to-end tests with the user and commit them. Do not change them during the work. If a test looks wrong, stop and ask. Check the result at 2 points or more (for example the confirmation and the order history), because one check can be satisfied by a hardcoded result.
- **Risky logic: add properties.** For prices, permissions, parsing and dates, add 2 properties or more; the user confirms that each one is true. For properties from the bug history and hidden invariants of a module, read [properties.md](properties.md).
- **Prove that the test can fail.** After it passes, break the feature on purpose, see the test fail, then restore the feature.
- **A flaky test is a bug.** Fix its cause. Do not run it again until it passes.
- **Protect the tests.** A written rule can be skipped, and an edit hook does not stop a shell command such as `sed`. Propose a CI run and a required review for changes to the test folder.

## Rules of the loop

- **Red before green.** Write the failing test first, then only enough code to pass it. Don't anticipate future tests or add speculative features.
- **One slice at a time.** One seam, one test, one minimal implementation per cycle.
- **Refactoring is not part of the loop.** It belongs to the review stage (see the `two-axis-review` skill), not the red → green implementation cycle.
