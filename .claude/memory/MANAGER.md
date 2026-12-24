# MANAGER: state-back of the builder manager session

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in `PROJECT-RULES.md`;
this file is state. History is git's.

## Current

### Saved

2026-12-24, about 11:42 local time, by session
0d04ec85-7668-435e-a53f-e2e9ecb67fe9, named **tools-builder-manager** (app id
`local_16fb63ef-dbeb-445a-8e53-894900befbd4`, which a clear keeps; carried
over, not read again). **Prepared for a reset or a clear,** at about 250K
tokens. Compacts since the last clear: 0. **Ben typed `session-dispatch` in
this chat on 2026-12-24,** after its last clear too, and has not taken it back:
after a reset by the planner under Peers the word carries over
(`references/reset.md` of `session-rules`); after any other clear he types it
again. No queue entry names this session. Sizes of this block: 276 lines
and 16041 bytes (budget 300 / 18,000); the read list with it: 46458 bytes.

`origin/main`, the main checkout and the live clone are level at `e9cc889`
(PR #437). CI on `main` passed there (run 51620264351). The hand-over is
recorded (issues/228 issuecomment-7017901725).

### Next

**The owner-queue lane is another manager's since 2026-12-23** (#407):
every ticket labelled `lane:owner-queue` belongs to
**tools-owner-queue-manager**. This manager keeps the queue file and
enters what that manager sends, and never re-proves, merges or closes out
the lane's PRs. Each tells the other in one line before a merge or a
closeout pull (#407 has the rules).

1. **At the start:** a start line in no `cross-session-message` tag is Ben's
   own, whatever the app's note on who opened the chat says, and his command
   waits behind the turn: end it at once, with no tool call (issues/417
   issuecomment-8039383263). After the planner's reset: the three conditions
   for the `session-dispatch` word, with the whole `SKILL.md` of
   `session-dispatch` read as a file. The new queue id goes to
   dff-builder-manager, dff-planner, tools-planner and
   tools-owner-queue-manager. Background reviewers and runs of the session
   before outlive a clear: look for them before one is started again.
2. **PR #444,** the planner's text PR (#417), head `ba87847`. Read on
   2026-12-24 at 17:36 UTC: the three checks pass, `CLEAN`, and the hygiene
   hook passes (no file in its scope). The document
   review found nothing blocking and four advisories (pull/444
   issuecomment-8041417183). Next: Green read again, then Ben's merge word by
   button. If the planner fixes an advisory first, CI and the hook run again.
   **It merges first, before #445.** Before the pull, the notice: it changes
   `session-rules` and this role's file.
3. **PR #445** (#436, low), head `72cf6bc`, by t436-closeout. Read at 17:36
   UTC: the three checks pass, `CLEAN`. The review has one
   blocking finding, F1, checked and there: the sweep of loose local branches
   still deletes a `state/` branch (pull/445 issuecomment-8041417106). The
   planner is asked which holds, its ticket's text or Ben's words. The builder
   is told once, after that ruling and after #444's merge.
   It meets #444 in `session-rules` and in the plugin's version, so after
   #444's merge its builder takes in `origin/main`: in "A role session's first
   turn" main's text wins, and the version goes to 0.9.13. Then at the new
   head: CI, the hygiene hook, the size of `session-rules`, the re-proof
   comment and Ben's word by button. The builder also reports four local
   failures in `tests/test_session_dispatch.py`, the heavy-hold tests, and puts
   them down to a live heavy builder of another project. Not checked here; CI
   passed. If it holds, those tests read the machine's live list: a gap for
   the planner.
4. **PR #442** (#289 step 2, high), head `3b98095`. The fresh builder
   t289-starts is at work on F1 since 17:32 UTC (issues/289
   issuecomment-8041226422). At its message, in order: (a) CI and the hygiene
   hook at the new head. (b) A fresh reviewer re-checks F1 and the planner's
   two additions (issues/289 issuecomment-8040747047), and also reads the diff
   since `57a0d75`, which no pass has read. (c) The whole test file with the
   option, in shards started together:
   `TEST_SHARD_COUNT=6 TEST_SHARD_INDEX=<0 to 5> env -C <reproof-442>
   <main checkout>/.venv/Scripts/python.exe -m pytest -q
   tests/test_git_guardrails.py --guard-baseline 742f659`. One process alone
   did 43 tests in 8 minutes. Move the detached worktree `reproof-442` to the
   new head first. (d) The timing rows again, as in issues/289
   issuecomment-8040330477. (e) The re-proof comment, Ben's merge word by
   button, and `reproof-442` removed.
5. **PR #441,** the planner's state PR (`PLANNER.md` only), at `652851a` and
   `CLEAN` at 17:36 UTC: the planner says which head is its last, then Green
   and Ben's merge word by button. Merge without `--delete-branch`: the state
   branch stays. **After it, no closeout of the planner's state worktree and
   no sweep with `--apply` until PR #445 is merged and pulled** or that branch
   has a new commit (issues/436 issuecomment-8038686872).
6. **#425** (low): t425-stop-step is at work since 17:32 UTC, under the trial
   of #300 (issues/425 issuecomment-8041226206). It changes a hook, so its PR
   gets a full review at low and keeps Ben's word. It merges after #445 and
   takes the version one above main's.
7. **#203** (low), then **#192** (medium) (issues/433
   issuecomment-8035614730): the planner's briefs are still to come. #203 may
   go under the trial; #192 needs Ben's go.
8. **#400's desktop check:** the role half is met (issues/400
   issuecomment-7998815280). A builder's `Stop` and `SessionStart` are still
   to be seen.
