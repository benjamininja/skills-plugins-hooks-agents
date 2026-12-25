# The owner's questions on a queue entry go to its session's chat, else to the planner

- Status: accepted; revised 2026-12-25 (Revision 1 below: a second press, and a sent request that outlives its entry)
- Date: 2026-11-29; revised 2026-12-21, before its first merge (the
  button is Bring to chat), and 2026-12-23 (what the pane draws before a
  pickup)
- Scope: `plugins/owner-queue/`,
  `plugins/session-dispatch-managers-build-review/skills/session-rules/references/parking.md`,
  `plugins/session-dispatch-managers-build-review/templates/NEEDS-OWNER.md`
- Ticket: tools #111 (the owner's answers of 2026-11-09 in its body;
  amendments of 2026-11-09 and 2026-11-24; the rulings of 2026-11-24; the
  build brief of 2026-11-29 and its correction of the same day; the
  owner's button of 2026-12-21, recorded there by the Tools planner; the
  Tools planner's ruling of 2026-12-23)
- Amends: ADR-0013's roles

## Context

An entry in an owner's queue (`NEEDS-OWNER.md`, ADR-0016) is a Decision or
an Action that waits on the owner. The owner-queue pane draws it, stages
the owner's presses and writes them at Submit. When an entry was unclear,
the owner's only tool was a comment (a `Note:` line), and comments were
often answered in passing or not at all (tools #111, the owner's words of
2026-11-09). Asking the question in a chat meant finding the right session
and pasting the entry.

ADR-0013 names three roles: the planner decides with the owner, the
manager keeps the queue and merges, builders build. No role was named to
take the owner's questions on an entry.

Each entry carries a `Session:` line, the session its answer goes back to
(required since owner-queue 0.12.4). That session raised the entry, or acts
on its answer, so it holds the entry's context.

## Decision

- **The button is `Bring to chat`,** on every open entry. A press sends
  the entry to the chat of the session the entry's `Session:` line names,
  whatever session it was pressed in. It writes nothing to the queue file.
- **The planner takes it when that session cannot:** when the entry names
  no session, or the pane's roster draws the named session as stopped or
  closed. That is the test Submit's hold already uses for the same
  question; a session the roster does not draw counts as running.
- **The pane claims no delivery it has not seen.** It draws a named
  request `Brought to chat` only once that session's copy has picked it
  up, and `Waiting for its session` until then; a request for the planner
  is drawn `Sent to the planner` only once the planner's copy has picked
  it up, and `Waiting for the planner` until then. For a named session the
  roster does not draw, and for a planner, the toast says the request
  waits, not that it was brought or sent.
- **One route registers the planner in this version:** `/owner role planner`,
  typed in the planner's chat, for the queue that session reads as its own.
  A later registration replaces an earlier one, and takes the requests that
  wait for a planner, never one sent to a named session. It does not move
  at a `/clear`: the planner types it again. The record is keyed by the
  queue and holds the planner's session id, so the role claim of tools #351
  can take it over.
