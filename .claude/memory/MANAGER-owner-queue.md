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
the last clear: 0. Saved at the prep for a clear, asked by Ben. He
invoked `session-dispatch` here on 2026-12-23; after the clear he
types it again. Sizes: this block 121 lines, 5827 bytes
(budget 300 / 18,000); the read list 33351 bytes, `CLAUDE.md` and
the role file not counted.

`origin/main` is at `ccd5d23` (PR #409). tools-builder-manager pulls the
main checkout and the live clone to it and sends the heads; read both
before any dispatch. Start check (role file, Start 7): all of it holds
but the command, which a clear takes away; the hand-over is recorded
(issues/228 issuecomment-7017901725).

### Next

1. **PR #372** (#111, high): next to merge. Where it stands: pull/372
   issuecomment-7997647212. Builder `t111-askplanner` was asked to take
   `main` in at `ccd5d23` and to message this session's name with the new
   head and CI. **Look first** at the PR's head, its CI and that builder;
   no message may have arrived across the clear. Then, at the head that
   holds `main`'s newest commit:
   - one read of CI and the merge state; `main`'s run on `ccd5d23` green;
   - the PR's diff against `main` is the one at `0ff94d6`, but for the
     session-dispatch version line (0.9.1). If so, the review and the
     planner's read stand;
   - `check-in-hygiene` over `origin/main..HEAD` in a detached worktree of
     the head, `claude plugin test plugins/owner-queue`, the catalog
     check. **No full local run:** Ben, "CI for good" (issues/368
     issuecomment-7997624638);
   - post it on the PR, send tools-builder-manager one line, and ask Ben
     for the merge word by button at that head.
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
     to F22, pull/372 issuecomment-7993006834);
   - tell the planner, who plans #295 again. #334 and #395 stay held.
3. **#142** (medium, Profile none, venv light): next on `register.tsx`.
   The dispatch keeps Ben's go and the PR his merge word (issues/142
   issuecomment-7992536192). Its first step is a find-out the planner
   rules on. Then **#392** (medium, Profile none, venv light), placed
   before #351 by the planner (issues/407 issuecomment-7996910998).
4. **#351's build** (high; brief issues/351 issuecomment-7256996313, as
   corrected in issuecomment-7992535504 and issuecomment-7993602965); its PR
   also closes #354, #225 and #345. Then **#262**'s half in the mod.
5. **#334, #350, #185, #343, #344, #347,** in that order; all but #185
   carry `held`.
6. **The rule text for "CI for good"** is the Tools planner's: asked on
   #368 (issuecomment-7997624638), with whether #368 is still worth
   building. Read there for its answer.
7. **Beside the line, after PR #372:** #374 (low, no hold: the second
   trial of #300 may cover it, so read its labels and body first).
8. Not ordered: #147, #202, #226, #229, #234. #395 closes if #400's hook
   passes its desktop check, which tools-builder-manager makes.
9. **The next prep is at 215K tokens,** cleared by 250K (this lane's
   first brief, from the planner).

### Waiting

- On Ben: nothing. The merge word for PR #372 is coming later, at its
  final head, and so is the go for #142. No queue entry is raised by this
  session.
- On the builder: PR #372's head that holds `ccd5d23`.
- On tools-builder-manager: the heads of both checkouts after PR #409.
  Until they arrive the lane merges and pulls nothing. It was asked to
  merge nothing more until PR #372 is in, and not to dispatch #368 before
  the planner's answer; it has not confirmed either.
- On the planner: Next 6.

### In flight

| Builder | Session | Ticket | Tier | From |
|---|---|---|---|---|
| `t111-askplanner` | 2cdf3f09-7f78-4cfc-92dc-c84905e8ef5c | #111 (PR #372) | high, cap 40 | `0ff94d6` |

| PR | Ticket | Head | Gate it waits at |
|---|---|---|---|
| #372 | #111 | `608fc03` (holds `cfccafe`) | takes `ccd5d23` in, then Green there, then Ben's word |

Worktrees of the lane: `t111-askplanner` and this state branch's own. The
count of all worktrees is in the general manager's file.

**Second-trial dispatches of #300** by this manager: none.

### Peers

Found by title in the app's session list at the send:
tools-builder-manager (the general manager; it alone writes the queue
file; queue id 52730c8f-3c7c-4632-8812-04b1094cce34), tools-planner, dff-planner, dff-builder-manager,
personal-assistant, recovery-and-research. After the clear, send
tools-builder-manager and tools-planner this session's new queue id.

### Reads and checks due

- Before each merge `main`'s last finished run; after it, CI on `main`'s
  new commit.
- Free memory before each dispatch: 10.2 GB at this start, floor 7 GB.
  One full test run on the machine at a time.
- 2027-01-04: the second trial of #300 ends.

### Decided since the last merged state PR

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
