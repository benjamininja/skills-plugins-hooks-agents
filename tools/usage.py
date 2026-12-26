"""Usage figures from a local Claude Code transcript store. Counts only (#263).

Usage:
  python tools/usage.py baseline --store DIR --from YYYY-MM-DD --to YYYY-MM-DD [--role ...]
  python tools/usage.py ledger   --store DIR --from ... --to ... [--role ...] [--top N]
  python tools/usage.py startup  --store DIR --from ... --to ... [--role ...] [--sessions]
  python tools/usage.py tags     --store DIR --from ... --to ... [--role ...] [--tag ...]
                                 [--only ROLE] [--idle-gap SECONDS]
  python tools/usage.py split    --store DIR --from ... --to ... [--role ...] [--alarm TOKENS]
                                 [--sessions]
  python tools/usage.py bands    --store DIR --from ... --to ... [--role ...]
  python tools/usage.py lives    --store DIR --from ... --to ... [--role ...]
  python tools/usage.py compacts --store DIR --from ... --to ... [--role ...]
  python tools/usage.py shapes   --store DIR --from ... --to ... [--role ...] [--only ROLE]
                                 [--needle NAME] [--top N]
  python tools/usage.py trial    --store DIR SESSION_ID [--role ...]
  python tools/usage.py context  TRANSCRIPT.jsonl
  python tools/usage.py reads    TRANSCRIPT.jsonl
  python tools/usage.py replies  TRANSCRIPT.jsonl [--max N]
  python tools/usage.py turns    TRANSCRIPT.jsonl

Every subcommand that weighs tokens takes --weights new|old (default new) and prints
its weights as the first line. --from and --to take YYYY-MM-DD or YYYY-MM-DDTHH:MM
(UTC, to the minute, both bounds inclusive).

The store is a folder of project folders, each holding one `<session id>.jsonl`
per session and, one level deeper (`<session id>/...`), that session's subagent
files. The record names read here (assistant, user, system/compact_boundary,
attachment, api-request-shape, custom-title, agent-name) are what the store held
in November 2026, not a documented format: a kind that is missing is reported
as not found, never a crash.

The rules of the count, the same in every subcommand:

- Unit: input-equivalent tokens, weighed per kind (--weights new, the default):
  input 1, one-hour cache write 2, five-minute cache write 1.25, cache read 0.05,
  output 5. They hold for Opus and Sonnet (the app's own cost records, #405). The store
  marks the two kinds of cache write in `usage.cache_creation`
  (`ephemeral_1h_input_tokens`, `ephemeral_5m_input_tokens`); a cache write with no
  such mark is weighed as a five-minute one and printed as unmarked. A reply of any
  other model is counted apart, named in the output and left out of every cost, never
  weighed in silence; a session with such a reply is also left out of the builders median
  of `ledger` and the medians of `startup` (it stays in ledger's top list, marked partial,
  and in its day totals), and a line says how many. `reads` weighs each read by the model and cache write kind of the
  reply after it. --weights old gives the weights of before (input 1, cache write
  1.25, cache read 0.1, output 5, every model) so that an older total can be compared.
  Model prices are not applied.
- A reply is counted once, by its message id, across the whole store: a resumed
  or forked session copies its history into a new file. Folders and files are
  read in sorted order, so a shared reply always counts in the same file. A
  compact record is counted once the same way, by its uuid.
- One reply may be stored as several records with the same id, one per content
  block. Its usage comes from the first record; its stop reason from the last
  record that holds one; its tool calls from all of them.
- Replies whose model is `<synthetic>` are left out. Sidechain records are left
  out of a session's own figures; subagent files are read and summed apart.
- Window: a session belongs to the window when the time (UTC) of its first
  counted reply falls between --from and --to, both inclusive: by the day for a
  bound given as a date, by the minute for a bound given with a time of day.
- Role: the first --role rule that matches the session decides it, else
  `other`. A rule is ROLE=KIND:REGEX, KIND one of title, agent, slug; the match
  is a case-insensitive search. Given rules replace the defaults.

Method point 2, the start-up turn: from the first reply up to and including the
first reply whose stop reason ends the turn (any stop reason but `tool_use`).
A peer message, an app event or a system reminder arrives as a user record and
is not a typed prompt, so cutting at the second typed prompt runs on through
them. A session with no ending reply counts whole and is reported.

Turn openers (step 3 of #263): a user record's own field names its source,
origin.kind, else turnOrigin (human, peer, task-notification, plugin, system);
its text decides only when it has neither. A meta record opens a turn only
when it is a peer message. A peer message queued as a queued_command
attachment arrives inside a running turn: it opens none, and the next reply is
tagged message in. A message queued and then stored as a meta record before
the next reply counts once, matched by its text from the tag on; a different
peer message in between still opens its turn.

Method point 1, per-read sizes (`reads`): only the turn's context growth is
measured. Each tool result is sized in characters and turned into tokens at the
turn's mean ratio, result characters over that growth, so each per-read figure
is an estimate at that mean ratio, not a measurement. For a turn that ended
with positive growth and no compact inside it, the figures add up to the whole
growth, which also holds the replies' own output and text the app injects, so
taken together they are an upper bound on what the reads cost. No bound is
claimed for a turn with no ending reply (results may come after its last
reply, counted but not grown into), with no growth (an assumed 4 characters
per token is used), or with a compact between its first and last reply (the
growth covers only what survived the compact). One
result alone is never bounded: a result denser than the mean (minified JSON,
non-ASCII text) is shown below its real size, and a result cut or stored
outside the context adds characters but no growth, which lowers the rest.

The split (`split`, #454): a session is cut into stretches, at each compact and each
/clear command inside it, and each stretch into three parts.

- Start-up: from the stretch's first reply up to and including the first act. An act is
  a reply that holds a Write, Edit, NotebookEdit, AskUserQuestion or SendMessage call, or
  a Bash or PowerShell command that changes something (git add, commit, push, pull,
  merge, checkout and the like; gh create, comment, edit, merge, close and the like; rm,
  mv, cp, mkdir, touch, tee; Set-Content, Remove-Item and the like; a redirect to a file;
  the dispatch and closeout scripts). A command is read with its comments, quoted strings
  and here-document bodies set aside; a `$(...)` inside double quotes and a script named by
  its path in quotes still count; in PowerShell a backtick, not a backslash, escapes. Queue, state and scratch writes are acts. Reads (git
  merge-base, stash list, tag --list, worktree list; gh list, view, checks), Agent starts
  and MCP calls are not. A stretch with no act is all start-up and is counted as such.
  The acts of the closing kind are the whole prep of a save (#463, changed 2026-12-25;
  totals from before that day are not comparable): a message to another session, a local git
  add or commit, a gh issue or pr comment, edit or create, a Write or Edit of a file under a
  scratchpad, memory or start-lines folder or of NEEDS-OWNER.md, and a command whose only act
  is a write into a scratchpad. They count for start-up, but do not end a run of state saves.
  A command that holds another act (gh pr merge, a push) stays an act; a state save stays a save.
  A write is read by its own target: the word after a redirect, the last word of cp, the -Path
  (-Destination for Copy-Item) of a cmdlet, every word of mkdir, touch and tee; a variable set in
  the same command to a scratchpad path counts as that path.
- Wind-down, in two definitions, both printed. One is from the alarm on: from the first
  reply whose context (input + cache write + cache read) reaches --alarm tokens (default
  215000); where that falls inside start-up, start-up wins. The other is the last run of
  state saves only: from the first state save that comes after the stretch's last act
  that is not of the closing kind, to its end. A state save is a Write or Edit of a state file (PLANNER.md, MANAGER.md,
  CONSULTANT.md, ASSISTANT.md) or a changing command that names a state/ branch or one
  of those files outside quotes, or runs with -C in a state worktree. No save after the
  last other act means no wind-down.
- Work: the rest.
- Per part: cost (in the unit above), requests (counted replies), active minutes and
  output tokens. Active minutes: the gaps of five minutes or less between a reply and the
  one before it in the same stretch, put in the part of the later reply; a longer wait
  is not counted.
- The context of a request is input + cache write + cache read (`bands` counts requests
  per role in bands with edges at 100000, 215000, 300000 and 360000; an edge belongs to
  the band above it).
- A life (`lives`): a stretch. It began by a clear (the file's `derived-from` record, before
  its first reply, names a session that came `via` clear, anywhere in its list, which is how
  the desktop app writes a clear; or its first record is a /clear command), by a compact by the app (trigger
  auto), by a compact typed by the owner (trigger manual), or as a new start; it ended by a
  compact (the two kinds), by a /clear command inside the file, or at the end of its file. A
  clear that ends one file shows only as the start of the next file, so it is counted there.
  A clear is counted once across the store, like a reply: a copy of a file does not count it
  again. A life belongs to the window by its own first reply, not by its session's.

Nothing printed is transcript text: no title, no path, no project folder name,
no prompt or result. A session is shown by an index and an 8-character id
prefix; a read by its tool's name and its file's extension.
"""

from __future__ import annotations

import argparse
import bisect
import collections
import glob
import json
import os
import re
import statistics
import sys
from dataclasses import dataclass, field
from datetime import datetime

SYNTHETIC = "<synthetic>"
TOOL_USE = "tool_use"
PEER_MARK = "<cross-session-message"
APP_MARKS = ("<task-notification", "<side-sessions-event")
REMINDER_MARK = "<system-reminder"
REMINDER_END = "</system-reminder>"
# The one lead line the app writes before a peer message, as it reads in a session's
# context (November 2026). Any other text before a tag makes the opener "ambiguous".
APP_LEADS = ("Another Claude session sent a message:\n",)
ASSUMED_CPT = 4.0  # chars per token when a turn has no growth to divide by
OPENER_KINDS = ("typed", "peer message", "app event", "plugin", "system", "system reminder",
                "ambiguous", "other source")
QUIET_RECORDS = ("assistant", "user", "file-history-snapshot", "attachment", "progress")
DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}(T([01]\d|2[0-3]):[0-5]\d)?")
# a /clear command opens its record's text, after at most the app's caveat; one quoted later in a
# text is no clear
CLEAR_RE = re.compile(r"\s*(?:<local-command-caveat>.*?</local-command-caveat>\s*)?"
                      r"<command-name>/clear</command-name>", re.S)
