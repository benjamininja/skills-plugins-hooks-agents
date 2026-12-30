# owner-queue

A Claude Code mod that shows what is waiting on the owner: the decisions and
by-hand actions listed in a project's `.claude/memory/NEEDS-OWNER.md`.
A decision is answered by pressing one of its options, or by typing an
answer, and `Submit`. `Post comment` stages typed words, as a comment or as
the answer; nothing is written or sent until `Submit`. An entry closes when
it is answered or marked done, as a press on its title would close it (0.11.1).

- A band above the prompt gives the counts and a `Show queue` / `Hide queue`
  button.
- The pane's first line gives the mod's version. Its footer names the file
  it read and links to it.
- The pane lists each item, collapsed by default. An open item has
  `Copy name` (one line: its place, title and ticket), `Copy all` (the title
  and detail as plain text) and, on the last row, `Mark done`. Every `code`
  span has a `Copy: ...` button directly under the field that holds it. A
  field written `1. ... 2. ... 3. ...` is drawn as a list, one step per row,
  and each step's buttons sit under that step. A
  line separates the entry's text and options from these buttons.
  `/owner show` prints an entry in the chat, where the mouse can select it.
- Message back: an entry carries `- Session: <id>`, the session its
  answer goes back to (required; 0.12.4). That session's own copy of the mod sees the
  pane-written `Answer:` line (or the item marked done) at its next read
  and says it in its own chat as the owner's words, once; a closed session
  gets it when it is next opened. A `/clear` gives a session a new id (a
  compaction keeps it), and a cleared session is not opened again, so a
  role session's entries follow its role, not its id: the role's next
  session claims the role (Tracked sessions, below) and takes over the
  earlier session's `- Session:` lines, in every queue the pane reads
  (never an `Answer:` or `Note:` line, and never an entry that names a
  third id), with its records of what it was already told, and toasts how
  many entries it re-keyed. A session with no role is not moved at a
  clear (0.14.0). `parking.md`'s rule in the `session-rules` skill is the
  fallback for a session without the mod, or when a take-over stopped.
  Submit says in the pressing session only
  the entries that name it or name no session. The mod tells each session
  its id in the system prompt, and `/owner id` prints it (and, for a
  tracked session, its start line's path; see "Tracked sessions and start
  lines").
- A fenced code block inside an entry is one chunk: the pane draws it
  under the field or step that holds it, with one `Copy block N` button
  that copies it with its line breaks.
- For whoever writes an entry: anything the owner types or pastes by hand
  goes in code marks, one value per mark, with no prose inside; a command
  the owner runs goes in a fenced block; steps are numbered `1.`, `2.`.
- An open decision draws every option in full as text, then one row of
  short `Choose (a)` buttons, the recommended one marked, then a row of
  `Copy: ...` buttons, one for each `code` span of the options.
- A pressed option, `Mark done`, a typed comment and a typed answer are
  only staged. The row says so in green, and pressing the same option or
  `Mark done` again takes it back (once pressed, `Mark done` reads `Not done
  after all`). `Submit (N)` then writes everything
  staged in one pass: a `Note:` line per comment, an `Answer:` line per
  decision, a ticked box per item marked done, and one message to the
  session's chat as the owner's words. `N` counts each staged option,
  answer, done mark and comment. `Clear` drops all that is staged. Until
  `Submit`, the file holds no line for it and no chat has heard of it.
- **Options changed after the press (0.12.3).** At `Submit` each pressed
  option is checked against the entry as the file holds it then. If the
  entry's Options line is now malformed, no option has the pressed key, or
  the pressed option's text changed (white space aside), no `Answer:` line
  is written for it: the press is dropped, the toast
  counts it, and the entry's row says its options changed and to press
  again. The rest of the same `Submit` is written as before. A typed answer
  and a done mark are not checked this way.
- **One guarded write to a queue file (0.13.2).** Every write the mod
  makes to a queue file (`Submit`, the re-key of a claim, and `Change
  answer`) goes through one function. It takes the file's version, reads the
  file, makes the new text from it, reads the file again and writes only if
  the text is the one it started from, with the engine's `ifVersion`, which
  takes turns with the same write in every session that shares the
  configuration directory. A file that changed is made again from its newest
  text, three tries in all. A `Submit` that is still refused after three
  tries writes nothing to that file and stores no record: what was staged
  for it stays staged, `Submit (N)` stays, and the toast says to press it
  again; a queue file that was written in the same `Submit` is cleared as
  usual. A write that rejects is not tried again (the file may be part
  written): nothing is cleared and the toast names the failure. What is
  staged for a file is kept from right before the write call to that file
  until a write to it has succeeded, and no read of the queue takes it out,
  even when the next reads find its entries gone (the file may be cut short)
  or answered (the write may have left half an `Answer:` line). A busy
  refusal keeps nothing more than before. At the next `Submit` a kept
  choice never replaces an answer that is not its own: an `Answer:` line that
  is the beginning of the line the failed write was making is that write's
  half line, and the whole answer replaces it; any other answer stands, that
  entry gets no write, and a toast names it and points to `Change answer`. A
  kept comment is added whole, and a half `Note:` line of the failed write
  stays in the file. `Submit` clears only what it wrote and only where the
  staged value is still the one it wrote: a choice staged on another entry,
  or a comment added to an entry that stays in the list, while it ran stands.
  Something staged during the run that was not written and is no longer
  staged is named in a toast after the next read: a changed choice on an
  entry this `Submit` answered (the toast points to `Change answer`), and a
  comment on an action this `Submit` marked done. The count in a toast is
  read after the next read of the queue. The file is
  written first, then this session's own records, then the pane's shared
  ones; if a record fails after the file landed, what was staged is cleared
  and the toast says the record failed. A claim whose re-key is refused says
  with the session's next prompt that its take-over stopped part way. Left open: a plain write by another
  process, such as the queue command, between the engine's version check and
  its write (microseconds).
- **`Type an answer` (0.13.3).** An open decision the pane draws no options
  for (its Options line is malformed, is empty, or the entry has none) shows
  `Type an answer` under the options note, where the `Choose` buttons would
  stand. It opens the same box `Post comment` opens, with what was typed kept,
  and in that box Enter stages the typed text as the answer, not as a comment
  (the line under the box says which), while the entry has no `Answer:` line;
  once another pane has answered it, Enter stages a comment again, and the
  line under the box says that. A box opened by `Post comment`
  works as before: Enter stages a comment, which leaves the
  entry open. While a draft file is open no input field is drawn, so the send
  buttons are used there. The raw Options text stays drawn, and the note of a malformed
  line ends with "Or press Type an answer: what you type is written as the
  Answer line on Submit." On `Submit` the pane writes the `(other)` answer
  line as for any typed answer. Nothing else is new: the entry is never left
  with no control.
- An answer, a comment and Bring to chat have a `Time:` line, the moment the
  owner pressed or typed. A message with an old time is a repeat. A done mark
  carried to another session has its time inside the sentence; in the chat of
  the session where the owner pressed Submit, the time stands in the first line
  of the message. A prep request and the start line sent for
  a planner have no `Time:` line.
- An answered decision moves to "Answered, waiting for pickup", where
  `Change answer` opens it again.
- `Post comment`, on every open entry, sits on the last row beside
  `Mark done` and opens a one-line field under that row, below a line,
  with `Cancel` beside it and a box that shows what is typed in full. What
  is typed is staged, as an option is: it waits for `Submit`.
  - `Write in editor`, beside `Post comment`, is for a longer text: it
    opens a draft file in the system's text editor. What is saved there
    shows in the box within 15 seconds, and the send buttons stage it, as one
    line, on the same path as typed text. The draft files are in the mod's
    own `drafts` folder, in the plugin's folder, inside the live clone and
    gitignored; a staged or cancelled
    draft is emptied. `Copy path` gives the file's path where no editor
    could be opened.
  - `Send comment`, or Enter in the field (unless `Type an answer` opened
    the box on a decision with no `Answer:` line yet, where Enter stages the
    answer): the comment is staged, drawn in
    green as "Comment, not submitted: <text>", and the box closes. An entry
    may hold several, beside a chosen option or a done mark. On `Submit` the
    pane adds `- Note: <text> | pane, <day> <time>, session <id>` to the
    entry, which stays open and shows "You said, <time>: <text>". The time
    is that of `Submit`.
  - `Send as answer`, on an open decision: the typed text is staged as the
    decision's `(other)` choice, drawn as "Chosen, not submitted: (other)
    <text>". It replaces a pressed option, and a pressed option or a later
    typed answer replaces it. On `Submit` the pane writes
    `- Answer: (other) <text> | pane, ...` and the decision moves to
    "Answered, waiting for pickup".
  - `Cancel` closes the field and drops what was typed. A second press on
    `Post comment` does the same, without a word; a draft file is emptied.
    Empty text is refused. A staged comment is dropped by `Clear`, or when its entry
    leaves the queue file; it stays on an entry that has been answered.
  - On `Submit` the text is said in the pressing session's chat when the
    entry names that session or names none. Otherwise the session the entry
    names says it in its own chat at its next read, once, as for an
    option's answer.
  - Typed text is kept as one line; a code fence in it is dropped.
- The pane keeps its own record of the `Answer:` and `Note:` lines it
  wrote. A line it did not write is flagged and is never carried to a
  session, so text typed into the file by anything else is not taken for
  the owner's. The flag under a `Note:` line says what is known: "The pane
  has no record of this line. Check it before anyone takes it as the owner's
  words."
  - A comment typed on an entry that the same `Submit` marks done, and any
    comment of an earlier `Submit` that the raising session has not read, is
    carried with the done mark, in the words of a comment, once (0.21.3).
  - A `Note:` line keeps its record when a manager changes the entry's title:
    it is the pane's when the record holds exactly that line, time included,
    under a title no open entry of that queue has. An `Answer:` line does not:
    it belongs to the question it was given to, and under a new title it is
    flagged (0.21.3).
- One queue for every session of a project: from a git worktree the pane
  reads the main checkout's file. When it cannot find the main checkout it
  reads the session's own copy and says so in bold. Other projects' queues
  the owner lists are read too (see "One queue per project, many in one
  pane").
- `Refresh` reads the file now. It is also read every 15 seconds, and no
  longer after each tool call (0.23.1, #344); only an `AskUserQuestion` in
  the main thread is followed by a read at once, each one, not the final
  question alone.
- The pane never opens by itself: `Show queue` or `/owner` opens it, and a new entry only updates the status line and shows a toast.
- `/owner` opens the pane and prints the counts. `/owner show` prints every
  entry into the transcript, and `/owner show a2` or `/owner show d1` one
  entry. A pane's text cannot be selected with the mouse; the transcript's
  can.
- With no `NEEDS-OWNER.md` anywhere, the project's own and every listed
  one, the band and the session's id line are hidden. A toast says that the
  session's own file was not found, `/owner` still opens the pane, and claims
  and prep requests still work.
- A session loads the mod once, at launch. A session started before an
  update keeps the old copy; the version line shows which one is drawing.

## Bring to chat (0.13.0)

The owner's questions on an entry go to the chat of the session the entry's
`Session:` line names, and to the project's planner when it names none or
that session is not running (#111, ADR-0014). The receiving session works
the entry through with the owner in pop-ups and ends on one final question;
the mod stages its answer for `Submit`.

- **Where a press goes.** To the session the `Session:` line names, unless
  the pane's roster draws that session as stopped or closed (the test
  Submit's hold uses). A session the roster does not draw, one started with
  no tracked role, counts as running. Otherwise to the registered planner,
  and with none registered the request is held. The toast says which:
  `Brought to the chat of <session>` (or `Brought to this chat`),
  `Waiting for session <id>` for a named session the roster does not
  draw, or `Waiting for the planner` (or `Held for the planner`) with the
  reason.
- **The planner registers itself.** A session that claims the planner role
  (Tracked sessions, below) becomes the planner of the queue it reads as
  its own; a later claim replaces an earlier one. The claim carries the
  registration through a `/clear` (F22 of #372, 0.14.0): no command is
  typed again.
- **The button.** `Bring to chat` is on every open entry: on a decision's
  row of `Choose (x)` buttons, on an action's last row (and there on a
  decision with no options drawn). An answered entry has none. A press
  writes nothing to the queue file and does not wait for `Submit`: it puts
  a request in the mod's store and toasts where it went. A second press
  sends the entry again and replaces the first request, with a mark of its
  own (0.17.0, below).
- **The hold.** With no planner registered, a request for the planner is
  held and the toast says to type `/owner role planner` in the planner's
  chat. With the receiving session drawn as stopped or closed, it waits
  until that session reads the queue again. Every pane draws
  `Brought to chat` on an entry its named session has picked up,
  `Waiting for its session` on one that session has not picked up yet,
  `Sent to the planner` on one the planner has picked up, and
  `Waiting for the planner` on one it has not picked up yet. A request
  whose queue file could not be read is kept, not dropped, until a read
  finds its entry answered, or two reads in a row find it gone. A request
  that was already sent goes the same way, on the same two reads (0.17.0), so
  a later entry that takes the same place is brought as usual; an answer that
  still comes for a request dropped so gets the toast that its entry is no
  longer open. An option changed after the prompt went out
  stages nothing when the final answer picks it. A planner that
  registers takes every request for its queue that waits for a planner,
  held or left with an earlier planner, never one sent to a named session.
  At a claim, every request of the earlier session moves to the new id with
  its `Session:` lines, its sent mark taken off, so the new chat is sent it
  again (F15 of #372).
- **The prompt.** The receiving session's own copy of the mod picks a
  request up at its next read and submits one prompt. Only its text, the
  request line and its `Time:` line, is the owner's words, and it holds no
  agent-written text: `Bring to chat: d2, queue <repo folder>`, with
  `, entry d14` when the entry has an `Id:` line of that form. Beside it
  the model reads, from the mod and not as the owner's words, what to do
  and the entry quoted as queue content: its title, its fields, its `Note:`
  lines numbered (`Note 1`, `Note 2`) and its blocks indented, so nothing
  inside the quote can pass for a field. Outside the quote, in the mod's
  own voice, it says which numbered Notes the pane's own record holds:
  only those are the owner's comment, so a line that only looks
  pane-written is not taken for the owner's. The
  prompt asks for one final question, alone in its call and single-select,
  headed with the request's own header (0.17.0): the entry's place (`d2`), a
  space and the request's mark, for example `d2 k3f`; for a decision its options are the
  entry's options, each label starting with its key, and for an action
  `Mark done` and `Keep open`. For a decision the pane draws no options
  for, the prompt says the entry draws no options, and that the final question
  must say that only a typed answer counts (Other), since a label picked there
  stages nothing (0.13.3).
- **The mark, and how an answer is matched (0.17.0).** A place (`d1`) is one
  that entries take in turn, so it names no request. Each press makes a mark
  for its request: three characters of `a-z` and `0-9`, different from the
  mark of every request in the store. It is kept in the stored request, so it
  holds through a reload of the mod and a `/clear`. The final question's
  header is the place, a space and the mark (the chip reads `d1 k3f`), and
  the receiving copy stages an answer only when the question's header, read
  trimmed and in lower case, equals the header of an open, sent request under
  that session's key. The checks after that are as before. Nothing is matched
  by the place alone, not even when one request is open. Two answers get a
  toast and stage nothing, and spend nothing: a header of that form that
  names no open request (the request was replaced by a second press, answered,
  moved to another session, or its entry closed), and the place alone while a
  sent request holds it (the mark was left out; the toast names each request
  that holds the place, by its title and with its own header). With no request
  open for a place, a question headed with it is no concern of the mod. A
  request stored by 0.16.0 has no mark: a sent one is matched by nothing, and
  one not sent yet gets its mark as it is sent. The session is trusted to
  copy the header as told. A header that only nearly matches (`d1k3f`,
  `d1-k3f`, `d1 k3`) is not of the form of a mark or the place alone, so it
  stages nothing and gets no toast; the request stays open for the right
  header. A request moved at a claim or a planner's registration gets
  a new mark when it is sent again.
- **The final answer.** The receiving copy reads the answer to the question
  with that header. Typed text (or an answer that is no label) is
  `(other)` text on a decision and a comment on an action; an answer equal
  to a label is that option, `Mark done` a done mark, `Keep open` nothing,
  except that text the owner typed for a decision whose prompt had no
  options is `(other)` text even when it equals a label (0.13.3).
  It is staged in the receiving session's pane, as a press there would stage
  it; nothing is written until the owner presses `Submit`. Nothing is
  staged, and a toast says why, when the pop-up timed out, asked for a
  follow-up, was refused or failed, or the final call held more than one
  question or was multi-select. Either way the request is spent; press
  `Bring to chat` again for another round. **One case keeps the request
  (0.13.3):** a label picked as the answer to the final question of a
  decision whose prompt had no options to pick from. Nothing is staged, the
  toast says that only typed text counts and that the request stays open, and
  the receiving session asks the same question again; typed text is staged
  as `(other)` and spends the request as before. The request is also spent,
  as before, by every other reason above, and by a picked label on an action
  or on a decision that had options.
- **A pane comment** sent to a session is answered in full, in its next
  reply and on the ticket (`session-rules`, `references/parking.md`).

## Tracked sessions and start lines

A role session prepares at its boundary (session-rules, "A role session's
clear boundary"), and in the last step of that prep it gives its start
line: the committed constant from its role file, the same at every
boundary. The mod measures and prompts that prep, and stores the start
line; the
session's model never counts for itself. Each tracked session's own copy of
the mod does the measuring and pulls its instructions. No session pushes
another one a prep (#161, the planner's ruling). The one thing the pane sends
into another chat, since 0.24.0, is a cleared planner's own start line, on that
planner's own note (below, "A planner's own restart").

- **Tracked sessions** (0.14.0, ADR-0021). A role is known by its kind,
  its project and its state branch. The kinds are `planner`, `manager` and
  `assistant`: a text gives a kind when it holds exactly one of the three
  words, whole. The project is the queue file the session reads as its own.
  A session holds a role by a claim, which comes four ways:
  - its first prompt is a start line: it begins `Act as the` and holds
    `state branch`, typed, or sent by another session inside its frame (the
    heading and the tag, or the tag alone since 0.18.0; a message that only
    quotes one claims nothing), and since 0.20.0 behind one or more leading
    blocks of the app (`system-reminder`, `artifact-view-context`), each
    from its opening tag to its closing tag, with only white space between.
    A start line after any other words, or inside such a block, claims
    nothing. The kind is read from
    the role's words, the branch from the name after `State branch:`, with
    or without code marks. The first prompt is read (a role with no branch is the case below; a later start line, at the end of this item), at `prompt.submit`
    alone (0.20.0, #443: see "Where a start line is read"), and a slash
    command is not one. A message another session sent, or a background
    task's notice, that is no start line is not that first prompt (0.23.3,
    #555): the next prompt is read. A start line another session sent (origin kind
    `peer`) claims only when the role is free, as "Who may claim by a sent
    line" says. Since 0.25.0 (#627) a start line that opens a later prompt,
    sent or typed, claims too, also only while the role is free;
  - `/owner role <kind> [<state branch>]`. Any other word is refused, with
    a toast naming the three kinds. With no branch named, the one branch
    the project's records of that kind name is taken; with more than one,
    nothing is claimed and the toast lists them;
  - its main thread was started with an `--agent` role whose name (after a
    `plugin:` prefix) gives a kind. The start claims nothing: it keeps the
    kind, and the first prompt claims it, with the branch of a start line,
    or with no branch named (as for `/owner role`) when the prompt is no
    start line;
  - since 0.26.0 (#644), a cleared planner's chat takes back its role by the
    app's own id of the chat, at a prompt that is no start line and no slash
    command, as "A cleared planner's chat knows itself" says below. A start
    line of the planner itself, taken or refused, leaves this on; a line of
    any other role in that chat, a tracked one or not, taken or refused,
    turns it off until the chat's process starts again, for example after the
    app has closed the chat for being idle. After that the chat can take the
    planner's role back at its next prompt, unless another chat has claimed it
    since: a known limit. The way out is to clear the chat and give the line
    of the role it is for.

  Two toasts: a planner's start line that was not delivered, and a session
  that cannot write its own record, which other panes may then draw as
  stopped.

  A session that holds a role with no state branch takes the branch of a
  later start line of the same kind (`firstPrompt()`). A sent message that is
  no start line is the first prompt when an agent role is waiting.

  A start line with no kind, such as the consultant's, claims nothing.
  Stage builders and sessions with no role are never tracked and write
  no record. A compaction and a resume keep the id and claim nothing: the
  session keeps the record it has.
- **The claim.** It takes over from every earlier record of the same kind,
  project and branch that no claim has ended, oldest first: its `Session:`
  lines in every queue the pane reads, its delivered, noted and done
  records, its Bring to chat requests, its start line and, for a planner,
  the queue's planner registration. Each record taken over is marked
  `ended`. A running session whose record a later claim ended stops
  tracking, and its next prompt carries a line saying which role was
  claimed and when. A role of the same kind in another project, or on
  another branch, is never touched.
- **What ends a claim.** A `/clear` keeps the role in the process: the
  record says `cleared`, and the next id claims again by itself at its
  first read. An id a second clear ends before any read gets a record of
  its own, so the next claim takes it over too. This holds only when the app
  reports the end as a clear. The desktop app does not: there the record says
  `closed`, and the role comes back with the start line (see "A planner's own
  restart") or, for a planner since 0.26.0, with any first message that is
  no slash command, by the app's own id of the chat. Any other end (a resume into another conversation, a closed
  session) drops the role, and the record says `closed` until the role's next
  claim takes it over.
- **A take-over that stopped.** A part that fails, a failed read included,
  is not counted as moved: the earlier record is not ended, and a line
  with the session's next prompt says what was not moved and to send its
  id to the manager. The next claim tries again. A session record that
  cannot be read, because it is empty or cut or because the folder cannot be
  listed, is named in that line (`the record of <id>`, or `the session
  records`); the claim goes on with the records it has. A record's file is
  removed by hand once its session is known to be gone, or the line comes
  back at every claim.
- **How the session is told (0.15.0, #439).** The mod hands the session
  four lines as `additionalContext` from its `classic.UserPromptSubmit`
  hook, the route Bring to chat's briefing takes, and not in the composed
  prompt: a live session keeps the composed prompt of its first render,
  which it stored before any claim. The four are the role line (its
  role, its state branch and the path of its start line), the take-over
  that stopped, the records of its kind with no state branch that a named
  claim left alone, and the role another session claimed. The prompt that
  claims is read after the claim (the mod's `prompt.submit` hook runs the
  claim before its `next`, which runs the settings hooks), so a start
  line the owner types and an agent role's first prompt tell the session
  in the turn that prompt opens. So does a start line that another session
  sends (a manager's planner at a reset), which claims at `prompt.submit`
  too (0.20.0, #443; "Where a start line is read"). `/owner role` tells it
  with the next prompt. A refused sent line (below) is told the same way, in
  one fifth line. After a `/clear` that keeps the process, the new
  id's claim runs first, at that prompt. A line goes when its text
  differs from what this session id was last sent: once per change, and a
  new id has been sent nothing. The mod keeps that in memory, so after a
  reload the role line goes once more (it is read back from the session's
  record); the other three are not sent again. After a compaction the lines that are true go
  again with the next prompt, since the summary takes them out of the
  conversation. The one line left in the composed prompt is the session's
  own id. A line handed over stays in the conversation, so one that stops
  being true is taken back, once, by one line with a later prompt: a
  stopped take-over that a later claim finished, no record left alone, or
  a role claimed again after it was lost. The take-back says the earlier
  line no longer holds (for a stopped or left-alone line, also that
  nothing is to be sent to the manager for it). The role line has none:
  no command gives a role up, so it ends only through the lost-role line.
  A session opened again after another session claimed its role (a
  resume or a compaction that finds its record `ended`) is told so the
  same way, once, and does not take the role back by itself. A line whose words changed but whose fact
  still holds is sent again and takes nothing back. Only a claim that
  finished ends a fact (every session record read whole, nothing missed),
  and only one about the role it claimed (its kind and, for a line that
  names one, its branch): any other claim, one that could not read or
  stopped part way included, leaves the line as it was sent. A taken-back line leaves the sent list, so it goes again if its
  fact returns (the planner's ruling on #439).
- **The start line after a clear.** The mod sends nothing into a
  just-cleared chat on its own guess: after a clear the start line is typed by
  the owner, or sent by a manager's planner at a reset (#427), or, since
  0.24.0, by the pane for a planner that wrote its own note (below, "A
  planner's own restart"). All three claim, and the live
  check of 2026-12-26 saw a sent one give a manager its record, with its
  role and state branch, within five seconds (mod 0.19.0).
- **Where a start line is read (0.20.0, #443).** At `prompt.submit` alone,
  for any first prompt of a session with no role; an agent role claims
  there too. A message another session sends raises that event first, with
  its text in the `cross-session-message` tag alone, and the order a
  planner's reset raises is `classic.SessionStart` (startup),
  `session.receive`, `prompt.submit`, `classic.UserPromptSubmit`,
  `turn.start`. The event was never the fault: 0.14.0 and 0.15.0 missed a
  sent start line because the reader wanted the heading the engine adds only
  to the transcript's row (fixed in 0.18.0). The reads at `session.receive`,
  `classic.UserPromptSubmit` and `turn.start` that 0.16.0 added are gone, and
  so is the measuring tool that found this out. The cost: if a later engine stops
  raising `prompt.submit` for a first message, no start line claims until the
  mod is changed; `/owner role` still does. What the other hooks do besides
  stays: the settings event hands over the role lines and takes the card's
  title, and `turn.start` claims again after a clear and marks the turn.
  **A prompt nobody typed uses no read up (0.23.3, #555).** When the origin
  kind is `peer` or `task-notification`, the text is no start line and no
  agent role waits for its first prompt, the next prompt is read as the first.
  A text the owner types, or a refused start line, still uses it up.
  **A later start line claims while the role is free (0.25.0, #627).** After
  the first prompt is used up, a start line that opens a later prompt, sent
  or typed, claims under the condition of a sent line: no record of the role
  runs, and the records are read whole. So the app's own note (a session it
  started finished a turn), another session's message, a typed word or a
  refused line before it no longer cost the chat its role, and a start line
  pasted later in an ordinary chat still takes no role from a running one. A
  late line that is refused says so in the one line of a refused sent line.
  **A cleared planner's chat knows itself (0.26.0, #644).** At any prompt
  that is no start line and no slash command (typed, another session's, a
  background task's notice, the app's own note), a session that holds no
  role, has no record of its own, waits for no agent role and has been given
  no start line of any role reads the app's own id of its chat and the
  session records, up to three times while one is caught mid-write. Of this project's records with that id in their
  `chat` field it takes the one with the newest heartbeat. It goes on only
  when that record is a planner's, names a state branch, is not `ended`, and
  is also the newest record of that role that no claim has ended, so a chat
  never takes back a role another chat has held since. It then claims under
  the condition of a sent line: only while no session of the role runs. A
  session started from a chat's shell (`CLAUDE_CODE_CHILD_SESSION` set, or
  not readable) never counts as that chat, whether the planner runs or not:
  it has no chat id, and its record no `chat` field. A refused try is
  quiet, with no toast and no line, and the next prompt tries again; after
  one whole read with no match the session does not look again. A role taken
  this way uses up the first prompt, so a later start line claims only while
  the role is free (#627). A chat that
  took its role back this way is told once, beside its role line and not
  again after a compact, a fixed text of the mod with nothing from a file in
  it: that it is the planner's chat by the app's id and was cleared, to load
  `session-rules`, follow the read list and act on the planner's start line as
  committed in the project, that a first message of the owner's own is
  answered first and any other is something that came in, and that the owner
  clears the chat and gives another role's start line to have that role
  there. A start line pasted as the first text, inside the app's
  `<pasted_content>` tag, is read as a start line, so another role's line
  gives that role and not the planner's. It counts as a typed one: as the
  first prompt it takes the role even from a session that runs.
- **Who may claim by a sent line (0.20.0, #443, the owner's decision of
  F11).** A start line whose origin kind at `prompt.submit` is `peer` claims
  only when the role is free: no record of the same kind, project and state
  branch runs (`busy` or `idle`). A record that is stopped, closed, cleared
  or ended is free. When it is refused, no record is written and no queue
  entry, store record or start line moves; the mod toasts, and the session
  is told once, in one line with the next prompt, the `/owner role <kind>
  <state branch>` command that takes the role. A typed start line, an agent
  role and `/owner role` are not asked, so the owner can still take a role
  from a running session. A refused line uses up the first prompt, but since
  0.25.0 a later start line claims once the role is free (#627). A role whose session records cannot be read whole
  is not known to be free: the mod reads them up to three times over a short
  wait (a record read while its session rewrites it passes), and if they are
  still not whole it refuses the sent line, with a line that says the records
  could not be read. A session that already holds a role with no state branch
  is not given a running holder's branch by a sent line either, and the line
  says it keeps its own role. The refusal line is said once, to the session
  it was made for.
- **The store.** Four folders in the mod's own data folder, beside
  `drafts`: the plugin folder, which is inside the live clone (see Install).
  The plugin's `.gitignore` names all four, so they are never committed:
  - `sessions/<id>.json`: each tracked session's own record. Only that
    session writes it, except that a later claim marks it `ended`. It holds
    its role and name, its kind, project and branch, its state (`busy` at a
    turn's start, `idle` at its end, `closed` or `cleared` at the session's
    end, `ended` once claimed), the
    time of its last turn start and end, its context tokens, and a
    heartbeat written every 30 seconds.
  - `requests/<id>.json`: a prep request. Only the pane writes it, when the
    owner presses End of Day (its time alone) or Prepare (0.18.0: its time
    and `"why": "prepare"`).
  - `start-lines/<id>.md`: the session's start line, and nothing else.
    Only the session writes it, whole, in the last step of its prep.
  - `restarts/<id>.md` and `restarts/<id>.sent` (0.24.0): a planner's note
    that its own clear is done, with its app id and nothing else, and the
    marker of the one chat that sent for it. Only a planner writes the note;
    only the pane writes and removes the marker.

  The records are files, not keys in the mod's `$.store`, which they were
  made for when `$.store` was one JSON file with no compare-and-set: two
  sessions writing it at the same moment could lose a write. The engine has
  `ifVersion` now, on `$.store`, `$.fs.write` and `$.fs.remove`. The guarded
  write to a queue file (0.13.2, above) has used it since then, and 0.24.0
  uses it for the `.sent` marker too, created with `ifVersion: 0` so that one
  chat alone sends. `$.fs.remove` takes the note and the marker
  away when the role runs again. Neither the records nor the start lines are
  removed: a start line is emptied on a claim, and a record is written again
  with the state `ended`.
- **What the pane shows of a session.** A fresh heartbeat means running,
  busy or idle as the record says. `closed` means closed. A heartbeat three
  beats stale with no `closed` means stopped. Stopped and closed are drawn in
  red, each with its own word.
- **The write route.** A tracked session is told the exact file for its
  start line, `start-lines/<id>.md` under the mod's folder, in its role
  line (above), and `/owner id` prints it. In the last step of its prep the session
  writes the start line, whole, with its file tool. It replaces the file
  and never appends. A session that works on after its prep writes it
  again before its turn ends.
- **Fresh or stale.** A start line is fresh when its file time is at or
  after the session's last turn start. A turn that starts later makes it
  stale.
- **The triggers.** Each is sent once, and never while the start line is
  fresh. Only a turn of work that starts after it re-arms a trigger; the
  prep turn the instruction starts does not, so a prep that ends with no
  start line (Esc, a denied write, a question back) is not sent again
  until a turn of work has run. The instruction asks for the prep
  for a clear. The session's own mod sends it into its own chat, and only
  while the session is idle, so a busy session gets it right after its
  current turn:
  - it has been idle 45 minutes after a turn, unless it has saved and
    grown by less than 20,000 tokens since (0.25.1, below);
  - the owner pressed End of Day;
  - the owner pressed Prepare on its card (0.18.0, below).

  The mod sends no context trigger (#395, 0.14.0). A start line that a claim
  moved is `used`, not fresh, until the session writes its own: it does not
  stop a request (End of Day or Prepare), and the due mark ignores it. The
  idle trigger still reads it as fresh, as before.
- **Start lines**, a page of the pane (0.18.0; a section of the queue page
  before): one card per tracked session, with a name, its role and state,
  and `Copy start line`, which copies the file whole. The rest of the card
  is under "What is new in 0.18.0" below.
- **End of Day**, in the pane's top row beside `Refresh`: it writes a prep
  request for every running tracked session with no fresh start line. Each
  takes it at its next read, once its turn has ended. A stopped or closed
  session whose start line is not fresh is drawn in red as "no start line,
  closed" (or "stopped"); its last start line stays as it was. With a fresh
  start line the card shows its state alone.
- **Prepare** (0.18.0), on a card beside `Copy start line`: the same
  request, for that one session, with a reason of its own. `requests/<id>.json`
  holds `{ "at": <time>, "why": "prepare" }`, and the session's prompt says
  the prep is for a clear: `session-rules` plans no compact, and one is
  asked only on the owner's own word. `why` is a fixed key, never free text:
  the mod chooses the words. A busy session takes it after its turn, as at
  End of Day, and the toast says so. With a fresh start line, or a session
  that is not running (stopped or closed), nothing is written and the toast
  says why. A request file of 0.17.0, which holds its time alone, is still
  read, as End of Day's. When a prep is sent by itself (the idle trigger)
  is unchanged, except that since 0.25.1 (#632) a saved chat that has grown by
  less than 20,000 tokens since its save is left out.
- **A claim's start line.** The claim moves the start line to the new id:
  the new file gets the text, the old one is emptied, and the row says
  `used` until the session writes a new one. An ended or cleared id's row
  is no longer drawn.
- **Held for a session that is not running.** When Submit sends an answer, a
  Note or a done mark to a tracked session that is stopped or closed, the
  toast names it and says the item is held. The pane lists every such item
  under "Held for sessions not running", so none sits unseen. It is drawn on
  the queue page, and it ignores the project filter, so an item for a hidden
  project is listed too; the Start lines page does not draw it. A session with
  no record, such as an untracked builder, cannot be judged: it gets no
  held toast.
- **A planner's own restart (0.24.0, #563).** The mod cannot tell a `/clear`
  from a closed chat (the app reports a clear with a reason that leaves the
  record `closed`), and a cleared chat runs no mod before its first message,
  so another open chat sends the start line. Since 0.26.0 any first message
  that is no slash command gives a cleared planner's chat its role by the app's id (above), and the
  line is a nudge for a chat to which nothing comes. The mod does not guess:
  a planner's role line tells it to write `restarts/<session id>.md`, with the
  app's own id of its chat (`local_` and a UUID, the id a clear keeps; it is
  not the session id) and nothing else, after the app has said yes to its
  clear of its own chat.
  Only a planner's line carries that sentence. Every open chat's pane, role
  or not, reads `restarts/` at each of its reads and tidies there; it sends
  only at its 15-second clock's read, never at the read its start awaits, at
  a Refresh or at any other (a chat that is opened is not yet known to hold a
  role, and the owner may be typing the start line into it). It acts on a
  note only when all of these hold: the note holds one id of the form `local_` and a
  UUID; it is 20 seconds to 30 minutes old (from 1 minute before 0.26.0); it is as new as the record's last turn
  start (a message before the clear makes the app drop it; since 0.25.0, #627,
  a clear that a message crossed counts all the same: the last turn began
  less than a minute after the note and never ended, its `turnEnd` set but
  before its `turnStart` (a resume writes `turnEnd` as 0, which says nothing). While such a record still looks busy or idle the note stays,
  neither tidied nor sent; once it is down it counts. A turn that ended still
  means the app dropped the clear); the record is a
  planner's, is not `ended` and does not count as running (closed, cleared
  and stopped records, and a `busy` one with a heartbeat more than 90 seconds
  old, all pass); no other record of the same kind, project and branch runs;
  and the planner's own start line is there, not empty, and names the record's
  kind and branch (its age is not asked since 0.24.1). The chat that creates `restarts/<id>.sent` with `ifVersion: 0`
  sends, once, after reading the records again: the start line word for word,
  and below it one line: `Sent by the owner-queue pane for this planner's own
  restart.`, and since 0.25.0 that no reply to the sending chat is expected,
  and that a chat that already holds another role, or has already started
  from this line, does nothing with it.
  The start-line file goes whole, so what stands below the line in it goes too.
  There is no second send, whatever comes back (`isDelivered` says only that
  the message was queued). Since 0.25.0 the sending chat writes into the
  marker how the try ended: its session id, the time, and `sent`, `judged
  again: no, <condition>`, `refused: <reason>` or `fault: <text>`. It writes
  with the version its own creation of the marker gave, so a marker removed
  meanwhile does not come back. The start line is never in it. If a record can't be read whole, at that read or at
  the second one right before the send, nothing is sent and no marker stays;
  the next read tries again. The new chat takes the role as any sent start line
  does. When the role runs again (another session of the role runs, the record
  is ended, or the same session runs again with a turn that began after the
  note), the pane that sees it removes the note first and then the marker; a
  failed removal changes nothing.
- **The red card of a restart that did not take (0.24.0).** In every pane,
  at the top of both pages and whatever the project filter says, a card
  names a planner whose note is 5 minutes to 12 hours old, whose chat has
  been empty since the note was written (or, since 0.25.0, since a message
  crossed its clear), and whose role still has no running
  session, with `Copy start line`. It is read from the files alone, so it
  also comes when no chat sent, or the chat that sent was closed, and it goes
  when the role runs. Held back: the owner's own clear, a chat that the owner
  or the app closes, the evening, and a clear the app refuses leave no note,
  so nothing is sent for them. With no other chat open nobody sends, not even
  the cleared chat itself when the owner types the start line into it.

### What is new in 0.26.0 (#644, a cleared planner's chat knows itself)

- **Any first message gives a cleared planner's chat its role.** A word of
  the owner's, another session's message, a background task's notice or the
  app's own note: the chat is known by the app's own id of the chat, which
  the record's `chat` field holds since 0.25.2, and takes back the planner's
  role it held while no session of the role runs. The rules and the text it
  is told are under "Where a start line is read" above. Nothing is to be
  pasted after a clear. A slash command is no such message: it gives no
  role. A refused start line of the planner itself leaves it on. A start
  line of any other role in the chat turns it off until the chat's process
  starts again, for example after the app has closed the chat for being
  idle; after that the chat can take the planner's role back at its next
  prompt, unless another chat has claimed it since (a known limit). Clear
  the chat and give the line of the role it is for, to have that role there.
  A manager's chat is not covered.
- **A pasted start line counts.** A start line inside the app's
  `<pasted_content>` tag, as the first text, gives its own role.
- **The pane's line comes after 20 seconds, no longer 60,** and still only
  once the old record is down. A clear that a message crossed is still
  judged by one minute.
- **Three points of 0.25.2's review:** the chat's id is read before the
  record is copied at a resume or a compact, so a change made meanwhile is
  kept; a reload of the mod in an open role chat gives its record the `chat`
  field; a `chat` field that is not of the app's form is read as none.
- Not seen live: two clears in a row of a planner, one typed by hand, with
  no pasted line, are Ben's use on #644.

### What is new in 0.25.2 (#643, a record holds its chat's id)

- **A session record gets one optional field, `chat`:** the app's own id of
  the chat (`local_` and a UUID, which a `/clear` keeps), read from the
  environment variable `CLAUDE_CODE_HOST_SESSION_ID`. It is read each time the
  mod makes or refreshes its own record (a claim, a resume or a compact), kept
  only when it has the form `noteIdOf()` asks for, and taken out when the
  variable is unset, holds anything else or cannot be read. An older value is
  never carried over, and an older record without the field reads as before.
  **Nothing uses it yet:** no claim, send or card looks at it (#644 is to). It
  was not seen live in this version.

### What is new in 0.25.1 (#632, a saved chat sleeps)

- **The idle ask leaves a saved chat alone until it has worked on.** When a
  chat writes its own start line, its record keeps the file time and the
  tokens it held at the end of that turn, or at a later measure before its
  next turn (`savedAt`, `savedTokens`). Until the chat has grown by 20,000
  tokens since, the 45-minute idle ask is not sent, and its card carries no
  idle mark. From 20,000 on it is sent as before. A new save sets the number
  again. This holds at every size, 300,000 tokens and more included.
- **A compaction lowers the number.** A measure below the kept number
  becomes the number, so a compacted chat sleeps on until it has grown by
  20,000 tokens from its new size, and is asked from there.
- **Asked as before:** a chat that never saved; a start line a claim moved
  (it is not a save); a chat with a new id after a `/clear` or a claim; a
  chat whose size was not read at the save or is not read now. End of Day
  and Prepare are unchanged, and so is the size mark on the card at 300,000
  tokens: it shows whether the chat sleeps or not.
- The release was not seen live: that no saved chat is asked over one evening
  is Ben's use, on #632.

### What is new in 0.25.0 (#627, the role comes back, a crossed clear, a trace)

- **A chat gets its role whenever its start line comes.** After the first
  prompt was used up, by the app's own note, another session's message, a
  typed word or a refused line, a later start line still claims, but only
  while the role is free. A typed start line as the first prompt still takes
  the role from a running session.
- **A clear that a message crossed counts as a clear.** Its note is no longer
  tidied while the record looks busy, and once the record is down the pane
  sends the start line. A clear that the app dropped, whose turn ended, still
  sends nothing.
- **Each send leaves a trace** in its `.sent` marker: who tried, when, and
  how it ended. No start line is in it.
- **The sent line asks for no answer,** and says that a chat with another
  role, or one that already started from it, does nothing with it.

### What is new in 0.24.1 (#584, a start line's age no longer stops the send)

- **A cleared planner starts again also when Ben wrote to it between its save
  and its clear,** or when the app refused a first clear. The pane no longer
  asks that the stored start line is as new as the record's last turn start: a
  start line is the same at every clear, so its age says nothing. It asks that
  a start line is there, not empty, and names the record's kind and branch.
  Every other condition is as in 0.24.0, the note's own newness included.

### What is new in 0.24.0 (#563, the pane sends a cleared planner its start line)

- **A cleared planner starts again by itself,** one to two minutes after its
  own clear, when it wrote its note; if it does not, every pane shows a red
  card with the start line to copy after 5 minutes. A manager, an assistant or
  a chat with no note is sent nothing.
- **A planner's role line gains one sentence** about the note, and it already
  says how to write it. What holds a planner back is the rule text of #562,
  which puts a planner's own restart on hold until a text pull request lifts
  it.

### What is new in 0.23.3 (#555, a note before the start line)

- **A note from another session, or a background task's notice, no longer uses
  up the first read.** A chat that is cleared and started again gets its role
  from the start line, also when such a note came first, and its queue entries
  move to it. A typed text and a refused start line still use the read up.

### What is new in 0.23.2 (#347, the pane reads text as text)

- **An indented bullet inside a field is text.** A field starts only where its
  bullet stands at the start of the line. An indented `- Session:` or
  `- Answer:` is part of the field above it, for the parser, for Change
  answer and for the new id a `/clear` gives.
- **A link shows its address.** `[text](address)` is drawn as
  `text (address)`. Text in code marks and fenced blocks is not changed.
- **A copy holds no hidden character.** Control characters (but line feed,
  carriage return and tab), zero-width and bidirectional ones are taken out
  of what goes to the clipboard, and the toast says `Copied: <what>, without
  hidden characters` when any was.
- **Left from PR #534:** two README lines made exact, and a test that an
  `AskUserQuestion` in the main thread starts one read and one of a subagent
  none.

### What is new in 0.23.1 (#344, fewer reads)

- **No read after each tool call.** The queue is read by the 15-second timer,
  `Refresh`, Submit and the commands, and at once only after an
  `AskUserQuestion` in the main thread, every one of them. A new entry shows in the chat of the
  session that writes the queue within 15 seconds.

### What is new in 0.23.0 (#185, a name for each queue)

- **`name = path` in the `queues` setting.** The name stands wherever the mod
  names a queue, and the bare `/owner show` numbers what waits as the pane
  does. See "One queue per project, many in one pane".

### What is new in 0.22.0 (#350, Accept recommended on a closed Decision row)

- **One button per closed Decision.** A closed row of a Decision that has no
  answer, nothing staged, its options drawn and a Recommended line that names
  one of them, shows `Accept recommended (<key>)`. A press stages that option
  exactly as its own `Choose` button does, so Submit checks and writes it
  unchanged; nothing is written before Submit. The row then reads `Chosen, not
  submitted`, and the button is gone. The choice is changed or taken back in
  the open entry. The option is the one marked `[recommended]` there. There is
  no button for all entries at once.

### What is new in 0.21.3 (#234, a comment reaches its session with the done mark, and stays the owner's under a new title)

- **The done mark carries the comments its session has not heard.** The
  line put on `done:<session>` for an entry marked done also holds each
  `Note:` line of that entry that the pane recorded and that `noted:<session>`
  does not hold, in the words of a carried comment, from the same `Submit` or
  an earlier one. The same lines go on `noted:<session>`, so none is said
  twice. The line kept for the pane's own session, used only after a failed
  send, is made the same way. An entry with no such comment gives the line it
  always gave.
- **A `Note:` line keeps its record when the title changes.** An open entry's
  `Note:` line counts as the pane's when a record of the same queue file
  holds exactly that line, time included, under a title that no open entry of
  that file has. The marks in the pane and the message back read the same
  result; nothing in the store is moved or written for it. Whether such a
  line was already said follows the next item. An `Answer:` line under a new
  title stays flagged.
- **Heard is judged per entry.** The same words typed on two entries are two
  comments: a line the pane recorded under its entry's own title counts as
  heard only when the session's record holds it under that title. A line
  adopted under a new title is heard when the session's record holds it under
  its new title, or under at least as many titles that no open entry has as
  the pane's record does. So the same words on two entries, one marked done
  and the other given a new title, are still two comments, and a title that
  changes twice does not say a comment again. Where two cases cannot be told
  apart, a comment is said twice. One rare case is left in which it is lost:
  the same words stand on two entries, and an entry gets a title that another
  one had, before the session has read them. When the raising session's own
  pane marks its entry done, the comments of an earlier Submit that it had not
  heard are said in that Submit's message, each with its own time. A comment
  that a done mark carries says that it is a comment and not an answer, and not
  that the entry stays open. The first line of a Submit's message says that a
  comment's entry stays open unless it stands under Marked done below.
  When a pane submits, a failed read of a session's `noted:` record, its own
  session's included, writes nothing over it. When a session takes in what was
  sent to it (`deliver()`), a failed read counts as an empty record and is
  written over: comments are then said again, and none is lost. The list of
  held items shows the first line of a done line.
- **The words under a flagged `Note:` line say what is known:** "The pane has
  no record of this line. Check it before anyone takes it as the owner's
  words."
- **Tests.** `notes-heard.test.ts`; a test in `sessions.test.ts` for the list
  of held items; a test in `claim.test.ts` that a
  `Session:` line inside a fenced block stays as written when a claim re-keys
  an entry.

### What is new in 0.21.2 (#438, a claim that cannot read a record says so)

- **A claim that could not read every session record says that its
  take-over stopped.** It names `the session records` when the folder is
  there and cannot be listed, and `the record of <id>` for each record that
  is empty or cut. Every claim, a typed start line and `/owner role` too,
  makes three reads in all, at most, over a short wait when a read was not whole,
  so a record that is being rewritten at that moment passes and nothing is
  said. A whole read costs nothing more. The claim goes on with the records
  it has, as before.
- **A record with no state branch that was seen is always reported** (F14 of
  #448), also when another record could not be read. Only a whole read
  ends that line.
- **Tests.** The edge cases of the re-key of `Session:` lines, lost with
  `rekey.test.ts`, are back in `claim.test.ts`, each through a claim.
  `rekeyed` itself is unchanged.

### What is new in 0.21.1 (#474, a lighter read)

- **The check for a moved folder runs once in a process.** A read runs it at
  the first read, and again only when the last run did not finish because a
  store read or write in it failed. The list of queue files is made once each
  time the mod is registered, and a changed `queues` option registers the mod
  anew, so the check runs again then. What it does when it runs is unchanged.
- **The Sessions cards do not open a record again that was read as `ended`
  or `cleared`.** The file names are kept in memory, not in the store, and
  forgotten 10 minutes after the list was begun, when the pane is opened and
  when Refresh is pressed. This session's own record and a record that could
  not be read or parsed are never on the list, and a listed record that
  becomes this session's own is opened again at once. A session resumed under
  its old id is back on its card after 10 minutes at the latest. No record is
  deleted.
- **A read that finds the step for Bring to chat requests at work waits for
  it,** also when it failed, and then does its own. Before, it skipped the
  step and left it to the next read. Two reads that overlap now count as two
  reads in a row for a request whose entry is gone, so a rewrite of the queue
  file that both catch half written can drop a held request; the owner presses
  Bring to chat again.

### What is new in 0.21.0 (#343, three guards for what the owner submitted)

- **No write replaces an answer the pane has not shown.** On every try of a
  Submit's write to a file, an entry whose `Answer:` line in the newest text
  differs from the one the pane showed at the press is skipped, with the
  one toast of "another answer was given to it in the meantime"; the other
  entries of that Submit are written. The text the pane showed is the read it
  held when Submit was pressed, so a timed read between the press and the
  write cannot hide the difference. `Change answer` follows the same rule: it
  removes the `Answer:` line it showed, and a different one stays, with a
  toast that names the entry. A kept choice after a failed write keeps its
  own rule (above).
- **A failed send is tried again.** The message that says an answer, a
  comment or a done mark in the chat of the session that raised it is stored
  as sent before the prompt is submitted. If the submit fails, what that read
  stored is put back, and only that, so the next read sends it once. The same
  holds for the message Submit sends to the chat of the session that raised
  the entries it wrote: if that send fails, the records it stored for those
  entries are put back, and the next read says them. (An entry with no
  `Session:` line has no record to put back.)
- **The queue command never leaves half a file.** It writes a temporary file
  in the queue file's folder and renames it over the queue file. If the write
  or the rename fails, the old file stays whole, the temporary file is
  removed, and the command prints `refused: the queue file was not changed:
  <reason>` and exits 1.

### What is new in 0.20.0 (#443, part two)

- **The app's own blocks.** A start line behind one or more leading
  `system-reminder` or `artifact-view-context` blocks is read as one; behind
  other words, or inside a block, it is not.
- **One place to read.** The claim is read at `prompt.submit` alone. The
  reads at `session.receive`, `classic.UserPromptSubmit` and `turn.start`
  (0.16.0) leave, and so does the measuring tool of 0.16.0, with the folder
  it wrote. Nothing else those hooks do changes.
- **Who may claim by a sent line (F11).** A start line another session sends
  claims only when the role is free; a refused one writes and moves nothing
  and the session is told in one line with the `/owner role` command that
  takes the role. A typed start line, an agent role and `/owner role` work
  as before.

### What is new in 0.18.0 (#455, #229, and the first item of #443)

- **The role fix (#443).** A start line another session sends claims when
  the `cross-session-message` tag is its whole frame. The engine hands the
  mod the tag without the heading "Another Claude session sent a message:"
  and adds the heading only to the transcript's row, so a start line sent in
  the tag alone was never read as one. The heading and the tag are now each
  optional, and both are matched at the start of the text only: the bare
  text, the heading with the tag, and the tag alone claim; a text that only
  mentions the tag further on claims nothing.
- **Card names.** The app sets a session's title a few milliseconds after
  `classic.SessionStart`, so nine of ten role sessions read only `manager` or
  `planner` on their card. The mod now reads `session_title` again at
  `classic.UserPromptSubmit`: a claim made there takes it, and a session that
  already holds a role has its record corrected and saved. A later rename
  changes the card the same way. With no title at all the card shows the
  project and the state branch, never the bare kind. **Not proven here:** that
  the desktop app fills `session_title` at that event. The type file marks it
  optional, and only a live look at a new session shows it; where it is
  empty, the project and branch are what the owner sees.
- **The project filter (#229).** With more than one queue read, a `Project:`
  select at the top of the pane: `All` first, then each project. The view
  starts on All and keeps its choice for the session. It narrows the queue
  and the Start lines page. A line under it, `Open:`, gives each project's
  open decisions and actions whatever is shown, and a project with an
  answer, a done mark or a comment staged on it carries `(answer staged)`
  there and in the select, so nothing on a hidden project is missed. Submit,
  Clear and their count act on every project, as before. The version line,
  Refresh, End of Day and the warning for a file that is not the main
  checkout's stay visible whatever the filter shows. Expand all and Collapse
  all act on the entries shown. With one queue no filter is drawn. A
  filter that names a queue no longer read shows All.
- **The pane's two pages.** `Queue` and `Start lines (n)`, as two buttons in
  the top row. A new session's pane opens on the queue; after that the pane
  keeps the page it was closed on, so one closed on Start lines opens there
  again.
- **A Start lines card** shows the session's name, its role and state, and
  its project (the cards are grouped under it), then four values, each with
  its own label, since the start line file's time was read as the check-in:
  `Context` in tokens, `Last turn ended`, `Last check-in` (the heartbeat) and
  `Start line file written` with `fresh`, `stale` or `used`. A value the
  record does not have, such as the context before its first measure or a
  turn end before the first turn, is drawn as `unknown`, never as zero.
  Times are kept to the minute, so a heartbeat changes the roster at most
  once a minute for each session (several sessions give several redraws a
  minute) and the card is not redrawn at every read; no age
  ("5 minutes ago") is drawn.
- **The due mark.** A running card carries `Due to prepare` when its context
  is 300,000 tokens or more, or its session has been idle 45 minutes after a
  turn, and it has no fresh start line. Since 0.25.1 (#632) the idle mark is
  not drawn for a saved chat that has grown by less than 20,000 tokens since
  its save, and the size mark is drawn whatever the save. It is worked out at
  each read and sends nothing: the idle trigger of "The triggers" is the only
  one that does, and it follows the same rule as the idle mark.
- **What only a live look can show.** How the pane draws the `Project:`
  select and the cards on a real surface (the test host proves the keys, the
  labels and the state, not the layout); whether the app fills
  `session_title` at `classic.UserPromptSubmit`; and that a start line a
  planner sends in the tag alone claims in a live reset.
## File format it reads

```markdown
## Decisions
### [ ] Short title
- Ticket: #123
- Session: <id>
- Context: ...
- Options: (a) one way; (b) another way
- Recommended: (a), because ...

## Actions
### [ ] Short title
- Session: <id>
- Steps: ...
```

Options written `One; Two` are read too, lettered a, b, c by place. A key
such as `(a)` counts only at the start of the Options line or right after a
`;`; anywhere else it is part of the option's text, so `(b) the rest as in
(a)` is one option. If one key starts two options, the pane draws no options
for that entry and says the Options line is malformed. Write each option so
that it stands alone. An Options line that holds text but reads to fewer than
two options is malformed too, and the pane says so with its own note: one
option alone, or a second key after a `.` rather than a `;`, as in
`(1) one. (2) two`. A decision with no Options line is not malformed.
The queue command refuses to add a decision whose Options line reads this
way (see "Edit the queue from a script"), and the pane gives such an entry
`Type an answer`.

Only the pane writes an `Answer:` or a `Note:` line; no agent writes, edits
or removes one. (The queue command line below removes a whole entry, and its
`Answer:` line goes with it only with `--with-answers`, its Notes only with
`--with-notes`.)

## Edit the queue from a script

The builder manager, the only writer of a queue, edits it with a command line
that uses this plugin's parser (`hooks/parse.ts`), so a script cannot break
the format the pane reads. It needs Node 22.18 or later, which runs the
TypeScript file as it is. The first argument is the queue file.

```bash
node plugins/owner-queue/hooks/queue-cli.ts <queue file> add decision --block-file <file>
node plugins/owner-queue/hooks/queue-cli.ts <queue file> remove --title "<title>" [--with-notes] [--with-answers]
node plugins/owner-queue/hooks/queue-cli.ts <queue file> prune --keep "<text>"
```

- `add decision|action --block-file <file>` puts one new open entry at the top
  of that section. The file holds exactly one `### [ ] Title` entry. It is
  refused if it holds an `Answer:` or `Note:` line, any `##` heading, an
  unclosed code fence, or a title already in that section, if the file does
  not hold exactly one section of that kind, if that section
  holds text between its heading and its first entry, or if it has no
  `- Session:` line with an id (0.12.4). A decision with an `Options` line
  that the pane's own parser (`options()` of `hooks/parse.ts`) reads to
  fewer than two options is refused too (0.13.3): `(a) one. (b) two.`, a
  second key with no `;` before it, sub-bullets, one option alone, an empty
  `Options:` line, or a key used twice. The refusal names the semicolon form,
  `(a) one; (b) two` or `One; Two`. A decision with no `Options` line at all
  is still added: the owner answers it by typing.
- `remove --title "<title>"` removes one whole entry, from its title line to
  the next heading, whatever its box. It is refused if the title is missing or
  not unique (a title used in both sections needs `--kind decision` or
  `--kind action`), or if the entry holds a `Note:` or an `Answer:` line. The
  refusal names the entry, the line that holds it and the flag to pass. With
  `--with-notes` the Notes leave with the entry; with `--with-answers` the
  `Answer:` line does (an `Answer:` is the owner's decision, which the manager
  may not have recorded yet). `--with-notes` covers only Notes, and an entry
  holding both lines needs both flags. Removing a whole entry is the only way
  the CLI ever removes an `Answer:` or `Note:` line; it never writes or edits
  one.
- `prune [--keep "<text>"]... [--with-notes] [--with-answers]` removes the
  ticked `[x]` Actions, except those whose title holds a `--keep` text. A
  ticked Action that holds a `Note:` line stays unless `--with-notes` is given,
  and one that holds an `Answer:` line stays unless `--with-answers` is given.
  The report lists each held entry as `{"title", "line"}`, where `line` is
  `Note`, `Answer` or `Note and Answer`.
- Line endings (CRLF too) and every other byte stay as they were. An edit is
  checked after it is made: if any `Answer:` or `Note:` line outside the
  removed entry would differ, the open entries would not be as expected, or a
  line end would break, nothing is written. A queue with a code fence that is
  never closed is refused. The file is read again just before the write, and a
  change in between stops the write. The write itself goes to a temporary file
  in the same folder, which is then renamed over the queue file (0.21.0): a
  failed write or rename leaves the old file whole and the temporary file
  removed, and the refusal says the queue file was not changed. A refusal
  prints `refused: <why>` and exits 1.

## Install (one shared copy, read at every launch)

Name the folder in the `env` block of `~/.claude/settings.json`. Point it at
the live clone of this repository, pinned to `main`, and not at a hand copy
(ADR-0011, revision 4): `<live clone>\plugins\owner-queue`. A hand copy, such
as one in `~/.claude/mods/owner-queue`, is never updated by a pull. An edit
that is merged reaches a session after the project's builder manager pulls
the clone, at closeout, and the session is started anew. No minimum Claude
Code version is known: the mod was last seen working on 2.1.351 (2026-12-28),
and an older version is not tested.

```json
"env": {
  "CLAUDE_CODE_PLUGIN_DIRS": "<live clone>\\plugins\\owner-queue"
}
```

That `env` block is the one place that names plugin folders (#195):

- **More than one folder** goes in the same value, joined by a semicolon on
  Windows.
- **No operating-system variable of the same name may exist.** A user-level
  one wins over the settings file in a desktop session. This must print an
  empty line in PowerShell:
  `[Environment]::GetEnvironmentVariable('CLAUDE_CODE_PLUGIN_DIRS', 'User')`
- **The value is read when the app starts a session.** After an edit, quit
  the desktop app fully, tray icon included, and start it again;
  `/reload-plugins` does not bring in a new folder. This prints what the
  file holds:
  `(Get-Content -Raw "$HOME\.claude\settings.json" | ConvertFrom-Json).env.CLAUDE_CODE_PLUGIN_DIRS`
- **`pluginConfigs` in the same file is not the environment.** It holds the
  mod's own options, such as `queues` below, and a folder named there loads
  nothing.

### One queue per project, many in one pane

Each project has one queue, `.claude/memory/NEEDS-OWNER.md` in its main
checkout, and one writer: that project's builder manager. Every project whose
sessions raise entries needs its own, started from
`plugins/session-dispatch-managers-build-review/templates/NEEDS-OWNER.md`.

The pane reads its own project's queue and, beside it, every queue the owner
lists in the plugin's `queues` setting. A session in a project with no queue
of its own shows the listed queues, is told its id, and receives an answer
to an entry that names it. (This repository has a queue of its own,
ADR-0016.) With none of the files there, the band and the id line are hidden, and `/owner` still opens the pane.

- **The setting.** It is the plugin's `userConfig` field `queues`: a list of
  items, each a path to one `NEEDS-OWNER.md` or `name = path` (below), with
  an absolute path. The owner sets it, in
  `/config` as `owner-queue.queues` or in `~/.claude/settings.json`; no
  agent writes it. A path that is not absolute is ignored. A path that
  names the session's own queue again adds no second queue, but its name
  counts. For example:

  ```json
  "pluginConfigs": {
    "owner-queue": {
      "options": {
        "queues": ["C:/Users/you/path/to/dynasty/.claude/memory/NEEDS-OWNER.md"]
      }
    }
  }
  ```

- **Grouped by project.** With more than one queue the pane puts a heading
  on each group, the queue's name, and numbers entries across all groups, so
  `d2` is the same entry in the pane and in `/owner show d2`. A number is a
  place in the list of what waits, not an id.
- **A name for a queue (0.23.0, #185).** An item of `queues` is a path, or a
  name and a path. The first equals sign parts the two, and only when what
  follows is an absolute path. The name set for a queue counts; only where
  none is set, the queue has its folder's name (the folder above `.claude`). The name stands in the heading, the filter,
  the Start lines groups, both texts of Bring to chat and the step texts. A
  name is 1 to 24 letters, digits, spaces or hyphens; any other name is
  dropped and the path still counts. A name used twice, in any case of
  letters, is dropped from both, and one toast says so. The session's own
  queue has its name when it is in the list too. For example:

  ```json
  "queues": [
    "dff = C:/Users/you/path/to/dynasty/.claude/memory/NEEDS-OWNER.md",
    "C:/Users/you/path/to/tools/.claude/memory/NEEDS-OWNER.md"
  ]
  ```

  The bare `/owner show` numbers only what waits, as `/owner show d2` does;
  answered entries come after, without a number.
- **Written where it came from.** Submit, `Change answer` and `Mark done`
  write into the file the entry was read from. The pane's record of the lines
  it wrote is kept under the file's path plus the entry, so a line in one
  queue is never taken for a line in another.
- **A folder move (0.12.2).** The mod's store (`$.store`, one file the
  engine keeps for the mod) holds seven records keyed by a queue file's
  path: `answers` and `notes` (the lines the pane wrote), `delivered:<id>`
  and `noted:<id>` (what each session was already told), `logged`, and,
  since 0.13.0, `bring:<id>` (the Bring to chat requests) and `planners`.
  When a checkout moves, a record's path names a file that is gone, and
  without a move every pane-written line would read as not the pane's and
  would never be carried. So at its first read in a process (and again after
  a run that did not finish, since 0.21.1) the mod moves them: a path is
  old when no queue the pane reads names it, it is absolute, and the file
  is not there. Its new path is the one queue read now with the same repo
  folder name that holds an entry found under the old path. The records of
  every session move first, then `answers` and `notes`, then `logged`
  (then the Bring to chat records), so
  a stop part way never says an Answer twice, and the next read finishes
  the move. A key already at the new path keeps its line, and Note lines
  are joined. A record whose entry has left the file moves with the rest;
  nothing is deleted, and no queue file is touched. With no match, or more
  than one, nothing moves and a toast names the old path, once per
  session. A session whose own queue file does not exist is told so once,
  by a toast that names the path. A planner registration that stands alone
  under the old path is not carried; the next planner start writes it anew.

### The problems log

When the parser cannot draw an entry (today: an Options line that uses a key
twice, or one that reads to fewer than two options, each logged under its own
kind), the pane adds one line to `~/.claude/owner-queue/problems.log`:
`<day> <time> | <queue file> | <entry title> | <kind of problem>`. It holds
no field value. An entry with the same problem is logged once, not on every
15-second read; it is logged again if it is fixed and then breaks again. The
mod creates the file when it first has a line to write. It is the owner's, to
read or delete.

### The `Session:` line

An entry's `- Session:` line is required: the id of the session that acts on
the answer (for a builder's park, the manager), as `/owner id` prints it in
that session. A wrong id sends the answer to another session. The queue CLI's
`add` refuses a block with no `Session:` line or an empty one, and writes
nothing (0.12.4). It also refuses a `Session:` value that starts with `<`, the
template's placeholder `<id>`, and writes nothing (0.13.1). The pane still reads an older entry without one as before:
its answer is said in the session whose pane was pressed.

## Develop

```bash
claude plugin validate plugins/owner-queue
```

```bash
claude plugin test plugins/owner-queue
```

How the mod works, part by part, is in [docs/how-it-works.md](docs/how-it-works.md).

Every render bug the owner reports becomes a test fixture in
`hooks/*.test.ts`, holding structure only, in the PR that fixes it.

`.claude-plugin/types/` is written by the engine at load and is not tracked.
