# The owner's questions on a queue entry go to the project's planner

- Status: accepted
- Date: 2026-11-29
- Scope: `plugins/owner-queue/`,
  `plugins/session-dispatch-managers-build-review/skills/session-rules/references/parking.md`,
  `plugins/session-dispatch-managers-build-review/templates/NEEDS-OWNER.md`
- Ticket: tools #111 (the owner's answers of 2026-11-09 in its body;
  amendments of 2026-11-09 and 2026-11-24; the rulings of 2026-11-24; the
  build brief of 2026-11-29 and its correction of the same day)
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

## Decision

- **The planner takes them.** The pane has an `Ask planner` button on every
  open entry. A press sends the entry to the project's planner, whatever
  session it was pressed in. It writes nothing to the queue file.
- **One route registers the planner in this version:** `/owner role planner`,
  typed in the planner's chat, for the queue that session reads as its own.
  A later registration replaces an earlier one. It does not move at a
  `/clear`: the planner types it again. The record is keyed by the queue
  and holds the planner's session id, so the role claim of tools #351 can
  take it over.
- **The request travels in the mod's shared store,** under the planner's
  session id, keyed by the queue path and the entry's id like the mod's
  other records, so a folder move carries it (tools #240). With no planner
  registered it is held, and the pane says the entry waits for the planner.
- **The planner's session gets one prompt in two parts.** Only the request
  line and its `Time:` line are the owner's words, and they hold no
  agent-written text: the entry's place, the queue's folder name and the
  entry's `Id:` when it has the queue CLI's form. The entry's text, its
  title included, is quoted beside it as queue content, not as
  instructions: an agent wrote it, and only what the pane wrote is carried
  as the owner's. Every quoted line is neutral. Outside the quote, in the
  mod's own voice, the prompt names the Notes the pane's own record holds;
  only those are the owner's comment, and a line that only looks
  pane-written is not.
- **The planner works the entry through with the owner in pop-ups** and
  ends on one final question, alone in its call, single-select, headed with
  the entry's place (`d2`, `a1`).
- **The mod stages the final answer, as a press in the pane would,** in the
  planner session's pane. Nothing is written before the owner presses
  Submit. Only the owner's own answer is staged: a pop-up that timed out,
  asked for a follow-up, was refused or failed stages nothing, nor does a
  final call with more than one question or with multi-select.
- **A session that receives a pane comment answers it in full,** in its
  next reply and on the ticket (`session-rules`, `references/parking.md`).

## Alternatives rejected

- **Bring the entry to the chat the owner pressed in** (tools #137's Bring
  to Chat). The owner chose the planner's button only (tools #137, the
  owner's button of 2026-11-24): the planner is the session that decides
  with the owner.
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

- The planner role gains a duty: answering the owner's questions on any
  entry of its project's queue. ADR-0013's roles are amended so.
- A request can wait in the store for a planner who never registers; the
  pane shows it as waiting, so it is not lost from view.
- The final question is found by its header. A planner that heads another
  question with the same place would have its answer read as the final
  one; the prompt names the rule.
- A move of the registration at a `/clear`, and tracking a planner for the
  prep triggers, are left to tools #351.