SID_RE = re.compile(r"[A-Za-z0-9-]{8,64}")
DEFAULT_ROLES = [
    "planner=title:planner",
    "manager=title:manager",
    "assistant=title:assistant",
    "consultant=title:consultant",
    "consultant=title:supabase",
    r"builder=slug:--claude-worktrees-[bt]\d",
]
# Matched against "<tool name> <command or subagent type>" of each tool call, in order.
DEFAULT_TAGS = [
    r"review=^(Agent|Task) .*review",
    r"reproof=reproof\.py|pre_commit run|gh pr checks",
    r"merge=gh pr merge",
    r"closeout=closeout\.py|pull --ff-only|claude rm",
    r"dispatch=dispatch\.ps1|resume_plain\.ps1",
    r"message out=^SendMessage",
]
START_UP, MESSAGE_IN, UNTAGGED = "start-up", "message in", "untagged"
# What may print from the store (#312): words the outputs posted on #258 and #263 show, or
# that this script names itself. A list grows only from a posted output.
# The model prints by shape, not from a list, on the owner's choice in #402: the shape holds
# only a family name and version numbers, so no free text from the store can print.
MODEL_RE = re.compile(r"claude-(fable|opus|sonnet|haiku)-[0-9]{1,2}(-[0-9]{1,2})?")
KNOWN_TRIGGERS = frozenset({"manual", "auto"})
KNOWN_COMPACT_KEYS = frozenset({"trigger", "preTokens", "pre_tokens", "postTokens", "durationMs"})
KNOWN_SHAPE_KEYS = frozenset({"model", "tools"})
KNOWN_TOOLS = frozenset({"Read", "Bash", "Agent", "Task", "SendMessage"})
# no posted `reads` output names an extension yet (#319); this is the one its tests show
KNOWN_EXTS = frozenset({".md"})
NO_REPLIES = "no-replies"  # a session's model when it has no counted reply
KNOWN_STOPS = frozenset({"end_turn", "tool_use"})
KNOWN_RECORD_TYPES = frozenset({
    "assistant", "user", "system", "attachment", "progress", "file-history-snapshot",
    "queue-operation", "api-request-blob", "api-request-shape", "custom-title", "agent-name",
})
KNOWN_SUBTYPES = frozenset({"compact_boundary"})
KNOWN_ATTACHMENTS = frozenset({
    "queued_command", "silent_turn_reminder", "deferred_tools_record", "skill_listing",
    "prompt_snapshot", "agent_listing_delta", "deferred_tools_delta", "mcp_instructions_delta",
    "nested_memory", "instructions", "hook_success",
})
KNOWN_BLOCKS = frozenset({"text", "tool_use", "tool_result"})
KNOWN_TAGS = frozenset({
    "system-reminder", "task-notification", "side-sessions-event", "cross-session-message",
    "command-name", "local-command-caveat", "local-command-stdout",
})
KNOWN_RECORD_KEYS = frozenset({
    # on every user record in the shapes output on #263
    "cwd", "entrypoint", "gitBranch", "isSidechain", "message", "parentUuid", "promptId",
    "sessionId", "timestamp", "type", "userType", "uuid", "version",
    # on some of them
    "sourceToolAssistantUUID", "toolUseResult", "permissionDecision", "dataFlowOn",
    "serverClassifierContext", "sandboxed", "slug", "turnPosition", "origin", "turnOrigin",
    "permissionMode", "promptSource", "queueSkipAttachments", "isMeta", "queueSkipSlashCommands",
    "clientPlatform", "turnAttributionKey", "turnPromptId", "turnCompanion", "mcpMeta",
    "mcpCallNotReadOnly", "sourceToolUseID", "toolDenialKind", "queueTranscriptOnly",
    "isCompactSummary", "isVisibleInTranscriptOnly", "interruptedByShutdown", "mergedSendUuids",
    "imagePasteIds", "summarizedTurnPromptUuids",
    # needle paths on #263, and keys this script reads
    "attachment", "content", "rendered", "shape", "subtype", "compactMetadata", "customTitle",
    "title", "agentName", "agentSetting",
})


@dataclass(frozen=True)
class Weights:
    name: str
    inp: float
    cw1h: float  # a one-hour cache write
    cw5m: float  # a five-minute cache write
    cr: float
    out: float
    opus_sonnet_only: bool  # the weights hold for these two families; any other is counted apart


NEW_WEIGHTS = Weights("new", 1.0, 2.0, 1.25, 0.05, 5.0, True)
OLD_WEIGHTS = Weights("old", 1.0, 1.25, 1.25, 0.1, 5.0, False)
WEIGHT_SETS = {"new": NEW_WEIGHTS, "old": OLD_WEIGHTS}
WEIGHED_FAMILIES = frozenset({"opus", "sonnet"})
ACTIVE = NEW_WEIGHTS  # the weights of the running command; main() sets and restores it


class Notes:
    """What a run left out or guessed, printed after the report: replies of a model with no
    known weights (by name), and cache writes with no one-hour or five-minute mark."""

    def __init__(self) -> None:
        self.clear()

    def clear(self) -> None:
        self.unweighed: dict[str, set[str]] = {}
        self.unmarked: dict[str, int] = {}


NOTES = Notes()


def weights_line(w: Weights) -> str:
    if w.opus_sonnet_only:
        return (f"weights: {w.name} (input {w.inp:g}, one-hour cache write {w.cw1h:g}, five-minute "
                f"cache write {w.cw5m:g}, cache read {w.cr:g}, output {w.out:g}; Opus and Sonnet "
                "only, any other model is counted apart and left out of every cost)")
    return (f"weights: {w.name} (input {w.inp:g}, cache write {w.cw5m:g}, cache read {w.cr:g}, "
            f"output {w.out:g}; every model, as before #454)")


def print_notes() -> None:
    for model, mids in sorted(NOTES.unweighed.items()):
        print(f"not weighed, weights unknown for this model, left out of every cost: {model} "
              f"replies={len(mids)}")
    if NOTES.unmarked:
        print("cache writes with no one-hour or five-minute mark, weighed as five-minute: "
              f"tokens={sum(NOTES.unmarked.values())} replies={len(NOTES.unmarked)}")


def num(u: dict, key: str) -> int:
    v = u.get(key)
    return v if isinstance(v, int) else 0


@dataclass
class Call:
    name: str
    detail: str  # command or subagent type: matched, never printed
    ext: str  # a file's extension, or ""
    use_id: str
    path: str = ""  # a file tool's path: matched, never printed


@dataclass
class Reply:
    mid: str
    ts: str
    model: str
    inp: int
    cw: int
    cr: int
    out: int
    turn: int
    stop: str | None = None
    calls: list[Call] = field(default_factory=list)
    counted: bool = True
    peers_before: int = 0  # peer messages queued inside the running turn since the reply before it
    cw1h: int = 0  # of cw, the tokens the store marks as a one-hour write
    cw5m: int = 0  # of cw, the tokens it marks as a five-minute write

    @property
    def after_peer(self) -> bool:
        return self.peers_before > 0

    @property
    def ctx(self) -> int:
        return self.inp + self.cw + self.cr

    def weighed(self) -> bool:
        """Whether the active weights hold for this reply's model (no note is made)."""
        m = MODEL_RE.fullmatch(self.model) if isinstance(self.model, str) else None
        return not ACTIVE.opus_sonnet_only or bool(m and m.group(1) in WEIGHED_FAMILIES)

    def rates(self) -> tuple[float, float] | None:
        """(the average weight of this reply's cache write, the weight of a cache read), or None,
        with a note, for a model with no known weights. A cache write with no mark is weighed as
        a five-minute one and noted; with no cache write at all the one-hour weight stands."""
        if not self.weighed():
            NOTES.unweighed.setdefault(short_model(self.model), set()).add(self.mid)
            return None
        w = ACTIVE
        unmarked = max(self.cw - self.cw1h - self.cw5m, 0)
        if unmarked:
            NOTES.unmarked[self.mid] = unmarked
        write = ((self.cw1h * w.cw1h + (self.cw5m + unmarked) * w.cw5m) / self.cw) if self.cw else w.cw1h
        return write, w.cr

    def parts(self) -> tuple[float, float, float, float]:
        """The reply's cost in the unit, as (input, cache write, cache read, output). A model
        with no known weights is all zero and is noted."""
        rates = self.rates()
        if rates is None:
            return 0.0, 0.0, 0.0, 0.0
        w = ACTIVE
        return self.inp * w.inp, self.cw * rates[0], self.cr * rates[1], self.out * w.out

    @property
    def eq(self) -> float:
        return sum(self.parts())


@dataclass
class Compact:
    ts: str
    trigger: str | None
    pre: int | None
    post: int | None
    ms: int | None
    at: int  # replies before it
    keys: list[str]
    key: str = ""  # the record's uuid, else its time, trigger and size: a copied compact keeps it
    summary_chars: int = 0
    counted: bool = True


@dataclass
class Session:
    path: str
    slug: str = ""
    sid: str = ""
    title: str | None = None
    agent: str | None = None
    replies: list[Reply] = field(default_factory=list)
    openers: list[str] = field(default_factory=list)  # kind of each user record that opens a turn
    events: list[tuple] = field(default_factory=list)
    compacts: list[Compact] = field(default_factory=list)
    attach: collections.Counter = field(default_factory=collections.Counter)
    shape: object = None
    kinds: collections.Counter = field(default_factory=collections.Counter)
    bad_lines: int = 0
    subagents: list["Session"] = field(default_factory=list)
    queued_peers: int = 0  # peer messages queued since the last reply, waiting for the next
    queued_bodies: list[str] = field(default_factory=list)  # their text from the tag on, to match only
    began_clear: bool = False  # the file begins with a clear (see note_derived, read_user)
    clear_key: str = ""  # names that clear, so a copy of the file counts it once
    clears: list[tuple[int, str]] = field(default_factory=list)  # (replies before, key) of each /clear inside

    def counted(self) -> list[Reply]:
        return [r for r in self.replies if r.counted]

    def first_day(self) -> str | None:
        c = self.counted()
        return c[0].ts[:10] if c else None

    def main_model(self) -> str | None:
        """None when the session has no counted reply; short_model prints that as the mark."""
        n = collections.Counter(r.model for r in self.counted())
        return n.most_common(1)[0][0] if n else None

    def opener_of(self, r: Reply) -> str | None:
        return self.openers[r.turn - 1] if r.turn > 0 else None


def text_of(o: dict) -> str | None:
    """The text of a user record that is not a tool result, else None."""
    c = (o.get("message") or {}).get("content")
    if isinstance(c, str):
        return c
    if isinstance(c, list):
        if any(isinstance(x, dict) and x.get("type") == "tool_result" for x in c):
            return None
        parts = [x.get("text") or "" for x in c if isinstance(x, dict) and x.get("type") == "text"]
        return "".join(parts) if parts else None
    return None


def opener_kind(text: str) -> str:
    """What opened a turn, judged at the start of the text, never by a mark quoted later.

    Leading system-reminder blocks are set aside first: with nothing after them the
    opener is a system reminder, else the rest decides. A peer message or an app event
    is one whose tag opens the rest, or follows exactly one of APP_LEADS. Text holding
    such a tag anywhere else is "ambiguous" (a typed prompt quoting one, or a lead this
    script does not know), so a miscount shows as a count, never as a silent guess.
    Anything else is typed."""
    t = text.lstrip()
    while t.startswith(REMINDER_MARK):
        end = t.find(REMINDER_END)
        if end < 0:
            return "system reminder"
        t = t[end + len(REMINDER_END):].lstrip()
        if not t:
            return "system reminder"
    rest = next((t[len(lead):] for lead in APP_LEADS if t.startswith(lead)), t)
    tagged = False
    for kind, marks in (("peer message", (PEER_MARK,)), ("app event", APP_MARKS)):
        for m in marks:
            if rest.startswith(m):
                return kind
            tagged = tagged or m in t
    return "ambiguous" if tagged else "typed"


# origin.kind, else turnOrigin, as stored in November 2026 (the shapes probe on #263).
SOURCE_KINDS = {"human": "typed", "peer": "peer message", "task-notification": "app event",
                "task_notification": "app event", "plugin": "plugin", "system": "system"}


def source_kind(o: dict) -> str | None:
    """The opener kind a user record's own fields name, or None when it has none."""
    org = o.get("origin")
    k = org.get("kind") if isinstance(org, dict) else None
    if not isinstance(k, str):
        k = o.get("turnOrigin")
    if not isinstance(k, str):
        return None
    return SOURCE_KINDS.get(k, "other source")


def peer_body(text: str) -> str | None:
    """A peer message's text from its tag on, so one stored twice can be matched.
    Compared only, never printed."""
    pos = text.find(PEER_MARK)
    # line endings and runs of whitespace are set aside, so a copy stored with other
    # spacing still matches (F4 of the re-check on PR #308)
    return " ".join(text[pos:].split()) if pos >= 0 else None


def is_queued_peer(att: dict) -> bool:
    """A queued command holding a peer message: the tag opens its prompt."""
    p = att.get("prompt")
    return att.get("type") == "queued_command" and isinstance(p, str) and p.lstrip().startswith(PEER_MARK)


