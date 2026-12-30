# PLANNER: state of the Tools planner

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in
[PROJECT-RULES.md](PROJECT-RULES.md); this file is state. GitHub issues are
the record; this file links to them and does not repeat them.

**Shape (Ben, 2026-11-22, #243: "One Current block").** One Current block,
then Reference. Each state-back rewrites Current in place. Older state is
in this file's git history:
`git log -p origin/state/tools-central-planner -- .claude/memory/PLANNER.md`.

Last state-back: 2026-12-30, 14:35 UTC.

## Current

### Saved

2026-12-30, 14:35 UTC, by session 5d9cb49e-8903-4c96-abe0-c09cab468195 (app id `local_067af4c2-4976-499b-9490-ff0135bdfd03`, which a clear keeps), started at 14:13 UTC by Ben.
**Prepared, at about 310K tokens.** Compacts since the last clear: 0. **No restart is announced:** the planners' own clear is paused, so Ben types both lines.
The general manager is at work. The docs manager was cleared by Ben after this save and has started again: no reset. It has no work until item 3 is answered.
`origin/main` stands at `0e89f2a` (PR #641). Nothing of this chat runs, and no question to Ben is open here.
Not checked since the last full save: items 9 to 14, and Reference.
Size of this block: 71 lines / 8834 bytes (target about 10,000, #646; ceiling 18,000).

### Next

1. **The heavy work is Ben's priority of today** (typed here 2026-12-30). **#550,** the waiting line, has his go (issuecomment-8224011217), is tier high and in Ready; the general manager was told at 14:28 UTC to start it beside #632. Look first that its builder runs. Ben wants it live today; his merge word is asked in the general manager's chat. #551 is closed.
   - **Then the next ticket:** a builder holds a heavy place only while its tests run. Ben chose it as the piece after the line and **sees the plan before it is built.** The figures: issues/551 issuecomment-8224011848 and the body of #550 (13.9 hours at work, about 2.2 hours of test runs found). A first idea, not checked: each project's own test start takes the place (Playwright's global setup, a pytest fixture), so that no builder needs a new command. It touches all three projects: their planners read the plan.
2. **The rule text** (#630, #642, #628, #427, #401, #619) is written: branch `docs/saved-chats-sleep`, worktree `planner-rules-642`, commit `267d429`, version 0.9.55. The files stand within their budgets, `SKILL.md` at exactly 29,000. The hook's text after a compact is changed too. Run: `test_context_alarm.py` without its timing tests, and the tests of the skills and ADRs, all passed. **Left:**
   - F4 of PR #645: `SKILL.md`, "A clear also comes", the line on 45 minutes idle: not for a saved chat that has grown by less than 20,000 tokens. Trim as much as it adds.
   - the timing tests by themselves; `tools/build_catalog.py`, then `git diff CATALOG.md`; `/security-review`; the pull request; one document review by the general manager. #550 raises the same version line: whoever merges second goes above it.
   - **Ben sees the wording before the merge** (#642). Say to him that the rule on crossed merges in `lanes.md` is this planner's own choice.
3. **`waits:planner` on #401:** the docs manager read all 27 open tickets, and 18 have an outdated line (issues/401 issuecomment-8223745372). #550 and #551 are done since. Answer there line by line; the docs manager is awake, waits for that answer and asks whether it is to carry the accepted ones out. Five cards go back from In Progress. **One question for Ben by button:** whether the live proof of #627 moves to #644, so that #627 closes.
4. **#646,** the start packets, from the personal assistant's review. Its reply was sent. In the next reset line of each manager: trim Decided as point 2 there says.
5. **The self-resets: "Chat knows itself"** (issues/619 issuecomment-8223059492).
   - **#643** (low, no word of Ben's needed): its card goes to Ready when #632 is merged.
   - **The live check, this planner's,** after its pull: the `chat` field of the role chats' records in the mod's `sessions/` folder against the lines "Mapping internal session ... to CLI session ..." in the app's `main.log`, one chat after a clear too. It fails: say so on #619, and #631 is next. It holds: close #631.
   - **#644** (high): Ben's go is asked by the general manager after the check. Before its pull: this planner's pull request in dotclaude for the paragraph in his root `CLAUDE.md` ("A first message that is only the app's note ...").
   - The planners' own clear stays paused in all three projects until #644 is live and two clears went well.
6. **#632,** PR #645: the ruling on its review stands at pull/645 issuecomment-8223815197; the builder has pushed its repair (`6eef497`). It stays open for one evening of Ben's use.
7. **Who is awake, a small ticket,** designed with **#637** in one talk with Ben. New for it: the app closes idle chats when memory is short, 223 times in five days (issues/637 issuecomment-8224025869). Until then this planner compares the open pull requests with each manager's In flight between two items.
8. **#630, idle compaction is off** (issuecomment-8221379244). Left: see once that a chat over 200,000 tokens that waited over an hour answers without a summary.
9. **#603:** Football has answered (issuecomment-8223061648); Dugout Standard's answer is due there. Then the planner's own pull request in Ben's private configuration repository, with the settings files as in use, `dispatch-projects.json` too.
10. **#625** closes when a later change of any followed skill has reached his account.
11. **#191, step 5:** done and checked (issuecomment-8221416596, issuecomment-8221776557). **2027-01-06:** Ben's button, whether it stays, goes on to step E and the other two projects, or is taken back. The way back: three files in `builder-state/proposed/before-191` of the main checkout, and the timer `Builders GitHub token` off.
12. **The security review** (#482 issuecomment-8126093602): the first draft advisory is published only after #191 and #193, then its text is read once more and Ben is asked by button (benjamininja/Python-PowerBI-DynastyFantasyFootball#564 issuecomment-8221055420). Not checked: whether the advisories hold every finding of the four reports; the local memory notes stay until then. What stays open in the git hook: GHSA-gp45-c8rq-2888, section T; section J of the second draft is open too.
13. **#430** (with Ben), **#456** and **#323:** nothing before the count of 2027-01-04.
14. **Later:** the clean-up after the move out of OneDrive (issues/235, step 11), after dynasty's prune and the Fabric clone check; #193's second ruleset; the account setting of issues/371 issuecomment-7259107035; the next ticket on `isHeard()` or `adopted()` corrects a sentence (issues/407 issuecomment-8186987953).

**Ben's order of milestones** (issues/401 issuecomment-8122889755): "No session can do harm", then "Sessions start, clear and end smoothly", then the rest. Today the heavy work goes before all of it.

### Waiting

- **On Ben:** nothing in the queue. Coming, in the general manager's chat: his merge word for #632 (PR #645) and for #550, later his go for #644. Here: the wording of item 2, the question of item 3, the plan of item 1.
- **On the general manager:** #632, #550, then #643.
- **On the Dugout Standard planner:** its answer on #603.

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

- **2026-12-30:** the assistant's first weekly report goes on #396. A baseline that is up two weeks running goes to Ben by button.
- **2027-01-04, one run of `tools/usage.py` over 2026-12-21 to that day,** and from it: ADR-0022's first count (#449), by role; resets, typed compacts and app compacts apart, split at 12-24 (#405 issuecomment-8036603942); the trial of #300 with Ben's button (its dispatches that went wrong are listed in the managers' state files); the wave-manager trial (#323); one button on the model, then #403 is lifted; and #456, late and lost messages before and after `d09a87b`, with Ben's question (issues/456 issuecomment-8068258314) and the refusals counted on #637. Leave the exam's sessions out: `exam-old` and `exam-new`.
- **2027-01-06:** Ben's button on the builders' login (item 11).
- **End of January:** ADR-0022's count for planners alone.
- **2027-06-20:** Ben renews the interaction limit of his account; it ends six months after he set it.

### Decided since the last merged state PR

Only what is in force and stands in no item above; the rest is on its tickets and in this file's history (#646).

- 2026-12-29, Ben: a role session that has saved and gets a message that changes a fact in its file corrects and pushes it in that turn (issues/427 issuecomment-8192702167). It holds until item 2 is live.
- 2026-12-30, Ben: the planners go straight on after the overview (issues/427 issuecomment-8222064735).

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
