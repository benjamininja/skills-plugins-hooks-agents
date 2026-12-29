#!/bin/bash
# git-guardrails — adapted from mattpocock/skills' git-guardrails-claude-code
# (github.com/mattpocock/skills/tree/main/skills/misc/git-guardrails-claude-code).
#
# PreToolUse hook intercepting shell tool calls (Bash, PowerShell and the
# desktop app's terminal tool, mcp__terminal__run_in_terminal) before
# execution. All pass the command as tool_input.command. The terminal tool's
# folder is the tab's and unknown here, so from it a push that names no branch
# and a force branch delete are blocked unless the command has -C with a full
# path written out (#614).
#
# What changed from upstream:
#   - `git push` is branch-aware: blocked only when the target is
#     main/master (by explicit refspec, or by falling back to whatever
#     branch is currently checked out when the command names no branch at
#     all). Upstream blanket-blocks ALL push. The checked-out branch is read
#     in this order: the command's own -C path; then the top-level `cwd` of
#     the hook input (the worktree, in a worktree session), which skips the
#     CLAUDE_PROJECT_DIR lookup (the main checkout in a worktree session) but
#     only when the whole command is exactly a plain push (rule B, below);
#     then CLAUDE_PROJECT_DIR, then $PWD. A network path in -C, or in a `cwd`
#     that is used, blocks and is never given to git.
#   - reset --hard / clean -f / checkout . / restore . stay blanket-blocked
#     — always destructive regardless of branch.
#   - A force branch delete (-D, -d -f, --delete --force, ... any spelling)
#     is blocked unless every branch it names has a merged PR whose head
#     commit is the branch's local tip (`gh pr list --head <b> --state merged`,
#     10 s cap). No branch named, a pattern, `$`, a backtick, or a missing or
#     failing gh all block.
#   - No jq dependency: the command string is pulled out of the hook JSON
#     with bash's own `=~` (with sed for a long input), honoring escaped
#     quotes (jq isn't reliably on PATH here).
#
# How a command is read (each step exists because a real bypass got through
# without it — see tests/test_git_guardrails.py):
#   1. Line continuations are joined; remaining newlines act as `;`.
#   2. The command is split on && || ; | & and each segment judged alone.
#   3. git's global options (-C <path>, -c k=v, --git-dir=…) are removed, so
#      `git -C x push` is seen as `git push`.
#   4. Quotes, backticks, parentheses, braces and `$` become spaces, and
#      whitespace is collapsed, so `(git push)`, `bash -c 'git restore .'`
#      and `git  push` all read as plain words.
#   5. Each segment is also read the way Bash and PowerShell read it (#168):
#      quotes removed and joined, escapes resolved, and a word whose last
#      path part is git (any case, .exe/.cmd/.bat/.com) becomes `git`. So
#      `"git"`, `g''it`, `Git` and `& "C:\...\git.exe"` read as `git`. Quoted
#      text is read again, up to 3 passes, for `bash -c '...'`. A word the
#      hook cannot read (`$`, a glob) right before a guarded verb or a dash
#      word is tried as `git`. Every reading is judged; any one blocks.
#   6. Odd syntax next to a guarded verb (a backtick, a bracket, `$`, a
#      redirection) gives readings of its own, with that verb as git (#295).
# When in doubt the hook blocks: text after a `#` still counts toward a
# block, and never toward an exemption.
#
# Layered-defense note: this is a text match on one tool call. It does not
# see git run from inside a script file, `gh api`, an alias, a push typed by
# hand in a terminal, or another machine — see hooks/git-guardrails/README.md.
# The GitHub ruleset on `main` is the layer that cannot be bypassed locally.

set -uo pipefail
# The input is read as bytes in every locale: sed, grep, tr and bash itself
# read the environment, and a plain assignment would not reach them.
export LC_ALL=C

# --- patterns (#289) ---------------------------------------------------------
# Every pattern the hook matches with, and the parts they are built from, set
# here and nowhere else: tests/test_git_guardrails.py compiles each one. A
# pattern that does not compile makes `[[ =~ ]]` return 2, which reads as no
# match and would let a command pass.

# tool_input.command, as a JSON string body: any run of escaped chars (\x)
# or non-quote/non-backslash chars, up to the closing unescaped quote.
RAW_RE='.*"command"[[:space:]]*:[[:space:]]*"((\\.|[^"\\])*)".*'

# The tool a hook input names: `"tool_name": "<name>"`, with plain quotes. In a
# command's own text the quotes arrive escaped, so it never matches there.
TOOL_NAME_RE='"tool_name"[[:space:]]*:[[:space:]]*"[^"\\]*"'

# Rule B's plain push (see USE_HOOK_CWD below).
PLAIN_PUSH='^[[:space:]]*git[[:space:]]+push([[:space:]]+(-u|--set-upstream))?([[:space:]]+[A-Za-z0-9_][A-Za-z0-9._-]*)?[[:space:]]*$'

# A value for a global option: "quoted", 'quoted', or a bare word.
VAL="(\"[^\"]*\"|'[^']*'|[^[:space:]]+)"
# git's global options that can sit between `git` and the subcommand.
GLOBAL_OPT="[[:space:]]+((-C|-c|--git-dir|--work-tree|--namespace|--exec-path|--super-prefix|--config-env|--attr-source|--shallow-file)([[:space:]]+|=)${VAL}|--no-pager|--paginate|-p|-P|--bare|--no-replace-objects|--literal-pathspecs|--no-literal-pathspecs|--glob-pathspecs|--noglob-pathspecs|--icase-pathspecs|--no-optional-locks|--no-advice|--no-lazy-fetch|--exec-path)"
# The same, with any other `--word` or `--word=value` (#295), so an option the
# hook does not know never hides the subcommand. Used only right after the git
# that starts a reading: a guarded flag after a later word that ends in git
# is never taken for an option of git's own.
GLOBAL_OPT_ANY="[[:space:]]+((-C|-c|--git-dir|--work-tree|--namespace|--exec-path|--super-prefix|--config-env|--attr-source|--shallow-file)([[:space:]]+|=)${VAL}|--no-pager|--paginate|-p|-P|--bare|--no-replace-objects|--literal-pathspecs|--no-literal-pathspecs|--glob-pathspecs|--noglob-pathspecs|--icase-pathspecs|--no-optional-locks|--no-advice|--no-lazy-fetch|--exec-path|--[[:alnum:]][[:alnum:]-]*(=${VAL})?)"

# Zero or more arguments, then the one named: `<sub>( <arg>)* <wanted>`.
ARGS='([[:space:]]+[^[:space:]]+)*[[:space:]]+'
END='([[:space:]]|$)'

# The checks of check_segment, in the order they run.
RE_GIT='(^|[^[:alnum:]_.-])git(\.exe)?([[:space:]]|$)'
RE_RESET="git reset${ARGS}--hard${END}"
RE_CLEAN="git clean${ARGS}(-[[:alnum:]]*f[[:alnum:]]*|--force)${END}"
RE_BRANCH="git branch${END}"
# `.` and its other spellings: `./`, `./.`, `./*`, `..`
RE_CHECKOUT_DOT="git checkout${ARGS}\.[./*]*${END}"
RE_RESTORE_DOT="git restore${ARGS}\.[./*]*${END}"
RE_STAGED="[[:space:]](--staged|-S)${END}"
RE_WORKTREE="[[:space:]](--worktree|-W)${END}"
RE_SWITCH="git (checkout|switch)${END}"
RE_CREATE='(-[[:alpha:]]*[bBcC]|--create|--force-create|--orphan)'
RE_NAMED='(main|master)'
RE_SET_SWITCH="git (checkout|switch)${ARGS}(${RE_CREATE}[[:space:]]+${RE_NAMED}${END}|-[[:alpha:]]*[bBcC]${RE_NAMED}${END}|--[[:alpha:]-]+=${RE_NAMED}${END})"
RE_TO_MAIN="git (checkout|switch)${ARGS}${RE_NAMED}${END}"
RE_PUSH="git push${END}"
RE_PUSH_MAIN="(^|[[:space:]:+]|refs/heads/)(main|master)${END}"
# A -C value that fixes a folder (#614, from the terminal tool): a full path
# written out, from the root or a drive, with nothing the shell still has to
# fill in (no variable, substitution, glob, brace, history or percent sign).
FULL_PATH='^([A-Za-z]:[/\\]|[/\\]).*$'
FULL_PATH_FILL='[]$`*?[{}()!%]'
# --- end of patterns ---------------------------------------------------------

# What the block message shows until a command has been read, and the note a
# reading adds to it (set per reading further down).
COMMAND="(no command could be read from the hook input)"
VIEW_NOTE=""

block() {
  echo "BLOCKED: '$COMMAND' — $1${VIEW_NOTE}. The user has prevented you from doing this." >&2
  exit 2
}

# For a hook input of up to LONG characters (below), builtins only up to the
# one awk run below (#289): each program started costs a fork and an exec,
# which is slow on Windows. A longer input starts `tr` and `sed` here too.
IFS= read -rd '' INPUT
# As `$(cat)` did: drop the trailing newlines.
while [[ "$INPUT" == *$'\n' ]]; do INPUT=${INPUT%$'\n'}; done

