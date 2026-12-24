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

2026-12-24, 21:31 UTC, by session 029328e6-8abd-49f0-b7da-62f7ad7de29a, named
**tools-owner-queue-manager**. **Prepared** for its clear, at about 350K tokens.
Compacts since the last clear: 0. It went past its save to finish PR #450, on Ben's
word to finish the work in hand tonight, as the planner reported it.
**The evening pass** (issues/427 issuecomment-8044727734) was made twice: every line
at 20:08 UTC, and what had changed since then at this save, after PR #450's closeout.
Not checked: the Reference part, line by line.
**`session-dispatch`:** Ben typed it in this chat on 2026-12-24.
**Role in the mod:** manager, with this state branch, claimed by the start line Ben
typed. The mod's start line file holds that line whole.
Sizes: this block 118 lines, 6230 bytes (budget 300 / 18,000); the
read list 30706 bytes with it.

At this save `main`, the main checkout and the live clone stand at `28391c8`, and
CI on it passed. `closeout.py --list`: open PR 2, locked 1, refused for another
reason 3, every other count 0; loose branches, every count 0. Its sweep of GitHub,
dry run: left alone (state/ or held by a worktree) 5, every other count 0.

### Next

The order is #407's (issues/407 issuecomment-8037840823, issuecomment-8039877933).

1. **#443's live run.** Part one is merged and pulled (PR #450, mod 0.16.0). The
   planner's next reset of this chat is the case. Next action, in the first turn after
   it: read `events/<this session's id>.json` in the mod's folder of the live clone,
   check the claim, and post both on #443. The steps are in issues/443
   issuecomment-8046806262.
   - It shows something only if this chat's process started after the pull (21:23 UTC
     on 2026-12-24): a clear keeps the mod the process loaded (Reference). If it is
     older, the run waits for the next app start and the mod makes no claim at the
     reset.
2. **#443's part two** (medium, on Ben's go in issues/443 issuecomment-8043272632), by
   a fresh builder. It waits for the live run and for Ben's answer on F11, which the
   planner asks by button. Next action then: write its brief from issues/443
   issuecomment-8046806262, and dispatch it.
3. **#411** (medium, no profile, `venv: light`) comes after the live run. Ben's go is
   given (issues/411 issuecomment-8038474851). Next action: check its brief (issues/411
   issuecomment-8038831376) against `register.tsx` at `main`, since PRs #440 and #450
   changed that file, and add two things: the three places of the mod's version
   (Reference), and the new tests first, seen to fail before the change is written.
   One builder at a time writes that file, so it and part two never run together.
4. **#343** (held): Ben's one choice comes first, and the planner asks it by button.
   Two leftovers of PR #415 are on it (issuecomment-8002569138).
5. **#438 with #334 and #448,** one brief (all held). The rulings on #438 are in
   issues/438 issuecomment-8037457489. #334's `Held:` line still names an older order.
6. **#350, #185, #344, #347** (all held but #185). Before #185's brief: its three
   questions of 2026-11-14. **#262**'s half in the mod stood before these four.
   Nothing of it is built until #405's record stands, and then it may close
   (issues/262 issuecomment-8041200108).
7. Not ordered: #147, #202, #226, #229, #234. A finding for #234's step 1 is on it
   (issuecomment-8038812665).

### Waiting

- On Ben: nothing. This session has no entry in the queue.
- Coming for Ben, asked by the planner: who may give a role to a chat by a sent start
  line (F11, pull/450 issuecomment-8046054630), before part two's brief; and the
  choice of #343.
- On the planner: the rule text for "CI for good", Ben's answer of 2026-12-23
  (issues/368 issuecomment-7997624638), which goes in #404's text PR (issues/404
  issuecomment-8006595680). `PROJECT-RULES.md` still holds the old lines.

### In flight

Nothing: no builder and no open PR in this lane. Its one worktree is the state
branch's.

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
  ba9ff40c-b011-4a0a-a3c0-e97d11d50e7b, and a clear renews it)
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
