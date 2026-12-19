# Job: Outcome rate (regret-free merge rate, after the merge)

Written in ASD-STE100. The regret-free merge rate is the share of merged changes that needed no revert and no follow-up fix. Measure it for agent changes and human changes side by side, for each kind of work. Use it to decide if agents get more autonomy for one kind of work.

1. **Ask** for the repo and the main branch, the period (default: the last 90 days) and the regret window (default: 14 days after the merge). Changes newer than the window are left out, because their regrets cannot show yet.
2. **Agent or human.** Propose a rule that marks each change (for example a co-author line such as "Co-Authored-By: Claude", a bot account, a branch name such as `claude/`, or a label). Run the script with that rule, show the rule and 10 examples, and ask the user to confirm it. A change that the rule cannot decide is "unknown". Do not guess.
3. **Find the regrets** with the script: reverts, and fixes that name the change (its commit or pull request) are **certain**; a fix commit in the window that changes the same files is **probable**. Check the probable ones with the user if they decide the result.
4. **Calculate** for each group (agent, human, unknown) and each kind of work (from the commit type, for example feat, fix, docs, refactor, test, chore, else "other"): changes with no regret, divided by all merged changes. Give the counts with each rate, and give 2 rates: certain regrets only, and certain plus probable. The counts must add up to the number of merged changes.
5. **Table:** agent and human for each kind of work. Mark a group with fewer than 30 changes as "too small to decide". Say that agents and people often get different work, so the groups are not equal.
6. **Propose** a higher autonomy level only for a kind of work where the agent rate is as good as the human rate or better. List the regrets that point to a missing check (for the retro-to-checks skill). The user decides.

The script reads git history only. It marks squash merges and merge commits on the main branch's first-parent line as merged changes.
