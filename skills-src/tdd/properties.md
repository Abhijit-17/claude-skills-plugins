# Property hunt: tests from fixed bugs and hidden invariants

A local addition of this build (not upstream). Written in ASD-STE100. Use it on a module with a history of repeat bugs, or before a large refactor. It writes new test files and one record file only. It changes no production code: it reports each counterexample. Ideas in steps 1, 5, 6 and 7 are from Cursor's pstack `create-formal-verification-skill` (MIT), in our own words.

## Steps

1. **Pick the target** with the user. Answer from the code and its history what you can; ask the user only what you cannot see. A good target is a promise that the code makes, where a break hurts users and tests seldom reach the failing case. Choose the most valuable target, not the easiest one to test.
2. **List the fixed bugs.** Read the git log and the issue tracker for fix commits that touched the target. For each bug, write the general rule that it broke, in one sentence.
3. **List the hidden invariants** that the code depends on: values that must stay in a range, an order that must hold, states that must not be reachable, sums that must balance. For each one, name the code that depends on it. Show the rules and invariants to the user, who confirms that each one is true.
4. **Choose the tool**: the cheapest one that answers the question, and one that the developers of the repo can install and run. Say why you chose it.
   - The same result for all inputs (ranges, sums, parsing, data structures): property tests on the real code with a library for its language (for example jqwik for Java, fast-check for TypeScript, Hypothesis for Python). This is the default. Propose a library if the repo has none, and wait for a yes.
   - The order of events, or state that several actors change: a model checker over a small model (TLA+ is the usual choice), only if the user agrees to the extra tool.
   - A property that must hold for every size: a proof tool, only where the repo already uses one.
   Do not test a hand-written copy of the logic when you can test the real code.
5. **Write the checks.** Use 2 or more properties for one rule (for example round trip, limits, idempotence, or the same result as a slow and simple version), because code that always returns the same value can pass one property. Use the names of the repo. In a model, each step that cannot be split must also be one step in the code, so that a reviewer can find it.
6. **Prove that each check can fail.**
   - For a rule from a fixed bug: in a scratch git worktree at the commit before the fix, the check must fail; on the current code it must pass.
   - For an invariant with no past bug: break the code on purpose in the scratch worktree (remove a check, change the order of 2 steps), and see the check fail. Then remove the break.
   - A check that you never saw fail proves nothing: change it or remove it.
7. **Counterexamples.** If a check fails on the current code, report the smallest input or the shortest sequence of steps that breaks it, in the terms of the code. Do not weaken the property, the model or the test to make it pass. Stop for that invariant: the fix is the user's decision.
8. **Record what is covered.** In one file next to the tests (for example `PROPERTIES.md`), write for each check: the rule, the files and functions that it covers, the commit at which you checked it, and the one command that runs all checks. When the code changes later, run the command and move the commit forward only after the checks pass on the new code.
9. **Report:** what you checked, the tool and why, the limits and assumptions (for example the input sizes), each check with its fail result, the counterexamples in plain words, the run command, and what you did not check.
