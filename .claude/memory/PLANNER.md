# PLANNER: state of the Tools planner

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in
[PROJECT-RULES.md](PROJECT-RULES.md); this file is state. GitHub issues are
the record; this file links to them and does not repeat them.

**Shape (Ben, 2026-11-22, #243: "One Current block").** One Current block,
then Reference. Each state-back rewrites Current in place. Older state is
in this file's git history:
`git log -p origin/state/tools-central-planner -- .claude/memory/PLANNER.md`.

Last state-back: 2026-12-30, 14:05 UTC.

## Current

### Saved

2026-12-30, 13:50 UTC, by session 8aa0de20-fbd1-49a3-9c8f-1b63ef8abbfb (app id `local_067af4c2-4976-499b-9490-ff0135bdfd03`, which a clear keeps), started at 13:44 UTC by the pane, after the restart that the last save announced.
**At work, not prepared.** Compacts since the last clear: 0. No restart is announced.
Both managers were reset this morning and are at work or wait on Ben, so none was reset at this start. `origin/main` and both checkouts stand at `0e89f2a` (PR #641); its test run is green by the general manager's report.
Not checked since the last full save: the older items under Next one by one, and Reference.
Size of this block: 128 lines / 17020 bytes (budget 300 / 18,000).

### Next

**Ben approved a plan on 2026-12-30** (issues/630 issuecomment-8220713481): idle compaction off, saved chats sleep, the restart list, then a list of who is awake. The research of issues/427 and #630 is done (issues/630 issuecomment-8220096592). In this order:

0. **The self-resets: Ben chose "Chat knows itself"** (issues/619 issuecomment-8223059492). In this order:
   - **#643** (low, no word of Ben's needed): each record holds the app's own id of its chat. Its card goes to Ready when #632 is merged.
   - **The live check, this planner's,** after its pull: the `chat` field of the role chats' records in the mod's `sessions/` folder against the lines "Mapping internal session ... to CLI session ..." in the app's own `main.log`, one chat after a clear too. It fails: say so on #619, and #631 is next. It holds: close #631.
   - **#644** (high): the chat takes its role back at any first message; Ben's go is asked by the general manager after the check. Before its pull: this planner's pull request in dotclaude for the paragraph in his root `CLAUDE.md` ("A first message that is only the app's note ...").
   - The planners' own clear stays paused until #644 is live and two clears went well.
   - **The planner's start line** (issues/427 issuecomment-8222064735) is live here since PR #639. Left:
   - The two other planners were told on 2026-12-30: their own start line, the terminal guard (item 2), and the question of item 10.
   - With item 5, since they raise the plugin's version: the template `central-planner.md`, `day.md` ("Good morning": the start line resets first and then tells Ben what waits; the steps there say it the other way round), and `save.md`, "The start line is a committed constant" (it says about 50 words).
1. **Why the planners lose their roles.** Ben paused the planners' own clear in all three projects (issues/619 issuecomment-8221629721); both other planners were told. When it goes back on stands in item 0. PR #634 (#627) is merged and pulled (`dd01d22`, mod 0.25.0). **Left on #627: the live use,** which #644 now decides. The pane's version line shows which mod a chat has loaded; `/reload-plugins` loads the new one.
   - **The repair is three tickets** (issues/627 issuecomment-8221031653), one writer at a time: **#627** (high: the role comes back, a crossed clear counts, each send leaves a trace), then **#631** (high, the tries), then **#632** (medium, the idle ask). Ben's go for #627 stands; its first builder was stopped before it changed anything (issues/627 issuecomment-8221319492), and a fresh one may start since the switch, with no new question. #631 waits for the two live restarts (its comment of 2026-12-30), then it is read again and Ben is asked for the go. **#633** is merged (PR #635, `6148d90`). **#638** is merged (PR #641, `0e89f2a`). **#632 goes before #631 since 2026-12-30** (its comment of that day): it is in Ready and waits for Ben's go in the general manager's chat.
2. **What was owed after #614** is done: the two planners are told, and benjamininja/dotclaude#35 is live (issues/405 issuecomment-8222702326).
3. **#630, idle compaction is off:** Ben's line is in (issuecomment-8221379244). Left: see once that a chat over 200,000 tokens that waited over an hour answers without a summary; the result goes on #630.
4. **Who is awake, a small ticket after #627:** the pane keeps one line per chat, awake, saved or full, with its age. Filed when #627 is merged. **#637** (a builder's line is lost when its manager's process is closed) is designed in the same talk with Ben. Until then this planner compares the open pull requests with each manager's In flight between two items.
5. **One text change** (own worktree, `/security-review`, one reviewer, Ben's word). **Saved chats sleep** (#630): others write on the ticket; only Ben, a builder's end and the word that the day is over reach one; it corrects and pushes its file in the same turn if a fact changed; the morning's first turn compares the file with GitHub and the queue; before a message to another project's session, look whether it is awake. #628: work goes on after the app's own compact until 300K. #427: a manager that owes a recovery and has no other work is reset too (pull/629 issuecomment-8190506851). #401: two managers merged within two seconds; one rule to decide. **#642** (Ben by button in the Dynasty planner's chat, 2026-12-30): a date that holds work is its own question to him, one bullet in `SKILL.md`, "Asking the owner"; he sees the text before the merge. ADR-0022 gets a note on idle compaction. **The files are full:** `SKILL.md` has 57 bytes left, `reset.md` 30, `save.md` 257, `day.md` 952: replace the paragraph "A prepared session stays prepared", don't add. Until it is live, Ben's interim rule holds (issues/427 issuecomment-8192702167).
6. **#619, a planner's own restart:** the rule text is live (PR #621, PR #629). 'Done when' asks for a second day with nothing typed by Ben; it waits for #627.
7. **#625:** #636 is merged (PR #640, `ba66ecd`) and closed. #625 closes when a later change of any followed skill has reached his account.
   - **`discord-bot-github-fetch` moves into the Dynasty repository** (benjamininja/Python-PowerBI-DynastyFantasyFootball#1149).
8. **What stays open in the git hook** after #614: the draft advisory GHSA-gp45-c8rq-2888, section T.
9. **#551, two heavy builders:** live; the first measure is there (issues/551 issuecomment-8189108140). **#550,** the waiting line, stays `held`.
10. **#603, after item 2:** the hold is lifted (its comment of 2026-12-30). The planner's own: one pull request in Ben's private configuration repository with the settings files as in use, after the two other planners have named theirs.

**Ben's order of 2026-12-27 (issues/401 issuecomment-8122889755): the milestone "No session can do harm" first, then "Sessions start, clear and end smoothly", then the rest.**

11. **The security review** (#482 issuecomment-8126093602, Ben: "All of it"). The line on #482 is posted. The local memory notes on the review stay until item 13: whether the advisories hold every finding of the four reports was not checked.
12. **#191, step 5: the switch is made and checked** (issues/191 issuecomment-8221416596). Left: the live check on #627's builder, by the general manager: the App is the author of its pull request, and a change of a variable is refused with 403. The way back: this morning's three files in `builder-state/proposed/before-191` of the main checkout, and the timer `Builders GitHub token` off. Step E stays out. **2027-01-06:** Ben's button, whether it stays, goes on to step E and the other two projects, or is taken back.
13. **The first draft advisory is published** only after #191 and #193: then its text is read once more and Ben is asked by button (benjamininja/Python-PowerBI-DynastyFantasyFootball#564 issuecomment-8221055420).
14. **#430** (with Ben), **#456** and **#323:** nothing before the count of 2027-01-04; each ticket says so.

**Later, each with its trigger**

- **The git hook's file, one writer at a time:** free. **The mod's file** (`plugins/owner-queue/`, the general lane's now): free. Its next ticket on `isHeard()` or `adopted()` also corrects a sentence (issues/407 issuecomment-8186987953).
- **Section J of the second draft advisory** is open.
- **Actions to write later:** the clean-up after the move out of OneDrive (issues/235, step 11), after dynasty's prune and the Fabric clone check; #193's second ruleset, after #191; the account
  setting of issues/371 issuecomment-7259107035.

### Waiting

- **On Ben:** nothing in the queue; the five skills of #625 are in his account (issues/625 issuecomment-8222940257). Coming, in the general manager's chat: his merge word for #632, later his go for #644.
- **On the general manager:** #632 is at work on Ben's go (issues/632 issuecomment-8223068222). Item 12's live check is done by its report (issues/191 issuecomment-8221776557); not read here yet.
- **On the docs manager:** the close-out of #636's builder; later a line on `docs/setup/machine-layout.md` (P11 and `--only`).
- **On the two other planners:** one answer each on #603, which untracked settings files their project has. The Dynasty planner's #564 is answered; its other ask stands under item 4.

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

- **2027-01-06:** Ben's button on the builders' login (item 12).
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

- 2026-12-30, Ben by button here: "Chat knows itself", in place of the retries of #631 (issues/619 issuecomment-8223059492).
- 2026-12-30, Ben by button here: "Yes, try it", the first live restart of a planner on mod 0.25.0 (#619).
- 2026-12-30, Ben by button here: "Open it", then "Merge it", for his settings file and the compact text (benjamininja/dotclaude#35, merged as `035a8c5`).
- 2026-12-30, the planner: #638 is cut to its one real case and a temporary file, low (its body); #637 waits for #627 (issues/637 issuecomment-8222276834).
- 2026-12-30, Ben here: "go straight on" for the planners' start line, one line for role, overview and work (issues/427 issuecomment-8222064735).
- 2026-12-30, Ben in the docs manager's chat: yes to the three skills, filed as #636; two old copies cleaned up (issues/625 issuecomment-8221869153).
- 2026-12-30, Ben by button here: "Pause it" for the planners' own clear, in all three projects (issues/619 issuecomment-8221629721).
- 2026-12-30, Ben by button here: "Switch first", the builders' login before the day's first builder; done the same morning (issues/191 issuecomment-8221416596).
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
