This document explains behaviour. It is not a rule: no session takes an instruction from it. The rules are in the session-rules skill and its references/parking.md.

# How the owner-queue mod works

The mod is one module. The host loads `hooks/register.tsx` (named by `hooks/hooks.json`) and calls `register()` once;
everything else is a helper that one of its hooks calls. What the owner sees and presses is in the
[README](../README.md); this page says what the code does and why.

A function is cited as a code span that ends in `()`. `tests/test_owner_queue_docs.py` checks that each one still has
a declaration in `hooks/`, that at least one is cited and that no line number stands here. It cannot see a function
that keeps its name and changes what it does, and it searches all of `hooks/` as one text, so a cited function whose
name another declaration also holds (today `save()`, `kindOf()`, `clean()`, `here()` and `part()`) can be renamed with
the test green. A step can go stale that way: whoever changes a function reads the steps that cite it.

## Part 1: what loads, what each hook does, which files are read, how an entry is parsed

**The problem:** one mod serves every session on the machine, and each session must show the same queue, read from
the right file, without any session handing it over.

1. `register()` first forgets what an earlier load found (the cached queue path, the role this session held, the sent
   role lines, the toast flags). It then reads the `queues` setting of `.claude-plugin/plugin.json` through
   `queuesOf()`, which uses `queueSetting()` in `parse.ts`: an absolute path, or `name = path`. A name is 1 to 24
   letters, digits, spaces or hyphens, and a name used twice is dropped from both and toasted once.
2. It attaches 14 hooks, in this order. Nine of them end in a `catch` that passes the event on, so a fault in the mod
   never stops the host's own work.
   - `session.start`: registers the `/owner` command, reads this session's own role record back after a reload, runs
     `refresh()`, then repeats it every `EVERY_MS` (15 seconds) and runs `beat()` every `HEARTBEAT_MS` (30 seconds).
   - `classic.SessionStart`: for the main thread only, `enroll()` (Part 4).
   - `prompt.submit`: the session's first prompt, and since 0.25.0 a later start line while the role is free, which
     `firstPrompt()` reads (Part 4).
   - `turn.start`, `turn.complete`, `session.measure`: mark the session busy or idle and record its context size,
     through `save()` and `tend()` (Part 4).
   - `session.end`: records a `/clear` or a close (Part 4).
   - `command.run` for `owner`: `refresh()` without prompts (no prep, no restart, no Bring to chat is sent, but
     `deliver()` runs, so `/owner` can send a carried answer); then `/owner show` prints entries as text (`shown()` in
     `parse.ts`), `/owner role` is `roleCommand()`, `/owner id` prints this session's id, and plain `/owner` calls
     `show()`, which opens the pane.
   - `prompt.compose`: when a queue file exists, adds a section that gives the session its own id, so it can write
     the `- Session:` line of an entry it raises.
   - `ui.close`: records that the pane left the screen.
   - `ui.render` for `AbovePrompt`: the one line of counts from `summary()` and the Show or Hide queue button
     (`toggle()`). It draws nothing while a survey is up or when no queue file exists.
   - `classic.UserPromptSubmit`: hands the session the Bring to chat briefing and the role lines as extra context
     (`dueLines()`, Parts 4 and 5).
   - `tool.call`: only an `AskUserQuestion` call on the main loop matters: `settle()` reads its answer (Part 5), then
     a `refresh()` runs. Every other call is left to the timer.
   - `ui.render` for `Pane`: draws the pane (Part 2).
3. Which file is read: `source()` finds the main checkout's `.claude/memory/NEEDS-OWNER.md`, so a session in a worktree
   shows the same queue. It reads the worktree's `.git` file first (a `gitdir:` line naming the main checkout), asks
   `git rev-parse --git-common-dir` second, and falls back to the session's own relative copy, which the pane then
   flags. The answer is kept in `found` for the life of the load. `every()` adds each listed queue after it, leaving
   out one that is the same file (`sameFile()` in `parse.ts`, which ignores case and slash direction).
