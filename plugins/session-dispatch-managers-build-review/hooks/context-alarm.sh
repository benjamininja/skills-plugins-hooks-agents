#!/bin/bash
# context-alarm: one command hook for role and builder sessions (tools #400).
#
# It tells a role session to prepare for a clear, and a builder to save its
# state and end its turn, when its context is at or past LIMIT tokens, and
# tells each to read its record first after a compact.
#
# The rules (the ticket's six, as the planner's ruling on it changed them):
#   1. Two kinds of session get output, each with a text of its own:
#      - a role session: a user message in the transcript starts with
#        "Act as the", typed, sent as a message from another session, given as
#        the argument of a typed command, or delivered inside a running turn
#        (a queued message); or the same words behind the app's own notes: a
#        user message or a queued message whose text opens with whole blocks
#        (<system-reminder>, <side-sessions-event>, <artifact-view-context>,
#        only blanks and line breaks between them), then "Act as the " or the peer frame (#633); a start
#        line inside a block, behind other words, or in a tool result is none;
#        or the FIRST user message of the session holds
#        a line "Task:" followed at once by a line that begins "Act as the "
#        (a session its planner opened with the app's own start; the agent
#        record decides first, #496);
#      - a builder: the transcript's agent record names BUILDER_AGENT.
#      Any other session gets no output. Nor does an event that carries an
#      agent_id (a subagent's own tool batch): it reads and writes no mark.
#   2. The size is the last main-chain assistant message's input_tokens +
#      cache_creation_input_tokens + cache_read_input_tokens. A reading from
#      before the last compact does not count.
#   3. No nagging: after a warning the next comes only when the size has grown
#      by STEP more. A firmer text comes once, at FIRM, with a mark of its
#      own. The marks (the size at the last warning) are small files per
#      session id in the system's temp folder: not in a repository, and
#      nothing the session has to clean up. A compact keeps the session id, so
#      the marks are removed when a compact is seen (see clear_marks).
#   4. Any missing or unreadable transcript, bad JSON or error: exit 0, no
#      output. The script never exits with another code.
#   5. It only reads, apart from its own marks: no network call, no git call,
#      and none of the transcript's text in its output.
#   6. LIMIT, FIRM, LATE and STEP are the named constants below.
#
# The events (hook_event_name on stdin):
#   UserPromptSubmit  size >= LIMIT: context for Claude.
#   PostToolBatch     the same, after every batch of tool calls and before the
#                     next model request, so a long turn is warned too. It
#                     never clears a mark: a compact is seen at SessionStart.
#   Stop              the same, when stop_hook_active is not true: a block
#                     whose reason continues the turn once. It follows the
#                     same marks and STEP as the other events.
#   SessionStart      registered with the matcher compact (hooks.json): a
#                     role is told to read its state file first, a builder
#                     its ticket's last state-back and its branch's log.
#   PreCompact        what the app's own compact keeps: one constant text per
#                     kind of session, none for a compact typed with
#                     instructions of its own.
#
# Speed: under Git Bash a process start costs about 0.15 s, so the common path
# runs one program (tail, for the end of the transcript) and does the rest in
# bash itself, with the C locale and string cuts that cost no more than the
# length of the text. The transcript is read from its end, a window at a time.
# The input is read the same way: a PostToolBatch input holds the tools' output
# and can be megabytes, so only its first INPUT_HEAD bytes are read at first,
# and its last INPUT_TAIL bytes (one program) only when a field is missing from
# the head or a warning is about to be given. A field that stands after the
# large one is found there; a field in neither place is no field.

LIMIT=300000
FIRM=335000
LATE=360000
STEP=20000
BUILDER_AGENT=stage-builder
KEEP_ROLE="Keep: the role and its start line; the session id; the state file, its state branch and the last pushed commit; every decision the owner made here, in the owner's own words; each open question; what is waited on, with its ticket or PR number; each running background task by what it runs; the step in hand and its next action. Leave out file contents, command output and ticket text: they are in the repository and on GitHub."
KEEP_BUILDER="Keep: the ticket number, the branch, the done condition and the proof command of the brief; what is committed and pushed; each decision and each refused call; the step in hand and its next action. Leave out file contents and command output."

