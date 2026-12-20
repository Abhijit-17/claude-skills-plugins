#!/usr/bin/env bash
# check-file-tokens.sh: stop files that are too large for an agent to read.
# From the skill file-token-limit-hook, build 2026-12-20.1. Works on bash 3.2.
#   check-file-tokens.sh              check the staged files (pre-commit)
#   check-file-tokens.sh --base REF   check the files changed since REF (CI)
# Tokens = bytes / 4 (an estimate). Read-only: it changes no file.
# An old file over the limit passes if it does not grow.
set -u

LIMIT=5000     # tokens for each file
MODE=log       # log = warn only, block = stop the commit
# Files that agents do not write (shell patterns on the full path in the repo):
IGNORE='*.lock *-lock.json *-lock.yaml *.min.js *.min.css *.map *.svg *.csv *.snap */generated/* generated/* */vendor/* vendor/* */dist/* dist/* */target/* target/*'

base=
case "${1:-}" in
  '') ;;
  --base) base=${2:-}; [ -n "$base" ] || { echo "file-token-limit: --base needs a ref" >&2; exit 2; } ;;
  *) echo "file-token-limit: unknown option $1" >&2; exit 2 ;;
esac
cd "$(git rev-parse --show-toplevel)" || exit 2

if [ -n "$base" ]; then
  old=$(git merge-base "$base" HEAD) || { echo "file-token-limit: no common commit with $base" >&2; exit 2; }
  new=HEAD
  list() { git diff --name-status -z -M --diff-filter=ACMR "$old" HEAD; }
else
  old=HEAD; new=
  git rev-parse -q --verify HEAD >/dev/null || old=$(git hash-object -t tree /dev/null)
  list() { git diff --cached --name-status -z -M --diff-filter=ACMR "$old"; }
fi

ignored() {
  local p
  set -f
  for p in $IGNORE; do
    # shellcheck disable=SC2254
    case "$1" in $p) set +f; return 0 ;; esac
  done
  set +f
  case "$(git check-attr linguist-generated -- "$1")" in *': set'|*': true') return 0 ;; esac
  return 1
}

over=0
while IFS= read -r -d '' status; do
  IFS= read -r -d '' from || break
  path=$from
  case "$status" in R*|C*) IFS= read -r -d '' path || break ;; esac
  size=$(git cat-file -s "$new:$path" 2>/dev/null) || continue
  tokens=$((size / 4))
  [ "$tokens" -gt "$LIMIT" ] || continue
  ignored "$path" && continue
  git cat-file blob "$new:$path" 2>/dev/null | LC_ALL=C grep -Iq . || continue   # binary or not a file
  before=$(git cat-file -s "$old:$from" 2>/dev/null || echo 0)
  if [ $((before / 4)) -gt "$LIMIT" ] && [ "$size" -le "$before" ]; then continue; fi
  over=$((over + 1))
  echo "file-token-limit: $path has about $tokens tokens (limit $LIMIT)." >&2
done < <(list)

[ "$over" -eq 0 ] && exit 0
cat >&2 <<'MSG'
How to fix it:
  1. Find the natural parts of the file (one responsibility for each part).
  2. Move each part to its own file with a clear name.
  3. Keep the public names and the behaviour. Update the imports.
  4. Run the build and the tests, stage the files and commit again.
Do not shorten names, remove tests or comments, or split at a random line to pass.
Do not change the limit or the ignore list, and do not use --no-verify: ask a person.
MSG
if [ "$MODE" = block ]; then exit 1; fi
echo "file-token-limit: log mode, not blocked." >&2
exit 0
