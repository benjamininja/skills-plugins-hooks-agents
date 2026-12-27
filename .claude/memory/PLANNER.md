# PLANNER: state of the Tools planner

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in
[PROJECT-RULES.md](PROJECT-RULES.md); this file is state. GitHub issues are
the record; this file links to them and does not repeat them.

**Shape (Ben, 2026-11-22, #243: "One Current block").** One Current block,
then Reference. Each state-back rewrites Current in place. Older state is
in this file's git history:
`git log -p origin/state/tools-central-planner -- .claude/memory/PLANNER.md`.

Last state-back: 2026-12-27, 13:30 UTC, before a clear.

## Current

### Saved

2026-12-27, 13:30 UTC, by session 31132dbe-bf60-417a-b5e8-538f8d17ff20 (app id `local_067af4c2-4976-499b-9490-ff0135bdfd03`,
which a clear keeps). **Prepared,** at the 300K alarm, 20 minutes after its start. Compacts since the last clear: 0.
**This planner clears itself as its turn ends, and tools-docs-manager sends the start line** (Ben's standing answer, #426
issuecomment-8121241937; the steps are in PR #538's `reset.md`). A start line that Ben typed means that it failed: say so on #426.
The app refused the clear twice, at 13:29 and 13:30 UTC, since messages waited; the third try is the last. The general manager and the owner-queue
manager asked for a reset at 13:16 and 13:27, and both were on fresh sessions and at work at 13:31, not by this planner. **The first reset of a manager is also the
open check of #426:** does the app take a manager's clear from a planner that a session started?
Sizes: this block 151 lines / 13,800 bytes (budget 300 / 18,000).
The accuracy pass of 2026-12-26, 18:37 UTC, did not check the text of each older ruling under Decided.

### Next

1. **#191, the merge guard for step 5: the try on the throwaway repository.** Lines 1 and 2 came out as wanted; line 3 was refused, since the
   sessions' token lacks Commit statuses: write (issues/191, the comment of 2026-12-27, 13:30 UTC; the five lines are in issuecomment-8120860215).
   **When Ben marks the Action done:** set the mark `re-proof` with his login on pull request 2 of `benjamininja/builder-token-trial`, a new commit
   by the App, the mark again, a plain `gh pr merge 2 --squash`; post the results. If it passes: the text of Green and the manager's call go into
   the PR of 4b, and the body's point "Open, before step 5" is rewritten. If it fails: the login's right goes back to read-only, and Ben gets the
   choice again. Then he deletes that repository. #526 (step 3) is with its builder.
2. **#426: the self-restart stays, a standing rule for every project's planner** (Ben, 2026-12-27, issues/426 issuecomment-8121241937). The docs
   manager sends the planner's start line, else the builder manager, else a session the planner picks. **PR #538** holds the rule text and carries
   `waits:planner`: PR #536 has merged, so **take `main` in now** on its branch `docs/planner-self-restart`, in the worktree of that branch (the version
   line conflicts: 0.9.36 stands), fix F1, F2, F4 and F5 of its review
   (pull/538 issuecomment-8121389944, nothing blocks), push, take the label off; then Ben's word in the general manager's chat. **At this planner's next save** the docs manager sends the line, by the steps in that PR's `reset.md`.
   After the merge: one line to the dynasty and dugout planners (their role files get the same two lines), and the planner's PR in dotclaude for
   `preferences.md`, "Ben clears the planners". Open: the first reset of a manager by a planner started this way, onto #426.
3. **PR #529** (#295, high), as `waits:planner` when it is green again: **the second count.** The first, at `9963834`, was 74 where fewer than 20 is the
   goal (pull/529 issuecomment-8120512968), so a fresh builder narrows the reader first, by section P, last part. The way to count stands in local memory
   (`count-scripts-for-295`): the PR's reader over all real calls, the checks repeated in Python, then the newly refused through both whole
   hooks. Post counts only. Then two review passes and Ben's word. After its merge tell the dynasty planner.
4. **Rule-text PRs of the planner:** (a) PR #536 is merged (names only, no entry ids): both checkouts are at `cd723f3`; one line to the dynasty and dugout planners, for the heads of
   their queue files, and see whether #527 and part 6 of #528 are closed with it. (b) step 4 of #191, with step 3: the App's text is data, what a builder does when GitHub refuses its token, who builds a
   workflow file, and the merge guard if it passes.
5. **The general lane:** PR #535 (#54) is merged (`bb80381`); Ben's Action with the four links stands in the queue. Count one day's cut after #477's pull and post the number there.
   **The owner-queue lane:** #347 (low, findings 11, 13 and 14) was being dispatched at 13:31 UTC. After its merge #226 gets its
   body, tier and brief.
   **The docs lane:** PR #537 (#533, the baseball guide) is read against `main` at `44ccd74`, no breach (pull/537 issuecomment-8121159990); left are
   the re-proof and the merge. **#528** is Ready and carries `waits:planner`: its brief, and the order of PRs #537 and #538, since #538 makes two places of the
   guide untrue (issues/528 issuecomment-8121453270). #537 takes `main` in and merges at a new head.
6. **#427:** how the evening of 2026-12-26 went (word at 18:30 UTC, two managers saved by 18:37, the docs manager after PR #522, #295's builder last)
   and the morning after it (start line 12:17 UTC, two resets by 12:18, the brief to Ben only 12:43): how long, who was asked twice, what was lost, and whether `references/day.md` takes Ben's softer form (merges in
   hand go on). **#472, the map:** left are which sessions have to be open, and whether a full machine slows the work, or closing it, since
   every ticket under it is closed (issues/487 issuecomment-8100475141, which also asks whether #401's card belongs in In Progress); about
   2027-01-09 count again against issues/493 issuecomment-8095933989.
7. **#430** (plan it with Ben) and **#401's second PR** (each session writes its own queue entries); Dugout Standard moves over to the lanes when #401 closes.
8. **The state PR** from this branch: Decided is long since #441. Ben's word for the merge.
9. **#515** (the restore guide), the planner's own PR in dotclaude, after #432. **#456** (human-led): nothing before the count of 2027-01-04.

**Later, each with its trigger**

- **The git hook's file, one writer at a time:** #295 first, then #200, #213. #295 takes the first half of #200; its body and tier are set
  again when #295's PR has merged.
- **The mod's file, one writer at a time:** #347, then #226, which is blocked by it. The planner brings each body up to
  date when its turn comes; #226 gets its tier and brief then.
- **#359:** whether a builder's settings bind the `web-fetch` subagent; then the web line in the rules.
- **#431 and #432** (dynasty's #1029 waits on #431): when it is settled who builds in `project-memory-template`, and from which checkout. Until then the
  `check-in-hygiene` run at re-proof reads nothing (#410 issuecomment-8005265081).
- **The deny rule for a project's database server** (template and setup guide, #433 issuecomment-8070214085): the planner's small PR. The
  `git fetch` gap goes with #192.
- **#51, #52** take the vendored skill updates; Ben chose Hold on #43.
- **#233** starts with the host's documentation, so its find-out needs Ben's button first.
- **#209:** ask the dynasty planner whether it can go.
- **Section J of the second draft advisory** (from #379) is open.
- **Actions to write later:** #235 step 11, after dynasty's prune and the Fabric clone check; #193's second ruleset, after #191; the account
  setting of #371 (issuecomment-7259107035).

### Waiting

- **On Ben:** a queue Action, "One right is missing on the token this machine uses: Commit statuses", `Session:` 31132dbe-bf60-417a-b5e8-538f8d17ff20
  (sent to the general manager, its place in the file not checked yet). The merge word for PR #538 is asked by the general manager. The four links of #54 stand in the queue.
- **On the general manager:** a fresh builder for PR #529, then `waits:planner` there; #526.
- **Running in the background of this chat:** nothing. No subagent.

### Peers

A send to a session's app id reaches it and starts it when it is not running;
a send by name does not (issues/356 issuecomment-8004565828). The app ids hold
across a clear; the other managers are in the app's session list.

- tools-builder-manager: `local_16fb63ef-dbeb-445a-8e53-894900befbd4`
- tools-owner-queue-manager: `local_cebbdac0-e37f-4974-91ef-046c7178ad30`
- tools-docs-manager: `local_44738773-607b-4ac2-8ec2-96d91af60650`
- dff-planner: `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`
- dugout-standard-planner: `local_c7832ab2-0100-4f84-8ce1-b1984368d05a`
- personal-assistant: `local_28031f8d-7a44-45fd-be03-942abadaed2a`

### Reads and checks due

- **2026-12-30:** the assistant's first weekly report goes on #396. A baseline that is up
  two weeks running goes to Ben by button.
- **2027-01-04, one run of `tools/usage.py` over 2026-12-21 to that day,** and from it: ADR-0022's first
  count (#449), by role; resets, typed compacts and app compacts apart, split at 12-24 (#405
  issuecomment-8036603942); the trial of #300 with Ben's button (two of its dispatches count as gone wrong, #436
  and #463; the list is in the tools manager's state file); the wave-manager trial (#323); one button on the
  model, then #403 is lifted; and #456, late and lost messages before and after
  `d09a87b`, with Ben's question (issues/456 issuecomment-8068258314). Leave the exam's sessions out of it: their
  transcripts stand under the names `exam-old` and `exam-new`.
- **End of January:** ADR-0022's count for planners alone.
- **#376:** after ten two-pass PRs and ten reviewed role PRs, the token counts and Ben's button.

### Decided since the last merged state PR

State PR #441 is merged (`500a008`, 2026-12-24). One line per topic; the reasons stand at the links.

**Ben, 2026-12-24 and 25**

- The save at 300,000 for all as a test, the deny lists, "Competence first" (#405 issuecomment-8044464758); the automatic compact at 500,000 for
  Opus 5.6 and 400,000 for the others, by his hand (issues/449 issuecomment-8046287883); #405 is the focal point.
- The accuracy pass at the end of the day (#427 issuecomment-8044727734); the managers' reset belongs to the planner's "Good morning"
  (issuecomment-8066694692, issuecomment-8068486761); the daily routine, told to any one planner (issuecomment-8070088931).
- The chat `tools-planner` stays the planner's (#417 issuecomment-8042783185); a sent start line gives a role only when it is free
  (issues/443 issuecomment-8067226317, issuecomment-8068908711); #456 is counted first; the label `waits:planner` (issuecomment-8068908236).
- The exam for #404 (issuecomment-8069358770), PR #466 merged as `d09a87b`, no rule lost (issuecomment-8070103693).

**Ben, 2026-12-26**

- Lanes text before #474 (issues/401 issuecomment-8093122356); the queue is read every 15 seconds; the CPU work is one map (#472).
- #343 cut to submitted answers (issuecomment-8094623597); all seven rules of #212 (issuecomment-8094679205); two questions at most and one yes for
  all three projects (issues/486 issuecomment-8094679196); a go asked while he is away is a queue Decision (#212 issuecomment-8093921763).
- The boards: "Safety first" (#357 issuecomment-8093679997); milestones, labels and boards by one standard (issues/487 issuecomment-8095060674,
  issuecomment-8095096770); five columns, GitHub fills In Review (issuecomment-8096406121); a kind on every ticket (issuecomment-8098699503);
  `human-led` with the Assignee (issuecomment-8098300810). Featured: #472, #427, #401, #191, #295.
- Go for #474, #192's rest, #366's text (issues/366 issuecomment-8095549817), #493 (issuecomment-8095942486), #507 (issuecomment-8096973735).
- #191: the Windows timer (issuecomment-8096909015); the trial with a throwaway repository (issuecomment-8098605091).
- #295: the smaller way (issuecomment-8099306492). #185: names only, his own project on top. The git guard refuses when it fails (#511).
- dotclaude PRs #25, #26 and #27 of that repository are merged on his word. The three rule lines of PR #521.
- The seven talks with the docs manager (issues/487 issuecomment-8099370618): #53, #54, #50, #215, #426, #226, #382.
- The soft end of the day (issues/427 issuecomment-8100272320).

**The planner, 2026-12-24 to 26**

- Part two of #443 reads the claim at one event (issuecomment-8069752827); #433's eight facts (issuecomment-8070141563, issuecomment-8070141815).
- #493 in place of a waiting line (issues/472 issuecomment-8095149073); the assistant runs the weekly check (issues/487 issuecomment-8094936984); the
  owner-queue pack cut to three points (issues/438 issuecomment-8096581687); F2 and F3 of PR #504 went into #234.
- #191: no live key in the template, and the drift check skips optional keys (issuecomment-8098170864); the trial leaves out a workflow start and
  a push to `main`. The check after PR #484 is closed with no ticket (the draft advisory, end of N).
- #447: a failed step prints all but the `(pass)` lines (issuecomment-8099269263); the catalog lists the plugins written here (issues/518
  issuecomment-8099269434).
- 2026-12-27, Ben by button: go for #526, the trial of #426; in the queue: merge PR #530, and #185's review by the plain form.
- 2026-12-27, Ben by button here: "Try it" for the merge guard of #191; "One more try" for #426.
- 2026-12-27, Ben by button here: the self-restart stays, and who sends the line (issues/426 issuecomment-8121241937).
- 2026-12-27, the planner: #347 is low, without findings 12 and 15, by a count of the records (its body).
- 2026-12-27, the planner: `/deep-research` stays in `ask-matt` (issues/53 issuecomment-8120788382); #344 cut to one change, no queue read after each tool
  call, by a count of 26,897 calls on 2026-12-26 (its body).
- 2026-12-27, the planner: #527 needs no script, a pipe into `grep` does it; #528 is low, after #54, and the README's credit table loses its pin
  column; the proof of #53 and #54 is the touched tests alone (issues/53 issuecomment-8120189030).
- 2026-12-26, evening: #53 and #54 are low, #525 is folded into #54, #226 is blocked by #185, #344 and #347 (issues/487 issuecomment-8100153419).

## Reference

Cut to what still holds on 2026-12-25; the older text is in this file's history.

### Role

- **Tools-central-planner** plans `benjamininja/skills-plugins-hooks-agents` since 2026-11-07, the owner-queue mod
  included since 2026-11-24 (#137 issuecomment-7132702847).
- Answers for: tickets, tiers, `Profile:` lines and briefs here; rulings on findings and on builders' PRs when a
  manager asks; `PROJECT-RULES.md`, the `session-rules` text and ADR-0018; the baseball handoff document.
- The dynasty planner reads this project's changes to workflow files as lead on that text (`PROJECT-RULES.md`).

### Facts of this project

- **Draft advisories.** The detail of an unfixed guard finding goes only there, and the public ticket gets a
  pointer. GHSA-27j5-qx96-v8w3 is full (65,514 of 65,535 characters). New detail goes in GHSA-rmcm-hp7c-7x2x
  (46,834 on 2026-12-26). Read it fresh before each write and write the whole text back:
  `gh api repos/benjamininja/skills-plugins-hooks-agents/security-advisories/GHSA-rmcm-hp7c-7x2x --jq .description`.
- **Planner PRs** come from a worktree of their own on a fresh branch from `origin/main`; this branch's worktree
  stays on the state branch. `/security-review` runs on the committed diff before the PR.
- **ADR numbers:** the last one on `main` is 0023.
- **`venv:` lines in briefs:** `light` for a ticket proved by pytest or one that may change the catalog (Ben, #349);
  `no` for one proved by the plugin's own test command alone.
- **Two PRs that set the same version** do not conflict in git: the second to merge goes one higher (PR #352).
- **`tools/build_catalog.py`** can leave a change of line endings only in `CATALOG.md`: look with
  `git diff --ignore-cr-at-eol`, and drop it.
- **A builder writes nothing under `.claude/`,** so an agent file or a rules file there is the planner's PR (#247).
- **`GEMINI.md` and `.agents/`** belong to Ben's Gemini session; leave them.

### Ways of working that were paid for

- Read what the code does today, and search open issues and PRs for the same file, before a design question or a
  new ticket (#137, #245).
- A question on safety or trust gets a second, critical pass before the recommendation (#247).
- "Done", or a ticked Action without output, is checked before it is recorded. An Action says what the screen shows
  on a pass and on a fail (#247).
- Read a PR's comments before asking for its approval; an unmerged PR written before a move or a role change goes
  stale without a conflict (#184, #227).
- Check what each proof command leaves behind: a worktree that is not clean defeats the closeout (#250, #254).
- A date only a session remembers is missed: put the trigger on the server (#203).
