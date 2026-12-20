# Job: Review ready (after an agent says that a coding task is done)

A local addition of this build (not upstream). Written in ASD-STE100. Make the result cheap for the user to judge, before a commit or a pull request. The method is from Lucas Meyer's AI Engineer talk "Forget AGI, you're surrounded by low-hanging fruit", in our own words.

## Steps

1. **Clean-up pass, on the task branch only.** Review the whole change, not only the last step: simplify where you can; reuse code that should be shared; remove code that is now dead and leftovers from earlier attempts; list every shortcut that you took. Show the diff of this pass. Commit nothing yet.
2. **Diff size, split.** Run `python3 "<skill folder>/scripts/diff_split.py" <fixed point>`. It counts the added and removed lines of product code and of test code apart (and docs and other files), with the work that is not committed yet. Ask the user if the size of the product code fits the task. A large test diff can be correct; a large product diff for a small task is a warning.
3. **Fresh-context review.** Run the two axes of this skill (steps 1 to 5 of SKILL.md) in a fresh context: a sub-agent or a new session that did not write the code (RUNTIME.md section 2). Add a third brief, **Behavior**: "Find bugs and edge cases that a user can reach. For each finding, give a proof: a failing integration test, a browser script or a CLI command that shows the failure." Keep a Behavior finding only with its proof; drop the others as speculation, and say how many you dropped. Standards findings keep citing their rule, and Spec findings their spec line.
4. **Fix or list.** Fix each finding that has a proof, with its test. Or list it for the user, if the user wants to decide.
5. **Open the result where the user must judge it:** the right page, screen, endpoint or command output, with the steps to get there already done. Say in one line what the user must look at.
6. **One next step.** Offer one of these: land it (commit, push, open the pull request; only after a yes), clarify the task, or change the system so that the same problem does not come back (for example a line in the repo's agent rules, a better check, or the retro-to-checks skill).
