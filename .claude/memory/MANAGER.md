# MANAGER: state-back of the builder manager session

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in `PROJECT-RULES.md`
(the table of checks and "Merging on Green" since #292); this file is
state.

## Current

### Saved

2026-12-21, by session 4535648e-21c4-4a75-8298-157876eba5e8, named
**tools-builder-manager**, at a boundary prep for **a clear**: PR #394
changed `session-rules`, `session-dispatch` and a role file, so a clear
is due; and Ben called End of Day (relayed by dff-planner, 2026-12-21).
**Overnight:** builder `t111-askplanner` (#372) may still run. At 16:10Z
it had merged `main` in locally (`adf13ef`, not pushed) and had the
Bring to chat edits open; Claude asked it to push at its next clean seam
and post a state-back on #111. After the clear: read its row
(`claude agents --json`), the branch head on `origin`, and #111's last
comment first. Compacts since the last clear: 1. After the clear Ben invokes
`session-dispatch` again. Queue: three Actions (#204 bot check, #391
backstop, B6 #217), raised by the Tools planner, Session
e3bd3d85-94b4-4c3f-abcb-f794077fbced. #324 is closed as done (PR #348).

**Read on 2026-12-21, at the prep:** `origin/main`, the main checkout
and the live clone level at `9033610` (plugin 0.8.0); `main`'s `test`
run at `9033610` in progress (run 50841945988: read it first). Open
PRs: #372 (builder `t111-askplanner` at work), #383 planner draft.

**Start check (role file, Start 7):** the setup file and the interpreter
are present; the hand-over is recorded (issues/228
issuecomment-7017901725). Ben invoked `session-dispatch` in this session
on 2026-12-21; the queue Action for it is removed.

### Next

**Done on 2026-12-21:** the read list; the peers (tools-planner,
dff-planner, dff-builder-manager) sent this session's name and queue id;
Ben invoked `session-dispatch`. #385 dispatched, PR #386 merged
(`545d934`), PR #381 merged (`99337a4`), builder closed out, both
checkouts at `99337a4`. PR #377 re-proved Green (pull/377 issuecomment-7917670174) and merged as
`b29ac4e` on Ben's word; both checkouts at `b29ac4e`; `main`'s run at
`b29ac4e` green (run 50837328625). **Next:** #372: Ben's go given
(issues/111 issuecomment-7917756182); builder `t111-askplanner`
dispatched; on its green report: new code review (high), `tools/reproof.py`,
the dynasty planner's read, Ben's merge word. Then #392.
PR #394 (#376, ADR-0015 Revision 3) merged as `9033610` on Ben's word
(pull/394 issuecomment-7918369183); worktree `review-394` removed. The
#372 review runs under Revision 3's rules (`references/code-review.md`):
read them before the packet.

The order is "After the rebuild" in the planner's state (R1 to R8).

1. **R1, 2026-12-20: this role's start, done.** The dispatch dry run on
   #380 (`t380-memcheck`, medium, brief at issues/380
   issuecomment-7260678626) passed: base `f21d444`, the light setup list
   (2 lines), the builders' settings file with 57 deny rules, no profile,
   mode `dontAsk`, the project on the owner's list. It changed nothing
   and started nothing. The dispatch itself waits for Ben's go.
2. **R2: the dynasty manager,** by dff-planner, after R1 passes. Nothing
   for this role but the peer message when it is open.
3. **R3, #385 (medium, Profile none, venv light, brief in its body):
   Python 3.15.** Filed 2026-12-21. Dry run passed (`t385-py315`, base
   `f21d444`); Ben's go by button, "Go, after release" (issues/385
   issuecomment-7913099570). The brief carries the #363 line (8 of 10).
   Released by the planner after Ben's #204 redo (issues/204
   issuecomment-7913489581). Dispatched as `t385-py315`; PR #386 merged
   as `545d934` on Ben's word; builder closed out. Review: no blocking,
   F1 advisory (pull/386 issuecomment-7915279560): read the first
   scheduled vendor-check run on 3.15. `tools/reproof.py` fails on this machine's Python
   3.15.3, so **no re-proof runs until its PR merges**. Ask Ben's go for
   the dispatch; the PR keeps Ben's word (a workflow file and the
   re-proof script).
