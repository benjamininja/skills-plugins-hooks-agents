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

2026-12-25, 14:19 UTC, by session 75e6c9cd-79af-4eee-8c24-b4882e25fde4, named
**tools-owner-queue-manager**. Kept current in mid-work, **not prepared**. Compacts
since the last clear: 0.
**`session-dispatch`:** Ben typed it in this chat on 2026-12-25.
**Role in the mod:** manager, with this state branch, claimed by the start line Ben
typed.
Sizes: this block 123 lines, 6650 bytes (budget 300 / 18,000).

`main`, the main checkout and the live clone all stood at `cea6811` when read today.

### Next

The order is #407's (issues/407 issuecomment-8037840823, issuecomment-8039877933,
issuecomment-8066855403, issuecomment-8067181641).

1. **#411, PR #458** (medium, mod 0.17.0), head `fa00023`. F1, F2 and F4 of the review are
   closed. A cold second pass (the PR is past 600 lines) found F6 and F7, both blocking,
   both upheld, both new against `main`: an answer can be staged on the wrong entry. So
   the PR goes back (pull/458 issuecomment-8068476438). CI, the hygiene hook and the
   re-proof (253) were green at this head.
2. **The planner's ruling on the design** is waited for: a header of its own for each
   request (`d1 k3f`), or another way. It comes first at the planner's next start. Next
   action then: send it to `t411-bring`, which waits and changes nothing. After its
   push: a fresh reviewer, CI, the hygiene hook, `tools/reproof.py`, then Ben's merge
   word. After the merge: closeout, both pulls, and a live look at two presses on one
   entry. The planner's read at `feffb8e` was no breach (pull/458
   issuecomment-8068213554); a new way of matching goes back to it.
3. **#229 and #455, one brief, one PR, medium,** right after #411's merge, on Ben's
   button (issues/407 issuecomment-8067181641). The brief is the draft in issues/455
   issuecomment-8067425299 with the planner's three additions (issuecomment-8067690809)
   and the card names as its first item (issuecomment-8067884588; the cause and the
   tests: issuecomment-8067630642). Next action: read the line facts again on `main`
   after the merge, write the brief out, dispatch.
4. **#443's part two** (medium, on Ben's go in issues/443 issuecomment-8043272632), by
   a fresh builder, after the live run and item 3's merges. F11 is decided: a sent line
   gives a role only when the role is free (issues/443 issuecomment-8067226317). Next
   action then: write its brief from that comment and issuecomment-8046806262, with the
   version one higher than `main`'s, and dispatch it. One builder at a time writes
   `register.tsx`. The live run needs a planner's reset of a manager whose chat Ben
   leaves alone; the order of the events is known in part (issues/443, last comment).
5. **#343** (held): Ben's one choice comes first, and the planner asks it by button.
   Two leftovers of PR #415 are on it (issuecomment-8002569138).
6. **#438 with #334 and #448,** one brief (all held). The rulings on #438 are in
   issues/438 issuecomment-8037457489. #334's `Held:` line still names an older order.
7. **#350, #185, #344, #347** (all held but #185). Before #185's brief: its three
   questions of 2026-11-14. **#262**'s half in the mod stood before these four.
   Nothing of it is built until #405's record stands, and then it may close
   (issues/262 issuecomment-8041200108).
8. Not ordered: #147, #202, #226, #234. A finding for #234's step 1 is on it
   (issuecomment-8038812665).

### Waiting

- On Ben: nothing. This session has no entry in the queue.
- Coming for Ben, asked by the planner: the choice of #343.
- On the planner: the ruling on PR #458's header (item 2 of Next). Its chat waits for
  Ben's clear and start.
- On the planner: the rule text for "CI for good", Ben's answer of 2026-12-23
  (issues/368 issuecomment-7997624638), which goes in #404's text PR (issues/404
  issuecomment-8006595680). `PROJECT-RULES.md` still holds the old lines.

### In flight

- `t411-bring`, ticket #411, session d7bb4857-d708-4ece-944e-736cdc348c26, on branch
  `worktree-t411-bring`: PR #458 at `fa00023`, idle, waiting for the ruling.

**Second trial of #300** (its ticket is closed, the trial runs to 2027-01-04): this
manager dispatched one ticket without Ben's word, #374, merged as PR #413. Nothing
went wrong.

### Peers

The app's session ids, which a clear does not change; `SendMessage` takes them. All
were read in the app on 2026-12-24 at 20:04 UTC:

- tools-planner: local_067af4c2-4976-499b-9490-ff0135bdfd03 (this manager's
  planner)
- tools-builder-manager: local_16fb63ef-dbeb-445a-8e53-894900befbd4 (the general
  manager; it alone writes the queue file; its queue id since then is
  870fe17e-fc73-42cb-8487-dc52105460cd, and a clear renews it)
- dff-planner: local_2b9a633e-4b20-432e-9ad2-7c13190f1f54
- dff-builder-manager: local_fd87506e-7690-4e1f-ae83-0d6c84f5b025
- dff-etl-manager: local_8fe6efef-9e47-4026-9cf5-86c94975fbf0
- dff-app-manager: local_ea34bdb7-4f5c-4dca-bdd1-8291d74466dc
- personal-assistant: local_28031f8d-7a44-45fd-be03-942abadaed2a
- this session: local_cebbdac0-e37f-4974-91ef-046c7178ad30

### Reads and checks due

- Until #447 is in (low, the general manager's lane): a plugin test that fails in
  `tools/reproof.py` is run again by hand with its whole output kept, so that it gets
  a name.
- At the first clear or reset with an open queue entry of this session: was its
  `Session:` line re-keyed? It is the one part of #351's live check not seen yet
  (issues/351 issuecomment-8038046385). No entry is open now.
- With #411: the staging of the pop-up's answer is still unseen live (issues/411
  issuecomment-7999515654).
- At the next check-in with Ben: the first state PR of this branch. None was ever
  opened.
- 2027-01-04: the second trial of #300 ends.

### Decided since the last merged state PR

The list was trimmed on 2026-12-24. The older lines are on their tickets, and the last
full list is at `7b3933f` of this branch. Decided since:

- 2026-12-25, the planner: #229, #455 and the card names are one brief (issues/455
  issuecomment-8067690809, issuecomment-8067884588).
- 2026-12-25, Ben by button here: #229 and #455 come right after #411 (issues/407
  issuecomment-8067181641).
- 2026-12-25, Ben by button here: #411 is built before #443's live run (issues/407
  issuecomment-8066855403).
- 2026-12-24, Ben by button here: PR #450 merged at `0fdfa10` (`28391c8`; pull/450
  issuecomment-8046563944).
- 2026-12-24, Ben in the pane: no new rule on `git restore`; a brief asks for the new
  tests first, seen to fail (issues/443 issuecomment-8045874709).
- 2026-12-24, this manager: PR #450's review round is over, F1 closed (pull/450
  issuecomment-8046075182).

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
- A builder's pytest `--basetemp` never goes under its worktree: the drift tests
  leave a broken link there, and `closeout.py` then refuses (seen on `t351-claim`).
- Builders stay refused `git commit --amend`, by Ben's button of 2026-12-23
  (pull/372 issuecomment-7998094976).
