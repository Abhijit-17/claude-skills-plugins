# Job: Morning (start of the day, "my open work")

Written in ASD-STE100.

1. **Read the last plan.** Read the newest plan file in `plan_folder`. If there is none, skip to step 3.
2. **Recheck it.** Run the collector with `--since` the date of that plan. For each priority, mark it **valid**, **done** (with the evidence) or **changed** (with what changed).
3. **Sort what needs the user** into these groups, and show only the groups that have items:
   - **Stuck:** failed CI runs, a handoff that says "in progress" but did not change for 7 days or more, uncommitted or unpushed work older than 1 day. For each, read the last error or the "Next step" line, and propose one action. Act only after the user says yes.
   - **Questions for the user:** open `Decide` lines, lines in a handoff that say that the user decides (for example "AB decides") or "ask the user", review comments that ask the user. Step through them one at a time, only if the user wants that now.
   - **Review queue:** pull requests where the user's review is requested. Show first the verification file of each pull request (for example `verifications/<number>.md`), if the repo has one: what was checked, and what was not. Mark a pull request with no verification file.
   - **Ready to start:** open checklist lines and approved items that wait (for example a queue line with no "done"), and learning workspaces with no activity for 7 days or more. Propose which to start today. Start nothing without a yes.
4. **New urgent items** go above the plan priorities: an unfixed risk, a deadline today or tomorrow, a failed CI run on the main branch.
5. **Show the first move** of priority number 1, and stop.
