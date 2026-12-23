# MANAGER: state-back of the builder manager session

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in `PROJECT-RULES.md`;
this file is state. History is git's.

## Current

### Saved

2026-12-23, by session f03ff23f-be77-4a05-8c5f-80b6fdc83a26, named
**tools-builder-manager**. Compacts since the last clear: 0. Ben
invoked `session-dispatch` in this session on 2026-12-23, after the
clear; after the next clear he invokes it again. dff-planner and
dff-builder-manager have this queue id by message, tools-planner by this
session's report. Saved 07:35 local time at a prep for **a clear**.
Sizes: this block 184 lines, 9803 bytes (budget 300 / 18,000); the read
list 39679 bytes.

`origin/main`, the main checkout and the live clone are level at
`505169e` (session-dispatch plugin 0.8.1). Start check (role file,
Start 7): the setup file and the interpreter are present; the hand-over
is recorded (issues/228 issuecomment-7017901725).

### Next

1. **PR #372** (#111, high), head `0ff94d6`. CI, `check-in-hygiene`, the
   code review and the dynasty planner's read are all good there
   (pull/372 issuecomment-7993915452). The full `tools/reproof.py` run
   started 2026-12-23 at 07:07 local time outlived the clear; it was
   still going at 07:35. **Do this first:** look for its result, kept as
   `result-372-0ff94d693dd4.txt` beside its lock (its header names the
   folder). No result and no running `reproof.py`: run it again from the
   live clone, with no builder testing (#368). Then: post the result on the PR, send dff-builder-manager the
   end notice, and ask Ben for the merge word by button.
   After the merge:
   - the notice gives Ben `/owner role planner` to type in each planner's
     chat, now and after each clear until #351;
   - Ben makes one live press of Bring to chat; its result goes on #111
     before that closes (issuecomment-7993687967);
   - closeout of `t111-askplanner`; one ticket, `Tier: unset`, for the
     advisories worth later work (F13 to F22); the planner plans #295
     again; #334 and #395 stay held (#395 for #400's desktop check).

   If it needs another round, a fresh builder starts on its branch: the
   present one is near 190K tokens (the planner's report). A head changed
   only for a review finding needs no second planner read.
2. **PR #406** (#400, medium), head `223ce1c`: two cold passes gave one
   blocking finding, F1 (a compact does not clear the marks), upheld, and
   six advisories (pull/406 issuecomment-7994224293). The builder has it to
   answer once and was working on it at the save. Next: a fresh reviewer re-checks F1 only, then hygiene and
   one CI read at the new head, then Ben's merge word (it adds a hook).
   Hygiene passed at `223ce1c`. After its merge: reopen #400 if the PR
   closed it, and make the desktop check in the ticket's Proof, for a role
   session and a builder.
3. The version line in session-dispatch's `plugin.json`: #372 has 0.8.2,
   #406 has 0.9.0 (main 0.8.1). The second to merge takes `main` in, and
   its CI and the merge word are read again at the new head.
4. **After #372 merges:** #142 (medium, next on the mod's file, Ben's
   go; issues/142 issuecomment-7992536192), #374 (low, trial of #300;
   shares the mod's README and version line), #353 (low; its PR changes
   gate text and the session-dispatch version line, and the dynasty
   planner reads its head), #392 (medium, Ben's go; one writer on the
   mod).
5. **Next dispatches, Ben's go given:** #380 after #372 and #400 merge
   (issues/380 issuecomment-7993340071; brief at issuecomment-7260678626),
   then #389 after #380 (issues/389 issuecomment-7993340889; its first
   real sweep on GitHub keeps his word). **#388** (medium,
   venv light): Ben's go is given, to start when the full run on PR #372
   has ended (issues/388 issuecomment-7994459535); the brief is at
   issuecomment-7994395497. It parks twice for Ben: the `--apply` run, and
   which skills stay.
6. **#289's timing table,** owed by this role before #368: twenty runs
   each, median and worst, as listed at issues/289
   issuecomment-7258662792; at a time when no builder is testing. Then
   **#368** (medium, venv light; Ben's go is on it).
7. **#363:** the trial line is in 10 of 10 briefs. When #372's builder has
   ended, post the count on #363: how many ended the turn at the review,
   how many reports came back thin.
8. **Next closeout:** the branch sweep runs without asking (issues/378
   issuecomment-7992572492).
9. The line on the mod's file: #111 (PR #372), #142, #351's build, #262's
   mod half, then #334 (issues/351 issuecomment-7993602965); after them
   #350, #185, #343, #344, #347.
10. #240's live check. #366 is the planner's text PR, no dispatch.
11. **#402** (low, venv light): the body is in line with Ben's choice, and
    his go is given, to start when the full run on PR #372 has ended
    (issues/402 issuecomment-7993976725). It must merge before 2027-01-04.
    #403 is held until that day's figures. #404 and #405 are the
    planner's. The dry runs were good on 2026-12-23, as `t402-modelshape`
    (low) and `t388-intent` (medium). Write the prompt files again: #402's
    from its ticket, #388's from its brief; each with the line that the
    turn goes on after the security review, and that `check-in-hygiene`
    is the manager's.
12. **The next prep is at 215K tokens** (issues/405). At its end tell
    tools-planner "ready" with the pushed head: the first planner-run
    clear is tried on this session (result goes on #391). The rule text
    for it, #404, is not merged.

### Waiting

- On Ben: nothing in the queue. His two answers of 2026-12-23 are recorded
  on #400 (issuecomment-7993977506: the Node script stays refused) and on
  #402 (Next 11), and both entries are removed.
- Coming later for Ben: the merge words for #372 and #406.
- On the planner: #295's new plan; the
  reviewer-limits text (issues/363
  issuecomment-7259067509). Until that merges, a ticket read by a
  reviewer is recorded as a stray and holds no merge.
- On the two builders: each messages the manager by its name,
  tools-builder-manager. No idle notice is set on either, so after a
  clear read `claude agents --json`, PR #372 and #400 first.
- Background tasks: one, a wait for the end of the full
  `tools/reproof.py` run on PR #372 (Next 1). The run outlives a clear;
  the wait may not, so start it again on the running process.

### In flight

| Builder | Session | Ticket | Tier | From |
|---|---|---|---|---|
| `t111-askplanner` | 0105a444-5cf9-400d-970b-88bd3f5affc5 | #111 (PR #372) | high | `2c0e460` |
| `t400-clearhook` | 35130232-0ced-4fa3-82e8-6761906a0442 | #400 (PR #406) | medium | `505169e` |

| PR | Ticket | Head | Gate it waits at |
|---|---|---|---|
| #372 | #111 | `0ff94d6` | the full re-proof, then Ben's word |
| #406 | #400 | `223ce1c` | the builder's answer to F1, the re-check, CI and hygiene, then Ben's word |

PR #399 (#373) is merged and its builder closed out.

Worktrees (`closeout.py --list`, 2026-12-23, after the closeout below):
merged and still there 0, locked 2 (the two builders), refused for
another reason 2 (the state branches). Loose branches: 0.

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
  PR #399's full review at low, 53,931 (one pass, not in the count);
  PR #372's two passes, 145,842 and 137,215, and its re-check, 78,837;
  PR #406's two passes, 85,488 and 76,552.
- PR #386's F1 is read: the first scheduled `vendor-check` run on Python
  3.15 passed on 2026-12-21 (run 50905770485).

### Decided since the last merged state PR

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