BS='\'
# Character sets for check_segment, as `tr` had them: for `flat`, quotes,
# backticks, parentheses, braces, `$` and tab become spaces; for `sw_all`,
# quotes, backticks and backslashes are deleted, and the rest become spaces.
FLAT_TO_SPACE=$'["\'`(){}$\t]'
SW_DELETE=$'["\'`\\\\]'
SW_TO_SPACE=$'[(){}$\t]'
# A hook input longer than LONG characters is read with the `tr` and `sed`
# lines the hook ran before #289, whose time grows in line with the input.
# Bash's own `=~` on RAW_RE and the cuts of `unescape` take time that grows
# faster than that, so on a long input they cost more than the few programs
# they save.
LONG=2000
is_long() { ((${#1} > LONG)); }
# True when the text in $1 matches the pattern named by $2 (a pattern of the
# block above). A text with a byte above 127 goes to `grep -E`, as before
# #289: grep and bash's own `=~` disagree on such bytes (with `\xffgit`, grep
# finds `git` as a word and bash does not), and grep's answer is the one the
# rules were written against. Plain ASCII is matched by bash itself.
#
# A `grep` that ends with a status other than 0 or 1 did not work, and its
# silence is not "no match" (#614): the command is blocked. The text goes in as
# a here-string, so no pipe status is mixed into the answer.
matches() {
  if has_high_byte "$1"; then
    local st
    grep -qE -- "${!2}" <<< "$1"
    st=$?
    ((st <= 1)) || block "a helper program failed (grep ended with status $st), so the command cannot be judged"
    ((st == 0))
  else
    [[ "$1" =~ ${!2} ]]
  fi
}
has_high_byte() {
  local LC_ALL=C
  [[ "$1" == *[$'\x80'-$'\xff']* ]]
}
# As `tr -s ' '`: each run of spaces becomes one, into SQUEEZED.
squeeze() {
  SQUEEZED=$1
  while [[ "$SQUEEZED" == *'  '* ]]; do SQUEEZED=${SQUEEZED//'  '/' '}; done
}

# The command (RAW_RE above); the input's newlines count as spaces. A long
# input is read with the hook's `tr` and `sed` of before #289 (LONG, above),
# here and for COMMAND and COMMAND_JOINED below.
RAW=""
if is_long "$INPUT"; then
  RAW=$(printf '%s' "$INPUT" | tr '\n' ' ' \
    | sed -n 's/.*"command"[[:space:]]*:[[:space:]]*"\(\(\\.\|[^"\\]\)*\)".*/\1/p')
else
  [[ "${INPUT//$'\n'/ }" =~ $RAW_RE ]] && RAW=${BASH_REMATCH[1]}
fi
# The shell tool of the desktop app that types a command into a tab of its
# Terminal panel (#614). It is read as Bash and PowerShell are, but the hook
# cannot know the folder its command runs in (see TERMINAL_TOOL below).
TERMINAL_TOOL_NAME=mcp__terminal__run_in_terminal
# The tool names the input holds, lowercased, into TOOL_NAMES. A `grep` that
# fails is told by TOOL_NAMES_FAILED, so a failed read is never "no tool named".
TOOL_NAMES=() TOOL_NAMES_FAILED=""
read_tool_names() {
  local out st line name
  TOOL_NAMES=() TOOL_NAMES_FAILED=""
  out=$(printf '%s\n' "${INPUT//$'\n'/ }" | grep -oE -- "$TOOL_NAME_RE")
  st=$?
  ((st <= 1)) || TOOL_NAMES_FAILED=1
  while IFS= read -r line; do
    [[ -n "$line" ]] || continue
    name=${line#*:}; name=${name#*\"}; name=${name%\"}
    TOOL_NAMES+=("${name,,}")
  done <<< "$out"
}
# Set when the input names the terminal tool. The folder its command runs in is
# the tab's: the tool's own `cwd` for a new tab, unknown for a tab used again.
# The input's top-level cwd and CLAUDE_PROJECT_DIR say nothing about it. A
# plain substring test comes first, so a Bash or PowerShell call starts no
# program here; a read that fails counts as the terminal tool.
TERMINAL_TOOL=""
if [[ "${INPUT,,}" == *"$TERMINAL_TOOL_NAME"* ]]; then
  read_tool_names
  [[ -n "$TOOL_NAMES_FAILED" ]] && TERMINAL_TOOL=1
  for name in "${TOOL_NAMES[@]}"; do
    [[ "$name" == "$TERMINAL_TOOL_NAME" ]] && TERMINAL_TOOL=1
  done
fi
# True when the input names a tool and none it names is a shell tool: Bash,
# PowerShell or the terminal tool.
names_only_other_tools() {
  local name
  read_tool_names
  [[ -z "$TOOL_NAMES_FAILED" && ${#TOOL_NAMES[@]} -gt 0 ]] || return 1
  for name in "${TOOL_NAMES[@]}"; do
    case "$name" in bash|powershell|"$TERMINAL_TOOL_NAME") return 1 ;; esac
  done
  return 0
}
# No command in a non-empty input ends with exit 0 only for a tool that is not
# a shell tool. An empty input ends with exit 0 too. Anything else is blocked.
if [[ -z "$RAW" ]]; then
  [[ -z "$INPUT" ]] && exit 0
  names_only_other_tools && exit 0
  block "no command could be read from the input of a shell tool, or the input names no tool"
fi

# A command that holds one of the Unicode spaces PowerShell reads as a word
# separator, as raw UTF-8, is blocked, for both shell tools and whatever else
# the command says. `[[:space:]]` matches ASCII spaces only, so the hook cannot
# judge a command whose words such a character may split; nothing is replaced,
# so a command without one is judged as it is. The list was made with
# PowerShell's own parser (Windows PowerShell 5.1.26100 on the machine of the
# builder): each character from U+0080 to U+FFFF, without surrogates, was put
# between `git` and `push`, and the character was kept when the parser read two
# command words. It kept 19: U+0085 U+00A0 U+1680 U+2000 to U+200A U+2028
# U+2029 U+202F U+205F U+3000. A command with no byte above 127 starts no loop.
UNICODE_SPACES=($'\xc2\x85' $'\xc2\xa0' $'\xe1\x9a\x80'
  $'\xe2\x80\x80' $'\xe2\x80\x81' $'\xe2\x80\x82' $'\xe2\x80\x83' $'\xe2\x80\x84'
  $'\xe2\x80\x85' $'\xe2\x80\x86' $'\xe2\x80\x87' $'\xe2\x80\x88' $'\xe2\x80\x89'
  $'\xe2\x80\x8a' $'\xe2\x80\xa8' $'\xe2\x80\xa9' $'\xe2\x80\xaf' $'\xe2\x81\x9f'
  $'\xe3\x80\x80')
UNICODE_SPACE_NAMES=(U+0085 U+00A0 U+1680 U+2000 U+2001 U+2002 U+2003 U+2004
  U+2005 U+2006 U+2007 U+2008 U+2009 U+200A U+2028 U+2029 U+202F U+205F U+3000)
if has_high_byte "$RAW"; then
  for ((k = 0; k < ${#UNICODE_SPACES[@]}; k++)); do
    if [[ "$RAW" == *"${UNICODE_SPACES[k]}"* ]]; then
      COMMAND=$RAW
      block "the command holds the Unicode space ${UNICODE_SPACE_NAMES[k]}, which the hook does not read as a space. Write a plain space, or put the text in a file (git commit -F)"
    fi
  done
fi

# JSON-unescape what matters for matching, into UNESCAPED. \x01 stands in
# for a literal backslash while the other escapes are handled. A backslash
# right before a newline is a line continuation and becomes $2 (a space, or
# nothing for the joined text below); a backtick there becomes a space. Any
# other newline separates commands, like `;`.
unescape() {
  local s=$1 rest part
  s=${s//"$BS$BS"/$'\x01'}
  # One pass over the \x01s, as sed's `s/\x01\(\\r\)\{0,1\}\\n/../g` made
  # it: two passes in a row would also match a \x01 that the first pass
  # put next to a \n by deleting what stood between them.
  if [[ "$s" == *$'\x01'* ]]; then
    rest=${s#*$'\x01'}
    s=${s%%$'\x01'*}
    while :; do
      part=${rest%%$'\x01'*}
      case "$part" in
        "${BS}r${BS}n"*) s+=$2${part#"${BS}r${BS}n"} ;;
        "${BS}n"*) s+=$2${part#"${BS}n"} ;;
        *) s+=$'\x01'$part ;;
      esac
      [[ "$rest" == *$'\x01'* ]] || break
      rest=${rest#*$'\x01'}
    done
  fi
  s=${s//'`'"${BS}r${BS}n"/' '}
  s=${s//'`'"${BS}n"/' '}
  s=${s//"$BS"[nr]/';'}
  s=${s//"${BS}t"/' '}
  s=${s//"$BS\""/'"'}
  s=${s//"$BS/"/'/'}
  s=${s//$'\x01'/"$BS"}
  UNESCAPED=$s
}
# The same, for a long input, with the sed lines of before #289.
unescape_long() {
  UNESCAPED=$(printf '%s' "$1" | sed -e 's/\\\\/\x01/g' \
    -e "s/\x01\(\\\\r\)\{0,1\}\\\\n/$2/g" -e 's/`\(\\r\)\{0,1\}\\n/ /g' \
    -e 's/\\[nr]/;/g' -e 's/\\t/ /g' -e 's/\\"/"/g' -e 's/\\\//\//g' \
    -e 's/\x01/\\/g')
}
if is_long "$INPUT"; then unescape_long "$RAW" ' '; else unescape "$RAW" ' '; fi
COMMAND=$UNESCAPED
[[ -z "$COMMAND" ]] && { COMMAND=$RAW; block "the command is empty once its escapes are read"; }

# The top-level `cwd` of the hook input: the folder the tool call starts in.
# In a worktree session it is the worktree, while CLAUDE_PROJECT_DIR stays the
# main checkout. Only a string-valued key named cwd directly inside the
# outermost object counts: a cwd key nested in tool_input, or the text "cwd"
# inside the command (which arrives escaped), is skipped. Empty when the field
# is missing. The awk run below finds it (cwd_of); the JSON escapes \\ and \/
# are decoded here, \x01 standing in for a literal backslash while \/ is
# handled.
HOOK_CWD=""

# Rule B (an allowlist, fail-closed): the hook input's cwd is used for the
# implicit-push branch lookup only when the WHOLE command is exactly a plain
# push: `git push`, then optionally `-u` or `--set-upstream`, then optionally
# one bare remote name (letters, digits, `.`, `_`, `-`, not starting with `-`
# or a dot). One segment, so no `;`, `&&`, `||`, `|`, `&` or newline (a
# newline is already `;` here); no wrapper, subshell, substitution, backtick,
# variable, `$` or env prefix; no global git option, no other push flag and no
# refspec. Anything else, even a command close to a plain push, uses the
# lookup as before: the command's own -C, then CLAUDE_PROJECT_DIR, then $PWD.
# The same for the Bash and the PowerShell tool. The pattern is PLAIN_PUSH.
USE_HOOK_CWD=""
[[ "$COMMAND" =~ $PLAIN_PUSH ]] && USE_HOOK_CWD=1

# Set while a reading that tries an unreadable word as `git` is judged
# (VIEW_NOTE, used by block above).
VIEW_NOTE=""

# Set when an earlier segment of the same command switches to main/master.
SWITCHED_TO_MAIN=""

# Text up to a `#` that starts a word (a shell comment), for exemptions and
# for counting what a push names. Blocking patterns never use this.
uncommented() { echo "$1" | sed -E 's/(^|[[:space:]])#.*$//'; }

# True when the text holds a `#` inside quotes or right after a backslash
# or a backtick.
quoted_hash() {
  local s="$1" q="" i c
  [[ "$s" == *'#'* ]] || return 1
  for ((i = 0; i < ${#s}; i++)); do
    c="${s:i:1}"
    if [[ -n "$q" ]]; then
      [[ "$c" == '#' ]] && return 0
      [[ "$c" == "$q" ]] && q=""
      continue
    fi
    case "$c" in
      '\'|'`') [[ "${s:i+1:1}" == '#' ]] && return 0; ((i++)) ;;
      '"'|"'") q="$c" ;;
    esac
  done
  return 1
}

GH_CAP=10
# "<dir>|<branch>" lines already passed, so each reading of a segment does
# not ask gh again.
GH_PASSED=$'\n'

# A force branch delete passes only when every branch it names has a merged
# PR whose head commit is the branch's local tip. $1 = flattened segment,
# $2 = the segment before quotes and `$` were flattened, $3 = the -C path.
check_force_branch_delete() {
  local flat="$1" pre="$2" cdir="$3"
  local rest="${flat#*git branch}"

  # Delete and force, read from the whole text (a comment can only add to it).
  local all del="" frc="" t body
  read -ra all <<< "$rest"
  for t in "${all[@]}"; do
    case "$t" in
      --*)
        body="${t#--}"; body="${body%%=*}"
        [[ -n "$body" && "delete" == "$body"* ]] && del=1
        [[ -n "$body" && "force" == "$body"* ]] && frc=1 ;;
      -*)
        [[ "$t" == *[dD]* ]] && del=1
        [[ "$t" == *[fD]* ]] && frc=1 ;;
    esac
  done
  [[ -n "$del" && -n "$frc" ]] || return 0

  # The terminal tool's folder is not known (TERMINAL_TOOL, above): the merged-
  # PR check would ask in the wrong folder, so the command must name it.
  if [[ -n "$TERMINAL_TOOL" && -z "$cdir" ]]; then
    block "force branch delete from the terminal tool, whose folder the hook cannot know, so the merged-PR check could ask in the wrong folder — give the folder with -C, as a full path written out (no variable, tilde, substitution or glob)"
  fi

  if [[ "$pre" == *'$'* || "$pre" == *'`'* ]]; then
    block "force branch delete with \$ or a backtick — name each branch literally"
  fi
  # A `#` inside quotes or after an escape is not a comment, so the names
  # after it are real: block rather than guess which ones git deletes.
  if quoted_hash "$pre"; then
    block "force branch delete with a quoted or escaped # — name each branch literally"
  fi

  # The branches it names: words that are not flags, comment excluded.
  local names=() n
  read -ra all <<< "$(uncommented "$rest")"
  for n in "${all[@]}"; do
    [[ "$n" == -* ]] && continue
    case "$n" in
      *'*'*|*'?'*|*'['*|*']'*) block "force branch delete of a pattern '$n' — name each branch literally" ;;
    esac
    names+=("$n")
  done
  [[ ${#names[@]} -eq 0 ]] && block "force branch delete names no branch"

  case "$cdir" in
    [/\\][/\\]*|[/\\]\?\?[/\\]*) block "force branch delete with -C pointing at a network path" ;;
  esac
  local dir="${cdir:-${CLAUDE_PROJECT_DIR:-$PWD}}"

  local out oids tip
  for n in "${names[@]}"; do
    [[ "$GH_PASSED" == *$'\n'"$dir|$n"$'\n'* ]] && continue
    out=$(cd "$dir" 2>/dev/null && timeout "$GH_CAP" gh pr list --head "$n" --state merged --json headRefOid 2>/dev/null) \
      || block "cannot check '$n' against a merged PR: gh is missing, failed or took longer than ${GH_CAP}s"
    oids=$(printf '%s' "$out" \
      | grep -oE '"headRefOid"[[:space:]]*:[[:space:]]*"[0-9a-fA-F]+"' \
      | sed -E 's/.*"([0-9a-fA-F]+)"$/\1/')
    [[ -z "$oids" ]] && block "no merged PR for '$n'"
    tip=$(git -C "$dir" rev-parse --verify -q "refs/heads/$n" 2>/dev/null || echo "")
    [[ -z "$tip" ]] && block "no local branch '$n' to check against its merged PR"
    if ! printf '%s\n' "$oids" | grep -qxF "$tip"; then
      block "'$n' has commits after its merged PR (local tip ${tip:0:7} is not the head of any merged PR)"
    fi
    GH_PASSED+="$dir|$n"$'\n'
  done
  return 0
}

check_segment() {
  # Not a git invocation at all? Nothing to do. $2 is this reading's index;
  # whether it names git (RE_GIT) was asked once for every reading (GIT_HIT,
  # below).
  [[ -n "${GIT_HIT[$2]-}" ]] || return 0

  # The first -C path (used to find the checked-out branch), and `pre`:
  # `git <subcommand> ...` with global options and redirections (`>file`,
  # `2>>file`, `<file`) removed. Both were made for every reading at once
  # (CDIRS and PRES, below); $2 is this reading's index. Then `flat`:
  # backslashes dropped, every shell delimiter turned into a space and
  # whitespace collapsed.
  local cdir=${CDIRS[$2]-} pre=${PRES[$2]-} flat
  flat=${pre//"$BS"/}
  flat=${flat//$FLAT_TO_SPACE/' '}
  squeeze "$flat"; flat=$SQUEEZED

  # --- Blanket-blocked destructive commands ---
  if matches "$flat" RE_RESET; then
    block "matches blanket-blocked pattern 'git reset --hard'"
  fi
  if matches "$flat" RE_CLEAN; then
    block "matches blanket-blocked pattern 'git clean -f'"
  fi
  if matches "$flat" RE_BRANCH; then
    check_force_branch_delete "$flat" "$pre" "$cdir"
  fi
  if matches "$flat" RE_CHECKOUT_DOT; then
    block "matches blanket-blocked pattern 'git checkout .'"
  fi
  if matches "$flat" RE_RESTORE_DOT; then
    # `git restore --staged .` only unstages; the working tree is untouched.
    local args
    args=$(uncommented "$flat")
    if ! matches "$args" RE_STAGED || matches "$args" RE_WORKTREE; then
      block "matches blanket-blocked pattern 'git restore .'"
    fi
  fi

  # --- Remember a switch to main/master for a later bare push ---
  # The text here has its quotes and backslashes deleted, not turned into
  # spaces, so a split name (`ma''in`) reads as `main`. `sw_all` keeps a
  # comment: text after a `#` can set the switch.
  local sw_all
  sw_all=${pre//$SW_DELETE/}
  sw_all=${sw_all//$SW_TO_SPACE/' '}
  squeeze "$sw_all"; sw_all=$SQUEEZED
  if matches "$sw_all" RE_SWITCH; then
    local set_switch t set_hit=""
    set_switch=$(echo "$sw_all" | sed -nE 's/.*git ((checkout|switch).*)/\1/p' | sed -E 's/[[:space:]]+$//') \
      || block "a helper program failed (sed, for a switch), so the command cannot be judged"
    # Setting reads the text both ways, quotes deleted (`ma''in`) and quotes
    # spaced (`"$x"main`, where deleting the quotes first would fuse `$x` and
    # `main`): either one matching sets the switch, which fails closed.
    # A new branch named main or master: `-c main`, `-B main`, `-bmain`, a
    # cluster such as `-fb main` or `-fbmain`, `--create=main`, any option
    # spelled short with `=` (`--cre=main`, `--force-c=main`, `--orph=main`),
    # any other option in between: a later push is on main. Set the switch.
    for t in "$sw_all" "$flat"; do
      if matches "$t" RE_SET_SWITCH; then
        set_hit=1
      fi
    done
    # Nothing here clears the switch: once an earlier segment of the command
    # switches to main, a later bare push is held, whatever comes between,
    # because the hook cannot see whether a create succeeded (owner's ruling
    # on #135). A push that names its target is unaffected.
    if [[ -n "$set_hit" ]]; then
      SWITCHED_TO_MAIN="$set_switch"
    else
      for t in "$sw_all" "$flat"; do
        if matches "$t" RE_TO_MAIN; then
          SWITCHED_TO_MAIN="$set_switch"
        fi
      done
    fi
  fi

  # --- Branch-aware push guard ---
  if matches "$flat" RE_PUSH; then
    local rest="${flat#*git push}"   # text after the FIRST `git push`

    # An explicit main/master target: `main`, `HEAD:main`, `:main`,
    # `+main`, `refs/heads/main`.
    if matches "$rest" RE_PUSH_MAIN; then
      block "pushes directly to main/master — push a feature branch and open a PR instead"
    fi

    # No explicit main/master. What does the push name? Drop flags; the
    # first word left is the remote, the rest are refspecs. No refspec, or
    # only HEAD / @ (which mean "whatever is checked out"), is an implicit
    # push of the current branch.
    local refs
    refs=$(uncommented "$rest" | tr ' ' '\n' | grep -vE '^(-|$)' | tail -n +2 \
      | grep -vE '^\+?(HEAD|@)$' || true)
    if [[ -z "$refs" ]]; then
      # From the terminal tool the folder is not known, so which branch is
      # checked out cannot be read: whatever it is, the branch must be named
      # (or the folder given with -C, which is judged as below).
      if [[ -n "$TERMINAL_TOOL" && -z "$cdir" ]]; then
        block "a push that names no branch, from the terminal tool, whose folder the hook cannot know — name the branch, as in 'git push -u origin <branch>', or give the folder with -C as a full path written out"
      fi
      if [[ -n "$SWITCHED_TO_MAIN" ]]; then
        block "an earlier 'git $SWITCHED_TO_MAIN' in this command puts this push on main/master — push a feature branch and open a PR instead"
      fi
      # Never open a network path named by the command just to look up a
      # branch (on Windows that can send credentials to the named host).
      case "$cdir" in
        [/\\][/\\]*|[/\\]\?\?[/\\]*) block "push with -C pointing at a network path and no branch named — name the branch explicitly" ;;
      esac
      # The hook input's cwd, when it is used (see USE_HOOK_CWD), gets the
      # same rule as a -C path: a network path is never handed to git.
      local cwd_dir=""
      [[ -z "$cdir" && -n "$USE_HOOK_CWD" ]] && cwd_dir="$HOOK_CWD"
      case "$cwd_dir" in
        [/\\][/\\]*|[/\\]\?\?[/\\]*) block "push from a folder on a network path and no branch named — name the branch explicitly" ;;
      esac
      # Where the branch is read, in order: the command's own -C path; the
      # hook input's `cwd`, only under rule B (the whole command is exactly a
      # plain push), which then replaces the CLAUDE_PROJECT_DIR lookup; then
      # CLAUDE_PROJECT_DIR (or $PWD). A `cwd` that gives no branch falls
      # through to the next one.
      local branch="" dir
      for dir in "$cdir" "$cwd_dir" "${CLAUDE_PROJECT_DIR:-$PWD}"; do
        [[ -z "$dir" ]] && continue
        branch=$(git -C "$dir" rev-parse --abbrev-ref HEAD 2>/dev/null || echo "")
        [[ -n "$branch" ]] && break
        [[ -n "$cdir" ]] && break   # a -C path is final, as before
      done
      if [[ "$branch" == "main" || "$branch" == "master" ]]; then
        local why=""
        # Say why the hook input's cwd was not read, so a feature worktree is
        # not told its own branch is main.
        if [[ -z "$cdir" && -n "$HOOK_CWD" && -z "$USE_HOOK_CWD" ]]; then
          why=" (read from CLAUDE_PROJECT_DIR or the hook's folder, not the hook input's cwd, because the command is not exactly a plain push)"
        fi
        block "current checked-out branch is '$branch'${why} and the command names no other target — push a feature branch and open a PR instead"
      fi
    fi
  fi

  return 0
}

# The readings of each segment (#168), one per line as `<note>\x1f<text>`:
# the segment as it is, then for Bash and for PowerShell up to 3 passes of
# shell reading (quotes removed and joined, escapes resolved, a git-named
# word turned into `git`, the word after `git` lowercased, a word holding
# spaces quoted again so -C paths survive), each pass reading the quoted
# text of the one before. A word the hook cannot read (it holds `$` or an
# unquoted `*`, `?`, `[`) that comes right before a guarded verb or a dash
# word gives one more reading with that word as `git`, and <note> names it.
# Readings equal up to whitespace are printed once, and a reading with no
# `git` word (which the gate in check_segment would pass over) is not printed.
VIEWS_AWK='
BEGIN { SQ = "\047"; DQ = "\042"; BS = "\\"; BT = "`"; US = "\037"; ODD = "\004"
        VERBS = " push reset clean checkout restore branch switch "
        VALOPT = " -C -c --git-dir --work-tree --namespace --exec-path --super-prefix --config-env --attr-source --shallow-file "
        LDQ1 = "\342\200\234"; LDQ2 = "\342\200\235"; LDQ3 = "\342\200\236"
        LSQ1 = "\342\200\230"; LSQ2 = "\342\200\231"; LSQ3 = "\342\200\232"; LSQ4 = "\342\200\233" }
function flush() { if (cur != "") { n++; W[n] = cur; F[n] = flag } cur = ""; flag = 0 }
function addq(ch) { cur = cur (ch == "#" ? BS "#" : ch) }
function group(s, i, op, cl, mode,    j, e, depth, q) {
  q = ""; depth = 0
  for (j = (op == cl) ? i + 1 : i; j <= L; j++) {
    e = substr(s, j, 1)
    if (q != "") {
      if (e == q) q = ""
      else if (q == DQ && ((mode == "bash" && e == BS) || (mode == "ps" && e == BT))) j++
      continue
    }
    if (mode == "bash" && e == BS) { j++; continue }
    if (mode == "ps" && e == BT) { j++; continue }
    if (op == cl && e == cl) return j
    if (e == SQ || e == DQ) { q = e; continue }
    if (op != cl) {
      if (e == op) depth++
      else if (e == cl) { depth--; if (depth == 0) return j }
    }
  }
  return L + 1
}
function dollar(s, i, mode,    d, j, e) {
  flag = 1; d = substr(s, i + 1, 1)
  if (d == "(") {
    j = group(s, i + 1, "(", ")", mode)
    cur = cur "$" substr(s, i + 1, j - i)
    return j + 1
  }
  cur = cur "$"
  if (d == "{") {
    j = i + 1
    while (j <= L) { e = substr(s, j, 1); cur = cur e; j++; if (e == "}") break }
    return j
  }
  if (d == SQ && mode == "bash") {
    cur = cur SQ; j = i + 2
    while (j <= L) { e = substr(s, j, 1)
      if (e == BS) { cur = cur e substr(s, j + 1, 1); j += 2; continue }
      cur = cur e; j++; if (e == SQ) break }
    return j
  }
  return i + 1
}
function lex(s, mode,    i, c, d, q, j, e, k, inner, suf, pre, np, a, A) {
  if (mode == "ps") {
    gsub(LDQ1, DQ, s); gsub(LDQ2, DQ, s); gsub(LDQ3, DQ, s)
    gsub(LSQ1, SQ, s); gsub(LSQ2, SQ, s); gsub(LSQ3, SQ, s); gsub(LSQ4, SQ, s)
    gsub(/\\u201[cdeCDE]/, DQ, s); gsub(/\\u201[89abAB]/, SQ, s)
  }
  n = 0; cur = ""; flag = 0; q = ""; L = length(s); i = 1
  while (i <= L) {
    c = substr(s, i, 1)
    if (q == SQ) {
      if (c == SQ) {
        if (mode == "ps" && substr(s, i + 1, 1) == SQ) { cur = cur SQ; i += 2; continue }
        q = ""; i++; continue
      }
      addq(c); i++; continue
    }
    if (q == DQ) {
      if (c == DQ) {
        if (mode == "ps" && substr(s, i + 1, 1) == DQ) { cur = cur DQ; i += 2; continue }
        q = ""; i++; continue
      }
      if (mode == "bash" && c == BS) {
        d = substr(s, i + 1, 1)
        if (d == "$" || d == BT || d == DQ || d == BS) { addq(d); i += 2; continue }
        cur = cur c; i++; continue
      }
      if (mode == "ps" && c == BT) { addq(substr(s, i + 1, 1)); i += 2; continue }
      if (c == "$") { i = dollar(s, i, mode); continue }
      if (mode == "bash" && c == BT) flag = 1
      addq(c); i++; continue
    }
    if (mode == "bash" && c == BT) {
      j = group(s, i, BT, BT, mode)
      cur = cur substr(s, i + 1, j - i - 1); flag = 1; i = j + 1; continue
    }
    if (mode == "ps" && c == "(") {
      j = group(s, i, "(", ")", mode)
      cur = cur substr(s, i + 1, j - i - 1); flag = 1; i = j + 1; continue
    }
    if (mode == "bash" && c == "{") {
      for (j = i + 1; j <= L; j++) {
        e = substr(s, j, 1)
        if (e == "}") break
        if (index(" \t{;&|()<>`$" SQ DQ BS, e)) { j = 0; break }
      }
      if (j && j <= L) {
        inner = substr(s, i + 1, j - i - 1)
        if (index(inner, "..")) { cur = cur substr(s, i, j - i + 1); flag = 1; i = j + 1; continue }
        if (index(inner, ",")) {
          for (k = j + 1; k <= L && !index(" \t;&|()<>{}`$" SQ DQ BS, substr(s, k, 1)); k++) ;
          suf = substr(s, j + 1, k - j - 1); pre = cur; cur = ""
          np = split(inner, A, ",")
          for (a = 1; a <= np; a++) { cur = pre A[a] suf; flag = 1; flush() }
          i = k; continue
        }
      }
    }
    if (c == "<" || c == ">") {
      if (cur !~ /^[0-9]+$/) flush()
      for (j = i; j <= L && index("<>", substr(s, j, 1)); j++) ;
      cur = cur substr(s, i, j - i); flush(); i = j; continue
    }
    if (index(" \t(){}", c)) { flush(); i++; continue }
    if (c == SQ || c == DQ) { q = c; i++; continue }
    if ((mode == "bash" && c == BS) || (mode == "ps" && c == BT)) { addq(substr(s, i + 1, 1)); i += 2; continue }
    if (c == "$") { i = dollar(s, i, mode); continue }
    if (index("*?[", c)) flag = 1
    cur = cur c; i++
  }
  flush()
  return n
}
function norm(w,    k, c, b) {
  for (k = length(w); k > 0; k--) { c = substr(w, k, 1); if (c == "/" || c == BS) break }
  b = tolower(substr(w, k + 1))
  if (b ~ /\.(exe|cmd|bat|com)$/) b = substr(b, 1, length(b) - 4)
  if (b == "git") return "git"
  if (b ~ /^git-(push|reset|clean|checkout|restore|branch|switch)$/) return "git " substr(b, 5)
  return w
}
function render(cnt, r, quote, x,    k, w, o, out, sawgit, ag, skip) {
  out = ""; sawgit = 0; ag = 0; skip = 0
  for (k = 1; k <= cnt; k++) {
    w = (k == r) ? "git" : W[k]
    o = norm(w)
    if (o != w && sawgit && k != x) o = w
    if (o == "git" || o ~ /^git /) { sawgit = 1; ag = (o == "git") }
    else if (ag) {
      if (skip) skip = 0
      else if (substr(w, 1, 1) == "-") { if (index(VALOPT, " " w " ")) skip = 1 }
      else { if (o == w && !index(w, " ") && !index(w, "\t")) o = tolower(w); ag = 0 }
    }
    if (quote && o == w && (index(w, " ") || index(w, "\t"))) {
      if (!index(w, DQ)) o = DQ w DQ; else if (!index(w, SQ)) o = SQ w SQ
    }
    out = out (out == "" ? "" : " ") o
  }
  return out
}
# The subcommand of the git named at word k: the first word after it that is
# not an option, an option in VALOPT also taking the word after it.
function subcmd(cnt, k,    j, w) {
  for (j = k + 1; j <= cnt; j++) {
    w = W[j]
    if (substr(w, 1, 1) != "-") return tolower(w)
    if (index(VALOPT, " " w " ")) j++
  }
  return ""
}
function collapse(t) { gsub(/[ \t]+/, " ", t); sub(/^ /, "", t); sub(/ $/, "", t); return t }
function emit(note, text,    key) {
  key = collapse(text)
  if (key == "" || key in seen) return
  if (text !~ /(^|[^A-Za-z0-9_.-])git(\.exe)?([ \t]|$)/) return
  seen[key] = 1
  print note US text
}
function readings(seg, v0, plain,    m, mode, s, pass, cnt, k, nx, r, t) {
  if (seg ~ /^[ \t]*$/) return
  split("", seen)
  seen[collapse(seg)] = 1
  if (v0) print US seg
  for (m = 1; m <= 2; m++) {
    mode = (m == 1) ? "bash" : "ps"
    s = seg
    for (pass = 1; pass <= 3; pass++) {
      cnt = lex(s, mode)
      emit("", render(cnt, 0, 1, 0))
      for (k = 1; k < cnt; k++) {
        nx = tolower(W[k + 1])
        if (F[k] && (index(VERBS, " " nx " ") || substr(nx, 1, 1) == "-")) emit(W[k], render(cnt, k, 1, 0))
        if (norm(W[k]) != W[k] && index(VERBS, " " subcmd(cnt, k) " ")) emit("", render(cnt, 0, 1, k))
      }
      r = render(cnt, 0, 0, 0)
      if (r == s) break
      s = r
    }
  }
  # plain: read as the hook before #295 read it, with no odd-syntax readings
  if (plain) return
  odd(seg, 0); odd(seg, 1)
  # a quoted text that an outer command reads again as a command, with its
  # own quotes
  t = unquote(seg, 0)
  if (index(t, SQ) || index(t, DQ)) odd(t, 1)
}
# Odd syntax next to a guarded verb (#295): a backtick, a bracket of any kind,
# a dollar sign or a redirection, which the readings above may not resolve.
# Its readings carry the note ODD. With mask set, a quoted text with spaces is
# one word. Three readings are added:
#  1. a guarded verb whose word before it, options and their values skipped,
#     is a mark or follows one, is read as git. A redirection with its target
#     is one mark, but no word: the word before the verb is found past it, and
#     a literal git found past one also counts, so prose that holds a
#     placeholder in angle brackets is not read as git;
#     A verb right after an opening bracket or backtick is a command name, a
#     plain word right after a plain opening bracket is a command of its own,
#     a curly bracket that stands alone where a command starts is a block,
#     as a round one is,
#     the search stops at a command separator, and the value of a global
#     option that holds a variable and no bracket stays one word;
#  2. the arguments of that verb are split at the marks. They end at a
#     separator outside brackets, and at the bracket that closes the plain
#     bracket the verb stands in; inside a substitution they go on;
#  3. after a literal git, a word at the verb place that holds a mark is tried
#     as each guarded verb.
# The quotes and escapes of a segment taken away as the shell does, in one
# scan. An escaped sign, and an empty quoted word, become a plain `_`; a
# quoted `#` is no comment. With mask set, the blanks and signs of quoted
# text are plain too, so a quoted text is one word.
function unquote(s, mask,    i, c, d, q, w, out, L2, nx) {
  out = ""; L2 = length(s); i = 1
  while (i <= L2) {
    c = substr(s, i, 1)
    if (c == BS) {
      d = substr(s, i + 1, 1); i += 2
      out = out ((d == "" || index(" \t;&|()<>{}[]$`,#" SQ DQ BS, d)) ? "_" : d)
      continue
    }
    if (c != SQ && c != DQ) { out = out c; i++; continue }
    q = c; w = ""; i++
    while (i <= L2 && (c = substr(s, i, 1)) != q) {
      if (q == DQ && c == BS && index("$`" DQ BS, substr(s, i + 1, 1))) { w = w "_"; i += 2; continue }
      if (c == "#") w = w BS "#"
      else if (mask && index(" \t;&|()<>{}[]$`,", c)) w = w "_"
      else w = w c
      i++
    }
    i++; nx = substr(s, i, 1)
    if (w == "" && (out == "" || out ~ /[ \t]$/) && (nx == "" || index(" \t;&|)", nx))) w = "_"
    out = out w
  }
  return out
}
# The value of an option that takes one is one word when it holds a variable
# and no bracket, so a -C folder in a variable is kept: the option becomes
# -C and the value _. A -C with a written-out folder stays as it is. Only an
# option right after git, or after another option or its value, is an option
# of git.
function optvals(s,    t, w, pre, n, P) {
  t = ""
  while (match(s, /[ \t](-C|-c|--git-dir|--work-tree|--namespace)[ \t]+(\$\{[A-Za-z_][A-Za-z0-9_]*\}|[^ \t`(){}<>\[\]])+/)) {
    w = substr(s, RSTART, RLENGTH); pre = t substr(s, 1, RSTART - 1); s = substr(s, RSTART + RLENGTH)
    n = split(pre, P, /[ \t]+/)
    while (n > 0 && P[n] == "") n--
    if (!(n && (norm(P[n]) == "git" || P[n] ~ /^-/ || (n > 1 && P[n - 1] ~ /^-/)))) { t = pre w; continue }
    if (!(w ~ /^[ \t]-C[ \t]/ && !index(w, "$"))) w = " -C _"
    t = pre w
  }
  return t s
}
function odd(seg, mask,    raw, o, c, s, cnt, k, j, w, v, rest, r, had, red, far, m, t, Q, pp, qq, dd, ok, cd, dl, P, bq, j0) {
  if (seg !~ /[`(){}<>$\[\]]/) return
  s = unquote(seg, mask)
  gsub(/<<+/, "<", s)
  raw = s
  s = optvals(s)
  # full stops that touch a closing bracket or backtick and end the word
  # become \003, so they are told from a full stop that is a word of its own
  t = ""
  while (match(s, /[)`]\.+/)) {
    r = substr(s, RSTART + RLENGTH, 1)
    t = t substr(s, 1, RSTART) ((r == "" || r == " " || r == "\t") ? "\003" : substr(s, RSTART + 1, RLENGTH - 1))
    s = substr(s, RSTART + RLENGTH)
  }
  s = t s
  # marks: \010 opens a substitution, \005 a plain bracket, \006 closes
  # either, \007 is a command separator, \002 a redirection, \001 the rest
  cnt = split(s, Q, "`"); s = Q[1]
  for (r = 2; r <= cnt; r++) s = s (r % 2 ? " \006 " : " \010 ") Q[r]
  gsub(/\$\(/, " \010 ", s); gsub(/\(/, " \005 ", s); gsub(/\)/, " \006 ", s)
  gsub(/[;&|]+/, " \007 ", s)
  # a curly bracket that stands alone (\013, \014 for now) may open or close
  # a block; one that touches a word or follows a dollar sign stays odd
  s = " " s " "
  while (match(s, /[ \t]\{[ \t]/)) s = substr(s, 1, RSTART) "\013" substr(s, RSTART + 2)
  while (match(s, /[ \t]\}[ \t]/)) s = substr(s, 1, RSTART) "\014" substr(s, RSTART + 2)
  # a redirection takes no mark as its target, so a substitution there keeps
  # its opening mark
  gsub(/[0-9]*[<>]&?[ \t]*[^ \t<>\001-\016]+/, " \002 ", s)
  # \016 is a dollar sign: a mark, and kept on the word after it in the
  # arguments, so a name built at run time is never read as a plain one
  gsub(/\$/, " \016 ", s)
  gsub(/[{}<>\[\]]/, " \001 ", s)
  gsub(/,/, " ", s)
  cnt = split(s, X, /[ \t]+/)
  # A block only where a command starts: an opening one at the start, after
  # a separator, after an opening bracket, or after the round bracket that
  # closes a plain one (a condition); a closing one after a separator. In any
  # other place it is a word of a command, and odd syntax.
  for (k = 1; k <= cnt; k++) {
    if (X[k] != "\013" && X[k] != "\014") continue
    for (pp = k - 1; pp >= 1 && X[pp] == ""; pp--) ;
    qq = (pp < 1) ? "" : X[pp]
    if (X[k] == "\014") { X[k] = (qq == "\007") ? "\006" : "\001"; continue }
    ok = (pp < 1 || qq == "\007" || qq == "\005" || qq == "\010")
    if (qq == "\006") {
      dd = 0
      for (m = pp; m >= 1; m--) {
        if (X[m] == "\006") dd++
        else if (X[m] == "\005" || X[m] == "\010") { if (--dd == 0) break }
      }
      ok = (m >= 1 && X[m] == "\005")
    }
    X[k] = ok ? "\005" : "\001"
  }
  for (k = 1; k <= cnt; k++) {
    v = tolower(X[k])
    if (!index(VERBS, " " v " ") || v == "") continue
    had = 0; red = 0; far = 0; cd = ""
    for (j = k - 1; j >= 1; j--) {
      w = X[j]
      if (w == "") continue
      if (w == "\002") { red = 1; continue }
      # a verb right after an opening bracket or backtick is a command name
      if ((w == "\005" || w == "\010") && !far) break
      if (w == "\007") break
      if (w == "\001" || w == "\005" || w == "\006" || w == "\010" || w == "\016") { had = 1; break }
      # full stops that touch the end of a substitution of plain words: that
      # word ends in a full stop, so it is no git and no verb; it is passed
      # over as an option is. Plain means no mark and no comment sign inside.
      # The readings above parse such a substitution as the shell does, and
      # try it as git right before a guarded verb or a dash word.
      if (w == "\003" && !red && j > 2 && X[j - 1] == "\006") {
        for (m = j - 2; m >= 1 && X[m] !~ /^[\001\002\005\006\007\010\016]$/; m--)
          if (index(X[m], "#")) break
        if (m >= 1 && X[m] == "\010") { far = 1; j = m; continue }
      }
      far = 1
      if (substr(w, 1, 1) == "-") continue
      if (red && (norm(w) == "git" || w ~ /[*?]/)) { had = 1; break }
      # the folder of a -C is kept, so a push is judged by its branch
      if (j > 1 && index(VALOPT, " " X[j - 1] " ")) { if (X[j - 1] == "-C" && X[j] != "_") cd = " -C " X[j] cd; j--; continue }
      for (r = j - 1; r >= 1 && (X[r] == "" || X[r] == "\002"); r--) ;
      if ((r >= 1 && (X[r] == "\001" || X[r] == "\006" || X[r] == "\010" || X[r] == "\016")) || (red && (norm(w) == "git" || w ~ /[*?]/))) had = 1
      break
    }
    if (!had) continue
    # the arguments end at a separator outside brackets, and at the bracket
    # that closes a plain bracket the verb stands in; the words of a
    # substitution belong to the outer command too
    rest = ""
    c = ""; for (r = 1; r < k; r++) { if (X[r] == "\005") c = "p" c; else if (X[r] == "\010") c = "s" c; else if (X[r] == "\006") c = substr(c, 2) }
    o = 0; dl = ""
    for (r = k + 1; r <= cnt; r++) {
      if (X[r] == "\005" || X[r] == "\010") o++
      else if (X[r] == "\006") { if (o) o--; else if (substr(c, 1, 1) == "p") break; else c = substr(c, 2) }
      else if (X[r] == "\007") { if (!o) break }
      else if (X[r] == "\003") rest = rest " ."
      else if (X[r] == "\016") dl = "$"
      else if (X[r] !~ /^[\001\002]?$/) { rest = rest " " dl X[r]; dl = "" }
    }
    emit(ODD, "git" cd " " v rest)
  }
  # Whole words here, so a value such as -C $dir stays the value of its option.
  s = raw; gsub(/[0-9]*[<>]+&?[ \t]*[^ \t<>]+/, " ", s)
  cnt = split(s, X, /[ \t]+/)
  for (k = 1; k < cnt; k++) {
    if (norm(X[k]) != "git") continue
    for (j = k + 1; j <= cnt; j++) {
      w = X[j]
      if (w == "") continue
      if (substr(w, 1, 1) != "-") break
      if (index(VALOPT, " " w " ") || w ~ /^-[^=]*=/) {
        if (index(VALOPT, " " w " ")) j++
        # a value in brackets or backticks with spaces ends where they end;
        # one that never closes stays one word
        w = X[j]; o = gsub(/[({]/, "&", w); c = gsub(/[)}]/, "&", w); bq = gsub(/`/, "&", w); j0 = j
        while ((o > c || bq % 2) && j < cnt) { j++; w = X[j]; o += gsub(/[({]/, "&", w); c += gsub(/[)}]/, "&", w); bq += gsub(/`/, "&", w) }
        if (o > c || bq % 2) j = j0
      }
    }
    if (j > cnt || X[j] !~ /[`(){}$\[\]]/) continue
    # a plain word that closing brackets end names its own text, which the
    # other readings judge
    if (X[j] ~ /^[A-Za-z0-9_.-]+[)`]+$/) continue
    rest = ""
    for (r = j; r <= cnt; r++) { w = X[r]; gsub(/[`(){}$\[\],]/, " ", w); rest = rest " " w }
    t = split(VERBS, Y, " ")
    for (r = 1; r <= t; r++) emit(ODD, "git " Y[r] rest)
  }
}
# True when a command can start at position i of s: nothing but blanks before
# it, or a separator, an opening bracket or brace, a closing bracket (the end
# of a case pattern), a backtick, or a word that is followed by a command.
function cmdstart(s, i,    j, k, ch, w) {
  j = i - 1
  while (j >= 1 && index(" \t", substr(s, j, 1))) j--
  if (j < 1) return 1
  ch = substr(s, j, 1)
  if (index(";&|({)" BT, ch)) return 1
  k = j
  while (k >= 1 && !index(" \t;&|(){}" BT, substr(s, k, 1))) k--
  w = substr(s, k + 1, j - k)
  return (w == "then" || w == "do" || w == "else" || w == "elif" || w == "if" || w == "while" || w == "until" || w == "!" || w == "time")
}
# Inside brackets or backticks, the closing bracket of a case pattern closes
# nothing, a comment ends at a semicolon (a line end reads as one by now) or,
# while backticks are open, at a backtick that no backslash escapes, and an
# expansion in braces is one
# bracket too. This keeps a separator from cutting the command in the plain
# cases only: some forms still cut it, and the README lists them. A comment
# sign counts only in a substitution, a process substitution, backticks, or a
# bracket that opens where a command starts: in a bracket inside a sentence it
# is text, which also leaves real code in some brackets (an array, a
# PowerShell argument bracket) read as a sentence. The word case opens a case
# pattern only where a command starts, which after a word is only then, do,
# else, elif, if, while, until, time or an exclamation mark.
# This cut is not the only one: each of its slips can lose what the cut of the
# hook before #295 caught, so that cut runs beside it (toplevel_main below,
# word for word), and a piece it gives that this cut did not is read whole,
# without the odd-syntax readings (old_pieces below). Those pieces are read
# before the pieces of this cut, and once more after them: a switch to main
# that only such a piece shows must be known before a later push, and a push
# that only such a piece shows must be judged after an earlier switch. Read
# last alone, the switch came too late for the push. Read first alone, a plain
# switch followed by such a push passed in some spellings.
# On the cut the hook is meant to refuse what the hook before #295 refused, in
# the classes tried, but not in every spelling. Five differences are known, by
# class (the README and ADR-0017 give each): (1) an option of git of its own
# after a later word that reads as git can swallow the word that was refused
# before; (2) a push, then a switch to main, in such a piece is refused where
# that hook passes it on a feature branch, since the old pieces are read first;
# (3) a push that names no branch, then a plain switch to main, is refused on a
# feature branch when an earlier substitution or subshell holds a comment with
# an apostrophe, where that hook passes it; (4) a push piece that stands twice
# in the same words, before and after a switch to main, can be missed the
# second time, since the skip compares the text of a piece, not its place, and
# that hook refuses it; (5) a push that names no branch, then a switch to main,
# is refused on a feature branch when the command also holds an input
# duplication, where that hook passes it. Apart from (3), a plain switch after
# a push that the new cut also gives still passes.
function toplevel(s,    i, c, q, depth, bt, br, cm, p, start, L2, CS, CM, pv) {
  nt = 0; q = ""; depth = 0; bt = 0; br = 0; cm = 0; start = 1; L2 = length(s); split("", CS); split("", CM)
  for (i = 1; i <= L2; i++) {
    c = substr(s, i, 1)
    if (cm) {
      if (c == BS && bt) { i++; continue }
      if (c == ";" || (c == BT && bt)) cm = 0; else continue
    }
    if (q != "") { if (c == q) q = ""; else if (q == DQ && c == BS) i++; continue }
    if (c == BS) { i++; continue }
    if (c == SQ || c == DQ) { q = c; continue }
    if (c == BT) { bt = !bt; continue }
    if (c == "$" && substr(s, i + 1, 1) == "{") { br++; i++; continue }
    if (c == "}" && br) { br--; continue }
    if (depth || bt) {
      p = (i == 1) ? " " : substr(s, i - 1, 1)
      if (index(" \t;&|(", p)) {
        if (c == "#" && (bt || CM[depth])) { cm = 1; continue }
        if (substr(s, i, 4) == "case" && index(" \t", substr(s, i + 4, 1)) && cmdstart(s, i)) CS[depth]++
        else if (substr(s, i, 4) == "esac" && index(" \t;&|)", substr(s, i + 4, 1)) && CS[depth] > 0) CS[depth]--
      }
    }
    if (c == "(") {
      pv = (i == 1) ? "" : substr(s, i - 1, 1)
      depth++; CS[depth] = 0
      CM[depth] = (pv == "$" || pv == "<" || pv == ">" || cmdstart(s, i)) ? 1 : 0
      continue
    }
    if (c == ")") { if (CS[depth] > 0) continue; if (depth > 0) depth--; continue }
    if (depth || bt || br) continue
    if (c == ";" || c == "&" || c == "|") {
      T[++nt] = substr(s, start, i - start)
      if ((c == "&" || c == "|") && substr(s, i + 1, 1) == c) i++
      start = i + 1
    }
  }
  T[++nt] = substr(s, start)
}
# The cut of main, word for word, under a second name: its pieces go to U and
# their number to nu. A slip of the new cut above is meant to show here as a
# command that this cut still splits as the hook before #295 did, so a piece it
# gives that the new cut did not is read whole, with no odd-syntax readings.
function toplevel_main(s,    i, c, q, depth, bt, start, L2) {
  nu = 0; q = ""; depth = 0; bt = 0; start = 1; L2 = length(s)
  for (i = 1; i <= L2; i++) {
    c = substr(s, i, 1)
    if (q != "") { if (c == q) q = ""; else if (q == DQ && c == BS) i++; continue }
    if (c == BS) { i++; continue }
    if (c == SQ || c == DQ) { q = c; continue }
    if (c == BT) { bt = !bt; continue }
    if (c == "(") { depth++; continue }
    if (c == ")") { if (depth > 0) depth--; continue }
    if (depth || bt) continue
    if (c == ";" || c == "&" || c == "|") {
      U[++nu] = substr(s, start, i - start)
      if ((c == "&" || c == "|") && substr(s, i + 1, 1) == c) i++
      start = i + 1
    }
  }
  U[++nu] = substr(s, start)
}
# The pieces of the cut of main that this cut did not give and that hold more
# than one command, each read whole without the odd-syntax readings. Called
# before and after the pieces of the new cut.
function old_pieces(    t, tt) {
  for (t = 1; t <= nu; t++) {
    if (U[t] in GAVE) continue
    tt = U[t]
    gsub(/(&&|\|\||;|\||&)/, "\n", tt)
    if (split(tt, P, "\n") > 1) readings(U[t], 0, 1)
  }
}
# The top-level cwd (above, at HOOK_CWD), from the input with its line ends
# flattened. Empty when there is none.
function cwd_of(s,    n, depth, i, c, j, d, key, k, m) {
  n = length(s); depth = 0; i = 1
  while (i <= n) {
    c = substr(s, i, 1)
    if (c == "{" || c == "[") { depth++; i++ }
    else if (c == "}" || c == "]") { depth--; i++ }
    else if (c == "\"") {
      j = i + 1
      while (j <= n) { d = substr(s, j, 1); if (d == "\\") j += 2; else if (d == "\"") break; else j++ }
      key = substr(s, i + 1, j - i - 1); i = j + 1
      if (depth == 1 && key == "cwd") {
        k = i; while (substr(s, k, 1) == " ") k++
        if (substr(s, k, 1) == ":") {
          k++; while (substr(s, k, 1) == " ") k++
          if (substr(s, k, 1) == "\"") {
            m = k + 1
            while (m <= n) { d = substr(s, m, 1); if (d == "\\") m += 2; else if (d == "\"") break; else m++ }
            return substr(s, k + 1, m - k - 1)
          }
        }
      }
    }
    else i++
  }
  return ""
}
# Line 1 is the hook input: print its cwd. Each later line is a command: a
# line of \036 alone, then its readings.
NR == 1 { print cwd_of($0); next }
{
  print "\036"
  toplevel($0)
  split("", GAVE)
  for (t = 1; t <= nt; t++) GAVE[T[t]] = 1
  toplevel_main($0)
  old_pieces()
  for (t = 1; t <= nt; t++) {
    tt = T[t]
    gsub(/(&&|\|\||;|\||&)/, "\n", tt)
    np = split(tt, P, "\n")
    for (p = 1; p <= np; p++) readings(P[p], 1)
    if (np > 1) readings(T[t], 0)
  }
  old_pieces()
}'

# Split on shell separators (&&, ||, ;, |, &) and check each segment on its
# own. The `&` and `|` of a redirection (`2>&1`, `&>file`, `>|file`) are not
# separators: reduce those to a plain `>` first, so `git push 2>&1 origin
# main` stays one segment. Each reading of a segment is checked in turn.
# The readings are built first: if awk is missing or fails, or prints
# nothing for a command that is not blank, the hook blocks rather than
# check nothing.
# The awk program cuts each command twice (the new cut and the cut of main),
# and splits the pieces of the new cut on every separator, as before (each
# piece judged as it is and by its readings). A piece of the new cut that
# holds more than one command is also read whole. A piece of the cut of main
# that the new cut did not give is read whole too, before the pieces of the
# new cut and once more after them.
#
# One awk run does it all (#289): line 1 is the hook input with its line ends
# flattened, for the cwd; line 2 the command; then, each when it differs, the
# command with every redirection pair reduced, and the same two lines for the
# joined command below.
# A sign after an odd run of backslashes is a plain word in Bash, so its `&`
# or `|` stays a separator: only an unescaped pair is reduced. PowerShell has
# no backslash escape, so REDIRECTED_ALL reduces every pair, and it is read too
# when it differs. REDIRECTED_ALL is the text of main: it reduces the pairs
# that main reduces and not input duplication (`<&`), which only REDIRECTED
# reduces; reducing it there took away refusals of main. So in that second
# text every input duplication keeps its sign.
reduce_pair() {
  local s=$REDIRECTED out='' piece run
  [[ "$1" != '<&' ]] && REDIRECTED_ALL=${REDIRECTED_ALL//"$1"/"$2"}
  while [[ "$s" == *"$1"* ]]; do
    piece=${s%%"$1"*}; s=${s#*"$1"}
    run=${piece##*[!\\]}
    if (( ${#run} % 2 )) || [[ "$piece" == *'`' ]]; then out+=$piece$1; else out+=$piece$2; fi
  done
  REDIRECTED=$out$s
}
redirects() { REDIRECTED=$1 REDIRECTED_ALL=$1; reduce_pair '&>' '>'; reduce_pair '>&' '>'; reduce_pair '>|' '>'; reduce_pair '<&' '<'; }
# Bash removes a backslash-newline and joins the words around it. The command
# reads it as a space; the joined text is read as well.
if is_long "$INPUT"; then unescape_long "$RAW" ''; else unescape "$RAW" ''; fi
COMMAND_JOINED=$UNESCAPED
[[ -z "$COMMAND_JOINED" ]] && block "the command is empty once its line continuations are joined"
AWK_IN=${INPUT//[$'\n\t\r']/ }
redirects "$COMMAND"
AWK_IN+=$'\n'"$REDIRECTED"
[[ "$REDIRECTED_ALL" != "$REDIRECTED" ]] && AWK_IN+=$'\n'"$REDIRECTED_ALL"
if [[ "$COMMAND_JOINED" != "$COMMAND" ]]; then
  redirects "$COMMAND_JOINED"
  AWK_IN+=$'\n'"$REDIRECTED"
  [[ "$REDIRECTED_ALL" != "$REDIRECTED" ]] && AWK_IN+=$'\n'"$REDIRECTED_ALL"
fi
AWK_OUT=$(LC_ALL=C awk "$VIEWS_AWK" <<< "$AWK_IN") || block "the hook could not read the command (awk failed)"
mapfile -t AWK_LINES <<< "$AWK_OUT"
HOOK_CWD=${AWK_LINES[0]-}
HOOK_CWD=${HOOK_CWD//"$BS$BS"/$'\x01'}
HOOK_CWD=${HOOK_CWD//"$BS/"/'/'}
HOOK_CWD=${HOOK_CWD//$'\x01'/"$BS"}
# The readings of each command, by the \036 line before them.
PART=0 VIEWS="" MORE=""
for ((i = 1; i < ${#AWK_LINES[@]}; i++)); do
  if [[ "${AWK_LINES[i]}" == $'\036' ]]; then ((PART++)); continue; fi
  if ((PART <= 1)); then VIEWS+=${VIEWS:+$'\n'}${AWK_LINES[i]}
  else MORE+=${MORE:+$'\n'}${AWK_LINES[i]}; fi
done
if [[ -z "$VIEWS" && -n "${COMMAND//[[:space:];&|]/}" ]]; then
  block "the hook could not read the command (no readings)"
fi
[[ -n "$MORE" ]] && VIEWS+=$'\n'"$MORE"
NOTES=() TEXTS=()
while IFS=$'\x1f' read -r note view; do
  NOTES+=("$note")
  TEXTS+=("$view")
done <<< "$VIEWS"

# The four sed expressions of check_segment, each run once over every
# reading, one reading a line (#289). For CDIRS a reading with no -C gives
# an empty line (`z`), so line k is reading k's in both lists. They run only
# when some reading passes check_segment's first test (RE_GIT): the rest
# never read them.
#
# Which readings name git (RE_GIT, check_segment's first test), asked once
# each, into GIT_HIT (#289, F9). Plain ASCII is matched by bash. The readings
# with a byte above 127 go to `grep` all at once, one a line, and `grep -n`
# prints the number of each line that matches. Where it prints anything else
# (it stops printing lines at bytes that are not valid UTF-8), each of them
# is asked alone, as `matches` does.
GIT_HIT=() HIGH=() HIGH_AT=()
for ((k = 0; k < ${#TEXTS[@]}; k++)); do
  if has_high_byte "${TEXTS[k]}"; then
    HIGH+=("${TEXTS[k]}") HIGH_AT+=("$k")
  elif [[ "${TEXTS[k]}" =~ $RE_GIT ]]; then
    GIT_HIT[k]=1
  fi
done
if ((${#HIGH[@]})); then
  HIGH_OUT=$(printf '%s\n' "${HIGH[@]}" | grep -nE -- "$RE_GIT" 2>&1)
  HIGH_ST=$?
  ((HIGH_ST <= 1)) || block "a helper program failed (grep ended with status $HIGH_ST), so the command cannot be judged"
  HIGH_READ=1
  if [[ -n "$HIGH_OUT" ]]; then
    while IFS= read -r LINE; do
      N=${LINE%%:*}
      if [[ "$LINE" == *:* && -n "$N" && "$N" != *[!0-9]* ]] && ((10#$N >= 1 && 10#$N <= ${#HIGH[@]})); then
        GIT_HIT[${HIGH_AT[10#$N - 1]}]=1
      else
        HIGH_READ=""
      fi
    done <<< "$HIGH_OUT"
  fi
  if [[ -z "$HIGH_READ" ]]; then
    for ((i = 0; i < ${#HIGH[@]}; i++)); do
      matches "${HIGH[i]}" RE_GIT && GIT_HIT[${HIGH_AT[i]}]=1
    done
  fi
fi
ANY_GIT=""
((${#GIT_HIT[@]})) && ANY_GIT=1
CDIRS=() PRES=()
if [[ -n "$ANY_GIT" ]]; then
  CDIR_OUT=$(printf '%s\n' "${TEXTS[@]}" \
    | sed -E -e "s/.*git(\.exe)?[[:space:]]+(.*[[:space:]])?-C[[:space:]]+${VAL}.*/\3/" -e 't q' -e 'z' \
      -e ':q' -e 's/^"(.*)"$/\1/' -e "s/^'(.*)'\$/\1/") \
    || block "a helper program failed (sed, for the -C folder), so the command cannot be judged"
  PRE_OUT=$(printf '%s\n' "${TEXTS[@]}" \
    | sed -E -e "s/^([[:space:]]*)git(\.exe)?(${GLOBAL_OPT_ANY})+[[:space:]]+/\1git /" \
      -e "s/git(\.exe)?(${GLOBAL_OPT})+[[:space:]]+/git /g; s/git\.exe([[:space:]]|$)/git /g" \
      -e 's/[0-9]*(>>?|<)[[:space:]]*[^[:space:]]*/ /g') \
    || block "a helper program failed (sed, for the readings), so the command cannot be judged"
  mapfile -t CDIRS <<< "$CDIR_OUT"
  mapfile -t PRES <<< "$PRE_OUT"
  # The one place a reading takes its folder. From the terminal tool a -C
  # counts only when it is a full path written out: any other value (relative,
  # a variable, a tilde, a substitution, a glob) fixes no folder the hook can
  # know, and is read as if no -C was given (#614).
  if [[ -n "$TERMINAL_TOOL" ]]; then
    for ((k = 0; k < ${#CDIRS[@]}; k++)); do
      [[ "${CDIRS[k]}" =~ $FULL_PATH && ! "${CDIRS[k]}" =~ $FULL_PATH_FILL ]] || CDIRS[k]=""
    done
  fi
fi

for ((k = 0; k < ${#TEXTS[@]}; k++)); do
  VIEW_NOTE=""
  if [[ "${NOTES[k]}" == $'\x04' ]]; then
    VIEW_NOTE=" (read as git because of shell syntax next to a guarded verb: a backtick, a bracket, \$ or a redirection — write the git command plainly)"
  elif [[ -n "${NOTES[k]}" ]]; then
    VIEW_NOTE=" (cannot tell whether '${NOTES[k]}' is git — name git literally)"
  fi
  check_segment "${TEXTS[k]}" "$k"
done

exit 0
