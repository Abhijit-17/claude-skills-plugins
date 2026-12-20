# Implicit state machines: find one and make it explicit

A local addition of this build (not upstream). Written in ASD-STE100. Use it when bugs come from combinations of state that must not occur, or when a status changes in many places. The goal is **locality**: one module owns the states and the transitions, behind a small interface.

## Rules

1. One machine at a time. Change no code before the user's yes in step 4.
2. Keep the behaviour. Do not change stored values (database columns, messages) or values in an external contract. If the new model needs other values, map them at the seam, or stop and show the migration.
3. Leave simple code alone. If the status changes in one place and no combination is wrong, change nothing and say so.

## Steps

1. **Find.** Search the scope that the user names for status fields, enums, boolean flags and nullable dates that change together or in many places. Also search the SQL, stored procedures and jobs that write them. For each candidate, give the files, the count of places that write it, and the past bugs that the git log shows. Recommend the one with the most benefit, and let the user choose.
2. **Map what the code does now.** Make a table: from, event, to, guard, side effects, file and line. Include writes that check no earlier state.
3. **Mark what must not occur.** List the combinations and transitions that look wrong, and say if the code can reach each one now. Ask the user to confirm the list: the code shows what can occur, only the user knows what is permitted.
4. **Propose the model.** Named states, a transition table, and one function that makes each change and refuses a forbidden one. Use the simplest form that the language has (for example an enum with a transition map, or a sealed type in Java). Add no library without a yes. Say what happens to records that are already in a forbidden state, and to two changes at the same time (a version column or a conditional update). **Stop and wait for the user's yes.**
5. **Change it** on a branch, in small commits. First write tests that pin the permitted behaviour of now. Then add the model, move one writer at a time to it, and delete the old flags last. Test each permitted transition, and test that each forbidden one is refused.
6. **Close the door.** Search again: no code outside the module writes the state. Propose a check that keeps it so (the retro-to-checks skill, if it is installed).

## Report

The machine, the old count of writers and the new one, the forbidden transitions that the code could reach before, the tests and their results, the records or cases that need a decision, and the next candidate.
