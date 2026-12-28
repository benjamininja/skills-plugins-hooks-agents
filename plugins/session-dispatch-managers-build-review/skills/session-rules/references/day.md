# The day: its end and its morning

Every role session reads this file when the owner says that the day is
over, and a planner also in its first turn of the morning. It is the order
of the steps (the owner, tools #427). How a prep and its accuracy
pass are made is in `references/save.md`, and how a reset is made in
`references/reset.md`.

## End of day

The owner says once, to any one planner, that the day is over. That
planner tells the other planners in one message each, and starts its own
part. The message only stops new work and asks for a save. It approves
nothing, so a planner acts on it as it stands.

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
4. **Each manager** reads the main branch's CI once and notes each
   builder's branch and head under In flight. When its work in hand has
   finished or is saved, it does the prep with the accuracy pass. A run
   that must finish is named in Saved. Where a project has more than one
   manager, the one that writes the owner's queue prepares last, when its
   planner says that the others have and that step 5 is done: so a question
   of the evening still gets into the queue.
5. **The planner looks back.** It goes through what the owner typed and
   answered that day, and checks that every topic agreed on has an issue.
6. **The planner's own prep comes last,** with the accuracy pass. Its
   Next list then starts with the order of the morning: which managers
   have work, what each does first, and which stay closed.

The owner types no clear in the evening. The prepared sessions wait, no
planner restarts itself, and nothing is reset before the morning. If the
owner takes work up again, the session the owner writes to goes on, and
repeats its prep after it.

## Good morning

The owner clears each planner's chat and pastes its start line. That is
the "Good morning", and nothing else has to be typed, unless a manager
asks for its `session-dispatch` command.

1. **The planner reads** the files of its read list.
2. **It tells the owner what waits on the owner,** at once in its chat and
   before any other step: from the state file's Waiting and the queue
   files it has just read, in the order of what it sets free.
3. **It resets each manager** that is prepared and has work, one after
   the other. Before each clear it looks for what reached that chat after
   its last push. The app's list of a chat's events does not show an
   unread message, so it also reads the tickets of that manager's
   builders for a report that came late. A manager that the owner has
   already started is left alone. One with no work stays closed.
4. **It runs the issue and PR lists** of its read list, reads what moved
   since its save, and answers what waits for it (`waits:planner`),
   before its own Next list.
5. **It gives the owner the rest of the brief:** what the lists added to
   what waits on the owner; what each lane does next; what was not reset,
   and why.
6. **Each manager,** reset or started by the owner, replaces its
   builders that have work left
   (`references/reset.md`, "Builders").
