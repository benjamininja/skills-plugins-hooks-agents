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

2026-12-26, about 17:15 UTC, by session 5776fafa-db1f-4d17-b500-8151905bb604, the lane's third
start. At work. Compacts since the last clear: 0.
**`session-dispatch`:** Ben typed it in this chat on 2026-12-26; that word carries over a reset by
the Tools planner, and after any other clear he types it again.

### Next

0. **The review of all 67 open tickets** (Ben's ask in this chat): the record is issues/487
   issuecomment-8098287701. Nothing is closed yet. Ben's yes on its parts 1 and 2 (12 and 5
   tickets), then the talks of part 3 a few at a time, by button here. What a close moves first
   stands in the record. The rewrites of part 4 are the planner's.
1. **PR #506 is on `main`** (2026-12-26, 16:47 UTC). The general manager asked this lane to hold its
   merges until its line after the pull. **Then the lane labels come first:** `lane:general` does
   not exist yet, and 55 of 67 open tickets have no lane label, so the general lane can dispatch
   nothing. Close what Ben says yes to before labelling, so that fewer need one.
2. **#508 (low, this lane, no builder):** one bullet in `docs/work-standard.md` on a private
   project's board, and in the same PR the paragraph "**`held` stays on until the rules can read
   the rest**" goes out. The brief is in the ticket's body. One document review, Ben's word.
3. **The clean-up of #487, in this order:** the six cards in Ready that are not ready
   (issuecomment-8097111568); then `held`, by the planner's checked list
   (issuecomment-8095960844) and the closed tickets of issuecomment-8095418197; then a lane label
   on every open ticket, and the standard's colors. Read back, then #487's closing is Ben's word.
4. **New tickets** keep to the seven milestones: at a start, `gh issue list --search "no:milestone"`.
5. **Board 4, for Ben's hand,** after PR #506: a view by lane, and a look that
   [By result](https://github.com/users/benjamininja/projects/4/views/11) is grouped by
   milestone. One queue entry with exact steps, sent ready to the general manager.
6. **#382** (held) and **#357** carry this lane's label too: the first waits for Ben's word or for
   the planned updates, the second is the boards' record.

### Waiting

- On Ben: his yes on the closes (Next, 0), asked in this chat. No queue entry.
- On the general manager: its line after the pull of PR #506 (Next, 1).
- On the dynasty planner: the milestones are in place; its label changes wait for the revised
  rule text there (`benjamininja/Python-PowerBI-DynastyFantasyFootball#884`,
  issuecomment-8095561403).
- On the Dugout Standard planner: nothing but whether the refined lane wording fits there
  (`benjamininja/Dugout-Standard-App#230`, issuecomment-8096013888); its board and labels are done.
- On the general manager's next branch sweep: the merged branch `docs/work-standard-lanes-487` on
  origin.

### In flight

No builder, no subagent and no open PR. PR #502 is closed out.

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
