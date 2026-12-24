# MANAGER: state-back of the builder manager session

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in `PROJECT-RULES.md`;
this file is state. History is git's.

## Current

### Saved

2026-12-24, about 15:20 local time, by session
ba9ff40c-b011-4a0a-a3c0-e97d11d50e7b, named **tools-builder-manager** (app id
`local_16fb63ef-dbeb-445a-8e53-894900befbd4`, which a clear keeps). **At work,
not prepared:** Ben's word by button is to go on in this chat without a clear
(issues/449 issuecomment-8044777547). Compacts since the last clear: 0; the
chat stands at about 350K tokens. **Ben typed `session-dispatch` in this chat
on 2026-12-24,** after his clear at about 13:37, and has not taken it back. It
carries over a reset by the planner under Peers; after any other clear he
types it again. No queue entry names this session.

**The evening's accuracy pass is made,** on Ben's order (issues/427
issuecomment-8044727734): at about 15:15 every item below was read against its
record. Not checked: the app ids of the three Dugout sessions and the
assistant under Peers, which were read from the app earlier the same day.
Sizes of this block: 171 lines and 9414 bytes (budget 300 / 18,000); with
the preferences and `PROJECT-RULES.md`, the read list: 33890 bytes.

`origin/main`, the main checkout and the live clone are level at `fdc57ea`
(PR #451), and CI on `main` passed there (run 51666837587). The hand-over is
recorded (issues/228 issuecomment-7017901725).

### Next

**The owner-queue lane is another manager's since 2026-12-23** (#407): every
ticket labelled `lane:owner-queue` belongs to **tools-owner-queue-manager**,
and this manager never re-proves, merges or closes out its PRs. This manager
keeps the queue file and enters what that one sends. Each tells the other in
one line before a merge or a closeout pull.

1. **At the start,** push this file with the new queue id at once:
   dff-builder-manager reads it from Saved (dynasty issues/884
   issuecomment-8044481099). dff-planner, tools-planner and
   tools-owner-queue-manager get it by message.
2. **PR #442** (#289 step 2, high, by t289-starts): head `462e826`, CI green
   and `CLEAN`. The review's one blocking finding, F1, has no answer on the PR
   yet. The builder's own proof at that head, read at 15:10: the plain test
   file passed (670), the comparison with the old hook passed (160, no
   difference, no time-out), and the timing rows run since 14:48. Its next
   step is the line `F1 fixed at <sha>` on the PR and a message here. Then:
   (a) CI and the hygiene hook at the new head. (b) A fresh reviewer, on
   the packet of issues/289 issuecomment-8044601231: it re-checks F1 and the
   planner's two additions and reads the diff since `57a0d75`, which no pass
   has read. Fill in the packet's four marked places.
   (c) The whole test file with the option, in shards started together:
   `TEST_SHARD_COUNT=6 TEST_SHARD_INDEX=<0 to 5> env -C <reproof-442>
   <main checkout>/.venv/Scripts/python.exe -m pytest -q
   tests/test_git_guardrails.py --guard-baseline 742f659`. Move the detached
   worktree `reproof-442` to the new head first, and start it only when no
   builder is timing. (d) The timing rows, by the option
   `--guard-timing <commit>`, alone on the machine as far as this project
   goes, else as in issuecomment-8040330477. (e) The re-proof comment, Ben's
   merge word by button, and `reproof-442` removed.
3. **This manager's state PR,** from its state branch to `main`; it empties
   Decided. Open it before the question of 2 (e) and name both PRs in that one
   question. If PR #442 is not ready on 2026-12-24, ask for this one alone.
   The branch and its worktree stay.
4. **#203** (low), then **#192** (medium): the planner's briefs are still to
   come (issues/433 issuecomment-8035614730; neither ticket has changed since
   2026-11-29). #203 may go under the trial of #300; #192 needs Ben's go.
   Nothing new is dispatched on 2026-12-24.
5. **#241's live check** (issues/241 issuecomment-7997138743): at the next
   edit of a root memory file by the Edit or Write tool in the live folder,
   read whether the hook's reminder printed, and note it on #241. The
   transcripts of 2026-12-23 and 2026-12-24 hold no such edit.

### Waiting

- On Ben in the queue: nothing. It is empty (read 2026-12-24, 21:12 UTC).
- On Ben, once asked: the merge word for PR #442 and for this manager's state
  PR (Next 2 and 3).
- On the builder t289-starts: its message (Next 2).
- On the planner, by its own message for the next working day: what #400's
  builder half still needs and the `skill-catalog-health` check that is
  cancelled when a builder starts (issues/400 issuecomment-8044052298), and
  whether #436 counts as gone wrong in the trial of #300.
- On the planner: one question on #289, asked in private on 2026-12-24.
- On the planner's text PRs, each read as not merged on 2026-12-24:
  - ADR-0020 line 206 still says that the closeout script never deletes a
    remote ref (F5 of PR #424's review);
  - #363: until its text merges, every brief whose builder runs the security
    review carries the subagent line of issuecomment-7258333936, and a ticket
    read by a reviewer is recorded as a stray and holds no merge
    (issuecomment-7259067509).

### In flight

- **t289-starts,** #289, high, branch `worktree-t289-starts`, session
  ffad768a-fb5b-4209-b5f0-2ed7b5d80760: at work on its timing rows, PR #442
  open.
- No reviewer, no test run and no background command of this manager is
  running.

Open PRs: #442. PR #450 is the lane's.
Worktrees: the three state branches, `lanes-401` (the planner's),
`t443-sent-line` (the lane's), `t289-starts` and `reproof-442` (this
manager's, detached at `57a0d75`, for Next 2). The last sweep was after PR
#451: two branches on GitHub deleted, none loose (issues/449
issuecomment-8046406423).

**Second-trial dispatches of #300,** 2026-12-21 to 2027-01-04: #373, #241,
#353, #420, #368, #434, #425, #436 and #449, all merged. **One counts as gone
wrong,** by the rule's letter: #436, a blocking finding upheld (the cause is
in issues/436 issuecomment-8044048832). The other eight had no blocking
finding. The first trial's count: issues/300 issuecomment-7914307505.

### Peers

The app's own ids, which a clear keeps. A message goes to the id. A queue id
is another one, and a clear renews it.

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
builders (the dispatch or closeout script, a hook, a settings file) goes to
dff-etl-manager and dff-app-manager too.

### Reads and checks due

- 2027-01-04: the trial of #300 ends, and every dispatch keeps Ben's word
  again unless a PR on his answer says otherwise. The planner posts the count.
- After a two-pass review: its tokens in a comment on #376 (the list so far:
  issuecomment-8044603556).

### Decided since the last merged state PR

- **Merged on Ben's word by button here,** each with its record on the PR.
  2026-12-24: #452, #451, #445, #446, #444, #441, #437, #435, #428, #424.
  2026-12-23: #421, #422, #414, #419, #412, #418, #409, #406, #399, #397,
  #383. 2026-12-21: #394, #387, #386, #381, #377. On Green alone: #408.
- 2026-12-24: go on in this chat without a clear, #449 first, then PR #442,
  nothing else new that day (issues/449 issuecomment-8044777547).
- 2026-12-24: the automatic compact is 500,000 for Opus 5.6 and 400,000 for
  every other model, set by his own hand (issues/449
  issuecomment-8046287883). It replaces the figures of the days before.
- 2026-12-24: clears only, no planned compact; claims are verified, not
  assumed (issues/405 issuecomment-8037098998). A daily review of every
  role's packet, for truth as well as size (issues/427
  issuecomment-8037100247).
