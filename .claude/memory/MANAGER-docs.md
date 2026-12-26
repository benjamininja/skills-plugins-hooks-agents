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

2026-12-26, 15:35 UTC, by session c25ccee3-6aab-45fb-a09c-47aa5d3ffcfc, the lane's second
start. Compacts since the last clear: 0. **Not prepared: at rest, with nothing to do until a
wait below ends.**
**`session-dispatch`:** Ben typed it in this chat on 2026-12-26; after a clear he types it again.
**Accuracy pass:** made at the save of 14:32 UTC; at this one #487, #366, PR #490 and the two
other projects' records were read. Not checked: the live boards' grouping.
The size alarm knows a session as a role only when its first message begins with its start line
(issues/400 issuecomment-8095418160); any other session watches its own size.
Sizes: 92 lines, 5578 bytes for this block (budget 300 / 18,000).

### Next

1. **#487 stays open for the clean-up; the standard itself is done:** `docs/work-standard.md`,
   PR #492, and PR #502 of 2026-12-26 (five columns, what no lane covers). Nothing to do on it
   until the Tools planner's text PR (#366) is on `main`. Next action at a start: look whether
   it is, and whether a planner has asked something there.
2. **Then the clean-up,** from the planner's checked list in issues/487 issuecomment-8095960844
   (`held`) and the older one in issuecomment-8095418197 (closed tickets, lanes): `held` off
   where it says so, a lane label on every open ticket, the standard's colors. **No `held`
   comes off before the text is live.**
3. **Board 4, for Ben's hand,** when #366 has merged: a view by lane is made, and a look that
   [By result](https://github.com/users/benjamininja/projects/4/views/11) is grouped by
   milestone. One queue entry with exact steps for all boards that are due, sent ready to the
   general manager. In Review stays, and GitHub fills it (issues/487 issuecomment-8096406121).
4. **New tickets** keep to the seven milestones: at a start, `gh issue list --search "no:milestone"`.
5. **In Review, after Ben has set the workflow's target on board 4:** #464 moves there by hand if
   it is still open (#474 and #493 have closed); the first PR after it shows whether GitHub
   fills the column. If it can't, the standard's page is corrected.
6. **#382** (held) and **#357** carry this lane's label too: the first waits for Ben's word or for
   the planned updates, the second is the boards' record.

### Waiting

- On Ben: no queue entry of this session.
- On the Tools planner: its text PR (#366), with a rule to read `waits:planner` before a dispatch
  (issues/487 issuecomment-8095304669), who moves a card back from In Review, and the
  personal-assistant's role file on `tools/work_check.py` (issuecomment-8096706966); the
  `state_refs.py` ticket.
- On Ben, asked by the Tools planner: the workflow's target for In Review, once on each board.
- On the dynasty planner: the milestones are in place; its label changes wait for the revised
  rule text there (`benjamininja/Python-PowerBI-DynastyFantasyFootball#884`,
  issuecomment-8095561403).
- On the Dugout Standard planner: whether the refined lane wording fits there
  (`benjamininja/Dugout-Standard-App#230`, issuecomment-8096013888). Tools and dynasty said yes.
- On the Dugout Standard planner: milestones and labels are done; its texts and Ready are left
  (`benjamininja/Dugout-Standard-App#230`, issuecomment-8095367754).
- On the general manager's next branch sweep: the merged branch `docs/work-standard-487` on origin.

### In flight

No builder, no subagent and no open PR. The closeout of the worktree `work-standard-lanes`
(branch `docs/work-standard-lanes-487`, PR #502) is due after the general manager's pull.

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
  (pull/502 issuecomment-8096706983).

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