4. **R4, before the first builder:** the rebuild lost both credentials
   of #204 (issues/204 issuecomment-7912287588). Ben, in the planner's
   chat: redo first. The planner gives Ben the steps and posts the check.
5. **R5, the open PRs:**
   - **PR #381** merged as `99337a4` on Ben's word, 2026-12-21. The
     sweep's first `--apply` run keeps his word; the loose remote branch
     `worktree-t385-py315` is one for it.
   - **PR #377** (#346) merged as `b29ac4e` on Ben's word, 2026-12-21
     (pull/377 issuecomment-7917689308).
   - **PR #372** (#111) at `3516fd2`: conflicts with `main` in two
     `plugin.json` version lines. Review clean at high (pull/372
     issuecomment-7259471059). A new dispatch on its pushed branch merges
     `main` in and bumps the version; then CI, hygiene, R3,
     `tools/reproof.py`, the dynasty planner's read, Ben's word. At its
     merge the planner lifts #334.
     **The resume brief also carries** Ben's button on #111
     (issuecomment-7916760041): the Ask planner button becomes **Bring
     to chat**, sent to the chat of the entry's `Session:` line, the
     planner's chat only when none is named or it is not running.
     Resuming keeps Ben's go (tier high).
   - **#295** is planned again by the planner. PR #384 is closed and its
     branch deleted, on Ben's answer (recorded on #295).
   - A new dispatch for #111, #346 or #378 works on the pushed branch;
     #346 and #378 need one only if their PRs need a change.
6. **R6: the second trial of #300 runs 2026-12-21 to 2027-01-04** (PR
   #387 merged as `92f5501` on Ben's word; issues/300
   issuecomment-7914573921). Low and haiku tickets that meet every
   condition of `session-dispatch`, "Before a dispatch", and are not
   held go without Ben's go; each is listed under In flight and named
   in the next report. Medium and up keep his go.
