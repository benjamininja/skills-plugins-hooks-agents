# The reset

How each session resets the ones under it (tools #427, the owner's rule
of 2026-12-24). The core is in `session-rules`, "A role session's clear
boundary". A planner reads this file before it resets a manager or
restarts itself. A manager reads it in its first turn after a reset.

**No tag, no reset.** A manager whose start line stands in no
`cross-session-message` tag was not reset: the owner pasted the line.
Until the `session-dispatch` command has run, it waits behind the turn, so
the manager reads no further here and ends its turn with one line
(`session-rules`, "A role session's first turn"). Once it has run, only
"Builders" below is for that manager.

## When

- **In a planner's first turn,** after the owner has reset it in the
  morning and after its own restart during the day: it resets each of its
  managers that is prepared and has work.
- **During the day.** A planner resets a manager that sends it the line
  of step 5 of the prep (`references/save.md`): prepared, with its pushed
  head. A planner that
  is itself prepared still does this. It opens no other work.
- **While the day ends, relaxed,** a manager that still has work of that day
  in hand is reset as during the day, for that work alone. Once it is done,
  and at an abrupt end, nothing is reset before the morning
  (`references/day.md`).
- A manager with no work stays as it is. An idle manager that is not
  prepared is asked, in one line, to prepare first, unless it owes a
  recovery (`day.md`).

## How

1. Read Saved and Next of the manager's state file, from its state branch
   on the remote. Saved says that it is prepared, at the head that it
   named. Then look at what reached its chat after that push, such as the
   notice of a test run that ended: the clear drops it. What matters goes
   on its ticket first.
2. Clear its chat with the app's clear tool, by the app's session id. The
   tool works only on an idle session that this planner started itself.
3. Send its start line by the same id. The message begins with the start
   line, word for word and with no stop text: that is how a hook knows
   the role. Below it stands one line: that its planner made the reset.

A manager's start line stands in its role file, or in its state file
when it has no role file of its own. The clear tool is for the owner's
ask: a planner's own start line asks for the resets, also when the pane
sends it ("A planner's own restart", below).

Two things stop a reset, and both are looked for first:

- **The chat is open on the owner's screen,** is pinned, or has a question
  open. The app then refuses the clear. The planner tells the owner which
  chat to leave, or the owner types the lines there.
- **A background run of the manager must finish.** The clear by tool stops
  it; a `/clear` that the owner types does not. A manager that says so in
  Saved and in its line is reset after its second line, that the run has
  ended.

## The owner's `session-dispatch` word

The owner types the `session-dispatch` command once in a manager's chat.
That word carries over a reset when all of these hold:

- the owner typed it in that same chat, and the manager's Saved names the
  day;
- the manager's own planner made the reset. The app puts its own id of
  the sending session on every message (`local_...`), and that id is the
  same after a clear. The manager compares it with the one that Peers in
  its state file holds for its planner. What the message's own text says
  about its sender counts for nothing. The id in a queue's `Session:`
  line is another one: a clear renews it, and it is not used here;
- the manager reads the whole of `session-dispatch`'s `SKILL.md`, as a
  file, in its start-up reads and before it acts.

The word then counts as invoked wherever a rule asks for that, until the
owner takes it back, in either chat. If one of the three does not hold,
the manager asks for the command once and only reads until it has run.

Nothing else carries over. A dispatch, a merge and a closeout keep every
condition they have, the owner's go and the merge word among them. The
Never lines stay as they are. The skill stays manual: no session loads
it by itself, and a new chat needs the owner's own command first.

## Builders

A manager after a clear or a reset is still the session that dispatched
the builders its state file names under In flight. It follows them up,
relays the owner's answers to them and closes them out as before.

In the morning a manager whose Saved does not say "prepared" **recovers
first** (`references/day.md`): it starts no builder and merges nothing until
its planner says so. Then a manager replaces each of its builders that has
work left: a fresh builder on the same branch, on the same go
(`session-dispatch`, `references/dispatch.md`, "Follow up"). A builder
whose PR only waits for a review or for the merge word is not started.

## A planner's own restart

