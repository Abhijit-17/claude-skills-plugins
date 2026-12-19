---
name: spotlight-index-audit
description: On a Mac used for agent coding, find which code folders, git worktrees, dependency and build folders and AI coding app data folders Spotlight indexes, with file counts and the current CPU of the Spotlight processes, give the exact paths to exclude in System Settings, and check afterwards that they show 0 indexed files while /Applications stays searchable. Read-only. Use when the Mac runs hot, is slow or drains the battery during agent work, or the user asks about Spotlight indexing, even if the user does not name the skill.
license: MIT
metadata:
  build: "2026-12-20.1"
  source: "x.com/NicolasZu/status/2131267717785153752 (a prompt; content-triage S-20261212-2); the CPU measure before and after is own work, because the source gives no measurements. AB's table #28, 2026-12-19. 2026-12-20.1: count query fixed after AB's first real run (all counts were 0), self-check added."
---

# Spotlight index audit

Stop Spotlight from indexing folders that change all the time during agent work, and measure the effect. macOS only. Written in ASD-STE100.

## Rules

1. **Read-only.** The audit changes nothing. Never run `mdutil -i off`, `mdutil -E` or `mdutil -X`, never delete the index, never rename a folder to `.noindex`, and never add a `.metadata_never_index` file.
2. **The user changes the setting.** The user adds the folders in System Settings, Spotlight, Search Privacy. Use computer use for it only after the user's yes for that action.
3. **Managed Macs.** On a Mac that the user's company manages (a device management profile), the Spotlight settings can be locked. If the user sees a "managed" note there, stop and give the list of folders for the IT team.
4. **Measure, do not promise.** Report the CPU of the Spotlight processes before and after. A smaller CPU is a measured result, not a promise.

## Steps

1. **Before.** Run:
   ```
   python3 "<skill folder>/scripts/spotlight_audit.py" <code folders> --cpu-seconds 60
   ```
   Give the folders where the user keeps code (for example the folder of their repos). The script also checks the data and cache folders of AI coding and developer apps (Claude, Codex, Cursor, VS Code, JetBrains, npm, Gradle, Maven and others). It prints the Spotlight status, the average CPU of the Spotlight processes over 60 seconds, the number of apps found in /Applications, and a table of the folders with indexed files, largest first. Hidden folders that show 0 are only counted. Before it counts, the script checks each code folder: if Spotlight finds a real file there by name but the count is 0, the script stops with "count query is wrong". Then do not use any result. A folder with no answer shows in its own list; check it again.
2. **Choose.** Propose to exclude the folders with many indexed files that the user does not search with Spotlight: dependency and build folders, worktrees, app data and caches, and code folders that the user searches in the editor. Keep the folders that the user searches in Spotlight (ask). Exclude a parent folder in place of many child folders where that is correct.
3. **The user excludes** the folders (rule 2): System Settings, Spotlight, Search Privacy, then add each folder. On a managed Mac, rule 3.
4. **After** (wait a few minutes): run the same command again. Each excluded folder must show 0 or be absent from the table, and /Applications must still show apps. Report the CPU before and after, with the note that one sample of 60 seconds varies; run it again at a quiet time if the numbers are close.
