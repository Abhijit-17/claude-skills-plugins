---
status: accepted
date: 2026-11-26
---

# Read the references that the author relies on, before a Learn or Skill Proposal

An X post, an article or a video description often gives part of its idea to another page: "details in my guide", "built on this repo", "the paper shows". The skill read only the item and, for a post, one main link. It never followed a nested link. So a Proposal could repeat a claim that the item did not prove, and a skill draft could miss the method that sits in the reference. On 2026-11-25, AB approved 10 Skill Proposals. The drafts came from digest text only, and several sources and their references had never been opened (for example the linked article of a home-repo-setup post, a paper link, and the Anthropic and Cloudflare pages).

An item that gets a Learn or Skill-bucket Proposal now gets a **reference check** (reading.md, "References of an item"):

- It collects the links of the item (post text, Thread, linked article, video description). It chooses the links that the author relies on: the author gives a claim, method, figure or tool to the link, and the item does not state it in full.
- It reads each chosen link, read-only, one level deep, with the same limits as "One web link". It never follows the links inside a reference.
- It writes the result in the ledger field `refs` (`read: <url>` or `not read: <url> (<reason>)`) and the flag `refs_not_read`, and in the line `References:` of the Proposal.
- `approve` of a Skill-bucket Proposal reads the source and its references in full before the draft. It never writes the draft from the Proposal text.
- An Add-to-Course approval copies the `References:` line into `SOURCES.md` as a note. teach-from-source runs its own reference check at Map (teach-from-source ADR 0007).

## Considered Options

- **Check every item.** Rejected by AB (2026-11-26): it costs tokens (ADR 0010), and most items get no output.
- **Follow links to any depth.** Rejected: one level covers what the author relies on. AB chose one level.
- **Read every link on the page.** Rejected: share links, profiles and sponsor links are noise. The skill chooses the relied-on links.
- **Leave it to teach-from-source and to the skill build.** Rejected for the Skill bucket: the draft is written at `approve`, and a wrong draft costs more than a read.

## Consequences

- New config key `max_references_per_item` (3). New ledger fields `refs` and `refs_not_read` (a missing `refs` on an older line means "not checked").
- `read-post.js` takes a third argument (`CT.readLinks(list, maxWords, true)`) and prints `REF|key|url|anchor|context` lines. `read-transcript.js` prints a `LINKS|id|...` line with the links of the description. `apply-run.py` lets `updates` change `refs`.
- A run that makes Proposals reads up to 3 more pages for each of them. The usage report counts them as pages.
- Known limit: the link data of some X posts is incomplete (open defect of build 2026-11-22.1). When a post shows a link that the script did not find, read it from the page text.
