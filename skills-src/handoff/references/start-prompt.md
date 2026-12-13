# Job: Start prompt for a new task

A long agent run goes well when the agent gets the whole task at the start, knows when it is done, and knows when it must stop. This job rewrites the user's task request into one prompt. It does not start the run.

## Rules

- Use the user's task only. Do not add goals, files or steps that the user did not ask for. If a part is missing, ask.
- Show the prompt and wait for changes. Do not send it to an agent.

## Step 1. Collect the task

Find: the goal (one or two sentences); the files, folders or areas in scope and out of scope; the limits (branch, tools, what must not change); how to check that the work is done (a command, a test suite, a list). Ask only for the missing parts, in one message. If the user does not know how to check the work, propose a check and ask for a yes.

## Step 2. Write the prompt

```
<Goal, in one or two sentences.>

Folder: <full path>. Scope: <files, folders or areas>. Out of scope: <what not to touch>.
Limits: <branch, tools, what must not change>.

Done means: <a result that a command can check>.

Stop and ask me only if:
- a choice has no clear answer from the code or this prompt,
- a step is destructive (delete data, force-push, change anything outside the folder),
- a change goes outside the scope above.
Otherwise keep going. Put status notes in the same message as your next action.

Before step 1, make <folder>/HANDOFF.md with the Goal, Done means and these stop rules, and keep it current after each step that changes files. If you have the handoff skill, load it.
Keep your task list in TASKS.md. Tick each item when it is done.
For each choice, give the reason in at most three sentences.

End the run with a report under three headings:
## Blocked on me
## Changed
## Found
Mark anything you could not confirm, and say where you looked.
```

Leave out the HANDOFF.md and TASKS.md lines when there is no work folder.

Rules for the text:
- "Done means" must be checkable. "The code is clean" is not. "`mvn verify` passes and no class imports `OldClient`" is.
- Delete empty lines such as "think carefully" or "be thorough" (advice for Opus 5.5; other models can need other advice).
- Do not ask the agent to repeat its reasoning. Ask for a short reason instead.

## Step 3. Special tasks

- Audit or migration across a large codebase: add "Give each part (module, service or folder) to its own subagent. Check the evidence of each result before you accept it."
- Design work: ask which styles to leave out, and name them in the prompt as a list of specific patterns.

## Step 4. Give it

Give the prompt in one code block. Then say: keep permission prompts on for destructive commands; read "Blocked on me" first when the run ends.
