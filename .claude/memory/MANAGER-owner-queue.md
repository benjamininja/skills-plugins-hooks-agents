# MANAGER-owner-queue: state of the owner-queue lane's builder manager

Where the lane stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill, in `PROJECT-RULES.md` and,
for two managers side by side, in #407; this file is state and holds no
rule. The Current block is rewritten whole at every save. History is
git's.

**Start line,** the same at every clear. The planner sends it at a reset:

> Act as the builder manager of
> `benjamininja/skills-plugins-hooks-agents` for the lane `owner-queue`
> only. Call the owner Ben and yourself Claude. Load the session-rules
> skill and follow the read list in
> `.claude/agents/tools-central-builder-manager.md`. State branch:
> `state/tools-owner-queue-manager`. Act on issue #407's order.

Ben pastes it with the stop text in it (PR #444), and the command after it:

> Act as the builder manager of
> `benjamininja/skills-plugins-hooks-agents` for the lane `owner-queue`
> only. Call the owner Ben and yourself Claude. Ben typed this line: end
> this turn now, with one short reply and no tool call. Ben's
> session-dispatch command comes next, and it runs only when this turn is
> over. Then, in the turn it opens, load the session-rules skill and follow
> the read list in `.claude/agents/tools-central-builder-manager.md`. State
> branch: `state/tools-owner-queue-manager`. Act on issue #407's order.

> /session-dispatch-managers-build-review:session-dispatch

This file stands in for `MANAGER.md` in that read list.

## Current

### Saved

2026-12-24, 19:57 UTC, by session 029328e6-8abd-49f0-b7da-62f7ad7de29a, named
**tools-owner-queue-manager**. **Prepared** for its clear. The `context-alarm`
hook spoke at 222K tokens, in its first working turn. Compacts since the last
clear: 0.
**`session-dispatch`:** Ben typed it in this chat on 2026-12-24, in this session
too, after his own start line. No reset carried the word here.
**Role in the mod:** manager, with this state branch. Ben's typed start line
claimed it in the first turn. The mod's line in the prompt names the start line
file that the last step of the prep writes.
This session dispatched #443's second builder. It merged nothing.
Sizes: this block 241 lines, 13824 bytes (budget 300 / 18,000); the
read list 38300 bytes with it.

At this save `main`, the main checkout and the live clone stand at `f407f43`, and
CI on it passed. `closeout.py --list`: locked 2, refused for another reason 5,
every other count 0, no loose branch. Its sweep of GitHub, dry run: left alone 6,
every other count 0.

### Next

1. **#443, in flight** (below). By its plan (issues/443 issuecomment-8044090511)
   PR one holds the claim and a recorder, and PR two takes the recorder out. **PR
   one is #450.** On the builder's message: the re-proof, the code review, Ben's
   merge word at the head. That message may have reached the prepared session, so
   read the PR and the ticket's last comment first.
   - PR one says Part of #443 and closes nothing. After its merge come the live
     order, the live check and PR two, by a fresh builder on the same go.
   - After its first merge the live run is this manager's: the next reset by the
     planner shows the order of events. Until it is in, a reset leaves the manager
     with no role in the mod, and it re-keys its own queue entries by hand.
   - Two resets are on record, under mod 0.14.0 and 0.15.0, with no claim in
     either (issues/443 issuecomment-8043958283).
2. **#411** (medium, no profile, `venv: light`) follows #443. Ben's go is given
   (issues/411 issuecomment-8038474851) and its brief is on the ticket
   (issues/411 issuecomment-8038831376). The brief holds unless a merge before it
   changed a function it names: PR #440 changed `register.tsx` and #443 does too,
   so check it after #443's last merge. Add two things to it: the three places of
   the mod's version (Reference), and the new tests first, seen to fail before the
   change is written.
3. **#343** (held): Ben's choice comes first, and the planner asks it. Two
   leftovers of PR #415 are on it (issuecomment-8002569138).
4. **#438 with #334,** one brief (held); the rulings per point are in
   issues/438 issuecomment-8037457489.
5. Then **#262**'s half in the mod, **#350, #185, #344, #347.** The `held`
   labels stay until each one's turn.
6. Not ordered: **#448** (the eight advisories PR #440 leaves, `Tier: unset`),
   #147, #202, #226, #229, #234. A finding for #234's step 1 is on it
   (issuecomment-8038812665).

### Waiting

- On Ben: one Decision, sent to the general manager for the queue on 2026-12-24:
  "Builders: may a builder put back its own committed version of a file?" (#443).
  It blocks nothing. `Session:` 029328e6-8abd-49f0-b7da-62f7ad7de29a.
- On the planner: the tier and place of #448, and the tier of #447 (the general
  manager's lane), both asked on 2026-12-24; the rule text for "CI for good", which
  the planner put in #404's text PR (issues/404 issuecomment-8006595680), and
  `PROJECT-RULES.md` still holds the old lines.

### In flight

- **Builder `t443-sent-line`**, session 0d88792e-c527-4651-bd5b-40796c256629,
  ticket #443, medium, no profile, no setup, on branch `worktree-t443-sent-line`
  from `41a256a` (issues/443 issuecomment-8044488468). The first builder ended at
  its 215K save and is stopped.
- **PR #450** at `5c47539`, 387 changed lines, Windows CI still running at this
  save. It waits for the builder's message, then for the re-proof and the review.

This lane's worktrees (`git worktree list`, this save) are that builder's and the
state branch's. `closeout.py --branches` is dry run only in this lane until Ben's
word for the first apply run, in the tools manager's chat. PR #445, which the
general manager's hold on apply runs waited for, is merged and pulled (`f407f43`).

A builder's pytest `--basetemp` never goes under its worktree: the drift tests
leave a broken link there, and `closeout.py` then refuses (seen on
`t351-claim`; Ben let the two folders be deleted, 2026-12-24).

**Second-trial dispatches of #300** by this manager: #374 (2026-12-23),
merged as PR #413; nothing went wrong. #392, #351, #439, #411 and #443
are on Ben's go, so they do not count.

### Peers

The app's session ids, which a clear does not change; `SendMessage` takes them:

- tools-planner: local_067af4c2-4976-499b-9490-ff0135bdfd03 (this manager's
  planner)
- tools-builder-manager: local_16fb63ef-dbeb-445a-8e53-894900befbd4 (the general
  manager; it alone writes the queue file; a clear renews
  its queue id)
- dff-planner: local_2b9a633e-4b20-432e-9ad2-7c13190f1f54
- dff-builder-manager: local_fd87506e-7690-4e1f-ae83-0d6c84f5b025
- dff-etl-manager: local_8fe6efef-9e47-4026-9cf5-86c94975fbf0
- dff-app-manager: local_ea34bdb7-4f5c-4dca-bdd1-8291d74466dc
- personal-assistant: local_28031f8d-7a44-45fd-be03-942abadaed2a
- this session: local_cebbdac0-e37f-4974-91ef-046c7178ad30

The general manager got this session's queue id with the entry under Waiting.

### Reads and checks due

- Before each merge `main`'s last finished run; after it, CI on `main`'s
  new commit.
- Free memory before each dispatch, floor 7 GB (9,422 MB on 2026-12-24). One full
  test run on the machine at a time.
- Until #447 is in: a plugin test that fails in `tools/reproof.py` is run again by
  hand with its whole output kept, so that it gets a name.
- At the next clear with an open queue entry of this session: was its
  `Session:` line re-keyed? The one part of #351's live check not seen yet
  (issues/351 issuecomment-8038046385); no entry was open at this clear either.
  Only a start line that Ben types can show it before #443 is in. After a reset
  the general manager gets this session's new id for each open entry instead.
- 2027-01-04: the second trial of #300 ends.

### Decided since the last merged state PR

- 2026-12-24, this manager: #443's failing test is its version assertion, not the
  mod, and PR one closes nothing (issues/443 issuecomment-8044488468).
- 2026-12-24, this manager: #439's desktop check passes. Seven of seven sessions
  that loaded mod 0.15.0 and claimed a role were told it in that turn (issues/439
  issuecomment-8044081643).
- 2026-12-24, this manager: `context-alarm` is often cut at its 10-second limit, a
  finding for the planner, in the general manager's lane (issues/400
  issuecomment-8044110742).
- 2026-12-24, Ben by button here, one pop-up: PR #440 merged at `7536265`
  (`ca50d73`; pull/440 issuecomment-8043366299), the one unnamed test failure
  named above the button; and the go for #443, before #411 (issues/443
  issuecomment-8043272632).
