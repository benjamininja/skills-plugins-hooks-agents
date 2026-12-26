# PLANNER: state of the Tools planner

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in
[PROJECT-RULES.md](PROJECT-RULES.md); this file is state. GitHub issues are
the record; this file links to them and does not repeat them.

**Shape (Ben, 2026-11-22, #243: "One Current block").** One Current block,
then Reference. Each state-back rewrites Current in place. Older state is
in this file's git history:
`git log -p origin/state/tools-central-planner -- .claude/memory/PLANNER.md`.

Last state-back: 2026-12-26, 14:42 UTC, the prep near 300K.

## Current

### Saved

2026-12-26, 14:42 UTC, by session 388cda9f-e339-4f72-a15d-f721f9ce5d3b (app id
`local_067af4c2-4976-499b-9490-ff0135bdfd03`, which a clear keeps). **Prepared** at about 290K tokens, for a clear
during the day. Compacts since the last clear: 0. **Managers:** the general one is at work after a clear by Ben, the
queue one is at work, the docs one is prepared (`d180d67`) and has no work until the text PR of Next, item 2, has merged:
it is not reset before that.
Sizes: this block 160 lines / 12628 bytes (budget 300 / 18,000); the read list 48595 bytes.
**Accuracy pass:** the last one is of 2026-12-25, 15:58 UTC; today the lines this session changed were checked.

### Next

1. **PR #490** (`docs/rules-212-486`, at `d2ce721`, version 0.9.27): the review is answered (pull/490
   issuecomment-8094936554). **When the tools manager says that PR #489 has merged,** take `main` in and push; then Ben's
   word is asked in that manager's chat. After its merge close #389 (its other texts are live: `dispatch.md` and the
   managers' template; ADR-0020 is in this PR) and #363 if the next ten builders push after the review. Then on #212:
   S5 waits for the test on #359, A20 (the trust step in the README's list) and PR B's wording. After twenty changes,
   count whether the second question is a formality (#486).
2. **The text PR for the work standard** (#366): **Ben said yes, in one PR** (issuecomment-8095549817). The plan is
   issuecomment-8095495869; written after PR #490 has merged, from a new branch off `main`. Two files are at their size
   limit. The wording for the assistant's file is ruled on in #390 (issuecomment-8070141563), the auditor's sentence is in
   issues/241 issuecomment-7996899861, a line for `.gitignore` in issuecomment-8095609899. After its merge: check the `held` tickets that only wait for a turn or another
   ticket (the docs manager's list, issues/487 issuecomment-8095418197), then reset the docs manager, which takes the labels off; and one line
   to the Dugout planner (its ticket 76) and the dynasty planner (#357).
3. **#474, before its merge question:** measure the PR's head as in issues/474 issuecomment-8095049413 (limit 0.2% for an
   idle session). PR #491 has merged, so its builder starts now.
4. **#493** (medium, new): a heavy builder that has ended its turn still holds the one heavy slot. Before a dispatch
   the tools manager posts what a builder's row says while its test runs in the background. Then Ben's go. Two weeks
   after its merge count again whether a builder is passed over (issues/472 issuecomment-8095149073). It is not on board 4 yet.
5. **#472, the map:** its body is up to date. Left: which sessions have to be open, and whether a full machine slows the
   work. #474 and #493 are its last builds.
6. **#427, the daily routine:** tonight is the first trial of the evening (`references/day.md`): note on #427 how long
   the wind-down took, who was asked twice, what was lost.
7. **#430** (owner-led): the hold is lifted; plan it with Ben. **#401's second PR** (each session writes its own queue
   entries) is free to plan.
8. **#191** (high): what to find out first is issuecomment-8070214753; it cites ADR-0018 and takes #190's leftovers
   (issues/190 issuecomment-7244329463). **"Safety first" leads the Ready column** (Ben, by button), so after the open
   PRs come #192's rest (brief written, Ben's go given), #191 and #295.
9. **#456, the inbox** (owner-led): nothing before the count of 2027-01-04.
10. **One sitting for Ben's hand,** to be written out in full: the `--delete-branch` lines and the line on
    who types a clear in his preferences file; a deny rule for that flag in the managers' settings
    (F6, pull/445); the line on a compact at a seam in his root `CLAUDE.md` (#410);
    `readLine` in his `.claude/dispatch.json` (R19 of #404 issuecomment-8068487652); and a rule for the plugin test's
    other forms in the builders' settings (21 refused calls, issues/192 issuecomment-8095149461).

**Later, each with its trigger**

- **The git hook's file, one writer at a time** (#295 issuecomment-7257522316): #464 is on it now, with #461. Then
  #295 (high, to be planned again; design: issuecomment-7257949311; one harmless call refused: issuecomment-8095171406), #200 (held, behind #295), #213, #215.
- **The mod's file, one writer at a time** (#407 issuecomment-8037840823, issuecomment-8039877933): #474 is on it now.
  The order after it is issues/407 issuecomment-8095454487: #438 with #334 and #448, #234 with #494, #350, #185,
  #344, #347; #202 and #147 are checked first; #226 last.
- **#400** closes when a builder past 300,000 tokens got its alarm after PR #469's merge. Its one gap, a manager that a
  planner starts in a new session, is #496 (low). Until that is live, send the start line once more as a message.
- **#431 and #432** (held): when it is settled who builds in `project-memory-template`, and from which
  checkout. Until then the `check-in-hygiene` run at re-proof reads nothing (#410 issuecomment-8005265081).
- **The deny rule for a project's database server** (template and setup guide, #433 issuecomment-8070214085): the
  planner's small PR. The `git fetch` gap goes with #192.
- **#382** (held): the baseball handoff, when 6a's PR has merged, or on Ben's word.
- **#51, #52, #53** take the vendored skill updates; Ben chose Hold on #43.
- **#233** starts with the host's documentation, so its find-out needs Ben's button first.
- **#209:** ask the dynasty planner whether it can go.
- **#379:** left is section J of the second draft advisory.
- **Actions to write later:** #235 step 11, after dynasty's prune and the Fabric clone check; #193's
  second ruleset, after #191; the account setting of #371 (issuecomment-7259107035).

### Waiting

- **On Ben:** nothing in this chat. Later the merge words for PR #484, #489 and #490 in the tools manager's chat. His
  queue is empty.
- **On the tools manager:** its line that PR #489 has merged (new head `2318f62`, its checks ran at 14:39 UTC); PR #484,
  whose builder makes the change of the ruling on F1 (pull/484 issuecomment-8095347780); after its merge the live check
  that the ruling names; the reading for #493. It has #495 and #496 (both low, free now) and #192 (after PR #490) to
  dispatch.
- **On the queue manager:** #474, on Ben's go. #443 stays open for one line, a `Session:` line re-keyed at a reset.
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

- **The count that the private note names** is made (2026-12-26). Its question goes to Ben when #464 has merged.
- **#477** (medium): the session-start hook that is cut at its limit. Its first step is a count.
- **2026-12-30:** the assistant's first weekly report goes on #396; then #390 closes. A baseline that is up
  two weeks running goes to Ben by button.
- **2027-01-04, one run of `tools/usage.py` over 2026-12-21 to that day,** and from it: ADR-0022's first
  count (#449), by role; resets, typed compacts and app compacts apart, split at 12-24 (#405
  issuecomment-8036603942); the trial of #300 with Ben's button (two of its dispatches count as gone wrong, #436
  and #463; the list is in the tools manager's state file); the wave-manager trial (#323); one button on the
  model, then #403 is lifted; #426, the restart after a clear; and #456, late and lost messages before and after
  `d09a87b`, with Ben's question (issues/456 issuecomment-8068258314). Leave the exam's sessions out of it: their
  transcripts stand under the names `exam-old` and `exam-new`.
- **End of January:** ADR-0022's count for planners alone.
- **#417:** count the starts that Ben types: one of ten so far, and one in a wrong chat counted apart
  (issuecomment-8043324622).
- **#376:** after ten two-pass PRs and ten reviewed role PRs, the token counts and Ben's button.
- **When #295's PR merges:** tell the dynasty planner.
- **#183, #433:** finished or not is to be checked, each before closing. #433's four gaps have their places
  (issuecomment-8070214085). #183 needs a tools entry seen in another project's pane (#202).
- **Featured on board 4** is #472, #427, #464, #401 and #212 (Ben, 2026-12-26, #357
  issuecomment-8092995811). When one closes, ask him for the next.

### Decided since the last merged state PR

State PR #441 is merged (`500a008`, 2026-12-24).

- 2026-12-24, Ben by button: the save at 300,000 for all as a test, the deny lists, "Competence first" (#405
  issuecomment-8044464758). By his own hand: the automatic compact at 500,000 for Opus 5.6 and 400,000 for every
  other model (issues/449 issuecomment-8046287883).
- 2026-12-24, Ben, typed: the accuracy pass is done at the end of the day (#427 issuecomment-8044727734); #405 is
  the focal point of the tools side (#405, "Ben's words"). By button: the chat `tools-planner` stays the planner's
  (#417 issuecomment-8042783185).
- 2026-12-24, the planner: #258 and #264 are closed, #447 is low, #448 is medium and held.
- 2026-12-25, Ben, typed: the managers' reset belongs to the planner's "Good morning" (#427
  issuecomment-8066694692); the other planners reset their managers as this one does (issuecomment-8068486761).
- 2026-12-25, Ben by button: a sent start line gives a role only when the role is free (issues/443
  issuecomment-8067226317); its first fix goes in the pane PR (issuecomment-8068908711); #456 is counted first
  (issues/456 issuecomment-8068258314); the label `waits:planner` (issuecomment-8068908236); go for #454, #459 and
  #464; the exam for #404 with all three roles (issues/404 issuecomment-8069358770).
- 2026-12-25, Ben by button: the daily routine as drafted, told to any one planner, with a small script as the
  second check (#427 issuecomment-8070088931).
- 2026-12-25, Ben by button, in the tools manager's chat: PR #466 merged as `d09a87b`. The exam found no lost rule
  (issues/404 issuecomment-8070103693); #404 is closed.
- 2026-12-25, the planner: #411 went ahead of the rest of #443 (#407 issuecomment-8066704370); part two reads the
  claim at one event and takes code out (issues/443 issuecomment-8069752827); #390's five findings, the
  assistant's draft and #433's eight facts are ruled (issuecomment-8070141563, issuecomment-8070141815).

- 2026-12-26, Ben by button: the lanes text (#401) before the plan of #474 (issues/401 issuecomment-8093122356).
- 2026-12-26, Ben, by button and typed: the queue is read every 15 seconds; the heavy read gets a plan first; the CPU
  work is one map (#472, #473, #474); five tickets are Featured on board 4. The planner: way (a) on #464's second question.

- 2026-12-26, Ben by button: #343 is cut to submitted answers, after a count that he asked for (issues/343
  issuecomment-8094623597); all seven rules of #212 (issuecomment-8094679205); two questions at most (issues/486
  issuecomment-8094679196).
- 2026-12-26, Ben by button: the board's plan, "Safety first" and #401 Featured (#357 issuecomment-8093679997); a go
  asked while he is away is a queue Decision (#212 issuecomment-8093921763); one yes for all three projects (#486).
- 2026-12-26, Ben by button, in the docs manager's chat: the standard for milestones, labels and boards, and tools
  regrouped into seven milestones (issues/487 issuecomment-8095060674, issuecomment-8095096770).
- 2026-12-26, the planner: no waiting line for the heavy slot now, #493 instead (issues/472 issuecomment-8095149073);
  the assistant runs the standard's weekly check (issues/487 issuecomment-8094936984).

- 2026-12-26, Ben by button, in this chat: yes to #474 (issuecomment-8095444943), to #192's rest (issuecomment-8095445915)
  and to the text PR of #366 (issuecomment-8095549817).
- 2026-12-26, the planner: the third way on F1 of PR #484; the weekly check is #495, low; no ticket for `state_refs.py`,
  since GitHub gives the number of open blockers with the ticket; no retry in the queue command (issues/343
  issuecomment-8095607580); the alarm's gap is #496.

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
  (15,020 on 2026-12-25). Read it fresh before each write and write the whole text back:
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
