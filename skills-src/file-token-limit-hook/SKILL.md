---
name: file-token-limit-hook
description: Add a git pre-commit check to one repo that stops files of more than about 5,000 tokens and tells the agent how to split the file, with a log-only mode first, an ignore list for files that agents do not write, and an optional CI step. Use when the user sets up a repo for agents, says that files are too large for an agent to read, or asks for a file size limit or a token limit on files, even if the user does not name the skill.
license: MIT
metadata:
  build: "2026-12-20.1"
  source: "x.com/mattpocockuk/status/2111708560715292675 (Matt Pocock): the limit, bytes divided by 4, staged files only, the ignore rule and split steps in the message; approved as content-triage Proposal S-20261123-1. Log mode, the rule for old large files and the CI step are our own."
---

# File token limit hook

An agent reads a small file in one step, and large files grow when nothing stops them. This skill installs [scripts/check-file-tokens.sh](scripts/check-file-tokens.sh) in one repo. Written in ASD-STE100.

## Rules

1. **Show before you write.** Show the script settings and each hook or CI change, and wait for the yes.
2. **Never overwrite a hook.** Add one line to the hook that exists.
3. **Log mode first.** The check only warns until the user asks to block.
4. **Do not split files in this job.** The check finds them. A split is its own change.

## Steps

1. **Look.** Read `git config core.hooksPath`, the hooks folder, and the config of a hook tool (Husky, lefthook, the pre-commit framework). Count the tracked text files that are over the limit now (bytes divided by 4), and show the 10 largest.
2. **Agree on the settings.** The limit (default 5,000 tokens) and the ignore list. Add the generated files of this repo. Files with the git attribute `linguist-generated` are ignored too. Tell the user that an old file over the limit passes if it does not grow.
3. **Install after the yes.**
   - Copy the script into the repo (for example into its `tools` folder), set `LIMIT`, `MODE=log` and `IGNORE`, and make it executable.
   - Call it from the hook that the repo uses: one line in the existing hook or in the config of the hook tool. If there is no hook, write a `pre-commit` file that runs the script in the folder that git uses (`git rev-parse --git-path hooks`). Tell the user that a hook in `.git/hooks` is only on this machine.
4. **Test in a scratch clone**, not in the work tree of the user. Use `MODE=block` there. A staged file over the limit must stop the commit. A file under the limit, an ignored file, and an old large file that gets smaller must pass.
5. **Optional, the gate.** A commit with `--no-verify` skips each local hook. Propose a CI step that runs `check-file-tokens.sh --base origin/<main branch>` with the full git history.
6. **Change to block** when the user asks, for example after one week of log mode with no false alarm. Set `MODE=block`.

## Report

The files written, the limit, the ignore list, the mode, the test results, the number of files that are over the limit now, and how to remove the check (the line in the hook and the script).
