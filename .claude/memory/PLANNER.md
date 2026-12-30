# PLANNER: state of the Tools planner

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in
[PROJECT-RULES.md](PROJECT-RULES.md); this file is state. GitHub issues are
the record; this file links to them and does not repeat them.

**Shape (Ben, 2026-11-22, #243: "One Current block").** One Current block,
then Reference. Each state-back rewrites Current in place. Older state is
in this file's git history:
`git log -p origin/state/tools-central-planner -- .claude/memory/PLANNER.md`.

Last state-back: 2026-12-30, 15:08 UTC.

## Current

### Saved

2026-12-30, 15:08 UTC, by session 4f9c0f2b-4e53-4667-91bc-6e4c24072e76 (app id `local_067af4c2-4976-499b-9490-ff0135bdfd03`, which a clear keeps), started at 14:58 UTC by Ben.
**At work, not prepared.** Compacts since the last clear: 0. **No restart is announced:** the planners' own clear is paused, so Ben types both lines.
No manager was due a reset at this start. `origin/main` and both checkouts stand at `73ce9ba` (PR #647), `session-dispatch` 0.9.55 and `owner-queue` 0.25.2.
Two worktrees of this chat's own stand in its scratch folder, on the branches of dotclaude#38 and dotclaude#39; they go after the merges (`git worktree list` in the dotclaude clone).
Not checked since the last full save: items 9 to 12, and Reference.
Size of this block: 65 lines / 7473 bytes (target about 10,000, #646; ceiling 18,000).

### Next

1. **The heavy work is Ben's priority of today.** **#550,** the waiting line: builder `t550-heavy-line` at work since 14:30 UTC, plan at issues/550 issuecomment-8224240159, no pull request yet. Ben's merge word is asked in the general manager's chat.
   - **#648,** a browser test run takes the place, not the builder for its whole time: **Ben's go is in** (issuecomment-8224715104), for the body as it stands. It is blocked by #550. When that is merged: read the body against what #550 built. If what Ben would see or the done condition changes, ask again; if not, move the card to Ready and tell the general manager.
   - After #648 is live: a line on Python-PowerBI-DynastyFantasyFootball#1178 and Dugout-Standard-App#439, then Ben's one line for each project's `builders.settings.json`.
2. **The self-resets: "Chat knows itself"** (#619, its body).
   - **#643 is live** (PR #649). **The live check, this planner's:** the first half holds, three chats of three (issues/643 issuecomment-8225144608). Left: one role chat that was **cleared after 15:04 UTC on 2026-12-30**: its record's `chat` in the mod's `sessions/` folder against the last "Mapping internal session ... to CLI session ..." line for it in the app's `main.log`. It fails: say so on #619, and #631 is next. It holds: say so on #643 and #619, close #643 and #631, and tell the general manager that #644 may be asked.
   - **#644** (high): F1 to F3 are in its body. Ben's go is asked by the general manager after the check. The paragraph in his root `CLAUDE.md` is dotclaude#39, open, and Ben is asked for the merge word in this chat.
   - The planners' own clear stays paused in all three projects until #644 is live and two clears went well.
3. **#603:** the last six files are in dotclaude#38, open, and Ben is asked for the merge word in this chat. After the merge: pull the live folder, compare each saved copy with the file in use, post the result and close.
4. **#637, one talk with Ben:** a builder's end that nobody hears, and the list of who is awake (taken over from #630, which is closed). First to find out: whether the app's cap of 10 processes or its memory limit can be set, and what the pane's records already hold. Until then this planner compares the open pull requests with each manager's In flight between two items.
5. **#646,** the start packets: the general manager has trimmed its Decided list. Left: the same line to the docs manager at its next reset, then points 1 to 4 there; `dispatch.md` waits for #550.
6. **#632** (PR #645) stays open for one evening of Ben's use in which no saved chat is asked to prepare again.
7. **Idle compaction is off** (issues/630 issuecomment-8221379244). Left: see once that a chat over 200,000 tokens that waited over an hour answers without a summary, and post it on #405.
8. **#401:** only the measure is left, with the count of 2027-01-04.
9. **#625** closes when a later change of any followed skill has reached his account.
10. **#191, step 5:** done and checked (issuecomment-8221416596, issuecomment-8221776557). **2027-01-06:** Ben's button, whether it stays, goes on to step E and the other two projects, or is taken back. The way back: three files in `builder-state/proposed/before-191` of the main checkout, and the timer `Builders GitHub token` off.
11. **The security review** (#482 issuecomment-8126093602): the first draft advisory is published only after #191 and #193, then its text is read once more and Ben is asked by button (benjamininja/Python-PowerBI-DynastyFantasyFootball#564 issuecomment-8221055420). Not checked: whether the advisories hold every finding of the four reports; the local memory notes stay until then. What stays open in the git hook: GHSA-gp45-c8rq-2888, section T; section J of the second draft is open too.
12. **#430** (with Ben), **#456** and **#323:** nothing before the count of 2027-01-04.
13. **Later:** the clean-up after the move out of OneDrive (issues/235, step 11), after dynasty's prune and the Fabric clone check; #193's second ruleset; the account setting of issues/371 issuecomment-7259107035; the next ticket on `isHeard()` or `adopted()` corrects a sentence (issues/407 issuecomment-8186987953).

**Ben's order of milestones** (issues/401 issuecomment-8122889755): "No session can do harm", then "Sessions start, clear and end smoothly", then the rest. Today the heavy work goes before all of it.

### Waiting

- **On Ben:** one button in this chat, the merge word for dotclaude#38 and dotclaude#39. In the general manager's chat, later: his merge word for #550 and his go for #644.
- **On the general manager:** #550.
- **On any role chat's next clear:** the second half of the check on #643.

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

- **2027-01-06:** the assistant's second weekly report goes on #396; the first is issuecomment-8224792611. A first-reply average that is up two weeks running goes to Ben by button.
- **2027-01-04, one run of `tools/usage.py` over 2026-12-21 to that day,** and from it: ADR-0022's first count (#449), by role; resets, typed compacts and app compacts apart, split at 12-24 (#405 issuecomment-8036603942); the trial of #300 with Ben's button (its dispatches that went wrong are listed in the managers' state files); the wave-manager trial (#323); one button on the model, then #403 is lifted; and #456, late and lost messages before and after `d09a87b`, with Ben's question (issues/456 issuecomment-8068258314) and the refusals counted on #637. Leave the exam's sessions out: `exam-old` and `exam-new`.
- **2027-01-06:** Ben's button on the builders' login (item 11).
- **End of January:** ADR-0022's count for planners alone.
- **2027-06-20:** Ben renews the interaction limit of his account; it ends six months after he set it.

### Decided since the last merged state PR

Only what is in force and stands in no item above; the rest is on its tickets and in this file's history (#646).

- 2026-12-30, Ben: the planners go straight on after the overview (issues/427 issuecomment-8222064735). Live in the start line.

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
