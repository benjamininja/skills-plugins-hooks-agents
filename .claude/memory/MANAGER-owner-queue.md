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

2026-12-24, 15:55 UTC, by session 1cb0ecf1-3026-4636-a1d5-1d5458872913, named
**tools-owner-queue-manager**, at about 265K tokens: the whole prep, for a
clear. Compacts since the last clear: 0. Ben typed `session-dispatch` in this
chat on 2026-12-24. This session dispatched one builder and merged nothing.
It passed 215K in its first turn, by reading the mod's source, the mod's store
and the planner's state beside the read list: the next start reads the read
list only.
Sizes: this block 174 lines, 9407 bytes (budget 300 / 18,000).

At this save `main`, the main checkout and the live clone stood level at
`71d6bae` (PR #435). `main`'s CI there was green.

### Next

1. **#439: its builder is running** (In flight, below). When its PR is green:
   CI at the head, the code review (medium tier), the re-proof with
   `tools/reproof.py` from the live clone (the plugin test needs the merged
   tree), then Ben's merge word by button here, since the paths are under
   `plugins/` and `docs/adr/`. Merge without `--delete-branch`, tell the
   general manager first, then the closeout pulls with their notice. Last, the
   desktop check: a new role session is told its role in its first turn.
2. **#411** (medium, `venv: light`) starts once #439's PR has merged: Ben's go
   is given (issues/411 issuecomment-8038474851). Its brief goes on the ticket
   first. It takes in F13, F14, F17, F20 and F21, the planner's direction (the
   ticket's second comment), and F3 of PR #423's review as part of F20, with
   one test for each of the two ways in (issues/411 issuecomment-8037840027).
3. **#343** (held): Ben's choice comes first, and the planner asks it. Two
   leftovers of PR #415 are on it (issuecomment-8002569138).
4. **#438 with #334,** one brief (held); the rulings per point are in
   issues/438 issuecomment-8037457489.
5. Then **#262**'s half in the mod, **#350, #185, #344, #347.** The `held`
   labels stay until each one's turn.
6. Not ordered: #147, #202, #226, #229, #234.

### Waiting

- On Ben: nothing in the queue. In chat: the clear; then, in the new session,
  `session-dispatch`, needed for the re-proof and the merge of #439's PR.
- On the planner: point 4 of #439's brief, what a session is told when a line
  it was sent stops being true (issues/439 issuecomment-8038046333). The
  builder reads the ruling on the ticket, and parks only that point without
  one. Also the rule text for "CI for good" (issues/368
  issuecomment-7997624638).

### In flight

- **Builder `t439-role-line`,** ticket #439, session
  c5a7d1e7-0f5e-4d0c-95aa-1c0d8be4b98e, medium, no profile, no setup, turn cap
  80, from `71d6bae`, started 2026-12-24, 15:50 UTC. Its brief: issues/439
  issuecomment-8038169984. It messages this session at a park, at a denied
  call and when its PR is green.
- No open PR of this lane.

Worktrees (`closeout.py --list`, 2026-12-24, at the save before this one): merged and still
there 1 (not this lane's), open PR 1, locked 1, refused for another reason 5.
Loose local branches: 0. On origin the sweep would delete one, this lane's
merged `worktree-t351-claim`. `closeout.py --branches` is dry run only in this
lane until Ben's word for the first apply run, in the tools manager's chat.

A builder's pytest `--basetemp` never goes under its worktree: the drift tests
leave a broken link there, and `closeout.py` then refuses (seen on
`t351-claim`; Ben let the two folders be deleted, 2026-12-24).

**Second-trial dispatches of #300** by this manager: #374 (2026-12-23),
merged as PR #413; nothing went wrong. #392, #351 and #439 were on Ben's
go, so they do not count.

### Peers

Found by title in the app's session list at the send:
tools-builder-manager (the general manager; it alone writes the queue
file; id 836de11e-d050-473b-98da-2c2a97d8f2e9), tools-planner (id
908dbc4b-91cc-4f53-aa68-c07fa658929d), dff-planner, dff-etl-manager and
dff-app-manager (the dynasty project's managers, beside dff-builder-manager),
personal-assistant, recovery-and-research. No id message was sent after this
clear: the take-over was clean, and `parking.md` then asks for none. PR #435
is merged; PR #437, the planner's rule text, is open and touches no file of
this lane.

### Reads and checks due

- Before each merge `main`'s last finished run; after it, CI on `main`'s
  new commit.
- Free memory before each dispatch, floor 7 GB (9.5 GB at this save). One full
  test run on the machine at a time.
- At the next clear with an open queue entry of this session: was its
  `Session:` line re-keyed? The one part of #351's live check not seen yet
  (issues/351 issuecomment-8038046385).
- 2027-01-04: the second trial of #300 ends.

### Decided since the last merged state PR

- 2026-12-24, Ben by button here: the go for #439 now and #411 once #439's PR
  has merged, "Both, in order" (issues/439 issuecomment-8038474832, issues/411
  issuecomment-8038474851).
- 2026-12-24, the planner: #439 is medium and first on the line, with the
  direction for its brief (issues/439 issuecomment-8037837855); F3 of PR #423's
  review joins #411 (issues/411 issuecomment-8037840027); one go may name both.
- 2026-12-24, this manager: a take-over after a clear works live, for two
  sessions (issues/351 issuecomment-8038046385).
- 2026-12-24, the planner: the line after #351 is #411, #343, #438 with #334,
  #262's mod half, #350, #185, #344, #347 (issues/407
  issuecomment-8037458348); #438 is medium, points 4 and 5 need no code
  (issues/438 issuecomment-8037457489).
- 2026-12-24, this manager: the live check of #351, the claim works and the
  prompt line does not (issues/351 issuecomment-8037488631, #439).
- 2026-12-24, Ben by button here: PR #429 merged at `7def7de` (`6491d6b`;
  re-proof in pull/429 issuecomment-8036826203).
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
