# HANDOFF
Repo root: /Users/abhijit/Downloads/WORKSPACE/SkillsPlugins
Mac: home
Last agent: Claude
Updated: 2026-12-11 23:15, IST (UTC+5:30)
Status: in progress

## Goal
Prompt audit (Anthropic claude-api skill, `prompt-audit`) of all SKILL.md files in this repo, then apply the approved hunks, rebuild the zips, and push. Target model: Claude Opus 5.5.

## State
- Branch: main   Last code commit: `3490abf` prompt audit 2026-12-11 (pushed; `origin/main` = `3490abf`). This HANDOFF.md is in the checkpoint commit after it.
- Side task, done: `tools/git-agent.sh` build 2026-12-11.1, commit `cf18ecd` (pushed 2026-12-11). Line 60 used `mapfile`, which macOS bash 3.2 does not have; a `while read` loop replaces it. Tested on /bin/bash 3.2; the VM (bash 4 or later) was not tested. The Data Folder copy is updated. Source of the task: /Users/abhijit/Downloads/WORKSPACE/ContentTriage/handoffs/HANDOFF-2026-12-11-skillsplugins-git-agent-macos-bash.md
- Done:
  - Audit of the 21 SKILL.md files that have a source in the repo (8 in `skills-src/`, 13 at their latest build in `skills-work/`). The repo has no CLAUDE.md of its own. `reverse-engineer-anything` was not audited (third-party, no source copy in the repo).
  - 6 hunks applied (AB approved all 6):
    - content-triage `2026-12-11.2`: the glossary line says the glossary is in the skills repo and a run does not read it (Rule 3); the dead fallback to `SkillsPlugins/content-triage/data/` was removed (it contradicted Rule 5); "off by default since 2026-11-22" became "off by default".
    - invent-work `2026-12-11.1`: in Step 1, a sentence that could be read as "do not ask for the listed documents" was rewritten.
    - diagnosing-bugs `2026-12-11.1`: the booster "Be aggressive. Be creative. Refuse to give up." was removed (upstream text).
    - to-spec `2026-12-11.1`: "A LONG …" and "extremely extensive" became "A numbered list of user stories that covers every behaviour of the feature" (upstream text).
  - The 4 zips were rebuilt into `skills/` and the root. `check-skills.py` ALL PASS. Each zip is equal to its source, file by file.
  - The old zips were kept for rollback in `old-builds/` (see Open files).
  - `README.md` and `managed-skills.md` (local only) were updated. Commit `3490abf` was pushed.
- Uncommitted changes: none in tracked files. `codex-uploads/` is untracked and is not part of this work. Leave it alone.

## Next step
AB: for each of the 4 skills, compare the claude.ai copy with the old zip in its rollback folder (rule of 2026-11-27 in `managed-skills.md`). Then upload the 4 zips from `/Users/abhijit/Downloads/WORKSPACE/SkillsPlugins/skills/` (content-triage, invent-work, diagnosing-bugs, to-spec) in claude.ai **Customize > Skills**. Then set "on claude.ai since <date>" in `managed-skills.md` for each one.

## Open files and key paths
- /Users/abhijit/Downloads/WORKSPACE/SkillsPlugins/skills-src/content-triage/SKILL.md : changed by the audit (3 hunks).
- /Users/abhijit/Downloads/WORKSPACE/SkillsPlugins/skills-src/invent-work/SKILL.md : changed by the audit (1 hunk).
- /Users/abhijit/Downloads/WORKSPACE/SkillsPlugins/skills-work/2026-12-11.1/ : new sources of diagnosing-bugs and to-spec (local only; `skills-work/` is in `.gitignore`).
- /Users/abhijit/Downloads/WORKSPACE/SkillsPlugins/skills-work/zips-2026-12-11.1/ : zips of the 2 adapted skills.
- /Users/abhijit/Downloads/WORKSPACE/SkillsPlugins/old-builds/ : rollback zips `build-2026-12-11.1/content-triage.zip`, `build-2026-11-23.1/invent-work.zip`, `build-2026-11-17.1/diagnosing-bugs.zip`, `build-2026-11-13.2/to-spec.zip`.
- /Users/abhijit/Downloads/WORKSPACE/SkillsPlugins/managed-skills.md : registry (local only). It records the new builds as "not on claude.ai yet".
- /Users/abhijit/Downloads/WORKSPACE/SkillsPlugins/prompt-audit-2026-10-20/report/check-skills.py : static checker; it also builds the zips.

## Decisions and constraints
- Build numbers: content-triage `2026-12-11.2` (`2026-12-11.1` already existed). The other 3 skills use `2026-12-11.1`.
- content-triage: the build markers of the scripts were also set to `2026-12-11.2` (`apply-run.py` `BUILD`, `common.js` `CT.build`, line 1 of each `.js` file, `references/run.md` line 5). Reason: a run compares the `BUILD` of `DATA/tools/apply-run.py` with the skill build. If they were different, every run would copy the scripts again. The script logic did not change. The "Fixes of build 2026-12-11.1" history notes were not changed.
- Low-confidence finding F7 (the "(AB, <date>)" tags in content-triage) is flag only. No edit.
- No behaviour test was run. Static checks only.

## Do not
- Do not use `git add -A`: it adds the untracked `codex-uploads/`. Give explicit paths.
- Do not trust the shell `grep` in Claude Code for searches over `skills-work/` or other folders in `.gitignore`: it skips them. Use `/usr/bin/grep`.
- Do not run `check-skills.py` with the default Python: it has no PyYAML, and `uv` picks Python 3.15, which has no cached wheel. This works offline: `uv run --offline --no-project --python 3.13 --with pyyaml python3 <checker> ...`.
- Do not use `perl -pi -e '... if $.==1' file1 file2 ...`: `$.` does not reset between files. Run it once for each file.
- Do not upload build 2026-11-26.1 of content-triage (it is superseded; see `managed-skills.md`).

## How to check
- `uv run --offline --no-project --python 3.13 --with pyyaml python3 prompt-audit-2026-10-20/report/check-skills.py skills-work/2026-12-11.1 /tmp/x skills` from the repo root. Expected: `Result: ALL PASS`.
- `git -C /Users/abhijit/Downloads/WORKSPACE/SkillsPlugins status -sb`. Expected: `## main...origin/main` (plus 1 ahead after the HANDOFF checkpoint commit, until a push).
- Behaviour test (open): run to-spec with the old and the new build on the same conversation, and compare the stories that each one covers.

## Log
- 2026-12-11 19:40 Claude home: prompt audit report and proposed diff (6 hunks), then a second review (F1 rewrite corrected).
- 2026-12-11 20:15 Claude home: 6 hunks applied, 4 zips rebuilt, commit `3490abf`, pushed.
- 2026-12-11 20:25 Claude home: HANDOFF.md created (checkpoint).
- 2026-12-11 23:15 Claude home (from the Content Triage session): git-agent.sh fixed for macOS bash 3.2, commit `cf18ecd`; pushed 2026-12-11 (`origin/main` = `9df8d52`).
