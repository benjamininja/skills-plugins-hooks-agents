# MANAGER: state-back of the builder manager session

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in `PROJECT-RULES.md`;
this file is state. History is git's.

## Current

### Saved

2026-12-26, 18:10 UTC, by session
bb6ed4a0-6bac-4277-9a22-03315957a556, named **tools-builder-manager** (app id
`local_16fb63ef-dbeb-445a-8e53-894900befbd4`, which a clear keeps). **At work, not prepared.**
Its planner reset it at 18:00 UTC. Compacts since the last clear: 0. No reviewer is running.
**Ben typed `session-dispatch` in this chat on 2026-12-26;** it carries over
a reset by the planner; after any other clear he types it again.

The last accuracy pass (#427) was at the save of 2026-12-25.

`origin/main` and both checkouts are at `9bc0745` (PR #519, owner-queue 0.22.0), and its test run is green.

### Next

**A docs lane is open** (#487): tools-docs-manager holds `docs/` without `docs/adr/`,
the READMEs, milestones, labels and board 4, label `lane:docs`. This manager keeps
the queue file, the pulls and every other ticket.

**The owner-queue lane is another manager's** (#407): every ticket labelled
`lane:owner-queue` belongs to **tools-owner-queue-manager**, and this manager
never re-proves, merges or closes out its PRs. This manager keeps the queue file
and enters what that one sends. Each tells the other in one line before a merge
or a closeout pull. The rules are `lanes.md` of `session-rules`, live since PR #480.

1. **PR #523** (#517, builder t517-no-kind): Green at `9ae266d`, reviewed with no finding, re-proof posted
   (pull/523 issuecomment-8099724934). It merges on Green alone. **Not merged:** the session's own mode refused
   the merge call at 18:05 UTC on 2026-12-26, so it needs Ben's allow in this chat. Tell both lane managers
   again right before it, and wait until `main`'s newest run is green. Then: `main`'s run, the pull, the closeout.
2. **#295** (high): builder t295-odd-syntax is at work and has section P in its `builder-state` folder. **Its inputs
   never go on GitHub.** Its plan is read and fits. One refused call, the run of
   its copy script, is parked for Ben (issues/295 issuecomment-8099809514): when it has run, tell the builder. At its green report the planner's count at the head comes
   first, then two review passes with no input in any comment, the hook tests by the manager, and Ben's word.
3. **PR #521** (the planner's own rule text, session-dispatch plugin 0.9.34): Green at `aaf3f4c`, reviewed, three
   advisories (pull/521 issuecomment-8099537518). It waits for the planner's push or its word that the text
   stays. Then: read the change, CI, sizes (hygiene has no file in its scope), **Ben's word by button**, the
   notices, the merge, the pull, a line with both heads, the closeout of the worktree `kind-push-advisory`.
4. **PR #520** (#447, builder t447-reproof-failure): reviewed at `e49c243`, three advisories (pull/520
   issuecomment-8099537992), all answered at `c412ce1`; the change is read and holds, hygiene skips with exit 0.
   Once its CI is green: the re-proof posted at that head, **Ben's word by button** (the script that reads Green), the merge, the pull, the
   closeout. **PR #524** (#518, builder t518-catalog-plugins) is Green by CI at `021d8c4`, hygiene passes and it is reviewed
   (pull/524 issuecomment-8099885044, two advisories; the rest is #525). The builder makes one more push for F1. It changes `plugins/README.md`, so it keeps Ben's word too.
5. **The check after PR #484** (merged at `61f8c2b`) is not settled: the session can't write the
   character it needs. The result and two ways on stand at the end of section N of the draft advisory
   that #464 names, for the planner. Never in public.
6. **#241's live check** (issues/241 issuecomment-7997138743): at the next edit of
   a root memory file by the Edit or Write tool in the live folder, read whether
   the hook's reminder printed, and note it on #241.

### Waiting

- On Ben: the Decision "Merge PR #523 (the weekly check names a ticket with no kind label)", since the session's
  auto mode blocked the merge call four times; no further try without his yes. One Action in the queue,
  "#295: run one copy script for the builder", on this session's id. Both earlier Actions of 2026-12-26 were done, checked by their raisers and removed (issues/191 issuecomment-8099710210,
  issues/487 issuecomment-8099641011).
- On the planner: its answer on PR #521 (pull/521 issuecomment-8099537518), asked again by message at 18:02 UTC.
- On the owner-queue manager and the docs manager: nothing. PR #519 is merged, #522 is the docs manager's to merge; each
  sends a line before and after, and the pull after it is this manager's.

### In flight

- **t295-odd-syntax,** #295, session e8aa7dc4-723c-4096-a3ed-c5fc9d306e55: high, dispatched 2026-12-26 from
  `f5ad685` on Ben's go (issues/295 issuecomment-8099681326). No PR yet.
- **t518-catalog-plugins,** #518, session 0ccc8bee-7a5f-4b02-a63d-333f985dbcef: low, dispatched 2026-12-26 from
  `f5ad685` under the trial (issues/518 issuecomment-8099717273). PR #524.
- **t447-reproof-failure,** #447, session 46e4f530-d99a-4532-b7a8-dc9160c0a06a: low, dispatched 2026-12-26 from
  `f5ad685` under the trial (issues/447 issuecomment-8099348043). PR #520.
- **t517-no-kind,** #517, session e7879c57-c04d-4963-ab85-55f6e320e03e: low, idle, its work done. PR #523.

Each is on `worktree-<its name>`. No reviewer is running. The last sweep was after PR #516: none
loose.

**Second-trial dispatches of #300,** 2026-12-21 to 2027-01-04: #373, #241, #353,
#420, #368, #434, #425, #436, #449, #203, #463, #468, #460 and
#471, #488, #495, #498 and #496, merged; #447, #517 and #518 open. **Six count as gone wrong,** each for a blocking finding upheld: #436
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
  `local_cebbdac0-e37f-4974-91ef-046c7178ad30`; queue id 2b5c1d3c-7884-46b5-a63f-2a099aee88a1
- tools-docs-manager (the docs lane, #487):
  `local_44738773-607b-4ac2-8ec2-96d91af60650`; queue id bf05d669-cfa8-4590-ae25-24b642a563d7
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

### Decided since the last merged state PR

- 2026-12-26: the go for #295, by button here (issues/295 issuecomment-8099397026).
- 2026-12-26: PR #516 merged at `f5ad685`, on Ben's word by button here (pull/516
  issuecomment-8099288362), t511 closed out; #511 is closed.
- 2026-12-26: PR #513 merged at `14ca22c`, on Ben's word by button here (pull/513
  issuecomment-8099160680), its worktree closed out; #366 is closed.
- 2026-12-26: the go for #511, "Start #511", in this chat (issues/511 issuecomment-8098820167).
- 2026-12-26: PR #509 merged at `5809699`, on Ben's word by button here (pull/509
  issuecomment-8098408163), t507 closed out. Step 2 of #191 is next, by Ben's hand, on the planner's
  steps.
