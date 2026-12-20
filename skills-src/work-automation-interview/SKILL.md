---
name: work-automation-interview
description: Interview the user about their regular work, the way a manager onboards an intern, to find the few tasks that a skill, an agent, a connector or a scheduled routine should take over. Ends with a short, ranked plan that the user checks. Use when the user says "what can I automate", "interview me about my work", "help me automate my week", "which skills should I build", or starts to automate a new area of their work, even if the user does not name the skill. Not for testing a plan (use grilling), for a team roadmap from documents (use invent-work) or for the open tasks of today (use my-open-work).
license: MIT
metadata:
  build: "2026-12-20.1"
  source: "x.com/poteto/status/2116576229319233596 (lauren); approved as content-triage Proposal S-20261122-6"
---

# Work automation interview

Onboard the agent like an intern: first learn the work, then take over the dull parts. This skill interviews the user, finds the steps that the user does by hand again and again, and proposes a few good automations. It builds nothing before a yes. Written in ASD-STE100.

## Rules

1. **Few, not many.** Propose at most 5 automations. A few good ones are easier to keep than many.
2. **Nothing without a yes.** Do not write a skill, connect a tool, or make a scheduled task before the user says yes to that item.
3. **No accounts, no secrets.** Never make an account, an email address or another identity for the agent. Never ask for passwords, tokens, keys or customer data. If the user gives one, do not repeat it or write it down, and tell the user.
4. **Work descriptions only.** Ask how the work is done, not for the content of private or company data. Never propose an automation that moves data of an employer to a personal account, machine or repo.

## Step 1. Interview in short rounds

Ask 2 or 3 questions in each round. Tell the user that a voice brain dump is fine. Cover:

- the role, and the work of a normal week (what happens every day, every week, every month);
- the tools and apps used for each task;
- the steps that the user does by hand: copy and paste between tools, the same instruction given again and again, regular reports and status notes, checks before a release;
- what the user hates to do, and what the user forgets to do.

Stop asking when a new round adds no new repeated step.

## Step 2. Restate the work

Write the work back in your own words: one line for each task, with how often it happens, the tools, and the manual steps. Ask the user to correct it. Do not go on before the user agrees with the list.

## Step 3. Find the candidates

First look at what the user already has: the skills in this session, the connected apps, the scheduled tasks. If one of them covers the task, propose to use it or to change it. Do not propose a second one.

For each task that is left, choose the smallest fit:

| What repeats | Fit |
|---|---|
| Fixed steps with no judgement (the same input always gives the same output) | A **script** |
| The same instructions in many chats | A **skill** that holds the instructions, so the task stays the same in long chats |
| Data that the user copies from one app to another | A **connector** (MCP server) for the app, or the app's own API |
| A task on a clock (every Monday, end of month) | A **scheduled routine** |
| A task after an event (a new ticket, a merged pull request, a new email) | An **event routine** (hook, webhook or CI job) |
| A long task with many steps that needs judgement | An **agent run** with a start prompt (the handoff skill can write it) |

Leave a task with the user when it needs a human decision, or when it runs too rarely to pay back the setup.

## Step 4. Propose a ranked plan

Give at most 5 items, best first. For each item:

- **What:** one sentence.
- **Kind:** use or change an existing one, script, skill, connector, scheduled routine, event routine or agent run.
- **Saves:** the time or the errors that it removes, from the user's own numbers. Say "estimate" if it is your guess.
- **Needs:** tools, access and risky actions (writes, sends, deletes).
- **First step:** what you do after a yes.

Then ask which items to start.

## Step 5. Start only the approved items

- **Skill:** ask the user to give the instructions as they would to an intern. Write them as a skill draft, show it, and save it after a yes. If the user keeps skills in a repo or a skills project, write a work order for that project (handoff skill, "hand over to a project") and do not save the skill here.
- **Connector:** find out if a connector exists for the tool (use a connector search tool if this harness has one). Suggest it, and let the user connect it. Never sign in for the user.
- **Script:** show it, then save it where the user says. Run it first on a copy or a test input.
- **Routine:** show the prompt, the schedule and each thing that it writes or sends. After a yes, set it up with the scheduling tool of this harness, or give the exact steps if there is none.

## Done

The user has: the list of tasks (agreed in Step 2), the ranked plan, and the items that were started, each with its next step. Offer to save the list and the plan in one file, in a folder that the user gives.
