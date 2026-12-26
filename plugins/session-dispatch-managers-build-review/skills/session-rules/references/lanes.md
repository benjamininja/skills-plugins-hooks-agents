# Lanes: more than one builder manager in a project

Read this only where the project's rules file has a **lane table**, or
when a planner thinks a second manager would help. A project with no
lane table has one builder manager, and nothing below applies to it.
The decision, and what was passed over, is ADR-0023 of the central
repository.

## The resting state

**A quiet project has a planner and one general manager.** Another
manager is opened for a reason, on the owner's button, and folds back
into the general one when the reason is gone.

- **A lane** is a set of files and tickets that one manager holds. The
  lane's label, `lane:<name>`, decides who takes a ticket.
- **A lane template** is one row of the table below: a kind of lane
  this system has met. ("Profile" is another thing: a builder's
  permission set.)
- **There is one manager role.** Every lane runs on the same role text.
  Only the row in the lane table differs, so a new lane needs no new
  role file, skill or reviewer.

## Lane templates

| Template | Owns | What usually blocks it | How it proves work | Folds back |
|---|---|---|---|---|
| **general** | every file and label no other lane holds, `CLAUDE.md` included | the owner's go or merge word | the project's Green list | never |
| **app** | the app's folders and their tests | one browser or UI run at a time; two tickets in one file | the logic tests and the browser suite | nothing ready and nothing running |
| **docs** | `docs/` without the decision records, and the READMEs | a page that waits for an app or data decision | the document checks, links, and the owner's read | after its heavy lift; the same test as app |
| **etl** | notebooks, scripts, migrations, the data registries | one order for migrations; a script that many tickets share | the tests with a database, and a check of the counts | the same test as app |
| **build** | the folder of one large feature or sub-project, under one parent ticket | one shared file, so one builder at a time | the feature's own tests | when its parent ticket closes |

A project copies the rows it needs into its lane table and names its own
folders there. When a lane folds back, the planner adds what it taught
to its row here, in the planner's next text PR.

## When a manager helps

Look at what holds the work first. Only the first row calls for a
manager.

| What holds the work | What fixes it | A new manager? |
|---|---|---|
| Two streams have tickets ready that share no file and no test resource (a port, a database), and no test of one reads the other's files | a second manager | **yes** |
| Tickets share one file | one builder at a time | no |
| Only one full test run fits on the machine | a faster proof | no |
| Migrations reach the live database at a merge | one order across all lanes, held by one named manager | no |
| Ready tickets wait for a date | nothing; the date | no |
| No ticket has a brief | the planner writes briefs | no |
| A manager's context fills | a clear; a manager only if it still fills within one wave | rarely |
| Work waits for the owner's go or merge word | fewer asks; each manager is one more chat for the owner | no, it adds to it |
| The owner cannot see what is moving | the lane labels and one board | no |

- **Count ready tickets by the files each one names,** not by topic.
- **For a build lane, test the first row before the count.** A build
  lane also needs at least three of its parent's tickets to have a
  brief. A large feature whose tickets all change one file is one
  builder at a time, not a lane.
- Where one stream's test reads the other's files and the owner still
  wants two lanes, the lane table names that read, and a PR that changes
  those files runs that test.

## Opening a lane

The planner proposes; the owner decides by button. Above the question
the planner shows:

1. the row of the table above that holds, with the tickets and files
   counted for it;
