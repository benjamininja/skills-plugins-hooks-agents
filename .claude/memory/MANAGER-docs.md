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
**`session-dispatch`:** not typed in this chat yet. #487 does not need it; a
dispatch, a merge or a closeout does.

### Next

1. **#487, the common standard.** Ben settled every choice by button on 2026-12-26 (draft:
   issues/487 issuecomment-8094839641). All three planners have commented; what is taken in
   and what goes to Ben is issuecomment-8094956246. Next action: one last round with Ben by
   button: links only where the work can't be done before the other; the `backlog` label
   goes and a parked ticket is `held`; and, if the Dugout planner agrees (asked), what an
   assignee and In progress mean. Then the milestone lists of dynasty
   (issuecomment-8094918033) and Dugout Standard for his yes.
2. Then regroup tools (Ben: "Wait for the planners"): save every ticket's milestone and
   labels first, rename the milestones that carry on, make the new ones, move. The names
   and the two sentences of each are below, "The seven for tools".
3. Then the shared document in `docs/`, by a builder or by this manager's own PR (Ben's
   word). A `held` that means order becomes a link only after the planner's rule text and
   `state_refs.py` read open blockers.
4. Then board 4: four columns (In review goes), the view By result. `tools/board.py` can't
   change the options of Status or a view's grouping: a step for Ben's hand, or a ticket.

### Waiting

- On Ben: nothing.
- On the Dugout Standard planner: may questions 2 and 3 of its #226 go to Ben here, and the
  link to its list of milestones. If no answer comes, go on without them.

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

## Reference

### The seven for tools

Ben has seen the names and sentences and chose to wait for the planners before they are
made. The sort is of 2026-12-26 (78 open tickets); check it against the open list first.

| Milestone | Tickets |
|---|---|
| Owner queue: no answer lost, light to run | 147 183 185 202 226 234 334 343 344 347 350 407 438 443 448 474 |
| Sessions start, clear and end smoothly | 209 262 390 396 400 405 426 427 485 |
| From brief to merge without stalls | 175 212 232 233 323 356 358 359 363 376 382 389 401 403 417 430 447 456 486 488 |
| No session can do harm | 191 192 193 200 201 213 215 295 461 464 482 |
| Skills catalog current and safe | 43 50 51 52 53 54 55 57 176 477 |
| The machine carries the sessions | 217 235 379 472 |
| Upkeep | 47 357 366 410 431 432 433 487 |

Covers, and Done when, in the same order:

1. The owner-queue pane: answers, entries, roles and start lines in it, its look and its
   load. Done: no open ticket describes an answer that can get lost, and reading the queue
   no longer slows the machine.
2. One session's own life: start, size and tokens, saves, clears, resets, evening and
   morning. Done: the daily routine runs for a week with no lost state and no forced compact.
3. What happens to a ticket or between sessions: briefs, lanes, dispatch, messages, reviews,
   proof, merge, closeout, approvals. Done: ten tickets in a row reach their merge with no
   stop caused by a missing or unclear rule.
4. The git guard, credentials, settings checks, branch rules, isolation, the threat model.
   Done: every open point of the threat model is closed, or accepted by Ben.
5. The skills carried here: updates, renames, removals, and which may start by themselves.
   Done: no upstream update has waited longer than a month, and every skill that may start
   by itself is audited.
6. The computer: memory, processor, folders, restore. Done: a normal day runs without the
   machine slowing the sessions, and a second laptop can be set up from the written steps.
7. Boards, labels, records, the memory template, and whatever fits nowhere else. Standing.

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
