# MANAGER: state-back of the builder manager session

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in `PROJECT-RULES.md`;
this file is state. History is git's.

## Current

### Saved

2026-12-30, 14:31 UTC, by session 4e3bdc60-cd6b-4fee-b462-164f0a839a45 (also its queue id), named **tools-builder-manager** (app id
`local_16fb63ef-dbeb-445a-8e53-894900befbd4`, which a clear keeps), started at about 13:29 UTC by the planner's reset. **Prepared,** at
300,000 tokens. Compacts since the clear: 0. **Ben typed `session-dispatch` in this chat on 2026-12-29;** it carries over a reset by the
planner; after any other clear he types it again. What reaches this manager after this save goes on its ticket.

**Two builders run** (In flight). No reviewer, no test run and no background command of this manager.

`origin/main` and both checkouts are at `0e89f2a` (PR #641). `main` is green there.
The last accuracy pass was made in the save of 2026-12-29, 16:02 UTC.
Worktrees: the main checkout, four state worktrees and the builders of #632 and #550. The Decided list empties when
the state PR merges; the last was #453, so one is due at a check-in with Ben. Size of this block: 198 lines / 16,976 bytes (budget 300 / 18,000).

### Next

**2026-12-30.** The login switch of #191 is made and checked: every builder here now acts as the App `benjamininja-builders`.

1. **#632** (medium): **PR #645** went back to its builder `t632-idle-ask` at `cdd1192`, with the one message of its round: F1 (blocking) and
   M1, this manager's own find (pull/645 issuecomment-8223636782), on the planner's ruling (pull/645 issuecomment-8223815197). Its answer: pull/645 issuecomment-8223901972, new head `6eef497`; it reports when CI is green. Next, at the
   new head: a fresh reviewer re-checks F1 and M1 alone, then CI, `reproof.py`, the hygiene hook, Ben's word. The first review cost
   100,638 tokens (for the ruling comment). The ticket stays open for his use, one evening with no needless ask.
2. **#550** (high, Ben's priority of today): its builder `t550-heavy-line` works on the waiting line for heavy builders. At its PR: **two
   review passes** at `high`, started at once, one list; CI, the hygiene hook, `claude plugin validate`; then Ben's word. Before the pull
   the usual notice, after it one line to the managers of the other two projects, as the ticket's last part says. #551 is closed.
   **PR #639** (`6600864`) **and PR #641** (`0e89f2a`, #638) **are merged,** pulled and closed out; #427 stays with the planner
   (issues/427 issuecomment-8222722632).
3. **#627 is merged and live** (PR #634, `dd01d22`, mod 0.25.0; issues/627 issuecomment-8222410065) and stays open for Ben's use: two
   restarts by the pane in a row. The planners' own clear is paused until then (#619). **#631 (high) comes after #632,**
   the same files, one writer at a time, on Ben's go by button, and only once he has chosen on #619: one of the two answers replaces it
   (the planner, issues/632 issuecomment-8222963789). How the mod is tested and measured: the Reference part of `MANAGER-owner-queue.md` on `main`. The prompt of #631
   also names private evidence; its places stand in this machine's memory of this project, not here.
4. **The Action after #614 is done** (issues/614 issuecomment-8220530836): Ben put the line in, and the guard reads the terminal tool. The
   settings file's pull request in his configuration repository, and the word to the other planners, are the planner's.
5. **Step 5 of #191, the live check is done and recorded** (issues/191 issuecomment-8221776557): both lines hold. If the login fails, the
   builder stops and nothing starts with Ben's login instead. A token lives 12 hours after the last dispatch; `app_token.py status` says
   so. On 2027-01-06 Ben decides whether the switch stays (the planner asks).
6. **From the owner-queue lane** (issues/407 issuecomment-8186987953): seven looks at the pane are Ben's, whenever he has it open
   (issues/407 issuecomment-8166684732); the mod's half of #262 is built only if the count on #405 (2027-01-04) asks for it.

**A docs lane is open** (#487): tools-docs-manager holds `docs/` without `docs/adr/`, the READMEs, `.claude-plugin/`, milestones, labels
and board 4, label `lane:docs`. This manager keeps the queue file, the pulls and every other ticket.

**The owner-queue lane has folded** (#407, closed 2026-12-29): `plugins/owner-queue/`, its tests and the pane's tickets are this
manager's. Its worktree and state branch stay, on Ben's word to archive that chat.

**Preparing is shared by milestone since 2026-12-27, building stays by lane** (issues/401 issuecomment-8122576289): a manager posts a
"Draft body" and sets `waits:planner`. The open catalog tickets belong to the
docs lane since PR #546 merged (issues/401 issuecomment-8122655671). **Ben's order of the
milestones:** "No session can do harm" first, then "Sessions start, clear and end smoothly", then the rest (issues/401
issuecomment-8122889755).

**One merge at a time,** and `main`'s run is green before the next.

### Waiting

- On Ben, in the queue: nothing; the file is empty.
- His three lines for `/microsoft-docs` are in the builders' settings file (issues/611
  issuecomment-8188955810). When a builder started after 14:30 UTC on 2026-12-29 uses the skill, one line on #611 says whether it worked.

### In flight

`t632-idle-ask`, session 394420da-b1e0-4447-b020-c2bb72ffac63, worktree and branch `worktree-t632-idle-ask`, medium, not heavy, started
with `-NoSetup`. Its PR is #645.
`t550-heavy-line`, session a1ce4b66-64f4-4fd3-9502-1fcf83ee0f8d, worktree and branch `worktree-t550-heavy-line`, high, not heavy, light
environment.

The last sweep by this manager was after PR #641, on GitHub too; no merged branch and no merged worktree is left over.

**Second-trial dispatches of #300,** 2026-12-21 to 2027-01-04: #373, #241, #353,
#420, #368, #434, #425, #436, #449, #203, #463, #468, #460,
#471, #488, #495, #498, #496, #517, #447, #518, #477, #53, #54, #540, #358, #557, #233, #573, #605, #620 and #638, all merged. **Six count as gone wrong,** each for a blocking finding upheld: #436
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
  `local_44738773-607b-4ac2-8ec2-96d91af60650`; queue id 60b930e1-bfbb-4810-b5da-74395d0bde85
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

- 2026-12-30: Ben's go for #550, "Start it now", by button here (issues/550 issuecomment-8224091417).
- 2026-12-30: Ben's go for #632, "Start it now", by button here (issues/632 issuecomment-8223068222).
- 2026-12-30: Ben's word for #641, "Merge", by button here (pull/641 issuecomment-8222883670); merged as `0e89f2a`, closed out. It
  closed #638.
- 2026-12-30: Ben's word for #639, "Merge", by button here (pull/639 issuecomment-8222683562); merged as `6600864`, closed out.
- 2026-12-30: Ben's word for #634, "Merge", by button here (pull/634 issuecomment-8222273341); merged as `dd01d22`, closed out.
- 2026-12-30: Ben's word for #635, "Time again, then merge", by button here (pull/635 issuecomment-8222162146): 0.64 seconds; merged as
  `6148d90`, closed out. It closed #633.
- 2026-12-30: Ben's yes to one timing of #633's hook on a real log, by button in the pane (issues/633 issuecomment-8221895050).
- 2026-12-30: Ben's go for #633, "Start it now", by button here (issues/633 issuecomment-8221500564).
- 2026-12-30: Ben's "Stop it, switch first" for the builder of #627, by button here (issues/627 issuecomment-8221319492).
- 2026-12-30: Ben's go for #627, "Start it now", by button here (issues/627 issuecomment-8221283003).
- 2026-12-30: Ben pressed Done on the settings line of #614; tested and recorded (issues/614 issuecomment-8220530836).
- 2026-12-29: Ben's word for #629 and #623, "Merge both", by button here (pull/629 issuecomment-8191081819, pull/623
  issuecomment-8191285579); merged as `8318109` and `fe16182`, both closed out. #623 closed #614, #200 and #213; #427 stays open with
  the planner.
- 2026-12-29: #624 merged on Green alone as `be7fa8c` (pull/624 issuecomment-8189964268), closed out. It closed #620.
- 2026-12-29: Ben's word for #621, "Merge", by button here (pull/621 issuecomment-8189705476); merged as `0bc8351`, its worktree closed
  out. #619 stays open with the planner (issues/619 issuecomment-8189705404).
- 2026-12-29: Ben's "Remove it" for the folder `planner-426` and its branch, by button in the pane (issues/426 issuecomment-8188152027);
  all of it is gone, the local branch by his own hand (issues/426 issuecomment-8188217424).
- 2026-12-29: Ben's word for #616, "Merge", by button here (pull/616 issuecomment-8187928040); merged as `4b6dcb8`, its worktree closed
  out. It closed #615.
- 2026-12-29: Ben's word for #609, "Merge", by button here (pull/609 issuecomment-8187655096); merged as `02bb3c4`, closed out. It
  closed #605.
- 2026-12-29: Ben's go for #614, "Start it now", by button here (issues/614 issuecomment-8187382121).
- 2026-12-29: Ben's word for #608, "Merge now", by button here, the review's gaps to follow (pull/608 issuecomment-8187323403); merged as
  `5cf3665`.
- 2026-12-29: Ben set two heavy places in his list of projects (issues/551 issuecomment-8187026005).
- 2026-12-29: Ben's word for #529 and #604, "Merge both", by button here (pull/529 issuecomment-8186370655); merged as `0054e7f` and
  `1c57047`, both closed out. #529 closed #295; #551 stays open for his use.
- 2026-12-28: Ben's word for #601, by button in the pane (pull/601 issuecomment-8165926824); merged as `6fdffc1`, closed out. It
  closed #176.
- 2026-12-28: Ben's answer on PR #529, the small repair, by button in the pane (pull/529 issuecomment-8165084055).
- 2026-12-28: Ben's word for #597, by button in the pane (pull/597 issuecomment-8165084012); merged as `2447bbd`, closed out.
- 2026-12-28: Ben's "Fix it once more" for PR #529, by button in the planner's chat (pull/529 issuecomment-8162182405, the
  planner's record).
- 2026-12-28: Ben's word for #591, by button here, the new limit on outside pull requests named in the question (pull/591
  issuecomment-8160196034); merged as `eca969e`, closed out. It closed #586.
- 2026-12-28: #574 and #359 are closed by the planner on this manager's reports (issues/574 issuecomment-8158892381,
  issues/359 issuecomment-8158893327).