- 2026-12-24, this manager: PR #440's round is over. F1, F10 and F11 are
  closed; F14 to F16 are advisory and on #448 (pull/440
  issuecomment-8042964154).
- 2026-12-24, this manager: one unnamed plugin test failure in nine full runs
  at `7536265` does not hold PR #440 by itself. Ben is told of it with the merge
  question (pull/440 issuecomment-8042829176, #447).
- 2026-12-24, the planner: F10 is fixed in PR #440, in the last push of its
  round (issues/439 issuecomment-8041232021).
- 2026-12-24, this manager: PR #440's round is ruled. F1 is upheld in a new
  state, F11 is new and upheld, F2 is closed, F10 goes to the planner, and F8 is
  done in the same push (pull/440 issuecomment-8041197606).
- 2026-12-24, this manager: PR #440 passed 600 lines in its round, so it got the
  second, cold pass at re-proof (pull/440 issuecomment-8040479532).
- 2026-12-24, this manager: #443's brief leaves one PR or two to the builder's
  plan (issues/443 issuecomment-8040516609).
- 2026-12-24, the planner: PR #440's read, one small breach; the claim for a
  start line that another session sends is #443, next after PR #440, and #411
  goes first if #443 has no go by then (issues/439 issuecomment-8039876443,
  issues/407 issuecomment-8039877933).
