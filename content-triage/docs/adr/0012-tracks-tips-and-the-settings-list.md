---
status: accepted
date: 2026-12-19
---

# Tracks, Tips and the Settings List

A bucket says what to do with an item. Two topics matter to AB in many buckets: how to learn better with AI, and how to get better results from Claude and Codex with fewer tokens. Their small tips were lost. On 2026-12-19, about 12 tips on token efficiency were Weak Fit lines with no next step, and some of them were only a change of one setting. AB asked for Tracks, a longer digest, and a list of setting changes (2026-12-19; handoff `ContentTriage/handoffs/HANDOFF-2026-12-19-skillsplugins-content-triage-tracks.md`).

Build 2026-12-19.1 adds:

- **Track.** A new optional ledger field `track`: `learning` or `efficiency`. One item has at most one Track and still exactly one bucket. A Track does not change the Fit Score. The Tracks are narrow: an item about agents in general has no Track.
- **Tip and Combined Proposal.** A Weak Fit item with a Track is a Tip. When a Track has 5 Tips that are not used yet (config key `track_tip_batch`), the run writes one Combined Proposal ("improve <skill>" for a skill that the Track feeds) with all the links, and marks the Tips as used (`tip used in S-...` in `note`). At most one for each Track in one run. It counts against the daily Skill-bucket limit. If the fed skill does not exist yet (on 2026-12-19: `claude-usage-audit`, `claude-code-context-diet`), the Proposal is "build <skill>" and links its handoff (AB, 2026-12-19).
- **Setting test and Settings List.** Before a Skill-bucket Proposal, the run asks: is the whole method one setting, one flag or one line in a rules file? If yes, it writes a Setting Entry (`C-YYYYMMDD-N`) in `settings-list.md` of the Data Folder, with the key checked in the official docs ("not checked" if the docs do not have it), and no Proposal. The skill never changes AB's settings files. New commands `setting applied <C-ID> <Mac>` and `setting reject <C-ID>` change the status.
- **Digest.** A new section "Tracks" after "Top pick": the new items of each Track, the Tip count ("3 of 5"), and the new Setting Entries. An item in a Track stays in its bucket section; the counts line counts it once. `status` also shows the Tracks and the open settings.

## Considered Options

- **A third bucket for each topic.** Rejected: an item would then lose its real next step (Learn, Skill, Mindset). A Track is a second label, not a second bucket.
- **More Tracks (agents, careers, Java).** Rejected by AB for now: wide Tracks would fill the section and hide the small tips. Add a Track only with an ADR.
- **A Skill-bucket Proposal for a one-setting tip.** Rejected: a skill that changes one key costs more context than it saves, and the setting changes with each release. A Setting Entry with a docs check date is cheaper and easy to check again.
- **Let the run change the settings.** Rejected: the settings files are AB's, on two Macs, and a run must write only in the Data Folder (ADR 0003).

## Consequences

- `apply-run.py` accepts `track` in new items and in `updates`, refuses other values, writes Setting Entries from the new results field `settings` (it refuses an ID that exists), writes the "Tracks" section, and has two new commands: `tracks DATA` (Tip counts and open settings) and `setting DATA <C-ID> applied <Mac> | rejected`.
- Older ledger lines and older day files have no `track` and no `settings`. They stay valid.
- One-time backfill after the install, in the Content Triage project: set `track` on the 13 ledger lines that the handoff lists. Do not triage them again. The 12 `efficiency` Tips give a first Combined Proposal; check them against the fed skills first.
- The digest is longer by the Tracks section. It is not folded by the read-time check.
