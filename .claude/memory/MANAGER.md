# MANAGER: state-back of the builder manager session

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in `PROJECT-RULES.md`;
this file is state. History is git's.

## Current

### Saved

2026-12-24, about 08:00 local time, by session
3a641822-5a2b-4a33-bfbb-b2eec6f2a89d, named **tools-builder-manager**,
at its prep for **a clear**, on Ben's question in the chat. Compacts since
the last clear: 0. After the clear Ben invokes `session-dispatch` again,
and the new queue id goes to dff-builder-manager, dff-planner,
tools-planner and tools-owner-queue-manager. No queue entry names this
session. Sizes: this block 215 lines and 11708 bytes (budget 300 / 18,000).

`origin/main`, the main checkout and the live clone are level at
`a116270` (PR #424; session-dispatch plugin 0.9.7). Start check (role
file, Start 7): all three points hold; the hand-over is recorded
(issues/228 issuecomment-7017901725).

### Next

**The owner-queue lane is another manager's since 2026-12-23** (#407):
every ticket labelled `lane:owner-queue` belongs to
**tools-owner-queue-manager**. This manager keeps the queue file and
enters what that manager sends, and never re-proves, merges or closes out
the lane's PRs. Each tells the other in one line before a merge or a
closeout pull (#407 has the rules).

0. **CI on `main` at `a116270`** was still running at this save (run
   51597414391). Read it first; red means a revert PR and an Action.
1. **#389's first real sweep of GitHub** (PR #424 is merged and closed
   out). Ask Ben by button, with a fresh dry run of `closeout.py <main
   checkout> --branches`: 105 remote branches read as merged at this save,
   2 kept with a reason, 9 left alone. Name N1 (pull/424
   issuecomment-8034860535) in the question. After the run post its count
   line on #389 and close it. His word: issues/389
   issuecomment-8003508087.
2. **PR #428 (#368)** (low), closes #368 and #167, head `0c52794`; its CI
   was running. The builder's answer is pull/428 issuecomment-8034890475:
   F1, F2 and F3 fixed in `tests/test_reproof.py` only (the review is
   issuecomment-8034322058). Next: read those tests at the head (the F2
   test was not seen to fail; judge it from the code), Green, hygiene, the
   re-proof on the PR, Ben's merge word: `tools/reproof.py` keeps it
   (#353), and the question says that the script no longer runs the tests.
3. **#289, step 2** (high): the builder is resumed from its plan
   (issues/289 issuecomment-8007082643); Ben's go is issues/289
   issuecomment-8005499047. At re-proof the manager runs the whole test
   file with `--guard-baseline`, and the timing rows on a busy machine.
   Two review passes. Ben's merge word. Commit one, the switch, is pushed
   at `66e604d`.
4. **#380:** post the memory figure at each of the first ten dispatches;
   3 of 10 are posted (issues/380 issuecomment-8006995238). The floors are
   tuned once from the ten. A refusal under `-Apply` is still to be seen.
   **#420 stays open** for one record: an automatic compact whose summary
   follows the Keep text. This session's own compact can give it.
5. **#425** is tier low, held until Ben's answer to the count of
   2027-01-04. Nothing to do now.
6. **#400's desktop check:** the role half is met (issues/400
   issuecomment-7998815280). A builder's `Stop` and `SessionStart` are still
   to be seen.
7. **#241's live check** (issues/241 issuecomment-7997138743): at the next
   real edit of a root memory file in any session, read whether the hook's
   reminder printed, and note it on #241.
8. **Next closeout:** no `--branches --apply` until Ben has given the word
   of Next 1: since PR #424 the same line also deletes on GitHub. The dry
   run is free. The word for the local sweep is issues/378
   issuecomment-7992572492.
9. #240's live check. #366, #404 and #405 are the planner's.
10. **#416's live checks** are owed, though the merge closed the ticket: a
   role session started after the pull in which the warning came inside a
   turn (issues/416 issuecomment-8000954262), and one subagent batch read
   for `agent_id` (pull/419 issuecomment-8002786306).
11. **The first planner-run clear** worked on this session, 2026-12-24: the
   planner cleared the chat on Ben's button and sent the start line, the
   reads ran in that turn, and work began once Ben typed
   `session-dispatch`. Post this on #391.

### Waiting

- On Ben: nothing. The queue holds one entry, the planner's ticked Action
  "Two numbers in the user settings file: the git guard's limit and the
  automatic compact" (Session 61630fa0-48f4-49a2-becd-776e29d8c1df). It is
  removed once the planner has recorded it on #405.
- On the planner: F5 of PR #424, ADR-0020 line 206 (sent 2026-12-24).
- On the planner: #363's text PR (ruled in issues/363
  issuecomment-8004478161; until it merges every brief whose builder runs
  the review carries the subagent line of issuecomment-7258333936); the
  reviewer-limits text (issues/363 issuecomment-7259067509). Until that
  merges, a ticket read by a reviewer is recorded as a stray and holds no
  merge.
- On the builders: each messages the manager by its name,
  tools-builder-manager.

### In flight

PR #428 (Next 2) waits at CI and the re-proof. Two builders, both running:

- **t368-pytest-step,** #368, low, branch `worktree-t368-pytest-step`,
  session 90471bb0-9a79-486f-bfbc-d70032f93202.
