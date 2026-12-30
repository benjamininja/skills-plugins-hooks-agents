# A code review at re-proof

- Status: accepted; revised 2026-11-11 (Revision 1 below records the
  first live run), 2026-11-12 (Revision 2 drops the code-review fork)
  and 2026-12-21 (Revision 3 adds a second, cold pass for heavy work, a
  document review, a bypass and a review of role PRs) and 2026-12-27
  (Revision 4 keeps the first settings and widens the re-check); the
  earlier text is kept as history
- Date: 2026-11-09
- Scope: `plugins/session-dispatch-managers-build-review/` (`session-rules`
  `references/code-review.md`, the close out in `closeout.md`, the
  `pr-code-reviewer` agent template, the `PROJECT-RULES.md` template);
  each repo's ruleset skill (`tools-code-review` here)
- Ticket: tools #113

## Context

No session ran a correctness review on every PR. Builders run
`security-review`, which covers security only. The manager re-proves
Green and checks scope. The domain auditors run only on their own areas.
The planner reads a PR against its ticket's design only when the manager
asks. In the month to 2026-11-09, dynasty `main` took 219 merges, 22 of
them fixes, and many of those fixed logic bugs that had passed the tests
and the re-proof: wrong step order, the wrong latest row, ids compared
before they were resolved, null keys matching null keys, readers that
depended on row order.

## The owner's answers, as tools #113 quotes them

The dynasty planner grilled the owner on 2026-11-09. The ticket quotes
these answers word for word; Q6 and Q8 to Q11 are not quoted there.

- Q1, who runs the review: "Manager at re-proof".
- Q2, which review: "code-review (Recommended)".
- Q3, how hard it looks: "Scaled by tier (Recommended)".
- Q4, which PRs: "Code PRs only (Recommended)": every builder PR that
  changes code, TMDL and DAX included. Docs-only state-backs and the
  pipeline's data PRs are skipped.
- Mid-grill: "i think it could be a ruleset put out by builder manager
  that it reviews with you, and me as well if necessary."
- Q5, the ruleset: "i was thinking like how we have builder packet we
  would have reviewer packet. the review subagent could rule with the
  builder subagent and builder manager can adjudicate with weigh-in from
  planner. we'd probably want to consider a skill to capture and update
  for this, mrp-dff-code-review that we know to use and build the ruleset
  into that you describe in recc. think critically on this and let me
  know what you think."
- Q7, which repos: "Both, own rulesets (Recommended)".
- Q12, the reviewer's form: "Manager's subagent (Recommended)",
  read-only and started at re-proof, like `cap-ledger-auditor` and
  `supabase-auditor`.
- Q13, how long the exchange runs: "One round (Recommended)".
- Q14, the skill layout: "recommended + tools-code-review". The shared
  process goes in session-rules; the per-repo ruleset skills are
  `mrp-dff-code-review` (dynasty) and `tools-code-review` (here).
- Q15, who updates a ruleset: "Manager drafts, builder lands
  (Recommended)".

Later, on Q4 for this repo, the owner answered "Yes, light review"
(issuecomment-6730815633): a builder PR that changes only rule or skill
text gets a light review at `low`, against the ruleset's text rules only.

## Decision

- **The manager starts a read-only reviewer at re-proof**, the
  `pr-code-reviewer` agent, with a packet: the full PR URL, the head sha,
  the ticket, the tier and the effort it sets, the files, the builder's
  worktree, the ruleset skill, the round and the limits.
- **The reviewer runs `code-review` at the tier's effort** and applies
  the repo's ruleset skill. Haiku and low tickets run at `low`; medium and
  high at `high`. A light review runs at `low` without code-review.
- **One round.** The builder answers each finding once (fixed at a
  commit, or disputed with a reason). A fresh reviewer re-checks each
  one. The manager decides each finding still open, with the planner's
  weigh-in on a design question; only a disagreement between them goes
  to the owner, as a Decision.
