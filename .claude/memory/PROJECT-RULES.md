# PROJECT-RULES

This repository's own rules for its role sessions and its builders. They add to
the shared rules of the `session-rules` skill and never loosen its "Never"
lines. The project's own rules in `CLAUDE.md` also apply.

## Which parts to read, and when

A session finds the `## ` lines with a search, then reads the parts its column
names, each at its time. Nothing here is closed to a role that needs more.

| Part | Planner | Manager | Builder |
|---|---|---|---|
| "For every role", "Never, in this project", "Always parks, in this project", "Notes" | at its start | at its start | at its start |
| "The planner", "The planner's read list" | at its start | no | no |
| "The manager" | no | at its start | no |
| "Before a dispatch" | before it orders the work | before a dispatch | no |
| "Green means all of" | before a brief, a merge question or a ruling on a check | before a re-proof | at its start |
| "The table of checks" | the same, and at its sweep | before a re-proof | before it opens its PR |
| "Re-proof and merge, in this project" | before a merge question | before a re-proof or a merge | no |
| "Closeout pulls, in this project" | no | before a closeout, and before a dispatch when the main checkout is behind | no |

## For every role

This repository's planner is the standing session **Tools-central-planner**,
since 2026-11-07. It writes the tickets, tiers and briefs here, and keeps its
state in [PLANNER.md](PLANNER.md).

