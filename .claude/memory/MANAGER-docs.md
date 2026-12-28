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

2026-12-28, 12:45 UTC, by session d0c93d9b-f00f-40fd-964c-a4e09244f10f, the lane's fifteenth start, made by a reset
of the Tools planner. **Prepared, at the 300K alarm.** Compacts since the last clear: 0.
**`session-dispatch`:** Ben typed it in this chat on 2026-12-27; that word carries over a reset by the
Tools planner, and after any other clear he types it again.
This block: 152 lines, about 11144 bytes. The read list was not measured again.
`main`, the main checkout and the live clone stand at `3946381` (PR #582); `main`'s tests there ended green. That pull
changed `session-rules` (0.9.45), the role file and `PROJECT-RULES.md`: the next start reads them new.
**The plan's weekly usage stood at 94% at 12:34 UTC on 2026-12-28;** it starts again at 15:00 UTC. Look at it with
`get_usage` before a reviewer or a builder is started.
No subagent or background run is left.

### Next

1. **PR #583 (#57) waits for its review and re-proof**, head `eed0da3`, green by the builder's own check
   (issues/57 issuecomment-8150356279). Tier low, 13 lines: one review pass at `low`. At the re-proof also the vendor
   check with no argument on a copy of the head's tree: one known edit for `wayfinder`, no new drift; three
   `UPDATE available` are expected (`grilling`, `implement`, `improve-codebase-architecture`, newer than Ben's run).
   Then Ben's word by button (`skills/` and `vendor-skills.json` change), the merge, the pull by the general manager,
   the closeout, and the trial's line below.
2. **Which skills fit** (Ben, typed here 2026-12-28; his words: issues/176 issuecomment-8150108380). The proposal for
   all 37 stands on #176 (issuecomment-8150383431): 17 kept with a place in the flow, 7 kept as they are, 3 give one
   idea and leave, 10 leave. **He has not seen it: put it to him by button first thing**, in practical words. Three
   choices: which leave; which get their place first (this manager would start with `tdd`, `wayfinder`'s map form and
   the design pass on pages); one question at a time or rounds when he is grilled. Settled by him: `grill-me`,
   `grill-with-docs`, `grilling`, `wayfinder`, `microsoft-docs` and `ponytail` stay, and nothing leaves that we only
   drifted from. After his answer: drafts for the planner, one ticket for the removals and one for the rule text;
   the line in dynasty's `CLAUDE.md` goes to the dynasty planner.
3. **#581** (medium, the setup page for another owner): its blocker #233 is merged and both checkouts are pulled. Its
   card stood in Backlog at 12:20 UTC: the planner moves it to Ready. It needs Ben's go: look for it on the ticket.
   It touches no vendor file, so it may run beside another ticket.
   **Then #176**, the audit, over the skills that stay.
4. **The planner's start line:** still on hold (#562, PR #564): Ben types a planner's two lines. The pane can send them
   since PR #568 (#563, mod 0.24.0); the hold ends with the planner's own text PR, after a live try on #426. Until
   then, if the planner asks for its line, the lines go to the queue as an Action.
5. **Everything within each milestone stays up to date** (Ben, typed here 2026-12-27, on the board's
   view By result): not only the marks, also whether each open ticket's text, place and need still hold.
   - **#545 holds the first full read.** This lane's part is done, its three asks are settled; the rest is
     the planner's.
   - **At each start:** the work check: save the output of `tools/board.py items benjamininja 4
     --limit 400` to a file from Git Bash (PowerShell adds a byte-order mark that the check can't read),
     then `tools/work_check.py benjamininja/skills-plugins-hooks-agents --lanes --board <file>`. Last run
     2026-12-28, 11:45 UTC: no mark.
   - **The next full read:** when Ben asks. Method: the marks by script, then read-only subagents over the
     texts, by milestone; it cost about 590,000 tokens for three.

### Waiting

- On Ben: no queue entry. Two questions wait for the next start: Next, items 1 and 2.

### In flight

- `t57-wayfinder-research`, session 34e1d3a6-a151-4a61-9707-ea859a9b2d5d, ticket #57, low, branch
  `worktree-t57-wayfinder-research`, PR #583 at `eed0da3`. Idle, its work is done; it waits for the review.
- `t547-skill-updates` is closed out: worktree, branch and sessions are gone.

### Dispatched under the trial of #300 (to 2027-01-04)

- #528, 2026-12-27: went right. PR #542 merged as `3ff1f60` on Ben's word; tier held, no blocking finding.
- #55, 2026-12-27: went right. PR #553 merged on Green as `8ab8f66`; tier held, no blocking finding, closed out.
- #567, 2026-12-27: **counts as gone wrong:** three blocking findings, one of them upheld after the round
  (pull/569 issuecomment-8126066486). The tier held. PR #569 merged on Green as `36ef831`.
- #571, 2026-12-27: went right. PR #572 merged on Green as `dfb1b99`; tier held, no blocking finding, closed out.
- #432, 2026-12-27: went right. PR #575 merged as `a0d9e03` on Ben's word; tier held, no finding, closed out.
- #57, 2026-12-28: PR #583 is open; the verdict comes after its review.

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

- 2026-12-28, after 13:17 UTC: the first weekly run with the new report (PR #556). It should keep #43 open with the
  waiting updates and list nothing as removed upstream, since #51 has merged. Record it on #43.
- At #57's re-proof: did the security-review agent read the diff? The builder says so; read its own record and post it
  on #574. It is the second of three; the first is recorded (issues/574 issuecomment-8149516189).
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
- 2026-12-27, Ben by button here: "Both, PR 546 first" (issues/545 issuecomment-8122884460), and "Merge" for
  PR #546 at `16a18d4` (pull/546 issuecomment-8123164033).
- 2026-12-27, Ben by button here: "Merge now" for PR #554 at `316c155` (pull/554 issuecomment-8123977039).
- 2026-12-27, Ben by button here: "Merge now" for PR #556 at `a8fe2ab`, which closed #52
  (pull/556 issuecomment-8124792372).
- 2026-12-27, Ben by button in the planner's chat, by its report: "All 18, full audit" for #547 and #176
  (issues/545 issuecomment-8123734860).
- 2026-12-27, Ben by button here: "Start, keep the line" for #51 (issues/51 issuecomment-8125002690).
- 2026-12-27, Ben by button here: "Merge" for PR #565 at `d17ec81`; the model may start the new skill
  (pull/565 issuecomment-8125532703).
- 2026-12-27, Ben by button here: "Merge" for PR #575 at `a89f146` (pull/575 issuecomment-8126489258).
- 2026-12-28, Ben by button here, in his own words: the recommendation for PR #580 at `03f5c6e` accepted, so merged as
  `16cddcc`; the safety audit's table is answered with no flag change (issues/547 issuecomment-8149884223).
  The three updates newer than his run wait for the next round on #43.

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
- Skill use is counted from the transcripts by the `Skill` call's id, and a typed command by its timestamp:
  without that, copies made it 24 where 5 was right. Pool of four processes, 9 seconds.
- `tools/update_vendor_skills.py` has no mark for a skipped update: it stays in the weekly report (#43).
- A reviewer started while this session stands in its state worktree is refused `git -C` on another worktree:
  leave with `ExitWorktree` (keep) first. For a PR whose builder's worktree has moved on, the packet says to
  read the tree by commit.
- The vendor check on a PR's tree: `git archive <head>` into a scratch folder, then that copy's
  `tools/update_vendor_skills.py` with no argument, by the main checkout's interpreter.
- `main`'s run is read with `gh run list --event push --commit <sha of origin/main>`.
- An idle builder still holds its worktree's lock: `claude stop <short id>` first, then the closeout's dry run.
- A builder's security-review agent gets its diff only by the prompt that `references/builder.md` gives since
  PR #578; a brief need not repeat it.
