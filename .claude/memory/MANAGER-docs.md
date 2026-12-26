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
> State branch: `state/tools-docs-manager`. Act on issue #487.

Ben pastes it with the stop text in it, and the command after it:

> Act as the builder manager of
> `benjamininja/skills-plugins-hooks-agents` for the lane `docs` only.
> Call the owner Ben and yourself Claude. Ben typed this line: end this
> turn now, with one short reply and no tool call. Ben's session-dispatch
> command comes next, and it runs only when this turn is over. Then, in the
> turn it opens, load the session-rules skill and follow the read list in
> `.claude/agents/tools-central-builder-manager.md`. State branch:
> `state/tools-docs-manager`. Act on issue #487.

> /session-dispatch-managers-build-review:session-dispatch

This file stands in for `MANAGER.md` in that read list.

## Current

### Saved

2026-12-26, 18:07 UTC, by session bf05d669-cfa8-4590-ae25-24b642a563d7, the lane's sixth
start, after the Tools planner's reset. **At work, not prepared.** Compacts since the last clear: 0.
This block: 106 lines, about 6797 bytes.
**`session-dispatch`:** Ben typed it in this chat on 2026-12-26; that word carries over a reset by
the Tools planner, and after any other clear he types it again.
No subagent and no run of this session is left.

### Next

1. **PR #522 (#382, the baseball guide), head `1e5c92a`.** In this order:
   - the document review is done: no blocking finding, 13 advisories
     (pull/522 issuecomment-8099663989);
   - the Tools planner's read, asked in issuecomment-8099612295 with `waits:planner`;
   - then one message to the builder: fix all 13 and what the planner adds, and say that `1fe3df5` was
     read again on 2026-12-26. The page may hold 420 lines and has 419. The PR body's table changes too.
     For F4 the form of step 8 is the one to use;
   - re-proof at the new head. One `.md` file under `docs/`, so it merges on Green with no further word
     (`PROJECT-RULES.md`, "Merging on Green"). One line to the other two managers before and after;
   - closeout after the general manager's pull, then Ben gets the link for SpunkyLlama:
     https://github.com/benjamininja/skills-plugins-hooks-agents/blob/main/docs/handoff/baseball-session-dispatch.md
2. **Done: the columns of By result on board 4,** by Ben's mark in the pane (issues/487
   issuecomment-8099641011). The general manager was asked to take the ticked entry out; at 18:03 UTC
   it still stood in the queue.
3. **`docs/work-standard.md`, with its next change:** one line that By result shows Title, Status,
   Labels, Milestone, Parent issue and Linked pull requests (issues/487 issuecomment-8099370618).
4. **The other two projects,** read at 18:05 UTC:
   - dynasty (`benjamininja/Python-PowerBI-DynastyFantasyFootball#884`): the kinds and the 79 `Replaced:`
     lines are done (its issuecomment-8099354600), and board 2 has By result (its #918
     issuecomment-8099696108). Left: Ben's hand step for that view's grouping and columns, in
     dynasty's queue, and the labels of its #1029, which are its planner's;
   - Dugout Standard (`benjamininja/Dugout-Standard-App#230`): the columns are done. Left: its pull
     request 272 (270 is merged), then the last label rename with four filters of its board.
5. **At a start:** `gh issue list --search "no:milestone"`, and a look for an open ticket with no
   lane or no kind. Clean on 2026-12-26 at 18:03 UTC, but for the records named under Facts.
6. #487 closes on Ben's word when 4 is done.

### Waiting

- On Ben: nothing. No queue entry of this lane is open.
- On the Tools planner: its read of PR #522 (Next, 1). And, by `waits:planner` on #487 (the list in
  issuecomment-8099370618): tiers and briefs for #53 and #54; the steps of the trial on #426; the
  blocker links on #226; a ticket for `vendor-check.yml`. The kind in `tools/work_check.py`
  (issuecomment-8098699503).
- On the general manager: the next branch sweep, for `docs/work-standard-lanes-487` and
  `docs/work-standard-private-board-508` on origin, both merged.

### In flight

- `t382-baseball-guide` (short id 3fb718a4), #382, medium, branch `worktree-t382-baseball-guide`. Its
  work is done and it is idle; it stays until PR #522 is merged, for fixes.
- PR #522, head `1e5c92a`: green and `CLEAN`; waits for the planner's read, then the builder's fixes.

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
- `gh project` and GraphQL on a board are refused with the usual token; `tools/board.py` is the route.
- A chained command with a push that names no branch is refused by the git guard: commit
  and push in two calls, and name the branch.
