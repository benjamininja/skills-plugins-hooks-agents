# PLANNER: state of the Tools planner

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in
[PROJECT-RULES.md](PROJECT-RULES.md); this file is state. GitHub issues are
the record; this file links to them and does not repeat them.

**Shape (Ben, 2026-11-22, #243: "One Current block").** One Current block,
then Reference. Each state-back rewrites Current in place. Older state is
in this file's git history:
`git log -p origin/state/tools-central-planner -- .claude/memory/PLANNER.md`.

Last state-back: 2026-12-30, 19:10 UTC.

## Current

### Saved

2026-12-30, 19:10 UTC, by session 54d7f300-bb92-49d5-89ad-2b62e909a7cb (app id `local_067af4c2-4976-499b-9490-ff0135bdfd03`, which a clear keeps), started at 18:33 UTC by Ben, who pasted the start line.
**Prepared for the night, at about 224,000 tokens.** Compacts since the last clear: 0. No restart is announced: the planners' own clear is paused (#619), so Ben clears this chat in the morning.
The day ended relaxed, on Ben's word (18:04 UTC, confirmed at 18:34 UTC), for all three projects. Both managers are prepared: general `c84ad03`, docs `cd435da`. The look back is done: two small gaps, both recorded (pull/653 issuecomment-8230988617, issues/657 issuecomment-8230989110).
**The accuracy pass was made at this save:** every ticket and PR below with `state_refs.py`, the linked comments, the board and the milestones with `work_check.py`. Not checked: step 11 of #235, and Reference.
`origin/main`, the main checkout and the live clone are at `c1b018a` (PR #663), its tests green. Nothing of this chat runs.
Size of this block: 63 lines / 8846 bytes (target about 10,000, #646; ceiling 18,000).

### Next

**The morning, in this order** (`references/day.md`, "Good morning"; nobody owes a recovery):
- **The role first.** Did Ben paste no start line, and this chat still knew its role? Then that is the first of the two clears of item 2: say so on #644.
- **Reset the general manager:** the review of PR #664, then its merge question to Ben. **Then the docs manager:** one ticket for the two advisories of PR #663. Neither stays closed.
- **One message to dff-planner:** its read of the workflow change in PR #662, and the half sentence in its `GOAL-RUN-MERGE.md`, line 94 (issues/659 issuecomment-8230989628).
- **Then this planner's own work:** the new head of PR #662 (item 4), the text PR (item 5), the three savings steps (item 6).

**Between two items:** `waits:planner`, and the open pull requests against each manager's In flight (until #651 is live).

1. **The heavy work,** Ben's priority of 2026-12-30. **#648,** part A, is PR #664 at `7de3765`, CI green, not reviewed; what a free place costs is accepted (pull/664 issuecomment-8231002106). After its merge: a line on Python-PowerBI-DynastyFantasyFootball#1178 and Dugout-Standard-App#439 (part B), then Ben's one line for each project's `builders.settings.json` (part C). **#550** stays open for the first two heavy starts that wait at the same time.
2. **The self-resets: "Chat knows itself"** (#619, its body). **#644** is live. The proof, of #627 too: two clears in a row of any planner, one of them typed by hand, with nothing pasted; the cleared planner says so on the ticket (issuecomment-8228616269). Both clears of this chat on 2026-12-30 came with the pasted line and are no proof. Then a text PR for `references/reset.md`, which still says that a `/clear` by hand brings no start line (pull/654 issuecomment-8226949850), and the planners' own clear is taken up again.
3. **#651** (high): the pane wakes a closed manager whose builder was not heard, and the Sessions cards say "saved". **Ben's go stands,** "Go, after #648" (issuecomment-8229655210). Once PR #664 is merged: read its body against `main` once more, move its card to Ready, tell the general manager. After its live proof: the rule text.
4. **PR #662,** this planner's texts on `--apply` (branch `planner/t661-apply-texts`, at `7e7eb94`), **before 2027-01-04.** No blocking finding, three advisories (pull/662 issuecomment-8229974011). The new head takes in F2 and F3. On F1, the order of the two agents, choose one that lets the auditor read the final text too; no reason for the order goes on GitHub (GHSA-gp45-c8rq-2888, U2). The lines that `tools/update_vendor_skills.py` prints (555 to 560) then go into the docs manager's ticket. Then Ben's word, in the docs manager's chat.
5. **One text PR,** with Ben's word: the managers' role file and one page still rule out a merge word in advance (#659, issuecomment-8230989628; the stricter text holds here until then); notes 4 in part, 11, 12 and 13 of dff-app-manager for `references/manager.md` (Python-PowerBI-DynastyFantasyFootball#884 issuecomment-8224348191); F8 and F9 of PR #658 (pull/658 issuecomment-8229122981); one sentence in `references/save.md`, step 5 (#632, issuecomment-8231729584). Notes 1 and 5 are out of date since #550 and #652: check, then say so there.
6. **Three savings steps, on Ben's go** (issues/405 issuecomment-8229970425), from 2026-12-31 on, one ticket each: a script that prints what changed since Saved, with `day.md` read in the morning only; Explore on Sonnet, and re-checks on Sonnet as a trial; a finding on why builders send one call at a time. The figures: issuecomment-8229742472.
7. **#191, step 5:** done and checked (issuecomment-8221416596, issuecomment-8221776557). **2027-01-06:** Ben's button, whether it stays, goes on to step E and the other two projects, or is taken back. The way back: three files in `builder-state/proposed/before-191` of the main checkout, and the timer `Builders GitHub token` off.
8. **The security review** (#482): the first draft advisory is published only after #191 and #193, then its text is read once more and Ben is asked by button (benjamininja/Python-PowerBI-DynastyFantasyFootball#564 issuecomment-8221055420). What is left stands in the drafts: GHSA-gp45-c8rq-2888, sections T and U (U4 before #191 goes to the other two projects), and section J of the second. The local memory notes stay until the first is published.
9. **Open for Ben's use:** #632, one evening in which no saved chat is asked to prepare again. The docs manager was asked at 19:09 UTC on 2026-12-30, since its save had not written the start-line file (issuecomment-8231729584). In the morning, before the resets: were the general manager and this chat left alone after their saves (18:42 and 18:44 UTC)? Post it there; #657, the first new builder of each project in the app's list; #625, a later change of a followed skill has reached his account.
10. **For the count of 2027-01-04** (below): #401; #646, each role's block at its save; idle compaction (issues/405 issuecomment-8227313241); **#430, #456 and #323,** held until then; the milestone "The machine carries the sessions", which has nothing open: its "Done when" asks for a normal day in which the machine slows no session, so ask Ben for the close or file what is missing.
11. **Later:** the clean-up after the move out of OneDrive (issues/235, step 11), after dynasty's prune and the Fabric clone check; #193's second ruleset; the account setting of issues/371 issuecomment-7259107035; the next ticket on `isHeard()` or `adopted()` corrects a sentence (issues/407 issuecomment-8186987953).

**Ben's order of milestones** (issues/401 issuecomment-8122889755): "No session can do harm", then "Sessions start, clear and end smoothly", then the rest.

### Waiting

- **On Ben:** nothing, and the queue is empty. Coming in the morning: his words for PR #664 and PR #662, each in its manager's chat.
- **On dff-planner:** its read of PR #662, which goes out in the morning.

### Peers

A send to a session's app id reaches it and starts it when it is not running;
a send by name does not (issues/356 issuecomment-8004565828). The ids hold across a clear.

- tools-builder-manager: `local_16fb63ef-dbeb-445a-8e53-894900befbd4`
- tools-docs-manager: `local_44738773-607b-4ac2-8ec2-96d91af60650`
- dff-planner: `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`
- dugout-standard-planner: `local_c7832ab2-0100-4f84-8ce1-b1984368d05a`
- dugout-standard-app-manager: `local_eb4ff6b3-19b3-4dda-98c5-f2310cb8c6e8`
- personal-assistant: `local_28031f8d-7a44-45fd-be03-942abadaed2a`

### Reads and checks due

- **2027-01-04, one run of `tools/usage.py` over 2026-12-21 to that day,** and from it: ADR-0022's first count (#449), by role; resets, typed compacts and app compacts apart, split at 12-24 (#405 issuecomment-8036603942); the trial of #300 with Ben's button (what went wrong stands in the managers' state files); the wave-manager trial (#323); one button on the model, then #403 is lifted; and #456, late and lost messages before and after `d09a87b`, with Ben's question (issues/456 issuecomment-8068258314) and the refusals counted on #637 and in issues/646 issuecomment-8225708173. Leave out the exam's sessions, `exam-old` and `exam-new`.
- **2027-01-06:** the assistant's second weekly report goes on #396; the first is issuecomment-8224792611. A first-reply average that is up two weeks running goes to Ben by button. The same day: item 7.
- **End of January:** ADR-0022's count for planners alone.
- **2027-06-20:** Ben renews the interaction limit of his account; it ends six months after he set it.

### Decided since the last merged state PR

Nothing that is in force and stands in no item above and on no ticket.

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
