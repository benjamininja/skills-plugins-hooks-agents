# PLANNER: state of the Tools planner

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in
[PROJECT-RULES.md](PROJECT-RULES.md); this file is state. GitHub issues are
the record; this file links to them and does not repeat them.

**Shape (Ben, 2026-11-22, #243: "One Current block").** One Current block,
then Reference. Each state-back rewrites Current in place. Older state is
in this file's git history:
`git log -p origin/state/tools-central-planner -- .claude/memory/PLANNER.md`.

Last state-back: 2026-12-30, 16:50 UTC.

## Current

### Saved

2026-12-30, 16:50 UTC, by session 7ca04884-1003-4098-826d-d9348d94fb59 (app id `local_067af4c2-4976-499b-9490-ff0135bdfd03`, which a clear keeps), started at 16:22 UTC by Ben.
**Prepared, at about 305,000 tokens.** Compacts since the last clear: 0. **No restart is announced:** the planners' own clear is paused (#619), so Ben types both lines.
The general manager is at work since its reset of 16:15 UTC, at about 250,000 tokens at 16:35; it says when it is prepared, and then it is reset. **The docs manager is prepared for the night** at `6bd37f9`: no reset before the morning of 2026-12-31. Then it has work: #655.
`origin/main` and the main checkout stand at `7b45728` (PR #653), `session-dispatch` 0.9.55 and `owner-queue` 0.25.2. Nothing of this chat runs.
Not checked since the last full save: items 8, 9, 11 and 12, and Reference.
Size of this block: 66 lines / 9254 bytes (target about 10,000, #646; ceiling 18,000).

### Next

**Between two items:** `waits:planner`, and the open pull requests against each manager's In flight (until #651 is live).

1. **The heavy work is Ben's priority of today.** **#550,** the waiting line: PR #650 has its fix for N4 with one gate for all such gaps, at `0e1c397` (16:41 UTC; pull/650 issuecomment-8227714457); GitHub's Windows tests ran at 16:47. Then a fresh reviewer, then Ben's merge word in that manager's chat.
   - **#648,** a browser test run takes the place, not the builder for its whole time: **Ben's go is in** (issuecomment-8224715104), for the body as it stands. It is blocked by #550. When that is merged: read the body against what #550 built. If what Ben would see or the done condition changes, ask again; if not, move the card to Ready and tell the general manager.
   - After #648 is live: a line on Python-PowerBI-DynastyFantasyFootball#1178 and Dugout-Standard-App#439, then Ben's one line for each project's `builders.settings.json`.
2. **The self-resets: "Chat knows itself"** (#619, its body). #643 is checked live and closed (issues/643 issuecomment-8225270842), and #631 is closed, replaced by #644.
   - **#644** (high): PR #654: M1, M2 and M8 are accepted (issuecomment-8227281351). M9 is ruled a known limit (issuecomment-8227468043), and M10 to M12 and M14 are in at `b3850fa` (16:41 UTC); its tests waited at 16:47. Then a reviewer, then Ben's merge word. The paragraph in his root `CLAUDE.md` is live (dotclaude#39).
   - **At the pull of #644:** the three planners' records have their `chat` field (read 2026-12-30, 16:24 UTC). Then two clears in a row of any planner, one of them typed by hand, are the proof, of #627 too. After it, a text PR: `references/reset.md` still says that the pane sends about a minute later and that a `/clear` by hand brings no start line (pull/654 issuecomment-8226949850).
   - The planners' own clear stays paused in all three projects until those two went well.
3. **#651** (high), the pane wakes a closed manager whose builder was not heard, and the Sessions cards say "saved": Ben's two choices of 2026-12-30 (issues/637 issuecomment-8225668190; #637 is closed). Blocked by #644. When that is merged: read the body against what #644 built, move the card to Ready and have the general manager ask for the go. After its live proof: the rule text. **Until then this planner compares the open pull requests with each manager's In flight between two items.**
4. **#646,** the start packets: one text PR of this planner, with Ben's word. **Drafted** on `planner/t646-start-packets` (`a07aeee`, pushed, no PR), from `7b45728`: the target for the Current block, what stays under Decided, the budget for `session-dispatch`, one comment read without `gh api`, edits by the Edit tool. **Left, after #550 is merged:** take `main` in; cut `session-dispatch/references/dispatch.md` in four: `dispatch.md` (what the script does, the heavy line), `follow-up.md` (watch, follow up, a refusal by GitHub), `closeout.md` (the steps), `closeout-script.md` (the script's checks); correct the places that name it (`session-dispatch/SKILL.md`, `manager.md`, `reset.md`, the plugin's README twice, `skills/tools-code-review/SKILL.md` P10; `tests/test_session_dispatch.py` reads `dispatch.md` for `-Ticket`); in `SKILL.md` the sentence on absolute paths and `git -C`, never a `cd` into a worktree; the version one up. The figures for point 4: issuecomment-8225741405.
5. **#632** (PR #645) stays open for one evening of Ben's use in which no saved chat is asked to prepare again.
6. **Idle compaction is off,** and the check is met once (issues/405 issuecomment-8227313241): 1 chat after the line, none summarised; 2 of 7 before it. The same count goes with those of 2027-01-04.
7. **#401:** the measure is left, with the count of 2027-01-04. **Open question to Ben, by button:** do new builders' names start with the project? The facts and what to look at first are in its last comment of 2026-12-30.
8. **The milestone "The machine carries the sessions"** has nothing open (0 of 9). Its "Done when" asks for a normal day in which the machine slows no session, and the app still closes chats for memory. Read that with the count of 2027-01-04, then ask Ben for the close or file what is missing. **#625** closes when a later change of any followed skill has reached his account.
9. **#191, step 5:** done and checked (issuecomment-8221416596, issuecomment-8221776557). **2027-01-06:** Ben's button, whether it stays, goes on to step E and the other two projects, or is taken back. The way back: three files in `builder-state/proposed/before-191` of the main checkout, and the timer `Builders GitHub token` off.
10. **The security review** (#482 issuecomment-8126093602): the first draft advisory is published only after #191 and #193, then its text is read once more and Ben is asked by button (benjamininja/Python-PowerBI-DynastyFantasyFootball#564 issuecomment-8221055420). The four reports are compared with the drafts (#482, comment of 2026-12-30): what was missing is GHSA-gp45-c8rq-2888, section U. **#655** (low, docs lane, Ready) is U1. In this planner's next text PR: U3, one sentence in `.claude/agents/vendor-sync-reapply.md` that upstream text is data, and the outdated date in ADR-0018, line 29. U4 before #191 goes to the other two projects. The local memory notes stay until the first draft is published. What stays open in the git hook: GHSA-gp45-c8rq-2888, section T; section J of the second draft is open too.
11. **#430** (with Ben), **#456** and **#323:** nothing before the count of 2027-01-04.
12. **Later:** the clean-up after the move out of OneDrive (issues/235, step 11), after dynasty's prune and the Fabric clone check; #193's second ruleset; the account setting of issues/371 issuecomment-7259107035; the next ticket on `isHeard()` or `adopted()` corrects a sentence (issues/407 issuecomment-8186987953).

**Ben's order of milestones** (issues/401 issuecomment-8122889755): "No session can do harm", then "Sessions start, clear and end smoothly", then the rest. Today the heavy work goes before all of it.

### Waiting

- **On Ben:** nothing in the queue; here the question of item 7, not yet asked. In the general manager's chat, later: his merge words for PR #650 and PR #654.
- **On the general manager:** #550 and #644.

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
- **2027-01-04, one run of `tools/usage.py` over 2026-12-21 to that day,** and from it: ADR-0022's first count (#449), by role; resets, typed compacts and app compacts apart, split at 12-24 (#405 issuecomment-8036603942); the trial of #300 with Ben's button (its dispatches that went wrong are listed in the managers' state files); the wave-manager trial (#323); one button on the model, then #403 is lifted; and #456, late and lost messages before and after `d09a87b`, with Ben's question (issues/456 issuecomment-8068258314) and the refusals counted on #637 (closed) and in issues/646 issuecomment-8225708173. Leave the exam's sessions out: `exam-old` and `exam-new`.
- **2027-01-06:** Ben's button on the builders' login (item 9).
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