def size(c) -> int:
    if isinstance(c, str):
        return len(c)
    if isinstance(c, list):
        return sum(size(x.get("text") or x.get("content") or "") if isinstance(x, dict) else len(str(x))
                   for x in c)
    return 0 if c is None else len(str(c))


def file_ext(inp: dict) -> str:
    p = inp.get("file_path") or inp.get("notebook_path")
    if not isinstance(p, str):
        return ""
    ext = os.path.splitext(p)[1].lower()
    return known(ext, KNOWN_EXTS) if ext else ""


def note_attachment(s: Session, a: dict) -> None:
    k = a.get("type")
    if k == "skill_listing":
        s.attach["skill listing"] = max(s.attach["skill listing"], len(str(a.get("content", ""))))
    elif k == "prompt_snapshot":
        s.attach["system prompt"] = max(s.attach["system prompt"], len(str(a.get("systemPrompt", ""))))
    elif k == "agent_listing_delta":
        s.attach["agent type listing"] += len(json.dumps(a.get("addedLines")))
    elif k == "deferred_tools_delta":
        s.attach["deferred tool names"] += len(json.dumps(a.get("addedLines")))
    elif k == "mcp_instructions_delta":
        s.attach["MCP server instructions"] += len(json.dumps(a.get("addedBlocks")))
    elif k == "nested_memory":
        s.attach["nested memory files"] += len(str(a.get("content", "")))
    elif k == "instructions":
        s.attach["instruction files"] += len(json.dumps(a.get("files")))
    elif k == "hook_success":
        s.attach["hook output"] += len(str(a.get("content", "")))


def read_session(path: str, sidechain: bool = False) -> Session:
    """One transcript file. Replies are deduplicated within the file only."""
    s = Session(path)
    by_id: dict[str, Reply | None] = {}
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            try:
                o = json.loads(line)
            except ValueError:
                s.bad_lines += 1
                continue
            if not isinstance(o, dict):
                s.bad_lines += 1
                continue
            t = o.get("type")
            s.kinds[t] += 1
            if t in ("custom-title", "agent-name"):
                for k in ("customTitle", "title", "agentName"):
                    if isinstance(o.get(k), str):
                        s.title = o[k]
            if isinstance(o.get("agentSetting"), str):
                s.agent = o["agentSetting"]
            if o.get("isSidechain") and not sidechain:
                continue
            msg = o.get("message") if isinstance(o.get("message"), dict) else {}
            ts = o.get("timestamp") if isinstance(o.get("timestamp"), str) else ""
            if t == "assistant":
                read_reply(s, by_id, o, msg, ts)
            elif t == "user":
                read_user(s, o, msg, ts)
            elif t == "system" and o.get("subtype") == "compact_boundary":
                md = o.get("compactMetadata") if isinstance(o.get("compactMetadata"), dict) else {}
                pre = md.get("preTokens") or md.get("pre_tokens")
                key = o.get("uuid") or f"{ts}|{md.get('trigger')}|{pre}"
                s.compacts.append(Compact(ts, md.get("trigger"), pre, md.get("postTokens"),
                                          md.get("durationMs"), len(s.replies), sorted(md), str(key)))
                s.events.append(("record", "compact_boundary", ts))
            elif t == "derived-from":
                note_derived(s, o)
            elif t == "attachment":
                if isinstance(o.get("attachment"), dict):
                    note_attachment(s, o["attachment"])
                    if is_queued_peer(o["attachment"]):
                        s.queued_peers += 1
                        s.queued_bodies.append(peer_body(o["attachment"]["prompt"]))
            elif t == "api-request-shape":
                if s.shape is None:
                    s.shape = o.get("shape")
            elif t not in QUIET_RECORDS:
                s.events.append(("record", str(t), ts))
    return s


def note_derived(s: Session, o: dict) -> None:
    """The desktop app leaves no /clear command in the file a clear opens. It writes a
    `derived-from` record at the file's head instead: the sessions the file comes from, each
    with the way it came (`via`: clear, compact, launch). One before the first reply with any
    session that came by a clear, wherever it stands in the list (a launch can follow it), is the
    file's beginning by a clear. The same record is repeated further down the file and is ignored
    there; a copy keeps its parent's session id, which with the clear's own session id is the key
    that makes a clear count once."""
    if s.replies:
        return
    sessions = o.get("sessions")
    clears = [x for x in sessions if isinstance(x, dict) and x.get("via") == "clear"] \
        if isinstance(sessions, list) else []
    if clears:
        s.began_clear = True
        s.clear_key = f"derived|{o.get('sessionId')}|{clears[-1].get('id')}"


def read_reply(s: Session, by_id: dict, o: dict, msg: dict, ts: str) -> None:
    mid = msg.get("id") or o.get("uuid")
    if not mid:
        return
    if mid not in by_id:
        u = msg.get("usage")
        if not isinstance(u, dict):
            return
        model = msg.get("model") or "?"
        if model == SYNTHETIC:
            by_id[mid] = None
            return
        cc = u.get("cache_creation") if isinstance(u.get("cache_creation"), dict) else {}
        r = Reply(mid, ts, model, num(u, "input_tokens"), num(u, "cache_creation_input_tokens"),
                  num(u, "cache_read_input_tokens"), num(u, "output_tokens"), len(s.openers),
                  peers_before=s.queued_peers, cw1h=num(cc, "ephemeral_1h_input_tokens"),
                  cw5m=num(cc, "ephemeral_5m_input_tokens"))
        s.queued_peers = 0
        s.queued_bodies = []
        by_id[mid] = r
        s.replies.append(r)
        s.events.append(("reply", r))
    r = by_id[mid]
    if r is None:
        return
    if msg.get("stop_reason"):
        r.stop = msg["stop_reason"]
    c = msg.get("content")
    for x in c if isinstance(c, list) else []:
        if isinstance(x, dict) and x.get("type") == TOOL_USE:
            inp = x.get("input") if isinstance(x.get("input"), dict) else {}
            detail = inp.get("command") or inp.get("subagent_type") or ""
            path = inp.get("file_path") or inp.get("notebook_path") or ""
            r.calls.append(Call(str(x.get("name") or "?"), str(detail), file_ext(inp), str(x.get("id") or ""),
                                path if isinstance(path, str) else ""))


def read_user(s: Session, o: dict, msg: dict, ts: str) -> None:
    c = msg.get("content")
    meta = bool(o.get("isMeta"))
    if o.get("isCompactSummary"):
        if s.compacts:
            s.compacts[-1].summary_chars = len(c if isinstance(c, str) else json.dumps(c))
        return
    if isinstance(c, list):
        for x in c:
            if isinstance(x, dict) and x.get("type") == "tool_result":
                s.events.append(("result", str(x.get("tool_use_id") or ""), size(x.get("content"))))
            elif isinstance(x, dict) and x.get("type") == "text" and meta:
                s.events.append(("injected", len(x.get("text") or "")))
    elif isinstance(c, str) and meta:
        s.events.append(("injected", len(c)))
    text = text_of(o)
    if text is None:
        return
    if CLEAR_RE.match(text):
        key = f"command|{o.get('uuid') or ts}"
        if s.replies:
            s.clears.append((len(s.replies), key))
        else:
            s.began_clear = True
            s.clear_key = s.clear_key or key
    # the record's own source field first (step 3 of #263); its text only when it has none
    kind = source_kind(o) or opener_kind(text)
    s.events.append(("user", kind, meta, len(text), ts))
    if meta and kind != "peer message":
        return  # a meta record is injected text, unless it is a peer message
    body = peer_body(text) if kind == "peer message" else None
    if body is not None and body in s.queued_bodies:
        s.queued_bodies.remove(body)  # the same message, queued and stored again before the next reply
        return
    s.openers.append(kind)


def scan(store: str) -> list[Session]:
    """Every session file of the store, with one seen-set of message ids for all of
    them, and one of compact records: a copied history copies its compacts too."""
    seen: set[str] = set()
    seen_compacts: set[str] = set()
    seen_clears: set[str] = set()
    out = []
    for slug in sorted(os.listdir(store)):
        folder = os.path.join(store, slug)
        if not os.path.isdir(folder):
            continue
        for f in sorted(os.listdir(folder)):
            path = os.path.join(folder, f)
            if not f.endswith(".jsonl") or not os.path.isfile(path):
                continue
            s = read_session(path)
            s.slug, s.sid = slug, f[: -len(".jsonl")]
            mark(s.replies, seen)
            for cp in s.compacts:
                cp.counted = cp.key not in seen_compacts
                seen_compacts.add(cp.key)
            # a clear is counted once too: a forked or resumed copy carries its parent's
            if s.began_clear:
                s.began_clear = s.clear_key not in seen_clears
                seen_clears.add(s.clear_key)
            fresh = []
            for at, k in s.clears:
                if k not in seen_clears:
                    fresh.append((at, k))
                seen_clears.add(k)
            s.clears = fresh
            sub_dir = os.path.join(folder, s.sid)
            for p in sorted(glob.glob(os.path.join(glob.escape(sub_dir), "**", "*.jsonl"), recursive=True)):
                sub = read_session(p, sidechain=True)
                mark(sub.replies, seen)
                s.subagents.append(sub)
            out.append(s)
    return out


def mark(replies: list[Reply], seen: set[str]) -> None:
    for r in replies:
        r.counted = r.mid not in seen
        seen.add(r.mid)


# ---- rules ----------------------------------------------------------------


def role_rule(text: str) -> tuple[str, str, re.Pattern]:
    role, sep, rest = text.partition("=")
    kind, sep2, rx = rest.partition(":")
    if not sep or not sep2 or not role.strip() or kind not in ("title", "agent", "slug") or not rx:
        raise argparse.ArgumentTypeError("expected ROLE=KIND:REGEX with KIND title, agent or slug")
    try:
        return role.strip(), kind, re.compile(rx, re.I)
    except re.error as exc:
        raise argparse.ArgumentTypeError(f"bad regex: {exc}") from None


def tag_rule(text: str) -> tuple[str, re.Pattern]:
    name, sep, rx = text.partition("=")
    if not sep or not name.strip() or not rx:
        raise argparse.ArgumentTypeError("expected NAME=REGEX")
    if name.strip() in (START_UP, MESSAGE_IN, UNTAGGED):
        raise argparse.ArgumentTypeError(f"{name.strip()} is a built-in tag")
    try:
        return name.strip(), re.compile(rx)
    except re.error as exc:
        raise argparse.ArgumentTypeError(f"bad regex: {exc}") from None


def role_of(s: Session, rules) -> str:
    for role, kind, rx in rules:
        value = {"title": s.title, "agent": s.agent, "slug": s.slug}[kind]
        if value and rx.search(value):
            return role
    return "other"


def startup_cut(replies: list[Reply]) -> tuple[list[Reply], bool]:
    """Method point 2: up to and including the first reply whose stop reason ends the turn."""
    for k, r in enumerate(replies):
        if r.stop and r.stop != TOOL_USE:
            return replies[: k + 1], True
    return list(replies), False


def tag_of(r: Reply, rules) -> str | None:
    for name, rx in rules:
        if any(rx.search(f"{c.name} {c.detail}") for c in r.calls):
            return name
    return None


def tag_replies(s: Session, replies: list[Reply], rules) -> list[str]:
    """One tag per reply: start-up, a rule's tag, message in (the first reply after a
    peer message queued inside a running turn), the tag carried from the reply before
    it in the same turn, message in (a turn a peer message opened), or untagged."""
    start, _ = startup_cut(replies)
    tags: list[str] = []
    for k, r in enumerate(replies):
        if k < len(start):
            tags.append(START_UP)
            continue
        tag = tag_of(r, rules)
        if tag is None and r.after_peer:
            tag = MESSAGE_IN
        if tag is None and k > len(start) and replies[k - 1].turn == r.turn and tags[-1] != UNTAGGED:
            tag = tags[-1]
        if tag is None and s.opener_of(r) == "peer message":
            tag = MESSAGE_IN
        tags.append(tag or UNTAGGED)
    return tags


