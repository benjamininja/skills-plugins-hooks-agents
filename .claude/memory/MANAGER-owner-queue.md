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

2026-12-26, 14:58 UTC, by session 8f8efc0d-70d1-4531-85fe-7d7020f3d1cc, named
**tools-owner-queue-manager**. **Prepared** for a reset or a clear, at about 301K tokens; no
background command runs. Compacts since the last clear: 0. The session stands in its state
worktree, not in the main checkout.
**`session-dispatch`:** Ben typed it in this chat on 2026-12-25; it carried over the
planner's resets of 2026-12-25 and both of 2026-12-26 (same chat, same planner id).
**Role in the mod:** held, given by the planner's sent start line (issues/443
issuecomment-8095256268).

`main` and both checkouts stand at `99ae7dd` (PR #489, session-dispatch 0.9.26), by the general
manager; its tests are green.
Sizes: 121 lines, about 6500 bytes (budget 300 / 18,000).

### Next

The order is the planner's of 2026-12-26 (issues/407 issuecomment-8095454487).

1. **#474** (medium) is in flight again; its builder reports on the ticket or by message.
   Look for its PR first (`gh pr list`). At its PR: the code review at high effort, hygiene,
   `tools/reproof.py`; when it is Green, tell the planner, who measures the PR's head
   before the merge question; then Ben's merge word by button.
2. **#443:** the live check of the role passed and is posted. Open for one line: a
   `Session:` line re-keyed at a reset with an open queue entry. Look at the next reset,
   then close.
3. **#438 with #334 and #448,** one brief (all held). F3 of #334 moved to #474. The rulings
   on #438 are in issues/438 issuecomment-8037457489.
4. **#234 with #494** (both medium, #494 held), planned together.
5. **#350, #185, #344, #347,** in that order (all held but #185). #185's three questions
   are answered (issues/185 issuecomment-6885472513). Its brief starts from PR #470's
   filter.
6. **#226** last. **#262's half in the mod** (held): nothing of it is built until the record
   on #405 stands (issues/262 issuecomment-8041200108).

### Waiting

- On the planner: nothing.
- On Ben: nothing. No entry of this session is in the queue.

### In flight

- **`t474-light-read`**, #474, medium, session 3eda3724-e3f0-4598-8fe7-75c4653fe612, branch
  `worktree-t474-light-read`, going on from `e884544`, `venv: no`, not heavy, no profile.
  Dispatched at about 14:57 UTC. It alone writes `register.tsx`.

**Second trial of #300** (to 2027-01-04): this manager dispatched two tickets without Ben's
word, #374 (PR #413) and #473 (PR #479). Nothing went wrong with either.

### Peers

The app's session ids, which a clear does not change; `SendMessage` takes them. Read in
the app on 2026-12-25 at 15:42 UTC; this session's own on 2026-12-26:

- tools-planner: local_067af4c2-4976-499b-9490-ff0135bdfd03 (this manager's planner)
- tools-builder-manager: local_16fb63ef-dbeb-445a-8e53-894900befbd4 (the general manager;
  it alone writes the queue file)
- dff-planner: local_2b9a633e-4b20-432e-9ad2-7c13190f1f54
- dff-builder-manager: local_fd87506e-7690-4e1f-ae83-0d6c84f5b025
- dff-etl-manager: local_8fe6efef-9e47-4026-9cf5-86c94975fbf0
- dff-app-manager: local_ea34bdb7-4f5c-4dca-bdd1-8291d74466dc
- personal-assistant: local_28031f8d-7a44-45fd-be03-942abadaed2a
- this session: local_cebbdac0-e37f-4974-91ef-046c7178ad30

### Reads and checks due

- Of PR #470, live, in a process on mod 0.18.0 or later (issues/455 issuecomment-8070160653):
  a card shows its session's full name; how the filter and the cards look.
- #411, live, in a chat on mod 0.17.0 or later (pull/458 issuecomment-8069465879): one
  final question's answer is staged, its chip like `d1 k3f`; then two presses on one
  entry, the second before the first final question shows.
- At a clear or reset with an open queue entry of this session: was its `Session:` line
  re-keyed (issues/351 issuecomment-8038046385)?
- Until #447 is closed: a plugin test that fails in `tools/reproof.py` is run again on a
  clean export with its whole output kept, for its name.
- At the next check-in with Ben: the first state PR of this branch. None was ever opened.
- 2027-01-04: the second trial of #300 ends.

### Decided since the last merged state PR

The older lines are on their tickets; the last full list is at `7b3933f` of this branch.

- 2026-12-26, Ben by button here: the go for #474 at medium (issues/474, the second dispatch
  line); the planner's ruling is issues/474 issuecomment-8095905559.
- 2026-12-26, this manager, on the planner's order: #202 and #147 no longer happen and are
  closed, each with its finding.
- 2026-12-26, the planner: no retry in the queue command. A session that meets a refused
  rename puts one line on #494; the second one builds it (issues/343
  issuecomment-8095607580).
- 2026-12-26, Ben by button here: PR #491 merged at `1f537f9` as `c1f8316` (pull/491
  issuecomment-8095556959).
- 2026-12-26, Ben by button in the planner's chat: #474 is built (issues/474
  issuecomment-8095444943).
