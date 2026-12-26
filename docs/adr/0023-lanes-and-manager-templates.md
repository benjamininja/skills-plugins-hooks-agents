# ADR-0023: Lanes: more than one builder manager in a project

- Status: accepted (the owner, 2026-12-23: the design of the lanes on #398, the
  plan of the shared text on #401), revised (Revision 1, 2026-12-26: a project
  with no general manager)
- Date: 2026-12-23, written down on 2026-12-26
- Scope: `session-rules` (`references/lanes.md`, `references/merge.md`),
  `session-dispatch`, the planner, manager and project rules templates
- Tickets: tools #398, #401, #407; it closes #232; Revision 1: #487

## Context

The shared rules knew one builder manager per project. Dugout Standard has run
two since 2026-12-21 on text of its own, this repository since 2026-12-23
(#407), and the dynasty project wants the same later. Without shared text each
project writes its own version, and the versions drift.

Two things were measured first (#401, 2026-12-23):

- **A manager's lasting cost is its start-up, not its memory.** It has 85,000
  to 95,000 tokens in context at its first reply, and pays a start-up again at
  every clear. It reserves 274 to 640 MB. An idle one uses no tokens until it
  gets a message.
- **Most of what holds work up is not a lack of managers.** Tickets that share
  one file, one full test run at a time, missing briefs and the owner's own
  answers all stay as they are when a manager is added.

## Decision

- **A quiet project has a planner and one general manager.** Another manager is
  opened for a reason and folds back when the reason is gone. The owner
  decides both, by button, on the planner's proposal.
- **One role, several lanes.** Every manager runs on the same role text. A row
  in the project's lane table gives the lane its folders, label and state
  branch, and a lane needs no new role file, skill or reviewer. Five kinds are
  written down as templates: general, app, docs, etl, build.
- **The lane label decides who takes a ticket.** Each file has one owning lane,
  and the general lane owns what no row names. Rules, roles, state files and
  decision records are in no lane.
- **The reason is tested, not felt.** Two streams have tickets ready that share
  no file and no test resource, and no test of one reads the other's files. A
  build lane also needs three tickets with a brief.
- **What limits the number is the machine:** 7 GB of memory available before
  one more is asked for. It is a first setting, until #379 has measured it.
- **While two or more managers run, a merge waits** until the tests on the main
  branch's newest commit have finished green. A project with no tests on a push
  reads what reached the main branch since its proof, and proves again where a
  file meets.
- **Shared steps have one named manager:** the pulls of a main checkout, branch
  sweeps, the order of migrations and, for now, the owner's queue.

## Considered

- **A role file per kind of manager:** each copy has to be kept level with the
  others, and only the folders and the label would differ.
- **A fixed number of managers per project:** it fits no week. A docs lane is
  busy once and then empty.
- **A firm test that opens a lane by itself:** each manager is one more chat for
  the owner, so the owner decides.
- **No wait before a merge.** With one manager, a merge reads the main branch's
  last finished run and does not wait. With two, neither knows what the other
  just merged, so two green PRs can be red together. It has not broken anything
  here yet: on 2026-12-24 two merges met six seconds apart with no harm (PR
  #440). The owner chose the wait on 2026-12-23.
- **One shared set of CI checks for all projects:** no two projects need the
  identical check today, and one bad change would stop all of them. Nothing is
  shared until two need the same check.
- **Each session writes its own queue entries:** the owner chose this on
  2026-12-23. It is the second PR of #401; until then one manager writes the
  queue (ADR-0016).

## What reopens it

- The count from the first wave on this text: merges per lane, tickets that
  waited on another lane, and each manager's tokens per merge. It goes on #401.
- #379's measurement of the memory floor.
- The wait before a merge costs more than it stops: the count shows merges held
  by it and no red main branch it kept away.

## Consequences

- The exam of #404 (2026-12-25) found nine of ten manager sessions merging
  without the wait, because the rule stood only on a ticket. It now stands in
  `references/merge.md`, which a manager reads before a merge, and in this
  repository's rules file.
- Each project's planner writes its own lane table. This repository's table
  comes with this record.

## Revision 1 (2026-12-26): a project with no general manager

Where it differs from the text above, this section is current.

- **The owner may also end the general lane.** Two of the three projects go
  over to named managers with no general one (#487
  issuecomment-8095511320). The lane table then gives the general lane's files
  and its shared steps to other rows. This repository keeps its general
  manager.
- **What no row covers** goes to the docs manager first, by the owner's button
  (#487 issuecomment-8096013073). It proposes a lane, with the text for it if
  it is new. The planner decides, and a new lane also needs the owner's yes.
  Where there is no docs manager the planner does all of it.
- **Unchanged:** one role text for every manager, one owning lane for each file
  that a row names, and the wait before a merge.
