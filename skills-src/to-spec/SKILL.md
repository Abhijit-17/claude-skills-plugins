---
name: to-spec
description: "Turn the current conversation into a spec and publish it to the project issue tracker (local markdown by default): no interview, just synthesis of what you've already discussed. Its job Decisions with defaults first settles open decisions in one document with a default for each, and the user corrects only the wrong ones. Use only when the user asks for to-spec by name, or asks to settle the decisions of a plan with defaults (\"decisions with defaults\", \"L plan\")."
license: MIT
metadata:
  upstream: mattpocock/skills@7739eae skills/engineering/to-spec
  build: "2026-12-19.1"
  additions: "Local, not upstream: DECISIONS.md, job Decisions with defaults (after youtube.com/watch?v=a3T9Du5rOvo, dex and Vaibhav, and youtube.com/watch?v=-ZQHi-OiED0, Lucas Meyer; content-triage S-20261201-3, merged in place of the skill decisions-with-defaults)"
---

Read [RUNTIME.md](RUNTIME.md) first. Skip it only if you already read a RUNTIME.md with the line `Build: 2026-12-19.1` in this session.

This skill takes the current conversation context and codebase understanding and produces a spec. Do NOT interview the user; just synthesize what you already know.

**Open decisions:** if the conversation leaves design decisions open, and the user wants them settled before the spec, do the job in [DECISIONS.md](DECISIONS.md) first. It writes each decision with a default, and the user corrects only the wrong ones. Its decided table becomes the Implementation Decisions of the spec.

**Issue tracker:** read [TRACKER.md](TRACKER.md) before step 3. It says where the spec goes, which triage label to apply, and where to find the domain docs.

## Process

1. Explore the repo to understand the current state of the codebase, if you haven't already. Use the project's domain glossary vocabulary throughout the spec, and respect any ADRs in the area you're touching.

2. Sketch out the seams at which you're going to test the feature. Existing seams should be preferred to new ones. Use the highest seam possible. If new seams are needed, propose them at the highest point you can. The fewer seams across the codebase, the better - the ideal number is one.

Check with the user that these seams match their expectations.

3. Write the spec using the template below, then publish it to the project issue tracker (see [TRACKER.md](TRACKER.md)). Apply the `ready-for-agent` triage label - no need for additional triage.

<spec-template>

## Problem Statement

The problem that the user is facing, from the user's perspective.

## Solution

The solution to the problem, from the user's perspective.

## User Stories

A numbered list of user stories that covers every behaviour of the feature. Each user story should be in the format of:

1. As an <actor>, I want a <feature>, so that <benefit>

<user-story-example>
1. As a mobile bank customer, I want to see balance on my accounts, so that I can make better informed decisions about my spending
</user-story-example>

## Implementation Decisions

A list of implementation decisions that were made. This can include:

- The modules that will be built/modified
- The interfaces of those modules that will be modified
- Technical clarifications from the developer
- Architectural decisions
- Schema changes
- API contracts
- Specific interactions

Do NOT include specific file paths or code snippets. They may end up being outdated very quickly.

Exception: if a prototype produced a snippet that encodes a decision more precisely than prose can (state machine, reducer, schema, type shape), inline it within the relevant decision and note briefly that it came from a prototype. Trim to the decision-rich parts, not a working demo, just the important bits.

## Testing Decisions

A list of testing decisions that were made. Include:

- A description of what makes a good test (only test external behavior, not implementation details)
- Which modules will be tested
- Prior art for the tests (i.e. similar types of tests in the codebase)

## Out of Scope

A description of the things that are out of scope for this spec.

## Further Notes

Any further notes about the feature.

</spec-template>
