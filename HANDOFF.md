# HANDOFF
Folder: /Users/abhijit/Downloads/WORKSPACE/SkillsPlugins
Machine: home Mac
Last agent: Claude (claude.ai Project "Skills Plugins and More", Mac folders connected)
Updated: 2026-12-20 18:50, IST
Status: in progress

## Goal
Do the open Skills Plugins work in AB's order, one item at a time. AB's table of the unlisted handoffs (2026-12-19) is done. Now the old lists: /Users/abhijit/Downloads/WORKSPACE/ContentTriage/handoffs/HANDOFF-2026-11-25-skillsplugins-all.md (parts 6 to 9; parts 3 to 5 are built), then /Users/abhijit/Downloads/WORKSPACE/ContentTriage/handoffs/HANDOFF-2026-11-21-skillsplugins-all.md (parts 8 and 9).
Done means: each open part is built (or dropped by AB), committed and pushed in SkillsPlugins and agent-config, recorded in managed-skills.md, uploaded by AB to claude.ai and checked equal to the zip.

## State
- SkillsPlugins: the codebase-design 2026-12-20.1 commit (it holds this file) is on top of `407d7a3`. Clean.
- agent-config (/Users/abhijit/Downloads/WORKSPACE/HomeOfficeSync/agent-config): main = `1cc4763`. Clean.
- teach-from-source clone (/Users/abhijit/Downloads/WORKSPACE/GITHUB/SKILLS/teach-from-source, public): main = origin/main = `e0adad8`, tag and release v1.3.0.
- Local only (gitignored): managed-skills.md, check-skills.py, old-builds/, skills-work/.

