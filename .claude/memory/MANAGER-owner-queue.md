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

2026-12-23, by session 24454e4b-01d3-4298-b6aa-e88ceae9df3c, named
**tools-owner-queue-manager**. Compacts since the last clear: 0. Saved at
the prep for a clear, on the context alarm (past 215K tokens). Ben invoked
`session-dispatch` here; after the clear he types it again. Sizes: this
block 108 lines, 4984 bytes (budget 300 / 18,000); the read list 29055 bytes,
`CLAUDE.md` and the role file not counted.

`origin/main`, the main checkout and the live clone are level at `cf60e83`
(PR #372), and `main`'s CI there is green (run 51367702314). Start check
(role file, Start 7): all of it holds but the command, which a clear takes
away.

### Next

1. **#374** (low): builder `t374-placeholder` is running (record: issues/374
   issuecomment-7998356154). **Look first** at the PR list and that builder;
   its message may not have arrived across the clear. Its PR changes a
   plugin: code review, CI, the plugin test on a head that holds `main`,
   `check-in-hygiene`, the catalog check, then Ben's merge word by button.
   No full local run ("CI for good", issues/368 issuecomment-7997624638).
2. **#142** (medium): next on `register.tsx`. Ask Ben for the go by button,
   then dispatch as `t142-writeguard`; the brief is whole at issues/142
   issuecomment-7998356177 (write it to a file again, with no quote marks
   `>`; dry run first). It stops after its find-out: send the finding to
   tools-planner for the ruling, then relay the ruling's link to the
   builder.
3. **#392** (medium, Profile none, venv light), after #142 and before #351
   (issues/407 issuecomment-7996910998).
4. **#351's build** (high; brief issues/351 issuecomment-7256996313, as
   corrected in issuecomment-7992535504 and issuecomment-7993602965); its PR
   also closes #354, #225 and #345. Then **#262**'s half in the mod.
5. **#334, #350, #185, #343, #344, #347,** in that order; all but #185
   carry `held`.
6. **#111 stays open** for Ben's one live press of Bring to chat
   (issues/111 issuecomment-7998118394). The mod loads at a session's
   launch, so both the session with the pane and the one that receives must
   be launched after 2026-12-23 15:25 UTC; the pane's last line then says
   0.13.0. It also needs an open entry; the queue is empty now. When both
   hold, give Ben the step by a queue entry or here. The result also answers
   F19 of #411.
7. **`/owner role planner`,** typed by Ben in tools-planner's and
   dff-planner's chats once each runs mod 0.13.0, and again after each clear
   until #351.
8. Not ordered: #411 (the ten advisories of PR #372; the planner is asked
   for a tier and a place), #147, #202, #226, #229, #234. #395 closes if
   #400's hook passes its desktop check, which tools-builder-manager makes.
9. **The next prep is at 215K tokens,** cleared by 250K.

### Waiting

- On Ben: nothing in the queue. The go for #142 is asked after the clear.
- On the builder: #374's PR.
- On the planner: the rule text for "CI for good" and #368's future
  (issues/368 issuecomment-7997624638); #411's tier and place; #295 planned
  again. All sent on 2026-12-23.
- tools-builder-manager was told the merge line is free. Its PR #412 (#353)
  is open; it says so before it merges.

### In flight

| Builder | Session | Ticket | Tier | From |
|---|---|---|---|---|
| `t374-placeholder` | 499af2d5-8f26-4fef-9743-3a2f22d51405 | #374 | low, cap 30 | `cf60e83` |

No PR of the lane is open. `t111-askplanner` is closed out (worktree, branch
and session removed).

Worktrees (`closeout.py --list`, 2026-12-23): merged and still there 0,
locked 3 (running builders, one of them the lane's), refused for another
reason 4 (three state branches and the planner's `lanes-401`). Loose
branches: 0.

**Second-trial dispatches of #300** by this manager: #374 (2026-12-23), not
finished.

### Peers

Found by title in the app's session list at the send:
tools-builder-manager (the general manager; it alone writes the queue
file; queue id 28056c53-3643-4be2-8673-5809a4bad9ae), tools-planner,
dff-planner, dff-builder-manager, personal-assistant,
recovery-and-research. After the clear, send tools-builder-manager and
tools-planner this session's new queue id.

### Reads and checks due

- Before each merge `main`'s last finished run; after it, CI on `main`'s
  new commit.
- Free memory before each dispatch: 9.1 GB after #374's start, floor 7 GB.
  One full test run on the machine at a time.
- 2027-01-04: the second trial of #300 ends.

### Decided since the last merged state PR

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
- The lane's files: `plugins/owner-queue/` and its tests. Every other
  file is the general manager's.
- The mod's version stands in three places: `plugin.json`, `VERSION` in
  `register.tsx`, and its assertion in `answer.test.ts`.