def seconds(ts: str) -> float | None:
    try:
        return datetime.fromisoformat(ts.replace("Z", "+00:00")).timestamp()
    except ValueError:
        return None


# ---- helpers ----------------------------------------------------------------


def known(v, words: frozenset, label: str = "other") -> str:
    """A value read from the store prints only when it is a word the store was seen to
    hold (#312), else as one fixed label. Counts keyed by what this returns still count it."""
    return v if isinstance(v, str) and v in words else label


def trigger_word(t) -> str:
    return "None" if t is None else known(t, KNOWN_TRIGGERS)


def count_of(v) -> str:
    """A number prints as it is, a float rounded to a whole number; anything else stored in
    its place is not printed."""
    if isinstance(v, bool):
        return "?"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float) and v == v and abs(v) != float("inf"):
        return str(round(v))
    return "None" if v is None else "?"


def short_model(m: str | None) -> str:
    """None (a session with no counted reply) prints as the mark; a model read from the store
    prints only when it has the shape of a model name (#402), so the mark's own text stored as
    a model prints other."""
    if m is None:
        return NO_REPLIES
    if isinstance(m, str) and MODEL_RE.fullmatch(m):
        return m[len("claude-"):]
    return "other"


def med(xs) -> float:
    return statistics.median(xs) if xs else 0


def pct(a: float, b: float) -> str:
    return f"{a / b:.0%}" if b else "-"


def within(ts: str, lo: str, hi: str) -> bool:
    """A UTC timestamp against a window whose bounds are a date or a date and a minute; a
    bound is compared at its own length, so a date bound is by the day and both are inclusive."""
    return bool(ts) and lo <= ts[:len(lo)] and ts[:len(hi)] <= hi


def in_window(store: str, lo: str, hi: str, rules) -> list[tuple[int, Session, str]]:
    rows = []
    for s in scan(store):
        c = s.counted()
        if c and within(c[0].ts, lo, hi):
            rows.append((len(rows) + 1, s, role_of(s, rules)))
    return rows


def label(idx: int, s: Session) -> str:
    return f"#{idx:<3} {s.sid[:8]}"


# ---- subcommands -------------------------------------------------------------


def cmd_baseline(a) -> None:
    agg: dict = collections.defaultdict(collections.Counter)
    days: dict = collections.defaultdict(set)
    rows = in_window(a.store, a.lo, a.hi, a.roles)
    for _, s, role in rows:
        for r in s.counted():
            k = (role, short_model(r.model))
            agg[k]["eq"] += r.eq
            agg[k]["cr"] += r.parts()[2]
            agg[k]["n"] += 1
        k = (role, short_model(s.main_model()))
        agg[k]["sessions"] += 1
        agg[k]["compacts"] += sum(cp.counted for cp in s.compacts)
        days[k] |= {r.ts[:10] for r in s.counted()}
    print(f"window: sessions whose first reply is {a.lo}..{a.hi}; session files counted: {len(rows)}; "
          "subagent usage not included")
    print("role        model             sessions compacts replies activeDays replies/day  inEq(M) "
          "cacheReadShare inEq/reply(k)")
    tot = 0.0
    for (role, model), c in sorted(agg.items()):
        nd = len(days[(role, model)]) or 1
        tot += c["eq"]
        print(f"{role:11} {model:17} {c['sessions']:8} {c['compacts']:8} {c['n']:7} {nd:10} "
              f"{c['n'] / nd:11.0f} {c['eq'] / 1e6:8.1f} {pct(c['cr'], c['eq']):>14} "
              f"{(c['eq'] / c['n'] / 1000 if c['n'] else 0):13.0f}")
    print(f"total inEq: {tot / 1e6:.1f}M")


def cmd_ledger(a) -> None:
    rows = in_window(a.store, a.lo, a.hi, a.roles)
    print(f"window: sessions whose first reply is {a.lo}..{a.hi}; sessions: {len(rows)}")
    by_model: dict = collections.defaultdict(collections.Counter)
    by_rm: dict = collections.defaultdict(collections.Counter)
    sess_rm: dict = collections.defaultdict(set)
    per = []
    left_out = 0
    by_day: collections.Counter = collections.Counter()
    for idx, s, role in rows:
        sub = [r for x in s.subagents for r in x.counted()]
        c = s.counted()
        # a reply of an unweighed model costs 0 here, as in the by-model rows: the session stays
        # in the top list (marked) and the day totals, which add up to those rows, and leaves
        # only the builders' median, which a cost of 0 would pull down
        partial = not all(r.weighed() for r in c)
        left_out += partial
        total = sum(r.eq for r in c)
        per.append((total, idx, s, role, sum(r.eq for r in sub), max((r.ctx for r in c), default=0), partial))
        by_day[c[-1].ts[:10]] += total
        for r in c:
            for d in (by_model[short_model(r.model)], by_rm[(role, short_model(r.model))]):
                d["n"] += 1
                d["in"] += r.inp
                d["cw"] += r.cw
                d["cr"] += r.cr
                d["out"] += r.out
                d["eq"] += r.eq
                for key, v in zip(("in_eq", "cw_eq", "cr_eq", "out_eq"), r.parts()):
                    d[key] += v
            sess_rm[(role, short_model(r.model))].add(idx)
        for r in sub:
            by_rm[(role, "subagents")]["n"] += 1
            by_rm[(role, "subagents")]["eq"] += r.eq
            sess_rm[(role, "subagents")].add(idx)
    M = 1e6
    if left_out:
        print(f"sessions with a reply of a model with no known weights: {left_out}; left out of the "
              "builders median only. They stay in the top list (marked partial), the day totals and the "
              "rows below, where those replies cost 0")
    print("\n== by model (millions; main sessions only) ==")
    for m, d in sorted(by_model.items(), key=lambda x: -x[1]["eq"]):
        print(f"{m:24} replies={d['n']:6} in={d['in'] / M:7.2f} cacheWrite={d['cw'] / M:8.2f} "
              f"cacheRead={d['cr'] / M:9.2f} out={d['out'] / M:6.2f} inEq={d['eq'] / M:8.1f}")
    print("\n== by role and model (inEq millions; share by part; subagents summed apart) ==")
    for (role, m), d in sorted(by_rm.items(), key=lambda x: -x[1]["eq"]):
        e = d["eq"]
        parts = "" if m == "subagents" else (
            f" cacheRead={pct(d['cr_eq'], e):>4} cacheWrite={pct(d['cw_eq'], e):>4} "
            f"out={pct(d['out_eq'], e):>4} in={pct(d['in_eq'], e):>4}")
        print(f"{role:12} {m:20} sessions={len(sess_rm[(role, m)]):3} replies={d['n']:6} "
              f"inEq={e / M:8.1f}{parts} perReply={e / max(d['n'], 1) / 1000:6.1f}k")
    print(f"\n== top {a.top} sessions by inEq ==")
    for total, idx, s, role, sub, maxctx, partial in sorted(per, key=lambda x: -x[0])[: a.top]:
        c = s.counted()
        print(f"{label(idx, s)} {role:12} {short_model(s.main_model())[:18]:18} replies={len(c):5} "
              f"inEq={total / M:7.1f} subagentEq={sub / M:5.1f} maxCtx={maxctx / 1000:5.0f}k "
              f"{c[0].ts[5:16]} -> {c[-1].ts[5:16]}" + (" partial" if partial else ""))
    b = sorted(x[0] / M for x in per if x[3] == "builder" and not x[6])
    if b:
        print("\n== builders: inEq per session (millions) ==")
        print(f"n={len(b)} min={b[0]:.1f} median={med(b):.1f} p90={b[int(len(b) * 0.9)]:.1f} "
              f"max={b[-1]:.1f} total={sum(b):.1f}")
    print("\n== by day of the session's last reply (UTC), inEq millions ==")
    for d in sorted(by_day):
        print(f"{d} {by_day[d] / M:8.1f}")


def cmd_startup(a) -> None:
    rows = in_window(a.store, a.lo, a.hi, a.roles)
    found: dict = collections.defaultdict(list)
    for idx, s, role in rows:
        c = s.counted()
        start, ended = startup_cut(c)
        found[role].append({
            "idx": idx, "s": s, "first": c[0].ctx, "end": start[-1].ctx + start[-1].out,
            "n": len(start), "eq": sum(r.eq for r in start), "tot": sum(r.eq for r in c),
            "openers": len(s.openers), "ended": ended, "day": c[0].ts[:10],
            "ok": all(r.weighed() for r in c),
        })
    print(f"window: sessions whose first reply is {a.lo}..{a.hi}")
    left_out = sum(not y["ok"] for x in found.values() for y in x)
    if left_out:
        print(f"sessions left out of the cost medians: {left_out} (a reply of a model with no known weights)")
    print("start-up turn: first reply up to and including the first reply whose stop reason "
          "ends the turn (not tool_use)")
    print("role         sessions ctxAtFirstReply ctxAfterStartUp startUpReplies startUp(k inEq) "
          "shareOfSession openers/session noEndingReply  (medians)")
    for role in sorted(found):
        x = found[role]
        print(f"{role:12} {len(x):8} {med([y['first'] for y in x]) / 1000:14.0f}k "
              f"{med([y['end'] for y in x]) / 1000:14.0f}k {med([y['n'] for y in x]):14.0f} "
              f"{med([y['eq'] for y in x if y['ok']]) / 1000:15.0f} "
              f"{med([y['eq'] / y['tot'] for y in x if y['ok'] and y['tot']]):14.0%} "
              f"{med([y['openers'] for y in x]):15.0f} {sum(not y['ended'] for y in x):13}")
    if a.sessions:
        for role in sorted(found):
            print(f"\n-- {role} sessions --")
            for y in sorted(found[role], key=lambda y: (y["day"], y["idx"])):
                print(f"{y['day']} {label(y['idx'], y['s'])} {short_model(y['s'].main_model())[:12]:12} "
                      f"first={y['first'] / 1000:4.0f}k afterStartUp={y['end'] / 1000:4.0f}k "
                      f"startUpReplies={y['n']:3} "
                      + (f"startUp={y['eq'] / 1000:5.0f}k session={y['tot'] / 1e6:5.1f}M" if y["ok"]
                         else "startUp=  n/a session=  n/a")
                      + f" replies={len(y['s'].counted()):4} "
                      f"ended={'yes' if y['ended'] else 'no'}")


