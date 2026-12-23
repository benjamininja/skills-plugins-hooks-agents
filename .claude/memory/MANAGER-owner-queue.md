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

2026-12-23, by session ef55fc6e-261d-4a94-86a4-24e66b44c6d3, named
**tools-owner-queue-manager**; the lane's first start. Compacts since
the last clear: 0. Saved in mid-work, not at a prep. **Ben has not typed
the `session-dispatch` command in this session yet:** until he has, this
manager only reads, writes this file and reports. After each clear he
types it again. Sizes: this block 115 lines, 5325 bytes
(budget 300 / 18,000); the read list 32849 bytes, `CLAUDE.md` and
the role file not counted.

`origin/main`, the main checkout and the live clone are level at
`9999fd7` (session-dispatch plugin 0.9.0, owner-queue 0.12.4). Start
check (role file, Start 7): the setup file and the interpreter are
present; the hand-over is recorded (issues/228 issuecomment-7017901725);
the command is what is missing.

### Next

1. **PR #372** (#111, high), head `0ff94d6`, **conflicts with `main`**
   since PR #406 merged: the session-dispatch version line only (0.9.0 on
   `main`, 0.8.2 here). The full run at `0ff94d6` was NOT GREEN by
   pytest's 5400 s limit, no failure shown; the plugin test passed, 144 of
   144 (pull/372 issuecomment-7996794893). In order:
   - the Tools planner's line on how the pytest item is proved at the new
     head. No second full run before it. A stand-in by CI narrows a proof
     Ben set, so it needs his word by button;
   - Ben's go by button for one short round: a fresh builder on the
     branch `worktree-t111-askplanner` (the first one was near 190K tokens
     and is no longer listed) takes `main` in and sets the version above
     0.9.0;
   - at the new head: CI, `check-in-hygiene`, the plugin test, the pytest
     item as answered. The dynasty planner needs no second read if only
     the version line moved (issuecomment-7993687967);
   - one line to tools-builder-manager, then Ben's merge word by button.
2. **After PR #372 merges:**
   - the closeout pull of the two checkouts, one manager at a time, with
     the notice before and both heads after to tools-builder-manager,
     dff-builder-manager and both planners. The notice gives Ben
     `/owner role planner` to type in each planner's chat, then and after
     each clear until #351;
   - Ben makes one live press of Bring to chat; its result goes on #111
     before that closes (issuecomment-7993687967);
   - closeout of `t111-askplanner`; what its builder's turn showed for
     #363 goes to tools-builder-manager, who keeps that ticket;
   - one ticket, `Tier: unset`, for the advisories worth later work (F13
     to F22 of the review);
   - tell the planner, who plans #295 again. #334 and #395 stay held.
3. **#142** (medium; its body has no `Profile:` or `venv:` line, so the
   planner is asked before the dispatch): next on `register.tsx`. The
   dispatch keeps Ben's go and the PR his merge word (issues/142
   issuecomment-7992536192). Its first step is a find-out the planner
   rules on.
4. **#351's build** (high; brief issues/351 issuecomment-7256996313, as
   corrected in issuecomment-7992535504 and issuecomment-7993602965); its PR
   also closes #354, #225 and #345. Then **#262**'s half in the mod.
5. **#334, #350, #185, #343, #344, #347,** in that order; all but #185
   carry `held`.
6. **Beside the line, after PR #372:** #374 (low, no hold: the second
   trial of #300 may cover it, so read its labels and body first) and
   #392 (medium). #392's brief names the pane's rendering and `VERSION` in
   `register.tsx`, so it is not free of the one-writer line: the planner
   is asked for its place.
7. Not ordered: #147, #202, #226, #229, #234. #395 closes if #400's hook
   passes its desktop check, which tools-builder-manager makes.
8. **The next prep is at 215K tokens,** cleared by 250K (this lane's
   first brief, from the planner).

### Waiting

- On Ben: the `session-dispatch` command in this chat. No queue entry is
  raised by this session.
- On the planner: the pytest item for PR #372, #392's place, and #142's
  `Profile:` and `venv:` lines (Next 1, 6 and 3).
- Coming later for Ben: the go for PR #372's round, its merge word, the go
  for #142.

### In flight

No builder of the lane is running.

| PR | Ticket | Head | Gate it waits at |
|---|---|---|---|
| #372 | #111 | `0ff94d6` | takes `main` in, then Green at the new head, then Ben's word |

Worktrees of the lane: `t111-askplanner` (its builder is no longer
listed) and this state branch's own. The count of all worktrees is in the
general manager's file.

**Second-trial dispatches of #300** by this manager: none.

### Peers

Found by title in the app's session list at the send:
tools-builder-manager (the general manager; it alone writes the queue
file), tools-planner, dff-planner, dff-builder-manager,
personal-assistant, recovery-and-research.

### Reads and checks due

- `main`'s run on `9999fd7` (51359093841) was in progress at 14:45 UTC on
  2026-12-23: read it before any merge.
- Before each merge `main`'s last finished run; after it, CI on `main`'s
  new commit.
- Free memory before each dispatch: 10.2 GB at this start, floor 7 GB.
  One full test run on the machine at a time.
- 2027-01-04: the second trial of #300 ends.

### Decided since the last merged state PR

- 2026-12-23, Ben in the planner's chat: a manager of its own for this
  lane (#407).

## Reference

- How to dispatch, re-prove and close out, as proven, and the lessons:
  the Reference part of `MANAGER.md` on
  `state/tools-central-builder-manager`. Read it when a step needs it.
- The write guard lets this session write its state worktree only after
  `EnterWorktree` with that worktree's path. A worktree made by
  `git worktree add` alone is refused.
- The lane's files: `plugins/owner-queue/` and its tests. Every other
  file is the general manager's.
- The mod's version stands in three places: `plugin.json`, `VERSION` in
  `register.tsx`, and its assertion in `answer.test.ts`.
