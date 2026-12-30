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

2026-12-30, 13:16 UTC, by session 60b930e1-bfbb-4810-b5da-74395d0bde85, the lane's twenty-fifth start, by the planner's reset.
**At work, not prepared.** Compacts since the last clear: 0.
**`session-dispatch`:** Ben typed it in this chat on 2026-12-29; that word carries over a reset by the
Tools planner, and after any other clear he types it again.
`origin/main` and the main checkout stand at `fe16182`, and `main`'s test run on it is green.
The plan's weekly usage stood at 30% on 2026-12-30, 13:10 UTC. Look at it with `get_usage` before a reviewer or a builder is started.
No subagent or background run is left; one builder waits (In flight).

### Next

1. **#636, five more skills in the marketplace file** (part of #625): builder `t636-five-skills` is done at `2cb612b`, pushed, and waits
   (issues/636 issuecomment-8222039772). In order:
   - It opens no pull request before PR #634 of the general lane is merged: both change `docs/adr/README.md`. At 2026-12-30, 13:15 UTC, #634
     was open, its Windows checks running at `7f6bef9`. The general manager was asked for one line at that merge; if none came, read
     `gh pr view 634`. Then tell the builder: take `main` in, prove again, open the pull request.
   - Review, re-proof with `claude plugin validate --strict .` in its worktree, then **Ben's merge word by button here**: a root file and an ADR.
   - **Right after the merge:** a queue entry with "His steps" of issues/625 issuecomment-8221708601; Ben asked for it. The old uploads of
     `microsoft-docs`, `grill-me` and `grill-with-docs` go last, each only after its new one has worked. If `/grill-me` fails in claude.ai,
     he starts `grilling` by its own name. The result goes on #625 and closes #636.
   - #625 closes when a later change of any followed skill on `main` has reached his account (issues/625 issuecomment-8221949308).
2. **`/microsoft-docs` for builders:** Ben added the three lines on 2026-12-29, and the file was read back (issues/611
   issuecomment-8188955810). Left: the first builder that uses the skill shows whether it works, with one line on #611.
