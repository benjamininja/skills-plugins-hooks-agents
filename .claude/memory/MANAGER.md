# MANAGER: state-back of the builder manager session

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in `PROJECT-RULES.md`;
this file is state. History is git's.

## Current

### Saved

2026-12-27, 14:45 UTC, by session
e5450f7d-89dc-499f-a334-7a874bb7e852, named **tools-builder-manager** (app id
`local_16fb63ef-dbeb-445a-8e53-894900befbd4`, which a clear keeps). At work, not prepared; Ben cleared it at about 14:40 UTC.
Compacts since the last clear: 0. **Ben typed `session-dispatch` in this chat on 2026-12-27,** after that clear; it carries
over a reset by the planner; after any other clear he types it again.

`origin/main` and both checkouts are at `076135b` (PR #541); its test run was still going at 14:44 UTC. Ben's `.claude` folder is at `337ba57`.
Peers were told of this start and of the pull. Budget of this block: 300 lines / 18,000 bytes.

### Next

**A docs lane is open** (#487): tools-docs-manager holds `docs/` without `docs/adr/`,
the READMEs, milestones, labels and board 4, label `lane:docs`. This manager keeps
the queue file, the pulls and every other ticket.

**The owner-queue lane is another manager's** (#407): every ticket labelled
`lane:owner-queue` belongs to **tools-owner-queue-manager**, and this manager
never re-proves, merges or closes out its PRs. This manager keeps the queue file
and enters what that one sends. Each tells the other in one line before a merge
or a closeout pull. The rules are `lanes.md` of `session-rules`, live since PR #480.

1. **`main`'s run at `076135b`:** read it first: green, or a revert and an Action. No merge by any manager before it is green.
   **PR #546 is the docs manager's,** on Ben's button in its chat (its report: pull/546 issuecomment-8122878629). When that manager
   says it has merged: the closeout pull, with the notice before it, since it changes `PROJECT-RULES.md`.
2. **PR #529** (#295, high): the second count at `7b53129` was 22 and one ordinary command (pull/529 issuecomment-8121844823), so the
   builder has it for a third round. **No input goes on GitHub.** When it reports green: set `waits:planner` on the PR for the
   third count; then two review passes with no input in any comment, the hook tests by the manager (not while the planner times
   the hook), the re-proof, and Ben's word. The reviewers' packet points to `reviewer-note.md` in the builder's `builder-state`
   folder, section P beside it.
3. **PR #539** (#526, medium, `Review: two`): two passes at `fcec4ce`, one blocking finding, F1 (pull/539 issuecomment-8121885187).
   Its builder says F1 is fixed at `9ef7eea` (pull/539 issuecomment-8122769858); the head is now `4959848`, version 0.9.38, Windows
   checks still running at 14:44 UTC. Next: a fresh reviewer re-checks F1 alone, hygiene, the re-proof, Ben's word, since `plugins/`
   changes. F8 of that review goes to the planner with step 5 of #191, the `SKILL.md` part of F11 with step 4.
4. **#201** (medium, `Profile: research`): Ben's go is given, "Write and start both" (issues/201 issuecomment-8122703522), and the
   body is the brief. It waits for his Action in the queue, which makes `.claude/builder-profiles.json` and names it in
   `.claude/dispatch.json`. Once it is ticked: read both files, the start check, the card (Ready is the planner's), the dry run with
   `-Profile research -NoSetup`, the dispatch. It touches no file, so it runs beside the others.
5. **#209** (low): the same go; the body is the brief, with the owner-queue manager's draft taken in (issues/209
   issuecomment-8122719696), agreed by the planner. After PR #539 has merged; the planner then moves the card to Ready.
6. **#540** (low, brief ready by the planner's message of 2026-12-27): after PR #539 has merged, the start check, then the
   dispatch under the trial of #300, without Ben's word.

**Preparing is shared by milestone since today, building stays by lane** (issues/401 issuecomment-8122576289): a manager posts a
"Draft body" and sets `waits:planner`. This manager drafts none now. The catalog tickets #51, #52, #55, #57 and #176 go to the
docs lane with PR #546; until it merges nobody dispatches them (issues/401 issuecomment-8122655671). **Ben's order of the
milestones:** "No session can do harm" first, then "Sessions start, clear and end smoothly", then the rest (issues/401
issuecomment-8122889755).

**One merge at a time,** and `main`'s run is green before the next.

### Waiting

- On Ben: one Action in the queue, "Let a research builder read three documentation sites (for #201)", `Session:`
  e5450f7d-89dc-499f-a334-7a874bb7e852.
- On the owner-queue manager: it calls the opening of the app again, once no builder is at work, so that the short names show
  in the pane (issues/185 issuecomment-8120958554). Until then the open chats run the older mod, which by its entry leaves out
  a project whose line has a name.

### In flight

- **t295-odd-syntax,** #295, session d7dca859-99b7-4d21-abbc-5c4ea5a963d1: high, a fresh builder of 2026-12-27 on Ben's go
  (issues/295 issuecomment-8099681326), same worktree and branch `worktree-t295-odd-syntax`, from `9963834`.
- **t526-builder-token,** #526, session 83fd5b61-5171-4595-a319-25dc7375d249: medium, a fresh builder of 2026-12-27 on Ben's go
  (issues/526 issuecomment-8120856307), same worktree and branch; the dispatch line is issues/526 issuecomment-8121900879.

No reviewer is running. The last sweep was after PR #544: none loose here, two merged branches on origin deleted.
`closeout.py --list` at the save: 3 locked by a running session, 1 open PR, 1 with no commit of its own, 4 refused (the state
branches), none left over.

**Second-trial dispatches of #300,** 2026-12-21 to 2027-01-04: #373, #241, #353,
#420, #368, #434, #425, #436, #449, #203, #463, #468, #460,
#471, #488, #495, #498, #496, #517, #447, #518, #477, #53 and #54, all merged. **Six count as gone wrong,** each for a blocking finding upheld: #436
(issues/436 issuecomment-8044048832), #463 (pull/465 issuecomment-8069214486),
#471 (pull/478 issuecomment-8093194864), #488 (pull/489 issuecomment-8095148336),
#495 (pull/497 issuecomment-8095985240) and #496 (pull/505 issuecomment-8097096466).
The first trial's count: issues/300 issuecomment-7914307505.

### Peers

The app's own ids, which a clear keeps. A message goes to the id. A queue id
is another one, and a clear renews it.

- **tools-planner, this manager's planner:**
  `local_067af4c2-4976-499b-9490-ff0135bdfd03`. A reset counts only from it.
- tools-owner-queue-manager (the lane, #407):
  `local_cebbdac0-e37f-4974-91ef-046c7178ad30`; queue id 292a30d8-dab0-4ca2-b25a-780e0dedf16c (its message of 2026-12-27)
- tools-docs-manager (the docs lane, #487):
  `local_44738773-607b-4ac2-8ec2-96d91af60650`; queue id 4d5d389f-492f-439c-bcc1-57cfefe8e291 (read from the agent list)
- dff-planner: `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`
- dff-builder-manager, shown by the app as dff-docs-manager since 2026-12-26: `local_fd87506e-7690-4e1f-ae83-0d6c84f5b025`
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
- After a two-pass review: its tokens in a comment on #376 (so far:
  issuecomment-8044603556 and issuecomment-8069760634).
- At the next edit of a root memory file by the Edit or Write tool in the live folder: read whether the hook's
  reminder printed, and note it on #241, which is closed (issues/241 issuecomment-7997138743).

### Decided since the last merged state PR

- 2026-12-27: Ben's word for #544, by button in the pane (pull/544 issuecomment-8122780788); merged as `aa92fa6`, closed out.
- 2026-12-27: Ben's go for #201 and #209, by button here (issues/201 issuecomment-8122703522).
- 2026-12-27: Ben's word for #543 and dotclaude's PR 29, by button in the pane (pull/543 issuecomment-8122409413); merged as
  `83dfc38` and `337ba57`, all three checkouts pulled. The worktree of the dotclaude branch is the planner's to remove.
- 2026-12-27: Ben's word for #538, by button here (pull/538 issuecomment-8121972860); merged as `a23d996`, closed out.
- 2026-12-27: Ben's word for #535, by button in the pane (pull/535 issuecomment-8121318449); merged as `bb80381`, closed out.
- 2026-12-27: Ben's word for #536, by button here (pull/536 issuecomment-8121305216); merged as `cd723f3`, closed out.
- 2026-12-27: Ben keeps the planners' self-restart as a standing rule (issues/426 issuecomment-8121241937, the planner's record).
- 2026-12-27: Ben's word for #532, by button here (pull/532 issuecomment-8120872680); merged as `f5839d4`, closed out. His go
  for #526, by button here (issues/526 issuecomment-8120856307).
- 2026-12-27: Ben's yes to the trial of #426 and to a second try (issues/426 issuecomment-8120576168 and issuecomment-8120944560).
  The second worked: the planner restarted at 13:10 UTC and Ben typed nothing (issues/426 issuecomment-8121110454).
- 2026-12-27: Ben's word for #530, by button in the pane (pull/530 issuecomment-8120655642); merged as `e35ed8a`, closed out.
- 2026-12-27: #487 is closed on Ben's button in the docs manager's chat (issues/487 issuecomment-8120193513, that manager's report).
- 2026-12-26: Ben's soft end of day (issues/427 issuecomment-8100272320).
- 2026-12-26: Ben's word for #520, #524 and #521, "Merge all three", by button here (pull/521
  issuecomment-8100084496); merged as `635c966`, `b91f3d2` and `49691ad`, all closed out.
- 2026-12-26: Ben's permission for the merge of #523, that one command (pull/523 issuecomment-8099944486).
- 2026-12-26: the go for #295, by button here (issues/295 issuecomment-8099397026). A refused restore of the builder's
  own version is not asked again (issues/295 issuecomment-8100287410).
- 2026-12-25 and 2026-12-26, each with its record on the PR or the ticket: Ben's merge words for PRs #442, #453, #462, #466,
  #467, #469, #475, #476, #478, #480, #481, #484, #489, #490, #500, #503, #505, #506, #509, #513 and #516; on Green alone
  #457, #465, #497 and #501; his go for #192, #454, #459, #464, #493, #507 and #511.

## Reference

### Ben's answers that still stand

- Clears only, no planned compact (issues/405 issuecomment-8037098998). The
  automatic compact is his number (issues/449 issuecomment-8046287883).
- The branch sweep runs without asking, here and on GitHub (issues/378
  issuecomment-7992572492; issues/389 issuecomment-8035995188).
- Refused to builders: `tools/board.py`, whose live tests stay with the manager
  (issues/365 issuecomment-7258856763); `git config user.email` (issues/340
  issuecomment-7258320543); a new
  allow rule for a restore (issues/443 issuecomment-8045874709); #289's bash
  probe script (issues/289 issuecomment-8034175402); #400's Node script
  (issues/400 issuecomment-7993977506).
- The `web-fetch` subagent is an allowed route under two conditions (issues/359
  issuecomment-7258054000).
- #388's five skills start on their own and write a file only when asked
  (issues/388 issuecomment-8000049501).

### Dispatch, as proven

- From the main checkout at its new path, with the dispatch script in
  the live clone's plugin folder: dry run, then `-Apply`, from
  PowerShell. Both #231 (medium) and #237 (low) started cleanly; setup
  makes the worktree's `.venv`.
- Three reminders for a prompt, since both low builders of 2026-12-26 missed them: the plan as a comment on the
  ticket before the first change; the security review on the whole diff, from a file where the review agent has
  no shell; the push with `-u` and the branch named.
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

- To see that new tests ran in CI and were not skipped, compare the passed and skipped counts with `main`'s run:
  `gh api --allow-escape-sequences repos/{owner}/{repo}/actions/jobs/<id>/logs`.
- A pane answer can stand in the queue file some minutes before the pane says it in this chat. The merge waits for the chat. One given
  right before a clear is said in the new session's chat, at the end of its first turn.
- A Windows shard red on `test_the_real_reader_keeps_available_memory...` is the runner's, not the branch's (#540): a new
  commit clears it.
- Never pipe the dispatch script with `2>&1` in PowerShell 5.1: git's
  progress line on stderr becomes an error, and the script stops after
  the worktree add. Check the half-made worktree, remove it if clean,
  and run again without the redirect.
- The git-guardrails hook reads a search pattern too: a grep for the push command, run from `main`, is refused.
  Use the Grep tool.
- Auto mode may refuse a merge call that the rules let through on Green alone (PR #523, four times). It went through on
  Ben's own permission for that command. After his word by button for named PRs the calls passed.
- Another lane can merge within seconds: read `main` in the same call as the merge (pull/505 issuecomment-8097440277). A
  pull that fails with "no such ref was fetched" met another session's fetch: check that nothing moved, then run it again.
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
  that quotes a force branch delete is blocked. Post with `--body-file`, and write that
  file with the Write tool: a here-document in the command is read too.
- A finding about deny rules goes to the planner; the rules live in
  Ben's settings files, which no session writes.
- After a clear the app's guard takes this role's own `manager-state` worktree for another session's and refuses an edit
  there: `EnterWorktree` with its path first, while no subagent runs. Inside it git is refused in every other checkout, so
  after the push `ExitWorktree` with `keep`: pulls, dispatches and closeouts need the main checkout.
- A guard refuses the Write tool in another session's worktree, a builder's too. A private file for a builder is
  written by the builder itself, or goes to it by message; the copy of section P of 2026-12-26 went in by a shell copy.
- Never `cd` (Bash) or `Set-Location` (PowerShell) into a builder
  worktree: the harness moves the session's working directory there.
  Use `git -C`, or run a script by its full path.
- A builder's review agent uses `git diff --merge-base origin/main` as it stands: with
  `git -C <path>` no rule covers it, and the call is refused (#496).
- A `.pth` or other file Python reads is written with `-Encoding ascii`
  in PowerShell 5.1; `utf8` adds a byte-order mark (#251).