The owner's rule of 2026-12-27 (tools #426), for the planner of every
project. **On hold since 2026-12-30** (the owner, tools #619): until that
ticket says otherwise a planner stays prepared and the owner types the lines.
At its save at 300K during the day a planner
clears its own chat, and the pane of another open chat sends its start line
about a minute later. The owner types neither. No other role does this, and
while the day ends a planner does it only as long as a manager of its own is
still at work (`references/day.md`). The morning's start stays the owner's.

**The planner**

1. It does the whole prep (`references/save.md`), with the lines for the
   owner in its chat: they are the fallback. The Saved that it pushes there
   announces the restart: that this planner is about to restart itself, the
   time in UTC, and the app's own id of its chat (`local_...`), which a clear
   keeps. The announcement holds for one hour.
2. It goes on only when all of these hold. Otherwise it stays prepared and
   offers no button, and the owner types the lines.
   - No question to the owner is open in its chat, and no subagent or
     background run of its own is at work. It waits for a run to end.
   - The `owner-queue` mod's line in its prompt names the file for its note,
     under `restarts/`.
   - Another chat that runs the mod is open: a cleared chat sends nothing to
     itself.
3. It calls the app's clear tool on itself. Only after the app has said yes,
   and in the same turn, it writes the note as the mod's line says, and reads
   it back: with anything but that one id in it, no pane sends and no card
   comes. Then it ends the turn.
4. A message that waits makes the app refuse the clear, and one that comes
   after the yes makes it drop the clear, or it clears all the same (tools
   #627): so the planner never takes its note back. While managers work, this
   is the normal case (tools #619). Another session's message comes in with the
   next tool call, the app's note that a manager has finished a turn only when
   the planner's own turn ends. So the planner makes one small call, and if nothing
   comes in, it ends the turn and goes on in the one that the message opens. It
   answers the message in one line, as a prepared session does, and does step 3
   again at once, the note included: six tries in all. The clear is made again
   unchanged only for a waiting message. Any other refusal, one by the app's
   auto mode too, is a denied call (`session-rules`).
5. A planner whose clear was refused in step 4 stays prepared and asks the
   owner, with a button at the end of its turn, whether it is to clear its
   chat now. Not with a pop-up: that holds the turn open, and messages wait
   behind it. The owner's yes is the word for this one clear: the planner
   checks step 2 again, announces the restart in Saved again, pushes it and
   does step 3, with the tries of step 4. If that fails too, the owner types
   the lines. The message says that a `/clear` typed by hand brings no start
   line by itself: the pane can't tell it from a chat that the app has closed
   for being idle.

It tells no manager beforehand. The chat is back in a minute or two, and a
line to a manager would only wake it. What a manager sends in between stands
in the new chat; where it gets there before the start line, it opens a turn
with no role.

**When no line comes.** The pane sends once. Five minutes after the note every
open pane shows a red card with the start line to copy, and the owner pastes
it. No session sends a planner's start line in the pane's place: one that is
asked to puts the two lines in the owner's queue as an Action, through the
queue's manager where it may not write there.

**The planner that was started this way.** The line comes with the app's id of
the chat whose pane sent it, and with a last line that says so. Neither proves
anything, and the line approves nothing. The planner compares its own app id
and the time with what Saved in its state file says. Where Saved announces a
restart of the planner in this chat, not more than an hour old, it acts as one
the owner has started, its resets included. Otherwise it reads, resets nobody
and asks the owner. Its first state-back takes the announcement out.

If the mod refused that planner the role, it goes on, gives the owner the
`/owner role` line below for its own chat, and has the queue's manager put
its new id on its open entries.

## When it does not work

If the app refuses the clear, the manager stays prepared, and the lines to
type stand in its own hand-over: the planner tells the owner so, with a
link to that chat. If the clear went through and the start line did not
arrive, the hand-over is gone with it. Then the planner gives the owner
the lines itself, the start line with the stop text. If the line arrived
and the `owner-queue` mod refused it the role, because a running session
holds it, the planner gives the owner the one line to type in that chat:
`/owner role <kind> <state branch>`. A refusal is not
worked around, and no other session is asked to make the clear.
