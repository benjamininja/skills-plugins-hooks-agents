# A ticket and a brief

A planner reads this file before it writes or changes a ticket or a brief
or sets a tier, and a manager before a dispatch. The tiers, who sets one
and what a ticket with none may do are in `SKILL.md`, "Tiers". A gap
ticket's parts are there too, under "The planner".

## What a brief names

A brief names its tier, its done condition and its proof command. A low
brief also names the files. A medium brief names the question, where to
start and the shape of the answer. Each proof command is one a builder may
run under the builders' settings file, or the brief says the manager runs
it at re-proof. A brief names its `Profile:`, or `none`, and for `probe`
it also names its hosts, as the template does. A brief names its `venv:`
line (`light`, `full` or `no`). A brief whose work changes the project's
list of packages (`requirements.txt` or the file the project rules file
names for it) always says `venv: full`: a light environment reads the main
checkout's packages, so it can't prove a change to them. A brief has its
`Heavy:` line, which `SKILL.md`, "A brief", explains. `yes` holds a heavy
place for the builder's whole time. Browser tests alone are `no` in a
project whose builders' settings set `CLAUDE_HEAVY_PLACE`: each test run
takes a place of its own while it runs (tools #648). In any other project
they stay `yes`. A brief holds no double quote. Template: `templates/brief.md` in this plugin.

**A large piece is cut so that each part can be checked by itself.** A wide
rename goes in three: add the new, move the users, delete the old.

**A new or redrawn page** is read with the skills `evaluate`, `fortify` and
`articulate` on its mock-up, before the owner clicks through it and before
its code. The brief asks the builder for it, and the findings go on the
ticket.

**A changed ticket ends its go.** When what the owner would see, or the
done condition, changes after the owner's go, the planner who changes it
says on the ticket that the go has ended, and the go is asked again.

**A decision or a go in a comment reaches a builder by its link,** in every
project: the ticket alone does not say which comments count. A fresh builder
that takes over gets those links again in its prompt.

**The last editor of a comment** is the manager's read, where `dispatch.json`
has `builderToken`. The dispatch script reads the ticket's body only. So the
manager reads the `editor` of each such comment (`SKILL.md`, "How to check")
before a dispatch, a fresh builder's too, and before it sends a link.

What the builder can do limits what a brief may ask, so whoever writes one
knows these four:

- each command in it has a form of "Command forms a builder's mode lets
  through" in `references/builder.md`;
- a builder writes no file under `.claude/` (the same file, "A builder's
  state"), so a change there is no builder's work;
- a brief that changes a file under `.github/workflows/` says so: where the
  builders have a login of their own, the manager pushes that commit
  (`references/builder.md`, "When GitHub refuses the login");
- a `Review: two` line on the ticket asks for two review passes
  (`references/code-review.md`, "Two passes").

## Hosts and profiles

- A planner who names hosts in a brief checks their `robots.txt` first
  where it can, and leaves out a host that disallows a Claude or Anthropic
  agent ("Reading the web" in `references/builder.md` names them).
- Before a `Profile: probe` or a `Profile: oneshot` line goes on a ticket,
  and before such a ticket is dispatched, read "Probe scripts" or
  "One-shot scripts" in `references/builder.md`.

## Milestone, lane and board

The standard is `docs/work-standard.md` of the central repository. What it
asks of a session:

- **At filing** the planner sets the milestone, the tier, the kind (one
  `wayfinder:` label, by what ends the ticket; a standing record has none)
  and, where the project has a lane table, the lane. A ticket split from a
  larger one gets that one as its parent. Anyone else files with
  `tier:unset` alone.
- **What a ticket waits for** has one mark:

  | It waits for | Mark |
  |---|---|
  | another ticket | a "blocked by" link to it |
  | a decision that is made elsewhere, a date, a later day | `held`, and a `Held:` line under the `Tier:` line that says what ends it |
  | a person who leads it: the ticket itself is the talk, the decision or the step by hand | `human-led`, with `tier:none`; the Assignee says who. Nobody assigned: any developer of the project may take it |
  | an answer from a session or a person | `waits:<who>`, set by whoever waits, taken off by whoever answers |
  | its turn on a shared file | none: the order of the cards is the order (with no board: `held`) |

- **A session assigns a person only on that person's own word,** also where
  a skill such as `wayfinder` claims a ticket by assigning it. A map, a
  record and work a planner writes itself get no `human-led`.
- Only the planner or the owner sets or lifts `held`. If the label and the
  line disagree, the ticket counts as held.
- **Ready is the planner's column.** A ticket moves there when it has its
  brief, the owner's go where one is needed, and nothing it waits for:
  eight at most, and of those that share a file only the first in line.
  When a last blocker closes, the planner reads the ticket again before it
  moves.
- **Whoever starts the work moves the card to In Progress:** the manager
  at a dispatch, a planner for its own work.
- **In Review and Done are GitHub's.** The board moves a card to In Review
  when a PR that closes the ticket opens. No session moves one there, or
  back while that PR is open, also when it goes to a fresh builder.
- **A board is written by its own project:** the planner decides what it
  shows, and the planner or a manager runs the script, for a step that can
  be undone with no word from the owner. Deleting a field or a view needs a
  ticket. A ticket goes on another project's board by asking that planner.
- **The call** reads a card, and with `--to` moves it:
  `python <central checkout>/tools/board.py status <owner> <board> <issue URL> [--to "In Progress"]`.