4. `refresh()` reads each file with `slurp()` and parses it with `parse()`. Each entry gets the file it came from in
   its `queue` field, and the pane keys it by `keyOf()`: the plain id for the session's own queue, the path and the
   id for any other. `labelOf()` and `nameOf()` give a queue its heading: the name the setting gives it, else its
   repository folder. The result goes into the `queue` state and the pane redraws from that (Part 2). An entry the
   parser cannot draw is written once to a problems log by `log()`; it is named here and not walked through.
5. The parser is `parse()`; its format is in the comment above it, and the README has the owner-facing form
   ([File format it reads](../README.md#file-format-it-reads)). A `##` heading that starts "Decision" or "Action" sets
   the kind, and any other `##` heading means the entries under it are not read. A `###` line is an entry's title;
   `[x]` marks it done, and a done entry is not listed. A `- Label: value` line at the start of a line is a field
   (an indented bullet is text); a line that is not a new field continues the one before; text before any field is
   the Context. A fenced block is kept whole in `blocks`, and its field gets a `(block n)` mark.
6. What is read from an entry, all in `parse.ts`: its id is kind plus title (`idOf()`); its choices (`options()`,
   written `(a) one; (b) two` or `One; Two`); a key used twice, or fewer than two options, draws no options at all and
   `fault()` says which; the recommended key (`recommended()`); the Answer line (`answerOf()`), the Note lines
   (`notesOf()`), and the session that raised it (`sessionOf()`, the first word of the Session field).
7. The command line is for a session that edits the queue, never for the owner's words. `hooks/queue-cli.ts` only
   reads and writes through `node:fs`; the work is `run()` in `hooks/queue-edit.ts`, with three commands: `add()`
   (one new open entry at the top of its section), `remove()` (one entry by title) and `prune()` (ticked Actions).
   `add()` refuses a block with an Answer or Note line, with no `- Session:` line, or, for a decision only, with an
   Options line that reads to fewer than two options. `remove()` refuses an entry that holds an Answer or Note line, and `prune()` leaves such
   an Action in place, unless a flag says otherwise. `guard()` throws when an edit would change an Answer or Note
   line outside what was cut, leave the wrong number of open entries, or break a line end. `run()` writes nothing if
   the file changed while it worked, and `writeWhole()` writes a temporary file and renames it over the queue. See
   [Edit the queue from a script](../README.md#edit-the-queue-from-a-script).
8. The mod's own writes to a queue file do not use the command line. They go through `guarded()` in
   `hooks/queue-guard.ts`: read the file's version, make the new text, read the file again, and write only if the text
   is still the one it was given. A miss starts over, `TRIES` (3) times in all, and the write is then refused as busy.
   A write that rejects is not tried again, since the file may be part written.

Read at version 0.24.0, commit 50e374d

## Part 2: how the pane and a row are drawn

**The problem:** the pane must show the queue, what the owner has staged and the state of other sessions, and it must
stay quick to redraw while the owner types.

1. The `Pane` hook reads no file. It draws from the mod's state: `queue`, `staged`, `comments`, `open` (which rows are
   open), `writing` (which comment boxes are open), `strokes`, `readAt` (the time of the last read), `roster` (the
   tracked sessions, with the red cards of a planner's restart, Part 6), and `page` and `filter`, which the pane keeps for the session. It also reads four module
   variables, `changed`, `drafts`, `editing` and `answering`, which are not state; that is why `strokes` is bumped to
   redraw. `refresh()` puts the parsed queue into state, a press changes state, and the host redraws.
2. Three shelves, built by `shelves()` inside the hook: "Decisions for you" and "Actions by your hand" (`waiting()` in
   `parse.ts`: not yet answered), and "Answered, waiting for pickup". With more than one queue each gets its own
   heading and its own three shelves, and a Project selector filters them.
3. Numbering, in `part()`: a waiting entry's number is its place among all queues' waiting entries of its kind, not its
   place in its own shelf, so `d2` is the same entry in the pane and in `/owner show d2`. The answered shelf numbers
   its entries among the answered ones.
4. A collapsed row, in `row()`: a button with the number and the title; pressing it opens or closes it. Under it: the
   Answer if there is one; each Note; anything staged, in green; for an unanswered entry one line of its ticket and
   what it blocks (`hint()`); and for an unanswered decision with a recommended option and nothing staged, an Accept
   recommended button.
5. The warnings on a row: an Answer that the pane has no record of shows "Not written by the pane", and a Note that it
   has no record of shows "The pane has no record of this line". Their source is the `foreign` and `unpenned` lists
   that `refresh()` builds (Part 5, step 3). A row whose options changed after the press says so (`changed`, Part 3).
6. An open row shows the entry's context from `layout()` in `parse.ts`: one part per field, and a field written
   `1. one 2. two` as one part per step (`steps()`). Text goes through `plainLinks()`, so a link shows as
   `text (address)` and the owner can see where it leads. Each code span (`spans()`) and each fenced block gets a Copy
   button under the part that names it, and `copy()` strips hidden characters first (`cleanCopy()`).
7. A decision's options (`options()`) are listed with a Choose button each, marked `[recommended]` and `[selected]`.
   A malformed Options line (`fault()`) draws no buttons and says why, and the row offers Type an answer instead.
8. The other buttons of an open row: Change answer (`reopen()`, which removes the Answer line and the pane's record of
   it, only if the Answer in the file is the one the pane showed), Copy name (`reference()`), Copy all (`detail()`),
   Post comment (`compose()`), Write in editor (`write()`), Mark done (`stage()`) and Bring to chat (Part 5).
9. The comment box: what is typed is kept in `drafts`, a map in the mod's process, not in state. Each key press bumps
   the `strokes` counter, which is state, only to redraw. Write in editor puts the draft in a file in the mod's own `drafts`
   folder and opens it with the system opener; `pull()` reads back what was saved at each `refresh()`. Send comment
   and Send as answer both call `stageText()` (Part 3).
10. Around the shelves: the version, a warning when the file read is not the main checkout's, Refresh (`reread()`),
    End of Day (`endOfDay()`), the Queue and Start lines page buttons, Expand all, Collapse all, Submit and Clear while
    something is staged, what waits for sessions that are not running, and the source paths with the time of the last
    read. The Start lines page draws one card per tracked session from `roster`, which `roll()` builds at each read
    (Part 4); Copy start line is `copyStartLine()` and Prepare is `prepareOne()`. A planner's restart card is drawn
    at the top of both pages, and its Copy start line is `copyRestartLine()` (Part 6). See [Tracked sessions and start
    lines](../README.md#tracked-sessions-and-start-lines).

`shelves()`, `part()` and `row()` are not top-level: each is declared inside the `Pane` hook.

Read at version 0.24.0, commit 50e374d

## Part 3: staging and Submit

**The problem:** a press in the pane must not change the queue file at once, since the owner may change their mind,
and what is written must be written once, whole, and told to the right session.

1. Two holding areas, both in the mod's state and in no file: `staged`, one thing per entry (a chosen option, or the
   mark `done`), and `comments`, a list of typed comments per entry.
2. A press runs `stage()`. The same option, or the same done mark, pressed again takes it back. A different press
   replaces it. A typed answer (key `OTHER`) is never taken back by typing it again; it replaces. A press that stages
   also closes the row.
3. Typed text runs `stageText()`. `clean()` makes it one line (line breaks and runs of blanks become one blank, a code
   fence goes). Send as answer stages it as the entry's answer under `OTHER`, replacing a chosen option; Send comment
   appends to the entry's comment list. Empty text stages nothing and says so. Enter in a box opened by Type an answer
   stages an answer, in any other box a comment.
4. Stale things are dropped at every `refresh()`. A staged choice goes when its entry is answered or gone; a staged
   comment stays on an answered entry and goes only when the entry has left the file. What is staged for a file whose
   write may have been cut short is kept (`cutShort`).
5. `submit()` lets one run at a time (`isSubmitting`) and calls `submitOnce()`. It does nothing if both areas are
   empty. It builds the stamp `pane, <day> <time>, session <id>`, sorts each held thing by the queue file its entry
   came from (one it cannot place counts as "not found", except an entry that a write which rejected may have cut out of
   its file: that stays staged until the pane has the entry again), and calls `write1()` once per file.
6. `write1()` calls `guarded()` (Part 1, step 8) with a function that makes the new text. It skips a staged choice for
   an entry that already has an Answer which is not the one the pane showed at the press, and says so. The new text
   comes from `commit()` in `parse.ts`: per entry, the Note lines first (`note()`), then the Answer line (`answer()`)
   or the ticked box (`tick()`). A staged option that no longer fits the entry (`fits()`) is not written and is
   reported as changed. An entry that is no longer open is reported as missing. Both lines end in the stamp. Part 5
   does not use the stamp to know a line again: it compares the whole line with the record stored here. But `deliver()`
   and `carried()` read the time out of it (`said()` in `parse.ts`) and put it in the message.
7. The file comes first and the records after it, so a refused write leaves no record behind. Once the file is
   written, `write1()` records its own marks (what this session has now been told), then the shared records: each
   Note line in the store key `notes`, a `done:` record for the raising session of each entry marked done that
   another session raised, and each Answer line in `answers` last. A failure after the file is written is reported as
   "Written, but the pane's record of it failed".
8. `submitOnce()` keeps what was staged for a file that was refused (it kept changing, or the write rejected), and a
   toast says so. For a file that was written it removes the staged things, but only those Submit took at its start,
   and only where they are still as they were.
9. Then `submitOnce()` runs `refresh()`, toasts the counts, and sends one chat message as the owner's words, built by
   `report()`, only if something belongs to this session. `here()` in `parse.ts` keeps the entries that name this
   session or no session; the rest are counted as "go to the session that raised them" and `deliver()` carries them
   (Part 5). A send that fails puts back what the writes marked as said (`putBack()`), so the next read says it.

Read at version 0.24.0, commit 50e374d

## Part 4: a role session, its claim, and what a /clear moves

**The problem:** an entry names the session that raised it on its `- Session:` line, and a `/clear` gives that session
a new id. A role session (planner, manager or assistant) must keep its role, its queue entries, its records and its
start line across the clear, and a new session must be able to take a role over.

1. A role is its kind (`kindOf()`), its project (the queue file's path) and its state branch. A session holds one in
   the module variable `self`, a `SessionRecord` from `sessions.ts`. A claim comes from a start line that
   `firstPrompt()` reads (`startLineOf()`: text that begins "Act as the" and holds "state branch", behind any leading
   blocks of the app and, since 0.26.0, a `<pasted_content>` opening tag; a message another
   session sent, or a background task's notice, that is no start line is not the first prompt, so it reads the next
   one, unless an agent role is waiting, when it is; after the first prompt is used up, a start line that opens a later
   prompt, sent or typed, claims with `claim()`'s `isSent`, so only while the role is free (0.25.0, #627); a session
   that holds a role with no branch takes the branch of a later start line of its kind), from an agent role's kind that `enroll()` held for the first prompt, from `/owner role <kind> [<state branch>]`, from
   `reclaim()` after a clear, or, since 0.26.0, from the app's own id of the chat (step 12); each ends in `claim()`. `enroll()` itself never claims: on a resume or a compact it
   restores `self` from the session's record and saves it (a record that says `cleared` is left alone, and one that
   says `ended` becomes the `lost` line of step 10), and on any other start it only holds the kind.
2. The record: `save()` writes the session's own `sessions/<id>.json` in the mod's data folder, with state `busy`,
   `idle`, `closed`, `cleared` or `ended`. `beat()` rewrites it every `HEARTBEAT_MS`, and `seenOf()` reads a record
   not renewed for `MISSED_BEATS` (3) beats as stopped. Only this session writes its record, except that a later
   claim of the same role marks it `ended` and the `session.end` hook writes one more (step 8).
3. The `session.end` hook: reason `clear` on this session's id sets the record to `cleared` and keeps `self` in the
   process; any other reason sets it to `closed` and drops `self`, so a resume into an older conversation is never
   taken for a clear. An end for an id that is not `self`'s is step 8 for a clear, and drops `self` otherwise.
4. `reclaim()` runs at `refresh()`, at `turn.start`, at `prompt.compose` and when role lines are due. If `self` is
   `cleared` and the session's id is new, it calls `claim()` with the kind, branch and role it held.
5. `claim()` reads every record with `records()`, trying up to `SENT_READS` (3) times if one was cut by a write in
   progress. The earlier records are those with another id, the same kind, project and branch, not yet `ended`,
   oldest first. With no branch named, a session that holds the kind keeps its own branch, else the one state branch
   that the project's records of that kind name, every record not yet `ended` counting (closed, cleared and stopped
   ones too); with more than one branch it claims nothing. A start line another session sent claims
   only when the role is free: a running holder, or records that cannot be read whole, make `refuse()` leave
   everything as it was.
6. For each earlier record `takeOver()` moves what was its to the new id: the `delivered:` and `noted:` records and the
   `done:` marks (`shift()` joins each with what is already there), the Bring to chat requests (`follow()`, which
   takes the sent mark off so the new chat is sent them again), the start line (`moveStartLine()`), and the Session
   lines of every queue the pane reads. The earlier record is marked `ended` only if nothing was missed; a part that
   failed is named in `missed`, the rest still moves, and the session is sent a line that says so (`stoppedLine()`).
   A planner is also registered for its queue (`registerPlanner()`) and takes the requests that waited for one.
7. The Session lines move through `rekeyed()`, inside one `guarded()` write, so a file that changed meanwhile is made
   again from its newest text and an Answer line that Submit just wrote is never written over. It touches only entries
   under a Decisions or Actions heading with a `###` title, never inside a fenced block. An entry is judged by its
   first Session line: if it names the old id, every Session line of the entry that names it changes; otherwise the
   entry is left whole. Only the id is replaced; the words after it and every Answer and Note line stay.
8. **Two clears before the mod has moved anything.** Session A holds the role and is cleared: its record says
   `cleared` and `self` still holds A. Before any read, the new session B is cleared too. `session.end` then finds an
   id that is not `self`'s and a reason `clear`, and writes a record for B from the role `self` holds, `cleared`, with
   its own time. The next session C reclaims: `claim()` finds both A and B as earlier records and takes them over
   oldest first, so every Session line naming A or B becomes C, and both records are marked `ended`. B never held the
   role in the mod, but any entry whose Session line names B is moved all the same.
9. Where this stops: if the `session.end` hook cannot write B's record, a toast says so and entries naming B stay
   under B; a session that holds no tracked role (`self` is unset) has no record to take over, so nothing moves for
   it. Step 8 also needs the mod to hear the clear as reason `clear` in the same process. A clear in the desktop app
   can end the record as `closed` instead: `self` is dropped, no `reclaim()` runs, and the role comes back with the
   next start line, whose `claim()` takes over every record of that kind, project and branch not yet `ended`. A chat
   in between that never got the role left no record, so entries that name it stay under its id (ticket #555).
10. A session whose role another session claims finds its record marked `ended` at its next `save()`, drops `self`,
    and is told once with its next prompt: `roleLines()` builds the lines and `dueLines()` sends each once per text
    and takes back one that is no longer true.
11. Preparing for a clear: while the session is idle, `tend()` looks for a request file the pane wrote (End of Day, or
    Prepare for one session) and for the idle limit (`isIdleDue()`, `IDLE_MS`, 45 minutes). Either sends the prep
    instruction through `prep()` unless a fresh start line already answers it. `CONTEXT_DUE` (300,000 tokens) only
    marks a card; nothing is sent at that size. The session writes its start line to the file `startLinePath()` names.
    Since 0.25.1 (#632) `noteSave()` sees that write (at each `tend()` and before a turn's start, while the line is
    `isFreshOwn()`, so a moved line never counts) and keeps the file time and the tokens in the record (`savedAt`,
    `savedTokens`: the size at the end of the save's turn, or at a later measure before the next turn; a measure below
    it, a compaction, lowers it). `isSleeping()` is true while the chat has grown by less than `WAKE_GROWTH` (20,000
    tokens) since, at every size; then `isIdleDue()` and the idle mark of `dueOf()` leave it alone, and a compacted chat
    sleeps on from its new size. A size not read and a record with no save (a claim, a clear) are not asleep: they get
    the ask as before. A request does not read it. The size mark of `CONTEXT_DUE` stays on a card at 300,000 tokens or
    more, asleep or not (`dueOf()` checks it first).
12. **A chat that knows itself (0.26.0, #644).** At each prompt of any origin (typed, another session's, a background
    task's notice, the app's own note) that is no start line, while the session holds no role and no agent role is
    pending, `firstPrompt()` calls `knowSelf()`. A slash command is no such prompt: the `prompt.submit` hook skips each
    prompt with a command, so it gives no role. The first start line read while the session holds no role, of a
    tracked role or not, taken or refused, is kept in `lined` with its kind and branch: the chat then takes back by
    its id only a record of that kind and branch, so a refused line of the planner itself leaves the take-back on
    (M10). A line of any other role, one with no kind, or a second line that names another role sets `looked`, and
    the chat no longer takes the planner's role by its id. This holds until the chat's process starts again, for
    example after the app has closed the chat for being idle, or the mod is reloaded: `looked` and `lined` live in
    the process. After that, the chat can take the planner's role back at its next prompt, unless another chat has
    claimed it since (M9, a known limit). The way out: clear the chat and give the line of the role it is for. It
    reads the chat's id (`chatOf()`; none, nothing) and every record (`records()`, up to `SENT_READS` times while one
    is cut or the read throws, under the claim lock `isClaiming`, which it gives back before its own claim; a read
    that is still not whole tries again at the next prompt). `looked` and `lined` are read again after the records,
    with nothing awaited before the claim, so a start line that came in during the read counts (M11). A role taken
    this way sets `firstRead`, so a later start line claims only while
    the role is free (#627). A session with a
    record of its own is left alone. `chatRoleOf()` takes this project's records with the same `chat` field and, of
    these, the one with the newest `beat`; it counts only when it is a planner's, names a branch, is not `ended`, and is
    also the newest record of that role (kind, project, branch) that no claim has ended. Then `claim()` runs with the
    guard of a sent start line (`isSent`, only while no session of the role runs) and `isQuiet`. A session started from a
    chat's shell never counts as that chat, whether the planner runs or not: `chatOf()` gives no id when
    `CLAUDE_CODE_CHILD_SESSION` is set or cannot be read (M8), so its record holds no `chat` either. Under `isQuiet`
    a refused claim toasts nothing and adds no line, and the next prompt tries again. One whole
    read with no match sets `looked`, and that id does not look again. A claim that went through sets `knownBy`, and
    `dueLines()` adds the fixed text `CHAT_KNOWN` once, after the role lines and outside `sentLines`, so a compact does
    not send it again. The text holds nothing read from a file.
    `enroll()` reads the chat's id before it copies the record (F1 of PR #649), and `session.start`, which takes a
    chat's own record back after a reload of the mod, reads it too and saves the record when the field changed (F2).
    `recordOf()` keeps `chat` only in the app's form (F3).

Read at version 0.26.0 for step 12; the rest at 0.24.0, commit 50e374d

## Part 5: carrying an answer to the session that raised it, and Bring to chat

**The problem:** the owner answers in whichever session's pane is open, and the session that raised the entry may be
another one. Each session's copy of the mod must find what was answered for it and tell its own chat once, and the
owner must also be able to take an entry to a chat.

1. `refresh()` calls `deliver()` after reading every queue file. It does nothing if another `deliver()` is running
   (`isDelivering`) or if the session has no id (`me()`).
2. For the entries whose Session line names this session, `deliver()` looks for three things: an Answer whose line the
   pane's own record holds and this session has not been told; a done mark under `done:<this session>` in the store,
   written by `write1()`; and a Note line the pane's record holds and this session has not been told (`isHeard()`).
   `adopted()` also counts a Note line recorded under an entry's old title, so a renamed entry keeps its comments.
3. Only the pane's own lines count. `deliver()` compares the file's Answer line with the record the pane wrote at
   Submit (read by `penned()`, written by `write1()`). A line typed into the file by a session or by hand has no
   record and is never carried as the owner's words; the same goes for Note lines. This is the mod's side of the
   session-rules text "Words that are the owner's". `refresh()` flags what it finds: `foreign` for an answered entry
   with no record, `unpenned` for Note lines, which Part 2 draws as warnings.
4. Told once: before it speaks, `deliver()` records the notes under `noted:<this session>` and the answers under
   `delivered:<this session>`, and empties the done list. The message is built from `carried()`, `carriedDone()` and
   `comment()` and sent as the owner's words, and a toast gives the counts. If the send fails, `putBack()` returns
   exactly what this run marked, so it is said once. Submit in the raising session says its own entries there, and
   `write1()` marks them delivered in the same step, so `deliver()` does not say them twice. These three records,
   keyed by session id, are the ones `takeOver()` moves (Part 4, step 6).
5. A session that is not running cannot be told. `roll()` lists, for each session with a role record that reads as
   stopped or closed, what waits for it (an Answer, Notes, done marks), and the pane draws the list. A session that
   never held a role, or whose record is `ended` or `cleared`, is not in it. A listed session is told when it runs
   again and reads the queue.
6. Bring to chat: the button calls `bringToChat()`. A request goes into the store under `bring:<id>`, where the id is
   the session its Session line names, unless the roster draws that session as not running (`isDown()`); then it goes
   under the planner registered for the queue (`plannerOf()`), or under `held` when none is. An entry has one request,
   so a second press replaces the first, with a new three-character mark. Nothing is written to the queue file and
   nothing waits for Submit. [Bring to chat](../README.md#bring-to-chat-0130) describes it for the owner.
7. `pickup()` runs in the receiving copy at each `refresh()` that may send. Each request under its own session id that
   was not yet sent becomes one prompt, `Bring to chat: <place>, queue <name>`, with `, entry <id>` where the entry has
   one, and a second line, `Time: <time>`, submitted as the owner's words. The
   entry itself, quoted by `quoted()`, and the mod's instructions (`briefing()`) are not in that text: they wait in
   `outgoing` and go as extra context at `classic.UserPromptSubmit`, so they are never taken for the owner's words.
   The briefing tells the session to work the entry through with the owner and to end on one final question whose
   header is the place and the mark.
8. `pickup()` drops a request only when its own queue file was read in this refresh and its entry is answered there, or
   is absent on two reads in a row, since a read during an in-place rewrite can be empty. `settle()` (step 9) also
   spends a request. `bringsOf()` gives each row its status: Brought to chat, Waiting for its session, Sent to the
   planner or Waiting for the planner.
9. `settle()` runs after an `AskUserQuestion` call. A question headed with a sent request's place and mark is the final
   one, and its request is spent whether or not anything is staged, except when a label is picked for a decision whose
   prompt had no options: that request stays open. What is staged is staged as a press would stage it. On a decision,
   `put()` takes a typed answer as `OTHER`, or a label as the option whose key it starts with, if that option's text is
   as the prompt quoted it. On an action, Mark done goes through `put()`, Keep open stages nothing, and any other typed
   text is staged as a comment. Anything else stages nothing and a toast says why. Nothing is written until the owner
   presses Submit.

Read at version 0.24.0, commit 50e374d

## Part 6: a planner that clears its own chat is sent its start line, once

**The problem:** a cleared chat in the desktop app runs no mod before its first message, so its start line has to come
from another open chat. The mod cannot tell a clear from a closed chat (the app reports a clear with a reason that
leaves the record `closed`, and one record has stayed `busy`), so it never guesses: the planner says it with a note.

1. A planner is told, by `restartSentence()` in its role line (Part 4, step 10), to write `restarts/<session id>.md`
   after the app has said yes to its clear, holding the app's id of its chat (not the session id) and nothing else.
   Only a planner's line has it. With no note nothing here happens.
   **The record's `chat` field (0.25.2, #643):** the app's own id of the chat, from `CLAUDE_CODE_HOST_SESSION_ID`
   when it has the form `noteIdOf()` asks for. `claim()` and `enroll()` set it from the environment each time they
   write the record and leave it out when the variable is absent, wrong in form or unreadable; an older value is
   never carried over. A session started from a chat's shell, whose `CLAUDE_CODE_CHILD_SESSION` is set or cannot
   be read, gets none: the id it inherited is that chat's (M8 of PR #654). Since 0.26.0 (#644) a cleared planner's chat takes its role back by it (Part 4, step 12);
   `restartOf()` and the send still do not read it, so a record from before the field gets its line too.
2. `refresh()` calls `judgedNotes()` at every read of every open chat, role or not. It lists `restarts/`, reads each
   note, its record and every other record (`allRecords()`; `isWhole` says none was cut), and hands each to `restartOf()`.
3. `restartOf()` answers `tidy` when the planner's record is `ended`, another record of the same kind, project and
   branch runs (`seenOf()` says busy or idle), or this record runs again with a turn begun after the note, unless that
   turn is a crossed clear (`isCrossed()`, 0.25.0, #627: it began less than a minute after the note and never ended,
   `turnEnd` set and before `turnStart`; a resume writes it as 0); a crossed clear's note stays while the record runs and, once it is down, is judged
   as a fresh one. `restartOf()` is `restartWhy()` with its `no, <condition>` answers made undefined. Otherwise,
   for a card or a send, the note holds one id of the form `local_` and a UUID (`noteIdOf()`), is as new as the
   record's last turn start (`isFresh()`), and `seenOf()` does not count the record as running (`cleared`, `closed`
   and `stopped` pass). A note 5 minutes to 12 hours old is a card. One 20 seconds (`SEND_AFTER_MS`, 60 before
   0.26.0, #644; `isCrossed()` keeps its minute as `CROSSED_MS`) to 30 minutes old is also a send when the
   planner's own start line is there, not empty, and `startLineOf()` reads the record's kind and branch from it. Its
   age is not asked (0.24.1, #584): a start line is a committed constant, and the note shows that a clear is meant.
4. `restart()` runs where the read may prep (not in a `command.run` hook), with a guard (`isRestarting`). It removes
   a `tidy` note, then its `.sent` file; a failed removal changes nothing. **It sends only at the 15-second clock's
   read** (`isClock`), never at the read `session.start` awaits or a Refresh: the owner may be typing the start line
   into that chat. And only when `isWhole`: a cut record could be the running one.
5. **One sender.** For a note that `restartOf()` marks as a send, `sendRestart()` creates `restarts/<id>.sent` with
   `$.fs.write` and `ifVersion: 0`. Only the chat for which that answers `isSet` goes on; every other open chat does
   nothing. It then judges the note again from the records as they are (not whole: the marker goes, nothing is
   sent, the next read tries again), and sends once: `$.session.send` to the id in the note, as a plain string (the
   `{ sessionId }` form does not reach a cleared chat), with `restartText()`: the start-line file whole, so what
   stands below the line in it goes too, and one line below it (`SENT_LINE`, which since 0.25.0 also asks for no
   reply). There is no second send, whatever comes back; a `false` answer is toasted. `isDelivered` says only that the
   message was queued, never that it was read. Since 0.25.0 (#627) `trace()` adds one line to the marker: the chat's
   session id, the time and `sent`, `judged again: no, <condition>` (from `Noted.why`), `refused: <reason>` or
   `fault: <text>`, written with the version the marker's creation gave (or `fs.stat`'s; none known, no trace), so a
   marker removed meanwhile is not made again. The start line is never in it.
6. The new chat's first prompt, or a later one (0.25.0), is a start line another session sent: `firstPrompt()` and `claim()` give it the role
   (Part 4), and the claim ends the old record, so the next `restartOf()` says `tidy`. Since 0.26.0 any first
   message gives the chat its role by the app's id of the chat (Part 4, step 12), so the line is a nudge for a chat
   to which nothing comes.
7. **The card.** `refresh()` hands `restartCards()` the same judged notes, and `roll()` puts the result in the
   roster. The pane draws each red card at its top, on both pages and whatever the project filter says, with the
   planner's name, when its chat was cleared and `Copy start line`. It is read from the files alone, so it comes
   when no chat sent, and goes when the role runs.
8. The owner's own clear, a closed chat and a refused clear leave no note, so nothing is sent. With no other chat open
   nobody sends to a cleared chat into which the owner types the start line; if that chat's first text is another
   one, its own clock's read may send the line (A2 of PR #568). Read at version 0.25.0 (#627); steps 1, 3 and 6 at
   0.26.0 (#644)

## Not covered

- The bodies of the test files under `hooks/`, and `types/index.d.ts`.
- The host's own calls: `atom`, `read`, `update` and the `$` interface.
- The problems log (`log()`) and the move of the store's records when a queue folder moves (`migrate()`): named, not
  walked through.
- The exact wording of toasts, and the layout of each button row.
- The rule for changing a Session line by hand, in the session-rules skill, references/parking.md.
- Anything a function does that keeps its name and changes meaning: the test cannot see it.
