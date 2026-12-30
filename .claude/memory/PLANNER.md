# PLANNER: state of the Tools planner

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in
[PROJECT-RULES.md](PROJECT-RULES.md); this file is state. GitHub issues are
the record; this file links to them and does not repeat them.

**Shape (Ben, 2026-11-22, #243: "One Current block").** One Current block,
then Reference. Each state-back rewrites Current in place. Older state is
in this file's git history:
`git log -p origin/state/tools-central-planner -- .claude/memory/PLANNER.md`.

Last state-back: 2026-12-30, 12:49 UTC.

## Current

### Saved

2026-12-30, 12:49 UTC, by session 43a7c4d1-a507-489f-94d6-3c5c1978ed40 (app id `local_067af4c2-4976-499b-9490-ff0135bdfd03`, which a clear keeps), started at 12:29 UTC by Ben.
**Prepared, at about 310K tokens.** Compacts since the last clear: 0. No restart is announced: Ben types the lines. Nothing runs beside this chat. One question is open in it, by button: whether the planners' own clear is paused (item 1).
Both managers were reset at 11:51 UTC and are not prepared: the general one (`c0e1e9b`) is awake and enters item 12's Action in the queue, the docs one (`7053cab`) is idle. No builder runs and no pull request is open here. `origin/main` stands at `fe16182`, green.
P11 counts one real folder, on purpose (item 7).
Not checked in this save: the older items under Next one by one, and Reference.
Size of this block: 114 lines / 15200 bytes (budget 300 / 18,000).

### Next

**Ben approved a plan on 2026-12-30** (issues/630 issuecomment-8220713481): idle compaction off, saved chats sleep, the restart list, then a list of who is awake. The research of issues/427 and #630 is done (issues/630 issuecomment-8220096592). In this order:

1. **#191's switch comes first (item 12), then why the planners lose their roles** (Ben's words of 12:49 UTC, issues/627 issuecomment-8221378605). He doubts that the planners' own clear is good at this time. The advice given: pause it in all three projects until #627 is merged and two restarts in a row were clean. **His answer by button decides.** On a yes: record it on #619, one message to each of the two other planners, and a line in the text change of item 5; no planner clears itself until then.
   - **The repair is three tickets** (issues/627 issuecomment-8221031653), one writer at a time: **#627** (high: the role comes back, a crossed clear counts, each send leaves a trace), then **#631** (high, the tries), then **#632** (medium, the idle ask). Ben's go for #627 stands; its first builder was stopped before it changed anything (issues/627 issuecomment-8221319492), and a fresh one starts after the switch with no new question. When #627 is merged: read #631 again before its card moves. **#633** (medium, the size alarm behind the app's notes) is in Ready too, another file.
2. **The two steps owed after #614** (Ben's line is in and works, issues/614 issuecomment-8220530836): the settings file goes into his configuration repository by a pull request; the line of item 3 is in it now, so it can be made (one more look at the file for a secret first); one line to the two other planners, on a ticket or when they are awake; the local memory note `count-scripts-for-295` goes.
3. **#630, idle compaction is off:** Ben's line is in (issuecomment-8221379244). Left: see once that a chat over 200,000 tokens that waited over an hour answers without a summary; the result goes on #630.
4. **Who is awake, a small ticket after #627:** the pane keeps one line per chat, awake, saved or full, with its age. Filed when #627 is merged.
   - **One ask of the Dynasty planner is open:** Ben's global `CLAUDE.md`, "Token-gating loop", and `memory/token-gating-loop.md` still plan a compact, against #405 (dynasty's pull/1156 issuecomment-8220118104, F4): a pull request in his configuration repository, together with item 2.
