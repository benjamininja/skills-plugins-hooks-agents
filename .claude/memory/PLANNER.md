# PLANNER: state of the Tools planner

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in
[PROJECT-RULES.md](PROJECT-RULES.md); this file is state. GitHub issues are
the record; this file links to them and does not repeat them.

**Shape (Ben, 2026-11-22, #243: "One Current block").** One Current block,
then Reference. Each state-back rewrites Current in place. Older state is
in this file's git history:
`git log -p origin/state/tools-central-planner -- .claude/memory/PLANNER.md`.

Last state-back: 2026-12-29, 15:18 UTC.

## Current

### Saved

2026-12-29, 15:18 UTC, by session 2a10d646-f9a6-4eac-b211-b6514b71b3ed (app id `local_067af4c2-4976-499b-9490-ff0135bdfd03`, which a clear keeps), started at 15:00 UTC by the pane.
**Prepared, at the size alarm, at about 305K tokens.** Compacts since the last clear: 0. No subagent and no background run is at work, and no question to Ben is open in this chat.
**The day is ending, relaxed, since 15:08 UTC on Ben's word** (issues/427 issuecomment-8190088301): no new work; what is in hand finishes; resets stay allowed for that; the planner stays up until its last manager is done.
**This planner is about to restart itself: announced on 2026-12-29 at 15:18 UTC, for the chat with the app id above.** Ben allowed it for this evening in the same words. The `owner-queue` pane sends the start line. How it went goes on #619.
**The fresh planner starts nothing new and resets no manager that is prepared for the morning.** The docs manager is prepared at `54f3938`, with its accuracy pass: it stays. The general manager is at work, not prepared. `origin/main` stands at `be7fa8c` (PR #624).
**The last accuracy pass** was made on 2026-12-28 at 22:26 UTC. This evening's is owed: item 3 below.
Size of this block: 113 lines / about 12600 bytes (budget 300 / 18,000).

### Next

**This evening, in this order**

- **First, tell Ben again what the clear took off his screen:** his report on the lost start lines is right, two of seven planner restarts on 2026-12-29 went without one, and the detail is #627; both ends of the day are written (#427) and wait for the review and his merge word. And one line for him to type in the chat dugout-standard-planner, where the pane shows no role since his paste at 15:02 UTC (look at `sessions/` first, it may have one by now): `/owner role planner state/planner`.
1. **The text pull request,** in hand: worktree `planner-text`, branch `docs/planner-small-corrections`, pushed at `ac404e3`, not opened. It holds the two ends of the day (#427, Ben's "Yes, tonight"), that a planner never takes its restart note back (#627), and the small corrections of #611, #613, #620 and #625. The fitting tests passed. Left: merge `main` in, `/security-review` on the diff, open it (the title names #427, the body ADR-0018, asset row 6, for the research settings example, and says `Part of` for #427), one line to the general manager for the document review and Ben's merge word. If Ben is gone, it waits for the morning as it is.
2. **The general manager's work in hand:** PR #623 (#614), its builder at work on F1 as ruled (pull/623 issuecomment-8189279260), then the re-check, the hook tests and Ben's word; the closeouts. Answer what it asks, and reset it if it is full. It prepares last, after the planner's word that item 3 is done.
3. **The look back and the planner's own prep,** last, with the accuracy pass (`scripts/state_refs.py`) and the order of the morning. Not checked since 2026-12-28: the body of #482, and Reference.

**The morning of 2026-12-30:** Ben clears this chat and pastes the start line. What waits on Ben first, then both managers are reset (both have work), then:

4. **#627, the lost start line** (medium, general lane): Ben's own report, first on the list. It needs its card in Ready, and one sentence to Ben that it starts.
5. **#401:** two managers merged within two seconds; one rule to decide (its comment of 2026-12-29).
6. **#619, a planner's own restart:** PR #621 is merged (`0bc8351`). 'Done when' asks for a second day. Two of seven restarts of 2026-12-29 went wrong: #627.
7. **#625:** PR #626 is merged (`02b0407`). Ben's trial stands in the queue. After it: his choice on `microsoft-docs`, `grill-me` and `grill-with-docs`; the ticket that offers a second skill also takes F1 of PR #626's review (a test that no entry's skill head brings a hook).
   - **`discord-bot-github-fetch` moves into the Dynasty repository** (benjamininja/Python-PowerBI-DynastyFantasyFootball#1149). Until the old folder is gone, P11 counts 1 on purpose.
8. **#614,** once PR #623 is merged: an Action for Ben with the exact matcher for his user settings, one line to the two other planners, and the local memory notes `count-scripts-for-295` and `pr-623-review-private` go. Its detail: the draft advisory GHSA-gp45-c8rq-2888, section S.
9. **#551, two heavy builders:** live; the first measure is there (issues/551 issuecomment-8189108140). **#550,** the waiting line, stays `held`.
10. **#603:** the saved copies of the project settings files in Ben's private configuration repository are old. `held` until the switch of item 12.

**Ben's order of 2026-12-27 (issues/401 issuecomment-8122889755): the milestone "No session can do harm" first, then "Sessions start, clear and end smoothly", then the rest.**

11. **The security review** (#482 issuecomment-8126093602, Ben: "All of it"). Left: #614; then one line without a finding on #482, and the local memory notes on the review go. The point for Ben alone is answered (local memory).
12. **#191, step 5: Ben chose the small switch** (steps A to D, here only, for a week; issuecomment-8126410282) and let it go on (issuecomment-8163269138). In a morning, before the managers start builders: write the three finished files (both builders' settings files with the `env` line, `dispatch.json` with `builderToken`) into `builder-state/proposed` from the ones in use at that moment, a dry run of `dispatch.ps1`, then one Action through the general manager. The steps and their two corrections: issuecomment-8123587639 and issuecomment-8126683332. A week later: Ben's button.
13. **Cards:** In Progress: #426, #191, #551, #614, #619, #625. To look at: #427 (open again) and #627 (new) have no card in a column yet. In Ready: none. PR #623 (#614) is open.
14. **#430** (with Ben), **#456** and **#323:** nothing before the count of 2027-01-04; each ticket says so.

**Later, each with its trigger**

- **The git hook's file, one writer at a time:** #614 has it. **The mod's file** (`plugins/owner-queue/`, the general lane's now): free. Its next ticket on `isHeard()` or `adopted()` also corrects a sentence (issues/407 issuecomment-8186987953).
- **Section J of the second draft advisory** is open.
- **Actions to write later:** the clean-up after the move out of OneDrive (issues/235, step 11), after dynasty's prune and the Fabric clone check; #193's second ruleset, after #191; the account
  setting of issues/371 issuecomment-7259107035.

### Waiting

- **On Ben:** the Action on ponytail (#625), in the queue. Coming this evening: the merge words for PR #623 and for the text pull request, in the general manager's chat. Later: the Action after #614, the Action of item 12.
- **On the general manager:** PR #623 (#614), and the closeouts.
- **On the docs manager:** nothing; it is prepared for the morning.
- **On the two other planners:** nothing is due. Ben told the dynasty planner of the day's end himself; Dugout Standard got no message, because he did not name it and it had a release planned for that day.
- **Running beside this chat:** nothing.

### Peers

A send to a session's app id reaches it and starts it when it is not running;
a send by name does not (issues/356 issuecomment-8004565828). The app ids hold
across a clear; the other managers are in the app's session list.

- tools-builder-manager: `local_16fb63ef-dbeb-445a-8e53-894900befbd4`
- tools-docs-manager: `local_44738773-607b-4ac2-8ec2-96d91af60650`
- tools-owner-queue-manager: archived on 2026-12-29, the lane is closed (#407)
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
- **2027-06-20:** Ben renews the interaction limit of his account; it ends six months after he set it.
- **End of January:** ADR-0022's count for planners alone.

### Decided since the last merged state PR

State PR #543 is merged (`83dfc38`, 2026-12-27). One line per topic; the reasons stand at the links, and what was decided before 2026-12-29 stands on its tickets and in this file's history.

- 2026-12-29, Ben by button here: both ends of the day go into the rules "tonight"; at an abrupt end an approved pull request waits; the morning after, recovery comes first (issues/427 issuecomment-8190088301).
- 2026-12-29, the planner: the lost start lines are one ticket, #627; F1 of PR #626's review waits for a second skill.
- 2026-12-29, Ben by button here: "Move it" for the Discord bot skill (issues/620, the planner's comment of 2026-12-29).
- 2026-12-29, Ben by button here: "Merge it" for dotclaude pull request 34 at `6c837e7`.
- 2026-12-29, the planner: F1 of PR #623 is fixed there by one line for the new tool alone (pull/623 issuecomment-8189279260).
- 2026-12-29, Ben in the docs manager's chat: the ponytail note is brought up to date and caveman leaves the repository's text (issues/613 issuecomment-8188937587).
- 2026-12-29, the planner: the marketplace file is a second route, for the account only; it gets Revision 5 of ADR-0011 (#625).
- 2026-12-29, Ben by button in the docs manager's chat: builders of all three projects may use `/microsoft-docs` (issues/611 issuecomment-8188213560).
- 2026-12-29, Ben by a comment in the pane: the four uploads in his Claude account stay (#613).
- 2026-12-29, Ben by button here: "Yes, use the button" (#619 issuecomment-8188399206), in place of his "Yes, send it" of the same day.
- 2026-12-29, Ben by button in the docs manager's chat: his account follows "Ben's own catalog" (issues/613 issuecomment-8188397423).
- 2026-12-29, the planner: the drift check gets an option to run named pairs alone, so that a morning read is quiet (#620).
- 2026-12-29, Ben by button in the general manager's chat: the word for PR #616, merged as `4b6dcb8`.
- 2026-12-29, Ben by button here: "One small ticket" for the guard hook; #200 and #213 become known limits (issues/200 issuecomment-8187256596).
- 2026-12-29, Ben by button here: "Merge it" for dotclaude pull request 33 (merged as `3adaf8e`), and "Archive it" for the owner-queue manager's chat (done).
- 2026-12-29, the planner: the three docs drafts are filed as #611, #612 and #613 (issues/401 issuecomment-8187146934). #612 goes to a builder, because a manager's role file keeps its own edits to documents and state files.
- 2026-12-29, the planner: the owner-queue lane is folded back, #407 is closed (issuecomment-8187349309), and so is the milestone 'Owner queue: no answer lost, light to run': both halves of its 'Done when' are true.
- 2026-12-29, the planner: a restart's announcement holds for one hour, in place of a second push when a restart is called off (issues/615 issuecomment-8187372671).
- 2026-12-29, Ben by button in the docs manager's chat: "Clean up and extend check" (issues/613 issuecomment-8187627929), and "All three, setup first" (issues/401 issuecomment-8186806418).
- 2026-12-29, Ben by button in the general manager's chat: PR #608 merges as it stood, and its five gaps go in the next text change (#615).
- 2026-12-29, the live try of the planner's restart by the pane passed (issues/426 issuecomment-8186487742); Ben had said "Try it" by button here.
- 2026-12-29, Ben by button in the general manager's chat: "Merge both", PR #529 at `be4bd05` and PR #604 at `9228eae` (pull/529 issuecomment-8186370655).
- 2026-12-29, Ben by button here: "Fix it today" for #515, ahead of the count, and "Merge it" for dotclaude pull request 32 at `8bb3d5f` (merged as `65b2b53`).
- 2026-12-29, the planner: the milestone 'Skills catalog current and safe' is closed (issues/43 issuecomment-8185429589).
- 2026-12-28, Ben, typed and by button here: tickets hold the same facts as the saved states, for another developer and that developer's agent. The Tools board stays private, so a ticket itself says what is next (issues/545 issuecomment-8167449456).
- 2026-12-28, Ben by button here: "No fixed number" for the weekly usage (#586, its comment of that day), and "Add one file" for the notices (#588).
- 2026-12-27, the planner: #410 is closed; the two advisories on the hook are not built (issues/410 issuecomment-8127209136).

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
