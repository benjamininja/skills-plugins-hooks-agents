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

2026-12-26, by session 138c2cfe-0bec-4884-84db-60b2bd92fdbe, the lane's first
start. At work, not prepared. Compacts since the last clear: 0.
**`session-dispatch`:** Ben typed it in this chat on 2026-12-26.

### Next

1. **PR #492, the shared page `docs/work-standard.md`** (branch `docs/work-standard-487`, its
   own worktree). Reviewed, no blocking finding open (pull/492, the last comments). Next
   action: read Green at its head, Ben's merge word by button, the merge, one line to the
   other two managers before and after it, then `closeout.py` for the worktree. The general
   manager pulls the checkouts.
2. After the Tools planner's text PR and the `state_refs.py` ticket: take `held` off the
   tickets that only wait for a turn on a file, put `lane:general` on the 59 tickets with no
   lane, set one color per label family. Until then no `held` comes off.
3. Board 4: In review goes and a view by lane is made. The script can change neither a
   column nor a grouping, so both are steps for Ben's hand: one queue entry for all three
   boards once #366 has merged, sent ready to the general manager.
4. The weekly check is a script ticket, not filed yet: the Tools planner's to size.

### Waiting

- On Ben: the merge word for PR #492.
- On the Tools planner: its text PR and the script ticket; with them N3 of PR #492 (`waits:` read
  before a dispatch).
- On the dynasty and Dugout Standard planners: their own regroup, on Ben's yes (dynasty #884, Dugout
  Standard's #230). Both were prepared for a clear when told.

### In flight

No builder and no subagent.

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
- 2026-12-26, Ben by button here: an assignee is always a person (issuecomment-8095194268).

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
