# The code review at re-proof

The manager starts a read-only reviewer on a PR before it posts the
re-proof. The reviewer finds. Where a finding is blocking, the builder
answers once, a fresh reviewer re-checks, and the manager decides.
**One kind of reviewer per PR:** the project's specialist auditor
where the PR is on that auditor's list in the project rules file, and
otherwise the `pr-code-reviewer` agent
(`templates/agents/pr-code-reviewer.md` in this plugin); never both. Where a PR is on more than one auditor's list, or
is wider than the list it is on, the project rules file says which
reviewer reads it, and that reviewer's packet names every ruleset that
applies. **One pass by default; two for heavy work** ("Two passes",
below). A second pass is a fresh run of the same kind of reviewer.
Each repo has its own ruleset skill, which the packet names.
The reviewer reads the diff itself; it runs no other review tool and
starts no agent. Why it is built this way: tools ADR-0015 (Revision 2
dropped the code-review fork; Revision 3 added the second pass, the
document review, the bypass and the review of role PRs).

## Which PRs

| PR | Review |
|---|---|
| A builder PR that touches a path the ruleset counts as code | Full, at the tier's effort. Rule and skill text inside it is checked too, against the rules the ruleset names for text. |
| A builder PR that changes gate text: a gate in `session-rules` "Merging on Green", or a path the project rules file keeps under the owner's merge word as a gate; the ruleset lists them | Full, as code. |
| A builder PR that changes only other rule or skill text | The document review, if the ruleset asks for one; otherwise none. |
| A planner's or a manager's own PR that changes rule text | One document review. The manager starts it before it asks the owner's merge question. |
| A state-back, a sync, a data PR the ruleset skips | None. |

## Effort

| Ticket tier | Full review | Document review |
|---|---|---|
| haiku | `low` | `low` |
| low | `low` | `low` |
| medium | `high` | `low` |
| high | `high` | `low` |

- The effort is how deep the reviewer reads. At `low` it applies every
  ruleset pattern to the diff and reads the code each hunk calls. At
  `high` it also traces each changed path's callers and inputs, and
  looks for the concrete input that breaks it.
- A document review (the light review, before Revision 3) checks the
  diff only against the rules the ruleset names for text, at `low`.
  A role's PR has no ticket tier; its document review runs at `low`.
- Every review runs on Opus: the reviewer agent's file pins
  `model: opus`, whatever model the manager runs.

## Two passes

Two passes run when either fact holds at re-proof:

- the ticket's tier is high;
- the PR is 600 lines or more, added plus deleted as `gh pr view
  --json additions,deletions` gives them.

Beyond those, two passes run when the ticket carries a `Review: two`
line that the planner set, or on the owner's word for the PR. A
project's rules file may name more classes of its own, never fewer.
The manager reads the two facts and can only add a pass. A document
review never gets two passes from the tier or the size; a `Review:`
line or the owner's word still can.

- **Cold.** Both passes get the same packet and start at once. The
  manager does not post pass one's findings, or tell the builder, until
  both have returned.
- **One list.** The manager merges both sets into one list, numbered
  once, and rules each finding by a check against the code, never by
  whether the other pass found it too. A finding the two passes state
  differently is ruled once. The round below runs once, over that list.
- **The bypass is the owner's only**, by button, for one named PR at its
  head. It drops the second pass; one review always stays. A planner
  or a manager may recommend it. The manager posts one line on the PR:
  bypassed, by the owner, and the reason.
- **First settings.** The high tier and the 600 lines are counted again
  after the first ten two-pass PRs, with their token cost (below).

## The packet

The manager writes one for each review, and the reviewer sees only the
packet, never the builder's reasoning.

- **PR:** the full PR URL, never a bare number, which can resolve to
  another repo's issue.
- **Head:** the PR's head commit sha.
- **Ticket:** the full issue URL.
- **Decision:** one sentence on the owner's decision the ticket serves,
  so the reviewer can tell a defect from a choice the owner made.
- **Tier**, and the **kind** (full or document) and **effort** it sets.
- **Files:** the files the PR changes.
- **Worktree:** the builder's worktree, which is at the PR's head during
  re-proof; for a role's own PR, a checkout at its head that the
  manager names.
- **Ruleset:** the repo's ruleset skill, by name, and its path in the
  repo (for example `skills/tools-code-review`). It is read from
  `origin/main`, never from the PR branch.
- **Round:** first, or re-check. A re-check also carries the first
  findings, the builder's answer to each and the new head.
