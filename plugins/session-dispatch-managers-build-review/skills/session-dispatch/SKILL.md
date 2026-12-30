---
name: session-dispatch
description: Manual. The builder manager's procedures that change things outside the conversation - starting a builder with the plugin's dispatch script, following it up, re-proving and merging a builder's PR, and closing a builder out. Invoked by the owner in a manager's session; no session loads it on its own.
disable-model-invocation: true
---

# Session dispatch

For the builder manager only, and only when the owner has invoked this
skill in the session, or when that word carries over a reset by the
manager's planner (`session-rules`, `references/reset.md`). The rules
every role keeps are in the `session-rules` skill of this plugin; load
it first.

Everything here changes something outside the conversation. So each step is
taken for a named ticket, in the order written, and never on the session's
own guess that it would help.

Every call names absolute paths, and git runs as `git -C <path>`. Never `cd`
into a worktree: it moves the whole session there, and cuts a running
subagent off from its shell.

## Before a dispatch

All of these hold, or there is no dispatch:

- a ticket or a stage is named, and it has a tier (`session-rules`,
  "Tiers"). No tier, no dispatch: ask the planner;
- nothing holds the ticket. One call shows its state, its number of open
  blockers, its labels and its `Held:` line:
  `gh api repos/<owner>/<repo>/issues/<n> --jq '[.state, .issue_dependencies_summary.blocked_by, ([.labels[].name] | join(" ")), ((.body // "") | [scan("(?m)^Held:.*")] | join(" "))]'`.
  It is open, the number is 0, no label is `held` or begins with
  `waits:`, and there is no `Held:` line. Where the project's rules file
  names a board, the card also stands in Ready, or in In Progress or In
  Review when a fresh builder takes over from one that ended (`session-rules`,
  `references/ticket.md`, "Milestone, lane and board", has the call; for a
  repository it can't see, the planner's word on the ticket counts). If one
  of these fails there is no dispatch, and the planner gets one line. A held
  ticket goes only on the owner's word;
- the owner has said, in this session, that this work is to be
  dispatched now. A stage in the project rules file says what may be
  dispatched and in what order; it is not, alone, the word to start.
  When the owner is not in the manager's chat, the go is asked as a queue
  Decision that names the manager on its `Session:` line, and the pane's
  answer is the go. A go has no end date, and one that stands on its ticket in
  the owner's words outlasts the manager's clear or reset. It ends when
  what the owner would see, or the done condition, changes; then it is
  asked again.
  A fresh builder in place of one that ended at its save at 300K, or when
  the owner ended the day, needs no new word: the go on its ticket holds,
  unless the ticket has been held since (`references/follow-up.md`,
  "Follow up").
  **One exception.** A project rules file may name tiers, never above
  low, whose tickets are dispatched without that word. It holds only
  for a ticket whose `Tier:` line the planner set, whose brief names
  its files and its proof. It does not hold for a ticket with
  `Profile: oneshot`, which keeps the owner's word whatever its tier.
  The owner having invoked this skill in
  the session stays required, and nothing under "Never" in
  `session-rules` loosens. The manager says in its next report which
  tickets it dispatched this way. A project whose rules file names no
  such tier keeps the owner's word for every dispatch;
- where the project's rules file has a lane table, the ticket is this
  manager's by its lane label, and no comment on it is a dispatch line
  whose work is still open. At the dispatch the manager posts its own:
  the lane and the builder's name (`session-rules`,
  `references/lanes.md`). In every project with a board it moves the card to
  In Progress then, but leaves one that stands in In Review;
- the plan's weekly usage has been read (the app's `get_usage` tool), where
  the session has that tool and it answers; without it the dispatch goes on.
  When it is high, the manager tells the owner the figure, and the owner
  decides. No fixed share stops a dispatch;
- the brief is written to a file and holds no double quote;
- a brief whose work changes the project's list of packages says
  `venv: full` (`session-rules`, `references/ticket.md`). One that says anything
  else goes back to the planner;
- the project's `.claude/dispatch.json` exists, and the project is on
  the owner's list (`<user profile>/.claude/dispatch-projects.json`).
  The owner writes both; a session never does, and never runs the
  script in a folder it made itself;