3. **Everything within each milestone stays up to date** (Ben, typed here 2026-12-27, on the board's
   view By result): not only the marks, also whether each open ticket's text, place and need still hold.
   - **At each start:** the work check: save the output of `tools/board.py items benjamininja 4
     --limit 400` to a file from Git Bash (PowerShell adds a byte-order mark that the check can't read),
     then `tools/work_check.py benjamininja/skills-plugins-hooks-agents --lanes --board <file>`. Last run
     2026-12-30, 13:15 UTC: no mark.
   - **The next full read:** when Ben asks. Method: the marks by script, then read-only subagents over the
     texts, by milestone; it cost about 590,000 tokens for three.

### Waiting

- The Discord skill's move is done (Python-PowerBI-DynastyFantasyFootball#1149, closed 2026-12-30). The old upload in his account is gone too
  (issues/625 issuecomment-8221919820).
- For the next pull request on `docs/setup/machine-layout.md`, no ticket of its own: P11 also counts a real folder with a `SKILL.md`,
  and `--only P11` runs one pair (PR #624); the page names neither.
- On Ben: nothing. His cleanup of old copies is done and checked (issues/625 issuecomment-8221919820), and its entry has left the queue.
- On the general manager: one line at the merge of PR #634 (Next, 1).
- On the planner: nothing.

### In flight

- `t636-five-skills`, session b8cda4c8-ea9f-4e20-89a5-17654fb559d2, ticket #636, tier low, from `fe16182`; branch
  `worktree-t636-five-skills`, built and pushed at `2cb612b`. Gate: PR #634 (issues/636 issuecomment-8222003077). No pull request yet.
- Closed out: `t587-remove-three-skills`, `t588-mit-notices`, `t176-skill-audit`, `t599-apache-text`,
  `t596-catalog-count`, `t612-skill-updates`, `t611-setup-walk`, `t613-roadmap-leaves` and `t625-account-marketplace`; the branches on
  origin are left for the general manager's sweep.

### Dispatched under the trial of #300 (to 2027-01-04)

- #528, 2026-12-27: went right. PR #542 merged as `3ff1f60` on Ben's word; tier held, no blocking finding.
- #55, 2026-12-27: went right. PR #553 merged on Green as `8ab8f66`; tier held, no blocking finding, closed out.
- #567, 2026-12-27: **counts as gone wrong:** three blocking findings, one of them upheld after the round
  (pull/569 issuecomment-8126066486). The tier held. PR #569 merged on Green as `36ef831`.
- #571, 2026-12-27: went right. PR #572 merged on Green as `dfb1b99`; tier held, no blocking finding, closed out.
- #432, 2026-12-27: went right. PR #575 merged as `a0d9e03` on Ben's word; tier held, no finding, closed out.
- #57, 2026-12-28: went right. PR #583 merged as `e360aa4` on Ben's word; tier held, one advisory finding, closed out.
- #590, 2026-12-28: went right. PR #592 merged as `5fcfe06` on Ben's word; tier held, no finding, closed out.
- #585, 2026-12-28: went right. PR #593 merged as `4eebfce` on Ben's word; tier held, no blocking finding, closed out.
- #587, 2026-12-28: went right. PR #595 merged as `357dce4` on Ben's word; tier held, two advisory findings (#596).
  It had Ben's go too. Closed out.
- #588, 2026-12-28: went right. PR #598 merged as `c220a73` on Ben's word; tier held, one advisory finding, which came
  from the ticket's own text and was fixed before the merge. Closed out.
- #599, 2026-12-28: went right. PR #600 merged as `f937a7e` on Ben's word; tier held, no finding, closed out.
- #596, 2026-12-28: went right. PR #602 merged as `1094d4a` on Ben's word; tier held, no finding, closed out.
- #636, 2026-12-30: at work. It has Ben's go too.

### Peers

The app's session ids, which a clear does not change; `SendMessage` takes them.

- tools-planner: local_067af4c2-4976-499b-9490-ff0135bdfd03 (this manager's planner)
- tools-builder-manager: local_16fb63ef-dbeb-445a-8e53-894900befbd4 (the general
  manager; it alone writes the queue file and pulls the checkouts)
- dff-planner: local_2b9a633e-4b20-432e-9ad2-7c13190f1f54
- dugout-standard-planner: local_c7832ab2-0100-4f84-8ce1-b1984368d05a
- dff-docs-manager: local_fd87506e-7690-4e1f-ae83-0d6c84f5b025
- dugout-standard-docs-manager: local_e60bd92c-75b3-4555-8020-f152fbc1ae9b

### Reads and checks due

- None with a date. The weekly vendor report on #43 is read when it comes; PR #618 took in the two updates that waited.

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
- 2026-12-28, Ben by button here: "Merge" for PR #583 at `eed0da3` (pull/583 issuecomment-8150593827), and on the
  skills "All 13", "Those three" and "Rounds of up to 4" (issues/176 issuecomment-8150594389).
- 2026-12-28, Ben by button here: "Yes, after 9:00" for #581 (issues/581 issuecomment-8150855101), and "Merge" for
  PR #589 at `ca8a0f7`, the MIT license with it (pull/589 issuecomment-8159885056).
- 2026-12-28, Ben by button here: "Merge" for PR #592 at `12fc31c` (pull/592 issuecomment-8160471851), and "Merge" for PR #593 at
  `7017221` (pull/593 issuecomment-8162220904), and "Merge" for PR #595 at `b5814a9`
  (pull/595 issuecomment-8163790628).
- 2026-12-28, Ben by button here: "Merge" for PR #598 at `270e10d` (pull/598 issuecomment-8165007172).
- 2026-12-28, Ben by button here: "Merge" for PR #600 at `338b12a` (pull/600 issuecomment-8165367747).
- 2026-12-28, Ben by button here: "Merge" for PR #602 at `6a84861` (pull/602 issuecomment-8165974896).
- 2026-12-28, Ben by button in the pane: the audit of all 18 skills starts (issues/176 issuecomment-8165062693).
- 2026-12-29, Ben by button here: "All three, setup first" (issues/401 issuecomment-8186806418).
- 2026-12-29, Ben by button here: "Clean up and extend check" for the old skill copies; all five July plans leave the README
  (issues/613 issuecomment-8187627929).
- 2026-12-29, Ben by button here: "Merge (Recommended)" for PR #618 at `c36f8f2` (pull/618 issuecomment-8188139925), and for PR #617 at
  `7584f5b` (pull/617 issuecomment-8188140734).
- 2026-12-29, Ben by button here: "All three projects" for `/microsoft-docs` (issues/611 issuecomment-8188213560).
- 2026-12-29, Ben, from the pane and by button here: the four uploads stay, which replaces the clean-up above, and his account is to
  follow "Ben's own catalog" (issues/613 issuecomment-8188397423).
- 2026-12-29, Ben by button here: "Merge (Recommended)" for PR #622 at `824020c` (pull/622 issuecomment-8189200478), after three
  additions he asked for (issues/613 issuecomment-8188937587); and 'Caveman lite' stays in his preferences (issuecomment-8189217665).
- 2026-12-29, Ben by button here: "Merge (Recommended)" for PR #626 at `7d51daa` (pull/626 issuecomment-8189678691).
- 2026-12-30, Ben, typed here: the three other skills are added "the same way" (issues/625 issuecomment-8221842910); by button here: "Delete the
  old upload (Recommended)" for the Discord skill and "Yes, delete all four (Recommended)" for the packed files (issuecomment-8221869153).

## Reference

### Facts

- The lane's files stand in the lane table of `PROJECT-RULES.md`, `.claude-plugin/` among them since PR #629.
  Its tickets: `gh issue list --label lane:docs`.
- The git guard refuses a heredoc whose text looks like a git command: edit a file with the Edit tool.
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
- Skill copies reach a session from three places: the live links, a real folder beside them, and Ben's account uploads under
  `plugins/synced`. The settings file marks the uploads off, and the app offers them all the same (issues/613 issuecomment-8187380514).
- `deep-research` is no skill of this repository: it comes with the Claude desktop app (pull/583 issuecomment-8150496333).
- The account's uploads serve claude.ai and Cowork, where this machine's skill links do not reach (issues/613 issuecomment-8188397423):
  never propose removing one as a mere copy.
- The catalog's `grill-me` and `grill-with-docs` only call `grilling` and `domain-modeling`; alone in an account they do nothing.
- A builder's message can miss this session while it stands idle: the builder of #596 did not find it in the session
  list (2026-12-28). The builder's state-back on its ticket holds the report: look there and at `gh pr list`.
- Claude's help pages do not say how a plugin's skill is told from an upload of the same name, in claude.ai or Cowork (issues/625): the old
  one is switched off first. Uploads are listed at claude.ai/customize/skills/yours.
- Whether a session reads a rule is counted by its tool calls that name the file: 1,089 of 1,094 for the preferences (issues/613
  issuecomment-8189217665).