- 2026-12-28: Ben's answer on the license, MIT, by button in the pane (issues/581 issuecomment-8150723486, the planner's record).
- 2026-12-28: Ben's word for #582, by button here (pull/582 issuecomment-8150109633); merged as `3946381`, closed out. It closed #233.
- 2026-12-28: Ben's "Finish it small" for #295, by button in the pane (issues/295 issuecomment-8150024303).
- 2026-12-28: Ben's "Allow it" for the builders' memory-file check, by button in the pane (issues/295 issuecomment-8149003820).
  He put the line in, and it is checked (issues/295 issuecomment-8149225755). The planner puts the same form in `builder.md`.
- 2026-12-27: Ben's word for #578, by button here (pull/578 issuecomment-8127086367); merged as `e8bd51c`, closed out.
- 2026-12-27: Ben's word for #576, by button here (pull/576 issuecomment-8126798591); merged as `7d24a6c`, closed out.
- 2026-12-27: Ben's word for #570, by button here (pull/570 issuecomment-8126373384); merged as `ddd6e06`, closed out. It closed
  #233 against the planner's answer there; reopened (issues/233 issuecomment-8126488491).
- 2026-12-27: Ben's word for #564 and #566, "Merge both", by button here (pull/564 issuecomment-8125509329); merged as
  `0ec6d2c` and `c27d2e0`, both closed out.
- 2026-12-27: Ben's word for #561, by button here (pull/561 issuecomment-8125221522); merged as `eeb7d35`, closed out.
- 2026-12-27: Ben changed the pin line of #557 by hand (issues/557 issuecomment-8125162727).
- 2026-12-27: Ben's word for #560, by button here, and his yes to remove the worktree of dotclaude's merged PR 29 (pull/560
  issuecomment-8124618353); merged as `e2a073e`, closed out; that worktree is gone, its branch stays.
- 2026-12-27: Ben's "Stay as planned" on #201, in the planner's chat: builders stay under his Windows account, and the try by hand
  is not prepared (issues/201 issuecomment-8123733282, the planner's record).
- 2026-12-27: Ben's word for #552, by button in the pane; merged as `1eb3928`, closed out (the last comment on the PR).
- 2026-12-27: Ben wants the managers to help with briefs (issues/401 issuecomment-8123445984).
- 2026-12-27: #549 merged on Green alone as `36b08f7` (pull/549 issuecomment-8123397910), closed out; #201's builder closed out too.
- 2026-12-27: Ben's word for #539, by button here (pull/539 issuecomment-8123017133); merged as `7d791e8`, closed out.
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
  Ben's own permission for that command. After his word by button for named PRs the calls passed.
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