5. **One text change** (own worktree, `/security-review`, one reviewer, Ben's word). **Saved chats sleep** (#630): others write on the ticket; only Ben, a builder's end and the word that the day is over reach one; it corrects and pushes its file in the same turn if a fact changed; the morning's first turn compares the file with GitHub and the queue; before a message to another project's session, look whether it is awake. #628: work goes on after the app's own compact until 300K. #427: a manager that owes a recovery and has no other work is reset too (pull/629 issuecomment-8190506851). #401: two managers merged within two seconds; one rule to decide. ADR-0022 gets a note on idle compaction. **The files are full:** `SKILL.md` has 57 bytes left, `reset.md` 30, `save.md` 257, `day.md` 952: replace the paragraph "A prepared session stays prepared", don't add. Until it is live, Ben's interim rule holds (issues/427 issuecomment-8192702167).
6. **#619, a planner's own restart:** the rule text is live (PR #621, PR #629). 'Done when' asks for a second day with nothing typed by Ben; it waits for #627.
7. **#625:** PR #626 is merged (`02b0407`). Ben's trial stands in the queue. After it: his choice on `microsoft-docs`, `grill-me` and `grill-with-docs`; the ticket that offers a second skill also takes F1 of PR #626's review (a test that no entry's skill head brings a hook).
   - **`discord-bot-github-fetch` moves into the Dynasty repository** (benjamininja/Python-PowerBI-DynastyFantasyFootball#1149). Until the old folder is gone, P11 counts 1 on purpose.
8. **What stays open in the git hook** after #614: the draft advisory GHSA-gp45-c8rq-2888, section T.
9. **#551, two heavy builders:** live; the first measure is there (issues/551 issuecomment-8189108140). **#550,** the waiting line, stays `held`.
10. **#603:** the saved copies of the project settings files in Ben's private configuration repository are old. `held` until the switch of item 12.

**Ben's order of 2026-12-27 (issues/401 issuecomment-8122889755): the milestone "No session can do harm" first, then "Sessions start, clear and end smoothly", then the rest.**

11. **The security review** (#482 issuecomment-8126093602, Ben: "All of it"). Left: one line without a finding on #482, and the local memory notes on the review go. The point for Ben alone is answered (local memory).
12. **#191, step 5, comes first today** (Ben by button, 2026-12-30: "Switch first"; issues/191 issuecomment-8221345231). The three files are in `builder-state/proposed` of the main checkout, this morning's originals in `before-191` there; the dry run passed. **Ben's three steps** are an Action in the queue ("Give this repository's builders their own GitHub login", its text is `entry-191.md` beside the files) and stand in this planner's chat. At this save none was made. **When he says done:** read the three files in `.claude/` against the proposals, look at the task `Builders GitHub token` (last result 0), run `app_token.py start` on the main checkout once (it has to say `renewed`; this is also the proof of the App), a dry run of `dispatch.ps1`; then one line to the general manager, who starts #627's builder: the live check, lines 1 and 2 of the table in issuecomment-8123587639. Step E stays out. **2027-01-06:** Ben's button, whether it stays.
13. **The first draft advisory is published** only after #191 and #193: then its text is read once more and Ben is asked by button (benjamininja/Python-PowerBI-DynastyFantasyFootball#564 issuecomment-8221055420).
14. **#430** (with Ben), **#456** and **#323:** nothing before the count of 2027-01-04; each ticket says so.

**Later, each with its trigger**

- **The git hook's file, one writer at a time:** free. **The mod's file** (`plugins/owner-queue/`, the general lane's now): free. Its next ticket on `isHeard()` or `adopted()` also corrects a sentence (issues/407 issuecomment-8186987953).
- **Section J of the second draft advisory** is open.
- **Actions to write later:** the clean-up after the move out of OneDrive (issues/235, step 11), after dynasty's prune and the Fabric clone check; #193's second ruleset, after #191; the account
  setting of issues/371 issuecomment-7259107035.

### Waiting

- **On Ben:** in the queue, the Action of item 12, `Session:` 43a7c4d1-a507-489f-94d6-3c5c1978ed40; the general manager was asked to enter it at this save, so look that it is there. By button in this chat: the pause of item 1. By hand, told in this chat: `/owner role planner state/planner` in the Dugout Standard planner's chat, which works without its role; the Dynasty planner's note is gone, so its role is back. The ticked Action on ponytail (#625) is the docs manager's to record.
- **On the general manager:** nothing; it starts no builder until the planner says that the switch is done.
- **On the docs manager:** nothing. It has room for a ticket; it offers a line on `docs/setup/machine-layout.md` (P11 and `--only`).
- **On the two other planners:** nothing is due from them. The Dynasty planner's #564 is answered; its other ask stands under item 4.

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

- 2026-12-30, the planner: #627 is cut in three, and a late start line gives the role while it is free, in place of a rule by the origin's kind (issues/627 issuecomment-8221031653).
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
