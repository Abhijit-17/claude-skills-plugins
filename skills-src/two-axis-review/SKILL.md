---
name: two-axis-review
description: "Two-axis review of the changes since a fixed point (commit, branch, tag, or merge-base): Standards (does the code follow this repo's documented coding standards?) and Spec (does the code match what the originating issue or spec asked for?). Runs the two reviews separately and reports them side by side. Use when the user asks for two-axis-review by name, asks to review a branch, a PR or work in progress against its spec or the repo's standards, or asks to \"review since X\". Also use it when an agent says that a coding task is done, to make the change ready for review (clean-up pass, split diff size, a fresh review with proofs, the result opened where the user judges it). This is not the built-in /code-review bug review."
license: MIT
metadata:
  upstream: mattpocock/skills@6634aff skills/engineering/code-review
  renamed_from: code-review
  build: "2026-12-20.2"
  additions: "Local, not upstream: REVIEW-READY.md and scripts/diff_split.py, job Review ready (after youtube.com/watch?v=-ZQHi-OiED0, Lucas Meyer; content-triage S-20261212-1, merged in place of the skill review-ready-handoff)"
---

Read [RUNTIME.md](RUNTIME.md) first. Skip it only if you already read a RUNTIME.md with the line `Build: 2026-12-20.2` in this session. If no git repo is in your working folder, get one (RUNTIME.md section 4) before step 1.

**An agent says that a coding task is done, and the change is not reviewed yet:** do the job in [REVIEW-READY.md](REVIEW-READY.md). It uses the process below in its step 3.

Two-axis review of the changes since a fixed point the user supplies, with the work that is not committed yet:

- **Standards**: does the code conform to this repo's documented coding standards?
- **Spec**: does the code faithfully implement the originating issue / spec?

The two axes run separately so they don't pollute each other's context, then this skill aggregates their findings. Ask the agent-mode question in RUNTIME.md before step 4.

**Issue tracker:** if `docs/agents/issue-tracker.md` exists, follow it to fetch issues. If not, and an issue is referenced, fetch it with the tools you have (for example the `gh` CLI or a connected GitHub tool). If you cannot, ask the user to paste the issue or give its path.

## Process

### 1. Pin the fixed point

Whatever the user said is the fixed point (a commit SHA, branch name, tag, `main`, `HEAD~5`, etc.). If they didn't specify one, ask for it.

First apply the shallow-clone rule in RUNTIME.md section 4. If it fetched the fixed point as `origin/<fixed-point>`, use that name from here on.

Find the base once: `git merge-base <fixed-point> HEAD`. The changes are `git diff <base>` (committed, staged and unstaged work) plus the untracked files (`git ls-files --others --exclude-standard`, run at the repo root). List the commits with `git log <fixed-point>..HEAD --oneline`. (Do not use `git diff --merge-base`: git before 2.30 does not have it.) If an untracked file looks like a secret or private data, do not read it: name it to the user.

Before going further, confirm the fixed point resolves (`git rev-parse <fixed-point>`) and that there are changes (a diff or an untracked file). A bad ref or no change should fail here, not inside the two reviews.

### 2. Identify the spec source

Look for the originating spec, in this order:

1. Issue references in the commit messages (`#123`, `Closes #45`, GitLab `!67`, etc.), fetched via the workflow in the tracker doc.
2. A path the user passed as an argument.
3. A spec file under `docs/`, `specs/`, or `.scratch/` matching the branch name or feature.
4. If nothing is found, ask the user where the spec is. If they say there isn't one, the **Spec** review will skip and report "no spec available".

### 3. Identify the standards sources

Search the repo for every file that documents how code should be written. When `CODING_STANDARDS.md` or `CONTRIBUTING.md` exists, it must be on the list.

On top of whatever the repo documents, the Standards axis always carries the **smell baseline** below: a fixed set of Fowler code smells (_Refactoring_, ch.3) that applies even when a repo documents nothing. Two rules bind it:

