---
name: usage-audit
description: Find what uses the user's Claude Code limit (model and effort, sub-agents, loops and goals, chat size, cache misses, fixed context and tools) from /usage, /context and the local transcripts, and propose fixes ranked by effect, with a before-and-after measure. Use when the user hits a usage limit or a weekly limit early, asks "where does my limit go", "why is my usage so high", "audit my Claude usage", "trim my context", "my session starts with too many tokens", asks if Code Mode or another setting saves tokens, or once a month, even if the user does not name the skill.
license: MIT
metadata:
  build: "2026-12-19.3"
  source: "Build 2026-12-19.3: job Setting compare after youtube.com/watch?v=80fV5H-Wc_4 (Nate Herk, S-20261125-1) and youtube.com/watch?v=ra0TUzEtWDY (DIY Smart Code, S-20261201-1), merged in place of the skill code-mode-compare; usage_report.py --last N. Build 2026-12-19.2: renamed from claude-usage-audit (claude.ai refuses the word claude in a skill name). youtube.com/watch?v=H2nWsau3ItE (Nate Herk; content-triage S-20261203-2) with 4 Tips of 2026-12-19; merged with the context-diet Proposal S-20261125-3 (x.com/mattpocockuk/status/2074464823232888987). Setting names checked in code.claude.com/docs (prompt-caching, costs, settings-reference, sub-agents, skills) on 2026-12-19."
---

# Usage audit

Find where the user's Claude Code usage goes, and propose the changes with the largest effect. Written in ASD-STE100.

## Rules for every job

1. **Numbers only.** Transcripts and logs can hold code, secrets and private text. Read them only with `scripts/usage_report.py`, which prints counts. Never print, quote or summarise message text.
2. **Cost, not raw tokens.** A cache read costs much less than fresh input. Rank causes by their estimated cost (`usage_report.py` weights each token type), not by the token total.
3. **Propose, do not change.** Each setting change is a proposal: check the name in [references/settings.md](references/settings.md) (and in the current docs if the note there is old), show the diff, make a backup, and write only after the user says yes. One machine at a time.
4. **Keep what is there.** Read the current settings files first. Never remove a rule or a flag that the user already has, unless the user asks.
5. **This machine only.** `/usage` and the transcripts count only the local machine. Say so in the report.
6. **Measure twice.** Each change gets a before and an after measure, or the report says that it was not measured.

## Jobs

| The user wants | Job | Read |
|---|---|---|
| To know where the limit goes, or fixes for high usage | Usage audit | [references/audit.md](references/audit.md) |
| A smaller start context: fewer tool, skill or feature definitions in each request | Context diet | [references/context-diet.md](references/context-diet.md) |
| A test of Code Mode, or of another setting that claims to save tokens, on the user's own tasks | Setting compare | [references/setting-compare.md](references/setting-compare.md) |

The usage audit opens the context diet as its last step when the fixed context is a large part of each request. Read only the file of the job that you do.

## Where it runs

- **Claude Code (terminal or desktop) on the user's Mac:** all steps.
- **claude.ai or another surface with no access to `~/.claude`:** no transcript step and no settings write. Work from the `/usage` and `/context` text that the user pastes, and give the proposals as text.
