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

2026-12-26, 17:25 UTC, by session 73df56d4-0c77-47f2-953e-3e766f422b6b, the lane's fourth
start. **Prepared for its clear,** at about 310,000 tokens. Compacts since the last clear: 0.
**`session-dispatch`:** Ben typed it in this chat on 2026-12-26; that word carries over a reset by
the Tools planner, and after any other clear he types it again.
Nothing runs in the background.

### Next

1. **PR #514 (#508), head `211dee4`: ask Ben's merge word by button.** Review and answers are posted
   (pull/514 issuecomment-8098834376); its checks passed and it was `CLEAN` at this save. Before the
   merge: read its Green and `main`'s newest run again, and tell the other two managers in one line;
   PR #513 and PR #510 are open too. After it: closeout of the worktree and branch
   `docs/work-standard-private-board-508`, and one line to the general manager.
2. **The talks with Ben,** a few at a time by button here (issues/487 issuecomment-8098287701,
   part 3): #426, #54, #53, #50, #226, #215, #382. #295 is the planner's to ask.
3. **The other two projects:** kinds on all tickets and a clean history, by their docs managers.
   Look for the result on `benjamininja/Python-PowerBI-DynastyFantasyFootball#884`
   (after issuecomment-8098700020) and `benjamininja/Dugout-Standard-App#230`
   (after issuecomment-8098700506). Nothing to do before that but answer a question.
4. **For Ben, a small choice:** the same columns in By result on all three boards (Labels, Milestone,
   Parent issue, Linked pull requests)? The advice is yes; the planners comment first
   (issues/487 issuecomment-8098413979, point 3).
5. **Board 4, for Ben's hand:** a view by lane, with the columns of 4 if Ben wants them. One queue
   entry with exact steps, sent ready to the general manager.
6. **At a start:** `gh issue list --search "no:milestone"`, and a look for an open ticket with no
   lane or no kind. #515 has none of them until the planner has sized it.
7. #487 closes on Ben's word when 1 to 5 are done. #382 carries this lane's label too.

### Waiting

- On Ben: the merge word for PR #514 (Next, 1), asked by the next session. No queue entry of this lane.
- On the Tools planner: the size, kind, milestone and lane of #515; the kind in `ticket.md` and in
  `tools/work_check.py` (issues/487 issuecomment-8098699503); a ticket for `vendor-check.yml`, which
  hides removed entries (issuecomment-8098413979, point 5).
- On the general manager: the next branch sweep, for the merged branch
  `docs/work-standard-lanes-487` on origin.
- On the dynasty and Dugout Standard docs managers: Next, 3.

### In flight

PR #514, at `211dee4`: waits for Ben's merge word. No builder and no subagent.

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
- A chained command with a push that names no branch is refused by the git guard: commit
  and push in two calls, and name the branch.