- 2026-12-24, this manager: F1 and F2 of PR #440's review stand. The half of F1
  on a refused write of the session's own record is closed by the planner's read
  (pull/440 issuecomment-8039969989).
- 2026-12-24, this manager: the first reset by the planner carried the
  `session-dispatch` word over, and the mod made no claim (issues/439
  issuecomment-8039578043).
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
  `register.tsx`, and its assertion in `answer.test.ts`. A brief names all three:
  #443's first builder missed the third, and that test fails with no line given.
- `pre-commit` is not on the shell's path: run
  `<main checkout>/.venv/Scripts/python.exe -m pre_commit run --from-ref
  origin/main --to-ref HEAD` in a subshell in the builder's worktree.
- A clean export for the plugin test: `git archive` of the head's
  `plugins/owner-queue` into the scratchpad, then `claude plugin test` on
  that folder. For the check that new tests fail on older code, put the old
  `register.tsx` into a second export (PR #415).
- A message to a busy session is read only at its next step. PRs #446 and #440
  merged six seconds apart that way (pull/440 issuecomment-8043366299): when the
  general manager has a Green PR of its own in line, settle the order first.
- At the start, the general manager's state file and the app's session list are
  not needed: the peers' ids stand above. Of the issues, `gh issue list --label
  lane:owner-queue` lists this lane's. Sessions 939647cc and 029328e6 passed 215K
  tokens in their first working turn (2026-12-24).
- Which mod a session runs: compare its process's `startedAt` in
  `claude agents --json` with the live clone's pull in `git reflog`. A `/clear`
  keeps the process, and the process keeps the mod it loaded (issues/439
  issuecomment-8044081643).
- A count over transcripts prints counts only. A listing of the mod's `sessions`
  folder is one row per session, and it is long.
