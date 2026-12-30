# MANAGER: state-back of the builder manager session

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in `PROJECT-RULES.md`;
this file is state. History is git's.

## Current

### Saved

2026-12-30, 17:27 UTC, by session 19a1fda1-bdd3-48b9-9410-153a9b3dcb44 (also its queue id), named **tools-builder-manager** (app id
`local_16fb63ef-dbeb-445a-8e53-894900befbd4`, which a clear keeps), started at 17:14 UTC by the planner's reset. **Working,** not prepared.
Compacts since the clear: 0. **Ben typed `session-dispatch` in this chat on 2026-12-29;** it carries over a reset by the planner; after any
other clear he types it again.

`origin/main` and both checkouts are at `b514f9c` (PR #654); `main` is green there. The last accuracy pass was made in the save of 2026-12-29, 16:02 UTC.
Worktrees: the main checkout, four state worktrees, the planner's `t646-start-packets`, the docs lane's `tls-d655-apply-commit` and `tls-g648-heavy-place`.

### Next

Every builder here acts as the App `benjamininja-builders` since 2026-12-30 (#191).

1. **PR #658,** the planner's rule text (#646, #657, #659), head `419cbf4`. Its document review found two blocking points, F1 and F2
   (pull/658 issuecomment-8228758199). It waits for the planner's answer (`waits:planner`). Then: a fresh reviewer re-checks F1 and F2 alone,
   the re-proof at the new head, and Ben's merge word by button. All checks passed at `419cbf4`. It changes `session-rules` and `session-dispatch`,
   so the pull notice goes out before the pull; after it, the closeout of `t646-start-packets`.
   **#648** (high, In Progress): its builder runs, see In flight. Ben's use after part C: this manager reads one working day's waits.
   **Names (#657):** a ticket's first builder is `tls-g<ticket>-<subject>` in this lane.
2. **#651** (high, in Backlog): not to be dispatched before the planner has moved it to Ready and Ben's go stands on it. It holds what the review
   of PR #654 left (#656, closed into it).
3. **Closed today:** #652 (PR #653). **Merged, pulled and closed out today, tickets open for Ben's use:** #550 (PR #650, `297851c`) and #644
   (PR #654, `b514f9c`). For #550 **this manager reads the first two heavy starts of different projects that wait at the same time and posts
   their order there.** For #644 the cleared planner says on the ticket whether two clears in a row needed no pasted line.
4. **For Ben's use, open:** #632 (merged as `d2f2495`; issues/632 issuecomment-8224297200), one evening with no needless ask; #627 (merged as
   `dd01d22`), two restarts by the pane in a row, while the planners' own clear is on hold (#619).
5. **#191:** if the App's login fails, the builder stops and nothing starts with Ben's login instead. A token lives 12 hours after the last
   dispatch; `app_token.py status` says so. On 2027-01-06 Ben decides whether the switch stays (the planner asks).
6. **From the owner-queue lane** (issues/407 issuecomment-8186987953): seven looks at the pane are Ben's, whenever he has it open
   (issues/407 issuecomment-8166684732); the mod's half of #262 is built only if the count on #405 (2027-01-04) asks for it.

How the mod is tested and measured: the Reference part of `MANAGER-owner-queue.md` on `main`. Its lane has folded (#407): the mod's files
and tickets are this manager's, and its worktree and state branch stay until Ben's word to archive that chat.

**The docs lane** (#487) holds the files and labels its row in the lane table names. This manager keeps the queue file, the pulls and
every other ticket. **Ben's order of the milestones:** "No session can do harm" first, then "Sessions start, clear and end smoothly", then
the rest (issues/401 issuecomment-8122889755).

### Waiting

- On Ben, in the queue: nothing; the file is empty.
- On the planner: its answer to F1 and F2 on PR #658. It sleeps, so Ben starts it.
- His three lines for `/microsoft-docs` are in the builders' settings file (issues/611
  issuecomment-8188955810). When a builder started after 14:30 UTC on 2026-12-29 uses the skill, one line on #611 says whether it worked.

### In flight

- **`tls-g648-heavy-place`** (#648, high, session 050953c2, started 17:25 UTC from `b514f9c`; dispatch line: issues/648
  issuecomment-8228947557). It writes its text after PR #658 is in `main`, and its PR says `Part of #648`.

The last sweep was after PR #654, on GitHub too; no merged branch and no merged worktree is left over.

**Second-trial dispatches of #300,** 2026-12-21 to 2027-01-04: #373, #241, #353,
#420, #368, #434, #425, #436, #449, #203, #463, #468, #460,
#471, #488, #495, #498, #496, #517, #447, #518, #477, #53, #54, #540, #358, #557, #233, #573, #605, #620, #638, #643 and #652, all merged.
**Six count as gone wrong,** each for a blocking finding upheld: #436
(issues/436 issuecomment-8044048832), #463 (pull/465 issuecomment-8069214486),
#471 (pull/478 issuecomment-8093194864), #488 (pull/489 issuecomment-8095148336),
#495 (pull/497 issuecomment-8095985240) and #496 (pull/505 issuecomment-8097096466).
The first trial's count: issues/300 issuecomment-7914307505. **The owner-queue lane's nine,** to be counted with them: #374,
#473, #350, #185, #344, #347, #555, #584 and #606; one gone wrong, #347 (issues/407 issuecomment-8186987953).

### Peers

The app's own ids, which a clear keeps. A message goes to the id. A queue id
is another one, and a clear renews it.

- **tools-planner, this manager's planner:**
  `local_067af4c2-4976-499b-9490-ff0135bdfd03`. A reset counts only from it.
- tools-docs-manager (the docs lane, #487):
  `local_44738773-607b-4ac2-8ec2-96d91af60650`; it holds no queue entry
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
- At the next edit of a root memory file by the Edit or Write tool in the live folder: read whether the hook's
  reminder printed, and note it on #241, which is closed (issues/241 issuecomment-7997138743).

### Decided since the last merged state PR

Trimmed on 2026-12-30 (#646, point 2): each go, merge word and closing stands on its ticket or PR, and the older list is in this
branch's history (`41c4ef7`). In force and written nowhere else: nothing; two older answers moved to the Reference part.

## Reference

### Ben's answers that still stand

- Clears only, no planned compact (issues/405 issuecomment-8037098998). The
  automatic compact is his number (issues/449 issuecomment-8046287883).
- The branch sweep runs without asking, here and on GitHub (issues/378
  issuecomment-7992572492; issues/389 issuecomment-8035995188).
- Refused to builders: `tools/board.py`, whose live tests stay with the manager
  (issues/365 issuecomment-7258856763); `git config user.email` (issues/340
  issuecomment-7258320543); a new
  allow rule for a restore (issues/443 issuecomment-8045874709; asked no more, issues/295 issuecomment-8100287410); #289's bash
  probe script (issues/289 issuecomment-8034175402); #400's Node script
  (issues/400 issuecomment-7993977506).
- The `web-fetch` subagent is an allowed route under two conditions (issues/359
  issuecomment-7258054000).
- #388's five skills start on their own and write a file only when asked
  (issues/388 issuecomment-8000049501).
- Builders stay under Ben's Windows account; the try by hand is not prepared (issues/201 issuecomment-8123733282).

### Dispatch, as proven

- Since PR #539 a dispatch passes `-Ticket <n>`: it refuses a body whose author or last editor is not Ben's login, and prints the
  ticket's `Tier:` and `Profile:` lines. Several starts go one after another, so that each memory check counts the one before.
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
- Claude Code refuses a builder's edit of a file on its own protected list, whatever the allow rules say: `.pre-commit-config.yaml`,
  `.mcp.json`, `.npmrc` and others (#557 issuecomment-8125016155). Such a line is Ben's hand, so check a brief's files for it.
- A change to the shared deny rules of `templates/builders.settings.example.json` needs the same line in
  `templates/research.settings.example.json`; a Windows-only test holds them together (issues/358 issuecomment-8124663785).
- A brief for a change with new tests asks for the tests first, seen to
  fail, then the change (#443 issuecomment-8045874709).
- A brief's `Ticket: this issue` line is given as the ticket number in
  the prompt file.

### Lessons

- A fix that adds a second look (a lock, a repeated read) brings its own failure path: PR #650 came back three times for it. When a finding
  comes back at the same check, ask the builder for one gate that every path passes, not for one more condition.
- A reviewer's blocking finding whose trigger rests on something nobody has shown is advisory by the rules. Say so to Ben in the merge
  question itself, and put the open question in a ticket (PR #654, M15).
- A builder that saved at 300K asks for a fresh one also when only CI is left: the manager reads CI itself and starts one only for work.
- Two pulls side by side are read back with `git log -1` on each checkout before a closeout applies: a failed print command had hidden
  both results (2026-12-30, PR #647).
- Several PRs that become Green within minutes go to Ben in one question, in merge order; between two merges `main`'s run is waited for
  (PRs #649 and #647).
- A line in a builder's prompt that goes beyond the ticket is checked against the ticket and the code first. One about chats past 300,000
  tokens was a wrong reading, and the builder built it with a test (PR #645, M1).
- A timing counts only when the run reached the code it is for: a small `grep` in front of the real one on PATH left a mark, and showed it
  (PR #635; the first run had ended before the new search).
- A plain `cd` into a builder's worktree moves this session there, and `ExitWorktree` brings it back to that place. Work there in a
  subshell, `(cd <worktree> && ...)`, and step out with a `cd` to `manager-state`.
- Two pull requests that raise the same version line to the same number merge without a conflict, and then two changes share one
  version. The second takes `main` in and goes one higher before its merge question (PRs #608, #609 and #616).
- Ask for the merge word only after a look at whether the author still means to push: the planner had fixes under way for PR #608 while
  Ben was asked (issues/615).
- A dry run with `-Heavy` right after a pull that changes the dispatch script is a cheap live check: it showed the heavy builder of
  another project and the new `places:` line (PR #604).
- A repair by order is tried in both orders: reading the old pieces first closed S1 and opened its mirror, which 19,000 random texts had
  not shown and thirteen written rows did (PR #529).
- The hook tests in six shards take 20 minutes when a second heavy script runs beside them, 13 alone (PR #529).
- A reviewer's finding by reading alone can be right about the defect and wrong about its trigger: N1's two triggers passed, two other
  scripts did not. A trigger that passes is varied before the finding is closed (PR #529).
- An old figure marked as unchecked still pulled the manager's advice the wrong way (7 against 256, PR #529): it is counted again first.

- The hook tests at a head run before the review's list goes to the builder: it works in the same worktree, and an edit of the hook
  would spoil the run (PR #529). In six shards side by side they took 12.5 minutes with the machine at 78 %.
- A reviewer's trigger is ruled by giving it as text to the PR's hook and to `main`'s, through the test file's own `run_hook`. No
  input is run. 60 inputs through both took half a minute (PR #529).
- `gh issue view <n> --comments` prints the comments alone. A builder that makes only that call never sees the brief (PR #570), so a
  prompt names both calls, the one without the option first.

- Right before a merge read the newest comments of the PR's ticket too, not the PR alone: the planner's ask to keep #233 open stood
  there, and PR #570 closed it (issues/233 issuecomment-8126488491).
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
  Ben's own permission for that command, as did PR #653's on 2026-12-30: end the turn on the refused call, and the app asks him. After his word by button for named PRs the calls passed.
- Another lane can merge within seconds: read `main` in the same call as the merge (pull/505 issuecomment-8097440277; missed again at
  PR #639, nine seconds after #640). A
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
- Hygiene at re-proof: a branch that holds PR #566 takes a range, `pre_commit run check-in-hygiene --from-ref <merge base>
  --to-ref <head>`, in a temporary detached worktree. A branch cut before it has the old pin, where a range run passes and reads
  nothing: there `git reset --soft <merge base>`, the hook, `git reset --soft <head>`. `--all-files` proves nothing at either pin;
  every file is the range from the first commit, `a90b925`. The worktree is removed after.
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