def cmd_tags(a) -> None:
    rows = in_window(a.store, a.lo, a.hi, a.roles)
    names = [START_UP] + [n for n, _ in a.tags] + [MESSAGE_IN, UNTAGGED]
    acc: dict = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
    for _, s, role in rows:
        if a.only and role not in a.only:
            continue
        c = s.counted()
        x = acc[role]
        x["all"]["sessions"] += 1
        # counted once: a turn counts by its counted replies, so a copied history adds none
        x["openers"].update(s.openers[t - 1] for t in {r.turn for r in c if r.turn > 0})
        x["all"]["peer_mid"] += sum(r.peers_before for r in c)
        prev_t = None
        for k, (r, tag) in enumerate(zip(c, tag_replies(s, c, a.tags))):
            x[tag]["n"] += 1
            x[tag]["eq"] += r.eq
            x["all"]["n"] += 1
            x["all"]["eq"] += r.eq
            t = seconds(r.ts)
            if t is not None and prev_t is not None and t - prev_t > a.idle_gap:
                x["idle"]["n"] += 1
                x["idle"]["eq"] += r.eq
                x["idle"]["cw"] += r.parts()[1]
            prev_t = t if t is not None else prev_t
            ncalls = len(r.calls)
            x["calls"][min(ncalls, 2)] += 1
            if k and ncalls == 1 and len(c[k - 1].calls) == 1 and c[k - 1].turn == r.turn:
                x["follow"]["n"] += 1
                x["follow"]["cr"] += r.parts()[2]
        for sub in s.subagents:
            x["sub"]["files"] += 1
            for r in sub.counted():
                x["sub"]["n"] += 1
                x["sub"]["eq"] += r.eq
    M = 1e6
    print(f"window: sessions whose first reply is {a.lo}..{a.hi}; idle gap {a.idle_gap:.0f}s")
    print("each reply has one tag: start-up, the first rule its own tool calls match, the tag of the "
          "reply before it in the same turn, message in, or untagged")
    for role in sorted(acc):
        x = acc[role]
        e = x["all"]["eq"]
        print(f"\n== {role}: sessions={x['all']['sessions']} replies={x['all']['n']} inEq={e / M:.2f}M ==")
        print("tag            replies  inEq(M)  share")
        for n in names:
            print(f"{n:14} {x[n]['n']:7} {x[n]['eq'] / M:8.2f} {pct(x[n]['eq'], e):>6}")
        print(f"untagged share of inEq: {pct(x[UNTAGGED]['eq'], e)}")
        print("turns opened by: " + " ".join(
            f"{k.replace(' ', '-')}={x['openers'][k]}" for k in OPENER_KINDS)
            + f"; peer messages inside a running turn={x['all']['peer_mid']}")
        print(f"idle re-reads (reply after a gap > {a.idle_gap:.0f}s): replies={x['idle']['n']} "
              f"inEq={x['idle']['eq'] / M:.2f}M share={pct(x['idle']['eq'], e)} "
              f"of which cacheWrite={x['idle']['cw'] / M:.2f}M")
        print(f"tool calls per reply: none={x['calls'][0]} one={x['calls'][1]} more={x['calls'][2]}; "
              f"one-call replies right after a one-call reply in the same turn={x['follow']['n']}, "
              f"their cacheRead inEq={x['follow']['cr'] / M:.2f}M (upper bound of what batching saves)")
        print(f"subagents, apart: files={x['sub']['files']} replies={x['sub']['n']} "
              f"inEq={x['sub']['eq'] / M:.2f}M")


# ---- split, bands and lives (#454) ----------------------------------------------------

PARTS = ("start-up", "work", "wind-down")
IDLE_CAP = 300.0  # seconds: a wait of up to five minutes is active time
DEFAULT_ALARM = 215_000
BAND_EDGES = (100_000, 215_000, 300_000, 360_000)
BAND_LABELS = ((f"<{BAND_EDGES[0] // 1000}k",)
               + tuple(f"{lo // 1000}-{hi // 1000}k" for lo, hi in zip(BAND_EDGES, BAND_EDGES[1:]))
               + (f">={BAND_EDGES[-1] // 1000}k",))
FILE_TOOLS = frozenset({"Write", "Edit", "MultiEdit", "NotebookEdit"})
SHELL_TOOLS = frozenset({"Bash", "PowerShell"})
# A shell command is read after its comments, quoted strings and here-document bodies are set
# aside, so a `>` or a verb inside them (a jq filter, a commit message, a pasted script, an
# apostrophe in a comment) is not an act. Two things in quotes still run and are kept: a command
# substitution `$(...)` inside double quotes, and a script by its path in quotes.
# A here-document: its opening line and what follows its end stay; only the body and the end
# marker go.
HEREDOC_RE = re.compile(r"(<<-?\s*(['\"]?)(\w+)\2[^\n]*\n)(?:.*?\n)?[ \t]*\3[ \t]*(?=\n|$)", re.S)
KEPT_QUOTED_RE = re.compile(r"[\w./\\:~${}-]+|.*[\\/](?:dispatch\.ps1|resume_plain\.ps1|closeout\.py)")


def _quoted(cmd: str, i: int, quote: str, ps: bool, out: list) -> int:
    """cmd[i] is the first character inside a quoted string. Appends what runs or is kept, and
    returns the index after the closing quote. In double quotes a backslash escapes (a backtick
    in PowerShell); `$(...)` is a command that runs."""
    n = len(cmd)
    start = i
    esc = "`" if ps else "\\"
    kept: list[str] = []
    while i < n and cmd[i] != quote:
        if quote == '"' and cmd[i] == esc:
            i += 2
        elif quote == '"' and cmd.startswith("$(", i):
            sub: list[str] = []
            i = _walk(cmd, i + 2, ps, sub, True)
            kept.append(" ; " + "".join(sub) + " ; ")
        else:
            i += 1
    text = cmd[start:i]
    if KEPT_QUOTED_RE.fullmatch(text):
        out.append(f" {text} ")
    else:
        out.append('""' + "".join(kept))
    return i + 1


def _walk(cmd: str, i: int, ps: bool, out: list, nested: bool) -> int:
    n = len(cmd)
    depth = 0
    while i < n:
        c = cmd[i]
        if c == "#" and (i == 0 or cmd[i - 1] in " \t\n;&|("):
            j = cmd.find("\n", i)
            i = n if j < 0 else j
            continue
        if c in "'\"":
            i = _quoted(cmd, i + 1, c, ps, out)
            continue
        if nested and c == ")" and depth == 0:
            return i + 1
        depth += (c == "(") - (c == ")" and depth > 0)
        out.append(c)
        i += 1
    return i


def mask_command(cmd: str, ps: bool = False) -> str:
    out: list[str] = []
    _walk(HEREDOC_RE.sub(r"\1", cmd), 0, ps, out, False)
    return "".join(out)
GIT = r"\bgit(?:\s+(?:-[cC]\s+\S+|--[\w-]+(?:=\S+)?))*\s+"
# A command that changes something. Reads (git status, log, diff, show, fetch, merge-base,
# stash list, tag --list, worktree list; gh view, list, checks) are not acts; a redirect to
# /dev/null is not a write.
ACT_CMD_RE = re.compile(
    GIT + r"(?:add|commit|push|pull|merge(?![\w-])|rm|mv|restore|reset|rebase|checkout|switch"
    r"|stash(?!\s+(?:list|show)\b)|worktree\s+(?:add|remove)|cherry-pick|revert|apply"
    r"|tag\s+(?!-l\b|--list\b)\S)"
    r"|\bgh\s+\S+\s+(?:create|comment|edit|merge|close|reopen|review|ready|delete|lock|unlock|rerun|run)\b"
    r"|(?:^|[;&|(\n]|\bthen\b|\bdo\b|\belse\b)\s*(?:rm|mv|cp|mkdir|touch|tee)\s"
    r"|(?<![0-9&>=-])>{1,2}\s*(?!/dev/null|\$null|nul\b)[^\s&|>]"
    r"|(?i:\b(?:Set-Content|Add-Content|Out-File|Clear-Content|Remove-Item|Copy-Item|Move-Item|New-Item"
    r"|Rename-Item)\b)"
    r"|\b(?:dispatch\.ps1|resume_plain\.ps1|closeout\.py|claude\s+rm)\b")
# git add and git commit stay in the working tree: alone they are an act, but not one that ends
# a run of state saves, like the message that hands the session over.
LOCAL_GIT_RE = re.compile(GIT + r"(?:add|commit)\b")
# A state save: a state file written, or a changing command that names a state branch or file,
# or that runs in a state worktree.
SAVE_PATH_RE = re.compile(r"(?:^|[\\/])(?:PLANNER|MANAGER|CONSULTANT|ASSISTANT)\.md$")
SAVE_CMD_RE = re.compile(r"(?<![\w-])state/[\w.-]+|(?:PLANNER|MANAGER|CONSULTANT|ASSISTANT)\.md|planner-state")
SAVE_TREE_RE = re.compile(r"\s-C\s+[\"']?[^\s\"']*(?:planner|manager|consultant|assistant)-state")


# The rest of the prep (#463) is of the closing kind too: a comment, edit or create on an issue or
# a PR, and a write into a session's scratchpad, a memory folder, a start-lines folder or the queue.
GH_CLOSING_RE = re.compile(r"\bgh\s+(?:issue|pr)\s+(?:comment|edit|create)\b")
SCRATCH_RE = re.compile(r"[\\/]scratchpad(?:[\\/]|$)")
PREP_PATH_RE = re.compile(r"[\\/](?:scratchpad|memory|start-lines)[\\/]|(?:^|[\\/])NEEDS-OWNER\.md$")
SHELL_SEP_RE = re.compile(r"[;&|\n]")
# Only these can be a scratchpad write; any other match (git, gh merge, rm, a script) is an act.
WRITE_VERB_RE = re.compile(
    r"(?<![\w-])(cp|mkdir|touch|tee|Set-Content|Add-Content|Out-File|Clear-Content|New-Item|Copy-Item)(?![\w-])", re.I)
CMDLET_PATH_RE = re.compile(r"(?:^|\s)-(?:Path|FilePath|LiteralPath)\s+(\S+)", re.I)
CMDLET_DEST_RE = re.compile(r"(?:^|\s)-Destination\s+(\S+)", re.I)
REDIRECT_WORD_RE = re.compile(r"\d*[<>]")
BASH_ASSIGN_RE = re.compile(r"(?:^|[;&|\n])[ \t]*(\w+)=[ \t]*([^\s;&|]+)")
PS_ASSIGN_RE = re.compile(r"\$(\w+)[ \t]*=[ \t]*([^\s;&|]+)")


def scratch_vars(masked: str) -> list[str]:
    """Names of variables the command sets to a path in the scratchpad."""
    return [n for rx in (BASH_ASSIGN_RE, PS_ASSIGN_RE) for n, v in rx.findall(masked) if SCRATCH_RE.search(v)]


def in_scratch(word: str, names: list[str]) -> bool:
    w = word.strip("\"'")
    return bool(SCRATCH_RE.search(w) or (names and re.search(r"\$\{?(?:%s)\}?(?!\w)" % "|".join(names), w, re.I)))


def closing_act(masked: str, m: re.Match, names: list[str]) -> bool:
    """Whether one changing-command match is of the closing kind: a gh comment, edit or create,
    or a write whose own target is in the scratchpad, by its path or by a variable that holds it.
    The target of a redirect is the word after it; of cp, the last word; of a cmdlet, its -Path
    (its -Destination for Copy-Item) or first word; of mkdir, touch and tee, every word."""
    if GH_CLOSING_RE.match(masked, m.start()):
        return True
    if m.group().lstrip(";&|( \t\n").startswith(">"):
        target = masked[m.start():].lstrip(">").split(None, 1)
        return bool(target) and in_scratch(target[0], names)
    v = WRITE_VERB_RE.search(m.group())
    if not v:
        return False
    verb = v.group(1).lower()
    tail = SHELL_SEP_RE.split(masked[m.end():], 1)[0]
    if verb.endswith(("-content", "-file", "-item")):
        named = (CMDLET_DEST_RE if verb == "copy-item" else CMDLET_PATH_RE).search(tail)
        if named:
            return in_scratch(named.group(1), names)
        first = next((w for w in tail.split() if not w.startswith("-")), None)
        return verb != "copy-item" and first is not None and in_scratch(first, names)
    args = [w for w in tail.split() if not w.startswith("-") and not REDIRECT_WORD_RE.match(w)]
    if not args or (verb == "cp" and len(args) < 2):
        return False
    return in_scratch(args[-1], names) if verb == "cp" else all(in_scratch(w, names) for w in args)


