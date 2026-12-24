# MANAGER: state-back of the builder manager session

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in `PROJECT-RULES.md`;
this file is state. History is git's.

## Current

### Saved

2026-12-24, about 14:00 local time, by session
ba9ff40c-b011-4a0a-a3c0-e97d11d50e7b, named **tools-builder-manager** (app id
`local_16fb63ef-dbeb-445a-8e53-894900befbd4`, which a clear keeps; read from
the app on 2026-12-24). **At work, not prepared:** it saved at about 230K
tokens, and Ben reopened it by button at 13:59, to go on here without a clear
(issues/449 issuecomment-8044777547). Started after his clear at about 13:37. Compacts since
the last clear: 0. **Ben typed `session-dispatch` in this chat on 2026-12-24**,
after that clear, and has not taken it back.
After a reset by the planner under Peers that word carries over
(`references/reset.md` of `session-rules`); after any other clear he types it
again. No queue entry names this session.
Sizes of this block: 259 lines and 15170 bytes (budget 300 / 18,000); with
the preferences and `PROJECT-RULES.md`, the read list: 39489 bytes.

`origin/main`, the main checkout and the live clone are level at `f407f43`
(PR #445). CI on `main` passed there (run 51651652640). The hand-over is
recorded (issues/228 issuecomment-7017901725).

### Next

**The owner-queue lane is another manager's since 2026-12-23** (#407):
every ticket labelled `lane:owner-queue` belongs to
**tools-owner-queue-manager**. This manager keeps the queue file and
enters what that manager sends, and never re-proves, merges or closes out
the lane's PRs. Each tells the other in one line before a merge or a
closeout pull (#407 has the rules).

1. **At the start:** a start line in no `cross-session-message` tag is Ben's
   own, and his command waits behind the turn: end it at once, with no tool
   call. After the planner's reset: the three conditions for the
   `session-dispatch` word, with the whole `SKILL.md` of `session-dispatch`
   read as a file. The new queue id goes to dff-planner, tools-planner and
   tools-owner-queue-manager. dff-builder-manager reads it from Saved above
   (dynasty issues/884 issuecomment-8044481099), so push this file right after
   the start.
2. **PR #442** (#289 step 2, high, by t289-starts): **first in line.** At
   the save its head was `462e826`, CI green and `CLEAN`, and the builder was
   running its proof there (issues/289 issuecomment-8043267071 is its last
   state-back). Its message may have come to this chat before the clear, so
   read the PR for its line `F1 fixed at <sha>`. Then, in order:
   (a) CI and the hygiene hook at the new head. (b) A fresh reviewer, on
   the packet of issues/289 issuecomment-8044601231: it re-checks F1 and the
   planner's two additions and reads the diff since `57a0d75`, which no pass
   has read. Fill in the packet's four marked places.
   (c) The whole test file with the option, in shards started together:
   `TEST_SHARD_COUNT=6 TEST_SHARD_INDEX=<0 to 5> env -C <reproof-442>
   <main checkout>/.venv/Scripts/python.exe -m pytest -q
   tests/test_git_guardrails.py --guard-baseline 742f659`. One process alone
   did 43 tests in 8 minutes. Move the detached worktree `reproof-442` to the
   new head first, and start it only when no builder is timing. (d) The timing
   rows, by the option `--guard-timing <commit>`, alone on the machine as far
   as this project goes, else as in issuecomment-8040330477. (e) The re-proof
   comment, Ben's merge word by button, and `reproof-442` removed.
3. **#449** (low; the context alarm moves to 300K): **Ben wants it live today,
   ahead of PR #442.** Dispatched as t449-alarm-300k (issues/449
   issuecomment-8044777547). When its PR is green: one full review at low, the
   re-proof, Ben's merge word by button, both pulls with the notices, the
   closeout. The planner's PR #451 (the two role-file lines, at `f043be1`)
   merges right after it, on one word that names both, and the same reviewer
   reads both diffs. Once live: the evening's state pass in four steps, Ben's
   order (issues/427 issuecomment-8044727734). The planner asked for one line when the PR is open and one when it is
   live. Nothing else new is dispatched on 2026-12-24.
4. **This manager's state PR,** from its state branch to `main`: it merges
   cleanly (read on 2026-12-24) and empties Decided, about 130 lines of this
   block. Open it before the question of 2 (e) and name both PRs in that one
   question. The branch and its worktree stay.
5. **#203** (low), then **#192** (medium) (issues/433
   issuecomment-8035614730): the planner's briefs are still to come. #203 may
   go under the trial; #192 needs Ben's go.