# The windows read from the end of the transcript for the size: the first is
# enough unless the last lines are huge, then the second is tried once. The
# start of the transcript is read to tell the kind of session.
TAIL_WINDOWS=(262144 4194304)
MAX_LINES=60
HEAD_BYTES=1048576
MARK_KEEP_DAYS=30
INPUT_HEAD=8192
INPUT_TAIL=8192

# Every path out of the script is exit 0, and nothing goes to stderr.
# The rest of a large input is read to its end on the way out, so the writer
# never gets a broken pipe (the host reports one as an error).
COMPLETE=1 TAIL_LOADED=0
trap '(( COMPLETE || TAIL_LOADED )) || cat >/dev/null; exit 0' EXIT
exec 2>/dev/null
set -u
LC_ALL=C

IFS= read -r -N "$INPUT_HEAD" INPUT && COMPLETE=0

# The hook's JSON. A key written inside a string (last_assistant_message,
# prompt, tool_response) arrives with its quotes escaped, so the plain "key":
# form below is a real key.
re_event='"hook_event_name"[[:space:]]*:[[:space:]]*"([A-Za-z]+)"'
re_session='"session_id"[[:space:]]*:[[:space:]]*"([A-Za-z0-9_-]{1,100})"'
re_path='"transcript_path"[[:space:]]*:[[:space:]]*"(([^"\\]|\\.)*)"'
re_active='"stop_hook_active"[[:space:]]*:[[:space:]]*true'
re_agent='"agent_id"[[:space:]]*:[[:space:]]*"[^"]'
re_custom='"custom_instructions"[[:space:]]*:[[:space:]]*"[^"]'
EVENT='' SESSION='' TRANSCRIPT='' ACTIVE=0 SUBAGENT=0 CUSTOM=0
# Looks for the fields in one piece of the input; a field found earlier stays.
scan_input() {
  if [[ -z "$EVENT" && $1 =~ $re_event ]]; then EVENT=${BASH_REMATCH[1]}; fi
  if [[ -z "$SESSION" && $1 =~ $re_session ]]; then SESSION=${BASH_REMATCH[1]}; fi
  if [[ -z "$TRANSCRIPT" && $1 =~ $re_path ]]; then TRANSCRIPT=${BASH_REMATCH[1]}; fi
  [[ $1 =~ $re_active ]] && ACTIVE=1
  [[ $1 =~ $re_agent ]] && SUBAGENT=1
  [[ $1 =~ $re_custom ]] && CUSTOM=1
  return 0
}
# The end of the input, read once, by one program: what follows the head.
load_tail() {
  local last
  (( COMPLETE || TAIL_LOADED )) && return 0
  TAIL_LOADED=1
  last=$(tail -c "$INPUT_TAIL") || return 0
  scan_input "$last"
  return 0
}
scan_input "$INPUT"
[[ -n "$EVENT" && -n "$SESSION" && -n "$TRANSCRIPT" ]] || load_tail

case "$EVENT" in
  UserPromptSubmit | Stop | SessionStart | PostToolBatch | PreCompact) ;;
  *) exit 0 ;;
esac
(( SUBAGENT )) && exit 0
if [[ "$EVENT" == "Stop" ]]; then
  (( ACTIVE )) && exit 0
fi

# Rule 3: the marks. The soft mark holds the size at the last warning, the firm
# mark the size at the firm text. A compact keeps the session id, so a compact
# must clear both: it is seen at the SessionStart event (matcher compact), at a
# compact marker in the transcript, and at any reading under LIMIT (a session
# that has warned and then reads less than LIMIT has been compacted or cleared).
# Only this session's own two files are ever removed.
MARK_DIR="${TMPDIR:-${TEMP:-${TMP:-/tmp}}}/claude-context-alarm"
MARK_FILE="$MARK_DIR/$SESSION"
FIRM_FILE="$MARK_DIR/$SESSION.firm"
clear_marks() {
  [[ -n "$SESSION" && "$EVENT" != "PostToolBatch" ]] || return 0
  [[ ! -e "$MARK_FILE" ]] || rm -f -- "$MARK_FILE"
  [[ ! -e "$FIRM_FILE" ]] || rm -f -- "$FIRM_FILE"
  return 0
}
if [[ "$EVENT" == "SessionStart" ]]; then
  clear_marks
