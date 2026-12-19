# HANDOFF
Folder: /Users/abhijit/Downloads/WORKSPACE/SkillsPlugins
Machine: home Mac
Last agent: Claude (claude.ai Project "Skills Plugins and More", Mac folders connected)
Updated: 2026-12-19 18:10, IST
Status: in progress

## Goal
Do the open Skills Plugins work in AB's order of 2026-12-19, one item at a time: P1 content-triage Tracks (done), P2 handoff auto-handoff hook (done), P3 teach-from-source changes (done), then a table of the unlisted handoffs for AB to choose from, then the rest of the two old lists:
/Users/abhijit/Downloads/WORKSPACE/ContentTriage/handoffs/HANDOFF-2026-11-25-skillsplugins-all.md (parts 3 to 9) and
/Users/abhijit/Downloads/WORKSPACE/ContentTriage/handoffs/HANDOFF-2026-11-21-skillsplugins-all.md (parts 8 and 9; part 10 is in P3).
For each part: read its handoff, check overlap with managed-skills.md, show AB the risky needs and the draft, save only after a yes, test, commit.
Done means: each open part is built (or dropped by AB), committed in SkillsPlugins and agent-config, pushed with AB's yes, and recorded in the 3 copies of managed-skills.md; AB has the zip.

## State
- SkillsPlugins: branch main; last commit = "HANDOFF: P3 teach-from-source 1.3.0 done", pushed.
- agent-config (/Users/abhijit/Downloads/WORKSPACE/HomeOfficeSync/agent-config): main; last commit = "teach-from-source 1.3.0", pushed.
- teach-from-source clone (/Users/abhijit/Downloads/WORKSPACE/GITHUB/SKILLS/teach-from-source, public repo): main = origin/main = `e0adad8` (1.2.0 and 1.3.0), pushed 2026-12-19 with AB's yes. Tag and release v1.3.0 published (AB), asset checked.
- Uncommitted: none. Local only: /Users/abhijit/Downloads/WORKSPACE/SkillsPlugins/skills-work/2026-12-13.1-work-automation-interview/SKILL.md (part 3 draft).