6. **#241's live check** (issues/241 issuecomment-7997138743): at the next
   real edit of a root memory file in any session, read whether the hook's
   reminder printed, and note it on #241.
7. **Closeouts** run the sweep, local and on GitHub, without asking (Ben's
   words: issues/378 issuecomment-7992572492 and Decided, 2026-12-24). It is
   no longer on hold: the script refuses every `state/` branch and worktree
   since PR #445. Merge without `--delete-branch`. Nothing is owed.
8. #240's live check. #366, #404 and #405 are the planner's.
9. **#416's second live check** is owed, though the merge closed the
   ticket: one subagent batch read for `agent_id` (pull/419
   issuecomment-8002786306). The reviewer of 2 (b) is a chance to read it:
   the hook ends a subagent's batch before any mark, so a reviewer past the
   limit must show no alarm text in its own transcript.
   The first is met (issues/416 issuecomment-8037826626).

### Waiting

- On Ben in the queue: one Decision, the lane's: Builders: may a builder put
  back its own committed version of a file? (#443, Session
  029328e6-8abd-49f0-b7da-62f7ad7de29a). It blocks nothing.
- On Ben, once asked: the merge word for PR #442 and for this manager's
  state PR (Next 2 and 4).
- On the planner: the briefs of #203 and #192, and the daily packet review
  Ben asked for (issues/427 issuecomment-8037100247).
- On the planner: what #400's builder half still needs, and a ruling on the
  `skill-catalog-health` check that is cancelled when a builder starts
  (issues/400 issuecomment-8044052298, not sent as a message).
- On the planner: F5 of PR #424, ADR-0020 line 206 (sent 2026-12-24).
- On the planner: #363's text PR (ruled in issues/363
  issuecomment-8004478161; until it merges every brief whose builder runs
  the review carries the subagent line of issuecomment-7258333936); the
  reviewer-limits text (issues/363 issuecomment-7259067509). Until that
  merges, a ticket read by a reviewer is recorded as a stray and holds no
  merge.
- On the planner: one question on #289, asked in private on 2026-12-24.
- On the builder t289-starts: its message (Next 2).

### In flight

- **t289-starts,** #289, high, branch `worktree-t289-starts`, from `1b3bcbe`,
  session ffad768a-fb5b-4209-b5f0-2ed7b5d80760: at work, PR #442 open.
- **t449-alarm-300k,** #449, low, branch `worktree-t449-alarm-300k`, from
  `f407f43`, session 2984c462-5b1b-4c5f-a014-8bf754ca3653: at work, no PR yet.
- No reviewer, no test run and no background command of this manager is
  running.

Open PRs: #442, and the planner's #451 (Next 3).
Worktrees: the three state branches, `lanes-401` (the planner's),
`t289-starts` and `reproof-442` (this manager's, for Next 2). The last sweep
was on 2026-12-24, after PR #445: five branches on GitHub deleted, none loose
here (issues/436 issuecomment-8044048832).

**Second-trial dispatches of #300,** 2026-12-21 to 2027-01-04: #373,
#241, #353, #420, #368, #434, #425 and #436, all merged, and #449, at work. **One counts as gone
wrong,** by the rule's letter: #436, a blocking finding upheld (F1 of PR #445;
the cause is in issues/436 issuecomment-8044048832). The other seven had no
blocking finding. The first trial's list and count are at issues/300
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
- Reviewer tokens for #376's count: the list to 2026-12-24 is at issues/376
  issuecomment-8044603556. A new review's tokens go in a comment there.
- PR #386's F1 is read: the first scheduled `vendor-check` run on Python
  3.15 passed on 2026-12-21 (run 50905770485).

### Decided since the last merged state PR

- 2026-12-24, Ben by button here: go on in this chat without a clear, #449
  first, then PR #442, nothing else new today (issues/449
  issuecomment-8044777547).
- 2026-12-24, Ben by button here: PR #445 merged at `c7c3b4d` (`f407f43`;
  pull/445 issuecomment-8043848495), and pulled.
- 2026-12-24, Ben by button here: PR #446 merged at `242338f` (`52d5a41`;
  pull/446 issuecomment-8043302790), and pulled.
- 2026-12-24, Ben by button here, one question: PR #444 merged at `25a824d`
  (`450681c`; pull/444 issuecomment-8042524744), then PR #441 at `36cec06`
  (`500a008`; pull/441 issuecomment-8042756009), and the planner's worktree
  `stop-line-417` removed with its branch.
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
