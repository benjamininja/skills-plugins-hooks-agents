# PLANNER: state of the Tools planner

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in
[PROJECT-RULES.md](PROJECT-RULES.md); this file is state. GitHub issues are
the record; this file links to them and does not repeat them.

**Shape (Ben, 2026-11-22, #243: "One Current block").** One Current block,
then Reference. Each state-back rewrites Current in place. Older state is
in this file's git history:
`git log -p origin/state/tools-central-planner -- .claude/memory/PLANNER.md`.

Last state-back: 2026-12-30, 12:30 UTC.

## Current

### Saved

2026-12-30, 12:30 UTC, by session c4f9df31-bd82-4fa3-a226-92a54881abc0 (app id `local_067af4c2-4976-499b-9490-ff0135bdfd03`, which a clear keeps), started at 11:50 UTC by Ben.
**Prepared, at about 345K tokens.** Compacts since the last clear: 0. No restart is announced. The critic of #627's design has reported, and nothing runs beside this chat. No question to Ben is open.
Both managers were reset at 11:51 UTC and are at work: the general one at `da7552e`, the docs one at `7053cab`. No builder runs and no pull request is open here. `origin/main` stands at `fe16182`, green.
The restart list has failed once more this morning (Dynasty, 12:01 UTC), so this restart may lose its line too: the pane's red card, or Ben, brings it.
Not checked in this save: the older items under Next one by one, and Reference.
Size of this block: 112 lines / 14536 bytes (budget 300 / 18,000).

### Next

**Ben approved a plan on 2026-12-30** (issues/630 issuecomment-8220713481): idle compaction off, saved chats sleep, the restart list, then a list of who is awake. The research of issues/427 and #630 is done (issues/630 issuecomment-8220096592). In this order:

1. **#627, the restart list and the lost role** (high, general lane): the body is new and holds the whole brief; Ben's words of 12:25 UTC are in it. **Left before the card goes to Ready:** the critic has reported (issues/627 issuecomment-8220824255): not as written, and three pull requests in place of one. Check its points against the code. The first pull request (its points 1, 2, 3 and 5, with the send's result in the marker) is this ticket's body; the tries and the idle ask become a ticket each. Work its findings into the body; what changes what Ben would see goes to him by button. Then `waits:planner` off, the card to Ready, one line to the general manager, who asks Ben for the go.
2. **The two steps owed after #614** (Ben's line is in and works, issues/614 issuecomment-8220530836): the settings file goes into his configuration repository by a pull request, after the line of item 3 is in too, so that it is one; one line to the two other planners, on a ticket or when they are awake; the local memory note `count-scripts-for-295` goes.
3. **The Action on `idleCompaction`** is in the queue. After Ben's Done: a chat over 200,000 tokens that waited over an hour answers without a summary; the result goes on #630.
4. **Who is awake, a small ticket after #627:** the pane keeps one line per chat, awake, saved or full, with its age. Filed when #627 is merged.
   - **Two asks of the Dynasty planner, 2026-12-30, both open:** (a) does any fix still stand between dynasty's first draft advisory and its publishing, now that #295, #213 and #200 are closed? Yes or no on benjamininja/Python-PowerBI-DynastyFantasyFootball#564 (its issuecomment-7239843007), with no detail of the gap; read section T of the draft advisory (item 8) before the answer. (b) Ben's global `CLAUDE.md`, "Token-gating loop", and `memory/token-gating-loop.md` still plan a compact, against #405 (dynasty's pull/1156 issuecomment-8220118104, F4): a pull request in his configuration repository, together with item 2.
5. **One text change** (own worktree, `/security-review`, one reviewer, Ben's word). **Saved chats sleep** (#630): others write on the ticket; only Ben, a builder's end and the word that the day is over reach one; it corrects and pushes its file in the same turn if a fact changed; the morning's first turn compares the file with GitHub and the queue; before a message to another project's session, look whether it is awake. #628: work goes on after the app's own compact until 300K. #427: a manager that owes a recovery and has no other work is reset too (pull/629 issuecomment-8190506851). #401: two managers merged within two seconds; one rule to decide. ADR-0022 gets a note on idle compaction. **The files are full:** `SKILL.md` has 57 bytes left, `reset.md` 30, `save.md` 257, `day.md` 952: replace the paragraph "A prepared session stays prepared", don't add. Until it is live, Ben's interim rule holds (issues/427 issuecomment-8192702167).
   - The other half of #628, the size alarm that misses a start line behind the app's notes: split it off, tier it, general lane; #628 itself still needs its lane, milestone and tier.
6. **#619, a planner's own restart:** the rule text is live (PR #621, PR #629). 'Done when' asks for a second day with nothing typed by Ben; it waits for #627.
7. **#625:** PR #626 is merged (`02b0407`). Ben's trial stands in the queue. After it: his choice on `microsoft-docs`, `grill-me` and `grill-with-docs`; the ticket that offers a second skill also takes F1 of PR #626's review (a test that no entry's skill head brings a hook).
   - **`discord-bot-github-fetch` moves into the Dynasty repository** (benjamininja/Python-PowerBI-DynastyFantasyFootball#1149). Until the old folder is gone, P11 counts 1 on purpose.
8. **What stays open in the git hook** after #614: the draft advisory GHSA-gp45-c8rq-2888, section T.
9. **#551, two heavy builders:** live; the first measure is there (issues/551 issuecomment-8189108140). **#550,** the waiting line, stays `held`.
10. **#603:** the saved copies of the project settings files in Ben's private configuration repository are old. `held` until the switch of item 12.

**Ben's order of 2026-12-27 (issues/401 issuecomment-8122889755): the milestone "No session can do harm" first, then "Sessions start, clear and end smoothly", then the rest.**

11. **The security review** (#482 issuecomment-8126093602, Ben: "All of it"). Left: one line without a finding on #482, and the local memory notes on the review go. The point for Ben alone is answered (local memory).
12. **#191, step 5: Ben chose the small switch** (steps A to D, here only, for a week; issuecomment-8126410282) and let it go on (issuecomment-8163269138). In a morning, before the managers start builders: write the three finished files (both builders' settings files with the `env` line, `dispatch.json` with `builderToken`) into `builder-state/proposed` from the ones in use at that moment, a dry run of `dispatch.ps1`, then one Action through the general manager. The steps and their two corrections: issuecomment-8123587639 and issuecomment-8126683332. A week later: Ben's button.
13. **Cards:** #630 is In Progress; #627 goes to Ready with item 1; #427 is open again and stands in Done, so it goes back to In Progress; #628 is in Backlog.
14. **#430** (with Ben), **#456** and **#323:** nothing before the count of 2027-01-04; each ticket says so.

**Later, each with its trigger**

- **The git hook's file, one writer at a time:** free. **The mod's file** (`plugins/owner-queue/`, the general lane's now): free. Its next ticket on `isHeard()` or `adopted()` also corrects a sentence (issues/407 issuecomment-8186987953).
- **Section J of the second draft advisory** is open.
- **Actions to write later:** the clean-up after the move out of OneDrive (issues/235, step 11), after dynasty's prune and the Fabric clone check; #193's second ruleset, after #191; the account
  setting of issues/371 issuecomment-7259107035.

### Waiting

- **On Ben:** the Action on ponytail (#625) is ticked, and the docs manager records its result; the Action on `idleCompaction` (#630, "Stop the app from summarizing chats that wait", `Session:` c4f9df31-bd82-4fa3-a226-92a54881abc0), is in the queue. Later: the Action of item 12. By hand, told in this chat: the Dynasty planner's start line and its `/owner role` line.
- **On the general manager:** nothing is owed; it waits for #627's card. Builders can read the logs that #627 needs.
- **On the docs manager:** nothing. It has room for a ticket; it offers a line on `docs/setup/machine-layout.md` (P11 and `--only`).
- **On the two other planners:** nothing is due from them. The Dynasty planner waits for the answer on its #564 (under item 4).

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

- 2026-12-30, Ben, typed here at about 12:25 UTC: the loss of a role by a planner that clears itself has to be accommodated (#627, its body).
- 2026-12-30, Ben by button here, after a stress test he asked for: idle compaction off, "Let them sleep", "Build it", and the list of who is awake after the repair (issues/630 issuecomment-8220713481); the plan approved as a whole.
- 2026-12-29, Ben, typed here at about 20:01 UTC: a restart that wakes a saved session is a defect of the self-reset process, and who is available is a research topic for 2026-12-30 (#630).
- 2026-12-29, Ben, typed here: the saved file is kept in step with the facts while a session still answers at a relaxed end; it holds for every session after its end-of-day save (issuecomment-8192702167), and how is researched on 2026-12-30 (issues/427 issuecomment-8192611621).
- 2026-12-29, Ben by button in the general manager's chat: "Merge both", PR #629 at `37ff955` and PR #623 at `e6db99a`.
- 2026-12-29, Ben by button here: both ends of the day go into the rules "tonight"; at an abrupt end an approved pull request waits; the morning after, recovery comes first (issues/427 issuecomment-8190088301).
- 2026-12-29, the planner: the lost start lines are one ticket, #627; F1 of PR #626's review waits for a second skill.
- 2026-12-29, Ben by button here: "Move it" for the Discord bot skill (issues/620, the planner's comment of 2026-12-29).
- 2026-12-29, the planner: F1 of PR #623 is fixed there by one line for the new tool alone (pull/623 issuecomment-8189279260).
- 2026-12-29, Ben in the docs manager's chat: the ponytail note is brought up to date and caveman leaves the repository's text (issues/613 issuecomment-8188937587).
- 2026-12-29, the planner: the marketplace file is a second route, for the account only; it gets Revision 5 of ADR-0011 (#625).
- 2026-12-29, Ben by button in the docs manager's chat: builders of all three projects may use `/microsoft-docs` (issues/611 issuecomment-8188213560).
- 2026-12-29, Ben by button here: "Yes, use the button" (#619 issuecomment-8188399206), in place of his "Yes, send it" of the same day.
- 2026-12-29, Ben by button in the docs manager's chat: his account follows "Ben's own catalog" (issues/613 issuecomment-8188397423).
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