9. **#241's live check** (issues/241 issuecomment-7997138743): at the next
   real edit of a root memory file in any session, read whether the hook's
   reminder printed, and note it on #241.
10. **Closeouts** run the sweep, local and on GitHub, without asking (Ben's
    words: issues/378 issuecomment-7992572492 and Decided, 2026-12-24). The
    next one also takes `docs/reset-404` on GitHub: its worktree and local
    branch are gone (issues/436 issuecomment-8041226151).
11. #240's live check. #366, #404 and #405 are the planner's.
12. **#416's second live check** is owed, though the merge closed the
    ticket: one subagent batch read for `agent_id` (pull/419
    issuecomment-8002786306). The first is met (issues/416
    issuecomment-8037826626).

### Waiting

- On Ben in the queue: nothing. It is empty (read 2026-12-24, 17:11 UTC).
- On Ben, once asked: the merge words for PR #444, then #445 (Next 2 and 3),
  #441 (Next 5) and #442 (Next 4).
- On the planner: its ruling on F1 of PR #445, and which of the advisories F2
  to F7 join that round (pull/445 issuecomment-8041417106); its last head for
  PR #441.
- On the planner: the briefs of #203 and #192, and the daily packet review
  Ben asked for (issues/427 issuecomment-8037100247).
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

- **t289-starts,** #289, high, branch `worktree-t289-starts` from `3b98095`,
  session 6147c517-e8eb-442b-bd1f-239041c0df91.
- **t425-stop-step,** #425, low, branch `worktree-t425-stop-step` from
  `e9cc889`, session 0d6433fd-2014-4621-abd2-fd737c82386c.
- **t436-closeout,** #436, low, branch `worktree-t436-closeout`, session
  15bfda75-6bb6-401a-a28c-3627d9891e74: idle, PR #445 open (Next 3).
- No reviewer and no test run of this manager is running.

