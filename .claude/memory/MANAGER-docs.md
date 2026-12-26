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

2026-12-26, about 17:30 UTC, by session 5776fafa-db1f-4d17-b500-8151905bb604, the lane's third
start. **Prepared for its clear,** at about 300,000 tokens. Compacts since the last clear: 0.
**`session-dispatch`:** Ben typed it in this chat on 2026-12-26; that word carries over a reset by
the Tools planner, and after any other clear he types it again.
Nothing runs in the background.

### Next

1. **Ben's yes on 17 closes** (issues/487 issuecomment-8098287701, parts 1 and 2). Asked in this
   chat with two answers, "Close all 17" and "Only the 12 finished"; not answered at this save. On his
   yes: first move what the record's third column names, then close each with one line that links the
   record. #366 first needs the planner's word (issues/366 issuecomment-8098193557).
2. **PR #514 (#508)**, head `dd99e61`: its review is done and posted. Left: the three required checks,
   the general manager's line that merges are free (it merges PR #509 at this save), then Ben's
   merge word by button at that head. After the merge: closeout of the worktree and branch
   `docs/work-standard-private-board-508`, and one line to the general manager.
3. **The talks with Ben,** part 3 of the same record, a few at a time by button here: #426, #54, #53,
   #50, #226, #215, #382. #295 is the planner's to ask.
4. **What is open in this lane** (issues/487 issuecomment-8098413979): the columns of By result; the
   label `owner-led` after Ben's answer to the planner; a ticket for `vendor-check.yml`.
5. **Board 4, for Ben's hand:** a view by lane. One queue entry with exact steps, sent ready to the
   general manager, together with the columns of By result if Ben wants them.
6. **At a start:** `gh issue list --search "no:milestone"`, and a look for an open ticket with no lane.
7. #487 closes on Ben's word when 1 to 5 are done. #382 (held) and #357 carry this lane's label.

### Waiting

- On Ben: the closes (Next, 1); soon the merge word for PR #514. No queue entry of this lane.
- On the Tools planner: Ben's answer on the word `owner-led`; whether #366 closes.
- On the general manager: its line that merges are free; the next branch sweep, for the merged branch
  `docs/work-standard-lanes-487` on origin.
- On the dynasty planner: its label changes wait for its own rule text
  (`benjamininja/Python-PowerBI-DynastyFantasyFootball#884`, issuecomment-8095561403).
- On Dugout Standard: nothing. Its docs manager's three questions are answered there
  (`benjamininja/Dugout-Standard-App#230`, issuecomment-8098370951).

### In flight

PR #514 (above). No builder and no subagent.

### Peers

The app's session ids, which a clear does not change; `SendMessage` takes them.

- tools-planner: local_067af4c2-4976-499b-9490-ff0135bdfd03 (this manager's planner)
- tools-builder-manager: local_16fb63ef-dbeb-445a-8e53-894900befbd4 (the general
  manager; it alone writes the queue file and pulls the checkouts)
- tools-owner-queue-manager: local_cebbdac0-e37f-4974-91ef-046c7178ad30
- dff-planner: local_2b9a633e-4b20-432e-9ad2-7c13190f1f54
- dugout-standard-planner: local_c7832ab2-0100-4f84-8ce1-b1984368d05a

### Reads and checks due

- 2027-02-20: has a tools milestone closed, or is one close to it? If none, tools goes to
  lasting areas (Ben, 2026-12-26).

### Decided since the last merged state PR

- 2026-12-26, Ben, by the planner's report: a docs manager, with #487 first.
- 2026-12-26, Ben by button here: results plus Upkeep, seven for tools, kind labels only on
  maps and their tickets (issues/487 issuecomment-8094615279).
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

## Reference

### Facts

- The lane holds `docs/` without `docs/adr/`, the READMEs, and the upkeep of
  milestones, labels and board 4. Its tickets: `gh issue list --label lane:docs`.
- Dugout Standard's repository is private and #487 is public: nothing of its
  tickets goes there beyond their numbers (#357).
- `tools/board.py` can't set a view's grouping or columns: the boards token is
  refused (#357 issuecomment-8093728887). Grouping a view is a step for Ben's hand.
- `wayfinder:map` and the four `wayfinder:` ticket types are fixed names in the
  vendored `wayfinder` skill; `tools` scripts read `held`. A rename of these breaks them.
- The write guard lets this session write its state worktree only after
  `EnterWorktree` with that worktree's path.
- `tools/board.py items` reads 100 items unless `--limit` says more, and prints no warning:
  compare `totalCount` with the items read.
- A chained command with a push that names no branch is refused by the git guard: commit
  and push in two calls, and name the branch.