- **The repo overrides.** A documented repo standard always wins; where it endorses something the baseline would flag, suppress the smell.
- **Always a judgement call.** Each smell is a labelled heuristic ("possible Feature Envy"), never a hard violation. Like any standard here, skip anything tooling already enforces.

Each smell reads *what it is* → *how to fix*; match it against the diff:

- **Mysterious Name**: a function, variable, or type whose name doesn't reveal what it does or holds. → rename it; if no honest name comes, the design's murky.
- **Duplicated Code**: the same logic shape appears in more than one hunk or file in the change. → extract the shared shape, call it from both.
- **Feature Envy**: a method that reaches into another object's data more than its own. → move the method onto the data it envies.
- **Data Clumps**: the same few fields or params keep travelling together (a type wanting to be born). → bundle them into one type, pass that.
- **Primitive Obsession**: a primitive or string standing in for a domain concept that deserves its own type. → give the concept its own small type.
- **Repeated Switches**: the same `switch`/`if`-cascade on the same type recurs across the change. → replace with polymorphism, or one map both sites share.
- **Shotgun Surgery**: one logical change forces scattered edits across many files in the diff. → gather what changes together into one module.
- **Divergent Change**: one file or module is edited for several unrelated reasons. → split so each module changes for one reason.
- **Speculative Generality**: abstraction, parameters, or hooks added for needs the spec doesn't have. → delete it; inline back until a real need shows.
- **Message Chains**: long `a.b().c().d()` navigation the caller shouldn't depend on. → hide the walk behind one method on the first object.
- **Middle Man**: a class or function that mostly just delegates onward. → cut it, call the real target direct.
- **Refused Bequest**: a subclass or implementer that ignores or overrides most of what it inherits. → drop the inheritance, use composition.

### 4. Run both reviews

In Parallel and One at a time modes, start every sub-agent with a fresh context window.

- **Parallel:** issue both sub-agent calls together, in the foreground, and aggregate the reports they return. Use the briefs below as their prompts.
- **One at a time:** start the Standards sub-agent with the Standards brief, and wait for its report. Then start the Spec sub-agent with the Spec brief. Do not give the Spec sub-agent the Standards report.
- **No sub-agents:** run the Standards review yourself first, with the Standards brief below, and write its full report. Then run the Spec review with the Spec brief, and write its full report. Do not change the first report because of what the second review finds.

**Standards brief** (the sub-agent prompt, or your own brief in No sub-agents mode) should include:

- The diff command, the list of untracked files, and the commit list.
- The list of standards-source files you found in step 3, **plus the smell baseline from step 3** pasted in full (a sub-agent has no other access to it).
- The brief: "Report, per file/hunk where relevant, (a) every place the diff violates a documented standard: cite the standard (file + the rule); and (b) any baseline smell you spot: name it and quote the hunk. Distinguish hard violations from judgement calls: documented-standard breaches can be hard, but baseline smells are always judgement calls, and a documented repo standard overrides the baseline. Skip anything tooling enforces. The report goes into the final review as it is, so give only the findings, with no preamble and no summary."

**Spec brief** should include:

- The diff command, the list of untracked files, and the commit list.
- The path or fetched contents of the spec.
- The brief: "Report: (a) requirements the spec asked for that are missing or partial; (b) behaviour in the diff that wasn't asked for (scope creep); (c) requirements that look implemented but where the implementation looks wrong. Quote the spec line for each finding. Give only the findings, with no preamble and no summary."

If the spec is missing, skip the Spec review and note this in the final report.

### 5. Aggregate

Present the two reports under `## Standards` and `## Spec` headings, verbatim or lightly cleaned. Do **not** merge or rerank findings, because the two axes are deliberately separate (see _Why two axes_).

End with a one-line summary: total findings per axis, and the worst issue _within each axis_ (if any). Don't pick a single winner across axes: that's the reranking the separation exists to prevent.

## Why two axes

A change can pass one axis and fail the other:

- Code that follows every standard but implements the wrong thing → **Standards pass, Spec fail.**
- Code that does exactly what the issue asked but breaks the project's conventions → **Spec pass, Standards fail.**

Reporting them separately stops one axis from masking the other.
