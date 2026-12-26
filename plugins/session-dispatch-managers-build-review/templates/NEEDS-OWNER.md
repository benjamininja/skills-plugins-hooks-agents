# NEEDS-OWNER

What waits on the owner for this project, in one place. The
`owner-queue` pane reads the main checkout's copy of this file and no
other. This file is never committed: the project's `.gitignore` names
it.

Format:

- Two sections only: `## Decisions` and `## Actions`.
- One item per `### [ ] Title`.
- Fields are written `- Label: value`.
  - A decision carries Ticket, Context, Options, Recommended, Blocks,
    Raised.
  - An action carries Ticket, Steps, Context, Blocks, Raised.
  - `Ticket:` holds the ticket's full link. An entry belongs in the
    queue of the project whose repo holds that ticket.
  - `- Id: <id>` is the entry's id, written by the queue CLI: `d14` for
    a decision, `a9` for an action, counted up per project and never
    reused. **No agent writes or changes an `Id:` line by hand.** An
    entry without one is named by its title.
- Options are written `- Options: (a) ...; (b) ...` and
  `- Recommended: (a), because ...`. The pane shows one button per
  option.
  - Each option stands alone: it says in full what happens, and never
    refers to another option by its letter.
- Anything the owner types or pastes by hand goes in code marks, one
  value per mark, with no prose inside the marks. The pane draws a Copy
  button for each, under the field that holds it.
- A command the owner runs goes in a fenced block, one fence per
  command, written exactly as it is run. The pane copies it whole.
- Steps are numbered `1.`, `2.`, `3.` inside the Steps field. The pane
  draws one step per row, with that step's Copy buttons under it.
- `- Session: <id>` is required: the id of the session that acts on
  the answer, which gets it. For a builder's park that is the manager,
  who relays it. `/owner id` prints a session's id. The queue CLI
  refuses an entry with no `Session:` line or an empty one; the pane
  still reads an older entry without one.
  - A `/clear` gives a session a new id; a compaction keeps it. The
    `owner-queue` mod's claim moves the entries to the new id. The
    session sends the manager its new id only when the mod's line in
    its prompt says the take-over stopped part way
    (`references/parking.md`, "The Session line across a clear").
- Secrets are named, never written. No personal details of the owner,
  and no name the project keeps private.

Answers:

- A button in the pane writes `- Answer: ...` as the last field.
  **No agent writes, edits or removes an `Answer:` line on its own**;
  it leaves with its whole entry, once the answer is recorded.
- `Post comment` in the pane writes `- Note: ...`: the owner's comment.
  The entry stays open, and may hold several. **No agent writes, edits
  or removes a `Note:` line**; notes leave with the entry. A session
  that receives one answers it in full (`references/parking.md`, "The
  Note line and the Time line").
- Every message the pane sends to a chat has a `Time:` line. Act on a
  pane answer only while its entry is still in this file; a message
  with an old time is a repeat.
- An action may be marked `[x]` by the pane; ticked entries are deleted
  at the next state-back.
- Each entry says who raised it and when; the answer is recorded on its
  ticket.

## Decisions

## Actions
