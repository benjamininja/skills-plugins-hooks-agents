# MANAGER: state-back of the builder manager session

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in `PROJECT-RULES.md`;
this file is state. History is git's.

## Current

### Saved

2026-12-23, by session 2de35077-a053-4566-b786-6db72bf8ee49, named
**tools-builder-manager**. Compacts since the last clear: 0. Ben
invoked `session-dispatch` in this session on 2026-12-23; after a clear
he invokes it again. The peers have the new queue id.
Saved at a prep for **a clear**, at 200,751 tokens, on the Tools
planner's message; no new work is taken before it. Ben answers in the
planner's chat how the clear is run (issues/391 issuecomment-7992881865).
Sizes: this block 144 lines, 7216 bytes (budget 300 / 18,000).

`origin/main`, the main checkout and the live clone are level at
`505169e` (session-dispatch plugin 0.8.1). Start check (role file,
Start 7): the setup file and the interpreter are present; the hand-over
is recorded (issues/228 issuecomment-7017901725).

### Next

1. **PR #372** (#111, high) at `b7a75b5`: re-proof in progress
   (the PR's newest comment by this role). CI and hygiene pass; the
   builder is idle, its turn ended. Two cold review passes at high and
   `tools/reproof.py` were started at 12:38Z. For each: if its result is
   on the PR, go on; if not, and it is no longer running, start it again
   at this head. A finished re-proof also leaves
   `result-372-b7a75b53b503.txt` beside the lock. The dynasty manager was
   told that this role holds the test line; the result on the PR frees it.
   Then: one merged list of findings and the round, the dynasty planner's
   read, Ben's merge word. After the merge: closeout of
   `t111-askplanner`; #334 and #395 stay held (#334 waits for #142, #395
   for #400's desktop check); the planner plans #295 again.
2. **#400** (medium): builder `t400-clearhook` is running, on Ben's go
   (issues/400 issuecomment-7992571881). Its brief was given before
   issues/391 issuecomment-7992881865, which says a start line sent by a
   planner arrives wrapped, so `Act as the` may not start the message;
   whether the brief gains a line is the planner's. On its report:
   one review at high (two if 600 lines or more), hygiene, Ben's merge
   word (it adds a hook). After its merge: the desktop check in the
   ticket's Proof.
3. The version line in session-dispatch's `plugin.json`: of #372 and
   #400, the second to merge bumps again.
4. **After #372 merges:** #142 (medium, next on the mod's file, Ben's
   go; issues/142 issuecomment-7992536192), #374 (low, trial of #300;
   shares the mod's README and version line), #353 (low; its PR changes
   gate text and the session-dispatch version line, and the dynasty
   planner reads its head), #392 (medium, Ben's go; one writer on the
   mod).
5. **Ben's go still to ask, medium or gate text:** #380 (brief at
   issues/380 issuecomment-7260678626; dry run passed on 2026-12-20),
   #388, #389 (low, but its dispatch keeps Ben's go; its first real
   `--apply` against GitHub keeps his word too).
6. **#289's timing table,** owed by this role before #368: twenty runs
   each, median and worst, as listed at issues/289
   issuecomment-7258662792; at a time when no builder is testing. Then
   **#368** (medium, venv light; Ben's go is on it).
7. **#363:** the trial line is in 10 of 10 briefs, and #372's builder has
   ended its round. Post the count on #363: how many ended the turn at
   the review, how many reports came back thin.
8. **Next closeout:** the branch sweep runs without asking (issues/378
   issuecomment-7992572492). The planner releases its two merged
   worktrees, `clear-default-391` (PR #397) and `trial-again-300`
   (PR #387): remove them by `closeout.py`, dry run first.
9. The line on the mod's file: #111 (PR #372), #142, #334, then #351's
   build; after them #262's mod half, #350, #185, #343, #344, #347.
10. #240's live check. #366 is the planner's text PR, no dispatch.

### Waiting

- On Ben: nothing. The queue is empty; the #204 bot check was withdrawn
  by the planner (issues/204 issuecomment-7992246836).
- Coming later for Ben: the merge words for #372 and #400; the goes of
  Next 4 and 5.
- On the planner: #295's new plan; the reviewer-limits text (issues/363
  issuecomment-7259067509). Until that merges, a ticket read by a
  reviewer is recorded as a stray and holds no merge.
- Background tasks, started 12:38Z: two `pr-code-reviewer` passes on
  PR #372, and `tools/reproof.py 372` at `b7a75b5` (up to about 80
  minutes). A clear may stop all three.

### In flight

| Builder | Session | Ticket | Tier | From |
|---|---|---|---|---|
| `t111-askplanner` | 0105a444-5cf9-400d-970b-88bd3f5affc5 | #111 (PR #372) | high | `2c0e460` |
| `t400-clearhook` | 35130232-0ced-4fa3-82e8-6761906a0442 | #400 | medium | `505169e` |

| PR | Ticket | Head | Gate it waits at |
|---|---|---|---|
| #372 | #111 | `b7a75b5` | reviews and re-proof running |

PR #399 (#373) is merged and its builder closed out.

Worktrees (`closeout.py --list`, 2026-12-23): merged and still there 2,
locked 2 (the two builders), refused for another reason 2 (the state
branches). Loose branches: 0 after the sweep.

**Second-trial dispatches of #300,** 2026-12-21 to 2027-01-04: #373
(2026-12-23). None went wrong so far. The first trial's list and count
are at issues/300 issuecomment-7914307505.

### Peers

Found by title in the app's session list at the send (issues/356
issuecomment-7259643554): tools-planner, dff-planner,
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
  PR #399's full review at low, 53,931 (one pass, not in the count).
- PR #386's F1 is read: the first scheduled `vendor-check` run on Python
  3.15 passed on 2026-12-21 (run 50905770485).

### Decided since the last merged state PR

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
