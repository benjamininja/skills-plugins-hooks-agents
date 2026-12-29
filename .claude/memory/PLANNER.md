# PLANNER: state of the Tools planner

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in
[PROJECT-RULES.md](PROJECT-RULES.md); this file is state. GitHub issues are
the record; this file links to them and does not repeat them.

**Shape (Ben, 2026-11-22, #243: "One Current block").** One Current block,
then Reference. Each state-back rewrites Current in place. Older state is
in this file's git history:
`git log -p origin/state/tools-central-planner -- .claude/memory/PLANNER.md`.

Last state-back: 2026-12-29, 20:03 UTC.

## Current

### Saved

2026-12-29, 20:03 UTC (the full save was at 16:46), by session 692dd6bc-1a27-442d-bf3f-aacc20e50c15 (app id `local_067af4c2-4976-499b-9490-ff0135bdfd03`, which a clear keeps), started at 15:19 UTC by the pane.
**Prepared, at a relaxed end of the day** (Ben's word at 15:08 UTC, issues/427 issuecomment-8190088301), at about 310K tokens. Compacts since the last clear: 1, by the app at 19:59 UTC, at 332,773 tokens, when a message woke the chat after 1 h 43 min idle; this block was read against the summary and agreed (issues/427 issuecomment-8198183286). No subagent and no background run is at work, and no question to Ben is open in this chat. No restart is announced: Ben starts the morning.
**After the save, 16:40 UTC, Ben in this chat and in the Dynasty planner's:** a saved session that still answers messages must not fall behind the facts (issues/427 issuecomment-8192611621). He then widened it to the managers and to every session after its end-of-day save (issuecomment-8192702167); both managers and the two other planners were told, and the Dynasty planner has told its three managers. Until the rule text is settled, a message that changes a fact in a saved file is followed by a corrected and pushed file in the same turn.
**After the save, 19:59 UTC, the Dugout Standard planner's chat:** it cleared itself, the app manager's start line was entered there by hand, and the pane's line for the planner came 11 seconds later (issues/627 issuecomment-8198163643). Ben has put it right: a planner runs in that chat again since about 20:01 UTC. The app manager's own chat still stands, prepared, but the pane's record of it is ended.
**Both managers are prepared for the morning,** each with its accuracy pass: the general manager at `f058347`, the docs manager at `5a86dc8`, both corrected after Ben's word. No builder runs and no pull request is open. `origin/main` and both checkouts stand at `fe16182` (PR #623), green.
**The accuracy pass was made in this save:** every ticket and PR of this block read with `state_refs.py`, and the look back over all of Ben's words since 2026-12-28, 22:26 UTC (each topic has its ticket). Not checked: Reference, the cards' columns on the board, and Section J of the second draft advisory.
Size of this block: 114 lines / 15107 bytes (budget 300 / 18,000).

### Next

**The morning of 2026-12-30, in this order:** Ben clears this chat and pastes the start line. First what waits on Ben, and one line on `drift_check.py --only P11`. Then both managers are reset; both ended prepared, so no recovery is owed. The general manager first puts the Action of item 8 in the queue, then takes #627. The docs manager has #625 once Ben has tried it. Then this list; the numbers are kept, 1 to 3 were the evening's:

- **Research, asked for by Ben for this morning:** saved sessions that go stale at a relaxed end (issues/427 issuecomment-8192611621): count the cases since 2026-12-26, weigh the three fixes and their cost, then his button. The Dynasty planner's case is there (issuecomment-8192668680): a cleared chat with no role follows the global `CLAUDE.md` alone, so a rule in `session-rules` does not reach it. New for it: three of four automatic compacts came when an idle chat was woken, at 270K to 333K (issuecomment-8198183286).

- **Defect and research, asked for by Ben on 2026-12-29, in the same talk: #630.** The pane sends a planner's restart from any open chat, a saved one too; the answer woke this chat and the app compacted it. Five questions, the first: who is available, and how does a session see it.

4. **#627, the lost start line** (medium, general lane): Ben's own report, first on the list. Four of twelve restarts of 2026-12-29 lost their line, by the planners' reports; the fourth is Dynasty's at 15:30 UTC, over an hour without a role (issues/427 issuecomment-8192668680); the third differs, its note was gone (issuecomment-8191544813). A case of another kind, not lost: a wrong role typed in the minute before the line (issuecomment-8198163643); decide whether the brief takes it. It needs its card in Ready, and one sentence to Ben that it starts.
5. **One text change, four topics.** #427: the answer of the research above. #427: a manager that owes a recovery and has no other work is reset too (pull/629 issuecomment-8190506851). #401: two managers merged within two seconds; one rule to decide (its comment of 2026-12-29). #628 (new, `Tier: unset`, filed by the dynasty planner): Ben's "Change the rule", a chat works on after the app's own compact until 300K, in `SKILL.md` and `save.md`. The other half of #628, the size alarm that misses a start line behind the app's notes, is a builder's ticket: split it off, tier it, general lane.
6. **#619, a planner's own restart:** the rule text is live (PR #621, PR #629). 'Done when' asks for a second day with nothing typed by Ben; it waits for #627.
7. **#625:** PR #626 is merged (`02b0407`). Ben's trial stands in the queue. After it: his choice on `microsoft-docs`, `grill-me` and `grill-with-docs`; the ticket that offers a second skill also takes F1 of PR #626's review (a test that no entry's skill head brings a hook).
   - **`discord-bot-github-fetch` moves into the Dynasty repository** (benjamininja/Python-PowerBI-DynastyFantasyFootball#1149). Until the old folder is gone, P11 counts 1 on purpose.
8. **#614 is closed** (PR #623, `fe16182`), with #200 and #213. Left: the Action for Ben's settings, one line; its text is ready (issues/614 issuecomment-8191544862). After his Done: the settings file goes into his configuration repository by a pull request, one line to the two other planners, and the local memory note `count-scripts-for-295` goes. What stays open in the hook: the draft advisory GHSA-gp45-c8rq-2888, section T.
9. **#551, two heavy builders:** live; the first measure is there (issues/551 issuecomment-8189108140). **#550,** the waiting line, stays `held`.
10. **#603:** the saved copies of the project settings files in Ben's private configuration repository are old. `held` until the switch of item 12.

**Ben's order of 2026-12-27 (issues/401 issuecomment-8122889755): the milestone "No session can do harm" first, then "Sessions start, clear and end smoothly", then the rest.**

11. **The security review** (#482 issuecomment-8126093602, Ben: "All of it"). Left: the Action of item 8; then one line without a finding on #482, and the local memory notes on the review go. The point for Ben alone is answered (local memory).
12. **#191, step 5: Ben chose the small switch** (steps A to D, here only, for a week; issuecomment-8126410282) and let it go on (issuecomment-8163269138). In a morning, before the managers start builders: write the three finished files (both builders' settings files with the `env` line, `dispatch.json` with `builderToken`) into `builder-state/proposed` from the ones in use at that moment, a dry run of `dispatch.ps1`, then one Action through the general manager. The steps and their two corrections: issuecomment-8123587639 and issuecomment-8126683332. A week later: Ben's button.
13. **Cards:** #426, #191, #551, #619 and #625 belong in In Progress, #627 in Ready, #614 in Done; #427 (open again) #628 and #630 (new) have no card in a column yet; this session's login may not add one to the board (refused on 2026-12-29).
14. **#430** (with Ben), **#456** and **#323:** nothing before the count of 2027-01-04; each ticket says so.

**Later, each with its trigger**

- **The git hook's file, one writer at a time:** free. **The mod's file** (`plugins/owner-queue/`, the general lane's now): free. Its next ticket on `isHeard()` or `adopted()` also corrects a sentence (issues/407 issuecomment-8186987953).
- **Section J of the second draft advisory** is open.
- **Actions to write later:** the clean-up after the move out of OneDrive (issues/235, step 11), after dynasty's prune and the Fabric clone check; #193's second ruleset, after #191; the account
  setting of issues/371 issuecomment-7259107035.

### Waiting

- **On Ben:** the Action on ponytail (#625), in the queue. In the morning: the Action of item 8. Later: the Action of item 12.
- **On the general manager:** nothing; it is prepared for the morning.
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

- 2026-12-29, Ben, typed here at about 20:01 UTC: a restart that wakes a saved session is a defect of the self-reset process, and who is available is a research topic for 2026-12-30 (#630).
- 2026-12-29, Ben, typed here: the saved file is kept in step with the facts while a session still answers at a relaxed end; it holds for every session after its end-of-day save (issuecomment-8192702167), and how is researched on 2026-12-30 (issues/427 issuecomment-8192611621).
- 2026-12-29, Ben by button in the general manager's chat: "Merge both", PR #629 at `37ff955` and PR #623 at `e6db99a`.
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