def shell_kind(cmd: str, ps: bool = False) -> str | None:
    masked = mask_command(cmd, ps)
    rest = LOCAL_GIT_RE.sub(" ", masked)
    hits = list(ACT_CMD_RE.finditer(rest))
    names = scratch_vars(rest)
    if any(not closing_act(rest, m, names) for m in hits):
        kind = "act"
    elif hits or LOCAL_GIT_RE.search(masked):
        kind = "closing"
    else:
        return None
    return "save" if SAVE_CMD_RE.search(masked) or SAVE_TREE_RE.search(cmd) else kind


def call_kind(c: Call) -> str | None:
    """"save", "act", "closing" or None for one tool call. A closing act is a message to
    another session, a local git add or commit, or any other act of the prep (#463)."""
    if c.name in FILE_TOOLS:
        if SAVE_PATH_RE.search(c.path):
            return "save"
        return "closing" if PREP_PATH_RE.search(c.path) else "act"
    if c.name == "SendMessage":
        return "closing"
    if c.name == "AskUserQuestion":
        return "act"
    if c.name in SHELL_TOOLS:
        return shell_kind(c.detail, c.name == "PowerShell")
    return None


def reply_kind(r: Reply) -> str | None:
    """"act" when any call is an act that is neither a state save nor a closing one, else
    "save" when one is a state save, else "closing", else None."""
    kinds = {call_kind(c) for c in r.calls}
    for k in ("act", "save", "closing"):
        if k in kinds:
            return k
    return None


def split_labels(reps: list[Reply], alarm: int) -> tuple[list[str], list[str]]:
    """The part of each reply of one stretch, in both definitions of wind-down: from the
    alarm on, and the last run of state saves only. Start-up is up to and including the
    first act, and wins where the alarm falls inside it."""
    n = len(reps)
    kinds = [reply_kind(r) for r in reps]
    first = next((k for k, x in enumerate(kinds) if x), None)
    cut = n if first is None else first + 1
    hit = next((k for k, r in enumerate(reps) if r.ctx >= alarm), None)
    by_alarm = n if hit is None else max(hit, cut)
    last_act = max((k for k, x in enumerate(kinds) if x == "act"), default=-1)
    by_saves = next((k for k in range(max(last_act + 1, cut), n) if kinds[k] == "save"), n)

    def label(wind: int) -> list[str]:
        return [PARTS[0] if k < cut else PARTS[2] if k >= wind else PARTS[1] for k in range(n)]
    return label(by_alarm), label(by_saves)


def part_totals(reps: list[Reply], labels: list[str]) -> dict:
    """Per part: requests (n), active minutes (min), output tokens (out), cost. A gap of five
    minutes or less before a reply is active time, put in that reply's part."""
    tot = {p: collections.Counter() for p in PARTS}
    prev = None
    for r, lab in zip(reps, labels):
        t = seconds(r.ts)
        x = tot[lab]
        x["n"] += 1
        x["out"] += r.out
        x["cost"] += r.eq
        if t is not None and prev is not None and 0 <= t - prev <= IDLE_CAP:
            x["min"] += (t - prev) / 60
        prev = t if t is not None else prev
    return tot


def add_totals(dst: dict, src: dict) -> None:
    for p in PARTS:
        dst[p].update(src[p])


def band_of(ctx: int) -> str:
    return BAND_LABELS[bisect.bisect_right(BAND_EDGES, ctx)]


def compact_kind(trigger) -> str:
    return {"auto": "compact by app", "manual": "compact typed"}.get(trigger, "compact other") \
        if isinstance(trigger, str) else "compact other"


BEGAN_KINDS = ("clear", "compact by app", "compact typed", "compact other", "new start")
ENDED_KINDS = ("clear", "compact by app", "compact typed", "compact other", "end of file")


@dataclass
class Stretch:
    began: str
    ended: str
    replies: list[Reply]


def stretches(s: Session) -> list[Stretch]:
    """A session cut at each compact and each /clear inside it into lives, each with its
    counted replies. A stretch with no counted reply (a copy of another file's history) is
    left out."""
    pre = [0]
    for r in s.replies:
        pre.append(pre[-1] + (1 if r.counted else 0))
    cnt = s.counted()
    bounds = [(pre[min(cp.at, len(s.replies))], 0, compact_kind(cp.trigger)) for cp in s.compacts if cp.counted]
    bounds += [(pre[min(at, len(s.replies))], 1, "clear") for at, _ in s.clears]
    out: list[Stretch] = []
    start = 0
    began = "clear" if s.began_clear else "new start"
    for pos, _, kind in sorted(bounds, key=lambda b: (b[0], b[1])):
        if pos > start:
            out.append(Stretch(began, kind, cnt[start:pos]))
            start = pos
        began = kind
    if start < len(cnt):
        out.append(Stretch(began, "end of file", cnt[start:]))
    return out


def new_totals() -> dict:
    return {p: collections.Counter() for p in PARTS}


def totals_cells(tot: dict) -> tuple:
    return tuple(sum(tot[p][k] for p in PARTS) for k in ("n", "min", "out", "cost"))


def cmd_split(a) -> None:
    rows = in_window(a.store, a.lo, a.hi, a.roles)
    defs = (("alarm", f"wind-down: from the alarm on (alarm at {a.alarm} context tokens)"),
            ("saves", "wind-down: the last run of state saves only"))
    roles: dict = {}
    sessions = []
    for idx, s, role in rows:
        R = roles.setdefault(role, {"sessions": 0, "stretches": 0, "noact": 0, "sub": collections.Counter(),
                                    "alarm": new_totals(), "saves": new_totals()})
        R["sessions"] += 1
        S = {"alarm": new_totals(), "saves": new_totals()}
        for st in stretches(s):
            R["stretches"] += 1
            R["noact"] += not any(reply_kind(r) for r in st.replies)
            by_alarm, by_saves = split_labels(st.replies, a.alarm)
            add_totals(S["alarm"], part_totals(st.replies, by_alarm))
            add_totals(S["saves"], part_totals(st.replies, by_saves))
        for key, _ in defs:
            add_totals(R[key], S[key])
        for sub in s.subagents:
            for r in sub.counted():
                R["sub"]["n"] += 1
                R["sub"]["cost"] += r.eq
        sessions.append((idx, s, role, S))
    print(f"window: sessions whose first reply is {a.lo}..{a.hi}; sessions={len(rows)}")
    print("a session is cut at each compact and each /clear inside it into stretches; each stretch into "
          "start-up (to and including the first act), work and wind-down; active minutes are waits of "
          "5 minutes or less")
    for role in sorted(roles):
        R = roles[role]
        print(f"\n== {role}: sessions={R['sessions']} stretches={R['stretches']} "
              f"stretches-with-no-act={R['noact']} ==")
        for key, text in defs:
            n, m, o, c = totals_cells(R[key])
            print(f"-- {text}")
            print("part       requests  share  activeMin  share  outputTokens  share  cost(k units)  share")
            for p in PARTS:
                x = R[key][p]
                print(f"{p:10} {x['n']:8} {pct(x['n'], n):>6} {x['min']:10.1f} {pct(x['min'], m):>6} "
                      f"{x['out']:13} {pct(x['out'], o):>6} {x['cost'] / 1000:14.1f} {pct(x['cost'], c):>6}")
        print(f"subagents, apart (cost not in the parts): replies={R['sub']['n']} "
              f"cost(k units)={R['sub']['cost'] / 1000:.1f}")
    if a.sessions:
        for role in sorted(roles):
            print(f"\n-- {role} sessions: start-up/work/wind-down --")
            for idx, s, r, S in sessions:
                if r != role:
                    continue
                for key, _ in defs:
                    t = S[key]
                    print(f"{label(idx, s)} [{key}] requests=" + "/".join(str(t[p]["n"]) for p in PARTS)
                          + " activeMin=" + "/".join(f"{t[p]['min']:.1f}" for p in PARTS)
                          + " out=" + "/".join(str(t[p]["out"]) for p in PARTS)
                          + " cost(k)=" + "/".join(f"{t[p]['cost'] / 1000:.1f}" for p in PARTS))


def cmd_bands(a) -> None:
    acc: dict = collections.defaultdict(collections.Counter)
    for _, s, role in in_window(a.store, a.lo, a.hi, a.roles):
        for r in s.counted():
            acc[role][band_of(r.ctx)] += 1
    print(f"window: sessions whose first reply is {a.lo}..{a.hi}")
    print("requests by context size (input + cache write + cache read tokens) per role; an edge belongs "
          "to the band above it; subagents not included")
    for role in sorted(acc):
        c = acc[role]
        n = sum(c.values())
        print(f"{role:12} requests={n} " + " ".join(f"{lab}={c[lab]}" for lab in BAND_LABELS))
        print(" " * 12 + " share " + " ".join(f"{lab}={pct(c[lab], n)}" for lab in BAND_LABELS))


def cmd_lives(a) -> None:
    acc: dict = collections.defaultdict(lambda: {"began": collections.Counter(), "ended": collections.Counter()})
    for s in scan(a.store):
        role = role_of(s, a.roles)
        for st in stretches(s):
            if within(st.replies[0].ts, a.lo, a.hi):
                acc[role]["began"][st.began] += 1
                acc[role]["ended"][st.ended] += 1
    print(f"window: lives whose first reply is {a.lo}..{a.hi}")
    print("a life is a stretch of a session: it began by a /clear, a compact by the app (auto), a compact "
          "typed by the owner (manual) or as a new start, and ended by a compact, a /clear inside its "
          "file or the end of its file; a clear that ends a file shows as the next file's start")
    for role in sorted(acc):
        x = acc[role]
        print(f"\n== {role}: lives={sum(x['began'].values())} ==")
        print("began: " + " ".join(f"{k.replace(' ', '-')}={x['began'][k]}" for k in BEGAN_KINDS))
        print("ended: " + " ".join(f"{k.replace(' ', '-')}={x['ended'][k]}" for k in ENDED_KINDS))


def cmd_compacts(a) -> None:
    rows = []
    keys: set[str] = set()
    for s in scan(a.store):
        role = role_of(s, a.roles)
        reps = s.replies
        for cp in s.compacts:
            if not cp.counted or not within(cp.ts, a.lo, a.hi):
                continue
            keys |= set(cp.keys)
            before = [r for r in reps[: cp.at]]
            after = reps[cp.at:]
            nxt = [x.at for x in s.compacts if x.at > cp.at]
            if nxt:
                after = reps[cp.at: nxt[0]]
            rows.append({"role": role, "trigger": cp.trigger, "day": cp.ts[:10],
                         "pre": cp.pre or (before[-1].ctx if before else 0),
                         "post": after[0].ctx if after else None, "sum": cp.summary_chars,
                         "after": len(after)})
    print(f"compacts dated {a.lo}..{a.hi}: {len(rows)}")
    if not rows:
        print("compact records: none found")
        return
    unknown = sum(k not in KNOWN_COMPACT_KEYS for k in keys)
    seen = sorted([k for k in keys if k in KNOWN_COMPACT_KEYS] + ([f"other={unknown}"] if unknown else []))
    print("compactMetadata keys seen:", ", ".join(seen) or "none")
    print("triggers:", dict(collections.Counter(trigger_word(r["trigger"]) for r in rows)))
    print("role         n  preCtx(median) postCtx(median) summaryTok(median) repliesAfter(median) preRange")
    for role in sorted({r["role"] for r in rows}):
        x = [r for r in rows if r["role"] == role and r["post"] is not None]
        if not x:
            continue
        pre = [r["pre"] for r in x]
        print(f"{role:10} {len(x):3} {med(pre) / 1000:14.0f}k {med([r['post'] for r in x]) / 1000:14.0f}k "
              f"{med([r['sum'] for r in x]) / 4 / 1000:17.1f}k {med([r['after'] for r in x]):20.0f} "
              f"{min(pre) / 1000:.0f}k-{max(pre) / 1000:.0f}k")
    print("by day (count):", dict(sorted(collections.Counter(r["day"] for r in rows).items())))


