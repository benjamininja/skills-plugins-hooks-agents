# How work is grouped and labelled

One standard for every project of the owner: what a milestone is, what
each label means, and what the board shows. A session or a person who
files, sorts or looks for work starts here.

The owner settled its choices on 2026-12-26, after a study of three
projects. Each answer is recorded on
[#487](https://github.com/benjamininja/skills-plugins-hooks-agents/issues/487).
The tools docs manager keeps this page. A change to it is a pull request
here, and the planners of the projects that use it are asked first.

What a session does at each step is in the `session-rules` skill and in
its project's rules file. Where a rule or a skill does not match this page
yet, the rule holds until its text has changed.

## One home for each fact

| Question | Where it stands | Set by |
|---|---|---|
| Which result does it serve? | Milestone, exactly one per open ticket | Planner, at filing |
| Which larger ticket was it split from? | Parent issue | Planner, at filing |
| How big is it? | `tier:` label | Planner, at filing |
| Which manager works it? | `lane:` label, once a project has two managers | Planner, at filing |
| What must be finished before it can be done? | "Blocked by" link | Planner. A blocker that closes stops blocking. |
| Must it wait for a decision made elsewhere, a date, or a later day? | `held` label, with a `Held:` line that says what ends the wait | Planner |
| Must a person lead it? | `human-led` label | Planner |
| Does a session, or a person outside, owe it an answer? | `waits:<who>` label, such as `waits:planner` | Whoever waits |
| Is it next, in work or done? | The board's Status | See "The board" |
| Which person is on it? | Assignee, always a person | That person. A session assigns one only on that person's own word. |
| What ends it: a change, a finding, a decision? | Kind: a `wayfinder:` label | Planner, at filing |

A fact that has a home here is not written in a second place.

**Filed by someone other than the planner,** a ticket gets `tier:unset` and
nothing else from this table. The planner gives it its milestone, size, kind
and lane.

## Milestones

**A milestone is a result that can finish.** Its description has two
sentences:

- *Covers:* what belongs in it. It is read when a ticket is filed.
- *Done when:* something a person can check. It is read when the
  milestone is closed.

**Upkeep** is the one standing milestone of each project. It takes what
fits no result, and it never closes.

- **Filing.** Match the ticket to *Covers*. If two fit, the thing being
  changed decides. If none fits, it goes to Upkeep.
- **Name.** The result in plain words, with no stage number.
- **A new one** needs at least five open tickets that no *Covers*
  sentence holds, and the owner's yes.
- **Size.** Past about 20 open tickets it is split in two, also with the
  owner's yes.
- **A due date** only where there is a real last day.
- **Closing.** The planner closes it when *Done when* is true, moves what
  is left, and tells the owner.

Example, from this repository:

> **Skills catalog current and safe.** Covers: the skills this repository
> carries: updates, renames, removals, and which may start by themselves.
> Done when: no upstream update has waited longer than a month, and every
> skill that may start by itself is audited.

## Parents and maps

- A ticket has a parent only when it was split from a larger one. Never
  "the project": GitHub allows 100 children, and a parent of everything
  sorts nothing.
- A **map** is the parent of a large question whose way is not clear yet.
  It says how the work was decided and split. A milestone says what the
  work delivers. So one map may feed several milestones, and a ticket does
  not take its parent's milestone unread.
- A map's body has five parts: Destination, Notes, Decisions so far (one line
  and a link each), Not yet specified, Out of scope. Its open tickets are its
  children and are not listed.
- A map or a record has one milestone of its own, by its own subject, or
  Upkeep.
- A map with nothing left to decide is ready to close. Closing it is the
  owner's word.

## What waits, and why

| The ticket waits for | It gets |
|---|---|
| another ticket, without which it can't be done or can't be right | a "blocked by" link to that ticket |
| its turn on a file that another ticket changes first | no mark: its place in the order of the board's cards. With no board, or one that no script can read: `held` |
| a decision that is made elsewhere (the owner's yes to a task's plan too), a date, or a later day (parked) | `held`, and the `Held:` line |
| a person who leads it: the ticket itself is a talk, a decision, or a step by hand (a setting, an account, a machine) | `human-led` |
| an answer from the planner, or from a person outside the project | `waits:<who>` |

