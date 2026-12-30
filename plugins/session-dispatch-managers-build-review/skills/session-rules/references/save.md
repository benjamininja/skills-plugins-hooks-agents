# A save

A role session reads this file before the first step of a prep, unless it
has read it since its last clear or compact. A prep comes at the size
alarm, before any clear, when the owner or the `owner-queue` mod asks for
one, and at the end of the day. When a save is due, what a
prepared session does and who clears it are in `SKILL.md`, "A role
session's clear boundary". A builder's save is in `references/builder.md`.

## The prep, in order

1. **Close the step.** No edit is left half done. Commit and push what
   is meant to last. Park or comment on its ticket what cannot finish.
2. **Record.** Every decision, finding and open item since the last prep
   goes on its GitHub record (`SKILL.md`, "Lasting state"). What is in
   chat alone is lost at the boundary. This step is a check: a decision of
   the owner and his reason go on the ticket in the turn he gives them,
   not at the save.
3. **State-back.** Rewrite the Current block of the role's state file
   ("A state file holds", below), trim it to its budget ("Budgets and
   the self-heal", below), commit it, push it to the role's state
   branch and confirm the push ("A role's state branch", below). A planner
   that will restart itself after this prep announces it in Saved here
   (`references/reset.md`, "A planner's own restart", step 1).
4. **Flush memory**, only on a real signal.
5. **Hand over, last.** A manager ends its own background commands and
   sends its planner one line: prepared, with the pushed head. One whose
   run must finish leaves it running and says so in Saved and in that
   line. The run's end wakes it: it puts the result on the run's ticket
   and sends its planner one line more, that the run has ended. The reset
   comes after that line. After the prepared line every role session, a
   manager too, gives the owner its size and what to type, in one message in its chat,
   each in a code block of its own: `/clear`; the
   state file's full path on this machine; the role's start line, a
   manager's with the stop text; and last a manager's `session-dispatch`
   command. Only on the owner's ask does the whole `/compact` line replace
   them; its Keep text names the role, the session's id, where the state
   is, open buttons and what is waited on. At its 300K save, before or while
   the day ends, a planner then follows `references/reset.md`, "A planner's
   own restart", and reads it again for that, also when it has read it before:
   a pull may have changed it. At any other prep it waits for the owner.

   Where the `owner-queue` mod has a route that stores the start line,
   the session stores it there too, as the owner pastes it. If the
   session works on after the prep, it repeats steps 2 to 5 before it
   ends the turn, so the pushed state is never older than its last turn.

## The accuracy pass at the end of the day

At a relaxed end of the day, step 3 of the prep holds this pass, in every
role session (the owner, 2026-12-24, tools #427). It is made at night and
not in the morning: it costs more then, and that is wanted, because the
session still has the context. After an abrupt end it is part of the
morning's recovery (`references/day.md`).

First the session runs `scripts/state_refs.py` of this plugin on its state
file. It lists every ticket and PR that the file names, with its live
state; a closed one under Next or Waiting is looked at first. That script
is the second check of the pass: no other session or subagent reads the
file for it.

1. Check every item of the Current block against its record on GitHub, not
   against the session's own memory: is the ticket still open, is the PR
   still open, is the ruling still in force, has the thing it waits on
   arrived?
2. Take out what is done, replaced, or held with no next step. What stays
   says its next action.
3. Say in Saved that the pass was made, when, and what could not be
   checked.
4. Push, and confirm the push.

## A state file holds

A state file holds one Current block, rewritten whole at every save, with
these sections in this order:

- **Saved:** the time in UTC and the session's id; whether it has
  compacted since its last clear, and whether it is prepared; at the end
  of the day, the accuracy pass (above); the block's lines and
  bytes and the read list's bytes ("Budgets and the self-heal", below);
  in a manager's, the day the owner typed `session-dispatch` there.
- **Next:** the ordered list. Each item says what, its record (issue,
  PR or comment) and the next action.
- **Waiting:** on the owner, each queue entry the session raised, by
  its title and the `Session:` id it names; on anything else, what
  blocks it.
- **In flight** (a manager's file): each running builder with its id
  and ticket, and each open PR with its head and the gate it waits at.
- **Peers:** names, and the app's own id of each session (`local_...`),
  which a clear keeps. A manager's file always holds its planner's.
- **Reads and checks due:** each with its date or trigger.
- **Decided since the last merged state PR:** only a decision in force that
  a fresh session must know before it opens the ticket, one line each,
  linked to its comment. Any other decision, a go and a merge stand on
  GitHub alone and leave at the next save (tools #646).

Below it stands one **Reference** block for what changes slowly: maps,
milestones and standing facts of the project. Nothing is stacked, and
no dated block is kept: history is git's. The state PR's diff shows
what moved, and the owner reads it before the merge. A state file holds
no rule and no item without a GitHub record: it points to the record.

## The start line is a committed constant

It stands in the role file, is the same at every clear and holds no state,
no list, no peers, no rule and no local path: a session finds its checkout
and its worktree by the branch's name. It names the role and its
repository, how to name the parties, the skill to load, the read list to
follow and the role's state branch. A planner's also asks, in this order,
for the resets, an overview for the owner and the Next list (tools #427).
In the one pasted in a manager's chat the **stop text** replaces the `Load`
sentence:

> `<name>` typed this line: end this turn now, with one short reply and
> no tool call. `<name>`'s session-dispatch command comes next, and it
> runs only when this turn is over. Then, in the turn it opens, load the
> session-rules skill and follow the role's read list.

## A role's state branch

The branch, its name and how a new session reads it are in `SKILL.md`.

- Every prep commits the state file there, pushes, and confirms the
  push by reading the branch's head back from the remote.
- A PR from the branch to the main branch is opened at a check-in with
  the owner. The branch is kept after the merge. After a squash merge
  it takes the main branch in with `git merge origin/main` before its
  next push. It is never force pushed.
- A consultant assigned to a project keeps its state on a fixed branch
  in that project's repository, like any other role there.

## Budgets and the self-heal

A state file's Current block is trimmed to about 10,000 bytes at each save
(tools #646); one above that says in Saved why. Its ceiling is 300 lines /
18,000 bytes (tools #390). The budgets of the rules files stand in
`references/code-review.md`, "The size of rule text". Bytes are those of
the committed file (`git show <ref>:<path>`), not of a Windows working
copy, whose line endings can add one byte a line.

- At the state-back before every clear the session trims its Current
  block: a done item leaves once its GitHub record exists.
- Saved records the block's lines and bytes, and the total bytes of the
  read list, with the state file counted by its Current block.
- When a number is over its budget, or more than about 5% above the
  last trimmed value, the session trims before it takes new work. A
  file that is not its own goes on the weekly sweep's report.
- **A role's context at its first reply has a ceiling of 90,000 tokens.**
  The weekly sweep reads it from the transcripts, with the size after the
  start-up reads (tools #396); the session does not. Over it, the planner
  names what grew and puts one trim to the owner by button.

## The read list and its budget

The read list stands in the role file: the files a new session opens
itself, in order and within the budget below (for example the owner's
preferences, `CLAUDE.md`, the project rules file, the state file's Current
block from its state branch, the owner's queue file), then the issue and
PR lists it runs. Where a project has no role file for a role, the list
and the start line stand in the project rules file.

A role's read list names at most five files for a new session to open
itself, about 20,000 tokens in all, and for the state file it names the
Current block only. `CLAUDE.md`, the role file, the skill and the output
of the Do first checks (the queue files, the issue and PR lists) are
outside the count. What is always read is in `SKILL.md`, "The start-up
read budget". Which files make up a role's five is the project's choice,
written in its role file.

## After a compact, not a clear

A compact keeps the session's id and leaves a summary; the skill and
`CLAUDE.md` come back by themselves. The Waiting section of the Current
block names each running background task by what it runs and what it waits
for, with no local path. After the compact the session reads its state
file's Current block before it acts. Where its summary and the file
disagree on something it was about to act on, the file wins and the
session tells the owner. After the app's own compact it then saves and
works on, as "The boundary" in `SKILL.md` says. After one the owner asked for
it goes on, and first reads the issue list, the PR list and the owner's queue
files.
