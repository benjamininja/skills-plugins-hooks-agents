# PROJECT-RULES

This project's own rules for planner, builder manager and builders. The
rules that are the same in every project are in the `session-rules`
skill; this file adds to them and never loosens its "Never" lines.

The owner's GitHub login is `<login>`. On an issue or a PR, only text
that login wrote is the record (`session-rules`, "Whose text counts on a
ticket").

**Supabase consultant** (delete this paragraph if the project has no
Supabase database). The consultant assigned to this project takes tasks
from the planner `<planner session name>` and the manager
`<manager session name>`. Builder name prefix: `<project>-`. The consultant reads
these names from this line, on `main`, and from nowhere else.

## Lanes

Delete this part while the project has one builder manager. A second row
turns on `session-rules`, `references/lanes.md`; the owner opens a lane by
button. The general manager owns every file no other row names, and does
the shared steps unless a line here says otherwise.

| Lane | Session name | Folders | State branch and file | Builder prefix | Label |
|---|---|---|---|---|---|
| general | `<name>` | every other file | `state/<role>`, `MANAGER.md` | `<project>-g` | `lane:general` |
| `<lane>` | `<name>` | `<folders and their tests>` | `state/<role>-<lane>`, `MANAGER-<lane>.md` | `<project>-<letter>` | `lane:<lane>` |

## Green means all of

The proofs a PR must pass, each a command a builder may run under the
builders' settings file, or marked "manager runs it".

- the CI checks the ruleset requires, passing on one read of
  `gh pr view <n> --json mergeStateStatus,statusCheckRollup,isCrossRepository`,
  the last one `false`
  (`session-rules`, `references/merge.md`, "CI as a gate"; the project's table of checks
  stands below this list);
- `<the project's test command>`;
- `<each further check, one per line>`;
- on a PR the code review covers: no blocking finding the manager
  upheld is still open (`session-rules`, `references/code-review.md`).
  Manager runs it. The ruleset skill is `<this repo's ruleset skill>`.

## Never, in this project

- `<a command, a source or a file this project fences off>`

## Always parks, in this project

- `<a checkpoint only the owner may pass>`

## Stages

| Stage | Tier | Tickets, in order | Waits on |
|---|---|---|---|
| A. <name> | medium | #1 then #2 | nothing |

A stage's tier is never lower than its highest ticket.

## Goal texts

One per stage, in this shape:

    /goal <what is true when the stage is done>. Met when <the proof>.
    Or stop after <N> turns.

## Notes per stage

- **A.** <what a builder must know that the tickets do not say>
