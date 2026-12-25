# MANAGER: state-back of the builder manager session

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in `PROJECT-RULES.md`;
this file is state. History is git's.

## Current

### Saved

2026-12-25, about 06:55 local time, by session
870fe17e-fc73-42cb-8487-dc52105460cd, named **tools-builder-manager** (app id
`local_16fb63ef-dbeb-445a-8e53-894900befbd4`, which a clear keeps). **At work,
not prepared.** Compacts since the last clear: 0. **Ben typed
`session-dispatch` in this chat on 2026-12-25,** after his clear at about
06:47, and has not taken it back. It carries over a reset by the planner under
Peers; after any other clear he types it again. No queue entry names this
session.

Sizes of this block: 131 lines and 6850 bytes (budget 300 / 18,000); with
the preferences and `PROJECT-RULES.md`, the read list: 31326 bytes.

`origin/main`, the main checkout and the live clone are level at `d036006`
(PR #453, this manager's state). The hand-over is recorded (issues/228
issuecomment-7017901725).

### Next

**The owner-queue lane is another manager's since 2026-12-23** (#407): every
ticket labelled `lane:owner-queue` belongs to **tools-owner-queue-manager**,
and this manager never re-proves, merges or closes out its PRs. This manager
keeps the queue file and enters what that one sends. Each tells the other in
one line before a merge or a closeout pull.

1. **At the start,** push this file with the new queue id at once:
   dff-builder-manager reads it from Saved (dynasty issues/884
   issuecomment-8044481099). dff-planner, tools-planner and
   tools-owner-queue-manager get it by message. Done on 2026-12-25.
2. **PR #442** (#289 step 2, high, by t289-starts), head `17e4031`: CI green,
   `CLEAN`, the hygiene hook passed, F9 and F12 closed with no blocking finding
   open (pull/442 issuecomment-8067077652). Left: the result of the full
   comparison run (In flight), the re-proof comment, Ben's merge word by
   button, both pulls with the notices (a hook changes), the closeout of
   t289-starts, `reproof-442` removed, and one ticket, `Tier: unset`, for F13
   and F14.
3. **PR #457** (#454, medium, by t454-usage): **back with its builder** since
   2026-12-25 for F1 to F9 and the Done line (pull/457
   issuecomment-8067902533). When its answers are on the PR: a fresh
   reviewer re-checks F1 to F9, and this manager runs `split` again over the
   real store with `--from 2026-12-21 --to 2026-12-24T17:15`, planner and
   manager rows added, against 28/43/29 and 12/55/33. Two paths under `tools/`
   and `tests/`, so it merges on Green alone.
4. **#203** (low), then **#192** (medium): the planner's briefs are still to
   come (issues/433 issuecomment-8035614730; neither ticket has changed since
   2026-11-29). #203 may go under the trial of #300; #192 needs Ben's go.
5. **#241's live check** (issues/241 issuecomment-7997138743): at the next
   edit of a root memory file by the Edit or Write tool in the live folder,
   read whether the hook's reminder printed, and note it on #241. The
   transcripts of 2026-12-23 and 2026-12-24 hold no such edit.

### Waiting

- On Ben in the queue: nothing. It is empty (read 2026-12-25).
- On Ben, once asked: the merge word for PR #442 (Next 2).
- On the builder t454-usage: its message (Next 3).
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
  ffad768a-fb5b-4209-b5f0-2ed7b5d80760: ended its turn on 2026-12-24, 23:28 UTC,
  with F9 answered; it waits for the re-proof of PR #442.
- **t454-usage,** #454, medium, branch `worktree-t454-usage`, session
  4013ca89-3e46-4250-9992-fa8e6cf83cc3: at work on the review of PR #457.
- A background run of this manager: the whole of `tests/test_git_guardrails.py`
  with `--guard-baseline 742f659` at `17e4031`, 8 shards at once, in
  `reproof-442`. It reports in this chat when it ends. If it is lost, it is run
  again: `TEST_SHARD_COUNT=8 TEST_SHARD_INDEX=<0 to 7> env -C <reproof-442>
  <main checkout>/.venv/Scripts/python.exe -m pytest -q
  tests/test_git_guardrails.py --guard-baseline 742f659`, about 30 minutes.

Open PRs: #442, #457. Worktrees of this manager: its state branch, `t289-starts`,
`t454-usage` and `reproof-442` (detached at `17e4031`).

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

- 2026-12-25: PR #453 merged at `ebdacbe` on Ben's word by button here.
- 2026-12-25: the go for #454, by button here (issues/454
  issuecomment-8067147026).

## Reference

### Ben's answers that still stand

- Clears only, no planned compact (issues/405 issuecomment-8037098998). The
  automatic compact is his number (issues/449 issuecomment-8046287883).
- The branch sweep runs without asking, here and on GitHub (issues/378
  issuecomment-7992572492).
- Refused to builders: `tools/board.py`, whose live tests stay with the manager
  (issues/365 issuecomment-7258856763); `git config user.email` (#340); a new
  allow rule for a restore (issues/443 issuecomment-8045874709); #289's bash
  probe script (issues/289 issuecomment-8034175402); #400's Node script.
- The `web-fetch` subagent is an allowed route under two conditions (issues/359
  issuecomment-7258054000).
- #388's five skills start on their own and write a file only when asked
  (issues/388 issuecomment-8000049501).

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