- **Green gains one item:** no blocking finding the manager upheld is
  still open. A blocking finding names its concrete trigger; advisories
  are posted and never hold a merge.
- **The reviewer returns its findings to the manager, which posts
  them.** It writes nothing at all.
- **One reviewer agent for both repos.** `~/.claude/agents` links to this
  repo's `.claude/agents/`, so the agent is available in every project;
  the packet names the repo's ruleset. Dynasty then needs only its
  ruleset skill and its Green item.
- **The process is shared, the rules are per repo.** The process is in
  `session-rules` and its `references/code-review.md`; each repo's
  patterns are in its own ruleset skill.

## Step 0: code-review inside a subagent

The manager ran code-review in a subagent of its own session on closed
PR #109 at three efforts (issuecomment-6730548975):

| Effort | Ran | Recipe it got | Own subagents | Findings |
|---|---|---|---|---|
| low | yes, with the full PR URL | low | none | 1 |
| medium | yes, twice | **high** | none | 10, then 8 |
| high | yes | high | none | 10 |

- It runs as a forked general-purpose agent, so the reviewer's `tools:`
  line may not limit it. The packet's limits bind it through its
  instructions, and the manager checks the first live run.
- The fork starts in the session's primary folder, not the caller's. A
  bare PR number resolved to another repo's issue, so the target is
  always the full PR URL.
- Two medium forks ran `git fetch` in this repo's main checkout and made
  a local branch there. So the reviewer reads only from `gh` and the
  builder's worktree, runs no fetch and no `cd`, and writes nothing.
- Medium got the high recipe both times, so medium is not used until a
  run shows it applies, and the level is always passed first.

## Alternatives rejected

- **The reviewer posts its own PR comment**, as the ticket first had it.
  A reviewer that can write a comment is not read-only; the manager
  posting keeps the line clean.
- **A reviewer agent copy per repo.** The copies would drift; the agent
  link already reaches every project.
- **An exchange of more than one round.** The owner chose one round
  (Q13); the manager decides whatever is left after it.
- **`medium` effort for medium tickets.** Step 0 showed it ran the high
  recipe; the table uses `high` until a run shows otherwise.
- **The ruleset applied by the reviewer alone, with no code-review.**
  Kept only as the fallback, for a fork that strays from the limits.

## Consequences

- Every reviewed PR's thread carries the findings, the builder's
  answers, the re-check and the manager's ruling.
- A review adds a builder turn and two reviewer runs to each reviewed
  PR's re-proof.
- The live agent file in `.claude/agents/` and this repo's Green item in
  `PROJECT-RULES.md` land in a planner PR, since builders may not write
  under `.claude/`.
- Not yet proven: a live run of the reviewer under the manager's
  settings, and whether code-review keeps to the packet's limits. The
  manager checks the first live run.

## Revision 1 (2026-11-11)

The first live run is done, so the check the Step 0 notes and the
Consequences leave pending has been made. Tickets: tools #136, #144.

- **The first live run**, on PR #121 (the manager's record is PR #121
  issuecomment-6809442189; notes on #113 issuecomment-6809450573): the
  code-review fork ran a `cd` against the limits. The reviewer's
  fallback held: it dropped the fork's output and applied the ruleset
  itself at the same effort.
