# PLANNER: state of the Tools planner

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in
[PROJECT-RULES.md](PROJECT-RULES.md); this file is state. GitHub issues are
the record; this file links to them and does not repeat them.

**Shape (Ben, 2026-11-22, #243: "One Current block").** One Current block,
then Reference. Each state-back rewrites Current in place. Older state is
in this file's git history:
`git log -p origin/state/tools-central-planner -- .claude/memory/PLANNER.md`.

Last state-back: 2026-12-28, 12:23 UTC, at the 300K save, right before the live try of #426.

## Current

### Saved

2026-12-28, 12:21 UTC, by session eb690400-0ba5-4b5d-ba83-efaeea9c09f3 (app id `local_067af4c2-4976-499b-9490-ff0135bdfd03`, which a clear keeps), started at 12:07 UTC.
**Prepared, at 300K.** Compacts since the last clear: 0. No subagent and no background run is at work. Budget of this block: 300 lines / 18,000 bytes; the count is what `save_state.py` printed.

### Next

**2026-12-28:** the three managers were reset at 11:35 UTC and are at work; at 12:07 none was prepared. PR #579 (`14521f1`) and PR #580 (`16cddcc`, #547) are merged.

1. **First: the result of the live try** (item 8). Ben said yes in the planner's chat, and the planner cleared itself right after this save. The new session looks at who sent its start line (the pane, or Ben by hand) and whether the pane shows it as the planner, and posts that with the times on #426.
2. **Then what the managers bring.** Two of them, general and docs, had a question open to Ben at this save. PR #582 (item 4) waits for his merge word; PR #529 (item 5) comes back with `waits:planner` for its last count.

**Ben's order of 2026-12-27 (issues/401 issuecomment-8122889755): the milestone "No session can do harm" first, then "Sessions start, clear and end smoothly", then the rest.**

4. **#233, the second text pull request: PR #582 is open** at `0fee788`, version 0.9.45: CI is green and the document review found nothing blocking. Its seven points go into the text pull request of item 8 (pull/582). Left: the re-proof and Ben's word, both with the general manager. The security review's one finding (the read command's filter) is closed in it. After its merge: the managers put the new `Time:` sentence into the queue files in use; #581 goes to Ready; item 7 is free.
5. **PR #529** (#295, medium now): **Ben chose "Finish it small"** (issues/295 issuecomment-8150024303). The body is the brief: the comment rule narrowed in three points, the open classes named as limits. It was sent to the general manager for a fresh builder from `752f03f`. **When it is green:** the last count at the new head (at most 25 and 40 newly refused, time at most 1.10); the method stands in the planner's local memory. After the merge: tell the dynasty planner, then #200's new body and tier, then #213.
6. **The security review** (#482 issuecomment-8126093602, Ben: "All of it"). The detail and what happens to each part stand in the draft advisory GHSA-rmcm-hp7c-7x2x, section R. **Nothing unfixed goes in public text.** Ben's settings, #567, #573 and PR #578 are done. Left:
   - **the next ticket on the guard hook,** after PR #529: three parts, as the advisory's last paragraph says;
   - **#574** stays open until three builders' review agents have been read by their managers, with the new prompt text;
   - one point for Ben alone, in the planner's local memory: by button, in a calm moment; PR #529's merge settles half of it;
   - at the end: one line without a finding on #482, and the local memory notes on the review go.
7. **#191, step 5: Ben chose the small switch** (steps A to D, here only, for a week; issuecomment-8126410282). **Not on the first morning:** F2 of item 4 must be merged first. Then, in a morning, before the managers start builders: write the three finished files (both builders' settings files with the `env` line, `dispatch.json` with `builderToken`) into `builder-state/proposed`, then one Action through the general manager. The steps and their two corrections: issuecomment-8123587639 and issuecomment-8126683332. A week later: Ben's button.
8. **#426, the planner's restart by the pane:** #563 is merged (PR #568, mod 0.24.0). **The live try runs at this save,** on Ben's yes (the last comment on #426). On a pass: Then the planner's text PR, which also takes the seven review points of PR #582 (F3 of them before the switch of #191), lifts the hold: `reset.md`, `save.md`, `SKILL.md`, the planner's template, ADR-0018, Ben's preferences; and Ben's one allow rule for a planner's clear is tried. That text also says that a line the pane sent is a start line only, and that its sender's id proves nothing. The small findings are settled (issues/426 issuecomment-8126827670).
   **#407: the owner-queue lane ends when this check has passed; the one of #555 has** (Ben, issues/407 issuecomment-8126410291), without a new question: "Folding a lane back" in `lanes.md`.
9. **#427 is closed:** the look at the evening and the morning is posted (issues/427 issuecomment-8149945448). Nothing was lost. The planner had not told Ben what waited on him, so the first morning turn starts with that line.
10. **#551, a second heavy place** (Ben by button, before the waiting line): part 1, the timing, is asked of the Dugout app manager. When the figures are posted: Ben's button, then part 2 to Ready. **#550,** the waiting line, is designed and `held` until then.
11. **Cards:** at work are #295 (PR #529), and by the planner #574 and #233. In Ready: #57 (docs lane, told 12:14 UTC). Then **#581** (medium, docs lane: the setup page to mod 0.24.0, Ben's ask, issues/407 issuecomment-8149716792), blocked by #233; last #176 (full audit). #574: the first of three builders' review agents did read the diff (issues/574 issuecomment-8149516189).
12. **#359:** the line stands in all three projects. It closes when a manager has seen a builder's own WebFetch call.
13. **2026-12-28, after 12:47 UTC:** count one day's cut starts of `skill-catalog-health` and post the number on #477. The one real warning it gave, on the link of #432, is gone: Ben removed that link this evening.
14. **#430** (with Ben), **#515** (the restore guide, free since #432 is merged), **#456** and **#323:** nothing before the count of 2027-01-04.

15. **Ben's question on GitHub's minutes** (2026-12-27, evening) is answered: this repository is public, so its test runs are billed at nothing and take nothing from the plan's allowance. What is used up is Dugout's own. On Ben's ask a research ticket is filed there, benjamininja/Dugout-Standard-App#322, for the Dugout planner's first turn of the morning (linked on its ticket 320). This planner's part comes after its answer: a line on the price of checks for a private project in the `session-dispatch` setup guide, as a ticket here. Nothing changes here as long as this repository is public.

**Later, each with its trigger**

- **The git hook's file, one writer at a time:** #295, #200, #213. **The mod's file:** free. #200 is `held` until PR #529 is merged; its detail is in the second draft advisory, section Q.
- **Section J of the second draft advisory** (from #379) is open.
- **Actions to write later:** #235 step 11, after dynasty's prune and the Fabric clone check; #193's second ruleset, after #191; the account
  setting of #371 (issuecomment-7259107035).

### Waiting

- **On Ben:** the Decision 'Should this repository get a license?' in the queue (#581; Session eb690400-0ba5-4b5d-ba83-efaeea9c09f3; it blocks nothing); his merge word for PR #582, by the general manager; what the general and the docs manager have asked him in their chats. Coming: the point of item 6. Later: the merge word for PR #529, and the Action of item 7.
- **On the owner-queue manager:** nothing; the live check of #555 passed (issues/555 issuecomment-8149317417). **On the docs manager:** #57.
- **On the Dugout app manager:** the timing of #551.
- **Running beside this chat:** nothing.

### Peers

A send to a session's app id reaches it and starts it when it is not running;
a send by name does not (issues/356 issuecomment-8004565828). The app ids hold
across a clear; the other managers are in the app's session list.

- tools-builder-manager: `local_16fb63ef-dbeb-445a-8e53-894900befbd4`
- tools-owner-queue-manager: `local_cebbdac0-e37f-4974-91ef-046c7178ad30`
- tools-docs-manager: `local_44738773-607b-4ac2-8ec2-96d91af60650`
- dff-planner: `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`
- dugout-standard-planner: `local_c7832ab2-0100-4f84-8ce1-b1984368d05a`
- dugout-standard-app-manager: `local_eb4ff6b3-19b3-4dda-98c5-f2310cb8c6e8`
- personal-assistant: `local_28031f8d-7a44-45fd-be03-942abadaed2a`

### Reads and checks due

- **2026-12-30:** the assistant's first weekly report goes on #396. A baseline that is up
  two weeks running goes to Ben by button.
- **2027-01-04, one run of `tools/usage.py` over 2026-12-21 to that day,** and from it: ADR-0022's first
  count (#449), by role; resets, typed compacts and app compacts apart, split at 12-24 (#405
  issuecomment-8036603942); the trial of #300 with Ben's button (its dispatches that went wrong are listed
  in the managers' state files); the wave-manager trial (#323); one button on the
  model, then #403 is lifted; and #456, late and lost messages before and after
  `d09a87b`, with Ben's question (issues/456 issuecomment-8068258314). Leave the exam's sessions out of it: their
  transcripts stand under the names `exam-old` and `exam-new`.
- **2027-06-20:** Ben renews the interaction limit of his account; it ends six months after he has set it (the entry of item 2).
- **End of January:** ADR-0022's count for planners alone.

### Decided since the last merged state PR

State PR #543 is merged (`83dfc38`, 2026-12-27). One line per topic; the reasons stand at the links.

- 2026-12-28, Ben by button in the pane: "Finish it small" for the guard hook; #295 is medium, and the ten open classes become limits in its documents (issues/295 issuecomment-8150024303).
- 2026-12-28, the planner: #427 is closed after its look, with no change of the text (issues/427 issuecomment-8149945448).
- 2026-12-28, the planner: #581 is medium, after #233 and before #176; a license is Ben's choice, apart from it (issues/407 issuecomment-8149884107).
- 2026-12-28, Ben by button in the pane: builders may run the memory-file check over their whole branch; his line is in (issues/295 issuecomment-8149003820).
- 2026-12-28, the planner: an outside pull request is never merged itself, a ticket of the project's own takes the change up (branch of #233, `merge.md`; for Ben's word with that pull request).
- 2026-12-27, the planner: #410 is closed, both pins have moved; the two advisories on the hook are not built (issues/410 issuecomment-8127209136).
- 2026-12-27, the planner: row 0011 of the ADR index goes into #233's pull request, not into PR #579 (issues/233 issuecomment-8127210337).
- 2026-12-27, Ben by button here: the small switch for the builders' login (issues/191 issuecomment-8126410282); the pane's manager ends after the live checks (issues/407 issuecomment-8126410291); "Save and merge" for his settings and the sync marker, dotclaude PR 30 (`ff13fcf`).
- 2026-12-27, the planner: #574 is `tier:none`, in the planner's own text PR (issues/574 issuecomment-8126364677); F2 and F3 of PR #570 go with what #233 left (issues/233 issuecomment-8126363546); #547 is in Ready (issues/547 issuecomment-8126670280); #577 is low (issues/577 issuecomment-8126819938).

- 2026-12-27, Ben by button here: "All of it" for the security review (#482 issuecomment-8126093602). One app tool gets no deny rule, because it is in use (the advisory, section R).
- 2026-12-27, Ben by button here: the login switch of #191 is looked at once more before he decides (issues/191 issuecomment-8125967697).
- 2026-12-27, the planner: #571 is low, docs lane, Upkeep, part of #410 (its body); #432 moved to Ready.
- 2026-12-27, the planner: PR #568's open point is accepted, no change to the code (issues/563 issuecomment-8125431394).
- 2026-12-27, the planner: #567 goes before #547 (its body); #233 takes one more allow rule (its body).
- 2026-12-27, Ben, typed here: a security review of the planner and the whole repository, the research delegated (#482 issuecomment-8124865078).
- 2026-12-27, Ben by button here: "Correct them" for #562 (issuecomment-8124815288) and "Go" for #563 (issuecomment-8124815235).
- 2026-12-27, the planner: #358 adds its deny line to the research template too (issues/358 issuecomment-8124754653); #51 leaves a history line as it is (issues/51 issuecomment-8124949693); the page of #563 may grow to 330 lines (issuecomment-8124996156).
- 2026-12-27, the planner: a re-check also reads the lines the answer changed, proposed by the Dugout Standard planner (issues/376 issuecomment-8123950263). Ben approved it with PR #560.
- 2026-12-27, Ben's hand: the deny rules stand in all three local settings files and one call was refused (issues/233 issuecomment-8124002875).
- 2026-12-27, Ben by button here: the soft end of day becomes the rule (issues/427 issuecomment-8122268150), merged as PR #544.
- 2026-12-27, Ben, typed here: every manager chips in; preparing is shared by milestone, building stays by lane (issues/401 issuecomment-8122576289).
- 2026-12-27, Ben by button here: the docs manager builds the catalog tickets (issues/401 issuecomment-8122655671), live with PR #546; the pane is tried first (issues/426 issuecomment-8122656101).
- 2026-12-27, Ben, typed at a button here: the order of the milestones; go for #52 and #51; #547 and #176 after a meta-analysis (issues/401 issuecomment-8122889755).
- 2026-12-27, Ben by button here: a second heavy place before the waiting line (the body of #551); builders get their own WebFetch by one settings line (the body of #359).
- 2026-12-27, Ben, typed at a button here: a critical pass before the home of the managers' rules is chosen (issues/233 issuecomment-8123444491).
- 2026-12-27, the planner: #192 is closed as done, its last sentence is in #358 (issues/192 issuecomment-8123183353); #226 has its brief, medium, and Ben's go.
- 2026-12-27, the planner: #55, #57 and #358 are low, #52, #51, #547 and #176 medium (their bodies); #545 is `tier:none` in the docs lane (issuecomment-8122576707); #209 stays low (issuecomment-8122786364).
- 2026-12-27, Ben by button in the docs manager's chat: the map #472 is closed (issues/472 issuecomment-8122471041).
- 2026-12-27, Ben by button here: builders stay under his Windows account, #201 is closed (issues/201 issuecomment-8123733282); the manager pushes a workflow file (issues/191 issuecomment-8123733697).
- 2026-12-27, Ben by button here: all 18 skill updates and the full audit (the bodies of #547 and #176); the three review settings stay (issues/376 issuecomment-8123734072).
- 2026-12-27, Ben by button here: the never-rules go into the local settings files (the body of #233); one session writes #431's pull request (its body); one manager writes the queue, as today (the body of #401).
- 2026-12-27, the planner: #432 is the skill alone, low, in the docs lane; the pin is #557, low, after #431; #555 is low; the five drafts of #545 are in the bodies (issues/545 issuecomment-8123734860).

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
  pointer. GHSA-27j5-qx96-v8w3 and GHSA-rmcm-hp7c-7x2x are both full (65,514 and 64,516 of 65,535 on
  2026-12-27): the next detail needs a third draft. Read one fresh before each write and write the whole text back:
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
