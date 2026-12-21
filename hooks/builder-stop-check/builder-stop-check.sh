#!/bin/bash
# builder-stop-check: a Stop hook for builder sessions only (#363).
#
# It refuses a builder's stop once when the branch holds work that is not on
# GitHub: a commit not pushed, or no PR. The second stop always passes.
#
# The rules (the brief on #363):
#   1. stdin is the hook JSON. stop_hook_active true: exit 0.
#   2. No commit of the branch's own beyond origin/main: exit 0.
#   3. Refuse when the branch's tip is not the tip of origin/<branch> (or
#      there is none), or when no PR exists for the branch in any state
#      (one `gh pr list` call).
#   4. Any read that fails or times out: exit 0. A failed read never holds a
#      builder.
#   5. A refusal is exit 2 with the reason on stderr. Its first line is fixed
#      so transcripts can be counted by it.
#   6. Reads only: no write, no push, no network call but the one gh read.

set -uo pipefail

GH_CAP=15
FIRST_LINE='builder-stop-check: this branch has work that is not on GitHub.'

INPUT=$(cat) || exit 0

# Not a JSON object (empty, or text that does not open with { and close
# with }): exit 0.
TRIMMED=$(printf '%s' "$INPUT" | tr -d ' \t\r\n')
[[ "$TRIMMED" == \{*\} ]] || exit 0

# The top-level keys stop_hook_active and cwd, read as git-guardrails reads
# cwd: only keys directly inside the outermost object count, so the same
# text inside last_assistant_message (which arrives escaped) is skipped.
# Prints "active" for stop_hook_active true, and "cwd<TAB><value>".
FIELDS=$(printf '%s' "$INPUT" | tr '\n\t\r' '   ' | awk '{
  s = $0; n = length(s); depth = 0; i = 1
  while (i <= n) {
    c = substr(s, i, 1)
    if (c == "{" || c == "[") { depth++; i++ }
    else if (c == "}" || c == "]") { depth--; i++ }
    else if (c == "\"") {
      j = i + 1
      while (j <= n) { d = substr(s, j, 1); if (d == "\\") j += 2; else if (d == "\"") break; else j++ }
      key = substr(s, i + 1, j - i - 1); i = j + 1
      if (depth == 1 && (key == "cwd" || key == "stop_hook_active")) {
        k = i; while (substr(s, k, 1) == " ") k++
        if (substr(s, k, 1) != ":") continue
        k++; while (substr(s, k, 1) == " ") k++
        if (key == "stop_hook_active") {
          if (substr(s, k, 4) == "true") print "active"
        } else if (substr(s, k, 1) == "\"") {
          m = k + 1
          while (m <= n) { d = substr(s, m, 1); if (d == "\\") m += 2; else if (d == "\"") break; else m++ }
          print "cwd\t" substr(s, k + 1, m - k - 1)
          i = m + 1
        }
      }
    }
    else i++
  }
}') || exit 0

# Rule 1: the host already refused this stop once; let it end.
grep -qx 'active' <<<"$FIELDS" && exit 0

# The repository: the hook input's cwd (JSON escapes \\ and \/ decoded),
# else the folder the hook runs in.
DIR=$(printf '%s\n' "$FIELDS" | sed -n 's/^cwd\t//p' | head -n 1 \
  | sed -e 's/\\\\/\x01/g' -e 's/\\\//\//g' -e 's/\x01/\\/g')
[[ -n "$DIR" ]] || DIR=$PWD
[[ -d "$DIR" ]] || exit 0

# The branch. A detached HEAD has none: exit 0.
BRANCH=$(git -C "$DIR" symbolic-ref --quiet --short HEAD 2>/dev/null) || exit 0
[[ -n "$BRANCH" ]] || exit 0

# Rule 2: no commit of its own beyond origin/main.
AHEAD=$(git -C "$DIR" rev-list --count "refs/remotes/origin/main..HEAD" 2>/dev/null) || exit 0
[[ "$AHEAD" =~ ^[0-9]+$ ]] || exit 0
[[ "$AHEAD" -eq 0 ]] && exit 0

HEAD_SHA=$(git -C "$DIR" rev-parse --verify --quiet HEAD 2>/dev/null) || exit 0

# Rule 3, the push: origin/<branch> missing, or not at the branch's tip.
# rev-parse --verify --quiet exits 1 with no output for a ref that does not
# exist; any other failure is a failed read.
REMOTE_SHA=$(git -C "$DIR" rev-parse --verify --quiet "refs/remotes/origin/$BRANCH" 2>/dev/null)
rc=$?
case $rc in
  0) PUSH_MISSING=$([[ "$REMOTE_SHA" == "$HEAD_SHA" ]] && echo '' || echo 'not at the tip') ;;
  1) PUSH_MISSING='none' ;;
  *) exit 0 ;;
esac

# Rule 3, the PR: one gh read, any state. --head= keeps a branch name that
# starts with a hyphen from reading as a flag.
PRS=$(cd "$DIR" 2>/dev/null && timeout "$GH_CAP" gh pr list --head="$BRANCH" --state all --limit 1 --json number 2>/dev/null) || exit 0
PRS=$(printf '%s' "$PRS" | tr -d ' \t\r\n')
case "$PRS" in
  '[]') PR_MISSING=1 ;;
  '['*'"number"'*']') PR_MISSING='' ;;
  *) exit 0 ;;
esac

[[ -z "$PUSH_MISSING" && -z "$PR_MISSING" ]] && exit 0

{
  echo "$FIRST_LINE"
  case "$PUSH_MISSING" in
    none) echo "Missing: the push. The branch has no copy on origin." ;;
    'not at the tip') echo "Missing: the push. The branch's tip is not the tip of origin/$BRANCH." ;;
  esac
  [[ -n "$PR_MISSING" ]] && echo "Missing: the PR. No PR exists for this branch."
  echo "Push, open the PR, post the state-back comment and message the manager."
  echo "Or, if you parked on purpose, stop again."
} >&2
exit 2
