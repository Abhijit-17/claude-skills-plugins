# Job: Score (one pull request, before the merge)

Written in ASD-STE100. Findings say what is wrong in a change. Merge risk says what can go wrong if it merges. Run this job apart from the findings review, so that it can run again after a fix.

1. **Check the session** (rule 2 of SKILL.md).
2. **Read** the diff, the pull request description, and the code paths that the change touches. Find the callers and the users of what changed.
3. **Score 3 risks**, each low, medium or high, each with one sentence of evidence:
   - **Blast radius:** how far a fault can reach (the user flows, components and services that the change can touch).
   - **Behavioral complexity:** how hard the change is to reason about. This is not its size: changes to an algorithm, to concurrency or to the order of steps are complex for people and for models.
   - **Potential damage:** how bad a fault is (for example a shared payments library against a docs page). Business criticality goes here.
4. **Reversibility.** Say if the change can be undone easily (a two-way door) or not (a one-way door, for example a database migration that drops data). A one-way change raises the damage score.
5. **Overall risk** = the highest of the 3 scores, unless the repo policy says otherwise (rule 3: unknown is high).
6. **Lane:** low (no human review, if the repo policy allows it), medium (one human reviewer), high (review the spec and the plan too). Rule 5 applies.
7. **Lower the risk:** give one prompt that an agent can use (split the change, add a feature flag, add a test at the risky seam, make the migration reversible). After the change, score again.
8. **For a set of related changes**, score each one and the whole set.

## Report

```
Merge risk: <low | medium | high>   Lane: <...>
- Blast radius: <level> · <one sentence> · evidence: <file, caller>
- Behavioral complexity: <level> · <one sentence> · evidence: <...>
- Potential damage: <level> · <one sentence> · evidence: <...>
- Reversible: <yes | no> · <why>
Lower the risk: "<prompt>"
Open findings: <number, or none>
```
