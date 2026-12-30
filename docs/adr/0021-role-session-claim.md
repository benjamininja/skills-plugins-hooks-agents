# A role session is known by its kind, its project and its state branch, and claims its role

- Status: accepted, revised (Revision 1, 2026-12-24: how the session is told; Revision 2, 2026-12-24: where a start line is read; Revision 3, 2026-12-26: one place to read, who may claim by a sent line, the app's blocks; Revision 4, 2026-12-27: a prompt nobody typed uses no read up; Revision 5, 2026-12-27: the pane sends a cleared planner its start line, on the planner's own note; Revision 6, 2026-12-28: the start line's age is no condition of the send; Revision 7, 2026-12-30: a later start line claims while the role is free, a crossed clear counts, each send leaves a trace)
- Date: 2026-12-23
- Scope: `plugins/owner-queue/` (`hooks/sessions.ts`, `hooks/register.tsx`,
  the README); the rule text on the Session line across a clear in
  `session-rules`' `references/parking.md` and `templates/NEEDS-OWNER.md`
- Ticket: tools #351, with #354, #225, #345 and #395; Revision 1: #439; Revisions 2 and 3: #443; Revision 4: #555; Revision 5: #563 (parent #426); Revision 6: #584; Revision 7: #627

## Context

The owner-queue mod tracked a session only when its start hook reported an
agent role on a list of four names. In the desktop app, where every role
session runs, no agent role is passed, so no role session was tracked (#354).
After a `/clear` the mod moved a session's queue entries and records by a
re-key: it kept the ended id in memory and moved everything to the next id
the same process answered, giving up after 60 seconds. In the desktop app a
clear reaches the hooks as a new start in what the mod sees as a new process,
so that re-key never ran there (#351, the planner's research of 2026-11-29).
Two tickets patched it: #225 (a second clear lost the middle id) and #345 (a
failed re-key was a toast the session never read).

## Decision

- **Three kinds:** planner, manager, assistant. A text gives a kind when it
  holds exactly one of the three words. The list of role names goes.
- **A role is known by its kind, its project and its state branch.** The
  project is the queue file path the mod already finds for the session's
  folder. The state branch tells apart two roles of one kind in one project,
  such as two managers (the owner's approval recorded on #398, 2026-12-23).
- **Three ways in, each ending in one claim:** the session's first prompt,
  when it is a start line (it begins `Act as the` and holds `state branch`,
  typed or sent by another session in its frame); the command
  `/owner role`, with a kind and, where needed, a state branch; an agent role at the start, which
  gives the kind and waits for the first prompt for the branch.
- **The claim takes over from the last session of that role:** every earlier
  record of the same kind, project and branch that no claim has ended, with
  its `Session:` lines, its delivered, noted and done records, its Bring to
  chat requests (sent again), its start line and, for a planner, the queue's
  planner registration. Each record taken over is marked ended. A running
  session whose record was ended stops tracking and is told so.
- **An id that changes inside one process** claims again by itself.
- **A take-over that stops part way is said in the session's prompt,** with
  what was not moved; a failed read counts as stopped.
- **The re-key by a previous id is retired,** with its wait and its toasts. A
  session with no role is no longer moved at a clear.
- **After a clear the owner types the start line, or a manager's planner
  sends it (#427), and the claim runs from it.** The mod sends nothing into a just-cleared chat: in the desktop app a
  clear ends the old session with reason `other` and the new one starts only
  at its first message, so no route the mod has could send it there (the
  planner's ruling on #351, 2026-12-23).

*Revision 5 changes this bullet: the pane sends one start line into a
just-cleared chat, a planner's own, and only on that planner's own note.*

## Not built, and why

- **A boundary file written at the prep** (the ticket's first candidate): a
  second copy beside the state file, which the owner had dropped once (#217,
  #262), and it could not cover a clear with no prep.
- **The previous id from the first line of the new session's transcript:**
  the transcript's format is documented as internal, and the file does not
  exist when the start hook runs.
- **A listed name in every start line:** every project's start line would
  change, and the mod would need a release for each new project. The shape
  and kind match needs neither.

## Consequences

- A role session is tracked from its start line in the desktop app, with no
  new step for the owner.
- The match is loose by design: any first prompt of the start line's shape
  claims the role, a quoted start line at its very beginning too. A message
  that quotes one further on does not.
- A cleared session restarts only when the owner types its start line. A
  restart by the mod is a ticket of its own, with the routes that are left
  (*Revision 5 builds it for a planner that clears its own chat*).

## Revision 1 (2026-12-24): how the session is told

Ticket: tools #439, mod 0.15.0. Where this section differs from the text
above, this section is current.

**What changes.** The text above says that a take-over that stops part
way, and a lost role, are said "in the session's prompt", and the mod put
the role line there too. A live session keeps the composed prompt of its
first render, which it stored before the claim, so a session that claimed
by its start line was never told that it holds the role.

- **The session is told by `additionalContext`.** The role line, the
  stopped take-over, the records left alone and the lost role are handed
  over from the mod's `classic.UserPromptSubmit` hook, the route Bring to
  chat uses, beside the prompt. The composed prompt keeps only the
  session's own id. After a `/clear` that keeps the process, the new id's
  claim runs first, at that prompt.
- **A line goes when its text differs from what that session id was last
  sent:** once per change. A new id has been sent nothing. A compaction
  empties the list, so the lines that are true go again with the next
  prompt.
- **A line that stops being true is taken back, once.** A line handed over
  with a prompt stays in the conversation, and three of the four ask the
  session to do something. When a `stopped`, `unbranched` or `lost` line
  was sent and is no longer true, a later prompt carries one line saying
  that the earlier one no longer holds (the planner's ruling on #439). The
  role line has none. A changed text of a fact still true is sent and takes
  nothing back.
- **Only a claim that finished ends a fact,** and only a fact about the
  role it claimed (its kind and, for a line that names one, its branch).
  A claim that could not read every session record whole, or stopped part
  way, or was of another role, leaves the line as it was sent. A compaction
  empties the list, so a fact that ended just before it is not taken back.
- **A session opened again after another session claimed its role** finds
  its own record `ended`. It is told so with its next prompt, once, as a
  running session is; no claim, take-over or end mark changes, and it does
  not take the role back by itself (the planner's ruling on #439, F10 of
  PR #440).
- **A start line that another session sends** (a manager's planner at a
  reset, #427) does not claim live yet, so it is not told either; that is
  #443. The decision above still names it as a way in.

## Revision 2 (2026-12-24): where a start line is read

Ticket: tools #443, mod 0.16.0. Where this section differs from the text
above, this section is current. It answers the open item at the end of
Revision 1 with a build; that a sent start line now claims in a live
session is not yet seen, and is checked at the next reset by a planner
(#443).

*Revision 3 replaces this section's reads at four events, its recorder and
its pending live check; the rest of the section stands.*

**What changes.** The decision above reads the first prompt at
`prompt.submit`. The engine's type file says that event is raised for
another session's message (origin `peer`), yet a session whose **first**
prompt was a start line that its planner sent, at a reset (#427), held no
role in the mod: no record, no role line, no re-keyed queue entries, in
two live resets (mod 0.14.0 and 0.15.0). The same text typed in the same
chat claimed at once. The mod was loaded, and the start-line reader gave
the right kind and branch for the text as the transcript's row held it.
Which event or text the mod missed was not known then; Revision 3 says
what was found.

- **The first prompt's text is read at every event that carries it:**
  `session.receive` (a delivery, before it is queued), `prompt.submit`,
  the settings event `classic.UserPromptSubmit`, and `turn.start`.
  Whichever comes first claims. The reads run one after the other, so a
  later one never runs ahead of a claim still in flight, and returns at
  once after it. A claim that one event made is not made again by another.
- **`prompt.submit` keeps its rule:** any first prompt of a session with no
  role is read there, and an agent role claims at it. **The other three
  read a start line only**, so another first prompt, or a slash command
  that reaches the settings event, does not use up the first prompt there.
- **What a claim, a take-over and a take-back do is unchanged,** and so are
  the lines the session is told (Revision 1). A claim made at
  `classic.UserPromptSubmit` or before it tells the session in the turn the
  message opens; one made at `turn.start` tells it with the next prompt.
- **A recorder, for the live run.** Until the order of events a live
  session raises for such a message is known, mod 0.16.0 writes, once per
  session, `events/<id>.json` in its own data folder (gitignored): each
  event the first prompt raised, in order, its time, its origin kind and
  whether its text reads as a start line. **No text of a prompt is
  recorded.** The recorder is a measuring tool: it leaves again in the
  next PR, which also sets the test of the order to the one seen.
- **What was seen live** is on tools #443 and is written here when the
  recorder leaves. *Pending the live reset.*

## Revision 3 (2026-12-26): one place to read, who may claim by a sent line, the app's blocks

Ticket: tools #443, part two, mod 0.20.0. Where this section differs from
the text above, this section is current. It replaces from Revision 2 the
reads at four events, the recorder and the pending live check.

**What was seen live.**

- **The event was never the fault; the text was.** The engine hands the
  mod a message from another session inside the `cross-session-message` tag
  alone. The heading "Another Claude session sent a message:" is added only
  when the transcript's row is written. The start-line reader matched the
  heading first, so it found no start line in the tag alone. Mod 0.18.0
  made the heading and the tag each optional (PR #470).
- **The order of events** was recorded by the mod's recorder (0.16.0 and
  0.17.0) over 94 sessions, with no text of a prompt kept. In all 94 the
  first turn raised `prompt.submit` with the first text, before
  `classic.UserPromptSubmit` and `turn.start`. Five sessions got a message
  from another session at `session.receive`, and `prompt.submit` came next
  in all five. A manager reset by its planner raises, in order:
  `classic.SessionStart` (startup), `session.receive`, `prompt.submit`,
  `classic.UserPromptSubmit`, `turn.start`.
- **The live check passed on 2026-12-26,** on mod 0.19.0, which holds the
  fix of 0.18.0: the process of a manager its planner reset had started after
  the pull. The start line the planner sent gave the manager its record,
  with the role and its state branch, within five seconds, and the events came
  in the order above. The re-keying of queue entries was not shown, since
  that manager had no open entry.
- **A normal reset finds the role free.** At the planner's reset of
  2026-12-25 the old session's record stood as `closed`, with its last
  heartbeat 48 seconds before the start line came.

**One place to read.** The claim is read at `prompt.submit` alone, as before
Revision 2. The reads at `session.receive`, `classic.UserPromptSubmit` and
`turn.start` leave, with the chain that ordered them, and so does the
recorder (its events folder and its line in the plugin's `.gitignore`). What
those hooks do besides stays: the role lines the session is told at
`classic.UserPromptSubmit`, the card names, the claim again after a clear,
and the record's turn times. The cost: if a later engine stops raising
`prompt.submit` for a first message, no start line claims until the mod is
changed; `/owner role` still does.

**Who may claim by a sent line (F11, the owner's decision on #443, comment
8067226317).** A start line whose origin kind at `prompt.submit` is `peer`
claims only when the role is free: no record of the same kind, project and
state branch runs by `seenOf` (`busy` or `idle`). A record that is
undefined (`cleared`, `ended`), `closed` or `stopped` is free. When the claim
is refused, no record is written and no queue entry, store record or start
line moves. The mod says so in one line, with the chat's next prompt and as a
toast, and the line names the `/owner role <kind> <state branch>` command
that takes the role. A typed start line, an agent role and `/owner role` are
not asked and work as before, so a running holder can still be taken over
by the owner's own word. A refused start line uses up the first prompt, as
any other first prompt does: a later message does not claim. A role whose
session records cannot be read whole is not known to be free: the mod reads
them again up to three times over a short wait, and if they are still not
whole it refuses the sent line, with a line of its own that says the records
could not be read. A session that holds a role with no state branch is not
given a running holder's branch by a sent line, and the line says it keeps its
own role. The refusal is said once, to the session it was made for.

**The app's own blocks.** The app puts blocks of its own in front of a first
prompt: the note on linked sessions (`system-reminder`) and the view note
(`artifact-view-context`). Five starts typed after 0.16.0 began with one,
and none read as a start line. The reader now takes off one or more such
leading blocks, each from its opening tag to its closing tag with only white
space between, and then the peer frame as it was. A start line after any
other words claims nothing, and neither does one inside a block, or behind a
block that is not closed.

## Revision 4 (2026-12-27): a prompt nobody typed uses no read up

Ticket: tools #555. This section replaces one rule of Revisions 2 and 3: that
any first prompt that is no start line uses the read up.

**Why.** A chat that is cleared and started again can get a message from
another session before its start line. Under the old rule that message used
the read up, the chat got no role, and its queue entries stayed under the id
of the chat before it. It happened once that is known (a planner restarted,
a manager's note came 46 seconds before the start line).

**What changes.** At `prompt.submit`, a prompt whose origin kind is `peer`
or `task-notification` (the notice of a background task, which can outlive a
clear), that is no start line, while no agent role waits for its first
prompt, leaves the read as it was: the next prompt is read.

**What stays.** A text the owner types uses the read up, so a start line
pasted later in an ordinary chat takes no role from a running one. A start
line another session sends claims only when the role is free, and a refused
one uses the read up (F11). An agent role claims at its first prompt,
whatever it is.

**Not built.** Reading every prompt until one claims: a start line pasted
into any chat, to ask about it, would take the role from the session that
holds it.

## Revision 5 (2026-12-27): the pane sends a cleared planner its start line, on the planner's own note

Ticket: tools #563 (parent #426), mod 0.24.0. This section replaces one
statement of the Decision and of Revision 3: that the mod sends nothing into
a just-cleared chat. The owner chose it by button on #426 ("Try the pane"),
after asking a manager to send the line failed on 2026-12-27: a session that
is busy, or has a question to the owner open, does not get the request. The
mod runs on a timer beside the model, so it does not wait for a turn.

**What was found.** `$.session.send({ to, text })` with the app's own id of
the chat as a plain string starts a cleared chat, also from a timer; the form
`{ sessionId }` does not reach one. A cleared chat in the desktop app runs no
mod before its first message, so the line has to come from another open chat.
`$.fs.write(path, text, { ifVersion: 0 })` creates a file for one caller alone
across the open chats. `session.send` answers `isDelivered: true` when the
message is queued, never that it was read.

**Why a note, and why it does not guess.** The mod can't tell a clear from a
closed chat: the app reports a clear with a reason that leaves the record
`closed`, and one record even stayed `busy`. So the mod does not infer a
clear. The planner says it: after the app has said yes to its clear of its
own chat, it writes `restarts/<session id>.md` with its app id and nothing
else. Its role line (the sentence only a planner's line carries) names the path
and says when. A manager, an assistant, the owner's own clear, a chat that is
closed, the evening and a clear the app refuses leave no note, so nothing is
sent for them.

**Who may send.** Every open chat's pane, whether it holds a role or not, reads
`restarts/` at each of its reads, but **a send comes only from the 15-second
clock's read**, never from the read that `session.start` awaits or from any
other: a chat that is just opened is not yet known to hold a role, and the
owner may be typing the start line into it (F1 of the review of PR #568). A
send also needs every record read whole: a record that is cut or can't be read
could be the running one, so nothing is sent at that read, and the next read
tries again (F4). A note is acted on when all of these hold: it holds one
id of the form `local_` and a UUID, and nothing else; it is 1 to 30 minutes old;
it is as new as the record's last turn start (a message before the clear makes
the app drop the clear, and the note then counts no more); the record is a
planner's, is not `ended`, and does not count as running by `seenOf` (so a
closed, a cleared and a stopped record pass, a `busy` one with a heartbeat more
than 90 seconds old too); no other record of the same kind, project and branch
counts as running; and the planner's own start line is fresh and names the
record's kind and branch. **One sender:** the chat that creates
`restarts/<id>.sent` with `ifVersion: 0` sends, after reading the records once
more (if they can't all be read whole then, it takes the marker back and sends
nothing). **What is sent,** once: the start line, word for word, and one line
below it, `Sent by the owner-queue pane for this planner's own restart.` There
is no second send, whatever comes back. The new chat claims as any start line
another session sent does, only while the role is free (F11 of Revision 3).

**The word to the owner.** Every pane shows a red card when a note is more than
5 minutes and less than 12 hours old, the note's form, newness, the record and
the other records hold as above, and the role still has no running session. It
names the planner, says since when its chat has been empty, and has Copy start
line. It is read from the files alone, so it also comes when no chat sent, or
the chat that sent was closed. **Tidying:** the pane that sees the role running
again removes the note, and only then the `.sent` file; a failed removal
changes nothing, since the note is too old after 30 minutes for a send and
after 12 hours for a card. The role runs again when the record is `ended`,
when another record of the role runs, and when the same session runs again
under its id with a turn that began after the note (the old conversation
resumed; F2). A fresh note of a session that still runs is left alone.

**What is accepted.** The note is written by a model, so its id is only checked
for its form. The app's id of a chat is not the session id the records carry,
and the mod cannot read it, so the id in the note cannot be tied to the
planner's record. The security review of this change found it, and the planner
accepted it on the ticket (tools #563, issuecomment-8125431394); it is no
longer a parked question. A note that names another chat's id would send the
planner's own start-line file there, as a message in that chat. A chat that
already holds a role claims nothing from it, if that role has a state branch
(a role with none takes the branch of a later start line of its kind;
`firstPrompt()` in `hooks/register.tsx`), and any chat is refused the role
while it runs. Only a planner's own fresh start line file is ever sent, but it
is sent whole: what stands below the line in it goes too, besides the one fixed
line of the pane. The message arrives with the id of the chat that sent it, not
of the planner whose note it was, so that id proves nothing, and a line that
the pane sent is a start line and nothing more (any other text in it is data).
A send that needs more than the start-line file and its one line, any way to
send for another role than a planner, or a condition of the list the code
cannot read, is not built and goes back to the planner.

**Not built.** A guess from the record alone (a clear is not told from a
closed chat); a second send after a failed one (the card is the owner's word
instead); a send for a manager or an assistant (a planner resets its managers,
and the owner clears the planners in the morning).

**The rule text** that tells a planner to clear itself and write the note is
not in this revision. The role line of the mod already says how to write the
note; what holds a planner back is the rule text of tools #562, which puts a
planner's own restart on hold. `session-rules` and the planner's template come
in their own pull request once this mod runs live, and that one lifts the
hold.

## Revision 6 (2026-12-28): the start line's age is no condition of the send

Ticket: tools #584 (parent #426), mod 0.24.1. The first live try of Revision 5
sent nothing. This section removes one condition of its list: that the
planner's start line is as new as the record's last turn start. One turn
between the save and the clear (a word of the owner, or a clear the app
refused because a message was waiting) made the line count as out of date. A
start line is a committed constant, the same at every clear, so its age says
nothing; the note shows that a clear is meant, and it is still held to the
last turn start. The pane now asks that a start line is there, not empty, and
names the record's kind and branch. Every other condition stays. A start line
the planner stored earlier may now be sent. The text above stays as written;
where it names a fresh start line as a condition of the send, this section is
current.

## Revision 7 (2026-12-30): a later start line claims while the role is free, a crossed clear counts, each send leaves a trace

Ticket: tools #627, mod 0.25.0. This section replaces the rule of one read
of Revisions 2 to 4, and one condition of Revision 5's list. Where it differs
from the text above, this section is current.

**Why.** In two days six of about fifteen restarts by the pane failed (the
ticket's table). In one case the line came and the role did not: another
session's message opened the chat, then the app's own note that a session it
started had finished a turn, then the pane's line. The app's note has no
origin, so it used the one read up, and the line claimed nothing. Ben's own
words can come in one message behind such a note, so the kind of the origin
can't tell the two apart safely. In three other cases a message crossed the
clear: it opened a turn under the old id, the note counted as older than that
turn, one note was tidied while the record looked busy, and no pane sent.

**A later start line claims while the role is free.** After the first prompt
is used up, a start line that opens a later prompt, sent or typed, claims
under the condition of a sent line (Revision 3, F11): no record of the same
kind, project and branch runs, and the records are read whole. So a note of
the app, another session's message, a typed word or a refused line before it
no longer cost the chat its role. The first prompt keeps its rule: a start
line typed there still takes the role from a running session, and an agent
role claims there. The reason of Revision 4's "Not built" holds: a start line
pasted later into an ordinary chat takes no role from a session that runs. A
late line that is refused says so in the one line of a refused sent line.

**A clear that a message crossed counts as a clear.** A note older than the
record's last turn, where that turn began less than a minute after the note
and never ended (`turnEnd` set, and before `turnStart`), is a crossed clear.
A `turnEnd` of 0 says nothing: a resume writes it so and keeps `turnStart`
(F1 of the review of PR #634). In the
three cases of the ticket the gap was 359 to 658 ms, and in every clean clear
of those two days `turnEnd` was after `turnStart`, or there was none. While
the record still looks busy or idle, the note stays: it is not tidied, and
nothing is sent. Once the record is down or cleared, the note is judged as a
fresh one, by every other condition of Revision 5. A turn that ended means the
app dropped the clear, and nothing changes then: a closed record alone proves
nothing, since the app closes a waiting chat too.

**Each send leaves a trace.** The chat that created the `.sent` marker adds
one line to it: its own session id, the time, and how the try ended, as
`sent`, `judged again: no, <condition>`, `refused: <reason>` (the reason
`$.session.send` gave) or `fault: <text>`. It writes with the version that
its creation of the marker gave, so a marker removed meanwhile is not made
again. The start line is never in it. A send that left no trace before (two
cases with no known cause) now explains itself the next time.

**Nobody is answered.** The line below the start line also says that no reply
to the sending chat is expected, and that a chat that already holds another
role, or has already started from this line, does nothing with it.

**Not in this revision:** a second try, who may send, a reason on the card
(#631); the idle ask (#632).

## Revision 8 (2026-12-30): a cleared planner's chat knows itself by the app's id

Ticket: tools #644 (first part #643), mod 0.26.0. Where it differs from the
text above, this section is current.

**Taken back.** Revision 5, "What is accepted", says that the mod cannot read
the app's id of a chat. It can: the app sets `CLAUDE_CODE_HOST_SESSION_ID` in
the chat's process, a clear keeps it, and since 0.25.2 each record holds it
in its `chat` field, in the app's form only. The id in a planner's note is
still checked for its form alone: the send does not ask the field, so a
record written before it still gets its line.

**Why.** A cleared chat became the planner only if one exact text reached it,
sent by another chat on a timer. In 6 of about 16 restarts since 2026-12-29 a
planner got no start line or no role, and in each of the six some message
did open the chat (tools #619). Ben chose that the chat knows itself.

**The rule.** At a prompt of any origin that is no start line, a session that
holds no role, has no record of its own and waits for no agent role reads the
chat's id and the records. Of this project's records with the same `chat` it
takes the one with the newest heartbeat. It goes on only when that record is
a planner's, names a branch, is not `ended`, and is also the newest record of
that role that no claim has ended: a paused chat never takes back a role that
another chat has held since. It claims under the condition of a sent line
(Revision 3, F11): only while no session of the role runs. A refused try is quiet, with no toast and
no line, and the next prompt tries again; a read that was cut or threw is
read again within the prompt, as a claim's is. After one whole read with no
match the session does not look again. A slash command is no such prompt. A
start line read in the chat names the role the chat is for, taken or refused:
the chat then takes back by its id only a record of that line's kind and
branch, so a refused line of the planner itself leaves the take-back on (M10
of PR #654). A line of any other role, tracked or not, or a second line that
names another role, turns it off, so a role the owner names is never replaced
by the planner's. A line read while the records are read counts the same (M11).
A role taken by the id uses up the first prompt: a later start line claims
only while the role is free, as Revision 7 says.

**Known limit, accepted (M9 of PR #654, the planner's ruling on tools
#644).** A start line of another role turns the take-back off until the
chat's process starts again, for example after the app has closed the chat
for being idle: what the mod remembers of the line lives in that process.
After that, the chat can take the planner's role back at its next prompt,
unless another chat has claimed it since. The way out: clear the chat and
give the line of the role it is for. It is opened again at the first real
case; then the way to look at first is that the old record forgets the chat
when another role's line is read.

**What the chat is told,** once, beside its role line and outside the lines
that come again after a compact: a fixed text of the mod, with no text from a
file in it. It says that this chat is the planner's by the app's id and was
cleared; to load `session-rules`, follow the role's read list and act on the
planner's start line as it is committed in the project's rules file or role
file; that a first message of the owner's own is answered first and any other
is something that came in; and that the owner clears the chat and gives
another role's start line as the first text to have that role there. The
stored start line is not handed over: a file would then be trusted as an
order more than today.

**A pasted start line counts.** The app's `<pasted_content>` opening tag at
the start is taken off before a start line is read, so another role's line
pasted as the first text gives that role, not the planner's. A pasted line is
then a typed one: as the first prompt it takes the role even from a session
that runs (Revision 7), and later only while the role is free. Before this, a
paste claimed nothing.

**A session started from a chat's shell never counts as that chat,** whether
the planner runs or not (the planner's ruling on M8 of PR #654, tools #644).
Claude Code sets `CLAUDE_CODE_CHILD_SESSION` in what it starts through its
shell tools, hooks and status line; a chat the app starts has it unset. When
it is set, or cannot be read, the mod reads no chat id: such a session takes
no role by the id, and its record holds no `chat` that could hide the
planner's. Known limit, accepted: a process started with the marker taken out
of its environment is not told apart. Not seen live: that the chat's own
process has it unset.

**The pane's line** comes after 20 seconds, no longer 60, as a nudge for a
chat to which nothing comes, and still only once the old record is down. A
crossed clear (Revision 7) is still judged by its minute.

**Not built:** a manager's chat; a second try of a lost line (#631); any way
for a chat to take a role another chat held (it parks); the rule text, which
is the planner's.

**Not seen live:** Ben's use, two clears in a row of a planner, one typed by
hand, with nothing pasted. Whether the text reaches the model in the turn a
background task's notice opens rests on the engine's own type file:
`prompt.submit` runs the UserPromptSubmit settings hooks for every
submission, and a task's notice is one of its origins.