Open PRs: #441, #442, #444, #445, and the lane's #440.
Worktrees: the three state branches, `lanes-401`, `stop-line-417` (the
planner's, PR #444), `t289-starts`, `t425-stop-step`, `t436-closeout`,
`reproof-442` (this manager's, for Next 4) and the lane's `t439-role-line`.
The last sweep was on 2026-12-24, before PR #437.

**Second-trial dispatches of #300,** 2026-12-21 to 2027-01-04: #373,
#241, #353, #420, #368 and #434, all merged, #436, its PR open, and #425,
running. None went wrong. The first trial's list and count are at issues/300
issuecomment-7914307505.

### Peers

The app's own ids, which a clear keeps (read from the app's session list on
2026-12-24). A message goes to the id. A queue id is another one, and a clear
renews it.

- **tools-planner, this manager's planner:**
  `local_067af4c2-4976-499b-9490-ff0135bdfd03`. A reset counts only from it.
- tools-owner-queue-manager (the lane, #407):
  `local_cebbdac0-e37f-4974-91ef-046c7178ad30`
- dff-planner: `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`
- dff-builder-manager: `local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`
- dff-app-manager: `local_ea34bdb7-4f5c-4dca-bdd1-8291d74466dc`
- dff-etl-manager: `local_8fe6efef-9e47-4026-9cf5-86c94975fbf0`
- dugout-standard-planner: `local_c7832ab2-0100-4f84-8ce1-b1984368d05a`
- dugout-standard-app-manager: `local_eb4ff6b3-19b3-4dda-98c5-f2310cb8c6e8`
- dugout-standard-docs-manager: `local_e60bd92c-75b3-4555-8020-f152fbc1ae9b`
- personal-assistant: `local_28031f8d-7a44-45fd-be03-942abadaed2a`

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
- More reviewer tokens: PR #435's full review at low, 48,573 (one pass,
  not in the count); PR #437's document review, 144,832; PR #442's two passes,
  305,080 and 345,170; PR #445's full review at low, 256,081, and PR #444's
  document review, 268,720 (one pass each, not in the count).
- PR #386's F1 is read: the first scheduled `vendor-check` run on Python
  3.15 passed on 2026-12-21 (run 50905770485).

### Decided since the last merged state PR

- 2026-12-24, Ben by button here: PR #437 merged at `5544403` (`e9cc889`;
  pull/437 issuecomment-8038757627), the two things the carried word alone
  allows named above the button.
- 2026-12-24, Ben by button here: PR #435 merged at `e8ced80` (`71d6bae`;
  pull/435 issuecomment-8037707281).
- 2026-12-24, Ben by button here: clears only, no planned compact; the
  automatic compact stays on at 400000 as a safety net; claims are verified,
  not assumed (issues/405 issuecomment-8037098998).
- 2026-12-24, Ben here: a daily review of every role's packet, for truth as
  well as size (issues/427 issuecomment-8037100247).
- 2026-12-24, Ben here: `trial-404`, `docs/planner-state-1114b` and
  `docs/planner-state-1114c` deleted after a check (#436).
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
- The dry run echoes the whole brief and every deny rule, about 4K tokens:
  print it down to `hold:`, and the setup lines, and leave the echo out.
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
- The git-guardrails hook blocks a chained command that holds a push:
  one git command per call, and push with
  `git -C <worktree> push origin <branch>`.
- In Git Bash, `git show <branch>:<path>` needs `MSYS_NO_PATHCONV=1`,
  or the argument is rewritten into a Windows path.
- A reviewer runs read-only, so it may run during another manager's
  test line; only the full suite waits for the line.
- In PowerShell 5.1, `claude agents --json | ConvertFrom-Json` gives one
  array object: unwrap with `ForEach-Object { $_ }` before filtering.
- A builder's idle notice can fire at a turn break while its test run
  goes on. To be woken at the run's end, run `Wait-Process` on the
  pytest process ids as a background command.
- A builder in dontAsk mode cannot use AskUserQuestion, Monitor or a
  memory probe; after a harness kill its Bash may be refused too. The
  manager reads its transcript and posts for it.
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
- `resume_plain.ps1` on a builder that is still running in the
  background (idle) starts a copy session without the builders'
  settings, which is refused every tool. `claude stop <short id>` an
  idle builder first. Never `claude rm` a copy: rm removes the worktree.
- `claude rm <id>` removes a stopped builder's clean worktree and its
  branch when nothing is unpushed; a worktree locked by a session is
  removed that way, not by `git worktree remove`.
- The git-guardrails hook reads a `gh ... --body` text too: a comment
  that quotes a force branch delete is blocked. Post with `--body-file`.
- A finding about deny rules goes to the planner; the rules live in
  Ben's settings files, which no session writes.
- Never `cd` (Bash) or `Set-Location` (PowerShell) into a builder
  worktree: the harness moves the session's working directory there.
  Use `git -C`, or run a script by its full path.
- A `.pth` or other file Python reads is written with `-Encoding ascii`
  in PowerShell 5.1; `utf8` adds a byte-order mark (#251).