- 2026-12-26: PR #506 merged at `e3e33fa`, on Ben's word by button here (pull/506
  issuecomment-8098189601), its worktree closed out; what is left of #366 stands there
  (issuecomment-8098193557).
- 2026-12-26: PR #503 merged at `abaffa1`, on Ben's word by button here (pull/503
  issuecomment-8097965436), t192 closed out.
- 2026-12-26: PR #505 merged at `55ecabd` and PR #484 at `61f8c2b`, each on Ben's word by button here
  (pull/505 issuecomment-8097291356, pull/484 issuecomment-8097213464); t496 and t464 closed out.
  #505 crossed with #504 by five seconds (pull/505 issuecomment-8097440277): read `main` in the same
  call as the merge while another lane has a PR with Ben's word.
- 2026-12-26: the go for #507, by button here (issues/507 issuecomment-8097293756).
- 2026-12-26: PR #501 merged on Green at `46ecd39`, t498 closed out (pull/501
  issuecomment-8096522574).
- 2026-12-26: PR #500 merged at `5c8d6b5`, on Ben's word by button here (pull/500
  issuecomment-8096508788), t493 closed out. A pull that fails with "no such ref was fetched"
  met another session's fetch: check that nothing moved, then run the pull's steps again.
- 2026-12-26: PR #497 merged on Green at `bf8ea5b`, t495 closed out (pull/497
  issuecomment-8096220937).
