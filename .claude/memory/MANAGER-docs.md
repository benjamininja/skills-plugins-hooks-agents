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

1. **#487, the common standard for milestones and labels.** Ben answered the first
   round with research first, one standard for all three projects, dynasty's ways
   included (issues/487 issuecomment-8094310808). Four read-only subagents run in this
   chat: one per repository, one on the planning skills and GitHub's documentation.
   Next action: check their main figures, then write one evidence summary, safe for a
   public ticket.
2. A blind read: a fresh subagent gets the evidence only, never the leanings on #487,
   and proposes a standard. Then hold it against the leanings and bring Ben the
   result by button.
3. Still to ask: the state labels beside the board's Status, one color per label
   family, GitHub's unused default labels, who keeps the standard.
4. Then the planners of the other two projects comment on #487, before any label or
   milestone of theirs changes.
5. Then the shared document, with how an existing project is brought to the standard
   and how a new one starts small; then tools regrouped and read back.

### Waiting

- On Ben: nothing until the evidence is in.

### In flight

No builder. Subagents: the four of Next 1. If a clear came, look for their reports
before starting them again.

### Peers

The app's session ids, which a clear does not change; `SendMessage` takes them.

- tools-planner: local_067af4c2-4976-499b-9490-ff0135bdfd03 (this manager's planner)
- tools-builder-manager: local_16fb63ef-dbeb-445a-8e53-894900befbd4 (the general
  manager; it alone writes the queue file and pulls the checkouts)
- tools-owner-queue-manager: local_cebbdac0-e37f-4974-91ef-046c7178ad30
- dff-planner: local_2b9a633e-4b20-432e-9ad2-7c13190f1f54
- dugout-standard-planner: local_c7832ab2-0100-4f84-8ce1-b1984368d05a

### Reads and checks due

- The docs row of the lane table goes in PR #480, or after it: the planner's text.

### Decided since the last merged state PR

- 2026-12-26, Ben, by the planner's report: a docs manager, with #487 first.

## Reference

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