- the machine has the memory for one more builder. The script holds
  this itself: the manager passes `-Heavy` when the brief says
  `Heavy: yes` (a brief with no `Heavy:` line is not heavy), and the
  dry run prints the available memory, the floor, the project's live
  builders and whether an apply run would hold. A held dispatch is not
  tried again unchanged. A heavy start made with `-Wait`, which waits in
  the heavy line, is not a held dispatch and does not go to the owner.
  At a hold the manager tells the owner the
  figure, the floor and how many role sessions stand, since each
  standing session holds about 0.3 GB before any builder runs; closing
  or archiving one is the owner's. The override, `-OverrideReason
  <reason>`, is passed only on the owner's word for that dispatch,
  given in the manager's chat, and the manager then posts one line on
  the ticket with the figure, the floor and the reason. It lifts the
  memory hold, the heavy hold and the line hold, and nothing else.

## Dispatch

Read `references/dispatch.md` before the first dispatch of a session, and
`references/follow-up.md` before the first follow-up, and when GitHub refuses
a builder or its commit changes a workflow file.

1. Dry run, always first:
   `scripts/dispatch.ps1 -Name <name> -Tier <tier> -Ticket <n> -PromptFile <file>`
   (the script is two folders above this skill's base folder). A job in no
   plan takes `-NoTicket '<reason>'` in place of `-Ticket`. Read
   every line it prints: the tier, the worktree, the base commit, the
   settings file, the profile, the deny rules, the start command.
   **When a brief has a `Base:` line other than `origin/main`**, add
   `-Base <that value>`. A brief with no `Base:` line starts at
   `origin/main`, fetched at `-Apply`.
   **When a brief names a profile** (a `Profile:` line), add
   `-Profile <name>`, and check that the printed rules are what the
   ticket needs. A profile the script does not know is refused: ask the
   owner to add it, never widen the shared settings file instead. A session never writes
   the profiles file or a base settings file.
2. Only if the dry run shows what the ticket asked for: the same command
   with `-Apply`. A heavy start adds `-Wait` and runs in the background
   (`references/dispatch.md`, "A heavy start waits in the line").
3. Watch by events, not by polling. A follow-up (`stop`, then
   `--resume`) is only for a builder this session dispatched, on the
   same ticket. An idle builder may be waiting for its security review's
   report: its last lines are read before a follow-up.

A refusal by the script is fixed at its cause or parked, never worked
around.

**The main checkout's packages change only while no builder is
running.** A light environment reads the main checkout's packages, so
an install, an upgrade or a removal there changes what every running
builder tests against. Before any such change the manager reads its
list of running builders; if one is running, the change waits for its
closeout or is parked. The install itself is the owner's, or the
manager's on the owner's word.

## Merging a builder's PR

Only after the builder has reported the PR green, and only after the
manager has re-proved every item of the project's Green list itself and
posted the output on the PR. Then one squash-merge. A PR that is not
green is not merged. A builder's PR for a dispatched ticket needs no
further word from the owner, except where `session-rules` keeps the
owner's word (its `references/merge.md`, "Merging on Green": a gate change, a path no required
check covers, the parking list, a migration or published data); any
other PR of this repository (the manager's
own, the planner's) is merged only after the owner has approved that PR.
`references/manager.md` has those merges and the planner's read.

What a manager runs on its own machine at re-proof is a committed
script, run as one plain command under one allow rule that names the
script and whose only wildcard is the script's arguments: never a chained
line, never a `cd` prefix, never an untracked script. What the project's
Green list gives to CI, to a hook's report or to the code review is read,
as the project rules file says. A change to that script is a PR that gets
the code review and keeps the owner's word ("Merging on Green" in `references/merge.md` of
`session-rules`), because the allow rule trusts everything inside it
(#117).

## Closeout

Only for a builder this session dispatched, only when it has stopped,
or for the worktree of a planner's or a manager's own PR this session
merged on the owner's word, and in the order of `references/closeout.md`,
which is read before the first one.
Right after the merge, as
one step with no separate word from the owner, the manager runs
`scripts/closeout.py` for that builder or worktree: a dry run, then the same line
with `--apply`. The script alone removes the worktree and deletes the
branch, and only when they hold nothing unmerged or uncommitted.
Anything it refuses is listed for the owner and left where it is.
The branch sweep (`--branches`) takes merged branches of the owner's own
pull requests and the builders' App's. Nothing else is deleted: not another session's branch or worktree, a
`state/` branch or its worktree, and nothing the owner has not named.