- 2026-12-26: PR #490 merged at `d1d2b1b`, on Ben's word by button here
  (pull/490 issuecomment-8096088003).
- 2026-12-26: the go for #493, by button here (issues/493 issuecomment-8096012191), and for
  #192's rest (issues/192 issuecomment-8095985342).
- 2026-12-26: PR #489 merged at `99ae7dd`, on Ben's word by button here
  (pull/489 issuecomment-8095695662).
- 2026-12-26: PR #480 merged at `d899988`, on Ben's word by button here
  (pull/480 issuecomment-8094471846).
- 2026-12-26: #203 closed, both runs proven (issues/203 issuecomment-8094200797).
- 2026-12-26: PR #476 merged at `dead05c`, on Ben's word by button here
  (pull/476 issuecomment-8094079595).
- 2026-12-26: PR #478 merged at `33146f1`, on Ben's word by button here
  (pull/478 issuecomment-8093765678).
- 2026-12-26: PR #481 merged at `c867cc5`, on Ben's word by button here
  (pull/481 issuecomment-8093604482).
- 2026-12-26: PR #475 merged at `9531dee`, on Ben's word by button here
  (pull/475 issuecomment-8093195398).
- 2026-12-26: PR #469 merged at `1e58640`, on Ben's word by button here
  (pull/469 issuecomment-8092819596).
- 2026-12-26: PR #467 merged at `f091e77`, on Ben's word by button here
  (pull/467 issuecomment-8092560217).
- 2026-12-25: PR #466 merged at `d09a87b`, on Ben's word by button here
  (pull/466 issuecomment-8070155589).
- 2026-12-25: the go for #192, after #468, by button here (issues/192
  issuecomment-8069685814).
- 2026-12-25: PR #453 merged at `ebdacbe` and PR #442 at `17e4031`, each on
  Ben's word by button here.
- 2026-12-25: the go for #459 and #464, by button here (issues/459
  issuecomment-8069009717).
- 2026-12-25: one plan comment on #464 deleted, on Ben's word by button here
  (issues/464 issuecomment-8069079846).
- 2026-12-25: PR #465 merged on Green at `490e08e` (pull/465
  issuecomment-8069356789).
- 2026-12-25: PR #462 merged at `a3a7359`, on Ben's word by button here
  (pull/462 issuecomment-8069260669).
- 2026-12-25: PR #457 merged on Green at `4a65318` (pull/457
  issuecomment-8068642553).
- 2026-12-25: the go for #454, by button here (issues/454
  issuecomment-8067147026).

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

- Never pipe the dispatch script with `2>&1` in PowerShell 5.1: git's
  progress line on stderr becomes an error, and the script stops after
  the worktree add. Check the half-made worktree, remove it if clean,
  and run again without the redirect.
- The git-guardrails hook reads a search pattern too: a grep for the push command, run from `main`, is refused.
  Use the Grep tool.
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
- Never `cd` (Bash) or `Set-Location` (PowerShell) into a builder
  worktree: the harness moves the session's working directory there.
  Use `git -C`, or run a script by its full path.
- A builder's review agent uses `git diff --merge-base origin/main` as it stands: with
  `git -C <path>` no rule covers it, and the call is refused (#496).
- A `.pth` or other file Python reads is written with `-Encoding ascii`
  in PowerShell 5.1; `utf8` adds a byte-order mark (#251).