A question or a step for the owner also goes into the project's queue file,
as `session-rules` says. The label shows it on the ticket; the queue brings
it to the owner.

- **The blocker is the ticket that closes with the change waited for.** If
  only a part of a large ticket is waited for, that part gets a ticket of
  its own.
- **Free is not yet ready.** When the last blocker closes, the planner
  reads the ticket again before it moves to Ready.

## The board

Every project's board has the same five columns, in this order:

| Column | Means | Moved there by |
|---|---|---|
| **Backlog** | open, and not next | GitHub, when the ticket is added |
| **Ready** | next: it has its brief, the owner's go where one is needed, no open blocker, no `held` and no `waits:`. Work that a person leads needs no brief. At most eight. | Planner |
| **In Progress** | somebody works on it now | Whoever starts the work |
| **In Review** | a pull request that closes it is open | GitHub, by the board's workflow "Pull request linked to issue" |
| **Done** | closed | GitHub |

- Work starts from Ready. Of the tickets that take turns on one file, only
  the first in line stands there.
- A map or a record never stands in Ready or In Progress.
- No session moves a card to In Review, or back while that pull request is
  open, also when it goes to a fresh builder. A pull request that says only
  `Part of #<n>` does not move the card, since work is left on the ticket.
- A session shows its work by In Progress and the manager's start comment on
  the ticket. So whoever wants to start looks at both, and at the assignee.
- **By result** is the owner's view on every board: the open tickets
  grouped by milestone, with the columns Title, Status, Labels, Milestone,
  Parent issue and Linked pull requests. A result with nothing in Ready,
  In Progress or In Review stands still.
- **On a private project's board no script can read or move a card,** since
  the boards token has no right to that repository. There the planner's word
  on the ticket stands in for Ready, and the check before a start reads the
  ticket. The manager's start comment alone shows that work has begun.
  GitHub still fills Backlog, In Review and Done. The owner may move
  cards by hand; nothing waits for it. So By result can show a result as
  still while a builder is at work on it, and the weekly check reads the
  tickets there, not the columns.

## Labels

| Family | Labels | Color |
|---|---|---|
| Size | `tier:low`, `tier:medium`, `tier:high`; `tier:haiku` for mechanical work; `tier:none` for work that a person leads, a map, a record, work a planner writes itself, or a wait for somebody outside the project; `tier:unset` until the planner has seen it | `FEF2C0`, pale yellow |
| Lane | one `lane:` label for each manager the project has, `lane:general` for a general one | `1D76DB`, blue |
| Waiting | `held`, `human-led`, `waits:<who>` | `D93F0B`, orange |
| Kind | `wayfinder:task`, `wayfinder:research`, `wayfinder:grilling`, `wayfinder:prototype`, `wayfinder:map` | `0E8A16`, green |

- **What no lane covers.** Where a project has a general manager, that
  manager takes it. Elsewhere the docs manager reads it first and drafts a
  proposal: an existing lane, or a new one with the text for it. The planner
  decides, and sets the lane and the tier. A new lane also needs the owner's
  yes. Until then nobody starts the work. The docs manager then writes the new
  lane's documentation and keeps it as the lane grows. A project with no docs
  manager leaves all of this to the planner. A map may carry no lane.
- **`tier:none` and `human-led` say two things.** `tier:none`: no builder
  works it. `human-led`: no session finishes it alone, since a person has to
  lead it, so it comes with `tier:none`. A map, a record, work a planner
  writes itself, and a ticket that waits for somebody outside the project
  are `tier:none` without it.
- **The Assignee says which person leads.** With nobody assigned, any
  developer of the project may take it. Where only one person can do it, a
  session asks that person before it assigns them.
- **There is no `backlog` label.** Backlog is only the board's column. A
  parked ticket is `held`, and its `Held:` line says what wakes it up.
- **Every ticket has one kind,** open or closed, under a map or not, except
  a standing record (next section).
