# MANAGER-docs: state of the docs lane's builder manager

Where the lane stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in `PROJECT-RULES.md`;
this file is state and holds no rule. The Current block is rewritten whole
at every save. History is git's.

**Start line,** the same at every clear. The planner sends it at a reset:

> Act as the builder manager of
> `benjamininja/skills-plugins-hooks-agents` for the lane `docs` only.
> Call the owner Ben and yourself Claude. Load the session-rules skill and
> follow the read list in `.claude/agents/tools-central-builder-manager.md`.
> State branch: `state/tools-docs-manager`. Act on the state file's Next list.

Ben pastes it with the stop text in it, and the command after it:

> Act as the builder manager of
> `benjamininja/skills-plugins-hooks-agents` for the lane `docs` only.
> Call the owner Ben and yourself Claude. Ben typed this line: end this
> turn now, with one short reply and no tool call. Ben's session-dispatch
> command comes next, and it runs only when this turn is over. Then, in the
> turn it opens, load the session-rules skill and follow the read list in
> `.claude/agents/tools-central-builder-manager.md`. State branch:
> `state/tools-docs-manager`. Act on the state file's Next list.

> /session-dispatch-managers-build-review:session-dispatch

This file stands in for `MANAGER.md` in that read list.

## Current

### Saved

2026-12-27, 17:40 UTC, by session 5fa199e9-8598-46ca-9ada-b1eff417014f, the lane's thirteenth
start. **Prepared,** on Ben's ask, at a seam. Compacts since the last clear: 0.
This block: 153 lines, about 10,962 bytes. Not a day's end, so no accuracy pass; each item under Next, Waiting
and In flight was read live at this save.
**`session-dispatch`:** Ben typed it in this chat on 2026-12-27; that word carries over a reset by the
Tools planner, and after any other clear he types it again.
**Two builders stand idle,** both done with their work: see In flight. No subagent or background run is left.
`main` stands at `36ef831` (PR #569), its tests running at this save. The main checkout and the live clone stand
at `dfb1b99`, one merge behind. Worktrees: locked 5 (two of this lane), refused for another reason 5 (four `state/` ones and the planner's
`planner-security-text`), all else 0; no loose branch.

### Next

1. **#567, after the merge of PR #569** (`36ef831`, pull/569 issuecomment-8126350369):
   - read `main`'s run on `36ef831`; nothing merges in this lane before it is green;
   - the general manager's pull of both checkouts: the new heads come as a comment on #567, not as a message;
   - then the closeout of `t567-vendor-checks`: `references/dispatch.md` first, `claude stop`, dry run, `--apply`,
     `claude rm`.
2. **#432, PR #575** at `a89f146`: open, no comment on it yet. All required checks passed; the merge state is read again,
   since `main` has moved (no file shared with PR #569). Not reviewed and not re-proved.
   - One full review pass at `low`. The safety audit is not asked for (the ticket, "For the manager").
   - At the re-proof, also: `git grep -l setup-project-memory` names ADR-0005, ADR-0006 and ADR-0008 only, and the
     section Precondition of `skills/ask-matt/SKILL.md` is upstream's text. The builder left one mention of
     `project-memory-template` in a history note of `README.md`, which the brief does not name.
   - **Ben's word by button here** at the head that was re-proved: it changes `skills/`, `docs/adr/`,
     `vendor-skills.json` and `manifest.json`.
   - After the merge and the pull: its closeout, then the link step of item 3.
   - **Then, one at a time** (issues/545 issuecomment-8123734860), each when the planner has moved its card to Ready;
     all three stood in Backlog at this save: **#547** (medium; Ben's go "All 18, full audit" stands on it; its blocker
     #567 is closed; Ben runs each `--apply` by hand, as the ticket says), **#57**, **#176** (Ben keeps the full audit).
3. **The links in Ben's skills folder, once more after #432,** by his hand:
   `tools/relink_live.ps1 -Source <main checkout> -Apply -Prune`. Run the dry run first (the same line without
   `-Apply`): it should show one link to remove, `setup-project-memory`, and none to make. Then a ready Action to the
   general manager with the full command and the summary line he should see. The one for #51 is done
   (issues/51 issuecomment-8126110653), and its form worked.
4. **The planner's start line:** still on hold (#562, PR #564): Ben types a planner's two lines. The pane can send them
   since PR #568 (#563, mod 0.24.0); the hold ends with the planner's own text PR, after a live try on #426. Until
   then, if the planner asks for its line, the lines go to the queue as an Action.
5. **Everything within each milestone stays up to date** (Ben, typed here 2026-12-27, on the board's
   view By result): not only the marks, also whether each open ticket's text, place and need still hold.
   - **#545 holds the first full read.** This lane's part is done, its three asks are settled; the rest is
     the planner's.
   - **At each start:** the work check: save the output of `tools/board.py items benjamininja 4
     --limit 400` to a file from Git Bash (PowerShell adds a byte-order mark that the check can't read),
     then `tools/work_check.py benjamininja/skills-plugins-hooks-agents --lanes --board <file>`. Last run
     2026-12-27, 17:12 UTC: no mark.
   - **The next full read:** when Ben asks. Method: the marks by script, then read-only subagents over the
     texts, by milestone; it cost about 590,000 tokens for three.

### Waiting

- On Ben: nothing yet, and no entry of this session stands in the queue. His merge word for PR #575 comes after its
  review.
- On the general manager: the pull for PR #569, and the sweep of `worktree-t571-handoff-step` on origin.
- On the Tools planner: the tier and the place of #574 (the security-review agent's refused git call), and #547's card.

### In flight

- `t567-vendor-checks`, session 498cf226-d47b-4837-8fcb-dcee843c3bbd, ticket #567, low. Merged as `36ef831`; closeout
  waits for the pull.
- `t432-memory-skill`, session 54d16cb1-d80f-4235-9be0-82ecefe3b753, ticket #432, low. PR #575 at `a89f146`, waits for
  the review and the re-proof.

### Dispatched under the trial of #300 (to 2027-01-04)

- #528, 2026-12-27: went right. PR #542 merged as `3ff1f60` on Ben's word; tier held, no blocking finding.
- #55, 2026-12-27: went right. PR #553 merged on Green as `8ab8f66`; tier held, no blocking finding, closed out.
- #567, 2026-12-27: **counts as gone wrong:** three blocking findings, one of them upheld after the round
  (pull/569 issuecomment-8126066486). The tier held. PR #569 merged on Green as `36ef831`.
- #571, 2026-12-27: went right. PR #572 merged on Green as `dfb1b99`; tier held, no blocking finding, closed out.
- #432, 2026-12-27: PR #575 open and green; not reviewed yet.

### Peers

The app's session ids, which a clear does not change; `SendMessage` takes them.

- tools-planner: local_067af4c2-4976-499b-9490-ff0135bdfd03 (this manager's planner)
- tools-builder-manager: local_16fb63ef-dbeb-445a-8e53-894900befbd4 (the general
  manager; it alone writes the queue file and pulls the checkouts)
- tools-owner-queue-manager: local_cebbdac0-e37f-4974-91ef-046c7178ad30
- dff-planner: local_2b9a633e-4b20-432e-9ad2-7c13190f1f54
- dugout-standard-planner: local_c7832ab2-0100-4f84-8ce1-b1984368d05a
- dff-docs-manager: local_fd87506e-7690-4e1f-ae83-0d6c84f5b025
- dugout-standard-docs-manager: local_e60bd92c-75b3-4555-8020-f152fbc1ae9b

### Reads and checks due

- 2026-12-28, after 13:17 UTC: the first weekly run with the new report (PR #556). It should keep #43 open with the
  waiting updates and list nothing as removed upstream, since #51 has merged. Record it on #43.
- 2027-02-20: has a tools milestone closed, or is one close to it? If none, tools goes to
  lasting areas (Ben, 2026-12-26).

### Decided since the last merged state PR

- 2026-12-26, Ben, by the planner's report: a docs manager, with #487 first.
- 2026-12-26, Ben by button here: results plus Upkeep, seven for tools
  (issues/487 issuecomment-8094615279). Its third answer, on kinds, is replaced below.
- 2026-12-26, Ben here: the shared columns, if they passed a stress test, and they did;
  tools waits for the planners (issuecomment-8094747641). By button: links for order of
  work, one view per project (issuecomment-8094839641).
- 2026-12-26, Ben by button here: links only for real needs, the `backlog` label goes, and
  yes to dynasty's ten, Dugout Standard's six and the tools regroup
  (issuecomment-8095060674). Tools was regrouped the same day; the read-back is there.
- 2026-12-26, Ben by button here: an assignee is always a person (issuecomment-8095194268);
  PR #492 merged at `8d5b7e1` as `7309444` (pull/492 issuecomment-8095295578).
- 2026-12-26, Ben by button here: what no lane covers goes to the docs manager first, who drafts a
  proposal; the planner decides (issues/487 issuecomment-8096013073).
- 2026-12-26, Ben by button in the planner's chat: five columns, GitHub fills In Review
  (issues/487 issuecomment-8096406121). PR #502 merged at `1fb6021` as `f0ee3d0` on his word here
  (pull/502 issuecomment-8096706983). In Review is proven on board 4 (issuecomment-8096840185).
- 2026-12-26: PR #506 is on `main`; the clean-up of #487 is done but for PR #514: lanes, the Ready
  column, `held` and colors (issues/487 issuecomment-8098370997).
- 2026-12-26, Ben by button in the planner's chat: `human-led` in place of `owner-led`, and the
  Assignee says who (issuecomment-8098300810). In tools it stands on nine tickets (8098537874).
- 2026-12-26, Ben here: every ticket has a kind, closed ones too, in all three projects, and the
  history holds no bad precedent (issuecomment-8098699503). Tools is done: 232 tickets have a kind.
- 2026-12-26, Ben by button here: "Close all 16". Closed, with 24 closed tickets marked `Replaced:`
  (issuecomment-8098834903).
- 2026-12-26, Ben by button here: PR #514 merged at `211dee4` as `37965db`
  (pull/514 issuecomment-8098987854).
- 2026-12-26, Ben by button here, the seven talks and the boards' columns (issues/487
  issuecomment-8099370618): #54 remove, #53 pointers out, #50 into #176 with natural use first,
  #215 closed, #426 a one-day trial, #226 the full walkthrough later, #382 the long guide now, the same
  columns on all three boards, no view by lane.
- 2026-12-26, Ben in the Tools planner's chat: a soft end of the day, and the docs managers bring
  everything up to date (issues/427 issuecomment-8100272320).
- 2026-12-27, Ben by button here: "Close it now". #487 is closed, and #528 holds the rest
  (issues/487 issuecomment-8120193513).
- 2026-12-27, Ben by button here: the handoff guide stays for SpunkyLlama only, and is updated once,
  after #185 merges (#533, its body).
- 2026-12-27, Ben, typed here: "go ahead with the handoff guide now", so #533 goes before #528
  (issues/533 issuecomment-8120985036).
- 2026-12-27, Ben, typed here, on the view By result: "Let's make sure that everything remains up to date
  within here. Not just the project view. I mean, everything within each of our milestones."
- 2026-12-27, Ben by button here: "Merge" for PR #542 at `a3b98c3` (pull/542 issuecomment-8122260060), and
  "Correct, then merge" for the title of PR #537 (pull/537 issuecomment-8121750498).
- 2026-12-27, Ben by button here: "Close the map" for #472, closed with the full-machine half not
  measured (issues/472 issuecomment-8122471041).
- 2026-12-27, Ben by button here: "Both, PR 546 first" (issues/545 issuecomment-8122884460), and "Merge" for
  PR #546 at `16a18d4` (pull/546 issuecomment-8123164033).
- 2026-12-27, Ben by button here: "Merge now" for PR #554 at `316c155` (pull/554 issuecomment-8123977039).
- 2026-12-27, Ben by button here: "Merge now" for PR #556 at `a8fe2ab`, which closed #52
  (pull/556 issuecomment-8124792372).
- 2026-12-27, Ben by button in the planner's chat, by its report: "All 18, full audit" for #547 and #176
  (issues/545 issuecomment-8123734860).
- 2026-12-27, Ben by button here: "Start, keep the line" for #51 (issues/51 issuecomment-8125002690).
- 2026-12-27, Ben by button here: "Merge" for PR #565 at `d17ec81`; the model may start the new skill
  (pull/565 issuecomment-8125532703).

## Reference

### Facts

- The lane holds `docs/` without `docs/adr/`, the READMEs, and the upkeep of
  milestones, labels and board 4. Its tickets: `gh issue list --label lane:docs`.
- Dugout Standard's repository is private and #487 is public: nothing of its
  tickets goes there beyond their numbers (#357).
- `tools/board.py` can't set a view's grouping or columns: the boards token is
  refused (#357 issuecomment-8093728887). Grouping a view is a step for Ben's hand.
- GitHub refuses a GraphQL call with 30 label changes: eight per call, two calls at a time, work.
- No kind on purpose: the records #357, #396, #405, #407 and the token tests #275, #277, #279,
  #281, #314.
- `wayfinder:map` and the four `wayfinder:` ticket types are fixed names in the
  vendored `wayfinder` skill; `tools` scripts read `held`. A rename of these breaks them.
- The write guard lets this session write its state worktree only after
  `EnterWorktree` with that worktree's path.
- `tools/board.py items` reads 100 items unless `--limit` says more, and prints no warning:
  compare `totalCount` with the items read.
- A script of the main checkout runs by its full path from this worktree; a `git` command there is
  refused to a session that stands in a worktree.
- `gh project` and GraphQL on a board are refused with the usual token; `tools/board.py` is the route.
- A chained command with a push that names no branch is refused by the git guard: commit
  and push in two calls, and name the branch.
- Skill use is counted from the transcripts by the `Skill` call's id, and a typed command by its timestamp:
  without that, copies made it 24 where 5 was right. Pool of four processes, 9 seconds.
- `tools/update_vendor_skills.py` has no mark for a skipped update: it stays in the weekly report (#43).
- A reviewer started while this session stands in its state worktree is refused `git -C` on another worktree:
  leave with `ExitWorktree` (keep) first. For a PR whose builder's worktree has moved on, the packet says to
  read the tree by commit.
- The vendor check on a PR's tree: `git archive <head>` into a scratch folder, then that copy's
  `tools/update_vendor_skills.py` with no argument, by the main checkout's interpreter.
- `main`'s run is read with `gh run list --event push --commit <sha of origin/main>`.
- An idle builder still holds its worktree's lock: `claude stop <short id>` first, then the closeout's dry run.
- A builder's security-review agent gets its diff when its prompt says: no `cd`, no `git -C`, one command per call, the
  first one exactly `git diff --merge-base origin/main` (#574). Until #574 lands, put this in each brief.