fi

# JSON escapes: \\ and \/ both stand for a separator in a path. Git Bash reads
# C:/dir/file as well as the native form.
BS='\'
TRANSCRIPT=${TRANSCRIPT//"$BS$BS"//}
TRANSCRIPT=${TRANSCRIPT//"$BS/"//}
[[ -n "$TRANSCRIPT" && -f "$TRANSCRIPT" && -r "$TRANSCRIPT" ]] || exit 0

# Rule 1: the kind of session. Sets KIND to "role", "builder", or '' (and
# returns 1) for any other session. The role test comes first,
# except the first-message form, which follows the builder test.
#  - role: a user message that starts with "Act as the", typed, or sent by
#    another session. A message from another session is stored with its own
#    first line, "Another Claude session sent a message:", then a
#    <cross-session-message ...> tag, then the message, and the record says
#    origin kind peer. A tool result that happens to start so does not count,
#    and neither does a peer message that only quotes the words further down.
#    Two more forms: the words open the <command-args> of a typed command (a
#    message string that itself opens with <command-message> or <command-name>),
#    and a message delivered inside a running turn, which is a queue-operation
#    record (enqueue) whose content string opens with the words, or with the
#    peer line and the tag and then the words. A quote further down counts for
#    neither.
#  - builder: the agent record near the top names BUILDER_AGENT. A string of
#    that shape inside a message arrives with its quotes escaped, so only a
#    real record matches.
# Each line that holds a phrase is checked as a whole, and the first 20 such
# lines are enough.
PEER_MARKER='Another Claude session sent a message:'
re_peer='Another Claude session sent a message:(\\n|[[:space:]])*<cross-session-message[^>]*>(\\n|[[:space:]])*Act as the '
QUEUE_LINE='{"type":"queue-operation","operation":"enqueue"'
COMMAND_MARKER='<command-args>Act as the '
# A typed command's message is a string that opens with its <command-message>
# and <command-name> tags, and the argument follows them at once.
re_command='"(content|text)":"(<command-(message|name)>[^"<]*</command-(message|name)>(\\n|[[:space:]])*){1,2}<command-args>Act as the '
# A queued peer message: the content string itself opens with the peer line.
re_queued_peer='"content":"Another Claude session sent a message:(\\n|[[:space:]])*<cross-session-message[^>]*>(\\n|[[:space:]])*Act as the '
# The app's own notes in front of a start line (#633): a text that opens with
# whole blocks of the app (system-reminder, side-sessions-event,
# artifact-view-context, nothing but blanks and line breaks between them), then the words, or the peer frame and
# then the words. One PCRE over the head, in one program: a bash cut for each
# block costs time that grows with the square of the line (strlen at every
# position), and a block's body may be tens of kilobytes. The block is atomic,
# so it ends at its first closing tag and a block can't swallow words that
# stand between two blocks; a block never closed, other words in front, or the
# line only inside a block gives no match. The type of the record (a queued
# message, or a user message that is no tool result) is tested in the same
# pattern, and a user message with the peer frame needs the peer record.
NOTE_BLOCK='<(system-reminder|side-sessions-event|artifact-view-context)(?:\s[^>]*)?>(?>.*?</@@>)(?:\\[nrt]|\s)*+'
BACKREF_1='\1' BACKREF_2='\2'
NOTE_PEER='(?:Another Claude session sent a message:(?:\\n|\s)*)?<cross-session-message[^>]*>(?:\\n|\s)*Act as the '
RE_NOTED='^(?:\{"type":"queue-operation","operation":"enqueue"[^\n]*?"content":"(?:'"${NOTE_BLOCK//@@/$BACKREF_1}"')++(?:Act as the |'"$NOTE_PEER"')'
RE_NOTED+='|(?=[^\n]*"type":"user")(?![^\n]*tool_result)[^\n]*?"(?:content|text)":"(?:'"${NOTE_BLOCK//@@/$BACKREF_2}"')++(?:Act as the |(?=[^\n]*"kind":"peer")'"$NOTE_PEER"'))'
role_line() {
  local queued=0
  if [[ $1 == "$QUEUE_LINE"* ]]; then
    queued=1
  elif [[ $1 != *'"type":"user"'* || $1 == *tool_result* ]]; then
    return 1
  fi
  if [[ $2 == "$COMMAND_MARKER" ]]; then
    [[ $1 =~ $re_command ]]
  elif [[ $2 != "$PEER_MARKER" ]]; then
    return 0
  elif (( queued )); then
    [[ $1 =~ $re_queued_peer ]]
  else
    [[ $1 == *'"kind":"peer"'* && $1 =~ $re_peer ]]
  fi
}
session_kind() {
  local data marker line
  KIND=''
  # The start of the file is read by bash itself (a read at the end of the file
  # returns non-zero with the data already in place).
  IFS= read -r -N "$HEAD_BYTES" data <"$TRANSCRIPT"
  [[ -n "$data" ]] || return 1
  # One grep finds the lines that hold a marker (the first 20 of them); a line
  # is judged with each marker it holds. A grep that is missing or fails finds
  # no role. It reads the first HEAD_BYTES bytes only (head -c); a line the edge
  # cuts is judged on the part that stands in the head.
  while IFS= read -r line; do
    for marker in '"content":"Act as the ' '"text":"Act as the ' "$COMMAND_MARKER" "$PEER_MARKER"; do
      [[ $line == *"$marker"* ]] || continue
      if role_line "$line" "$marker"; then
        KIND=role
        return 0
      fi
    done
  done < <(head -c "$HEAD_BYTES" -- "$TRANSCRIPT" | grep -a -F -m 20 -e '"content":"Act as the ' -e '"text":"Act as the ' -e "$COMMAND_MARKER" -e "$PEER_MARKER")
  # The app's notes in front of the start line (#633): one grep over the head
  # of the log, read by a pipe from head (a here-string would write a temporary
  # file for a long head). The exit code tested is grep's: without pipefail a
  # pipe's status is that of its last command, so head's broken pipe after
  # grep -q's first match cannot change it. A grep without -P, or one that
  # fails, finds no role.
  if head -c "$HEAD_BYTES" -- "$TRANSCRIPT" | LC_ALL=C grep -qaP -e "$RE_NOTED"; then
    KIND=role
    return 0
  fi
  if [[ $data == *'"agentSetting":"'"$BUILDER_AGENT"'"'* ]]; then
    KIND=builder
    return 0
  fi
  # A role its planner opened with the app's own start (#496): the FIRST user
  # message holds a line "Task:" and, at once after it, a line that begins
  # "Act as the ". Only after the builder test, and only that first message.
  # One grep finds that first line (no copy of the rest of the head, which
  # made the time grow with the message's length, #496 F1).
  local first
  first=$(head -c "$HEAD_BYTES" -- "$TRANSCRIPT" | grep -a -F -m 1 -e '"type":"user"')
  if [[ -n $first && $first != *tool_result* && ( $first == *'\nTask:\nAct as the '* || $first == *'"Task:\nAct as the '* ) ]]; then
    KIND=role
    return 0
  fi
  return 1
}

# Rule 2: sets SIZE to the number, "compact" when a compact is the latest
# thing in the window (no reading since), or '' when the window holds no
# reading. Lines are read from the end: the reading is usually in the last few.
re_in='"usage":\{[^}]*"input_tokens":([0-9]+)'
re_created='"usage":\{[^}]*"cache_creation_input_tokens":([0-9]+)'
re_read='"usage":\{[^}]*"cache_read_input_tokens":([0-9]+)'
read_size() {
  local data rest before line a b c n=0
  SIZE=''
  data=$(tail -c "$1" -- "$TRANSCRIPT") || return 0
  rest=$data
  while [[ -n $rest ]] && (( n++ < MAX_LINES )); do
    before=${rest%$'\n'*}
    if [[ $before == "$rest" ]]; then
      line=$rest
      rest=''
    else
      line=${rest:${#before}+1}
      rest=$before
    fi
    if [[ $line == *'"subtype":"compact_boundary"'* || $line == *'"isCompactSummary":true'* ]]; then
      SIZE=compact
      return 0
    fi
    [[ $line == *'"isSidechain":false'* && $line == *'"type":"assistant"'* ]] || continue
    [[ $line =~ $re_in ]] || continue
    a=${BASH_REMATCH[1]}
    [[ $line =~ $re_created ]] || continue
    b=${BASH_REMATCH[1]}
    [[ $line =~ $re_read ]] || continue
    c=${BASH_REMATCH[1]}
    # 10# keeps a leading zero from reading as octal. A message whose usage is
    # all zero (a synthetic one) is no reading.
    if (( 10#$a + 10#$b + 10#$c > 0 )); then
      SIZE=$(( 10#$a + 10#$b + 10#$c ))
      return 0
    fi
  done
}

if [[ "$EVENT" == "SessionStart" ]]; then
  session_kind || exit 0
  if [[ "$KIND" == "builder" ]]; then
    printf '%s\n' '{"hookSpecificOutput":{"hookEventName":"SessionStart","additionalContext":"context-alarm: this session was compacted. Read your ticket last state-back comment and your branch log first, before any other step, and check the compact summary against them; where they disagree the ticket and the branch win. Then save, tell your manager and end the turn (session-rules, A builder'"'"'s state; read its references/builder.md first)."}}'
  else
    printf '%s\n' '{"hookSpecificOutput":{"hookEventName":"SessionStart","additionalContext":"context-alarm: this session was compacted. Read the state file Current block first, before any other step, and check the compact summary against it; where they disagree the file wins, and the owner is told. If the owner did not ask for this compact it is a fault: save at once, note it in Saved, then work on until the size alarm (session-rules, A role session'"'"'s clear boundary; read its references/save.md first)."}}'
  fi
  exit 0
fi

# PreCompact: what the app's own compact keeps. A role session or a builder gets
# one constant text as plain output; a typed compact with instructions of its own
# gets nothing (the owner's words win), and so does any other session.
if [[ "$EVENT" == "PreCompact" ]]; then
  load_tail
  (( CUSTOM )) && exit 0
  session_kind || exit 0
  if [[ "$KIND" == builder ]]; then
    printf '%s\n' "$KEEP_BUILDER"
  else
    printf '%s\n' "$KEEP_ROLE"
  fi
  exit 0
fi

for window in "${TAIL_WINDOWS[@]}"; do
  read_size "$window"
  [[ -n "$SIZE" ]] && break
done
if [[ "$SIZE" == compact ]]; then
  clear_marks
  exit 0
fi
[[ "$SIZE" =~ ^[0-9]+$ ]] || exit 0
if (( SIZE < LIMIT )); then
  clear_marks
  exit 0
fi

# The soft text comes when the size has grown STEP past the soft mark (or there
# is none), the firm text once, when there is no firm mark.
[[ -n "$SESSION" ]] || exit 0
MARK='' MARK_AT='' FIRM_MARK='' FIRM_AT=''
[[ -r "$MARK_FILE" ]] && IFS=' ' read -r MARK MARK_AT <"$MARK_FILE"
LEVEL=soft
if (( SIZE >= FIRM )); then
  [[ -r "$FIRM_FILE" ]] && IFS=' ' read -r FIRM_MARK FIRM_AT <"$FIRM_FILE"
  [[ "$FIRM_MARK" =~ ^[0-9]+$ ]] || LEVEL=firm
fi
if [[ "$LEVEL" == soft && "$MARK" =~ ^[0-9]+$ ]] && (( SIZE - 10#$MARK < STEP )); then
  exit 0
fi

# A warning is next. A field that stands after a large one is read now: an
# agent_id (a subagent's batch) or a stop_hook_active true ends it here, before
# any mark is read or written.
load_tail
(( SUBAGENT )) && exit 0
[[ "$EVENT" == "Stop" ]] && (( ACTIVE )) && exit 0
session_kind || exit 0

# Has the session compacted since its last clear? A clear starts a new
# transcript, so a raw compact_boundary record anywhere in it says yes. The
# same words quoted in a tool result are escaped there and do not match. One
# program, and only now that a warning is about to be given.
COMPACTED=0
grep -qF -- '"subtype":"compact_boundary"' "$TRANSCRIPT" && COMPACTED=1

# A warning without a mark would repeat at every message, so a mark that cannot
# be written means no warning.
[[ -d "$MARK_DIR" ]] || mkdir -p "$MARK_DIR" || exit 0
printf -v NOW '%(%s)T' -1
if [[ -z "$MARK" ]]; then
  # A session's first warning clears the marks of sessions long gone: each
  # holds "<size> <time written>", read here without starting a process.
  for old in "$MARK_DIR"/*; do
    [[ -f "$old" ]] || continue
    OLD_SIZE='' OLD_AT=''
    IFS=' ' read -r OLD_SIZE OLD_AT <"$old"
    [[ "$OLD_AT" =~ ^[0-9]+$ ]] && (( NOW - 10#$OLD_AT > MARK_KEEP_DAYS * 86400 )) && rm -f -- "$old"
  done
fi
if [[ "$LEVEL" == firm ]]; then
  printf '%s %s\n' "$SIZE" "$NOW" >"$FIRM_FILE" || exit 0
fi
printf '%s %s\n' "$SIZE" "$NOW" >"$MARK_FILE" || exit 0

# The texts: one per kind and level. They hold no quote and no backslash, and
# none of the transcript.
P="context-alarm: this session context is about $SIZE tokens,"
B="context-alarm: this builder context is about $SIZE tokens,"
if [[ "$KIND" == builder ]]; then
  HAS="it has not compacted yet"
  (( COMPACTED )) && HAS="it has compacted once"
  if [[ "$LEVEL" == firm ]]; then
    TEXT="$B past the firm limit of $FIRM, and $HAS. Stop now. Commit"
  else
    TEXT="$B past the limit of $LIMIT, and $HAS. Finish this step, then commit"
  fi
  TEXT="$TEXT, push, post your state on your ticket, tell your manager and end the turn; a fresh builder goes on from your branch. If all of that is already done, say so in one line."
else
  HAS="it has not compacted since its last clear"
  (( COMPACTED )) && HAS="it has compacted since its last clear"
  if (( SIZE >= LATE )); then
    TEXT="$P past $LATE, the size its clear should come before, and $HAS. Take no new work, and hand over now as session-rules says (A role session's clear boundary; read its references/save.md first). If the hand-over is already done, say so in one line."
  elif [[ "$LEVEL" == firm ]]; then
    TEXT="$P past the firm limit of $FIRM, and $HAS. Stop now: take no new work, save and hand over as session-rules says (A role session's clear boundary; read its references/save.md first). If the hand-over is already done, say so in one line."
  else
    TEXT="$P past the limit of $LIMIT in session-rules, and $HAS. Finish the current step, take no new work, then prepare for a clear as session-rules says (A role session's clear boundary; read its references/save.md first): close the step, record, state-back, and hand over as it says there. If the prep is already done and handed over, say so in one line."
  fi
fi

if [[ "$EVENT" == "Stop" ]]; then
  printf '{"decision":"block","reason":"%s"}\n' "$TEXT"
else
  printf '{"hookSpecificOutput":{"hookEventName":"%s","additionalContext":"%s"}}\n' "$EVENT" "$TEXT"
fi
exit 0