- **t289-starts,** #289, high, branch `worktree-t289-starts` at `66e604d`,
  session 5de0bbdd-5ee8-4a66-8b11-d7a054541590.

PR #429 (#351) and its builder t351-claim are the owner-queue lane's; a
report of that builder that lands here goes on to that manager by its app
session, since the app puts an idle session to sleep and a name then
finds nothing.

Worktrees (`closeout.py --list`, at this prep): merged and still there 1
(the planner's `docs/trial-404`); no commit of its own 0; unknown 0; open
PR 1; locked 1; no readable HEAD 0; refused for another reason 6; outside
the folder 0. Loose branches: 0 in every bucket.

**Second-trial dispatches of #300,** 2026-12-21 to 2027-01-04: #373,
#241, #353 and #420 (all merged) and #368 (PR #428). None went wrong. The
first trial's list and count are at issues/300 issuecomment-7914307505.

The shell of this chat stands in the worktree `t368-pytest-step`, by a
mistaken `cd`. Check it after the clear, and move it to the manager's own
worktree before that builder's closeout, or the in-use check refuses.

### Peers

Found by title in the app's session list at the send (issues/356
issuecomment-7259643554): tools-planner,
tools-owner-queue-manager (the lane, #407; queue id
fd7f844c-7667-4519-a07a-131386d782cf since its last clear), dff-planner,
dff-builder-manager, dff-app-manager, dff-etl-manager, dugout-standard-planner,
dugout-standard-app-manager, dugout-standard-docs-manager,
personal-assistant, recovery-and-research.

**Pull notices to dynasty** (dff-planner's answer, 2026-12-24): to
dff-builder-manager alone. A pull that changes something under running
builders (the dispatch or closeout script, a hook, a settings file; PR
#424 is one) goes to dff-etl-manager and dff-app-manager too.

### Reads and checks due

- Before each merge `main`'s last finished run; after it, CI on `main`'s
  new commit.
- Hygiene: the hook reads staged changes only (#410). In a temporary
  detached worktree of the head: `git reset --soft <merge base>`, run
  `pre_commit run check-in-hygiene`, `git reset --soft <head>`, remove it.
- Reviewer tokens for #376's count: PR #397's document review, 91,107;
  PR #399's full review at low, 53,931 (one pass, not in the count);
  PR #372's two passes, 145,842 and 137,215, and its re-check, 78,837;
  PR #406's two passes, 85,488 and 76,552, and its re-check, 50,814;
  PR #408's and PR #409's full reviews at low, 50,899 and 48,191 (one
  pass each, not in the count);
  PR #412's full review at low, 63,163 (one pass, not in the count);
  PR #414's two passes, 106,795 and 103,145, and its re-check, 72,407;
  PR #418's two passes, 114,129 and 111,500;
  PR #419's full review at high, 67,324, and its re-check, 52,723 (one
  pass, not in the count); PR #421's document review, 108,695;
  PR #422's full review at low, 69,271, PR #424's, 82,868, with
  its re-check, 69,908, and PR #428's, 66,625 (one pass each, not in the
  count).
- PR #386's F1 is read: the first scheduled `vendor-check` run on Python
  3.15 passed on 2026-12-21 (run 50905770485).

### Decided since the last merged state PR

- 2026-12-24, Ben by button here: PR #424 merged at `42676fb` (`a116270`;
  pull/424 issuecomment-8034902097), N1 named.
- 2026-12-24, Ben in the pane: #368's security review run again (issues/368
  issuecomment-8033870243).
- 2026-12-24, Ben in the pane: #289's bash probe script stays refused
  (issues/289 issuecomment-8034175402 and the answer after it).
- 2026-12-23, Ben by button here: PR #421 merged at `392f94c` (`742f659`;
  pull/421 issuecomment-8006955833), the assistant's unasked pushes and the
  loosened version test named; #368 started; the planner's two queue
  entries re-keyed, after auto mode had refused the edit.
- 2026-12-23, Ben by button here: PR #422 merged at `d639808` (`fd743b0`;
  pull/422 issuecomment-8005498375); the go for #289's step 2, its
  condition met (Next 4).
- 2026-12-23, Ben by button here: PR #414 merged at `697ba56` (`be32eef`;
  pull/414 issuecomment-8003450456).
- 2026-12-23, Ben by button here: PR #419 merged at `80c58f1` (`27eb7a1`;
  pull/419 issuecomment-8002914984), with the 0.528 s cold run accepted.
- 2026-12-23, Ben by button here: PR #412 merged at `f3ca30a` (`9a42d6e`;
  pull/412 issuecomment-8002439912).
- 2026-12-23, Ben by button here: PR #418 merged at `7235082` (`ea5ac65`;
  pull/418); the go for #416 confirmed (issues/416 issuecomment-8000954262).
- 2026-12-23, Ben by button here: #388's five skills start on their own as
  designed and write a file only when asked (issues/388
  issuecomment-8000049501). It replaces the narrow trigger of the same day.
- 2026-12-23, Ben by button here: PR #409 merged at `6e465a1`
  (`ccd5d23`; pull/409 issuecomment-7997584846). PR #408 merged on Green
  at `77e3c81` (`cfccafe`; pull/408 issuecomment-7997350209).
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
