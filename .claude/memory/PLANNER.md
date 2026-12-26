# PLANNER: state of the Tools planner

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in
[PROJECT-RULES.md](PROJECT-RULES.md); this file is state. GitHub issues are
the record; this file links to them and does not repeat them.

**Shape (Ben, 2026-11-22, #243: "One Current block").** One Current block,
then Reference. Each state-back rewrites Current in place. Older state is
in this file's git history:
`git log -p origin/state/tools-central-planner -- .claude/memory/PLANNER.md`.

Last state-back: 2026-12-26, about 14:00 UTC, the prep at 300K.

## Current

### Saved

2026-12-26, about 14:00 UTC, by session 05c6d261-8424-4765-9dd5-9ffc3e5c59c4 (app id
`local_067af4c2-4976-499b-9490-ff0135bdfd03`, which a clear keeps). **Prepared** at about 310K tokens, for a clear
during the day. Compacts since the last clear: 0. The general and the queue manager were reset at about 12:52 UTC, the
docs manager started at about 13:25 UTC. **To reset at the next start, first: tools-builder-manager,** prepared at
`aa5a153` with work. It was not reset by this session: it had a question open to Ben. What reached it after its push
is on the tickets: PR #480's answer (pull/480 issuecomment-8094150895), the docs lane (#487 issuecomment-8094169172),
dynasty's lock (#212 issuecomment-8094172215). The other two are at work.
**Accuracy pass:** the last one is of 2026-12-25, 15:58 UTC; today the lines this session changed were checked.

### Next

1. **#212 and #486 to Ben by button, when the dynasty planner has commented** (its three asks stand on its own ticket,
   dynasty #884 issuecomment-8094122154, with `waits:planner`). The critical review with the case against is posted on
   both: #212 issuecomment-8094103272 (eight lines and four corrections, now the planner's own PR, since S4 changes a
   file under `.claude/`; A2 stays out for Ben to confirm); #486 issuecomment-8094103688 (the planner now advises the
   smaller version: the go, then one word for merge and publish together). Neither is approved. The PR comes after
   PR #480 has merged, with #488 (the sweep and another login's branch, low) before it or beside it. Then PR B's
   wording, with #366, #390, #241 and #295's line.
2. **#487, milestones and labels, is the docs manager's** (new lane, opened on Ben's word of 2026-12-26). Its check of
   the figures is issuecomment-8094123711. The planner comments on its draft standard. Board 4 is written and read back
   (#357 issuecomment-8093728887). To do: a Status and a milestone for #482 and #485; #183, #389 and #433 may be
   finished, check each before closing. **"Safety first" leads the Ready column** (Ben, by button), so after the open
   PRs come #192's rest, #191 and #295.
3. **#472, a map** (label `wayfinder:map`, its tickets are sub-issues). #473 is merged (`ee86f8a`, mod 0.19.0, the
   queue read every 15 seconds). **Due now:** measure an idle session again, by issuecomment-8092579474 (a try on live managers on 2026-12-26 gave
   nothing usable, they were at work: start test sessions with no prompt, as there), post it on
   #472; then plan #474 (the heavy read, medium, held) with Ben; then the three open points in the map's Not yet
   specified.
4. **#427, the daily routine:** PR #476 is merged (`dead05c`, 0.9.24). Its worktree `docs/daily-routine-427` goes by
   the tools manager's closeout. Tonight is the first trial of the evening (`references/day.md`): note on #427 how long
   the wind-down took, who was asked twice, what was lost.
5. **#401's PR one is PR #480,** at `bc55b72`, version 0.9.25: the document review is answered, F1 to F8 and the docs
   lane's row are in (pull/480 issuecomment-8094150895). It waits for the re-check of F1, then Ben's word in the tools
   manager's chat. It closes #232; #430 follows it. **#401's second PR** (each session writes its own queue entries) is
   free to plan.
6. **#192, the rest:** its first PR #475 is merged (`9531dee`). To plan: checks 4, 5, 6 and 8, the path-form finding,
   and F7 of the re-check (pull/475 issuecomment-8093169832; how the host matches a compound allow is not checked).
   With it the builders' settings template (below, "Later"), which #475 has freed.
   Then **#191** (high): what to find out first is issuecomment-8070214753; it cites ADR-0018
   and takes #190's leftovers (issues/190 issuecomment-7244329463).
7. **#456, the inbox** (owner-led): nothing before the count of 2027-01-04.
8. **One sitting for Ben's hand,** to be written out in full: the `--delete-branch` lines and the line on
   who types a clear in his preferences file; a deny rule for that flag in the managers' settings
   (F6, pull/445); the line on a compact at a seam in his root `CLAUDE.md` (#410); and
   `readLine` in his `.claude/dispatch.json` (R19 of #404 issuecomment-8068487652).

**Later, each with its trigger**

- **The git hook's file, one writer at a time** (#295 issuecomment-7257522316): #464 is on it now, with #461. Then
  #295 (high, to be planned again; design: issuecomment-7257949311), #200 (held, behind #295), #213, #215.
- **The mod's file, one writer at a time** (#407 issuecomment-8037840823, issuecomment-8039877933): PR #470 and
  PR #479 have merged (`ee86f8a`). Next is #443's part two (brief: issuecomment-8069752827), #343 (ask Ben its one choice first, by button), #438
  with #334 and #448 in one brief, #262's half in the mod, #350, #185 (check its three questions of 2026-11-14
  first), #344, #347.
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

- **On Ben:** the merge word for PR #480 and later PR #484, in the tools manager's chat; #487's questions and the
  `session-dispatch` command, in the docs manager's chat. In the queue, from the tools manager: the two hand runs of #203.
- **On the tools manager:** PR #480's re-check; PR #484 (#464, #461): F1 is ruled at the end of section N of the second
  draft advisory, and its builder has the one answer round.
- **On the queue manager:** the answer of #443's live check, then #443's part two.
- **On the dynasty planner:** the three asks on dynasty #884: #212, #486, PR #480. The Dugout Standard planner has given
  its own.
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
- **#477** (tier unset): the session-start hook that is cut at its limit. Count how often it finishes, then set its tier.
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

- 2026-12-26, Ben by button: the board's plan, "Safety first" and #401 Featured (#357 issuecomment-8093679997); a go
  asked while he is away is a queue Decision (#212 issuecomment-8093921763); one yes for all three projects (#486).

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
- **ADR numbers:** the last one on `main` is 0022; 0023 is in PR #480.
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
