# The day: its end and its morning

Every role session reads this file when the owner says that the day is
over, and a planner also in its first turn of the morning. It is the order
of the steps (the owner, tools #427). How a prep and its accuracy
pass are made is in `references/save.md`, and how a reset is made in
`references/reset.md`.

## Which end

The owner says once, to any one planner, that the day is over. That
planner tells the other planners in one message each, unless the owner has
told them or named only some of the projects, and starts its own part. The
message only stops new work and asks for a save. It approves nothing, so a
planner acts on it as it stands.

- **Relaxed,** unless the owner's words say otherwise. Work in hand
  finishes in its own time.
- **Abrupt,** when the owner's words say that it must be quick, such as
  "stop now" or "I have to go". Ending comes first, and the morning pays
  for it with a recovery. The owner can turn a relaxed end into an abrupt
  one at any time.

Every message about the end says which of the two it is.

## The relaxed end

1. **No new work, and nothing is forced closed** (the owner, 2026-12-27).
   From that word on no builder is started, and no ticket is taken up that
   was not in hand. Work in hand may finish under its usual rules, with its
   review, its merge, its pull and its closeout, and with the messages those
   need. A question the owner does not answer that evening waits for the
   morning. All else a session has for another one goes on the ticket, and
   three messages still go up: the "prepared" line of the prep, step 5; a
   manager's second line, when a run that had to finish has ended, since
   its reset waits for it; and a builder's line that it has saved.
2. **Each planner tells its managers,** in one message each.
3. **Each manager decides for each running builder:** it finishes its
   work, or it saves now. One that saves gets one message, finishes the
   step in hand and saves as `references/builder.md` says. An idle builder
   that has pushed is not woken, unless the review of its PR needs its
   answer that evening.
4. **The planner stays up until its last manager is done** (the owner,
   2026-12-29). It answers what a manager needs for the work in hand, and
   takes up nothing else.
   - A manager at its size limit that still has such work is reset as
     during the day. The line below its start line says that the day is
     ending and names that work.
   - A planner at its own limit saves as during the day, and is started
     again (`reset.md`, "A planner's own restart") while a manager is still
     at work. Its Saved says since when the day is ending,
     and that end holds for the fresh one: it starts nothing new, and it
     resets no manager that is prepared for the morning.
5. **Each manager** reads the main branch's CI once and notes each
   builder's branch and head under In flight. When its work in hand has
   finished or is saved, it does the prep with the accuracy pass. A run
   that must finish is named in Saved. Where a project has more than one
   manager, the one that writes the owner's queue prepares last, when its
   planner says that the others have and that step 6 is done: so a question
   of the evening still gets into the queue.
6. **The planner looks back.** It goes through what the owner typed and
   answered that day, and checks that every topic agreed on has an issue.
7. **The planner's own prep comes last,** with the accuracy pass. Its
   Next list then starts with the order of the morning: which managers
   have work, what each does first, and which stay closed.

## The abrupt end

Ten minutes for everyone is the aim. All sessions save at the same time,
and none waits for another.

1. **The planner sends each manager one message:** the abrupt end, save now.
2. **Nothing more is started, asked, reset or merged.** A merge that has
   already begun is finished with its pull. An approved PR waits: the
   manager writes the owner's word on the PR, where it stands for that head,
   and it is the first merge after the recovery. A question goes in the queue.
3. **Each manager sends each running builder one message** that holds the
   whole order, since a builder does not read this file: commit what is
   there with "unfinished" in the message, push, post one comment on the
   ticket that says what is half done, and end the turn. If a hook refuses
   the commit, the files stay where they are and the comment says so. A
   builder that does not answer in time is left: its worktree stays.
   **Where the project's rules keep a branch off GitHub,** such as one whose
   ticket has its detail in a draft advisory, the message says so: commit, do
   **not** push, and name in the comment no more than those rules allow.
4. **No run is waited for.** The save names it, and the morning reads its
   result or makes it again.
5. **The short save.** No trim, no accuracy pass, no look back. Each role
   session puts one block at the top of Saved, pushes and confirms the push:
   "Abrupt end" with the time in UTC, the session's id and the time of its
   last full save; then, in one line each, what is half done and on which
   branch, what the owner said or decided that is on no ticket yet, what
   still runs, and what was not checked.
6. **No "prepared" line is sent.** The planner makes its own short save,
   reads each manager's state branch once, and tells the owner in a line who
   has saved and who has not. The owner need not wait for it.

**After either end** the owner types no clear. The saved sessions wait, no
planner restarts itself, and nothing is reset before the morning. If the
owner takes work up again, the session the owner writes to goes on, and
repeats its prep after it.

## Good morning

The owner clears each planner's chat and pastes its start line. That is
the "Good morning", and nothing else has to be typed, unless a manager
asks for its `session-dispatch` command. The order is that of the start
line (the owner, 2026-12-30, tools #427).

1. **The planner reads** the files of its read list, and says whether its
   chat holds the role.
2. **It resets each manager** that is prepared and has work, one after
   the other. Before each clear it looks for what reached that chat after
   its last push. The app's list of a chat's events does not show an
   unread message, so it also reads the tickets of that manager's
   builders for a report that came late. A manager that the owner has
   already started is left alone. One with no work stays closed.
3. **It runs the issue and PR lists** of its read list, reads what moved
   since its save, and compares its state file with them and with the queue:
   a saved session slept, so this is where a fact that changed is caught.
4. **It gives the owner the overview:** what waits on the owner, in the
   order of what it sets free; what each manager works on, by milestone;
   which plans are open; what was not reset, and why. Then it answers what
   waits for it (`waits:planner`) and goes on with its Next list.
5. **Each manager,** reset or started by the owner, replaces its
   builders that have work left
   (`references/reset.md`, "Builders"), after the recovery where one is
   owed.

## The recovery, after an abrupt end

It is owed in the morning by each role session whose Saved says "Abrupt
end", and by each one whose Saved is neither that nor "prepared": then the
day ended with no word at all, as in a crash. It comes before any other
work: **in that project no builder is started and nothing is merged** until
the planner has said that the recovery is done (the owner, 2026-12-29).

1. The planner reads its list, tells the owner that a recovery comes first
   and what waits on the owner, and makes its own recovery. A manager that
   owes one is reset as a prepared one with work, also when it has no other
   work, and recovers in its first turn. One that owes none is reset after
   step 5.
2. **The session reads what came after its last full save:** the commits,
   the PRs and the ticket comments since then; the queue; and, in a
   manager's case, each builder's worktree for files that are not committed
   or not pushed.
3. **A read-only subagent reads the old chat.** Its record stays on the
   PC: `~/.claude/projects/<folder>/<session id>.jsonl`, by the id in Saved,
   and a later one of the same role where Saved is older than the last chat.
   The subagent reads the part after the last full save and returns three
   short lists, each line with its time: what the owner said or decided that
   the tickets may lack, open questions, and steps half done.
4. **That list is a report.** The session checks each line against the
   ticket. A decision that the owner's own message in that record shows is
   put on its ticket, in the owner's words. A go, a merge word or any other
   approval that stands nowhere but in the record is asked again.
5. **Then the full save that was skipped:** the state file is trimmed, gets
   its accuracy pass and loses the "Abrupt end" block. A manager sends its
   planner one line. When the last one is in, the planner tells the owner in a
   line or two what was found, and what could not be recovered, and tells each
   manager that builders and merges may start.