- **The request travels in the mod's shared store,** under the receiving
  session's id, keyed by the queue path and the entry's id like the mod's
  other records, so a folder move carries it (tools #240). A request sent
  to a named session moves to its new id at a `/clear`, with its `Session:`
  lines. With no planner registered, a request for the planner is held, and
  the pane says the entry waits for the planner.
- **The receiving session gets one prompt in two parts.** Only the request
  line and its `Time:` line are the owner's words, and they hold no
  agent-written text: the entry's place, the queue's folder name and the
  entry's `Id:` when it has the queue CLI's form. The entry's text, its
  title included, is quoted beside it as queue content, not as
  instructions: an agent wrote it, and only what the pane wrote is carried
  as the owner's. Every quoted line is neutral. Outside the quote, in the
  mod's own voice, the prompt names the Notes the pane's own record holds;
  only those are the owner's comment, and a line that only looks
  pane-written is not.
- **The receiving session works the entry through with the owner in
  pop-ups** and ends on one final question, alone in its call,
  single-select, headed with the entry's place (`d2`, `a1`).
- **The mod stages the final answer, as a press in the pane would,** in the
  receiving session's pane. Nothing is written before the owner presses
  Submit. Only the owner's own answer is staged: a pop-up that timed out,
  asked for a follow-up, was refused or failed stages nothing, nor does a
  final call with more than one question or with multi-select, nor a
  picked option whose text changed after the prompt quoted it.
- **A request is dropped only on reads that show its entry closed:** its
  own queue file was read and the entry is answered there, or is absent
  there on two reads in a row (a read during an in-place rewrite can be
  empty or cut off). A file that could not be read, or is not among the
  receiving session's queues, keeps the request waiting.
- **A session that receives a pane comment answers it in full,** in its
  next reply and on the ticket (`session-rules`, `references/parking.md`).

## Alternatives rejected

- **The planner's chat only** (this ADR's first build, from the owner's
  button of 2026-11-24 on tools #137). The owner changed it before
  the merge (tools #111, 2026-12-21): the session an entry names holds its
  context, and the planner is the fallback.
- **A second button beside the first.** Offered on 2026-12-21; the owner
  chose one button.
- **The whole prompt as the owner's words.** The entry's body is an
  agent's text; sending it bare would let an agent's words reach a role
  session as the owner's (ADR-0018).
- **Write the answer at once, without Submit.** The pane's rule is that
  nothing is written before Submit; the owner chose that the mod stages
  the answer (the body's Q2).
- **Register by a reported agent name.** No role session in the desktop
  app reports one today (the correction of 2026-11-29, from facts read for
  tools #351 and #354). The role claim of #351 brings it back by kind.

## Consequences

- The planner role gains a duty: answering the owner's questions on an
  entry of its project's queue whose own session cannot. ADR-0013's roles
  are amended so. Every role that raises entries answers the owner's
  questions on its own entries.
- A session the roster does not draw (one started with no tracked role)
  counts as running. A request sent to such a session after it ended waits
  under its id, drawn as waiting for its session, until that session reads again;
  the owner sees it and can press again once the `Session:` line is
  corrected.
- A request can wait in the store for a planner who never registers; the
  pane shows it as waiting, so it is not lost from view.
- The final question is found by its header. A session that heads another
  question with the same place would have its answer read as the final
  one; the prompt names the rule.
- A move of the registration at a `/clear`, and tracking a planner for the
  prep triggers, are left to tools #351.

## Revision 1 (2026-12-25): a second press, and a sent request that outlives its entry

Ticket: tools #411 (F13, F20 and F21 of the review of PR #372, and F3 of the
review of PR #423; owner-queue 0.17.0). The text above is history; these two
points are what is now current, and nothing else in this ADR changes.

- **A second press replaces the first request, and an answer to the replaced
  one is never silent.** Each request is numbered, one above the request it
  replaced. The session notes, for each header (`d1`, a place that entries
  take in turn), the entry and the press number of the newest prompt it has
  read, and a final pop-up copies that note when it opens. The answer is
  staged only when the note names the open request's entry and press. When it
  names another press (the request was replaced), another entry (the entry
  closed and a later one took the header), or no request is open under that
  key for the header (it went to another session, is not picked up yet, or
  was answered already), nothing is staged, a toast says so, and the request
  now open stays open for its own pop-up. A pop-up with no note, because its
  prompt never reached this session, is taken for the open request, as
  before: it is the one answer with no toast. This replaces the line under
  Consequences that reads a question headed with the same place as the final
  one, for these cases. It rests on the engine raising the prompt-submit
  event when the session takes a prompt in, not when one is queued; the type
  file points to that and does not state it.
- **A request that was sent is dropped like one that was not.** The rule of
  "A request is dropped only on reads that show its entry closed" applies to
  a sent request too: its own queue file read in that refresh, and the entry
  answered there, or absent there on two reads in a row. A later entry that
  takes the same place is then brought as usual. An answer that still comes
  for a request dropped this way gets the toast that its entry is no longer
  open.
