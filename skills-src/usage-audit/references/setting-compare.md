# Job: Setting compare (Code Mode, or another setting that claims to save tokens)

Written in ASD-STE100. Test an experimental setting on the user's own tasks before the user turns it on for daily work. The example here is Code Mode: Claude writes JavaScript that makes several tool calls in one step. The runs use the user's limit: say so before step 4.

## Facts to know first (docs, code.claude.com/docs/en/code-mode, checked 2026-12-19)

- Experimental and off by default. Turn on with `CLAUDE_CODE_EXPERIMENTAL_CODE_MODE=1` in the shell or in the user settings. Project settings cannot turn it on. A `0` in any place wins.
- Needs Claude Code v2.1.323 or later (v2.1.331 or later on a cloud provider), the native build, an interactive `claude` session in a terminal, and Opus 5.5, Sonnet 5.5, Haiku 5.5 or Fable 5.2. Not in the VS Code panel, the desktop app or cloud sessions; not through a gateway; not with an API key helper.
- While it is on: no Remote Control, no Claude in Chrome, no computer use, no MCP events. A Code Mode session resumes only with Code Mode on.
- Permissions: in auto mode the classifier reviews each piece of code, not each tool call, so it does not see values that the code computes. Deny and ask rules and `PreToolUse` hooks still apply to each call, under the usual tool names (`Bash`, `Read`, `Grep`, `Glob`). A Bash hook must check each part of a compound command (`cd 'app' && git push`). The sandbox covers the shell commands only, not the JavaScript and its file, web and MCP calls. The tool that runs the code is `REPL`.
- Press `Ctrl+O` to see the code of each step (a **Code** row in the transcript viewer).

## Steps

1. **Requirements.** Check `claude --version` and the list above. If a requirement is not met, or the user needs one of the features that Code Mode turns off, stop and report.
2. **Permissions.** Read the current rules with the job's settings step (no change). Propose, for the test and for daily use: an ask rule `Bash(git push *)`; optional, an ask rule `REPL` to approve each piece of code; `"onFailure": "block"` on each `PreToolUse` hook that must stop a call; checks for `Grep` and `Glob` if the user checks searches. Change nothing without a yes (rule 3 of SKILL.md).
3. **Tasks.** With the user, choose 3 or 4 real tasks: one change across many files (for example a rename), one search whose results need a filter, one set of independent commands, one quick question. For tasks that write, use a scratch copy (a git worktree) of the repo.
4. **Runs.** Run each task 2 times in new sessions: setting off, then setting on. Same full model name (for example `--model claude-opus-5-5`), same effort, same prompt. Set the variable only for the run, in the shell: `CLAUDE_CODE_EXPERIMENTAL_CODE_MODE=1 claude --model claude-opus-5-5`. Never write it to a settings file in this step. If time and limit allow, run each pair 2 times: one run is not a pattern.
5. **Check the answers.** Each answer must be correct. For tasks that write: compare the diffs, and check `git diff --stat` for whole-file changes (for example line endings changed in every line).
6. **Measure.** After the runs, run `python3 "<skill folder>/scripts/usage_report.py" --days 1 --last <number of runs>`. It gives one row for each session: model calls, fresh input, cache read, cache write, output, estimated cost and minutes. Rank by estimated cost, not by token totals: a cache read costs much less than fresh input.
7. **Advice.** One table (task, off, on: correct, model calls, est. cost, minutes) and one advice: on for which kinds of task, off for which. A setting saves when it needs fewer model calls, and costs more when it needs extra ones. Say that the result is for this version only, because the feature is experimental. To turn it on for daily use, propose the `env` entry in `~/.claude/settings.json`, with a diff, a backup and a yes.
