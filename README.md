# claude-skills-plugins

The Claude skills and tools that I use on Claude desktop, Claude cloud sessions, Projects and Claude Code. Written in ASD-STE100.

## Contents

| Path | What it is |
|---|---|
| `skills/spotlight-index-audit.zip` | My skill (build 2026-12-20.1): on a Mac used for agent coding, find which code, dependency, build and AI app folders Spotlight indexes (file counts, CPU of the Spotlight processes), give the folders to exclude in System Settings, and check after. Read-only (`scripts/spotlight_audit.py`). |
| `skills/work-automation-interview.zip` | My skill (build 2026-12-20.1): interview the user about the regular work, find the tasks with manual steps, and propose at most 5 automations (use an existing one, script, skill, connector, routine or agent run), ranked. Starts an item only after a yes. |
| `skills/test-gap-filler.zip` | My skill (build 2026-12-20.1): find the untested files of an old codebase, rank them by ease and value, and write tests and fakes for the files that the user chooses, one git branch for each file. Changes test files only, proves that the tests can fail, and pushes only after a yes. |
| `skills/file-token-limit-hook.zip` | My skill (build 2026-12-20.1): add a git pre-commit check to one repo that stops files of more than about 5,000 tokens and tells the agent how to split them. Log mode first, an ignore list, old large files pass if they do not grow, optional CI step (`scripts/check-file-tokens.sh`). |
| `skills/work-to-post.zip` | My skill (build 2026-12-20.1): turn a record of my own finished work into draft X posts with one real number or example and credit to the source. Each claim has a proof, nothing private, drafts only. |
| `skills/db-query-index-audit.zip` | My skill (build 2026-12-19.1): trace the queries behind the API routes that matter, fix N+1 in code first, and propose the fewest index migrations, each proved by the plan before and after on a non-production copy (JPA and Hibernate logs, Oracle EXPLAIN PLAN, PostgreSQL and MySQL EXPLAIN). `scripts/sql_log_summary.py` finds N+1 in a SQL log. |
| `skills/agent-ready-repo-audit.zip` | My skill (build 2026-12-19.1): audit one repo for what makes coding agents fail (suppressions and bad examples that agents copy, past mistakes traced to their cause, no run-and-check path, rules only in prose, state-heavy logic with no property tests), with a path or count for each finding and a ranked plan; read-only until the plan is approved. `scripts/suppressions.py` counts suppressions and workarounds. |
| `skills/merge-risk-score.zip` | My skill (build 2026-12-19.1): judge merge risk. Job Score: one pull request on blast radius, behavioral complexity and potential damage, with a review lane and a prompt that lowers the risk. Job Policy: which kinds of change need 0, 1 or 2 people, tested on past incidents and reverts. Job Outcome rate: the regret-free merge rate, agent and human side by side (`scripts/regrets.py`, read-only git). |
| `skills/my-open-work.zip` | My skill (build 2026-12-19.1): show only the open work that needs me (git state, GitHub pull requests, issues and CI, handoff files, checklists, open decisions, learning workspaces) from a read-only collector, and keep a daily plan with at most 3 priorities (evening "wrap up", morning "my open work"). The folders are in a config file on each Mac, not in the skill. |
| `skills/agent-config-audit.zip` | My skill (build 2026-12-19.1): read-only audit of the Claude Code setup of a repo and of my machine (hooks, MCP servers, plugins, skills, startup commands, secrets in settings and transcripts, broad allow rules), and a job "Unattended run" that proposes guards before a run with no person present. The agent reads settings, MCP configs and transcripts only through its scripts (`inventory.py`, `read_redacted.py`, `scan_secrets.py`), which remove every secret first; `guard_hook.py` is a fail-closed PreToolUse hook for destructive commands and secret files. |
| `skills/usage-audit.zip` | My skill (build 2026-12-19.2): find what uses my Claude Code limit (model and effort, sub-agents, loops and goals, chat size, cache misses, fixed context) from `/usage`, `/context` and a numbers-only transcript report (`scripts/usage_report.py`), and propose fixes ranked by cost, with a before-and-after measure. Second job "Context diet": a smaller start context with flags and `skillOverrides` (a deny list only if a test shows a saving). Proposes setting changes; writes only after a yes, with a backup. |
| `skills/` | Skill zips. Upload in claude.ai: **Customize > Skills**. |
| `skills/grill-with-docs.zip`, `grilling.zip`, `domain-modeling.zip`, `codebase-design.zip`, `improve-codebase-architecture.zip`, `two-axis-review.zip`, `pr.zip` | Adapted Matt Pocock skills, build 2026-10-30.1; `grilling`, `domain-modeling`, `improve-codebase-architecture` and `two-axis-review` are build 2026-12-20.2 (upstream `6634aff`); `codebase-design` is build 2026-12-20.1 (adds `STATE-MACHINES.md`: make an implicit state machine explicit). |
| `skills/tdd.zip`, `diagnosing-bugs.zip`, `to-spec.zip`, `to-tickets.zip`, `implement.zip` | Adapted Matt Pocock skills (build 2026-11-13.2; tdd and implement 2026-12-20.2; diagnosing-bugs 2026-12-11.1 adds a fact-and-hypothesis method; to-spec 2026-12-11.1; to-tickets 2026-11-30.2): test-first work, a diagnosis loop for bugs, and the flow from a discussion to a spec, to tickets, to code. The tracker is local Markdown in `.scratch/` by default. They use the 8 skills in the row above. |
| `skills/decompile-java-artifact.zip` | My skill: decompile a deployed Java JAR or WAR into a repo, map it, scan it for risks, explain it. |
| `skills/reverse-engineer-anything.zip` | The REA skill (from REA 6.8.0). It needs the REA server: see [INSTALL-REA.md](INSTALL-REA.md). |
| `skills/content-triage.zip` | My skill: watch a short list of YouTube and X sources, and sort each new item into Learn, Skill, Mindset, Jobhunt or Skip against my goals. Two Tracks (learning with AI; Claude performance and tokens) collect small tips into one proposal, and a one-setting tip goes to a Settings List. Needs the Claude desktop app's built-in browser. |
| `skills/verify-skill-setup.zip` | My skill: make a `verify` skill for a repo, so Claude starts the app, drives it end to end and checks the result before each commit (stop after 3 failed fix rounds; optional diff-triggered checklist). |
| `skills/subagent-fold-audit.zip` | My skill: audit an agent system with an orchestrator and subagents. It tells which subagents to fold into one loop as skills and tools, and which to keep, and writes a migration plan with the evals to run first. It changes no code. |
| `skills/retro-to-checks.zip` | My skill (build 2026-12-20.1; also jobs Text audit, Review history, Comment triage and Friction log): after a mistake that a written rule did not prevent, turn the rule into the strongest guard that fits (architecture, type, lint rule, test; ArchUnit or Spring Modulith for AGENTS.md rules), prove that it fails on the real past mistake and passes on the fix, make it a gate (CI, Stop hook), and shorten the written rule. |
| `skills/tech-adoption-spike.zip` | My skill: test a new library, framework or tool on my own code in a git worktree, and give a graded recommendation (adopt, wait or reject) with evidence. It never touches my branch and never pushes. |
| `skills/whiteboard-defense.zip` | My skill: before a customer-facing change ships, ask me 8 hard questions (why this and not that, malicious actor, data structure, failure) with the code closed, record my answers and verdicts in one document, and list the parts to read before the release. |
| `skills/handoff.zip` | My skill (build 2026-12-19.3; it replaces Matt Pocock's handoff, agent-switch and task-handover-prompt): keep `HANDOFF.md` current after each step that changes files, close a session with a short handoff and a paste-ready Next prompt that works in any agent, hand work to another project as a dated work order, and turn a new task into one start prompt with "Done means" and stop rules. Build 2026-12-19.1 adds an optional auto-handoff job for Claude Code: a Stop hook writes the handoff near 190k tokens, and after `/clear` a SessionStart hook points the new session to it. |
| `skills-src/handoff/`, `skills-src/retro-to-checks/`, and the other `skills-src/` folders | Sources of my skills. |
| Claude Code and Codex | Not installed from this repo. My private repo agent-config (/Users/abhijit/Downloads/WORKSPACE/HomeOfficeSync/agent-config, github.com/Abhijit-17/agent-config) holds a copy of each skill in `skills/<name>/`, and its `install.sh` links them into `~/.claude/skills/` and `~/.agents/skills/` on both Macs. After each new build here, copy the skill folder there. |
| `skills/invent-work.zip` | My skill: for a team with no roadmap, collect evidence from documents (postmortems, costs, toil, interviews, OKRs, notes), write candidate work items with a source quote each, rank them on two axes, warn about the loudest signal, and write one report. I decide. |
| `docs/prompts/` | Prompts that I keep as text and not as a skill (life-interview-to-memory). |
| `skills-src/decompile-java-artifact/` | Source of the decompile skill. |
| `skills-src/content-triage/`, `content-triage/` | Source of the content-triage skill, and its design glossary and ADRs. |
| `install-rea-mac.sh` | Installs the REA server on a Mac for Claude Desktop and Claude Code. |
| `tests/` | Test kit for the adapted skills (`run-skill-tests.sh`; `--local` tests copies in `~/.claude/skills/` before an upload; `compare-skill-runs.py` compares 2 runs), and the build script for the Java decompile test samples. |
| `tests/TASK2-SAMPLES.md` | Where the Java test samples (JAR and WAR) come from, and how to run and verify the decompile test on a different Mac. |
| `tests/VERIFY-ON-NEW-MAC.md` | Checklist to verify the skills, REA and the decompile skill on a Mac without Claude Code CLI. |
| `tests/verify-task2-decompile.py` | Compares the decompile output with the original source. Shows PASS or FAIL for each check. |
| `docs/TASK2-REPORT.html` | Result of the Java decompile test on Spring PetClinic. |

## Set up a new Mac

1. Skills: in claude.ai, go to **Customize > Skills** and upload the zips from `skills/` that you need. You do this one time for each Claude account. The skills are then available on all devices of that account.
2. REA (only where you want it): follow [INSTALL-REA.md](INSTALL-REA.md).
3. Decompile skill: no install. When it runs, the skill copies itself into the connected folder. If there is no Java, see `skills-src/decompile-java-artifact/references/java-on-demand.md`.

To get the whole repo: `git clone https://github.com/Abhijit-17/claude-skills-plugins.git ~/Downloads/WORKSPACE/SkillsPlugins`

## Rules

- Use REA and the decompile skill only on software that you own or may examine.
- This repo is public. Do not commit company JAR or WAR files, their decompiled output, or secrets.