- 2026-12-26, Ben by button in the planner's chat: #343 covers submitted answers only
  (issues/343 issuecomment-8094623597).
- 2026-12-26, Ben by button here: PR #483 merged at `0579224` as `129c7e4` (pull/483
  issuecomment-8094184256); the recorder's `events/` folder in the live clone deleted
  (issues/443, last comment).
- 2026-12-26, Ben by button here: PR #479 merged at `b064133` as `ee86f8a` (pull/479
  issuecomment-8093293566).
- 2026-12-26, Ben by button here: PR #470 merged at `67a8f4e` as `76aaf59` (pull/470
  issuecomment-8092923754).
- 2026-12-26, Ben in the planner's chat: the queue is read every 15 seconds, #473, right
  after PR #470 (#407's body).
- 2026-12-25, Ben by button here: PR #458 merged at `c8993a0` as `cb69a32` (pull/458
  issuecomment-8069484404).
- 2026-12-25, the planner: #229, #455 and the card names are one brief (issues/455
  issuecomment-8067690809, issuecomment-8067884588).
- 2026-12-25, Ben by button in the planner's chat: #443's role fix goes in the pane PR
  (issues/443 issuecomment-8068908711).
- 2026-12-25, Ben by button in the planner's chat: a sent start line gives a role only when
  the role is free (issues/443 issuecomment-8067226317).
- 2026-12-25, Ben by button here: #229 and #455 right after #411 (issues/407
  issuecomment-8067181641), and #411 before #443's live run (issuecomment-8066855403).
- 2026-12-24, Ben by button here: PR #450 merged at `0fdfa10` as `28391c8` (pull/450
  issuecomment-8046563944).
- 2026-12-24, Ben in the pane: no new rule on `git restore`; a brief asks for the new
  tests first, seen to fail (issues/443 issuecomment-8045874709).

## Reference

- How to dispatch, re-prove and close out, as proven, and the lessons:
  the Reference part of `MANAGER.md` on
  `state/tools-central-builder-manager`. Read it when a step needs it.
- The write guard lets this session write its state worktree only after
  `EnterWorktree` with that worktree's path. A worktree made by
  `git worktree add` alone is refused. While inside it, git in the main
  checkout or another worktree is refused: `ExitWorktree` with keep first.
- `ExitWorktree` goes back to the folder the session was in before, a builder's too. Be
  in the main checkout before `EnterWorktree`.
- A command that must run inside a builder's worktree goes in a subshell,
  `( cd <worktree> && ... )`. A plain `cd` moves the whole session there.
- The lane's files: `plugins/owner-queue/` and its tests. Every other
  file is the general manager's.
- A fresh builder on an open PR's branch: stop the old session by its short
  id, then dispatch with the same `-Name`. The script keeps the worktree and
  the branch as they are, and the new session takes over the stale lock
  (proven on PR #415, and on #455 with `-NoSetup`, 2026-12-25).
- The mod's version stands in five places: `plugin.json`, `VERSION` in `register.tsx`, the
  README's change note, and the patterns in `answer.test.ts` and `queues.test.ts`. A brief
  names all five:
  #443's first builder missed the third, and that test fails with no line given.
- `pre-commit` is not on the shell's path: run
  `<main checkout>/.venv/Scripts/python.exe -m pre_commit run --from-ref
  origin/main --to-ref HEAD` in a subshell in the builder's worktree, or, from the state
  worktree after a fetch, with `--to-ref origin/<the builder's branch>`.
- A clean export for the plugin test: `git archive` of the head's
  `plugins/owner-queue` into the scratchpad, then `claude plugin test` on
  that folder. For the check that new tests fail on older code, put the old
  `register.tsx` into a second export (PR #415).
- `closeout.py`, `dispatch.ps1` (with `-Project <main checkout>`) and `reproof.py` run from
  the state worktree as they are. A whole plugin test run takes about 25 to 40 seconds; to
  look into one test file, delete the other test files in a scratch export (about 10).
- A message to a busy session is read only at its next step. PRs #446 and #440
  merged six seconds apart that way (pull/440 issuecomment-8043366299): when the
  general manager has a Green PR of its own in line, settle the order first.
- At the start, the general manager's state file and the app's session list are
  not needed: the peers' ids stand above. Of the issues, `gh issue list --label
  lane:owner-queue` lists this lane's.
- Which mod a session runs: compare its process's `startedAt` in
  `claude agents --json` with the live clone's pull in `git reflog`. A process keeps
  the mod it loaded. Whether a clear or a reset starts a new process differs: one of
  2026-12-24 seemed to keep it (issues/439 issuecomment-8044081643), two of 2026-12-26
  did not (issues/443 issuecomment-8093316060). Look each time.
- A count over transcripts prints counts only. A listing of the mod's `sessions`
  folder is one row per session, and it is long.
- A builder's pytest `--basetemp` never goes under its worktree: the drift tests
  leave a broken link there, and `closeout.py` then refuses
  (seen on `t351-claim`; its record was not looked up on 2026-12-25).
- Builders stay refused `git commit --amend`, by Ben's button of 2026-12-23
  (pull/372 issuecomment-7998094976).
