# Job: Review history (many rules from past comments and incidents)

Written in ASD-STE100. Use this job when reviewers write the same comment on many pull requests, or when past incidents and bugs show mistakes that repeat. The rules of SKILL.md apply: show before you write, and each check is proved (step 5).

## Step R1. Collect, read-only

- Review comments of the last merged pull requests (default: the last 1,000 comments), with `gh` or the tracker CLI. Drop bot comments, thanks and approvals.
- Incidents, bugs and reverts, with the change that caused each one (issue tracker, revert commits, postmortems that the user names). An incident is a stronger source than a comment.

## Step R2. Classify and merge

Put each item in one group: bug, rule (a standard that repeats), decision, nit, noise. Keep the rules. Merge the rules that say the same thing. For each rule, write:

- **Checks:** what it checks, in one sentence.
- **Scope:** when it applies (files, layers, kinds of change).
- **Verified by:** how it is proved (a lint, a type, a test, an ast-grep rule, or reviewer guidance).
- **Provenance:** 2 or more links (pull requests, incidents). A rule with only 1 example waits for a second occurrence.
- **Severity:** the harm if the rule is broken (high, medium, low). Not a confidence number.
- **Owner:** a person. Ask the user to name the owners. A rule with no owner is not added.

## Step R3. Adversary pass

In a separate session or sub-agent, try to break each candidate rule: find counter-examples in the code where the rule is wrong, and check that the rule does not fit only one case. Change or drop the rules that fail.

## Step R4. Check or guidance

For each rule, choose: a deterministic check (step 3 of SKILL.md: architecture, type, lint, test) or reviewer guidance (text for the reviewer, with the provenance links). Prefer a deterministic check.

## Step R5. Shadow mode, then gate

1. Write the checks on a branch (one commit for each check, rule 5).
2. Run them in shadow mode: report on recent pull requests, do not fail CI. Show the false positives.
3. After the user's yes, make the clean checks failing CI checks (step 6 of SKILL.md).

## Report

The number of candidates, rules, deterministic checks and guidance rules; for each rule its owner, severity and provenance; the false positives of the shadow run.
