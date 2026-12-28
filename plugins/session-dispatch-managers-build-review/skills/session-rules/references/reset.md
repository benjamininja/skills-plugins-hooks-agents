# The reset

How each session resets the ones under it (tools #427, the owner's rule
of 2026-12-24). The core is in `session-rules`, "A role session's clear
boundary". A planner reads this file before it resets a manager or
restarts itself. A manager reads it in its first turn after a reset, and
before it sends its planner's start line.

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
- **After the owner has ended the day** nothing is reset. The prepared
  sessions wait for the morning.
- A manager with no work stays as it is. An idle manager that is not
  prepared is asked, in one line, to prepare first.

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
ask: a planner's own start line asks for the resets. The owner types that
line while a planner's own restart is on hold (below).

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

In the morning a manager replaces each of its builders that has work
left: a fresh builder on the same branch, on the same go
(`session-dispatch`, `references/dispatch.md`, "Follow up"). A builder
whose PR only waits for a review or for the merge word is not started.

## A planner's own restart

**On hold since 2026-12-27, until the `owner-queue` pane sends the line**
(tools #563): a planner does its whole prep and stays prepared, and the owner
types the two lines. No planner clears itself, and no session sends a
planner's start line: one that is asked for it puts the two lines in the
owner's queue as an Action. The rest of this part is the rule as it stood before
the hold; the text that ends the hold rewrites who sends the line.

The owner's rule of 2026-12-27 (tools #426), for the planner of every
project. At its save at 300K during the day, a planner clears its own chat,
and another session sends its start line. The owner types neither. No
other role does this, and no planner does it once the owner has ended the
day: the morning's start stays the owner's.

**Who sends the line:** the project's docs manager, where it has one; else
its builder manager; else a session that the planner picks. Saved names it,
and Peers holds its app id.

**The planner**

1. It does the whole prep (`references/save.md`), with the lines for the
   owner in its chat: they are the fallback.
2. It goes on only when no question to the owner is open in its chat and no
   subagent or background run of its own is at work. Otherwise it stays
   prepared, and the owner types the lines.
3. It sends each of its managers, and the sender where that is another
   session, one line by the app id: prepared, the pushed head, who sends
   the start line, and that it clears itself as this turn ends. The last
   call of the turn is the app's clear tool, on itself.
4. A message that waits makes the app refuse the clear. The planner answers
   that message in one line in its next turn, as a prepared session does,
   and ends that turn with the clear again. After the third refusal it
   tells the sender so, and stops. The clear is made again unchanged only
   where the app names a waiting message:
   any other refusal, one by the app's auto mode too, is a denied call
   (`session-rules`), and the owner types the lines.

**The sender**

1. It looks at the planner's chat until it is empty, which takes about a
   minute, and then waits two minutes more. The `owner-queue` mod can count
   the cleared session as running for 90 seconds after its last sign, and
   refuses the role to a line that comes sooner.
2. It looks once more right before the send: where a start line stands in
   that chat already, it sends nothing and is done. Otherwise it sends the planner's
   start line by the app id, word for word. Below it stands one line: that
   it is sent for the planner's own restart.
3. When the third try was refused, the chat is not empty ten minutes after
   the planner's line, or the planner does not start, it makes no second
   try. The two lines go in the owner's queue as an Action, through the
   queue's manager where the sender may not write there.

From the planner's line until its start, no manager sends it anything else:
what they have goes on the ticket. A manager that prepares in that time says
so in its Saved, where the planner's first turn reads it.

**The planner that was started this way** compares the id the app puts on
the message with the id that Peers holds for the sender its Saved names. Any
other id starts no reset, one of another session in Peers too: the planner
reads, and asks the owner. The line approves nothing, as a manager's does
not. Otherwise the planner acts as one the owner has started, its resets
included.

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
