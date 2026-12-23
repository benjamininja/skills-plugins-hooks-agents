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

2026-12-23, by session db1990f3-e59e-4b90-bdef-d5f634443d29, named
**tools-owner-queue-manager**. Compacts since the last clear: 0. Saved at
the prep for a clear, on the context alarm (215K tokens). Ben invoked
`session-dispatch` here; after the clear he types it again. Sizes: this
block 110 lines, 5215 bytes (budget 300 / 18,000); the read list was 29055
bytes on 2026-12-23, not measured again.

`origin/main`, the main checkout and the live clone are level at `d135029`
(PR #413), and `main`'s CI there is green (run 51371552419). The start
check holds but for the command, which a clear takes away.

### Next

1. **#142** (medium): builder `t142-writeguard` posted its find-out and is
   idle, waiting (issues/142 issuecomment-7998793736; the manager's check of
   it: issuecomment-7998837717). Five points are with tools-planner since
   2026-12-23. **Look first** for the ruling on #142: its message may not
   have arrived across the clear. Then relay the ruling's link to the
   builder by SendMessage, or by `resume_plain.ps1` if it is not listed,
   and tell it that `main` is at mod 0.13.1. Its PR gets one full review at
   effort high, CI, the plugin test on a head that holds `main`,
   `check-in-hygiene`, and Ben's merge word by button. No full local run
   ("CI for good", issues/368 issuecomment-7997624638).
2. **#392** (medium, Profile none, venv light), after #142 and before #351
   (issues/407 issuecomment-7996910998).
3. **#351's build** (high; brief issues/351 issuecomment-7256996313, as
   corrected in issuecomment-7992535504 and issuecomment-7993602965); its PR
   also closes #354, #225 and #345. Then **#262**'s half in the mod.
4. **#334, #350, #185, #343, #344, #347,** in that order; all but #185
   carry `held`.
5. **#111 stays open** for Ben's one live press of Bring to chat
   (issues/111 issuecomment-7998118394). The mod loads at a session's
   launch, so both the session with the pane and the one that receives must
   be launched after 2026-12-23 15:25 UTC; the pane's last line then says
   0.13.0 (`register.tsx` is unchanged by PR #413). It also needs an open entry; the queue is empty now. When both
   hold, give Ben the step by a queue entry or here. The result also answers
   F19 of #411.
6. **`/owner role planner`,** typed by Ben in tools-planner's and
   dff-planner's chats once each runs mod 0.13.0, and again after each clear
   until #351.
7. Not ordered: #411 (the ten advisories of PR #372; the planner is asked
   for a tier and a place), #147, #202, #226, #229, #234. #395 closes if
   #400's hook passes its desktop check, which tools-builder-manager makes.
8. **The next prep is at 215K tokens,** cleared by 250K.

### Waiting

- On Ben: nothing in the queue, no open button.
- On the planner: the ruling on #142 (Next 1); the rule text for "CI for good" and #368's future
  (issues/368 issuecomment-7997624638); #411's tier and place; #295 planned
  again. All sent on 2026-12-23.
- Nothing on tools-builder-manager: it was told the pull line is free. Its
  PR #412 (#353) and any other PR outside the lane are its own; it says so
  before it merges.

### In flight

| Builder | Session | Ticket | Tier | From |
|---|---|---|---|---|
| `t142-writeguard` | ded6b471-8021-4290-901e-724c52a3c162 | #142 | medium, cap 80 | `cf60e83` |

No PR of the lane is open. `t374-placeholder` is closed out (worktree,
branch and session removed).

Worktrees (`closeout.py --list`, 2026-12-23): merged and still there 0,
locked 3 (running builders, one of them the lane's), refused for another
reason 4 (three state branches and the planner's `lanes-401`). Loose
branches: 0.

**Second-trial dispatches of #300** by this manager: #374 (2026-12-23),
merged as PR #413; nothing went wrong.

### Peers

Found by title in the app's session list at the send:
tools-builder-manager (the general manager; it alone writes the queue
file; queue id 28056c53-3643-4be2-8673-5809a4bad9ae), tools-planner,
dff-planner, dff-builder-manager, personal-assistant,
recovery-and-research. This session's queue id went to
tools-builder-manager, dff-planner and dff-builder-manager by message, and
to tools-planner by the session's report.

### Reads and checks due

- Before each merge `main`'s last finished run; after it, CI on `main`'s
  new commit.
- Free memory before each dispatch: 9.4 GB after #142's start, floor 7 GB.
  One full test run on the machine at a time.
- 2027-01-04: the second trial of #300 ends.

### Decided since the last merged state PR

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
- The lane's files: `plugins/owner-queue/` and its tests. Every other
  file is the general manager's.
- The mod's version stands in three places: `plugin.json`, `VERSION` in
  `register.tsx`, and its assertion in `answer.test.ts`.
