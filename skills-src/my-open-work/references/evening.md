# Job: Evening (end of the day, plan for tomorrow)

Written in ASD-STE100.

1. **Collect.** Run the collector with `--since` the date of the newest plan file (or the last 3 days if there is none). Add what the collector cannot see, from this conversation: the work done today, the decisions and their reasons, the dead ends (what failed and why), long jobs that still run, and release steps that the project rules name. You may ask the user one question, at most.
2. **Sort each finding into one group:**
   - **Risk tonight:** work that can be lost or break (uncommitted changes, an unpushed branch, a failed CI run on the main branch). Give the fix command for each, marked "not run". Do not run it.
   - **Waiting on the user**, **waiting on others**, **in flight**, **deadlines in the next 72 hours**, **important, not urgent**, **parked** (with the reason), **done today** (with the commit, the pull request or the file).
3. **Pick at most 3 priorities for tomorrow**, in this order: unfixed risk, waiting on the user, deadlines, work in flight while the context is fresh, important work. For each priority write:
   - **What:** a verb and an object.
   - **Why now:** one clause, with its evidence.
   - **First move:** one action that takes less than 15 minutes.
   - **Done when:** a result that the user can see.
   "Tomorrow is open" is a correct answer when nothing qualifies.
4. **Write the plan file** `<plan_folder>/YYYY-MM-DD.md` for tomorrow's date, with the format in [plan-template.md](plan-template.md). Use absolute dates. Before 05:00, the night belongs to the previous date. If the file exists, update it; do not make a second file.
5. **Reply in one screen** (rule 6 of SKILL.md): the risks, the 3 priorities, the path of the plan file. Stop.
