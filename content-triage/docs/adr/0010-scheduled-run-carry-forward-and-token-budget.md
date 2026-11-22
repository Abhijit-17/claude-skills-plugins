---
status: accepted
date: 2026-11-22
---

# One evening run with a graceful shutdown, a Carry-forward section, and a token budget

AB does not want the Mac on all day. AB is not an admin on the work Mac, so `pmset schedule wake` is not possible: the Mac cannot wake itself for a run. Thus the Scheduled Task runs at one fixed time (19:05 Asia/Calcutta, AB, 2026-11-21), and AB keeps the Mac on and the Claude desktop app open at that time. The run happens in the device shell, which is a Linux VM: it cannot shut down macOS. Thus a complete Scheduled Task run writes a **Shutdown Request** (`state/shutdown.request`), and a launchd watcher on the Mac (`tools/mac-shutdown/`, no admin rights) shuts the Mac down gracefully, with a 2-minute notice and a stop file. The key `shutdown_after_run` (default `no`) turns this on. A run in a live chat never writes the request.

AB does not always answer a digest the same day. Thus each digest has a **Carry-forward** section, "Still open from earlier digests": open Proposals, "Decide:" problems, and More and Jobhunt items that AB has not decided, with their age. The optional key `max_open_points` lets a run set a **Run Block** itself when too many points are open, so that a final digest is the next step (AB did this by hand on 2026-11-18).

Page reads cost many tokens (the 2026-11-18 run: one batch call with a screenshot for each X profile; list text and transcripts passed through the model). Thus stored scripts (`scripts/`, ADR build 2026-11-22.1) read the lists and the pages and return only the new items, and the page cuts the transcripts. Measured on 2026-11-22: all YouTube lists in one call (2 lists in 1.3 s), one X profile in 3 to 4 s, Bookmarks in 3.5 s, one transcript in 5.7 s, each in one call. `apply-run.py` writes all files from one results file, so the model writes only the outputs. Fast Triage Step A applies to all X profile posts. Each digest reports the browser scripts, the tokens and the API cost estimate with a month forecast.

## Considered Options

- **The Mac wakes itself with `pmset`.** Rejected: it needs admin rights.
- **The run calls `osascript ... shut down` from the device shell.** Rejected: the shell is a Linux VM, not macOS.
- **The run shuts down the Mac with computer use.** Kept as a fallback only, if the watcher does not work (tools/mac-shutdown/README.md).
- **Read X through the JSON endpoints of the X web app.** Rejected by AB on 2026-11-22. It uses AB's session headers outside the normal page, it can break without notice, and X can flag the account.
- **Read with subagents.** Rejected: stored scripts read the full data with no extra agent and fewer tokens (AB, 2026-11-22).
- **Use the official APIs.** Not now. Each run reports what the APIs would cost, so AB can decide with data. Prices on 2026-11-22: X post read $0.005, owned read (bookmarks) $0.001, user read $0.010; YouTube Data API free up to 10,000 units a day, with no API for Watch later or for transcripts of other people's videos.

## Consequences

- New config keys: `shutdown_after_run` (no), `max_carry_lines` (20), `max_open_points` (off).
- `.gitignore` of the Data Folder has `/state/shutdown.request`.
- The digest is longer by the Carry-forward section. The size check shortens it to counts first.
- The Digest Page is off by default (`digest_page = no`): AB uses only the Markdown digests (2026-11-22).
- Carry-forward Proposals come again with their full text, so AB reads only one digest each day. Decisions get IDs (`D-YYYYMMDD-N`).
- New config keys: `digest_page` (no) and the API prices.
