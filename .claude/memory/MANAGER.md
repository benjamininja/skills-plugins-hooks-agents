# MANAGER: state-back of the builder manager session

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in `PROJECT-RULES.md`;
this file is state. History is git's.

## Current

### Saved

2026-12-23, by session bf00bd67-f089-46c6-a01c-b6d30117d4bd, named
**tools-builder-manager**, 08:47 local time, at a prep for **a clear**
Ben asked for. Compacts since the last clear: 0. After the clear Ben
invokes `session-dispatch` again (his word may carry over only once #404
is merged). The new queue id goes to dff-builder-manager, dff-planner and
tools-owner-queue-manager by message, and to tools-planner by the
session's report. Sizes: this block 160 lines, 8173 bytes (budget 300 /
18,000); the read list about 40,000 bytes.

`origin/main`, the main checkout and the live clone are level at
`9999fd7` (session-dispatch plugin 0.9.0). Start check (role file,
Start 7): the setup file and the interpreter are present; the hand-over
is recorded (issues/228 issuecomment-7017901725).

### Next

**The owner-queue lane is another manager's since 2026-12-23** (#407, on
Ben's words quoted there): PR #372 and every ticket labelled
`lane:owner-queue` belong to **tools-owner-queue-manager**. This manager
keeps the queue file and enters what that manager sends, and never
re-proves, merges or closes out the lane's PRs. #407 has the rules while
two managers work here: each tells the other in one line before a merge
or a closeout pull.

1. **CI on `main` at `9999fd7`** (PR #406's merge; run 51359093841) was
   still running at 08:45. Read it first: no merge until it is green; red
   is a revert PR and an Action for Ben.
2. **PR #408** (#402, low), head `98d709c`, opened 08:40; the builder's
   state-back is issues/402 issuecomment-7996692003. Next: one CI read,
   hygiene, one full review at `low` (`tools/usage.py` is code), the
   record on the PR. If it changes only `tools/` and `tests/`, it merges
   on Green with no word from Ben. Before 2027-01-04. #403 is held until
   that day's figures. Then closeout of `t402-modelshape`.
3. **PR #409** (#241, low), head `bae84f0`, by `t241-registry`, under the #300
   trial; state-back at issues/241 issuecomment-7996899861: its security
   review was a partial read, and it holds a question for the planner on
   the hook's prefix match. Next: CI read, hygiene, one full review at
   `low`, the planner's answer. Its PR changes `hooks/`, so it keeps Ben's word. The manager
   runs the hook once by hand at re-proof and posts the output. The
   builder may not edit the auditor's agent file: it posts the sentence it
   proposes, which goes to the planner.
4. **#400's desktop check** (the ticket is reopened; its Proof): each of
   the three events of the context alarm seen in one desktop role session,
   and in a builder. The hook loads only in a session started after the
   pull of 08:43, so a running session does not have it. Then
   the planner closes #395. PR #406 is merged and its builder closed out.
5. **#388** (medium): Ben names it a priority, but **no dispatch until the
   planner's line** on the route. His earlier go: issues/388
   issuecomment-7994459535. If the brief changes, write the prompt again.
6. **#380** after PR #372 merges (issues/380
   issuecomment-7993340071; brief at issuecomment-7260678626), then
   **#389** after #380 (issues/389 issuecomment-7993340889; its first real
   sweep on GitHub keeps Ben's word).
7. **#353** (low) after PR #372; its PR changes gate text and the version
   line, and the dynasty planner reads its head.
8. **#289's timing table,** before #368: twenty runs each, median and
   worst, as listed at issues/289 issuecomment-7258662792, with the two
   rows of issuecomment-7258695744; at a time when no builder is testing.
   Then **#368** (medium, venv light; Ben's go is on it). New evidence
   for it: PR #372's full run hit the 5400 s limit at about 74% on
   2026-12-23, no failure shown.
9. **#363:** the trial line is in 10 of 10 briefs. When #372's builder has
   ended, post the count on #363: how many ended the turn at the review,
   how many reports came back thin.
10. **Next closeout:** the branch sweep runs without asking (issues/378
   issuecomment-7992572492).
