---
name: merge-risk-score
description: Judge merge risk before and after the merge. Score one pull request (or a set of related ones) on blast radius, behavioral complexity and potential damage, with a reversibility check, a review lane and a prompt that lowers the risk; propose a repo approval policy (which kinds of change need 0, 1 or 2 people), tested on past incidents and reverts; and measure the regret-free merge rate (merged changes that needed no revert and no fix), agent and human side by side. Use before a merge when many pull requests wait, when the user asks how much review a change needs, or asks if agents can get more autonomy, even if the user does not name the skill.
license: MIT
metadata:
  build: "2026-12-19.1"
  source: "youtube.com/watch?v=u97zh6Rx8to (Itamar Friedman, Qodo; content-triage S-20261204-2); claude.dev/blog/our-prs-doubled-every-45-days (Mohamed Hegazy, Anthropic; S-20261210-1, job Policy); youtube.com/watch?v=PEkRWqhBbl4 (Luke Alvoeiro, Factory; S-20261213-2, job Outcome rate, merged in place of the skill regret-free-merge-rate). Own words. AB's table #12 and #13, 2026-12-19."
---

# Merge risk score

Say how much can go wrong if a change merges, how much human review it needs, and whether past changes went wrong. Written in ASD-STE100.

## Rules for every job

1. **Read-only.** Never approve, merge, close, revert or push. Post a label or a comment only if the user allows it for that repo.
2. **A fresh session scores.** The session that wrote a change tends to approve it. If this session wrote the change, say so, and ask the user to run the score in a new session.
3. **Unknown is high.** A risk that you cannot assess counts as high, and you say why.
4. **Evidence for each claim.** Each score and each regret names its evidence: a file, a caller, a commit, a pull request or an incident.
5. **Findings still count.** A low risk does not remove open review findings: they block the merge in any lane.
6. **The user decides.** A lane, a policy or an autonomy level is a proposal.

## Jobs

| The user wants | Job | Read |
|---|---|---|
| The risk of one pull request or one set of related changes | Score | [references/score.md](references/score.md) |
| A rule for one repo: which kinds of change need 0, 1 or 2 people | Policy | [references/policy.md](references/policy.md) |
| How often merged changes went wrong, agent and human side by side | Outcome rate | [references/outcome-rate.md](references/outcome-rate.md) |

Policy and Outcome rate use the same list of regrets (reverts and fixes, each traced to the change that caused it), from the read-only script:

```
python3 "<skill folder>/scripts/regrets.py" --since <YYYY-MM-DD> [--branch main] [--window 14] [--agent-rule <regex>] [--json]
```