## Done (do not redo)
- 2026-12-20: 2026-11-25 part 3 work-automation-interview 2026-12-20.1 built, AB approved, on claude.ai (checked).
- 2026-12-20: 2026-11-25 part 4 comment-triage built as a job of retro-to-checks 2026-12-20.1, AB approved, on claude.ai (checked).
- 2026-12-20: 2026-11-25 part 5 state-machine-extract built as STATE-MACHINES.md in codebase-design 2026-12-20.1 (AB: option A). NOT on claude.ai yet: AB uploads /Users/abhijit/Downloads/WORKSPACE/SkillsPlugins/codebase-design.zip, then check it against the zip.
- 2026-12-20: spotlight-index-audit 2026-12-20.1 (#28; 2026-12-19.1 had a count query that gave 0 everywhere; now `public.item` and a self-check). AB's real run and after-check PASS; AB excluded /Users/abhijit/Downloads/WORKSPACE in Search Privacy. On claude.ai (checked).
- 2026-12-19, AB's table, all on claude.ai (checked), details in managed-skills.md: agent-config-audit 2026-12-19.2 (#1, #2), usage-audit 2026-12-19.3 (#3, context-diet), retro-to-checks 2026-12-19.1 (#4, #15, review-comments), diagnosing-bugs (#6), tdd (#7, #8), my-open-work (#9, #10), two-axis-review (#11), merge-risk-score (#12, #13), agent-ready-repo-audit (#14), to-spec (#19), db-query-index-audit (#21), all 2026-12-19.1.
- 2026-12-19: P1 content-triage 2026-12-19.1 and .2; P2 handoff 2026-12-19.1 to .3 (auto-handoff hook); P3 teach-from-source 1.3.0 (public repo, release). All on claude.ai (checked).
- 2026-12-19: GSD removed from the home Mac (agent-config/claude/tools/remove_gsd.py; AB tested PASS). AWS key ID finding was a Git LFS signed URL: nothing to rotate.
- Earlier: 2026-11-21 list parts 1 to 7; 2026-11-25 list parts 1 (retro-to-checks) and 2 (handoff). agent-config is the install target for Claude Code and Codex.

## Next step
2026-11-25 part 6 test-gap-filler: the draft is in /Users/abhijit/Downloads/WORKSPACE/SkillsPlugins/skills-work/2026-12-20.1-test-gap-filler/test-gap-filler/SKILL.md (not approved). Source: /Users/abhijit/Downloads/WORKSPACE/ContentTriage/handoffs/HANDOFF-2026-11-25-skillsplugins-test-gap-filler.md. Show AB the draft and the risky needs.

## Read order
1. /Users/abhijit/Downloads/WORKSPACE/SkillsPlugins/managed-skills.md : registry, repo rules, "Install targets".
2. /Users/abhijit/Downloads/WORKSPACE/ContentTriage/handoffs/HANDOFF-2026-11-25-skillsplugins-all.md : parts 3 to 9.
3. /Users/abhijit/Downloads/WORKSPACE/ContentTriage/handoffs/HANDOFF-2026-11-21-skillsplugins-all.md : parts 8 and 9.

## Decisions and constraints
- Open, in order: 2026-11-25 parts 6 test-gap-filler, 7 file-token-limit-hook, 8 security-audit-team (do not build the old draft; read github.com/cloudflare/security-audit-skill first; AB decides), 9 life-interview-to-memory. Then 2026-11-21 parts 8 work-to-post, 9 home-repo-setup (check overlap with agent-config).
- Backlog (AB, 2026-12-19): #16 post-pr-followup, #17 agent-use-case-gate, #18 judge-evidence-audit, #20 shadow-parity-loop, #22 perf-comparison-workflow, #24 agents-schema-map. Dropped: #5, #23, #25, #26, #27.
- Per item: draft or diff to AB, save after a yes, check-skills.py ALL PASS, zip, copy to agent-config/skills/<name>/, commit both repos by explicit paths, push (AB's Q7 yes covers items whose tests pass). AB uploads the zip; then check the claude.ai copy against the zip.
- A skill name must not contain "claude" or "anthropic" (claude.ai refuses it; check-skills.py fails it).
- Never move office code, data or secrets to a personal machine, repo or Project. Never change AB's settings files without a yes. Never push the ContentTriage data folder.
- Open checks that wait for AB: usage-audit Code Mode off/on run; retro-to-checks on a repo with 100+ review comments; my-open-work first Evening and Morning; merge-risk-score on 3 real PRs; agent-ready-repo-audit full audit; to-spec on a real design question; teach-from-source lesson 0001 of /Users/abhijit/Downloads/LEARNING/low-level-design.
- Office Mac: copy agent-config, run install.sh, remove_gsd.py, my-open-work config, db-query-index-audit test, spotlight-index-audit run.
- Not decided by AB: update of the adapted Matt Pocock skills (upstream HEAD `6634aff`, 2026-12-20). REA 7.2.0 is out; AB said wait.
- The Project copy of managed-skills.md is behind (the file is too big for one read).

## Do not
- Do not use tools/git-agent.sh commit while other files are staged; never `git add -A`.
- Do not run check-skills.py with uv in the VM; use python3. Do not unzip into ~/.claude/skills or ~/.agents/skills (links into agent-config).
- Delete permission lapses after a pause: ask again; remove only our own git lock files.
- Git tag push and GitHub release creation are blocked in the claude.ai session: AB does them.

## How to check
- `git -C /Users/abhijit/Downloads/WORKSPACE/SkillsPlugins status -sb` and the same for agent-config : `## main...origin/main`.
- `python3 /Users/abhijit/Downloads/WORKSPACE/SkillsPlugins/prompt-audit-2026-10-20/report/check-skills.py <src> /tmp/x` : `Result: ALL PASS`.

## Suggested skills
- handoff : checkpoints and the Next prompt. Without it: update this file after each part.
- skill-creator : build and test a new skill. Without it: 2 test cases, with and without the skill.

## Next prompt
    Continue the work in /Users/abhijit/Downloads/WORKSPACE/SkillsPlugins. Connect it, /Users/abhijit/Downloads/WORKSPACE/ContentTriage and /Users/abhijit/Downloads/WORKSPACE/HomeOfficeSync.
    1. Read /Users/abhijit/Downloads/WORKSPACE/SkillsPlugins/HANDOFF.md first, then the files in its "Read order".
    2. Check the state: git status -sb and git log -3 --oneline in SkillsPlugins (expect the codebase-design commit after 407d7a3) and in HomeOfficeSync/agent-config (expect 1cc4763). If the result does not match "State", tell me the difference before you change files.
    3. Continue from "Next step": 2026-11-25 part 6 test-gap-filler; show me the draft first.
    Done means: each open part in "Decisions and constraints" is built or dropped by me, pushed in both repos, recorded in managed-skills.md, and checked on claude.ai after my upload.
    Stop and ask me only if: a choice has no clear answer; a step is destructive; a change is outside the part.
    Keep HANDOFF.md current after each part. Write in ASD-STE100 with full paths. If you have the handoff skill, load it.
    End the run with three headings: Blocked on me, Changed, Found.

## Log
- 2026-12-11 to 2026-12-13 Claude home: prompt audit, parts 1 and 2 of 2026-11-25, agent-config sync; part 3 draft shown, not approved.
- 2026-12-19 Claude home: took over; P1, P2, P3 built and pushed; teach-from-source v1.3.0 released (AB).
- 2026-12-19 Claude home: content-triage .2, usage-audit (renamed from claude-usage-audit), handoff .3, retro-to-checks, agent-config-audit, GSD removed.
- 2026-12-19 Claude home: AB's table builds #6 to #21 done, each on claude.ai (checked).
- 2026-12-20 Claude home: spotlight-index-audit 2026-12-20.1 (query fix after AB's real run); after-check PASS; on claude.ai (checked).
- 2026-12-20 00:45 Claude home: session closed with this handoff.
- 2026-12-20 12:40 Claude home: took over; part 3 work-automation-interview 2026-12-20.1 built and committed; registry update check done.
- 2026-12-20 18:35 Claude home: part 3 checked on claude.ai; part 4 built as a job of retro-to-checks 2026-12-20.1 and committed.
- 2026-12-20 18:50 Claude home: part 4 checked on claude.ai; part 5 built as STATE-MACHINES.md in codebase-design 2026-12-20.1 and committed.