def cmd_trial(a) -> None:
    paths = sorted(glob.glob(os.path.join(glob.escape(a.store), "*", a.sid + ".jsonl")))
    if not paths:
        print("session not found")
        return
    for p in paths:
        s = read_session(p)
        s.slug = os.path.basename(os.path.dirname(p))
        print(f"role: {role_of(s, a.roles)}")
        if not s.compacts:
            print("last compact: none found")
            continue
        cp = s.compacts[-1]
        before = s.replies[: cp.at]
        after = s.replies[cp.at:]
        print(f"last compact: day={cp.ts[:10]} trigger={trigger_word(cp.trigger)} pre={count_of(cp.pre)} "
              f"post={count_of(cp.post)} durationMs={count_of(cp.ms)} lastCtxBefore={before[-1].ctx if before else 0} "
              f"summaryChars={cp.summary_chars}")
        print(f"replies after: {len(after)}  cost after (inEq): {round(sum(r.eq for r in after))}")
        for r in after[:12]:
            print(f"  {r.ts[11:19]} ctx={r.ctx} cacheWrite={r.cw} cacheRead={r.cr} out={r.out} eq={r.eq:.0f}")


def cmd_context(a) -> None:
    s = read_session(a.file)
    print("=== fixed context from attachment records (chars; about 4 chars per token) ===")
    if not s.attach:
        print("attachment records: none found")
    for k, v in sorted(s.attach.items(), key=lambda x: -x[1]):
        print(f"{v:9}  ~{v // 4:7} tok  {k}")
    shape = s.shape
    if isinstance(shape, str):
        try:
            shape = json.loads(shape)
        except ValueError:
            pass
    print("\n=== request shape ===")
    if not isinstance(shape, dict):
        print("api-request-shape record: none found")
        return
    top = collections.Counter(known(k, KNOWN_SHAPE_KEYS) for k in shape)
    print("top keys:", ", ".join(k if k in KNOWN_SHAPE_KEYS else f"{k}={n}" for k, n in sorted(top.items())))
    tools = shape.get("tools")
    if not isinstance(tools, list):
        print("tools: none found")
        return
    grp: collections.Counter = collections.Counter()
    n: collections.Counter = collections.Counter()
    servers = set()
    for t in tools:
        name = t.get("name", "?") if isinstance(t, dict) else str(t)
        sz = len(json.dumps(t))
        if str(name).startswith("mcp__"):
            g = "mcp"
            servers.add(str(name).split("__")[1] if str(name).count("__") >= 2 else "?")
        else:
            g = "built-in"
        grp[g] += sz
        n[g] += 1
    print(f"tools in request: {len(tools)}; mcp servers: {len(servers)}")
    for g, v in grp.most_common():
        print(f"{v:9}  {n[g]:4} tools  {g}")


def cmd_reads(a) -> None:
    s = read_session(a.file)
    start, ended = startup_cut(s.replies)
    if not start:
        print("no replies")
        return
    ids = {r.mid for r in start}
    uses = {}
    for k, r in enumerate(start, 1):
        for c in r.calls:
            uses[c.use_id] = (k, c)
    rows = []
    n = 0
    for ev in s.events:
        if ev[0] == "reply":
            if ev[1].mid not in ids:
                break
            n += 1
        elif ev[0] == "result" and ev[1] in uses:
            k, c = uses[ev[1]]
            # an MCP tool's name carries its server's name, which is the owner's: shown as "mcp"
            rows.append((k, "mcp" if c.name.startswith("mcp__") else known(c.name, KNOWN_TOOLS), c.ext, ev[2]))
        elif ev[0] == "injected" and n:
            rows.append((n, "(injected text)", "", ev[1]))
    growth = start[-1].ctx - start[0].ctx
    chars = sum(r[3] for r in rows)
    # a compact between the turn's first and last reply drops context, so the growth
    # covers only what survived it
    compacted = any(1 <= cp.at < len(start) for cp in s.compacts)
    bounded = ended and growth > 0 and not compacted
    cpt = chars / growth if growth > 0 else ASSUMED_CPT
    print("per-read tokens are ESTIMATES at the turn's mean chars/token (method point 1), not "
          "measurements; one dense result alone may be shown below its size")
    if bounded:
        print("the turn ended with positive growth: together the figures are an upper bound on the "
              "reads (the growth also holds the replies' own output and injected text)")
    else:
        # every reason that holds is named, the compact first (F9 of #297): after a compact
        # the growth is usually negative, which would otherwise hide it
        why = []
        if compacted:
            why.append("a compact falls inside the turn, so its growth covers only what survived it")
        if not ended:
            why.append("the turn has no ending reply")
        if growth <= 0:
            why.append(f"growth is {growth}, so {ASSUMED_CPT} is assumed")
        print(f"no bound is claimed: {'; '.join(why)}")
    print(f"start-up turn: replies={len(start)} ended={'yes' if ended else 'no'} ctx {start[0].ctx} -> "
          f"{start[-1].ctx} growth={growth} resultChars={chars} chars/token~{cpt:.2f}")
    print("reply  tool                        ext      ~tokens(est at mean)  "
          "~cost(k inEq: write weight + read weight x later replies, at the model and cache write "
          "kind of the reply after the read)")
    for k, name, ext, sz in rows:
        tok = sz / cpt if cpt else 0
        rates = start[min(k, len(start) - 1)].rates()
        cost = 0.0 if rates is None else tok * (rates[0] + rates[1] * max(len(start) - k, 0))
        print(f"{k:5}  {name[:26]:26}  {ext:8} {tok:20.0f}  {cost / 1000:8.1f}k")


def cmd_replies(a) -> None:
    s = read_session(a.file)
    n = 0
    cum = 0.0
    for ev in s.events:
        if ev[0] == "reply":
            r = ev[1]
            n += 1
            if n > a.max:
                break
            cum += r.eq
            print(f"reply {n:3} {r.ts[11:19]} ctxIn={r.ctx:7} out={r.out:5} ctxEnd={r.ctx + r.out:7} "
                  f"inEq={r.eq / 1000:6.1f}k cum={cum / 1000:7.1f}k calls={len(r.calls)} "
                  f"stop={'None' if r.stop is None else known(r.stop, KNOWN_STOPS)}")
        elif ev[0] == "user":
            _, kind, meta, length, ts = ev
            print(f"   -- user ({kind}) meta={meta} len={length} {ts[11:19]}")
        elif ev[0] == "record":
            print(f"   -- record {known(ev[1], KNOWN_RECORD_TYPES | KNOWN_SUBTYPES)} {ev[2][11:19]}")
    start, ended = startup_cut(s.replies)
    print(f"start-up turn: replies 1..{len(start)} ({'ends at a reply that ends the turn' if ended else 'no ending reply'})")


def cmd_turns(a) -> None:
    s = read_session(a.file)
    turns: dict = collections.defaultdict(collections.Counter)
    for r in s.replies:
        T = turns[r.turn]
        T["n"] += 1
        T["eq"] += r.eq
        T["in"] += r.inp
        T["cw"] += r.cw
        T["cr"] += r.cr
        T["out"] += r.out
        if "first" not in T:
            T["first"] = r.ctx
        T["end"] = r.ctx + r.out
    print("model", short_model(s.main_model()))
    print("turn kind             replies ctxFirst   ctxEnd  inEq(k)    input cacheWrite  cacheRead  output")
    cum = 0.0
    for k in range(0, len(s.openers) + 1):
        if k == 0 and not turns.get(0):
            continue
        T = turns.get(k, collections.Counter())
        cum += T["eq"]
        kind = s.openers[k - 1] if k else "(before any)"
        print(f"{k:4} {kind:16} {T['n']:7} {T['first']:8} {T['end']:8} {T['eq'] / 1000:8.1f} {T['in']:8} "
              f"{T['cw']:10} {T['cr']:10} {T['out']:7}  cum={cum / 1000:.1f}k")
    start, ended = startup_cut(s.replies)
    print(f"start-up turn (method point 2): replies={len(start)} inEq={sum(r.eq for r in start) / 1000:.1f}k "
          f"ended={'yes' if ended else 'no'}")


# ---- shapes: where a kind of record lives in the store (#263 step 2) -------------

NAME_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_-]{0,40}")
TAG_RE = re.compile(r"<([a-z][a-z0-9-]{0,40})[\s>/]")
# Keys below a record's top level that are the transcript format's own, never data.
STRUCT_KEYS = frozenset({
    "message", "content", "text", "attachment", "type", "input", "toolUseResult", "data",
    "stdout", "stderr", "output", "result", "prompt", "summary", "command", "value",
    "addedBlocks", "addedLines", "systemPrompt", "files",
})


def safe(v, words: frozenset = frozenset()) -> str:
    """A type or key name from the store: itself when it is one of words, "-" when
    missing, else "?"."""
    if v is None:
        return "-"
    return known(v, words, "?")


def lead_of(text: str) -> str:
    """How a text starts: its leading tag's name, or only that it is text. Never the text."""
    t = text.lstrip()
    if not t:
        return "empty"
    if t.startswith("<"):
        m = TAG_RE.match(t)
        return f"<{known(m.group(1), KNOWN_TAGS, '?')}>" if m else "<?>"
    return "text"


def content_kind(c) -> str:
    if isinstance(c, str):
        return "str:" + lead_of(c)
    if isinstance(c, list):
        kinds = set()
        for x in c:
            k = safe(x.get("type"), KNOWN_BLOCKS) if isinstance(x, dict) else "?"
            if k == "text" and isinstance(x, dict):
                k += ":" + lead_of(str(x.get("text") or ""))
            kinds.add(k)
        return "list[" + ",".join(sorted(kinds)) + "]"
    return "none" if c is None else "?"


def shape_of(o: dict) -> str:
    msg = o.get("message") if isinstance(o.get("message"), dict) else {}
    att = o.get("attachment") if isinstance(o.get("attachment"), dict) else {}
    parts = [f"type={safe(o.get('type'), KNOWN_RECORD_TYPES)}"]
    if "subtype" in o:
        parts.append(f"subtype={safe(o.get('subtype'), KNOWN_SUBTYPES)}")
    if att:
        parts.append(f"attachment={safe(att.get('type'), KNOWN_ATTACHMENTS)}")
    parts.append(f"meta={bool(o.get('isMeta'))}")
    if "content" in msg:
        parts.append("content=" + content_kind(msg.get("content")))
    elif "content" in att:
        parts.append("attachment.content=" + content_kind(att.get("content")))
    return " ".join(parts)


def needle_places(o, needle: str, path: str = "", depth: int = 0):
    """(key path, position) of each string under o that holds the needle. A key prints
    only at a record's top level or when it is one of STRUCT_KEYS: anywhere below, a
    map may be data keyed by names (session ids, branches, servers), so it prints "?"."""
    if isinstance(o, dict):
        for k, v in o.items():
            name = k if k in STRUCT_KEYS else (safe(k, KNOWN_RECORD_KEYS) if depth == 0 else "?")
            yield from needle_places(v, needle, f"{path}.{name}", depth + 1)
    elif isinstance(o, list):
        for v in o:
            yield from needle_places(v, needle, path + "[]", depth)
    elif isinstance(o, str) and needle in o:
        pos = o.find(needle)
        before = o[:pos]
        if before.strip() in ("", "<"):
            where = "at start"
        else:
            n = before.count("\n")
            where = "line 1, after text" if n == 0 else ("line 2" if n == 1 else "line 3 or later")
        yield path or ".", where


SOURCE_KEYS = ("origin", "turnOrigin", "promptSource")


