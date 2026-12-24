# MANAGER-owner-queue: state of the owner-queue lane's builder manager

Where the lane stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill, in `PROJECT-RULES.md` and,
for two managers side by side, in #407; this file is state and holds no
rule. The Current block is rewritten whole at every save. History is
git's.

**Start line,** the same at every clear:

> Act as the builder manager of
> `benjamininja/skills-plugins-hooks-agents` for the lane `owner-queue`
> only. Call the owner Ben and yourself Claude. Load the session-rules
> skill and follow the read list in
> `.claude/agents/tools-central-builder-manager.md`. State branch:
> `state/tools-owner-queue-manager`. Act on issue #407's order.

This file stands in for `MANAGER.md` in that read list.

## Current

### Saved

2026-12-24, by session b0feea44-6a3a-4055-bb5d-e15bdb9ae48d, named
**tools-owner-queue-manager**, at its first 215K tokens since the clear.
Compacts since the last clear: 0; the app's compact is expected next, and the
boundary after it is a clear. Ben ran `session-dispatch` in this session.
Sizes: this block 165 lines, 8741 bytes (budget 300 / 18,000); the read list
38132 bytes at the last prep.

At this save `main`, the main checkout and the live clone stood level at
`64635c2` (PR #428, by the general manager); read `main`'s CI there before
the next merge. PR #428 shares no file with PR #429.

### Next

1. **#351's build, PR #429,** sent back to the builder on 2026-12-24 for F7
   and N1 (pull/429 issuecomment-8035648814): F1 to F6 are closed, F7 is
   upheld with two new inputs (done marks said twice, an older delivered
   answer over a newer one). The builder pushes, posts a sha per item, then
   its proofs. Then:
   - check that the diff since `1bc58b7` holds F7, N1 and at most the two
     sentences named there; read the fixes and their tests in the code, or
     start a fresh `pr-code-reviewer` on F7 and N1 only;
   - at the new head: CI once, `tools/reproof.py` from the live clone (since
     PR #428 it runs the plugin test and no pytest), the hygiene hook; post
     the re-proof on the PR;
   - the dynasty planner read it at `1bc58b7`: no breach, three notes
     (pull/429 issuecomment-8035547745). A fix that changes no design does
     not ask for a new read;
   - then Ben's merge word by button here, at that head. Merge without
     `--delete-branch`: that flag also removes the builder's worktree, past
     the checks of `closeout.py` (issues/389 issuecomment-8035645691);
   - after the merge, one `Tier: unset` ticket for the advisories worth work
     (F8, which is also dff-planner's note 3; F9, F16; N2; dff-planner's
     note 2), its number to the planner. F14 is the planner's. One more to
     weigh there: two managers of one project that both hold no branch,
     where a clear of one takes over the other's record;
   - the pull notice says that each role session sends its id once more, since
     records from before this version hold no kind.
2. **After its merge and the pulls:** one new role session's prompt says that it
   is tracked. The check of issuecomment-8002443859 is dropped: the restart
   left this build and is #426, the planner's.
3. **#411** (medium), then **#262**'s half in the mod (held), then **#334**
   (issues/351 issuecomment-8005392106).
4. **#350, #185, #343, #344, #347,** in that order; all but #185
   carry `held`. Two narrow leftovers of PR #415 are on #343
   (issuecomment-8002569138), for its item 2.
5. **`/owner role planner`:** read the mod's store again for the three
   planners, which have been cleared since the last read. Again after each
   clear, until #351.
6. Not ordered: #147, #202, #226, #229, #234.
7. **The next prep is at 215K tokens,** cleared by 250K.

### Waiting

- On Ben: nothing. No queue entry and no open button of this lane.
- On builder `t351-claim`: the push for F7 and N1. This session is subscribed
  to its idle notice; the subscription is lost at a clear.
- On the planner: the rule text for "CI for good" and #368's future (issues/368 issuecomment-7997624638).

### In flight

- Builder `t351-claim`, session 0361a1ab-b3a8-4102-91e6-e076581405c4, ticket
  #351, high, no profile, `-NoSetup`. **PR #429** at `1bc58b7`: not Green, F7
  upheld; a new head is to come.
  Its two earlier sessions on this branch (5d2cb45a, b8a7b36d) have ended.
  Subscribe to its idle notice again if it still works.

The remote branches `worktree-t142-writeguard` and `worktree-t392-options`
still stand; remote branches of merged PRs are #389's sweep.

Worktrees (`closeout.py --list`, 2026-12-24, at this save): merged and still
there 1 (not this lane's), open PR 1, locked 1, refused for another reason 6.
Loose branches: 0. `closeout.py --branches` is dry run only in this lane until
Ben's word for the first apply run, in the tools manager's chat.

**Second-trial dispatches of #300** by this manager: #374 (2026-12-23),
merged as PR #413; nothing went wrong. #392 and #351 were on Ben's go, so
they do not count.

### Peers

Found by title in the app's session list at the send:
tools-builder-manager (the general manager; it alone writes the queue
file), tools-planner, dff-planner, dff-etl-manager and dff-app-manager (the
dynasty project's managers, beside dff-builder-manager), personal-assistant,
recovery-and-research. The general manager and dff-planner were sent this
session's queue id on 2026-12-24; tools-planner has it from this session's
report. After a clear, send them the new one. The general manager's id since
its clear today: 31d28da9-ae43-4341-94f2-58724f1c64bc.

### Reads and checks due

- Before each merge `main`'s last finished run; after it, CI on `main`'s
  new commit.
- Free memory before each dispatch, floor 7 GB. One full test run on the
  machine at a time.
- 2027-01-04: the second trial of #300 ends.

### Decided since the last merged state PR

- 2026-12-24, the planner: F3 of PR #429 is (a): a role held with no branch
  takes its first start line's, and a named claim leaves a record with no
  branch alone and says so; F14 goes in the planner's own text PR (issues/351
  issuecomment-8034763234).
- 2026-12-24, this manager: a fresh builder finishes #351, since the last one
  stood at about 203K tokens (issues/351 issuecomment-8033864440).
- 2026-12-24, the planner: the re-key sentence in `manager.md` goes into #351's
  PR (issues/351 issuecomment-8033367902).
- 2026-12-23, the planner: the restart after a clear leaves #351's build; the
  assistant is enough as built; the dynasty start lines are used whole; two
  tests more (issues/351 issuecomment-8006637179).
- 2026-12-23, this manager: the fresh builder on #351's branch goes on Ben's
  go for the ticket (issues/351 issuecomment-8006436588).
- 2026-12-23, Ben by button here: the go for #351's build, beside PRs #421
  and #424 (issues/351 issuecomment-8005689416).
- 2026-12-23, the planner: #351's build does not need #334's fix first, a
  failed read in the claim is a take-over that stopped, and #395 goes into this
  build (issues/351 issuecomment-8005392106).
- 2026-12-23, Ben by button here: PR #423 merged at `970fcae` (`c65d18c`;
  pull/423 issuecomment-8005244938).
- 2026-12-23, the planner: three rulings on #392's plan; the "Type an answer"
  button is on every open Decision with no options drawn (issues/392
  issuecomment-8003481920).
- 2026-12-23, Ben by button here: the go for #392, after PR #415 (issues/392
  issuecomment-8002623101).
- 2026-12-23, Ben by button here: PR #415 merged at `c6597be` (`efa9ba6`;
  pull/415 issuecomment-8002681892). He also let the builder's two scratch
  placeholder tests be deleted for its closeout.
