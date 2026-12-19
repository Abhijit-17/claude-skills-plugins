# Plan file format

Written in ASD-STE100. One file for each day: `<plan_folder>/YYYY-MM-DD.md`. Leave out each section that has no items, except "Tomorrow", which always stays.

```
# Plan YYYY-MM-DD
Written: YYYY-MM-DD HH:MM <time zone> · Machine: <home or office> · Folders: <the watched folders, short names>

## Risk tonight
- <what can be lost or break> · evidence: <file, commit, PR or run> · fix (not run): `<command>`

## Tomorrow (YYYY-MM-DD)
1. **<verb> <object>**
   - Why now: <one clause> · evidence: <file:line, commit, PR, run or "conversation">
   - First move: <one action, less than 15 minutes>
   - Done when: <a result that the user can see>

## Waiting on others
- <what> · on: <who or where> · evidence: <...>

## Decisions made today
- <decision> · because: <reason>

## Dead ends
- <what was tried> · failed because: <reason>

## Done today
- <item> · <commit, PR or file>

## Parked
- <item> · because: <reason>
```

In the morning, the Morning job adds one line under each priority: `- Morning check: valid | done (<evidence>) | changed (<what>)`.
