# PLANNER: state of the Tools planner

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in
[PROJECT-RULES.md](PROJECT-RULES.md); this file is state. GitHub issues are
the record; this file links to them and does not repeat them.

**Shape (Ben, 2026-11-22, #243: "One Current block").** One Current block,
then Reference. Each state-back rewrites Current in place. Older state is
in this file's git history:
`git log -p origin/state/tools-central-planner -- .claude/memory/PLANNER.md`.

Last state-back: 2026-12-25, 15:58 UTC, the prep for the night.

## Current

### Saved

2026-12-25, 15:58 UTC, by session 90b10c9b-07ce-4e8c-a8ef-950b2b17224e (app id
`local_067af4c2-4976-499b-9490-ff0135bdfd03`, which a clear keeps). **Prepared** for the end of the day: Ben
winds down and clears this chat in the morning. Compacts since the last clear: 0. No manager was reset today by
this session: neither was prepared at its start.
**Accuracy pass:** made at this save. Every ticket and PR this file names was read for its state on GitHub in one
call, and the Reference part was cut to what still holds. Not checked: the wording of each older comment that a
line links to, and the app ids of the other projects' sessions.
The block is 131 lines and 9715 bytes (budget 300 / 18,000).

### Next

**Good morning first** (#427 issuecomment-8069780944, approved by Ben): before any item below, look at what
reached each manager's chat after its last push, then reset each one that is prepared and has work. Both have work
(Waiting). Then give Ben a short brief: what waits on him, what each lane does next, what was not reset and why.

1. **#472, the CPU at 100%** (Ben asked for it for this morning). First step:
   its question 1, one idle session with the owner-queue mod and one without it, on a quiet machine, before the
   lanes start. Then his button on what changes. Two short readings of 2026-12-25 are on it.
2. **#427, the text PR of the daily routine.** Ben approved the draft (issuecomment-8070088931): one new step file,
   `references/day.md`, about 60 lines, and a row in the core's table. The planner writes it, in a worktree of its
   own from `origin/main`. Tonight is its first trial: note on #427 how long the wind-down took, who was asked
   twice, what was lost. #471 is its script.
3. **#401's PR one:** branch `docs/lanes-401` (`317ae65`), no PR yet. Take `main` in first: #404's PR changed the
   same files. Work notes: issuecomment-7998815336; changes 2 to 8 of the plan: issuecomment-7995919245; the merge
   wait: issuecomment-8070104111. Work in it by path, never by `cd`. `lanes.md` then goes to the other two planners,
   with the six trial reports for Dugout's (Dugout-Standard-App issues/30 issuecomment-7997928527). It closes #232;
   #430 follows it.
4. **The rule-text PR 6a (#212),** after item 3: first the wording to Ben at its plan gate, then the brief, and a
   medium builder writes the PR (Ben, #433 issuecomment-8035614730). What it holds: issuecomment-8044863088,
   issuecomment-8067691950, issuecomment-8070141631 and issuecomment-8070214488. It closes #212, #356, #358, #359.
5. **#191** (high), to be planned after #192: what to find out first is issuecomment-8070214753; it cites ADR-0018
   and takes #190's leftovers (issues/190 issuecomment-7244329463).
6. **#456, the inbox** (owner-led): nothing before the count of 2027-01-04.
7. **One sitting for Ben's hand,** to be written out in full: the `--delete-branch` lines and the line on
   who types a clear in his preferences file; a deny rule for that flag in the managers' settings
   (F6, pull/445); the line on a compact at a seam in his root `CLAUDE.md` (#410); and
   `readLine` in his `.claude/dispatch.json` (R19 of #404 issuecomment-8068487652).

**Later, each with its trigger**

- **The git hook's file, one writer at a time** (#295 issuecomment-7257522316): #464 is on it now, with #461. Then
  #295 (high, to be planned again; design: issuecomment-7257949311), #200 (held, behind #295), #213, #215.
- **The mod's file, one writer at a time** (#407 issuecomment-8037840823, issuecomment-8039877933): PR #470 is on
  it. Then #443's part two (brief: issuecomment-8069752827), #343 (ask Ben its one choice first, by button), #438
  with #334 and #448 in one brief, #262's half in the mod, #350, #185 (check its three questions of 2026-11-14
  first), #344, #347.
- **#460** (low, off hold): after PR #469, the same script. **#471** (low): after PR #467, the same README.
- **#400** closes when a builder past 300,000 tokens got its alarm after PR #469's merge.
- **#431 and #432** (held): when it is settled who builds in `project-memory-template`, and from which
  checkout. Until then the `check-in-hygiene` run at re-proof reads nothing (#410 issuecomment-8005265081).
- **#366,** with the assistant's four additions (#390 issuecomment-8070141563). When it has merged: one line to
  the Dugout planner (its ticket 76) and the dynasty planner (#357).
- **The builders' settings template,** two gaps, a small PR of the planner's after #192 (#433 issuecomment-8070214085).
- **#382** (held): the baseball handoff, when 6a's PR has merged, or on Ben's word.
- **#51, #52, #53** take the vendored skill updates; Ben chose Hold on #43.
- **#233** starts with the host's documentation, so its find-out needs Ben's button first.
- **#209:** ask the dynasty planner whether it can go.
- **#379:** left is section J of the second draft advisory.
- **Actions to write later:** #235 step 11, after dynasty's prune and the Fabric clone check; #193's
  second ruleset, after #191; the account setting of #371 (issuecomment-7259107035).

### Waiting

- **On Ben:** nothing from this planner. In the queue, from the tools manager: the two hand runs of #203. The
  exam's two worktrees are removed.
- **On the tools manager**prepared at `c252103`: PR #467 (#459) and PR #469 (#468) are Green and wait for Ben's word; #192, a
  fresh builder on the same go. **#464 waits for this planner's ruling** (label `waits:planner`): the question is at
  the end of section N of the second draft advisory. Rule on it right after the resets, before Next 1.
- **On the queue manager,** prepared at `3ec8ce3`: PR #470 (#229 and #455, `d80ea02`), review, then Ben's word.
- **Running in the background of this chat:** nothing. No subagent.

### Peers

A send to a session's app id reaches it and starts it when it is not running;
a send by name does not (issues/356 issuecomment-8004565828). The app ids hold
across a clear; the other managers are in the app's session list.

- tools-builder-manager: `local_16fb63ef-dbeb-445a-8e53-894900befbd4`
- tools-owner-queue-manager: `local_cebbdac0-e37f-4974-91ef-046c7178ad30`
- dff-planner: `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`
- dugout-standard-planner: `local_c7832ab2-0100-4f84-8ce1-b1984368d05a`
- personal-assistant: `local_28031f8d-7a44-45fd-be03-942abadaed2a`

### Reads and checks due

- **From 2026-12-26:** the count that the private note names.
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
- **When the head of a one-writer line changes:** send the assistant the new Featured list.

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
- **ADR numbers:** the last one is 0022.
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