- **The check is now standing** (#136, PR #143). The manager checks every
  review's output for the fallback note, and for any fetch, `cd` or
  write, and records each stray on the PR's ticket. The ruleset is read
  from `origin/main`, never from the PR branch, since a branch cut before
  the ruleset existed does not hold it.
- **Three limits added** by #136's amendment 1, from the next two live
  runs (the #121 re-check and #138's first round):
  - `diff` joins the read-only `git -C <worktree>` verbs: `show`, `log`,
    `grep`, `ls-tree` and `diff`;
  - the Skill tool loads only the ruleset skill the packet names and
    code-review, and no other skill;
  - code-review is run with the effort and the PR URL only, never
    `--comment`, `--fix` or `--post`.

The limits as they now stand are in `session-rules`
`references/code-review.md`. Dropping the code-review fork altogether
stays open for the planner if strays recur.

## Revision 2 (2026-11-12): the code-review fork is dropped

Strays recurred: three on one day, one of them running code. Ticket:
tools #164.

- **#157's and #163's reviews:** the fork said `--fix` was passed,
  though the packet passed only the effort and the PR URL. The likely
  cause was the limits naming the flags. Separately, on #163 the
  reviewer itself began a Bash call with a `cd`.
- **#159's review (#135):** the fork ran the PR's hook against a scratch
  repo. The limits forbid any script. The reviewer dropped the output
  and found F1 to F9 with the ruleset alone, at high.

A limit's wording can't stop a general-purpose fork from running code,
and the reviewer's `tools:` line can't hold it.

Ben's ruling, in the Tools planner's chat, by button: "Drop the fork
(Recommended)", then "Go as planned (Recommended)" for this revision.

- **The reviewer runs no code-review and starts no agent.** It applies
  the ruleset to the diff itself at the packet's effort. At `low` it
  reads the code each hunk calls. At `high` it also traces callers and
  inputs and looks for the breaking input. A defect outside the ruleset
  is reported as `general`.
- **The fallback becomes the method.** The alternative this ADR first
  rejected, "the ruleset applied by the reviewer alone", is now the
  decision. Q2's "code-review" is withdrawn.
- **The stray check stays.** The reviewer's output closes with a line on
  its own calls, and the manager records any fetch, `cd`, script or
  write on the PR's ticket.
- **Cost:** code-review's general bug recipe is gone. The `high` read
  and the `general` class carry its part. If reviews start missing bugs
  that land as fixes, the "Updating a ruleset" loop is the place to add
  them.

## Revision 3 (2026-12-21): two passes for heavy work, a document review, a bypass

Ticket: tools #376, handed over by the Dugout Standard planner on Ben's
button there. Ben asked for a second review pass for heavy code work,
read cold, to corroborate, challenge or add to the first; beside it a
one-pass review for documents and a bypass. He decided its eight open
points by button in the Tools planner's chat, each recorded on #376.

**The evidence** (issues/376 issuecomment-7260150572 and
issuecomment-7260737545): 113 builder PRs over the same two weeks in
two repositories, 30 of them with a blocking finding at the first
review, 56 blocking findings in all. A high tier or 600 lines or more
reached 31 PRs (27 percent) and 22 of the 30. No row measures what a
second cold pass adds; one trial in the private repository found four
of its eight findings only on the cold pass. 27 planner and manager
PRs here changed gate text with no review at all.

**Ben's answers:**

- **Point 3, who calls two passes** (issuecomment-7260748356): two
  passes by default when the ticket's tier is high or the PR is 600
  lines or more at re-proof, added plus deleted as GitHub counts them;
  beyond that by a `Review:` line the planner sets on the ticket, or by
  Ben's word. The manager reads the two facts and can only add a pass.
  A project's rules file may name more classes, never fewer.
- **Point 4, the bypass** (issuecomment-7260765570): Ben only, by
  button, for one named PR at its head. It drops the second pass only;
  one review always stays. The manager posts one line on the PR. A
  planner or a manager may recommend it.
- **Point 7, documents and role PRs** (issuecomment-7915792512): a
  builder PR that changes gate text counts as code. A builder PR of
  other text only gets the one-pass document review, which is the light
  review of Q4 under a new name; the floor never gives it two passes,
  a `Review:` line or Ben's word still can. A planner's or a manager's
  own PR that changes rule text (never a state file) gets one light
  review, started by the manager before it asks Ben's merge question.
- **Point 2, what makes pass two cold** (issuecomment-7915964317): both
  passes get the same packet, which also names the owner's decision the
  ticket serves, and one more limit: `gh pr view` without `--comments`.
  Both start at once; the manager holds pass one's findings until both
  return.
- **How review is organised** (issuecomment-7916129520): each pass stays
  a fresh reviewer subagent, started by the PR's manager. The reviewer
  returns a short fixed finding form, which the manager posts as it is
  with only its ruling added. On a role's own PR the other role rules
  the findings: the planner on a manager's PR, the manager on a
  planner's; Ben breaks a tie. A finding that is a product choice goes
  to the planner as a choice for Ben. A review lead session is
  reconsidered only on evidence: the ledger showing review traffic
  drives a manager's compacts, or two managers of one project ruling
  differently.
- **Point 6, the model** (issuecomment-7916167652): `model: opus` in the
  reviewer agent's file, for every review and both passes.
- **Point 1, who reconciles** (issuecomment-7917123089): the manager
  merges both lists into one and rules each finding by a check against
  the code, never by overlap between the passes.
- **Point 5, the round** (issuecomment-7917140731): one round over the
  merged list. The builder answers each blocking finding once, one
  fresh reviewer re-checks, the manager decides each one still open.
- **The plan gate** (issuecomment-7917534973): a PR on a specialist
  auditor's list that is in the two-pass class gets a second fresh run
  of the same auditor, with the same packet. One kind of reviewer per PR
  still holds.

**What of the answers of 2026-11-09 still holds** (point 8, Ben's
confirmation of the planner's reading, issuecomment-7917345228):

| Answer | Now |
|---|---|
| Q1, the manager at re-proof | Kept |
| Q2, `code-review` | Withdrawn, by Revision 2 |
| Q3, scaled by tier | Changed: effort still by tier; the model is pinned to Opus (point 6) |
| Q4, code PRs only, light review for text | Changed: gate text counts as code; the light review is the document review; a role's own PR gets one light review (point 7); heavy PRs get two passes (points 3, 4) |
| Q5, a reviewer packet | Kept, with the decision line and the `--comments` limit (point 2) |
| Q7, both repos, own rulesets | Kept |
| Q12, the manager's read-only subagent | Kept |
| Q13, one round | Kept, over the merged list (point 5) |
| Q14, the shared process in `session-rules`, a ruleset skill per repo | Kept |
| Q15, manager drafts, builder lands | Kept for a bug a review missed; a ruling made a second time also gets a ruleset line, proposed by the planner |

The Decision's line "One reviewer" now reads: one pass by default, two
for the class above, never two kinds of reviewer on one PR.

**Alternatives Ben passed over:** the `Review:` line alone, with nothing
automatic; a wider floor (medium at 300 lines or more too); a bypass
that skips the whole review; a review lead session; the planner, or a
third reviewer, as reconciler; a round per pass; a new ADR in place of
this revision.

**Cost, not yet measured.** `tools/usage.py` does not count subagent
runs, so the manager writes down each reviewer run's tokens from the
run's own report. After the first ten two-pass PRs, and separately
after the first ten role PRs reviewed, the counts are posted on #376
and Ben is asked again. The tier, the 600 lines and the Opus pin are
first settings; the recount may move a light review to a cheaper model
on Ben's word.

## Revision 4 (2026-12-27): the first settings stay, and the re-check reads the new lines

Ticket: tools #376, with the count and Ben's answer.

**The count that Revision 3 asked for.** 11 PRs had two passes. The second
pass costs about 100,000 tokens (median). In at least one of the 11, PR #475,
one pass alone found a fault that blocks a merge; for two more the records do
not say it in words. 18 PRs of a role's own rule text had a document review,
at about 106,000 tokens each (median), and in 2 of them it found a fault that
blocks.

**Ben's answer, by button:** the three first settings stay: the high tier, the
600 lines, and Opus for every review. The trial is over, and no further count
is planned.

**What changes:** a re-check also reads the lines that the answer round
changed, and may return a new blocking finding there and nowhere else. The
manager rules on it as on any finding still open. There is still no second
round. The reason: in the Dugout Standard project a fix brought a new blocking
fault of its own twice, as that project's planner reports on #376.
