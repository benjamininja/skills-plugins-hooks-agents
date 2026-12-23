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

2026-12-23, by session 48c6f1f6-657c-493c-9ebb-5e264db7213c, named
**tools-owner-queue-manager**, after a clear. Compacts since the last
clear: 0. Ben has invoked `session-dispatch` here. Sizes: this block
117 lines, 5675 bytes (budget 300 / 18,000).

`origin/main`, the main checkout and the live clone were level at `d135029`
at the start; tools-builder-manager merges PR #418 and pulls after it.

### Next

1. **#142** (medium), PR #415 at `3e15b16`. The re-check left F1 and F2 open
   in four narrower cases, all true by the manager's read (pull/415
   issuecomment-8001117634, with the re-proof results so far). **First:** the
   planner's scope ruling, this PR or #343. If this PR: a brief, Ben's go by
   button, a fresh builder of the same `-Name`, then the new lines are read,
   not a new round. If #343: F1 and F2 are closed with that link. **Then:**
   the plugin test on a clean export (163 at `3e15b16`), hygiene, CI, the
   re-proof on the PR, Ben's merge word by button. The PR text still names
   `073845a` and fifteen tests. No full local run ("CI for good", issues/368
   issuecomment-7997624638). At closeout, two untracked scratch tests stand
   in the builder's worktree (probe142 and zz142); the closeout script
   refuses while they are there.
2. **#392** (medium, Profile none, venv light), after #142 and before #351
   (issues/407 issuecomment-7996910998).
3. **#351's build** (high; brief issues/351 issuecomment-7256996313, as
   corrected in issuecomment-7992535504 and issuecomment-7993602965); its PR
   also closes #354, #225 and #345. F15 and F22 of #411 moved here. Then
   **#411** (medium), then **#262**'s half in the mod (held).
4. **#334, #350, #185, #343, #344, #347,** in that order; all but #185
   carry `held`.
5. **`/owner role planner`:** registered for all three planners, read in the
   mod's store on 2026-12-23. Again after each clear, until #351.
6. Not ordered: #147, #202, #226, #229, #234. #395 closes if #400's hook
   passes its desktop check, which tools-builder-manager makes.
7. **The next prep is at 215K tokens,** cleared by 250K.

### Waiting

- On Ben: nothing. No queue entry and no open button of this lane.
- On the planner, asked on 2026-12-23: the scope of what is left of F1 and
  F2 (above). Also the rule text for "CI for good" and #368's future
  (issues/368 issuecomment-7997624638); #295 planned again.
- On `main`'s run after PR #418: no merge of PR #415 before it has passed
  (asked by tools-builder-manager, 2026-12-23).

### In flight

| Builder | Session | Ticket | Tier | From |
|---|---|---|---|---|
| `t142-writeguard` | dadf86f1-8afc-45cc-b9db-ef7de122ee7a | #142 | medium, cap 80, reached; idle; not closed out | `452953d` |

The first builder of that name (ded6b471-8021-4290-901e-724c52a3c162) was
stopped before the start; the worktree and the branch are the same.

PR #415 (#142) is open at `3e15b16`, waiting for the planner's scope ruling.

Worktrees (`closeout.py --list`, 2026-12-23): merged and still there 0,
locked 4 (running builders, one of them the lane's), refused for another
reason 4 (three state branches and the planner's `lanes-401`). Loose
branches: 0.

**Second-trial dispatches of #300** by this manager: #374 (2026-12-23),
merged as PR #413; nothing went wrong.

### Peers

Found by title in the app's session list at the send:
tools-builder-manager (the general manager; it alone writes the queue
file; queue id 6878ab64-6bcc-4223-ae90-72b6d019df3a), tools-planner,
dff-planner, dff-builder-manager, personal-assistant,
recovery-and-research. This session's new queue id went to tools-planner,
tools-builder-manager, dff-planner and dff-builder-manager on 2026-12-23.

### Reads and checks due

- Before each merge `main`'s last finished run; after it, CI on `main`'s
  new commit.
- Free memory before each dispatch: 11.2 GB after the round's start, floor 7 GB.
  One full test run on the machine at a time.
- 2027-01-04: the second trial of #300 ends.

### Decided since the last merged state PR

- 2026-12-23, the planner: F2 as built is accepted once a second Submit keeps
  the kept words; F6 and the wider F2 are the first items of #343 (pull/415
  issuecomment-8000929486).
- 2026-12-23, the planner: F6, no write replaces an `Answer:` line the pane
  has not shown Ben (pull/415 issuecomment-8000448772); not built in PR #415,
  so the first item of #343.
- 2026-12-23, Ben by button here: the go for the F1 and F2 round of PR #415
  with a fresh builder, not waiting for F6 (issues/142
  issuecomment-8000297539).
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