# Inside an object, only these keys' word values print; any other key's value is an id or
# text (from=, runId=, name=, msg_id= held ids on the real store, #263), so it prints "?".
WORD_VALUE_KEYS = frozenset({"kind", "producer", "fromMode"})
# Every value and key that prints is one the store was seen to hold (November 2026, #263):
# an enum, never an id or a name. Anything else prints "?".
KNOWN_VALUES = frozenset(SOURCE_KINDS) | frozenset({"sdk", "prompting", "session-task"})
KNOWN_KEYS = frozenset({
    "kind", "producer", "fromMode", "from", "fromSession", "msg_id", "name", "runId", "body",
    "hopChain", "fullHopChain", "handback", "handbackReportText", "handbackToolUseId",
    "hostInjected", "asUser",
})


def word(v, show: bool = True) -> str:
    """A value as a known word (KNOWN_VALUES), else "?". An object shows at most ten
    keys, each from KNOWN_KEYS else "?"; a value inside prints only under
    WORD_VALUE_KEYS, or as true/false; a nested object or list is "?"."""
    if v is None:
        return "-"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return "number"
    if isinstance(v, str):
        return v if show and v in KNOWN_VALUES else "?"
    if isinstance(v, dict):
        items = sorted(v.items(), key=lambda kv: str(kv[0]))
        parts = [f"{k if k in KNOWN_KEYS else '?'}="
                 f"{'?' if isinstance(x, (dict, list)) else word(x, show=k in WORD_VALUE_KEYS)}"
                 for k, x in items[:10]]
        return "{" + ",".join(parts) + (",..." if len(items) > 10 else "") + "}"
    return "?"


def record_kind(o: dict, needle: str) -> str:
    """What a user record is, for the source-key count. Never its text."""
    c = (o.get("message") or {}).get("content") if isinstance(o.get("message"), dict) else None
    if o.get("isCompactSummary"):
        return "compact summary"
    if isinstance(c, list) and any(isinstance(x, dict) and x.get("type") == "tool_result" for x in c):
        return "tool result"
    text = text_of(o) if isinstance(o.get("message"), dict) else None
    if o.get("isMeta"):
        t = text or ""
        pos = t.find("<" + needle)
        return "meta, tag on line 1-2" if pos >= 0 and t[:pos].count("\n") <= 1 else "meta, other"
    return "other" if text is None else "non-meta " + opener_kind(text)


class Arrivals:
    """Per file: tagged queued commands and tagged meta user records, their overlap
    and where in a turn they land. Counts only."""

    def __init__(self, needle: str):
        self.needle = needle
        self.overlap: collections.Counter = collections.Counter()
        self.where: collections.Counter = collections.Counter()

    def start_file(self) -> None:
        self.last_stop: str | None = None  # None: no reply yet
        self.reply_id = None
        self.pending = 0  # tagged queued commands since the last reply, not yet met by a meta record

    def position(self) -> str:
        if self.last_stop is None:
            return "before any reply"
        if self.last_stop in (TOOL_USE, "pending"):
            return "inside a running turn"
        return "after a reply that ended its turn"

    def flush(self, why: str) -> None:
        if self.pending:
            self.overlap[f"queued command, no meta record before {why}"] += self.pending
        self.pending = 0

    def feed(self, o: dict) -> None:
        t = o.get("type")
        if t == "assistant":
            msg = o.get("message") if isinstance(o.get("message"), dict) else {}
            if msg.get("model") == SYNTHETIC:
                return
            if msg.get("id") != self.reply_id:
                self.reply_id = msg.get("id")
                self.flush("the next reply")
                self.last_stop = "pending"
            if msg.get("stop_reason"):
                self.last_stop = msg["stop_reason"]
        elif t == "attachment":
            att = o.get("attachment") if isinstance(o.get("attachment"), dict) else {}
            if att.get("type") == "queued_command" and self.needle in json.dumps(att.get("prompt")):
                self.where[("tagged queued command", self.position())] += 1
                self.pending += 1
        elif t == "user" and o.get("isMeta") and self.needle in (text_of(o) or ""):
            self.where[("tagged meta record", self.position())] += 1
            if self.pending:
                self.pending -= 1
                self.overlap["queued command, then a meta record before the next reply"] += 1
            else:
                self.overlap["meta record, no queued command since the last reply"] += 1


def cmd_shapes(a) -> None:
    shapes: collections.Counter = collections.Counter()
    needles: collections.Counter = collections.Counter()
    keys: collections.Counter = collections.Counter()
    sources: collections.Counter = collections.Counter()
    arrivals = Arrivals(a.needle)
    n_sessions = n_records = n_needle = 0
    for _, s, role in in_window(a.store, a.lo, a.hi, a.roles):
        if a.only and role not in a.only:
            continue
        n_sessions += 1
        arrivals.start_file()
        with open(s.path, "r", encoding="utf-8", errors="replace") as fh:
            for line in fh:
                try:
                    o = json.loads(line)
                except ValueError:
                    continue
                if not isinstance(o, dict) or o.get("isSidechain"):
                    continue
                n_records += 1
                shape = shape_of(o)
                shapes[shape] += 1
                arrivals.feed(o)
                if o.get("type") == "user":
                    keys.update(safe(k, KNOWN_RECORD_KEYS) for k in o)
                    sources[(record_kind(o, a.needle),) + tuple(word(o.get(k)) for k in SOURCE_KEYS)] += 1
                if a.needle in line:
                    n_needle += 1
                    places = sorted(set(needle_places(o, a.needle))) or [("(not in a string value)", "-")]
                    for path, where in places:
                        needles[(shape, path, where)] += 1
        arrivals.flush("the end of the file")
    print(f"window: sessions whose first reply is {a.lo}..{a.hi}; sessions={n_sessions} records={n_records}; "
          "counts and structure only")
    print(f"\n== records by shape (top {a.top}) ==")
    for shape, n in shapes.most_common(a.top):
        print(f"{n:8}  {shape}")
    print(f"\n== records holding {a.needle!r}: {n_needle} ==")
    for (shape, path, where), n in needles.most_common(a.top):
        print(f"{n:8}  {shape} | at {path} | {where}")
    print("\n== top-level keys of user records ==")
    print(" ".join(f"{k}={n}" for k, n in sorted(keys.items())))
    print(f"\n== user records by what they are, against {', '.join(SOURCE_KEYS)} (one short word, else ?; "
          "- when missing) ==")
    for (kind, *vals), n in sorted(sources.items(), key=lambda x: (-x[1], x[0])):
        print(f"{n:8}  {kind} | " + " ".join(f"{k}={v}" for k, v in zip(SOURCE_KEYS, vals)))
    print(f"\n== tagged queued commands and tagged meta records: overlap ==")
    for what, n in sorted(arrivals.overlap.items()):
        print(f"{n:8}  {what}")
    print("\n== where they land in a turn ==")
    for (what, where), n in sorted(arrivals.where.items()):
        print(f"{n:8}  {what} | {where}")


# ---- arguments ----------------------------------------------------------------


def date_arg(text: str) -> str:
    if not DATE_RE.fullmatch(text):
        raise argparse.ArgumentTypeError("expected YYYY-MM-DD or YYYY-MM-DDTHH:MM")
    return text


def alarm_arg(text: str) -> int:
    if not text.isdigit() or int(text) < 1:
        raise argparse.ArgumentTypeError("expected a number of tokens")
    return int(text)


def sid_arg(text: str) -> str:
    if not SID_RE.fullmatch(text):
        raise argparse.ArgumentTypeError("expected a session id: letters, digits and -")
    return text


def dir_arg(text: str) -> str:
    if not os.path.isdir(text):
        raise argparse.ArgumentTypeError("not a folder")
    return text


def needle_arg(text: str) -> str:
    if not NAME_RE.fullmatch(text) or len(text) < 3:
        raise argparse.ArgumentTypeError("expected a tag-like name: letters, digits, _ and -")
    return text


def file_arg(text: str) -> str:
    if not os.path.isfile(text):
        raise argparse.ArgumentTypeError("not a file")
    return text


def parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog="usage.py", description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)

    def weights(sp):
        sp.add_argument("--weights", choices=sorted(WEIGHT_SETS), default="new",
                        help="new: one-hour write 2, five-minute write 1.25, read 0.05 (Opus and Sonnet); "
                             "old: write 1.25, read 0.1 (every model)")

    def store(sp, window=True):
        weights(sp)
        sp.add_argument("--store", type=dir_arg, required=True)
        if window:
            sp.add_argument("--from", dest="lo", type=date_arg, required=True)
            sp.add_argument("--to", dest="hi", type=date_arg, required=True)
        sp.add_argument("--role", dest="roles", type=role_rule, action="append", default=None,
                        help="ROLE=KIND:REGEX, KIND title, agent or slug; repeatable; replaces the defaults")

    store(sub.add_parser("baseline"))
    sp = sub.add_parser("ledger")
    store(sp)
    sp.add_argument("--top", type=int, default=25)
    sp = sub.add_parser("startup")
    store(sp)
    sp.add_argument("--sessions", action="store_true")
    sp = sub.add_parser("tags")
    store(sp)
    sp.add_argument("--tag", dest="tags", type=tag_rule, action="append", default=None,
                    help="NAME=REGEX over '<tool name> <command or subagent type>'; replaces the defaults")
    sp.add_argument("--only", action="append", default=None)
    sp.add_argument("--idle-gap", type=float, default=3600.0)
    sp = sub.add_parser("split")
    store(sp)
    sp.add_argument("--alarm", type=alarm_arg, default=DEFAULT_ALARM,
                    help="context tokens at which the alarm fires (default %(default)s)")
    sp.add_argument("--sessions", action="store_true")
    store(sub.add_parser("bands"))
    store(sub.add_parser("lives"))
    store(sub.add_parser("compacts"))
    sp = sub.add_parser("shapes")
    store(sp)
    sp.add_argument("--only", action="append", default=None)
    sp.add_argument("--needle", type=needle_arg, default="cross-session-message")
    sp.add_argument("--top", type=int, default=40)
    sp = sub.add_parser("trial")
    store(sp, window=False)
    sp.add_argument("sid", type=sid_arg)
    sub.add_parser("context").add_argument("file", type=file_arg)
    for name in ("reads", "turns"):
        sp = sub.add_parser(name)
        weights(sp)
        sp.add_argument("file", type=file_arg)
    sp = sub.add_parser("replies")
    weights(sp)
    sp.add_argument("file", type=file_arg)
    sp.add_argument("--max", type=int, default=20)
    a = p.parse_args(argv)
    # a date bound is the whole day: compared as the day's first and last minute
    if hasattr(a, "lo") and (a.lo + "T00:00")[:16] > (a.hi + "T23:59")[:16]:
        p.error("--from is after --to")
    if hasattr(a, "roles") and a.roles is None:
        a.roles = [role_rule(x) for x in DEFAULT_ROLES]
    if hasattr(a, "tags") and a.tags is None:
        a.tags = [tag_rule(x) for x in DEFAULT_TAGS]
    return a


COMMANDS = {
    "baseline": cmd_baseline, "ledger": cmd_ledger, "startup": cmd_startup, "tags": cmd_tags,
    "split": cmd_split, "bands": cmd_bands, "lives": cmd_lives,
    "compacts": cmd_compacts, "trial": cmd_trial, "context": cmd_context, "reads": cmd_reads,
    "replies": cmd_replies, "turns": cmd_turns, "shapes": cmd_shapes,
}


def main(argv: list[str]) -> int:
    global ACTIVE
    a = parse_args(argv)
    ACTIVE = WEIGHT_SETS[getattr(a, "weights", "new")]
    NOTES.clear()
    try:
        if hasattr(a, "weights"):
            print(weights_line(ACTIVE))
        COMMANDS[a.cmd](a)
        print_notes()
    finally:
        ACTIVE = NEW_WEIGHTS
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