- 2026-12-23, Ben by button here: the go for the last fix round of PR #415
  (issues/142 issuecomment-8001323801).
- 2026-12-23, the planner: the four cases left of F1 and F2 are fixed in PR
  #415, in one last round, with two limits on F2 (pull/415
  issuecomment-8001223539).
- 2026-12-23, the planner: F2 as built is accepted once a second Submit keeps
  the kept words; F6 and the wider F2 are the first items of #343 (pull/415
  issuecomment-8000929486).
- 2026-12-23, the planner: F6, no write replaces an `Answer:` line the pane
  has not shown Ben (pull/415 issuecomment-8000448772); the first item of
  #343.
- 2026-12-23, Ben by button here: the go for the F1 and F2 round of PR #415
  (issues/142 issuecomment-8000297539).
- 2026-12-23, the planner: #411 is medium and stands after #351 (#407, its
  last comment).
- 2026-12-23: #111 is closed after Ben's live press; the staging of the
  pop-up's answer is still unseen live (issues/111 issuecomment-7999513682,
  issues/411 issuecomment-7999515654).
- 2026-12-23, the planner: the guard for #142, no lock file, the file
  written before the store records (issues/142 issuecomment-7999283400).
- 2026-12-23, Ben by button here: PR #413 merged at `7deb533` (`d135029`;
  pull/413 issuecomment-7998685094).
- 2026-12-23, Ben by button here: the go for #142, beside PR #413 (issues/142
  issuecomment-7998644020).
- 2026-12-23, Ben by button here: PR #372 merged at `f17e6b1` (`cf60e83`),
  and builders stay refused `git commit --amend` (pull/372
  issuecomment-7998094976).
- 2026-12-23, Ben in the planner's chat: a manager of its own for this
  lane (#407).
- 2026-12-23, Ben by button here: the go for PR #372's round (issues/111
  issuecomment-7997027940).
- 2026-12-23, Ben here: "CI for good" in place of the full local run on
  owner-queue PRs (issues/368 issuecomment-7997624638).

## Reference

- How to dispatch, re-prove and close out, as proven, and the lessons:
  the Reference part of `MANAGER.md` on
  `state/tools-central-builder-manager`. Read it when a step needs it.
- The write guard lets this session write its state worktree only after
  `EnterWorktree` with that worktree's path. A worktree made by
  `git worktree add` alone is refused. While inside it, git in the main
  checkout or another worktree is refused: `ExitWorktree` with keep first.
- A command that must run inside a builder's worktree goes in a subshell,
  `( cd <worktree> && ... )`. A plain `cd` moves the whole session there.
- The lane's files: `plugins/owner-queue/` and its tests. Every other
  file is the general manager's.
- A fresh builder on an open PR's branch: stop the old session by its short
  id, then dispatch with the same `-Name`. The script keeps the worktree and
  the branch as they are, and the new session takes over the stale lock
  (proven on PR #415, 2026-12-23).
- The mod's version stands in three places: `plugin.json`, `VERSION` in
  `register.tsx`, and its assertion in `answer.test.ts`.
- `pre-commit` is not on the shell's path: run
  `<main checkout>/.venv/Scripts/python.exe -m pre_commit run --from-ref
  origin/main --to-ref HEAD` in a subshell in the builder's worktree.
- A clean export for the plugin test: `git archive` of the head's
  `plugins/owner-queue` into the scratchpad, then `claude plugin test` on
  that folder. For the check that new tests fail on older code, put the old
  `register.tsx` into a second export (PR #415).
