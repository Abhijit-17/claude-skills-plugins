# Job: Usage audit

Written in ASD-STE100.

## Steps

1. **Ask for `/usage`.** Ask the user to run `/usage` in Claude Code, to press `d` (last 24 hours) and `w` (last 7 days), and to paste both. Read:
   - the attribution: the share of skills, sub-agents, plugins and each MCP server;
   - the recommendations (rows of 10% or more) and the `f to fix` hint;
   - the Loops rows;
   - the `Prompt cache (main)` line in the Session block: hit share, misses, the likely cause of the last miss (v2.1.260 or later), warm or cold, and the TTL.
   Say that `/usage` counts only this machine, and that its Session block covers only the current session.

2. **Read the transcripts** (Claude Code only). Run:
   ```
   python3 "<skill folder>/scripts/usage_report.py" --days 7
   ```
   It reads `~/.claude/projects/` and prints numbers only: estimated cost by model, main chat against sub-agents, cache reads against fresh input and cache writes, the largest sessions, mid-session model switches, and cache rebuilds after an idle gap. Add `--json` for the raw numbers. If `python3` is not there, skip this step and say so. Do not open the transcript files in another way.

3. **Read the settings.** Read `~/.claude/settings.json`, the project `.claude/settings.json` and `.claude/settings.local.json`, if they exist. Note `model`, `effortLevel`, `maxEffortLevel`, `autoCompactWindow`, `autoCompactEnabled`, `idleCompaction`, `promptCacheTtl`, `subagentPromptCacheTtl`, and the `env` keys `CLAUDE_CODE_SUBAGENT_MODEL` and `CLAUDE_CODE_SUBAGENT_MODEL_FORCE`. Read the size of the user's CLAUDE.md files (lines and characters only).

4. **Find the causes.** Compare steps 1 to 3 with this list. Each cause needs a number from steps 1 or 2, or it is not in the report:
   - routine work on the largest model;
   - mid-session model switches (each one re-reads the whole chat with no cache);
   - routine work at `high`, `xhigh` or `max` effort (the app marks `max` as 3.5 times or more usage);
   - sub-agents on the main model, sub-agents with many tasks, or a large sub-agent share;
   - loops, goals or scheduled tasks with no stop condition (Loops rows, goal check-ins);
   - sessions far past a useful size (the context of each request is large, and every request sends all of it);
   - cache rebuilds after an idle gap longer than the cache lifetime (1 hour for the main chat on a subscription, 5 minutes for sub-agents);
   - a long CLAUDE.md (the docs advise less than 200 lines; `/usage` can show a "Trim CLAUDE.md" row);
   - a large fixed context: many tools, skills or MCP servers in each request.

5. **Propose fixes**, ranked by the share of cost that each one touches. For each fix give: the cause, the number, the change, and the expected effect. Typical fixes:
   - a default model for routine work (`model`), or Sonnet for routine sessions; choose the model at the start, not mid-session;
   - a lower default effort (`effortLevel`) or a cap (`maxEffortLevel`); `/usage` can apply effort rows with `f`;
   - a cheaper model for sub-agents (`env.CLAUDE_CODE_SUBAGENT_MODEL`, and `CLAUDE_CODE_SUBAGENT_MODEL_FORCE` = `1` only if every sub-agent can use it);
   - one task for each sub-agent, then end it;
   - a stop condition for each loop or goal; stop old loops in `/tasks`;
   - `/clear` between unrelated tasks; `/compact` at a natural break; a lower `autoCompactWindow`;
   - a shorter CLAUDE.md: move workflow rules into skills;
   - if the fixed context is large: do the job [Context diet](context-diet.md).
   Say what each fix costs: for example, a cheaper model can need more turns.

6. **Change, after a yes.** For each fix that the user accepts, follow rule 3 of SKILL.md: check the name in [settings.md](settings.md), show the diff, back up the file (`<file>.bak-<date>`), write, and confirm with `/status`. Some keys apply only at the next session start (`model`, `effortLevel`).

7. **Measure.** Before the change, run one typical task and note the Session block of `/usage`. After the change, in a new session, run the same task and compare. After one week, run `/usage` (`w`) and `usage_report.py --days 7` again and compare with step 1 and 2.

## Report

Write the report with these parts, in this order: **This machine** (what was measured, and the period), **Where it goes** (a table of the largest causes, each with its number), **Fixes** (ranked, each with its expected effect), **Not measured** (what the report could not see). Numbers only, no transcript text.
