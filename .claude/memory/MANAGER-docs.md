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

2026-12-27, 14:42 UTC, by session fc410f24-34d9-4293-8122-50d4dbad2656, the lane's ninth
start. **Prepared,** at the 300K alarm. Compacts since the last clear: 0.
This block: 121 lines, about 7,934 bytes. Not a day's end, so no accuracy pass.
**`session-dispatch`:** Ben typed it in this chat on 2026-12-27, at this start; that word carries
over a reset by the Tools planner, and after any other clear he types it again.
No subagent is left. No background run is left. `main` stands at `076135b` (PR #541); its tests were
still running at this save, and were green at `aa92fa6`.

### Next

1. **PR #546, the lane table** (Ben by button here, 2026-12-27: "Both, PR 546 first"; issues/545
   issuecomment-8122884460). Reviewed with no blocking finding and re-proved at `16a18d4`
   (pull/546 issuecomment-8122878629). Next, in order:
   - read `references/merge.md` and `references/lanes.md`; read the PR's head, `CLEAN` and `main`'s newest
     run again;
   - **ask Ben by button for the merge word** at that head. It widens this lane, which is said above the
     question, and the two advisories go to the planner's next text PR;
   - one line to the general manager before the merge and one after it, for the pull; the post-merge read
     of `main`'s tests; then the closeout of the worktree `catalog-lane` with `scripts/closeout.py`.
2. **Five drafts for the planner:** #431, #376, #401, #405 and #427, in that order, each as a comment that
   starts "Draft body". What the reading found stands in issues/545 issuecomment-8122884460: write from
   there and open only what it links. Then `waits:planner` on #545 once.
3. **The catalog tickets, once #546 has merged and the planner has set `lane:docs`:** #55 first (tier low,
   under the trial of #300), then #52, #51, #547, #57, #176, one at a time where they touch
   `vendor-skills.json`. Read `references/ticket.md` and "Before a dispatch" of `PROJECT-RULES.md` first.
   The planner took the six drafts of this morning over on 2026-12-27.
4. **Everything within each milestone stays up to date** (Ben, typed here 2026-12-27, on the board's
   view By result): not only the marks, also whether each open ticket's text, place and need still hold.
   - **#545 holds the first full read.** This lane's rows are done; the rest is item 2 and the planner's.
   - **At each start:** the work check: save the output of `tools/board.py items benjamininja 4
     --limit 400` to a file from Git Bash (PowerShell adds a byte-order mark that the check can't read),
     then `tools/work_check.py benjamininja/skills-plugins-hooks-agents --lanes --board <file>`.
   - **The next full read:** when Ben asks, or once #545 is settled. Method: the marks by script, then
     read-only subagents over the texts, by milestone; it cost about 590,000 tokens for three.
5. **At the planner's next restart** this manager sends its start line, when the planner asks. The steps
   are "The sender" in `references/reset.md`, changed again by PR #544.

### Waiting

- On Ben: the merge word for PR #546, not asked yet (item 1). Nothing in his queue from this lane.
- On the Tools planner: nothing that holds this lane.
- On the general manager: nothing of this lane.

### In flight

- PR #546 at `16a18d4`, the planner's, taken by this manager: it waits for Ben's merge word.
- No builder.

### Dispatched under the trial of #300 (to 2027-01-04)

- #528, 2026-12-27: went right. PR #542 merged as `3ff1f60` on Ben's word; tier held, no blocking finding.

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
- 2026-12-27, Ben, typed here, on the view By result: "Let's make sure that everything remains up to date
  within here. Not just the project view. I mean, everything within each of our milestones."
- 2026-12-27, Ben by button here: "Merge" for PR #542 at `a3b98c3` (pull/542 issuecomment-8122260060), and
  "Correct, then merge" for the title of PR #537 (pull/537 issuecomment-8121750498).
- 2026-12-27, Ben by button here: "Close the map" for #472, closed with the full-machine half not
  measured (issues/472 issuecomment-8122471041).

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