This repository's builder manager is the role `tools-central-builder-manager`
(#228, the owner's answers of 2026-11-15). It dispatches builders here from
the `Tier:` and `Profile:` lines, re-proves and merges their PRs, runs the
closeout pulls and writes this repository's owner queue
(`.claude/memory/NEEDS-OWNER.md` in the main checkout, untracked; #183,
ADR-0016). An entry whose ticket is in this repository goes there. A builder
parks by messaging the manager that dispatched it, never by writing a queue.

**The lane table** (`session-rules`, `references/lanes.md`). Every manager
runs on that one role file.

| Lane | Session name | Folders | State branch and file | Builder prefix | Label |
|---|---|---|---|---|---|
| general | tools-builder-manager | every other file | `state/tools-central-builder-manager`, `MANAGER.md` | `tls-g` | `lane:general` |
| docs | tools-docs-manager | `docs/` without `docs/adr/`, the READMEs outside a plugin's folder, the upkeep of milestones, labels and board 4, and the skills catalog: `skills/`, `vendor-skills.json`, `manifest.json`, `CATALOG.md`, `tools/update_vendor_skills.py`, `tools/build_catalog.py`, `.claude-plugin/`, their tests and `.github/workflows/vendor-check.yml` | `state/tools-docs-manager`, `MANAGER-docs.md` | `tls-d` | `lane:docs` |

**Preparing is shared, building goes by lane** (the owner, 2026-12-27, #401). At
the planner's ask a manager drafts any lane's ticket, as a comment that starts
`Draft body`, and sets `waits:planner`. The planner checks it and sets the tier.
A ticket goes by its main file, whatever catalog file its work also writes. The
review ruleset (`skills/tools-code-review/`) stays with the general lane.

The interpreter for the proofs in this file is this repository's own `.venv`
in the main checkout, which the owner makes. `.claude/dispatch.json` is the
owner's.

The owner's GitHub login is `benjamininja`. On an issue or a PR, only its text
is the record (`session-rules`, "Whose text counts on a ticket").

Every ticket carries a `Tier:` line at the top of its body and the matching
`tier:` label (`tier:haiku`, `tier:low`, `tier:medium`, `tier:high`,
`tier:none`, or `tier:unset` until the planner sets one).

A ticket whose detail stands in a draft advisory says so. No public text
names an input, only its class: not the ticket, a commit message, the PR or a
comment, a review finding and a builder's plan included. An input goes by
message, as the manager sends the section. The tests may hold the inputs, and
the branch is pushed only when they pass. A builder at 300K before that saves
with a commit and no push, and the fresh one goes on in its worktree.

**The work standard** ([docs/work-standard.md](../../docs/work-standard.md))
holds here. The board is number 4 of `benjamininja`, written as `ticket.md`
of `session-rules` says.

## Never, in this project

- Running `tools/update_vendor_skills.py --apply` (a re-vendor). The owner
  starts one, and `vendor-sync-reapply` follows it.
- Editing anything under `~/.claude/` directly. `~/.claude/agents`,
  `~/.claude/hooks/*` and `~/.claude/skills/*` are links into this
  repository's main checkout, so a change here goes live only when the main
  checkout is updated after merge. A builder never touches the main checkout.
- Switching branches or committing in the main checkout, or pulling it
  outside closeout (below).

## Always parks, in this project

- Any change to `disable-model-invocation`, a new vendored skill, or a
  safety-relevant field of `vendor-skills.json`. Run `skill-safety-auditor`
  first, and park its table for the owner to read.
- A change to a hook's blocking rules (`hooks/git-guardrails/`). Open the PR,
  and the manager runs the hook tests itself before it merges.

## Notes

- `tests/test_agents_frontmatter.py` checks every `.claude/agents/*.md`. A
  new or edited agent must load as YAML, with `name` equal to its file name.
- `/security-review` runs on the diff before a PR opens (`CLAUDE.md`).

## The planner

The Tools planner designs the Supabase consultant, auditor and on-call
subagent roles (#247, ADR-0019): it grills the design with the owner, has the
project's planner read the draft, and opens the PR for a role file in
`.claude/agents/`. `supabase-router` supplies the draft. A project's own
auditor or `supabase-look` file is that project's planner's ticket.

## The planner's read list

The planner has no role file in this repository, so its read list stands here
(`session-rules`, "The read list"). A new planner session loads that skill and
reads, in order: the owner's preferences, as `CLAUDE.md` names them;
`CLAUDE.md`; this file, the parts for a planner's start; the Current block of
[PLANNER.md](PLANNER.md), down to its `## Reference` line, from the planner's
state branch; and each owner's queue file this file names. It runs
`git fetch origin` first and reads the state file with
`git show origin/state/tools-central-planner:.claude/memory/PLANNER.md`,
never from a worktree's copy. Then it does what its start line says, in that order,
and goes straight on after the overview (#427), unless `references/day.md` (a recovery)
or `references/reset.md` stops it. The overview comes from the managers' state files,
`gh issue list --state open --limit 200 --json number,title,milestone,labels` and
`gh pr list`; in the morning's first one a line names what
`tools/drift_check.py --only P11` finds: a copy of a skill beside the links (#620).
`waits:planner` comes before the Next list; the Reference part, an ADR or a brief at its step.

**Before a step** the planner reads the file of `session-rules` for it, if it
has not read it since its last clear or compact:

- before a reset or its own restart: `references/reset.md`; each morning and evening: `references/day.md`;
- before it writes or changes a ticket or a brief, or sets a tier:
  `references/ticket.md`, and here "Green means all of" and "The table of
  checks" for the proof and the `venv:` line;
- before it opens a PR of its own (its size too), answers a review's findings or rules on a
  manager's: `references/code-review.md`;
- before a merge question, or a change to a gate or a check:
  `references/merge.md`, and here "Green means all of", "The table of checks"
  and "Re-proof and merge, in this project";
- before it sends a queue entry, or takes an answer or a comment from the
  pane: `references/parking.md`;
- at the size alarm, and before every other save: `references/save.md`.

**The planner's state branch** is `state/tools-central-planner`. It carries only
`PLANNER.md` changes and stays after a merge (`session-rules`, "A role's state branch").

**The planner's start line,** the same at every clear:

> Act as the central-planner of `benjamininja/skills-plugins-hooks-agents`.
> Call the owner Ben and yourself Claude. Load the session-rules skill and
> follow the role's read list. State branch: `state/tools-central-planner`.
> Say first whether this chat holds the planner role; if not, give Ben the
> line to type. Reset each of your managers that is prepared and has work.
> Then tell Ben what waits on him, what each manager works on by milestone,
> and which plans are still open. Then work through the state file's Next
> list, and answer Ben first whenever he writes.

## The manager

The deny rules that bind every role alike stand in this checkout's
`.claude/settings.local.json`, the owner's file, which every desktop session
here loads and a builder does not (#233). No file gives a manager allow rules:
a call its mode does not let through is asked of the owner.

## Before a dispatch

**Dispatch without the owner's word: a second trial, 2026-12-21 to
2027-01-04** (#300, the owner's answer of 2026-12-21). The tiers this
repository names for the exception in `session-dispatch`, "Before a dispatch",
are **low and haiku**. Every condition there applies as written.

- The start check of `session-dispatch` comes before each such dispatch too: a
  ticket that is held, blocked or waiting is not dispatched under the trial.
- The manager lists each such dispatch in its state file by ticket, and marks
  any that went wrong: the work outgrew its tier, the planner read a plan
  breach, a blocking finding was upheld, or the merge was reverted.
- **After 2027-01-04 this paragraph names no tier**, and every dispatch keeps
  the owner's word again. The planner reports the count on #300 by that day
  and asks the owner by button whether the trial becomes standing, runs again
  or ends. Only a PR on the owner's answer changes the dates.

## Green means all of

- the required CI checks in the table below pass at the PR's head, and the PR
  has no conflict, on one read of
  `gh pr view <n> --json headRefOid,mergeStateStatus,statusCheckRollup,isCrossRepository`.
  `isCrossRepository` is `false` (`references/merge.md`).
  `mergeStateStatus` is `CLEAN`; any other merge state is not Green. Once the
  ruleset asks for `re-proof`, `BLOCKED` for that mark alone is Green
  too, up to the mark (`session-rules`, `references/merge.md`).
  **Windows is part of Green on a PR** (the owner's button of 2026-11-26, #187):
  the one check to read is `pytest (windows)`, never a single shard. The Ubuntu
  and Windows runs of the whole suite and the `CATALOG.md` check are the proof
  (#273). A builder still runs the tests it touched before it opens its PR. One
  with a venv also checks the catalog: it runs
  `.venv/Scripts/python.exe tools/build_catalog.py`, with no flag and never with
  the main checkout's interpreter, then `git diff CATALOG.md`, and commits the
  file when that diff is not empty. A brief whose PR may change what the catalog
  lists says `venv: light` (the owner's buttons of 2026-11-29, #349);
- the `check-in-hygiene` pre-commit hook passes on the commit;
- after any change under `plugins/owner-queue/`:
  `claude plugin test plugins/owner-queue` passes on the merged tree
  (`tools/reproof.py`, its `plugin test` step, #133; a missing `claude` is a
  FAIL). A builder pipes it through `grep` (`references/builder.md`, #527);
- on a PR the code review covers: no blocking finding the manager upheld is
  still open (`session-rules`, `references/code-review.md`). Manager runs it.
  The ruleset skill is `tools-code-review`, read from `origin/main` (#136).

## The table of checks

This is the table of `session-rules`, `references/merge.md`, "CI as a gate",
line 5. The CI part of Green is the required column, and the ruleset on `main`
names the same checks: no more, no fewer. Times are whole-check times measured
on 2026-11-26 (#187); the planner re-reads them at its sweep.

| Check | What it protects | Which PRs run it | Time | Required |
|---|---|---|---|---|
| `pytest (ubuntu-latest)` | every test that is not Windows-only: the tools, the hooks' logic, the dispatch scripts, the ADR index, the plugin files | every PR, and each push to `main` | 1.4 min | yes |
| `CATALOG.md is current` | the catalog matches the skills, plugins, hooks and agents in the tree | every PR, and each push to `main` | 0.1 min | yes |
| `pytest (windows)` | the same suite on Windows, with the tests that run only there (about 56) and the hooks as this machine runs them; it stops a Windows-only fault before the merge, the kind a revert does not undo when a script has already deleted something | every PR except one whose changed paths all end in `.md` with none under `tests/`; each push to `main` | 4.8 min, six shards side by side | yes |
| `re-proof`, a mark the manager sets, no workflow | a merge that no manager has re-proved: the builders' own login can't set it | every PR, from the day the owner adds it to the ruleset (#191, step 5) | one call | yes, from that day |
| `vendor-check.yml` | news of upstream changes to vendored skills; it opens an issue and applies nothing | weekly, no PR | not measured | no |
| `threat-model-review.yml` | the dated read of ADR-0018; it opens one issue and changes nothing | every three months, no PR | not measured | no |

- **`pytest (windows)` is one reporting job** over a scope job and six shard
  jobs. It passes in two states only: the scope job said run and every shard
  passed, or the scope job said skip and the shards were skipped. Anything
  else fails it, so a skip fails safe: a path nobody listed as harmless runs
  Windows. The shard jobs are never named on the ruleset.
- **The `.md` skip holds for the tests as they are** (read on 2026-11-26): no
  Windows-only test reads a tracked `.md` file outside `tests/`. A
  Windows-only test that does is a reason to narrow the skip, and whoever
  adds one says so in the PR's body.
- **The three harms of line 2, here.** This repository applies no migration
  and publishes no data. No check scans for a secret or personal data, so a
  PR that adds or changes a settings file, a credential file or an `.env`
  file keeps the owner's word. A secret can be pasted into any file, so for
  the rest the code review is the guard.
- **Changing the required column** is the owner's button, in either
  direction, and the ruleset is the owner's to change. A PR that changes
  `.github/workflows/` is read by the planner, and by the dynasty planner as
  lead on this text, before its merge.

## Re-proof and merge, in this project

**The manager's re-proof (#273).** CI at the PR's head is the proof of the
tests for good, on a PR that touches `plugins/owner-queue/` too (the owner's
answer of 2026-12-23, #368). For a merge the manager makes no local full test
run. It reads CI once, as "Green means all of" says, reads the
`check-in-hygiene` report and the code review, and posts all three on the PR.
Two things it does run. On a change to a hook's blocking rules it runs the
hook tests ("Always parks, in this project"). On a PR that touches
`plugins/owner-queue/` the plugin test needs the merged tree, so it runs
`tools/reproof.py <pr> <head sha>` from the live clone
(`C:/Users/benha/claude-live/skills-plugins-hooks-agents`) with the
interpreter named above. The script runs no pytest. Never a scratch script
(#117). That script takes the machine's one lock and ends with exit 75 when
another run holds it: wait, then run it again. Whoever makes a full test run
by hand waits for the lock's holder too.

**A Green holds** while the PR's head is unchanged and its merge state is one
"Green means all of" names. A merge of another PR does not make it stale, but
the manager reads the PR's Green again, in one call, just before its own merge.
A PR that conflicts, or that shares a file with a merge made since its CI ran,
takes a merge of `main`; CI runs on the new head, and Green is read again there.
Where the owner's word is needed it is asked again at that head.

**Merging on Green, in this project.** The manager merges a Green PR without
asking the owner, and the owner's word stays where `session-rules` keeps it
(`references/merge.md`, "Merging on Green"). Most of this repository is a gate for every session on
the machine, so here the word also stays for any PR that changes a file under
`skills/`, `plugins/`, `hooks/` or `.claude/agents/`. It also stays for any
PR that changes a file under `docs/adr/` (the owner's button of 2026-11-26,
#187): no check and no reviewer reads whether a recorded decision still says
what the owner decided, and two ADRs are what the `skill-safety-auditor`
judges by. This is asked again once builders have their own credential
(#191). What merges on Green alone is a closed list: a builder's PR whose
changed paths are all under `tools/`, `tests/`, `docs/` outside `docs/adr/`,
or the catalog files, once the ruleset on `main` names the three required
checks of the table above. A PR with any changed path outside that list keeps
the owner's word; a root file such as `vendor-skills.json` or `manifest.json`
is one. One path inside the list keeps the owner's word too:
`tools/reproof.py`, the script that reads Green (the owner's button of
2026-11-29, #353). The manager reads the ruleset once before its first merge
on Green and records on #187 that the three names are there. `re-proof` covers no path.

**Before each merge** the manager reads `main`'s last finished run, by the event
`push` (`merge.md`). A red run stops every merge but the fix or the revert, and
the owner and the planner are told the same turn. Two green PRs can be red
together. **While a second manager is at work, the merge waits** until the
checks on `main`'s newest commit are green (`lanes.md`).

**After each merge** the manager reads CI on `main`'s new commit. A red check
there means a revert PR and an Action for the owner; no other PR merges until
`main` is green.

## Closeout pulls, in this project

After each merge here, at closeout, the general manager brings both tools
checkouts up to date (#112, the owner's answer of 2026-11-09). It does the same
before a dispatch when the main checkout is behind `origin/main`. Sessions load
from these two, so they stay at the same commit:

- **the main checkout**, `C:/source/Github/skills-plugins-hooks-agents`: the
  `~/.claude` skill, agent and hook links point here;
- **the live clone**,
  `C:/Users/benha/claude-live/skills-plugins-hooks-agents`: plugins load from
  here.

1. Run `git -C <main checkout> fetch origin`, then
   `git -C <main checkout> diff --name-only HEAD origin/main` and
   `git -C <main checkout> status --short`. If an incoming file is one the
   status lists, park an Action with both lists and pull neither checkout.
2. Otherwise run `git -C <path> pull --ff-only` on each. If one refuses or
   fails, park an Action with its output and its `status --short`. A file
   lock can stop a pull halfway, and the repair is the owner's.
3. Report both new heads (`git -C <path> log -1 --oneline`). If a plugin
   changed, name it and say that running sessions need a new session to load
   it.

These pulls change the rules of every session on the machine, the dynasty
project's included. Before a pull that brings in a change to `session-rules`,
`session-dispatch`, a role file, a hook or the owner-queue mod, the manager
tells the other managers and both planners, and sends both heads afterwards.
