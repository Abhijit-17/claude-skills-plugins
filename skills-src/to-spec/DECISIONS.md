# Job: Decisions with defaults (settle the open decisions before the spec)

A local addition of this build (not upstream). Written in ASD-STE100. The method is Lucas Meyer's ("L plan"), as he and dex (Factory) describe it, in our own words. Use it when a design has many open decisions and an interview with one question in each turn would waste the user's time, because the user takes the recommended answer most of the time. Do not use it when the goal itself is not clear: ask about the goal first (or use the grilling skill).

## Steps

1. **Read** the goal, the code and the research that you have. If the goal is not clear, ask about the goal only, then continue.
2. **Order the decisions** top-down: big decisions first, and a decision depends only on decisions above it.
3. **Write the decision document.** For each decision:
   - a heading `D<n>: <the decision, written as made>`;
   - the default, in 1 or 2 sentences, and the reason;
   - a short outline or code snippet, if it makes the decision clear;
   - a collapsed block (`<details><summary>Alternatives</summary> ... </details>`) with each alternative, labelled A, B, C, and why not.
4. **Ask** the user to read from the top and to reply with the first decision to change, in a short form such as `D3 B` (decision 3, alternative B) or `D3: <comment>`, or with "all accepted".
5. **Read the reply this way, and say how you read it:** for a reply on D<k>, D1 to D<k-1> are accepted, D<k> changes, and D<k+1> onwards are not read yet. Rewrite D<k> and every decision below it so that they fit, then ask again from D<k>.
6. **Keep the main document short.** If one decision needs more than 2 turns of discussion, offer a separate research task for it (a sub-agent or a new session, RUNTIME.md section 2), and continue with the other decisions.
7. **When the user says "all accepted"** (or "implement"), mark the document as decided and give the decisions in one table: decision, choice, reason. This table is the source for "Implementation Decisions" in the spec (step 3 of SKILL.md).