## Done (do not redo)
- 2026-12-20: spotlight-index-audit 2026-12-20.1 (#28; first build 2026-12-19.1 had a count query that gave 0 everywhere; fixed and self-check added). AB's real run on the home Mac PASS; AB excludes /Users/abhijit/Downloads/WORKSPACE in Search Privacy, and the after-check passed (WORKSPACE gone from the table, /Applications 53, Spotlight CPU 3.1%). In agent-config (install.sh on each Mac). On claude.ai (checked). Office Mac: run it there too.
- 2026-12-19: new own skill db-query-index-audit 2026-12-19.1 (#21; scripts/sql_log_summary.py). In agent-config (install.sh on each Mac). On claude.ai (checked). Real test on the office Mac (Spring Boot and Oracle repos).
- 2026-12-19: to-spec build 2026-12-19.1 (#19: job Decisions with defaults, DECISIONS.md); source now in skills-src/to-spec/. On claude.ai (checked).
- 2026-12-19: new own skill agent-ready-repo-audit 2026-12-19.1 (#14; scripts/suppressions.py). In agent-config (install.sh on each Mac). On claude.ai (checked).
- 2026-12-19: new own skill merge-risk-score 2026-12-19.1 (#12 with its policy mode, #13 regret-free-merge-rate merged in as job Outcome rate; scripts/regrets.py). In agent-config (install.sh on each Mac). On claude.ai (checked).
- 2026-12-19: two-axis-review build 2026-12-19.1 (#11: job Review ready, scripts/diff_split.py); source now in skills-src/two-axis-review/. On claude.ai (checked).
- 2026-12-19: new own skill my-open-work 2026-12-19.1 (#9 with #10 dream-queue merged in); config on each Mac at ~/.config/my-open-work/config.md (home: LEARNING, ContentTriage, BrainDump; plan folder WORKSPACE/daily). In agent-config (install.sh on each Mac). On claude.ai (checked). First real run: "wrap up" one evening, "my open work" the next morning.
- 2026-12-19: tdd build 2026-12-19.1 (#7 agent-proof test rules; #8 property hunt in properties.md, with 6 ideas from Cursor's pstack formal-verification skill); source now in skills-src/tdd/. On claude.ai (checked).
- 2026-12-19: diagnosing-bugs build 2026-12-19.1 (#6: code read last, control run, cited objections, first-layer data source); source now in skills-src/diagnosing-bugs/. On claude.ai (checked).
- 2026-12-19: usage-audit build 2026-12-19.3: job Setting compare (#3 code-mode-compare merged in), usage_report.py --last N. On claude.ai (checked). Real off/on test waits for AB's terminal.
- 2026-12-19: agent-config-audit build 2026-12-19.2 (an AWS key ID in a signed URL is a low finding). On claude.ai (checked).
- 2026-12-19: GSD removed from the home Mac (9 hook entries, 81 files and folders moved to ~/.claude-gsd-removed-20261219-191530; AB tested: PASS). Office Mac: run agent-config/claude/tools/remove_gsd.py after the next copy. The AWS key ID finding was GitHub's (a Git LFS signed URL): nothing to rotate.
- 2026-12-19: new own skill agent-config-audit 2026-12-19.1 (#1, with #2 unattended-run-guardrails merged in as job "Unattended run"; AB's condition: settings, MCP configs and transcripts are read only through scripts that remove secrets). In agent-config (install.sh on each Mac). On claude.ai (checked). `~/.claude` test PASS (AB, home Mac): no secret values in the output.
- 2026-12-19: retro-to-checks build 2026-12-19.1: jobs Text audit (#4 context-text-ablation), Review history (retro-to-checks-review-comments with the Uber incidents Proposal), Friction log (#15 agent-friction-log); AB approved. In agent-config. On claude.ai (checked). Real test deferred by AB: no repo with 100 or more review comments yet; test Review history when one exists, and Friction log on one real agent task.
- 2026-12-19: handoff build 2026-12-19.3 (the hook finds a recorded handoff file in a subfolder); on claude.ai (checked).
- 2026-12-19: new own skill usage-audit 2026-12-19.2 (first named claude-usage-audit, renamed: claude.ai refuses "claude" in a skill name; from HANDOFF-2026-12-13-skillsplugins-claude-usage-audit.md, merged with the claude-code-context-diet handoff of 2026-12-12 as job "Context diet"; AB's Q1 to Q4: merge, no proxy, numbers-only script, propose-only settings changes). check-skills ALL PASS; script tests on test transcripts pass. In agent-config (each Mac needs install.sh). AB uploads the zip. Not tested on AB's real logs (the VM cannot open ~/.claude): AB runs usage_report.py in Claude Code on the home Mac.
- 2026-12-19: content-triage build 2026-12-19.2 (left-out Tips leave the count; from HANDOFF-2026-12-19-skillsplugins-content-triage-left-out-tips.md; AB approved, rule 3 included). In agent-config. AB uploads the zip.
- P3 (2026-12-19): teach-from-source 1.3.0 (C1 diagnostic, C2 tutor loop in chat, C3 `practiced` needs 2 checks, C4 3-line lesson note, C5 mixed tests; C6 levels and C7 3 recall questions rejected by AB; ADR 0008). 1.2.0 patch committed first in the clone, without Co-Authored-By lines. 79 unit tests OK; build-cowork-zip drift check ok. Zip /Users/abhijit/Downloads/WORKSPACE/SkillsPlugins/Claude outputs/teach-from-source-1.3.0-tutor.zip (SHA-256 26d9b9d3...); in agent-config. AB uploads it. Test on lesson 0001 of /Users/abhijit/Downloads/LEARNING/low-level-design when AB starts that course.
- 2026-11-21 list, parts 1 to 7: content-triage fixes, verify-skill-setup Stop hook, subagent-fold-audit, retro-to-checks, tech-adoption-spike, whiteboard-defense, invent-work (all built 2026-11-22/23).
- 2026-11-25 list, part 1: retro-to-checks 2026-12-13.1 (`be12ec7`), on claude.ai.
- 2026-11-25 list, part 2: became the merged skill `handoff` 2026-12-13.1 (`86df16b`), on claude.ai; agent-switch retired.
- P2 (2026-12-19): handoff build 2026-12-19.1 (auto-handoff job; script in agent-config/claude/hooks/; hooks in settings.office.json; hooks added on the home Mac; live test PASSED), then 2026-12-19.2 (Close and Checkpoint follow the template order; fix from the live test). AB: upload the 2026-12-19.2 zip.
- P1 (2026-12-19): content-triage build 2026-12-19.1 (Tracks, Tips, Settings List, ADR 0012); in agent-config; zip given to AB (claude.ai upload and the backfill in the Content Triage project are AB's).
- Found the install target for Claude Code and Codex: agent-config. Synced 24 skills, removed agent-switch, AGENTS.md section 4 uses handoff (`d889698`). codex-uploads/ removed (`b49f514`). Rule text in AGENTS.md; ~/.claude/CLAUDE.md has only the import line (checked).

## Next step
Work the queue of AB's table of 2026-12-19 (see "Decisions and constraints", line "Queue"), one item at a time: draft, show the diff, save after a yes, test, push both repos. The builds of AB's table are done. Next: the old lists (line below "Queue"), from 2026-11-25 part 3 work-automation-interview; ask AB first if he wants to change that order. Also open: the 2 Project copies of managed-skills.md are behind (the file is too big for one read; find another way).

## Read order
1. /Users/abhijit/Downloads/WORKSPACE/SkillsPlugins/managed-skills.md : registry, repo rules, "Install targets".
2. /Users/abhijit/Downloads/WORKSPACE/ContentTriage/handoffs/HANDOFF-2026-11-25-skillsplugins-all.md : order of parts 3 to 9.
3. /Users/abhijit/Downloads/WORKSPACE/ContentTriage/handoffs/HANDOFF-2026-11-21-skillsplugins-all.md : parts 8 to 10 (full text inside).

## Decisions and constraints
- AB's answers of 2026-12-19: Q2 a Combined Proposal for a skill that does not exist says "build <skill>"; Q3 the Tracks backfill runs in the Content Triage project; Q5 the 3 teach-from-source handoffs (2026-11-21 part 10, 2026-12-13 tutor-rules, 2026-12-19 learning-changes) are one item (P3); Q6 after P1 to P3, a one-line table of the unlisted handoffs, AB picks; Q7 push both repos after each item when its tests pass.
- P3 prompt (AB): "Read /Users/abhijit/Downloads/WORKSPACE/ContentTriage/handoffs/HANDOFF-2026-12-19-skillsplugins-teach-from-source-learning-changes.md. Compare it with the current teach-from-source skill and propose one diff. Let me accept or reject each change. Do not change the skill before that." Also use the 2026-12-13 tutor-rules handoff and 2026-11-21 part 10.
- After P1 to P3, open in order: 2026-11-25 parts 3 work-automation-interview, 4 comment-triage (overlaps retro-to-checks Step 8), 5 state-machine-extract (AB: minimal skill or fold into codebase-design), 6 test-gap-filler, 7 file-token-limit-hook, 8 security-audit-team (do not build the old draft; read github.com/cloudflare/security-audit-skill first; AB decides), 9 life-interview-to-memory. Then 2026-11-21 parts 8 work-to-post, 9 home-repo-setup (check overlap with agent-config, which is already a home repo), 10 teach-from-source change list (Jane Street tutor; AB's own skill).
- Queue (AB's table of the unlisted handoffs, 2026-12-19; files in /Users/abhijit/Downloads/WORKSPACE/ContentTriage/handoffs/): (none left). Backlog: #16 post-pr-followup (until AB uses /ship), #17 agent-use-case-gate, #18 judge-evidence-audit, #20 shadow-parity-loop (until a rewrite starts), #22 perf-comparison-workflow, #24 agents-schema-map. Dropped: #5 fast-hook-check, #23 spring-boot-claude-setup, #25 pqc-crypto-inventory, #26 reframe-expert-words, #27 skills-over-mcp-server. Done: #1 and #2 (agent-config-audit), #3 (usage-audit job Setting compare), #6 (diagnosing-bugs 2026-12-19.1), #7 and #8 (tdd 2026-12-19.1), #9 and #10 (my-open-work 2026-12-19.1), #11 (two-axis-review 2026-12-19.1), #12 and #13 (merge-risk-score 2026-12-19.1), #14 (agent-ready-repo-audit 2026-12-19.1), #19 (to-spec 2026-12-19.1), #21 (db-query-index-audit 2026-12-19.1), #28 (spotlight-index-audit 2026-12-19.1), #4 context-text-ablation and #15 agent-friction-log and retro-to-checks-review-comments (all in retro-to-checks 2026-12-19.1). Then the old lists (line above).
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
    2. Check the state: git status -sb and git log -3 --oneline in SkillsPlugins and in HomeOfficeSync/agent-config (see "State"). If the result does not match "State", tell me the difference before you change files.
    3. Continue from "Next step": the next item of the Queue.
    Done means: the table of unlisted handoffs is shown to me, then each open part in "Decisions and constraints" is built or dropped by me; each is committed and pushed in both repos, recorded in the 3 copies of managed-skills.md, and I have the zip.
    Stop and ask me only if: a choice has no clear answer; a step is destructive; a change is outside the part.
    Keep HANDOFF.md current after each part. If you have the handoff skill, load it.
    End the run with three headings: Blocked on me, Changed, Found.

## Log
- 2026-12-11 Claude home: prompt audit (`3490abf`); git-agent.sh fix (`cf18ecd`).
- 2026-12-13 Claude home: part 1 retro-to-checks (`be12ec7`); part 2 merged skill handoff (`86df16b`).
- 2026-12-13 Claude home: agent-config found and synced (`d889698`); codex-uploads/ removed (`b49f514`); all pushed.
- 2026-12-13 Claude home: part 3 draft shown, not approved; session paused.
- 2026-12-19 Claude home: took over, wrote this handoff.
- 2026-12-19 Claude home: new order P1 to P3 (AB); P1 content-triage 2026-12-19.1 built, committed and pushed in both repos.
- 2026-12-19 Claude home: P2 handoff 2026-12-19.1 (auto-handoff hooks) built, committed and pushed in both repos.
- 2026-12-19 Claude home: live hook test PASSED (AB); fix 2026-12-19.2 built, committed and pushed.
- 2026-12-19 Claude home: P3 teach-from-source 1.3.0 approved (C1 to C5) and built; agent-config and SkillsPlugins pushed; on claude.ai (checked); public repo pushed (`e0adad8`); release v1.3.0 published by AB and checked.
- 2026-12-19 Claude home: content-triage 2026-12-19.2 (left-out Tips) built, committed and pushed in both repos; on claude.ai (checked).
- 2026-12-19 Claude home: new skill usage-audit (context-diet merged in) built and pushed; renamed from claude-usage-audit (2026-12-19.2); on claude.ai (checked); real-log test PASS (AB).