7. **R7, R8** are the planner's (#217; #376, then its text PR).
8. **After those, as of 2026-11-29:**
   - Lifted: #353 (low) and #380 (medium, Ben's go). Both change
     `session-rules`, so the second to merge takes `main` in. #374 (low;
     its hold waited on PR #352, merged).
   - **#289's timing table,** owed by this role before #368: twenty runs
     each, median and worst, as listed on #289.
   - **#368** (medium, venv light): after that table.
   - **#363:** the brief line of issues/363 issuecomment-7258333936 goes
     into the next ten briefs whose builder runs the review; 9 of 10 used (#385, #372).
   - The one-writer line on the mod's file: #111 (PR #372), #334, #351's
     build, #262's mod half, #350, #185, #343, #344, #347.
   - #240's live check; #373 (low, keeps Ben's word); #366 is the
     planner's text PR, no dispatch.
   - **#389** (low, filed 2026-12-21 on Ben's button "Extend the sweep"):
     `closeout.py --branches` also sweeps GitHub branches of merged PRs,
     never `state/*`. It changes `session-dispatch` text, so its dispatch
     keeps Ben's go despite the trial; its first real `--apply` against
     GitHub keeps Ben's word after merge.
   - **#391** (low): the planner writes its text PR; no dispatch.
   - **#392** (medium, owner-queue, filed 2026-12-21): the queue CLI
     refuses an unreadable Options line; the pane fails open. It builds
     after #377 and #372 (one writer on the mod); keeps Ben's go.

### Waiting

- On Ben: "Check the dynasty bot reads GitHub with its new token
  (#204)", Session e3bd3d85-94b4-4c3f-abcb-f794077fbced (the planner
  after its clear); "Set the auto-compact backstop to 300K (#391)",
  then "Track the five set-up files in dotclaude (#217 B6)", Session
  e3bd3d85-94b4-4c3f-abcb-f794077fbced. All raised by the planner.
- Coming later for Ben: the merge word for #372; the first `closeout.py --branches
  --apply` run.
- On the planner: #295's new plan;
  the reviewer-limits text (issues/363 issuecomment-7259067509). Until
  that merges, a ticket read by a reviewer is recorded as a stray and
  holds no merge.

### In flight

`t111-askplanner`, session 962397b5-c664-4fa3-8489-1092e4f425e7, ticket
#111 (PR #372), high, dispatched 2026-12-21 from `3516fd2`. No
background task.
`t385-py315` (#385) did not message the manager at its green report;
its state-back on #385 stands. #363 trial: it did not stop at the review.

| PR | Ticket | Head | Gate it waits at |
|---|---|---|---|
| #372 | #111 | `3516fd2` | builder `t111-askplanner` at work |
| #383 | planner state | draft | not for merge or re-proof |

Leftover worktrees (`closeout.py <main checkout> --list`, 2026-12-20):
merged and still there 0; open PR 1 (the planner's state worktree);
refused for another reason 1 (this role's own state worktree). None is a
builder's.

Second-trial dispatches of #300, 2026-12-21 to 2027-01-04: none yet.

First-trial dispatches of #300, 2026-11-28 to 2026-12-12: #307, #312, #319,
#325, #329, #331, #337, #324 (PR #348), #340 (PR #361), #342 (PR #362),
#349 (PR #352), #364 (PR #367), #346 (PR #377, merged `b29ac4e`). None outgrew its
tier or was reverted.

### Peers

Found by title in the app's session list at the send (issues/356
issuecomment-7259643554). Open on 2026-12-20: tools-planner (was
Tools-central-planner), dff-planner, dugout-standard-planner,
personal-assistant, recovery-and-research. Not back yet: the dynasty
builder manager and the Dugout Standard builder manager.

### Reads and checks due

- Before the first merge on this machine: `main`'s last finished run, and
  after each merge CI on `main`'s new commit.
- R3 merged; `tools/reproof.py` runs again: only for PRs
  touching `plugins/owner-queue/`; the run holds the machine lock and
  took 77 to 83 minutes before the rebuild, near its 5400 s limit
  (#368). A timeout with no failure goes to Ben by button.
- Hygiene: `pre_commit run check-in-hygiene --from-ref origin/main
  --to-ref HEAD` in a temporary detached worktree of the head. Check
  first that `pre-commit` is installed on the rebuilt machine.
- At the first builder after the rebuild: that the Stop hook runs (#363),
  and that the proofs in its brief are allowed by the builders' settings.
- Free memory before each dispatch (#380 builds the check).

### Decided since the last merged state PR

- 2026-12-21: PR #386 (`545d934`) and PR #381 (`99337a4`) merged on one
  button of Ben's here, in that order; `main` green after each.

- 2026-12-21: PR #387 merged on Ben's button in this chat (`92f5501`);
  both checkouts pulled to it.
- 2026-12-21, Ben by button here: #385's go, after the planner's release
  (issues/385 issuecomment-7913099570).
- 2026-12-21, Ben by button here: PR #377 merged at `7cd0767` (`b29ac4e`;
  pull/377 issuecomment-7917689308).
- 2026-12-21, Ben by button here: #372's resume go (issues/111
  issuecomment-7917756182); `t111-askplanner` dispatched.
- 2026-12-21, Ben by button here: PR #394 merged at `66408ef` (`9033610`;
  pull/394 issuecomment-7918369183).

- 2026-12-20, Ben in the planner's chat, by the planner's report: the
  managers come back first, tools and then dynasty; building starts on
  2026-12-21. It approves no dispatch and no merge.
- 2026-11-29: PR #369 merged on Ben's word (`d49e138`); PR #370 on Green
  (`e08795f`); PR #362, PR #375 and PR #352 on Ben's button (`770bcb6`,
  `0f12748`, `f21d444`); PR #361 and PR #367 on Green; PR #348 on Ben's
  word, where for that PR only CI's pytest stood in for the re-proof's.
- 2026-11-29, Ben (#365): `tools/board.py` stays refused to builders;
  live board tests stay with the manager (issues/365
  issuecomment-7258856763).
- 2026-11-29, Ben (#340's entry): builders stay refused
  `git config user.email`.
- 2026-11-29, Ben (#359): the `web-fetch` subagent is an allowed route
  under two conditions (issues/359 issuecomment-7258054000).
- 2026-11-29, Ben (#360): decided and built; `closeout.py` releases a
  stale lock (PR #375).
- 2026-11-29, Ben (#363): the brief line and the stop check, in order.
- 2026-11-29, Ben (#295): the design was approved (issues/295
  issuecomment-7257949311); PR #384 was closed later that day.
- 2026-11-29, Ben (#356): a peer is found by live lookup; state files
  hold names only.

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
