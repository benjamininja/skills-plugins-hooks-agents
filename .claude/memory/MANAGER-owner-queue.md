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

2026-12-24, 16:16 UTC, by session 93389838-0fbe-4f62-9c3a-655a1e741fb9, named
**tools-owner-queue-manager**. **Prepared** for its reset, on the
`context-alarm` hook's word (252K tokens at the last alarm). Compacts since
the last clear: 0.
**`session-dispatch`:** Ben typed it in this chat on 2026-12-24, in the session
before this one (1cb0ecf1) and again in this one, which dispatched, re-proved
and merged nothing.
By its transcript, Ben typed this session's start line after a clear, so its
first turn should have stopped once the rules were loaded. It read on, because
its app prompt says that the first message comes from another session, and it
passed 215K in that turn: every comment of #439 and #411, `parking.md`, six
ranges of `register.tsx` and PR #437's rule text beside the read list. The next
start reads the read list, then item 1 below: the ruling it links and #439's
comments after it. A read of the mod's code goes to a subagent.
This save corrects the one at 17a360a, which said that point 4 had no ruling:
it stood on the ticket, two comments above the last one.
Sizes: this block 204 lines, 11087 bytes (budget 300 / 18,000); the read
list 35158 bytes with it.

At this save `main`, the main checkout and the live clone stand at `e9cc889`
(PR #437, the reset rules), merged and pulled while this session ran.

### Next

1. **#439, PR #440,** head `053a294`, mod 0.15.0, open since 16:04 UTC. In this
   order:
   - **Point 4 is ruled** (issues/439 issuecomment-8038723875): a `stopped`,
     `unbranched` or `lost` line that no longer holds is taken back once, with
     the next prompt. The builder has the link since 16:16 UTC and builds it with
     the tests named there. The head it then pushes is the one to review, not
     `053a294`.
   - CI at the head, then the code review: medium tier, one pass, ruleset
     `tools-code-review`.
   - The re-proof with `tools/reproof.py` from the live clone (the plugin test
     needs the merged tree). It needs Ben's `session-dispatch` word, typed or
     carried over a reset.
   - Ben's merge word by button here, since the paths are under `plugins/` and
     `docs/adr/`. Tell the general manager first, merge without
     `--delete-branch`, then the closeout pulls with their notice.
   - The desktop check: a new role session is told its role in its first turn,
     also when another session sent its start line.
2. **#411** (medium, no profile, `venv: light`) starts once PR #440 has merged
   and is pulled: Ben's go is given (issues/411 issuecomment-8038474851) and
   its brief is on the ticket (issues/411 issuecomment-8038831376). The brief
   holds unless PR #440 changed a function it names.
3. **#343** (held): Ben's choice comes first, and the planner asks it. Two
   leftovers of PR #415 are on it (issuecomment-8002569138).
4. **#438 with #334,** one brief (held); the rulings per point are in
   issues/438 issuecomment-8037457489.
5. Then **#262**'s half in the mod, **#350, #185, #344, #347.** The `held`
   labels stay until each one's turn.
6. Not ordered: #147, #202, #226, #229, #234. A finding for #234's step 1 is on
   it (issuecomment-8038812665).

### Waiting

- On Ben: nothing, in the queue or in chat. The next session asks for
  `session-dispatch` only where the word does not carry over (`session-rules`,
  `references/reset.md`).
- On the planner: the reset of this session. Also the rule text for "CI for
  good" (issues/368 issuecomment-7997624638).
- On the builder: point 4's part on PR #440 (item 1).

### In flight

- **PR #440** (#439), head `053a294`: every CI check passed there. Waits for
  point 4's part, which gives a new head, then CI, the code review, the
  re-proof and Ben's word.
- **Builder `t439-role-line`,** session c5a7d1e7-0f5e-4d0c-95aa-1c0d8be4b98e,
  medium, no profile, no setup, turn cap 80, from `71d6bae`. Its PR is open and
  it builds point 4 as ruled; nothing of it is parked. It is kept until the merge.

This lane's worktrees (`git worktree list`, this save): `t439-role-line`,
locked while its builder lives, and the state branch's own. #351's branch is
gone from origin. `closeout.py --branches` is dry run only in this lane until
Ben's word for the first apply run, in the tools manager's chat.

A builder's pytest `--basetemp` never goes under its worktree: the drift tests
leave a broken link there, and `closeout.py` then refuses (seen on
`t351-claim`; Ben let the two folders be deleted, 2026-12-24).

**Second-trial dispatches of #300** by this manager: #374 (2026-12-23),
merged as PR #413; nothing went wrong. #392, #351, #439 and #411 are on
Ben's go, so they do not count.

### Peers

The app's session ids, which a clear does not change; `SendMessage` takes them:

- tools-planner: local_067af4c2-4976-499b-9490-ff0135bdfd03 (this manager's
  planner)
- tools-builder-manager: local_16fb63ef-dbeb-445a-8e53-894900befbd4 (the general
  manager; it alone writes the queue file)
- dff-planner: local_2b9a633e-4b20-432e-9ad2-7c13190f1f54
- dff-builder-manager: local_fd87506e-7690-4e1f-ae83-0d6c84f5b025
- dff-etl-manager: local_8fe6efef-9e47-4026-9cf5-86c94975fbf0
- dff-app-manager: local_ea34bdb7-4f5c-4dca-bdd1-8291d74466dc
- personal-assistant: local_28031f8d-7a44-45fd-be03-942abadaed2a
- this session: local_cebbdac0-e37f-4974-91ef-046c7178ad30

No id message was sent after this clear: the take-over was clean, and
`parking.md` then asks for none.

### Reads and checks due

- Before each merge `main`'s last finished run; after it, CI on `main`'s
  new commit.
- Free memory before each dispatch, floor 7 GB (9616 MB at the last one,
  2026-12-24). One full test run on the machine at a time.
- At the next clear with an open queue entry of this session: was its
  `Session:` line re-keyed? The one part of #351's live check not seen yet
  (issues/351 issuecomment-8038046385); no entry was open at this clear either.
- 2027-01-04: the second trial of #300 ends.

### Decided since the last merged state PR

- 2026-12-24, the planner: a role line that was sent and no longer holds is
  taken back once, with the next prompt (issues/439 issuecomment-8038723875).
- 2026-12-24, this manager: #411's brief is written. F17 is left in
  `bringToChat` only, and F21 stays at the two lookups it names; the other
  eleven of that form are a finding on #234 (issues/411
  issuecomment-8038831376, issues/234 issuecomment-8038812665).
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
