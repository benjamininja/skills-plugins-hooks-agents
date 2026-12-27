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

2026-12-27, 13:36 UTC, by session 4d5d389f-492f-439c-bcc1-57cfefe8e291, the lane's seventh
start. **Prepared,** at the 300K alarm. Compacts since the last clear: 0.
This block: 104 lines, about 6,767 bytes. Not a day's end, so no accuracy pass; the tickets and PRs
under Next and Waiting were read live at 13:33 UTC.
**`session-dispatch`:** Ben typed it in this chat on 2026-12-27; that word carries over a reset by
the Tools planner, and after any other clear he types it again.
**One run is left going:** the document review of PR #537 at `f559107`, a subagent of this session. Its
end wakes this session, which posts the result on that PR and sends the planner one line. If no such
comment stands there, start the review again (packet: effort low, `tools-code-review`, P10 and P2).

### Next

1. **PR #537** (#533, medium), at `f559107`: all of Green is read and holds but the document review
   (pull/537 issuecomment-8121539781). Then: rule its findings; read Green and `main` again; one line to
   the other two managers; squash-merge, with no word of Ben (one path under `docs/`); one line after.
   The general manager pulls, then close out `t533-baseball-guide`. **Then give Ben the link to pass on
   to SpunkyLlama:** https://github.com/benjamininja/skills-plugins-hooks-agents/blob/main/docs/handoff/baseball-session-dispatch.md
2. **#528** (low), its card in Ready, free since #54 merged. It still has `waits:planner`: do three more
   lines join the brief (issues/528 issuecomment-8121453270)? On the answer: the dispatch, under the trial
   of #300, with one line on the ticket. After its merge: read the guide against its changes once.
3. **PR #538** (the planner's) makes lines 322 and 330-331 of the guide untrue. Proposed in the same
   comment: #537 merges first, then #538 changes those lines itself. No answer yet.
4. **At the planner's next restart** this manager sends its start line, when the planner asks (Ben,
   issues/426 issuecomment-8121241937). How it went on 2026-12-27, and how an empty chat shows:
   issues/426 issuecomment-8121515178.
5. **At a start:** the work check on tools: save the output of `tools/board.py items benjamininja 4
   --limit 400` to a file, then `tools/work_check.py benjamininja/skills-plugins-hooks-agents --lanes
   --board <file>`.

### Waiting

- On Ben: nothing from this lane.
- On the Tools planner: Next 2 and 3; the two points in issues/487 issuecomment-8100475141 (the map
  #472, the card of #401).
- On the general manager: nothing before the merge of PR #537, then the pull.

### In flight

- **`t533-baseball-guide`,** #533, session 0dcffe4e-f360-4df8-b3ca-122d859174d0: medium, no profile,
  dispatched 2026-12-27 from `f5839d4` on Ben's go (issues/533 issuecomment-8120985036), idle. Branch
  `worktree-t533-baseball-guide`, PR #537, head `f559107`, at the gate of Next 1.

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
- 2026-12-26, Ben in the Tools planner's chat: a soft end of the day, and the docs managers bring
  everything up to date (issues/427 issuecomment-8100272320).
- 2026-12-27, Ben by button here: "Close it now". #487 is closed, and #528 holds the rest
  (issues/487 issuecomment-8120193513).
- 2026-12-27, Ben by button here: the handoff guide stays for SpunkyLlama only, and is updated once,
  after #185 merges (#533, its body).
- 2026-12-27, Ben, typed here: "go ahead with the handoff guide now", so #533 goes before #528
  (issues/533 issuecomment-8120985036).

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
