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

2026-12-23, by session 8a8e666d-2144-4858-97bc-2f3379474c42, named
**tools-owner-queue-manager**, at the prep for a clear, on the context
alarm (220K tokens). Compacts since the last clear: 0. Ben invoked
`session-dispatch` here; after the clear he types it again. Sizes: this block
120 lines, 5794 bytes (budget 300 / 18,000).

At this save `main`, the main checkout and the live clone stood level at
`efa9ba6` (PR #415), with `main`'s CI green there (run 51397921301).
tools-builder-manager was merging PR #419 and pulling right after, so read
the new heads first.

### Next

1. **#392** (medium, Profile none, venv light): **dispatch it.** Ben's go is
   given ("Start after merge", by button here on 2026-12-23) and recorded with
   the brief on issues/392 issuecomment-8002623101. Make the prompt file from
   the quoted brief there (take off the leading `> `; no double quote in it).
   Before it: `main` green, the main checkout level with `origin/main`, 7 GB
   of memory free (10.8 GB at 17:41 UTC). Dry run, then `-Apply`, proposed name
   `t392-options`. The builder stops after part 1, its plan; the Tools planner
   reads that plan, and the manager relays the read with its link. Then it
   builds. The PR keeps Ben's merge word.
2. **#351's build** (high; brief issues/351 issuecomment-7256996313, as
   corrected in issuecomment-7992535504 and issuecomment-7993602965); its PR
   also closes #354, #225 and #345. F15 and F22 of #411 moved here. Then
   **#411** (medium), then **#262**'s half in the mod (held).
3. **#334, #350, #185, #343, #344, #347,** in that order; all but #185
   carry `held`. Two narrow leftovers of PR #415 are on #343
   (issuecomment-8002569138), for its item 2.
4. **`/owner role planner`:** last read as registered for all three planners
   on 2026-12-23. tools-planner and dff-planner have been cleared since, so
   read the mod's store again. Again after each clear, until #351.
5. Not ordered: #147, #202, #226, #229, #234. #395 closes if #400's hook
   passes its desktop check, which tools-builder-manager makes.
6. **The next prep is at 215K tokens,** cleared by 250K.

### Waiting

- On Ben: nothing but the clear. No queue entry and no open button of this
  lane.
- On the planner: the rule text for "CI for good" and #368's future
  (issues/368 issuecomment-7997624638).

### In flight

No builder and no open PR of this lane. #142 is closed: PR #415 merged at
`c6597be` as `efa9ba6`, pulled to both checkouts, its worktree, local branch
and session removed. The remote branch `worktree-t142-writeguard` still
stands; remote branches of merged PRs are #389's sweep.

Worktrees (`closeout.py --list`, 2026-12-23, before that removal): merged and
still there 0, locked 3 (one was the lane's, now gone), refused for another
reason 4 (three state branches and the planner's `lanes-401`). Loose
branches: 0.

**Second-trial dispatches of #300** by this manager: #374 (2026-12-23),
merged as PR #413; nothing went wrong.

### Peers

Found by title in the app's session list at the send:
tools-builder-manager (the general manager; it alone writes the queue
file; queue id 9de5ef15-7045-42ad-9211-788d6997ec75), tools-planner,
dff-planner, dff-builder-manager, personal-assistant,
recovery-and-research. After the clear, send this session's new queue id to
the first four.

### Reads and checks due

- Before each merge `main`'s last finished run; after it, CI on `main`'s
  new commit.
- Free memory before each dispatch, floor 7 GB. One full test run on the
  machine at a time.
- 2027-01-04: the second trial of #300 ends.

### Decided since the last merged state PR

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