11. #240's live check. #366, #404 and #405 are the planner's.
12. **The next prep is at 215K tokens** (issues/405). At its end tell
    tools-planner "ready" with the pushed head: the first planner-run
    clear is tried on this session (result goes on #391).

### Waiting

- On Ben: nothing, in the queue or by button.
- On the planner: the route for #388 (Ben is choosing it there); the
  reviewer-limits text (issues/363 issuecomment-7259067509). Until that
  merges, a ticket read by a reviewer is recorded as a stray and holds no
  merge.
- On the builders: each messages the manager by its name,
  tools-builder-manager. #111's builder is the lane's: a message from it
  is passed on in one line.

### In flight

| Builder | Session | Ticket | Tier | From |
|---|---|---|---|---|
| `t402-modelshape` | 217d82ca-e784-491b-8962-dfa70c4d8f26 | #402 (PR #408) | low | `505169e` |
| `t241-registry` | f998c128-aa21-4bda-ba60-55be33858c8e | #241 (PR #409) | low | `9999fd7` |

| PR | Ticket | Head | Gate it waits at |
|---|---|---|---|
| #408 | #402 | `98d709c` | `main`'s CI, then the re-proof and the review |
| #409 | #241 | `bae84f0` | the re-proof, the review, then Ben's word |

PR #372 and `t111-askplanner` are the lane's.

Worktrees (`closeout.py --list`, 2026-12-23, 08:45): merged and still
there 0, no commit of its own 1 (`t241-registry`), open PR 1 (the
lane's), locked 2, refused for another reason 2 (the state branches).
Loose branches: 0.

**Second-trial dispatches of #300,** 2026-12-21 to 2027-01-04: #373 and
#241 (both 2026-12-23). None went wrong so far. The first trial's list
and count are at issues/300 issuecomment-7914307505.

### Peers

Found by title in the app's session list at the send (issues/356
issuecomment-7259643554): tools-planner,
tools-owner-queue-manager (the lane, #407; queue id
ef55fc6e-261d-4a94-86a4-24e66b44c6d3), dff-planner,
dff-builder-manager, dugout-standard-planner,
dugout-standard-app-manager, dugout-standard-docs-manager,
personal-assistant, recovery-and-research.

### Reads and checks due

- Before each merge `main`'s last finished run; after it, CI on `main`'s
  new commit.
- Hygiene: `pre_commit run check-in-hygiene --from-ref origin/main
  --to-ref HEAD` in a temporary detached worktree of the head;
  `pre-commit` 4.7.0 works on the rebuilt machine.
- Free memory before each dispatch (#380 builds the check).
- Reviewer tokens for #376's count: PR #397's document review, 91,107;
  PR #399's full review at low, 53,931 (one pass, not in the count);
  PR #372's two passes, 145,842 and 137,215, and its re-check, 78,837;
  PR #406's two passes, 85,488 and 76,552, and its re-check, 50,814.
- PR #386's F1 is read: the first scheduled `vendor-check` run on Python
  3.15 passed on 2026-12-21 (run 50905770485).

### Decided since the last merged state PR

- 2026-12-23, Ben by button here: PR #406 merged at `fad30df`
  (`9999fd7`), ahead of PR #372 (pull/406 issuecomment-7996743123).
- 2026-12-23, Ben by button here: the go for #388, after PR #372's full
  run (issues/388 issuecomment-7994459535).
- 2026-12-23, Ben in the pane: #402's go and its pattern; #400's Node
  script stays refused (records in Waiting and Next 11).
- 2026-12-23, Ben by button here, after the clear: the goes for #380 and
  #389 (Next 5); the planner's worktrees `clear-default-391` and
  `trial-again-300` removed with their branches (done by `closeout.py`).
- 2026-12-23, Ben by button here: the go for #400; the first branch
  sweep, and later ones without asking (records in Next 1 and 8).
- 2026-12-23, Ben by button here: PR #397 merged at `683d202`
  (`22da752`); PR #383 merged at `ad91351` (`e8d11a4`);
  PR #399's merge word at `f87775b`, after #383; the go for #372's
  round (issues/111, the manager's comment of that day).
- 2026-12-21, Ben by button here: PRs #387 (`92f5501`), #386
  (`545d934`), #381 (`99337a4`), #377 (`b29ac4e`) and #394 (`9033610`)
  merged; the goes for #385 (issues/385 issuecomment-7913099570) and
  #372's resume (issues/111 issuecomment-7917756182).
- 2026-11-29, Ben (#365): `tools/board.py` stays refused to builders;
  live board tests stay with the manager (issues/365
  issuecomment-7258856763).
- 2026-11-29, Ben (#340's entry): builders stay refused
  `git config user.email`.
- 2026-11-29, Ben (#359): the `web-fetch` subagent is an allowed route
  under two conditions (issues/359 issuecomment-7258054000).
- 2026-11-29, Ben (#363): the brief line and the stop check, in order
  (issues/363 issuecomment-7258333936).

## Reference

### Dispatch, as proven

- From the main checkout at its new path, with the dispatch script in
  the live clone's plugin folder: dry run, then `-Apply`, from
  PowerShell. Both #231 (medium) and #237 (low) started cleanly; setup
  makes the worktree's `.venv`.
- A brief must hold no file under `.claude/` (a builder's mode refuses
  the write) and no `pre-commit` proof line (no builder allow rule; the
  manager runs it). Told to the planner on #237.
- A brief's `Ticket: this issue` line is given as the ticket number in
  the prompt file.

### Lessons

- Never pipe the dispatch script with `2>&1` in PowerShell 5.1: git's
  progress line on stderr becomes an error, and the script stops after
  the worktree add. Check the half-made worktree, remove it if clean,
  and run again without the redirect.
- A builder's brief that merges another branch is refused: builders may
  merge only `origin/main`. Until #268 lands, a stacked builder waits for
  its base to merge.

- A re-proof that looks hung: check pytest's children
  (`Win32_Process` with `ParentProcessId=<pytest pid>`). New `bash.exe`
  children with fresh creation times mean the git-guardrails tests are
  still running; pytest's own CPU stays near zero while they do.

- The git-guardrails hook blocks a chained command that holds a push:
  one git command per call, and push with
  `git -C <worktree> push origin <branch>`.
- In Git Bash, `git show <branch>:<path>` needs `MSYS_NO_PATHCONV=1`,
  or the argument is rewritten into a Windows path.
- A reviewer runs read-only, so it may run during another manager's
  test line; only the full suite waits for the line.
- Run `dispatch.ps1` with no `2>&1`: in PowerShell 5.1 git's stderr
  line becomes an error and stops the script after the worktree step.
- In PowerShell 5.1, `claude agents --json | ConvertFrom-Json` gives one
  array object: unwrap with `ForEach-Object { $_ }` before filtering.
- A builder's idle notice can fire at a turn break while its test run
  goes on. To be woken at the run's end, run `Wait-Process` on the
  pytest process ids as a background command.
- A builder in dontAsk mode cannot use AskUserQuestion, Monitor or a
  memory probe; after a harness kill its Bash may be refused too. The
  manager reads its transcript and posts for it.
- Before a long full run, log memory (physical free, commit charge):
  Claude Code kills background runs when the machine is low.
- A builder that is no longer listed is followed up with
  `resume_plain.ps1`; it wakes with its saved options (settings, mode).
  A quiet transcript is not a stopped builder (it may sit in
  `gh pr checks --watch`): watch `claude agents` state instead.
- The re-proof runs the live clone's `reproof.py`, never a PR's copy:
  a change to the tool takes effect only after it merges and is pulled.
- Before `git worktree remove` on Windows, scan the worktree for
  reparse points: git follows a junction and deletes what it points
  to (#250 Part 1).
- A squash merge leaves `git cherry` listing the branch's commits as
  missing. Compare trees (`git diff origin/main <branch>`) and list the
  branch for Ben; the cherry rule is not met by a tree match alone.
- After a squash merge of a state PR, the state branch takes a merge
  of `origin/main`; the state file conflicts (add/add) and the
  branch's copy is kept.
- Peers: Tools-central-planner, dff-central-planner,
  dff-central-builder-manager. Find them with ListAgents by name; ids
  change at a relaunch.
- `resume_plain.ps1` on a builder that is still running in the
  background (idle) starts a copy session without the builders'
  settings, which is refused every tool. `claude stop <short id>` an
  idle builder first. Never `claude rm` a copy: rm removes the worktree.
- `claude rm <id>` removes a stopped builder's clean worktree and its
  branch when nothing is unpushed; a worktree locked by a session is
  removed that way, not by `git worktree remove`.
- The git-guardrails hook reads a `gh ... --body` text too: a comment
  that quotes a force branch delete is blocked. Post with `--body-file`.
- A full run took 26 minutes on 2026-11-24 (609 tests), not 59.
- A finding about deny rules goes to the planner; the rules live in
  Ben's settings files, which no session writes.
- Never `cd` (Bash) or `Set-Location` (PowerShell) into a builder
  worktree: the harness moves the session's working directory there.
  Use `git -C`, or run a script by its full path.
- Never add `2>&1` to a `dispatch.ps1` or other script call in Windows
  PowerShell 5.1: git writes progress to stderr, and the redirect turns
  it into an error that stops the script (2026-11-25, #251).
- A `.pth` or other file Python reads is written with `-Encoding ascii`
  in PowerShell 5.1; `utf8` adds a byte-order mark (#251).
