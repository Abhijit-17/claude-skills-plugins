# HANDOFF
Folder: /Users/abhijit/Downloads/WORKSPACE/SkillsPlugins
Machine: home Mac
Last agent: Claude (claude.ai Project "Skills Plugins and More", Mac folders connected)
Updated: 2026-12-19 06:00, IST (UTC+5:30)
Status: in progress

## Goal
Finish the open parts of two work lists from the Content Triage project, one part at a time:
/Users/abhijit/Downloads/WORKSPACE/ContentTriage/handoffs/HANDOFF-2026-11-25-skillsplugins-all.md (parts 3 to 9) and
/Users/abhijit/Downloads/WORKSPACE/ContentTriage/handoffs/HANDOFF-2026-11-21-skillsplugins-all.md (parts 8 to 10).
For each part: read its handoff, check overlap with managed-skills.md, show AB the risky needs and the draft, save only after a yes, test, commit.
Done means: each open part is built (or dropped by AB), committed in SkillsPlugins and agent-config, pushed with AB's yes, and recorded in the 3 copies of managed-skills.md; AB has the zip.

## State
- SkillsPlugins: branch main, last commit `b49f514` = origin/main; then the handoff commit of 2026-12-19 (not pushed).
- agent-config (/Users/abhijit/Downloads/WORKSPACE/HomeOfficeSync/agent-config): main, `d889698` = origin/main.
- Uncommitted: none. Local only: /Users/abhijit/Downloads/WORKSPACE/SkillsPlugins/skills-work/2026-12-13.1-work-automation-interview/SKILL.md (part 3 draft).

## Done (do not redo)
- 2026-11-21 list, parts 1 to 7: content-triage fixes, verify-skill-setup Stop hook, subagent-fold-audit, retro-to-checks, tech-adoption-spike, whiteboard-defense, invent-work (all built 2026-11-22/23).
- 2026-11-25 list, part 1: retro-to-checks 2026-12-13.1 (`be12ec7`), on claude.ai.
- 2026-11-25 list, part 2: became the merged skill `handoff` 2026-12-13.1 (`86df16b`), on claude.ai; agent-switch retired.
- Found the install target for Claude Code and Codex: agent-config. Synced 24 skills, removed agent-switch, AGENTS.md section 4 uses handoff (`d889698`). codex-uploads/ removed (`b49f514`). Rule text in AGENTS.md; ~/.claude/CLAUDE.md has only the import line (checked).

## Next step
Part 3 of the 2026-11-25 list (work-automation-interview): AB has the draft (shown 2026-12-13) but has not approved it. Show it again from the local-only file above, get a yes for the draft and the 4 automatic test runs, then build.

## Read order
1. /Users/abhijit/Downloads/WORKSPACE/SkillsPlugins/managed-skills.md : registry, repo rules, "Install targets".
2. /Users/abhijit/Downloads/WORKSPACE/ContentTriage/handoffs/HANDOFF-2026-11-25-skillsplugins-all.md : order of parts 3 to 9.
3. /Users/abhijit/Downloads/WORKSPACE/ContentTriage/handoffs/HANDOFF-2026-11-21-skillsplugins-all.md : parts 8 to 10 (full text inside).

## Decisions and constraints
- Open, in order: 2026-11-25 parts 3 work-automation-interview, 4 comment-triage (overlaps retro-to-checks Step 8), 5 state-machine-extract (AB: minimal skill or fold into codebase-design), 6 test-gap-filler, 7 file-token-limit-hook, 8 security-audit-team (do not build the old draft; read github.com/cloudflare/security-audit-skill first; AB decides), 9 life-interview-to-memory. Then 2026-11-21 parts 8 work-to-post, 9 home-repo-setup (check overlap with agent-config, which is already a home repo), 10 teach-from-source change list (Jane Street tutor; AB's own skill).
- Also open: retro-to-checks review-history mode (/Users/abhijit/Downloads/WORKSPACE/ContentTriage/handoffs/HANDOFF-2026-12-13-skillsplugins-retro-to-checks-review-comments.md); open audit of retro-to-checks against Matt Pocock's /retro skill. About 30 newer handoffs of 2026-12-11 to 2026-12-13 are in the same handoffs folder and are not in any list yet: ask AB.
- After each build: copy the skill folder into agent-config/skills/<name>/, commit there; a new skill needs install.sh on each Mac. AB uploads zips to claude.ai. Never push without AB's yes.

## Do not
- Do not use tools/git-agent.sh commit while other files are staged; use `git commit --only -- <paths>`.
- Do not run check-skills.py with uv in the desktop VM; use python3 (3.10 with PyYAML). Run it also without the old-zip argument when a skill gets new files on purpose.
- Do not unzip into ~/.claude/skills or ~/.agents/skills: they are links into agent-config.
- Ask for delete permission on each repo folder again after a reconnect.

## How to check
- `git -C /Users/abhijit/Downloads/WORKSPACE/SkillsPlugins status -sb` and the same for agent-config: `## main...origin/main`.
- `python3 /Users/abhijit/Downloads/WORKSPACE/SkillsPlugins/prompt-audit-2026-10-20/report/check-skills.py <src> /tmp/x` : `Result: ALL PASS`.

## Suggested skills
- handoff : checkpoints and the Next prompt. Without it: update this file after each part.
- skill-creator : build and test a new skill. Without it: 2 automatic cases, with and without the skill.

## Next prompt
    Continue the work in /Users/abhijit/Downloads/WORKSPACE/SkillsPlugins. Connect it, /Users/abhijit/Downloads/WORKSPACE/ContentTriage and /Users/abhijit/Downloads/WORKSPACE/HomeOfficeSync.
    1. Read /Users/abhijit/Downloads/WORKSPACE/SkillsPlugins/HANDOFF.md first, then the files in its "Read order".
    2. Check the state: git status -sb and git log -3 --oneline in SkillsPlugins and in HomeOfficeSync/agent-config. The last commits are the 2026-12-19 handoff commit and d889698. If the result does not match "State", tell me the difference before you change files.
    3. Continue from "Next step": part 3 of the 2026-11-25 list, work-automation-interview. Show me the draft and the risky needs again, and wait for my yes.
    Done means: each open part in "Decisions and constraints" is built or dropped by me, committed in both repos, pushed with my yes, recorded in the 3 copies of managed-skills.md, and I have the zip.
    Stop and ask me only if: a choice has no clear answer; a step is destructive; a change is outside the part.
    Keep HANDOFF.md current after each part. If you have the handoff skill, load it.
    End the run with three headings: Blocked on me, Changed, Found.

## Log
- 2026-12-11 Claude home: prompt audit (`3490abf`); git-agent.sh fix (`cf18ecd`).
- 2026-12-13 Claude home: part 1 retro-to-checks (`be12ec7`); part 2 merged skill handoff (`86df16b`).
- 2026-12-13 Claude home: agent-config found and synced (`d889698`); codex-uploads/ removed (`b49f514`); all pushed.
- 2026-12-13 Claude home: part 3 draft shown, not approved; session paused.
- 2026-12-19 Claude home: took over, wrote this handoff.