- **Returns:** the findings, as below. Nothing else is posted or written.
- **Limits**, copied into every packet:
  - read with `gh pr view` and `gh pr diff` on the PR URL, never with
    `--comments`, so no pass reads another's findings; with
    `git -C <worktree>` for `show`, `log`, `grep`, `ls-tree` and `diff`;
    and with Read, Grep and Glob in the worktree;
  - the Skill tool loads only the ruleset skill the packet names, and
    no other skill; no other agent is started;
  - every Bash call begins with `gh` or `git -C <worktree>`; one that
    begins with `cd` is a stray;
  - no `git fetch`, no `cd` into any checkout, no script and no test;
  - no write of any kind: no file, ref, branch, comment, commit or push.

The reviewer's output closes with one line on its own calls: none
outside the limits, or each one that was. The manager checks every
review's output for that line, and for any fetch, `cd`, script or
write, and records each stray on the PR's ticket.

## A finding

Each finding has an id (`F1`, `F2`…), the file and line, the ruleset
pattern it falls under (or `general` for one outside the ruleset),
its class, and one sentence on the defect. That short form is fixed:
the manager posts the findings as the reviewer returned them and adds
only its ruling on each.

- **Blocking** names the concrete input or state that triggers it. A
  finding of a blocking class with no concrete trigger is advisory.
- **Advisory** is everything else the ruleset names. Advisories are
  posted once and never hold a merge. They get no answer round, no
  re-check and no planner ruling; the builder may fix one in passing.
- **Not a finding:** style, anything CI already gates, and design the
  ticket settled.
- **A product choice** (a finding that turns on what the owner wants,
  not on what the code does) is not ruled by the manager. It goes to
  the planner, who puts it to the owner as a choice.

The ruleset says which patterns are blocking in its repo.

## The round, once

1. **The review.** The reviewer returns its findings to the manager. On
   a two-pass PR the manager waits for both and merges them into one
   list ("Two passes", above). The manager posts the list on the PR as
   one comment, and tells the builder, or on a role's own PR its
   author.
   No blocking finding: the manager says so on the PR, and the round is
   over. Steps 2 to 4 are for blocking findings only.
2. **The builder's answer**, once, as one comment on the PR, one line per
   blocking finding: `F1 fixed at <sha>`, or `F1 disputed: <reason>`.
   It pushes its fixes, then messages the manager.
3. **The re-check.** A fresh reviewer, never the first one, gets the
   packet, the blocking findings, the answers and the new head. For
   each one it returns `accepted` (the fix holds, or the dispute does)
   or `still open`, with one sentence. It re-checks those findings only.
4. **The manager's ruling** on each blocking finding still open: upheld
   or closed. On a design question it asks the planner to weigh in
   first. If they disagree, it goes to the owner as a Decision.

There is no second round. A blocking finding upheld after the round
sends the PR back, as a PR that is not green does.

**A role's own PR.** The role that wrote the PR answers in step 2, and
the other role rules in step 4: the planner on a manager's PR, the
manager on a planner's. Where they disagree, the owner breaks the tie,
as a Decision.

## How the manager records it

One comment on the PR, before the re-proof, with one row per blocking
finding:

| Finding | Class | Builder | Re-check | Ruling | Why |
|---|---|---|---|---|---|

- The ruling is `upheld` or `closed`. A planner weigh-in or an owner
  Decision is linked in its row.
- Advisories stand in the review comment of step 1 and are not listed
  again. A merge with advisories open is allowed.
- An advisory the manager judges worth later work goes in one ticket
  per PR, `Tier: unset`. The others need no ticket.

**The Green item:** no blocking finding the manager upheld is still
open.

## Updating a ruleset

When a fix PR lands for a bug a review missed, the manager drafts a
ruleset line from it and the planner reads it. When a manager makes the
same ruling a second time, the planner proposes a ruleset line for it.
A low-tier builder lands the read lines in batches, and the manager
merges. A repo's project rules file may add its own promotion rule.

## The cost count

The tools repo's `tools/usage.py` does not count subagent runs, so the
manager writes
down each reviewer run's tokens from the run's own report, on the PR's
review comment. After the first ten two-pass PRs, and separately after
the first ten role PRs reviewed, the planner posts the counts on tools
#376 and asks the owner again: the high tier, the 600 lines and the
Opus pin are first settings. A review lead session, one that only
builds packets, starts reviewers and rules, is weighed again only on
evidence: review traffic driving a manager's compacts in the ledger, or
two managers of one project ruling differently.
