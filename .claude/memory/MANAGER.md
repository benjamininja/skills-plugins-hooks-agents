# MANAGER: state-back of the builder manager session

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in `PROJECT-RULES.md`;
this file is state. History is git's.

## Current

### Saved

2026-12-24, about 08:30 local time, by session
31d28da9-ae43-4341-94f2-58724f1c64bc, named **tools-builder-manager**,
its save past 215K tokens, before the app's own compact. Compacts since
the last clear: 0. Ben has invoked
`session-dispatch` in this session, and the new queue id has gone to the
four peers that use it. No queue entry names this session. Sizes: this
block 213 lines and 11578 bytes (budget 300 / 18,000).

`origin/main`, the main checkout and the live clone are level at
`64635c2` (PR #428); CI on `main` passed there. Start check (role file,
Start 7): all three points hold; the hand-over is recorded (issues/228
issuecomment-7017901725).

### Next

**The owner-queue lane is another manager's since 2026-12-23** (#407):
every ticket labelled `lane:owner-queue` belongs to
**tools-owner-queue-manager**. This manager keeps the queue file and
enters what that manager sends, and never re-proves, merges or closes out
the lane's PRs. Each tells the other in one line before a merge or a
closeout pull (#407 has the rules).

1. **#389 stays open** for its text: `gh pr merge --delete-branch` also
   removes the builder's worktree, past `closeout.py` (issues/389
   issuecomment-8035645691). The planner rules the fix. Until then this
   manager merges a builder PR **without** `--delete-branch`.
   The first sweep of GitHub ran on 2026-12-24: 105 deleted, 11 left.
2. **The first owner-queue PR after PR #428** gets one run of
   `tools/reproof.py`, its time posted on that PR (issues/368, the body).
   That is the lane manager's to run (PR #429 is the likely one).
   **#434** (low) is dispatched; its PR closes #380 too. One review pass at
   low, the re-proof, Ben's merge word (a change under `plugins/`). Then
   **#203**, then **#192**, on Ben's order (issues/433
   issuecomment-8035614730); the planner's briefs are still to come.
3. **#289, step 2** (high): the builder is resumed from its plan
   (issues/289 issuecomment-8007082643); Ben's go is issues/289
   issuecomment-8005499047. At re-proof the manager runs the whole test
   file with `--guard-baseline`, and the timing rows on a busy machine.
   Two review passes. Ben's merge word. Commit one, the switch, is pushed
   at `66e604d`.
4. **#380:** post the memory figure at each dispatch until #434 merges;
   4 are posted. A refusal under `-Apply` is still to be seen.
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
8. **Closeouts** run the sweep, local and on GitHub, without asking (Ben's
   words: issues/378 issuecomment-7992572492 and Decided, 2026-12-24).
9. #240's live check. #366, #404 and #405 are the planner's.
10. **#416's live checks** are owed, though the merge closed the ticket: a
   role session started after the pull in which the warning came inside a
   turn (issues/416 issuecomment-8000954262), and one subagent batch read
   for `agent_id` (pull/419 issuecomment-8002786306).

### Waiting

- On Ben: nothing. The queue holds one ticked entry, the planner's "Two
  numbers in the user settings file". Ben **rejected** its line 172 (the
  compact stays at 400000) and it is never asked again; line 73 is done
  (the record is the last comment of this manager on #405). The entry is
  not reopened; it is removed once the planner has read that record.
- On the planner: F5 of PR #424, ADR-0020 line 206 (sent 2026-12-24); the
  merge line's fix (Next 1, sent 2026-12-24).
- On the planner: #363's text PR (ruled in issues/363
  issuecomment-8004478161; until it merges every brief whose builder runs
  the review carries the subagent line of issuecomment-7258333936); the
  reviewer-limits text (issues/363 issuecomment-7259067509). Until that
  merges, a ticket read by a reviewer is recorded as a stray and holds no
  merge.
- On the builders: each messages the manager by its name,
  tools-builder-manager.

### In flight

Two builders, running:

- **t434-onefloor,** #434, low, branch `worktree-t434-onefloor`, session
  cc8095c3-c6c9-48fb-b7dd-5d6a1bf19d1a.
- **t289-starts,** #289, high, branch `worktree-t289-starts` at `66e604d`,
  session 5de0bbdd-5ee8-4a66-8b11-d7a054541590.

PR #429 (#351) and its builder t351-claim are the owner-queue lane's; a
report of that builder that lands here goes on to that manager by its app
session, since the app puts an idle session to sleep and a name then
finds nothing.

Worktrees (`closeout.py --list`, 2026-12-24, before t434-onefloor):
merged and still there 1 (the planner's `docs/trial-404`); no commit of its
own 0; unknown 0; open PR 0; locked 1; no readable HEAD 0; refused for
another reason 6; outside the folder 0. Loose branches: 0 in every bucket.

**Second-trial dispatches of #300,** 2026-12-21 to 2027-01-04: #373,
#241, #353 and #420 (all merged) and #368, all
merged, and #434, running. None went wrong. The
first trial's list and count are at issues/300 issuecomment-7914307505.

### Peers

Found by title in the app's session list at the send (issues/356
issuecomment-7259643554): tools-planner,
tools-owner-queue-manager (the lane, #407; queue id
b0feea44-6a3a-4055-bb5d-e15bdb9ae48d since its last clear), dff-planner,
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

- 2026-12-24, Ben by button here: the automatic compact for Opus 5.6 stays
  at 400000; the change to 300000 is rejected (#405).
- 2026-12-24, Ben by button here: PR #428 merged at `0c52794` (`64635c2`;
  pull/428 issuecomment-8035546447), the dropped test run named.
- 2026-12-24, the planner's ruling: merge without `--delete-branch` until
  the texts are fixed (its answer to issues/389 issuecomment-8035645691).
- 2026-12-24, Ben by button here: the first sweep of GitHub, 105 branches,
  `dev` and N1 named; later ones without asking (the result is on #389).
- 2026-12-24, Ben by button here: the builder t368-pytest-step ended and
  its empty folder removed; `gh` had removed the worktree (Next 1).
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