- **A label exists because something reads it:** a rule, a script or a
  view. A project may add its own on that condition.
- **GitHub's default labels** stay where they are and are not used. The
  `triage` skill needs three of them.
- **A label in use is renamed,** never deleted and made again, so its
  tickets keep it. The same holds for a milestone.

## The kind of a ticket

What ends the ticket decides its kind:

| Kind | It ends with | Not to be mixed up with |
|---|---|---|
| `wayfinder:task` | a change: code, data, a document, rule text, a setting. Also when something has to be found out first | |
| `wayfinder:research` | a finding or a figure, written on the ticket. It changes nothing itself | a check that goes on to repair what it finds: a task |
| `wayfinder:grilling` | a decision that a person makes in a talk | a task whose plan needs a yes |
| `wayfinder:prototype` | something rough that a person reacts to | the first version of the real thing: a task |
| `wayfinder:map` | the way to a large question is clear ("Parents and maps") | a ticket that only has children |

- **The names come from the `wayfinder` skill** and are fixed there. The skill
  uses them for the tickets under a map; this table holds for every ticket.
- **A standing record has no kind:** a ticket for reports or counts that has
  no end of its own.
- **Kind and size are two facts.** A task may be `tier:none`, and research
  may have a size when a builder does it.

## Starting a new project

Begin with one result milestone, the `tier:` and kind labels, `held`,
`human-led`, `waits:planner`, and a board with the five columns and By result. Add the
rest when it is needed:

| When | Add |
|---|---|
| a ticket fits no result | Upkeep |
| five open tickets share a result that nothing covers | a milestone, with the owner's yes |
| a second manager starts | a `lane:` label on every ticket |
| an answer comes from a person outside the project | a `waits:` label for them |
| the way to a result is unclear | a map |

## Bringing an existing project over

1. **Save the way back:** every ticket's milestone and labels, in a
   comment on the project's ticket for this work.
2. **Draft the milestones** with their two sentences, and sort every open
   ticket by them. The owner says yes once, to the whole list.
3. **Rename** the milestones that carry on. Then make the new ones, move
   the tickets, and close the ones left empty.
4. **Read it back:** every open ticket has one milestone, and it is the
   one it was sorted to.
5. **Change the rules that name a label** before the label goes. A
   `backlog` label goes ticket by ticket: `held` and its `Held:` line first,
   then the old label off. A `held` that means only another ticket or an
   answer comes off, with its `Held:` line, once the link or the `waits:`
   label is on. One that means a turn on a file comes off the same way once
   the board's cards show that order; with no board, or one that no script
   can read, it stays.
6. **Bring the board** to the five columns and By result.
7. **Clean the history,** since later sessions read closed tickets too. Each
   closed ticket gets its kind. Where a rule or a figure in it was replaced
   later and it does not say so, its body gets a first line `Replaced:` with
   what holds now and the link. Nothing else in it changes.

Steps 1 to 4 took one sitting for 77 open tickets here.

## What keeps it true

- **At filing,** the planner sets milestone, tier, kind and lane in one step.
- **Once a week** the personal-assistant runs `tools/work_check.py` of this
  repository at its sweep. It lists what has drifted and changes nothing. The
  lanes need `--lanes`, and the board's columns need `--board`. Among what it
  looks for:
  - a ticket with no milestone, tier or lane, or `tier:unset` for more
    than a few days (a map with no lane is listed too, and is fine);
  - a sized ticket (`tier:haiku`, `low`, `medium` or `high`) with no kind
    label, or any ticket with two; a `tier:none` ticket with no kind is not
    listed, since a standing record has none;
  - a ticket in Ready or In Progress with an open blocker, `held` or
    `waits:`;
  - a milestone or map with nothing open, or a parent above 80 children;
  - an Upkeep above a quarter of the open tickets.

  Each planner corrects its own project. The findings of a private project
  stay in that project.
- **On 2027-02-20** the docs manager checks whether a milestone of this
  repository has closed or is close to it. If neither is true of any, this
  repository goes over to lasting areas, by the owner's decision of
  2026-12-26.