- 2026-12-24, in the pane: no new allow rule for a builder's restore; a brief
  asks for new tests first, seen to fail (issues/443
  issuecomment-8045874709). #289's bash probe script stays refused (issues/289
  issuecomment-8034175402).
- 2026-12-23: the go for #289's step 2 (issues/289 issuecomment-8005499047).
  #388's five skills start on their own as designed and write a file only when
  asked (issues/388 issuecomment-8000049501). In the pane: #400's Node script
  stays refused.
- The branch sweep runs without asking, here and on GitHub (issues/378
  issuecomment-7992572492; the first GitHub sweep is on #389).
- 2026-11-29: `tools/board.py` stays refused to builders, and live board tests
  stay with the manager (issues/365 issuecomment-7258856763). Builders stay
  refused `git config user.email` (#340). The `web-fetch` subagent is an
  allowed route under two conditions (issues/359 issuecomment-7258054000).
  #363's brief line and stop check, in order (issues/363
  issuecomment-7258333936).

## Reference

### Dispatch, as proven

- From the main checkout at its new path, with the dispatch script in
  the live clone's plugin folder: dry run, then `-Apply`, from
  PowerShell. Both #231 (medium) and #237 (low) started cleanly; setup
  makes the worktree's `.venv`.
- The dry run echoes the whole brief and every deny rule, about 4K tokens:
  print it down to `hold:`, and the setup lines, and leave the echo out.
- Before the dry run, read each file and command of a brief against the
  builders' settings. A brief must hold no file under `.claude/` (a
  builder's mode refuses the write), no `pre-commit` proof line (the
  manager runs it) and no `git grep` (the Grep tool instead). Told to the
  planner on #237 and on #449.
- A brief for a change with new tests asks for the tests first, seen to
  fail, then the change (#443 issuecomment-8045874709).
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
- Hygiene at re-proof: the hook reads staged changes only (#410). In a
  temporary detached worktree of the head: `git reset --soft <merge base>`,
  run `pre_commit run check-in-hygiene`, `git reset --soft <head>`, remove
  the worktree.
- A check over a diff's numbers sees only what changed. List as well what
  should have changed and did not, and what should have stayed (F2 and F3 of
  PR #452's review).
- After a squash merge of a state PR, the state branch takes a merge
  of `origin/main`; the state file conflicts (add/add) and the
  branch's copy is kept.
- `resume_plain.ps1` on a builder that is still running in the
  background (idle) starts a copy session without the builders'
  settings, which is refused every tool. `claude stop <short id>` an
  idle builder first. Never `claude rm` a copy: rm removes the worktree.
- A builder's worktree and branch go only through `closeout.py`; `claude rm
  <id>` comes after it has printed `removed`.
- The git-guardrails hook reads a `gh ... --body` text too: a comment
  that quotes a force branch delete is blocked. Post with `--body-file`.
- A finding about deny rules goes to the planner; the rules live in
  Ben's settings files, which no session writes.
- Never `cd` (Bash) or `Set-Location` (PowerShell) into a builder
  worktree: the harness moves the session's working directory there.
  Use `git -C`, or run a script by its full path.
- A `.pth` or other file Python reads is written with `-Encoding ascii`
  in PowerShell 5.1; `utf8` adds a byte-order mark (#251).
