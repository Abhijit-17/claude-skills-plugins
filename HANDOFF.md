# HANDOFF
Folder: /Users/abhijit/Downloads/WORKSPACE/SkillsPlugins
Machine: home Mac
Last agent: Claude (claude.ai Project chat "Skills Plugins and More", Mac folder connected)
Updated: 2026-12-13 16:30, IST (UTC+5:30)
Status: in progress

## Goal
Do the 9 parts of /Users/abhijit/Downloads/WORKSPACE/ContentTriage/handoffs/HANDOFF-2026-11-25-skillsplugins-all.md in order, one at a time. For each part: read its handoff, compare with the installed skills (managed-skills.md), show AB the risky needs and the draft or diff before saving, commit after each part. AB uploads each zip to claude.ai himself.
Done means: all 9 parts are built (or decided against by AB), committed, pushed with AB's yes, and recorded in the 3 copies of managed-skills.md.

## State
- Branch: main   Last commit: the handoff commit of part 2 (see `git log -1`); part 1 is `be12ec7`.
- Uncommitted changes: none in tracked files.

## Done (do not redo)
- Part 1: retro-to-checks build 2026-12-13.1, commit `be12ec7`, pushed, on claude.ai (SHA-256 checked).
- Part 2: became the merged own skill `handoff` 2026-12-13.1 (replaces the Matt Pocock handoff, agent-switch and the task-handover-prompt draft; decided with AB in a grilling session). 6 automatic test cases passed (results: /Users/abhijit/Downloads/WORKSPACE/SkillsPlugins/skills-work/2026-12-13.1-handoff/results.md). Codex bundle rebuilt. `codex-uploads/` committed.

## Next step
Part 3: read /Users/abhijit/Downloads/WORKSPACE/ContentTriage/handoffs/HANDOFF-2026-11-25-skillsplugins-work-automation-interview.md, check overlap with the installed skills, and show AB the draft and the risky needs before saving.

## Read order
1. /Users/abhijit/Downloads/WORKSPACE/SkillsPlugins/managed-skills.md : registry and repo rules (local only).
2. /Users/abhijit/Downloads/WORKSPACE/ContentTriage/handoffs/HANDOFF-2026-11-25-skillsplugins-all.md : the 9-part order.

## Decisions and constraints
- AB uploads zips to claude.ai and the Codex bundle to Codex himself. Never upload.
- Never push without AB's yes. Never push the ContentTriage data folder.
- Open: /Users/abhijit/Downloads/WORKSPACE/ContentTriage/handoffs/HANDOFF-2026-12-13-skillsplugins-retro-to-checks-review-comments.md (review-history mode for retro-to-checks): do after part 9.

## Do not
- Do not forget agent-config: after each new build, copy the skill folder into /Users/abhijit/Downloads/WORKSPACE/HomeOfficeSync/agent-config/skills/<name>/, commit there, push with AB's yes (rule in managed-skills.md, "Install targets").
- Do not use `tools/git-agent.sh commit` when other files are staged: it runs a plain `git commit` and takes them too. Use `git commit --only -- <paths>`.
- Do not run check-skills.py with `uv --python 3.13` in the desktop VM (no Python 3.13 offline). Use `python3` (3.10 with PyYAML).
- check-skills.py with an old-zip folder reports FAIL "same file list" when a skill gets new files on purpose; run it also without the third argument.

## How to check
- `git -C /Users/abhijit/Downloads/WORKSPACE/SkillsPlugins status -sb` : `## main...origin/main`, no changes.
- `python3 prompt-audit-2026-10-20/report/check-skills.py <src> /tmp/x` from the folder : `Result: ALL PASS`.

## Suggested skills
- handoff : checkpoints and the Next prompt. Without it: update this file after each part.
- skill-creator : building and testing a new skill. Without it: 2 test cases, with and without the skill.

## Next prompt
    Continue the work in /Users/abhijit/Downloads/WORKSPACE/SkillsPlugins (connect it, and connect /Users/abhijit/Downloads/WORKSPACE/ContentTriage).
    1. Read /Users/abhijit/Downloads/WORKSPACE/SkillsPlugins/HANDOFF.md first, then the files in its "Read order".
    2. Check the state: git status -sb and git log -3 --oneline. If the result does not match "State", tell me the difference before you change files.
    3. Continue from "Next step": part 3, work-automation-interview.
    Done means: part 3 is built, tested, committed, and recorded in the 3 copies of managed-skills.md; I have the zip.
    Stop and ask me only if: a choice has no clear answer; a step is destructive; a change is outside the part.
    Keep HANDOFF.md current after each step that changes files. If you have the handoff skill, load it.
    End the run with three headings: Blocked on me, Changed, Found.

## Log
- 2026-12-11 Claude home: prompt audit (4 skills rebuilt, `3490abf`); git-agent.sh fix `cf18ecd`; pushed.
- 2026-12-13 12:00 Claude home: part 1, retro-to-checks 2026-12-13.1, `be12ec7`, pushed by AB.
- 2026-12-13 16:30 Claude home: part 2, merged skill handoff 2026-12-13.1; pushed.
- 2026-12-13 20:15 Claude home: found agent-config (Claude Code and Codex read skills from it); synced 24 skills, removed agent-switch (`d889698` there); removed codex-uploads/ here.
