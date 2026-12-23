# MANAGER: state-back of the builder manager session

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in `PROJECT-RULES.md`;
this file is state. History is git's.

## Current

### Saved

2026-12-23, about 13:25 local time, by session
7630699d-582d-4372-a15b-c1f677d67f9a, named **tools-builder-manager**,
at its prep for **a clear** (the context alarm: about 216,700 tokens).
Compacts since the last clear: 0. After the clear Ben
invokes `session-dispatch` again, and the new queue id goes to
dff-builder-manager, dff-planner, tools-planner and
tools-owner-queue-manager. No queue entry names this session.
Sizes: this block 196 lines and 10759 bytes (budget 300 / 18,000);
the read list about 24772 bytes with it and `CLAUDE.md`, the skill and the role
file not counted.

`origin/main`, the main checkout and the live clone are level at
`c65d18c` (PR #423, the lane's; session-dispatch plugin 0.9.4). Start
check (role file, Start 7): the setup file and the interpreter are
present; the hand-over is recorded (issues/228 issuecomment-7017901725).

### Next

**The owner-queue lane is another manager's since 2026-12-23** (#407):
every ticket labelled `lane:owner-queue` belongs to
**tools-owner-queue-manager**. This manager keeps the queue file and
enters what that manager sends, and never re-proves, merges or closes out
the lane's PRs. Each tells the other in one line before a merge or a
closeout pull (#407 has the rules).

0. CI on `main` passed at `c65d18c`.
1. **#380:** post the memory figure at each of the first ten dispatches;
   1 of 10 is posted (issues/380 issuecomment-8003507934). The floors are
   tuned once from the ten. A refusal under `-Apply` is still to be seen.
2. **PR #422 (#420)**, version 0.9.5: Green at `d639808` (pull/422
   issuecomment-8005368148), the review has no blocking finding, and **Ben
   gave the merge word at that head** (pull/422 issuecomment-8005498375).
   It waits for one thing: the planner's "no breach" on the PR for the
   version line in tests/test_session_dispatch.py (asked twice by message).
   When it is there: read Green and `main` again, merge, pull both
   checkouts with the notices (a hook), close out t420-alarm. Then one line
   to tools-planner, who takes `main` into **PR #421** (0.9.6; the version
   pin becomes a floor, pull/421 issuecomment-8004478402). Ben's word at
   #421's new head, and that question names the loosened test. After the
   merge of #422, one automatic compact is recorded on #420.
   The review's four advisories are #425, tier unset, the planner's.
3. **PR #424 (#389)** (low, builder t389-sweep), version 0.9.7, last of the
   three. It has reported: at `8bb176e` only the version pin fails. The
   builder waits to be told to take `main` in, once PR #421 is merged.
   Then: the review, the re-proof with the dry run of
   `--branches` on this repository (the manager runs it and posts the
   count line), Ben's merge word. The first real sweep on GitHub keeps
   his word (issues/389 issuecomment-8003508087).
4. **#289, step 2** (tier high), the next work on the guard hook's file.
   The route and the brief: issues/289 issuecomment-8005418659. **Ben's go
   is given** (issues/289 issuecomment-8005499047), on one condition: the
   planner first rules how the builder sets the test switch (proposed
   there: a pytest option in tests/conftest.py). Then dispatch as
   `t289-starts`, with the two additions that comment names; the dry run
   passed. At re-proof the manager runs the whole test file with the switch
   set, and the timing rows on a busy machine. The quiet table is not
   needed. Two review passes (tier high).
5. **#368 is not dispatched** before the Tools planner's answer
   (issues/368 issuecomment-7997624638). Ben's "CI for good" there also
   ends the full local run on owner-queue PRs.
6. **#400's desktop check:** the role half is met (issues/400
   issuecomment-7998815280). A builder's `Stop` and `SessionStart` are still
   to be seen.
7. **#241's live check** (issues/241 issuecomment-7997138743): at the next
   real edit of a root memory file in any session, read whether the hook's
   reminder printed, and note it on #241.
8. **Next closeout:** the branch sweep runs without asking (issues/378
   issuecomment-7992572492).
9. #240's live check. #366, #404 and #405 are the planner's.
10. **#416's live checks** are owed, though the merge closed the ticket: a
   role session started after the pull in which the warning came inside a
   turn (issues/416 issuecomment-8000954262), and one subagent batch read
   for `agent_id` (pull/419 issuecomment-8002786306).
11. The first planner-run clear is tried on this session (#405; the result
    goes on #391).

### Waiting

- On Ben: two Actions, both the planner's (Session
  10acadfb-2a40-4f15-b67c-307671c8ff70): "Two numbers in the user settings
  file: the git guard's limit and the automatic compact" and "Turn off the
  Claude app's Browser tools switch".
- On the planner: the read of PR #422's version line (Next 2); the switch
  in #289's brief (Next 4); #425's tier; PR #421 after #422; #363's text PR (ruled in issues/363
  issuecomment-8004478161; until it merges every brief whose builder runs
  the review carries the subagent line of issuecomment-7258333936);
  #368's answer; the reviewer-limits text (issues/363
  issuecomment-7259067509). Until that
  merges, a ticket read by a reviewer is recorded as a stray and holds no
  merge. #363's count is posted (issues/363 issuecomment-7998154262).
- On dff-planner: which dynasty manager gets the pull notices, now that
  dff-app-manager and dff-etl-manager run beside an idle
  dff-builder-manager (asked by message, 2026-12-23).
- On the builders: each messages the manager by its name,
  tools-builder-manager.

### In flight

PRs #422 and #421 (Next 2) and #424 (Next 3). Two builders, dispatched 2026-12-23:

- **t420-alarm,** #420, low, from `27eb7a1`, session
  698027d5-5ab1-4377-b81d-14f376c27d71.
- **t389-sweep,** #389, low, from `be32eef`, session
  0b7a508f-217c-4b26-a460-e67dc2733338. Ben's go: issues/389
  issuecomment-7993340889.

Worktrees (`closeout.py --list`, 2026-12-23, at this prep): merged and
still there 0; no commit of its own 0; unknown 0; open PR 1; locked 2 (the
two builders); no readable HEAD 0; refused for another reason 4; outside
the folder 0. Loose branches: 0 in every bucket.

**Second-trial dispatches of #300,** 2026-12-21 to 2027-01-04: #373,
#241 and #353 (all merged) and #420 (running). None went wrong. The first
trial's list and count are at issues/300 issuecomment-7914307505.

### Peers

Found by title in the app's session list at the send (issues/356
issuecomment-7259643554): tools-planner,
tools-owner-queue-manager (the lane, #407; queue id
542a76d7-c3fa-4736-94c3-6103c2ae4ffe since its last clear), dff-planner,
dff-builder-manager, dff-app-manager, dff-etl-manager, dugout-standard-planner,
dugout-standard-app-manager, dugout-standard-docs-manager,
personal-assistant, recovery-and-research.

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
  PR #422's full review at low, 69,271 (one pass, not in the count).
- PR #386's F1 is read: the first scheduled `vendor-check` run on Python
  3.15 passed on 2026-12-21 (run 50905770485).

### Decided since the last merged state PR

- 2026-12-23, Ben by button here: the merge word for PR #422 at `d639808`,
  and the go for #289's step 2, each on one condition (Next 2 and 4).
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