2. the reason: **speed** (two streams really can run side by side) or
   **focus** (one stream crowds the other out of a manager's context);
3. the memory available on the machine, against a floor of **7 GB**. In
   PowerShell:
   `(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1MB`
   prints it in GB. Below the floor the question is not asked. The
   floor is a first setting, until tools #379 has measured it;
4. the cost: a manager has about 85,000 to 95,000 tokens in context at
   its first reply, and pays a start-up again at every clear. One that
   sits idle uses no tokens until it gets a message.

On the owner's yes, in this order:

1. The planner's PR adds the lane's row to the lane table.
2. The planner sets the lane's label on each open ticket it holds, and
   writes the lane's first Next list as a comment on the ticket that
   records the opening.
3. The planner starts the manager's session with the lane's start line.
   It never starts a builder.
4. The owner invokes `session-dispatch` in that session. An invocation
   in another manager's session does not count for it.

## The rules while a lane is open

**The lane table** stands in the project's rules file. Its columns:
lane, session name, folders, state branch and file, builder prefix,
label. The general manager holds every label with no manager of its own.
A lane's manager has the same role file as the general one. Its start
line adds "for the lane `<name>` only" and names its own state branch.

**Tickets**

- The planner sets the lane label with the tier. A ticket with no lane
  label belongs to the general lane.
- A manager dispatches, re-proves, merges and closes out only tickets
  with its own label. It leaves another manager's builders, branches
  and PRs alone.
- **One line on the ticket at each dispatch:** the lane and the
  builder's name. Before a dispatch the manager reads the ticket's
  comments for such a line. If one is there and that work is not closed
  out, it does not dispatch, and asks the manager that wrote it.

**Files**

- **Each file has one owning lane.** The general lane owns every file
  that no row names. A test goes with the code it tests.
- A ticket that needs two lanes is split, one ticket per lane. The part
  that makes the other true goes first.
- **One line of another lane's document:** when a PR makes such a line
  untrue, the same PR changes it, if the ticket names the line.
- Across lanes, two open PRs never change the same file: the second
  manager waits. For a generated file or a version line, the second PR to
  merge takes the main branch in instead.
- **In no lane:** rules, role files, state files and decision records.
  A ticket on one of these carries the general label. One exception: a
  decision record that a ticket's brief names.

**Shared steps** belong to one manager, the general one unless the lane
table names another: pulls of a main checkout, branch sweeps, the order
of migrations. After a merge that needs a pull, a lane's manager sends
that one a line. Each manager closes out only the builders it dispatched.

**The owner's queue** has the one writer that `references/parking.md`
names, the general manager here, unless the project's rules file names
more writers. A manager of another lane sends it a ready entry, with its
own session id on the `Session:` line.

**The code review.** Each manager starts its own reviewer for its lane's
PRs, by `references/code-review.md`. A new lane brings no new reviewer.

**Who is speaking.** A comment, a PR body or a message by a manager
starts with its lane, for example "App manager:".

## Merging while two or more managers run

That is as long as the lane table has a row beside the general one.

**Where tests run on each push to the main branch:** no manager merges
until the tests on its newest commit have finished green. Only the fix or the
revert of a red main branch goes before that. This is the one case in
which the read of the main branch is a wait (`references/merge.md`,
merge point 3).

**Where no test runs on a push to the main branch** (a run at night does
not count), there is nothing to wait for. Before a merge the manager reads what reached the main branch since the
commit its re-proof ran against:

- if any of it is a file the PR changes, or one the PR's tests read, the
  main branch is merged into the PR's branch and the proof is run again
  at the new head. Where the owner's word is needed, it is asked again
  at that head;
- if none is, the Green holds.

This leaves the merged tree untested when no file meets, so such a
project keeps an open ticket for CI. The read ends when CI runs on each
push to its main branch. Each project owns its own checks: nothing is shared between
projects until two of them need the identical check.

## Folding a lane back

At each closeout a manager checks its lane. When nothing in it is ready
and nothing is running or parked, it tells the planner. The planner asks
the owner by button at the next check-in: end the lane, or keep it. A
build lane is asked about when its parent ticket closes.

**A lane may outlive its manager.** Where the lane table says that a
lane's manager runs per wave, only the session ends: the row, the label
and the state branch stay, and the next wave needs no new opening.

On the owner's yes to end the lane, so that no **orphaned resource** (a label, branch,
worktree or session that nobody holds) is left:

1. The manager pushes its state a last time. It has no builder alive or
   parked, no open PR and no open queue entry.
2. The planner moves the lane's open tickets to the general label.
3. The planner sends the general manager the state file's open items,
   and the general manager puts them in its own state file.
4. The lane's state PR merges, on the owner's word as for any state PR.
5. The lane's state branch and its worktree go only when the owner names
   them; the general manager then removes them.
6. The planner takes the row out of the lane table in its next text PR,
   and archives the session on the owner's yes.

## What the owner sees

The planner keeps **one board** in its state file: per lane, what is in
flight, what is next and what is held, with the reason. It brings the
board to each check-in. A lane with nothing moving is the sign to ask
whether it folds back.
