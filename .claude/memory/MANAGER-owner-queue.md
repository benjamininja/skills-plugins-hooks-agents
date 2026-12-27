# MANAGER-owner-queue: state of the owner-queue lane's builder manager

Where the lane stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill, in `PROJECT-RULES.md` and,
for two managers side by side, in #407; this file is state and holds no
rule. The Current block is rewritten whole at every save. History is
git's.

**Start line,** the same at every clear. The planner sends it at a reset:

> Act as the builder manager of
> `benjamininja/skills-plugins-hooks-agents` for the lane `owner-queue`
> only. Call the owner Ben and yourself Claude. Load the session-rules
> skill and follow the read list in
> `.claude/agents/tools-central-builder-manager.md`. State branch:
> `state/tools-owner-queue-manager`. Act on issue #407's order.

Ben pastes it with the stop text in it (PR #444), and the command after it:

> Act as the builder manager of
> `benjamininja/skills-plugins-hooks-agents` for the lane `owner-queue`
> only. Call the owner Ben and yourself Claude. Ben typed this line: end
> this turn now, with one short reply and no tool call. Ben's
> session-dispatch command comes next, and it runs only when this turn is
> over. Then, in the turn it opens, load the session-rules skill and follow
> the read list in `.claude/agents/tools-central-builder-manager.md`. State
> branch: `state/tools-owner-queue-manager`. Act on issue #407's order.

> /session-dispatch-managers-build-review:session-dispatch

This file stands in for `MANAGER.md` in that read list.

## Current

### Saved

2026-12-27, 18:18 UTC, by session 183c1ead-aee2-44ee-9284-9b28613d3f77, named
**tools-owner-queue-manager**. **Prepared, at the end of Ben's day:** it takes no new work and
waits for its reset in the morning. No builder is at work, no background command, no subagent.
Compacts since the last clear: 0.
**`session-dispatch`:** Ben typed it in this chat on 2026-12-27; the word carried over the
planner's reset of 18:02 UTC (`references/reset.md`).
**The accuracy pass was made** at this save: `state_refs.py`, then each item of Next, Waiting, In
flight and "Reads and checks due" against its record. `main` is green at `e8bd51c`, where the
general manager's line has both checkouts too. Not checked: the live checks under "Reads and
checks due", and the older lines under Decided beyond the state of their tickets.
The Current block's size is what `save_state.py` printed (budget 300 / 18,000).

### Next

**The lane ends when both live checks have passed** (Ben's answer, issues/407
issuecomment-8126410291); then `lanes.md`, "Folding a lane back", runs with no new question. Until
then this manager takes a fix that a check asks for.

1. **#577, PR #579,** tier low, on Ben's go "Correct them". Green at `9c7db93`, the review has no
   blocking finding (pull/579 issuecomment-8127182855). First its three advisory findings, F1 to
   F3, three sentences in the mod's README: a fresh builder on the same branch (same `-Name
   t577-docs`, `-NoSetup`), or one message to the old one if it still stands. Then CI at the new
   head, the three sentences read against the code, `reproof.py`, Ben's merge word by button, the
   merge, and the closeout after the general manager's pull. Row 0011 of `docs/adr/README.md`
   stays out: the planner takes it in its text PR for #233.
2. **The live check of #555** (issues/555 issuecomment-8127183642). The planner's answer: run it,
   the app need not be opened again (issues/407 issuecomment-8126960360). A throwaway chat gets a
   note, then a start line of a state branch no role uses, and holds that role. The result goes on
   the ticket, and the chat is closed after it.
3. **The live check of #563** is the planner's, on #426, at its next start; Ben is asked first.

### Waiting

- On Ben: nothing. No entry of this session is in the queue.
- **Opening the app again is not needed for the checks.** At 18:17 UTC every running role chat but
  dff-app-manager (16:51) had started after the pull of mod 0.24.0 (17:15). If that chat is reset
  in the morning, nothing is left for a restart to do, and this manager tells Ben so: he was told to
  wait for its word on it.
- No merge here before `main` is green on its newest commit.

### In flight

- **`t577-docs`**, #577, tier low, session 2557a581-f826-4eb8-b112-1f46320bab76, idle, all
  pushed. Branch `worktree-t577-docs`, head `9c7db930e84d37cc2b55e33dba0a324b4175538e`, PR #579,
  open. It waits for F1 to F3, then the merge word. It met its tier's turn cap once (issues/577
  issuecomment-8126968423). It does not count for the trial of #300.

**Second trial of #300** (to 2027-01-04): this manager dispatched seven tickets without Ben's
word, #374 (PR #413), #473 (PR #479), #350 (PR #519), #185 (PR #531), #344 (PR #534),
#347 (PR #541) and #555 (PR #559). Nothing went wrong with six of them. On #347 a blocking
finding was upheld: it counts as one that went wrong.

### Peers

The app's session ids, which a clear does not change; `SendMessage` takes them. Read in
the app on 2026-12-26 at 15:02 UTC:

- tools-planner: local_067af4c2-4976-499b-9490-ff0135bdfd03 (this manager's planner)
- tools-builder-manager: local_16fb63ef-dbeb-445a-8e53-894900befbd4 (the general manager;
  it alone writes the queue file)
- dff-planner: local_2b9a633e-4b20-432e-9ad2-7c13190f1f54
- dff-docs-manager (until 2026-12-26 dff-builder-manager): local_fd87506e-7690-4e1f-ae83-0d6c84f5b025
- dff-etl-manager: local_8fe6efef-9e47-4026-9cf5-86c94975fbf0
- dff-app-manager: local_ea34bdb7-4f5c-4dca-bdd1-8291d74466dc
- personal-assistant: local_28031f8d-7a44-45fd-be03-942abadaed2a
- tools-docs-manager: local_44738773-607b-4ac2-8ec2-96d91af60650
- this session: local_cebbdac0-e37f-4974-91ef-046c7178ad30

### Reads and checks due

- Of PR #541, live, in a process on mod 0.23.2: how the app draws a link of the form
  `[text](address)`, now its text with the address behind it, and whether it can be pressed.
- Of PR #531, live, in a process on mod 0.23.0: the pane heads the three queues `dff`, `tools`
  and `dugout`.
- Of PR #519, live, in a process on mod 0.22.0: Ben's first press of `Accept
  recommended` on a closed Decision row.
- Of PR #510, live, in a process on mod 0.21.3: a comment with a Mark done on one entry
  reaches the raising session once (pull/510 issuecomment-8098986901). R1 to R3 of the last
  review stay on that PR (issuecomment-8098953636): the next ticket on these lines may
  correct the two README sentences.
- Of PR #470, live, in a process on mod 0.18.0 or later (issues/455 issuecomment-8070160653):
  a card shows its session's full name; how the filter and the cards look.
- #411, live, in a chat on mod 0.17.0 or later (pull/458 issuecomment-8069465879): one
  final question's answer is staged, its chip like `d1 k3f`; then two presses on one
  entry, the second before the first final question shows.
- Of PR #499, live, in a process on mod 0.21.1: the pane opens and its Sessions cards are
  drawn as before (pull/499 issuecomment-8096494797).
- At the next check-in with Ben: the first state PR of this branch. None was ever opened.
- 2027-01-04: the second trial of #300 ends.
- 2027-01-04: the count on #405. Only if it asks for it is the mod's half of #262 (closed) built.

### Decided since the last merged state PR

The older lines are on their tickets; the last full list is at `8272b38` of this branch.

- 2026-12-27, the planner: #555's live check runs without opening the app again; #563's waits for
  the planner's next start (issues/407 issuecomment-8126960360).
- 2026-12-27, Ben in this chat: "Correct them", the document errors, now #577 (issues/407
  issuecomment-8126704567).
- 2026-12-27, Ben by button in the planner's chat: the lane ends "After live checks" (issues/407
  issuecomment-8126410291).
- 2026-12-27, Ben by button here: PR #568 merged at `59f97dc` as `50e374d` (pull/568
  issuecomment-8125929056).
- 2026-12-27, the planner: the id in a planner's note is checked for its form only, and that is
  accepted (issues/563 issuecomment-8125431394).
- 2026-12-27, Ben by button here: the go for #563, "Start now" (issues/563
  issuecomment-8125072226).
- 2026-12-27, Ben by button here: PR #559 merged at `5503b6c` as `9c624c4` (pull/559, the merge
  comment).
- 2026-12-27, Ben by button here: PR #558 merged at `60ec7a5` as `a8bd7f5` (pull/558
  issuecomment-8124127503).
- 2026-12-27, Ben in this chat: "Draft it", the ticket for the lost answers (#555).
- 2026-12-27, Ben by button here: the go for #226, "Start now" (issues/226
  issuecomment-8123224470).
- 2026-12-27, the planner: #192 closed as this manager advised, its one sentence is step 3 of
  #358.
- 2026-12-27, Ben by button here: PR #541 merged at `9dcc6a1` as `076135b` (pull/541
  issuecomment-8122871523).
- 2026-12-27, the planner: way (a) on #347's parked test (issues/347 issuecomment-8121712917).
- 2026-12-27, Ben in the planner's chat: everybody chips in on preparing, building stays by lane
  (issues/401 issuecomment-8122576289).
- 2026-12-27, Ben by button here: PR #534 merged at `6314ce8` as `53ab6c7` (pull/534, the merge
  comment).
- 2026-12-27, Ben by button here: PR #531 merged at `585e6e3` as `e20a34e` (pull/531, the merge
  comment).
- 2026-12-27, Ben by button here: a new builder does #185's security review, with the plain form
  of the read (issues/185 issuecomment-8120563337).
- 2026-12-26, Ben by button here: the manager runs the plugin test for #185's builder and
  passes on the failing lines (issues/185 issuecomment-8100252155).
- 2026-12-26, Ben by button here: PR #519 merged at `712bd5a` as `9bc0745` (pull/519
  issuecomment-8099756795).
- 2026-12-26, Ben by button here: PR #510 merged at `8bac927` as `7ded68c` (pull/510
  issuecomment-8098986901), after the rare case was fixed first (issuecomment-8098378355).
- 2026-12-26, Ben by button here: a builder's refused `git push origin <branch>` goes in the
  allowed form, with `-u` (issues/234 issuecomment-8098759257).
- 2026-12-26, the planner: a card stays in In Review when its PR goes back to a fresh
  builder; the text goes in PR #513 (issues/234 issuecomment-8098405929).
- 2026-12-26, Ben by button here: the go for #234 (issues/234 issuecomment-8097520922).
- 2026-12-26, the planner: F2 and F3 of PR #504's review go along with #234, F1 stays out
  (issues/234 issuecomment-8097490400).
- 2026-12-26, the planner: #494 closed into #234, one brief (issues/234 issuecomment-8096796708).
- 2026-12-26, Ben by button here: PR #504 merged at `3f010d7` as `d90557b` (pull/504
  issuecomment-8097342748).
- 2026-12-26, Ben by button here: the go for #438 (issues/438 issuecomment-8096655187).
- 2026-12-26, the planner: #438, #334 and #448 cut to one brief of three changes (issues/438
  issuecomment-8096581687).
- 2026-12-26, Ben by button here: PR #499 merged at `9e84f0f` as `c9b1e01` (pull/499
  issuecomment-8096494797).
- 2026-12-26, Ben by button here: the go for #474 at medium (issues/474, the second dispatch
  line); the planner's ruling is issues/474 issuecomment-8095905559.
- 2026-12-26, this manager, on the planner's order: #202 and #147 no longer happen and are
  closed, each with its finding.
- 2026-12-26, the planner: no retry in the queue command. A session that meets a refused
  rename puts one line on #494; the second one builds it (issues/343
  issuecomment-8095607580).
- 2026-12-26, Ben by button here: PR #491 merged at `1f537f9` as `c1f8316` (pull/491
  issuecomment-8095556959).
- 2026-12-26, Ben by button in the planner's chat: #474 is built (issues/474
  issuecomment-8095444943).
- 2026-12-26, Ben by button in the planner's chat: #343 covers submitted answers only
  (issues/343 issuecomment-8094623597).
- 2026-12-26, Ben by button here: PR #483 merged at `0579224` as `129c7e4` (pull/483
  issuecomment-8094184256); the recorder's `events/` folder in the live clone deleted
  (issues/443, last comment).
- 2026-12-26, Ben by button here: PR #479 merged at `b064133` as `ee86f8a` (pull/479
  issuecomment-8093293566).
- 2026-12-26, Ben by button here: PR #470 merged at `67a8f4e` as `76aaf59` (pull/470
  issuecomment-8092923754).
- 2026-12-26, Ben in the planner's chat: the queue is read every 15 seconds, #473, right
  after PR #470 (#407's body).

## Reference

- How to dispatch, re-prove and close out, as proven, and the lessons:
  the Reference part of `MANAGER.md` on
  `state/tools-central-builder-manager`. Read it when a step needs it.
- The write guard lets this session write its state worktree only after
  `EnterWorktree` with that worktree's path. A worktree made by
  `git worktree add` alone is refused. While inside it, git in the main
  checkout or another worktree is refused: `ExitWorktree` with keep first.
- `ExitWorktree` goes back to the folder the session was in before, a builder's too. Be
  in the main checkout before `EnterWorktree`.
- A command that must run inside a builder's worktree goes in a subshell,
  `( cd <worktree> && ... )`. A plain `cd` moves the whole session there.
- A background command holds the folder it was started in. One started while this session stood in
  a builder's worktree made `closeout.py` say `in use` (2026-12-27). Start them from elsewhere.
- The lane's files: `plugins/owner-queue/` and its tests. Every other
  file is the general manager's.
- A fresh builder on an open PR's branch: stop the old session by its short
  id, then dispatch with the same `-Name`. The script keeps the worktree and
  the branch as they are, and the new session takes over the stale lock
  (proven on PR #415, and on #455 with `-NoSetup`, 2026-12-25).
- The mod's version stands in five places: `plugin.json`, `VERSION` in `register.tsx`, the
  README's change note, and the patterns in `answer.test.ts` and `queues.test.ts`. A brief
  names all five:
  #443's first builder missed the third, and that test fails with no line given.
- A Windows shard of `main`'s run far past its usual 3 to 4 minutes shows nothing in the open
  run: slow and stuck look the same. Its log can be read once the job has ended (pull/501
  issuecomment-8097268134). A cancel and a re-run are Ben's, with the run's link in the chat
  text and not only above a pop-up, where he can't see it.
- `pre-commit` is not on the shell's path: run
  `<main checkout>/.venv/Scripts/python.exe -m pre_commit run --from-ref <merge base> --to-ref
  <head>` in a subshell in the builder's worktree. A branch cut before PR #566 has the old pin,
  which reads no range: add `-c <main checkout>/.pre-commit-config.yaml` (PR #568).
- A clean export for the plugin test: `git archive` of the head's
  `plugins/owner-queue` into the scratchpad, then `claude plugin test` on
  that folder. For the check that new tests fail on older code, put the old
  `register.tsx` into a second export (PR #415).
- `closeout.py`, `dispatch.ps1` (with `-Project <main checkout>`) and `reproof.py` run from
  the state worktree as they are. A whole plugin test run takes about 25 to 40 seconds; to
  look into one test file, delete the other test files in a scratch export (about 10).
- A message to a busy session is read only at its next step. PRs #446 and #440
  merged six seconds apart that way (pull/440 issuecomment-8043366299): when the
  general manager has a Green PR of its own in line, settle the order first.
  It happened again with PRs #504 and #505 (pull/504 issuecomment-8097423712): wait for the
  other manager's line, also when the heads can be read without it.
- At the start, the general manager's state file and the app's session list are
  not needed: the peers' ids stand above. Of the issues, `gh issue list --label
  lane:owner-queue` lists this lane's.
- Which mod a session runs: compare its process's `startedAt` in
  `claude agents --json` with the live clone's pull in `git reflog`. A process keeps
  the mod it loaded. Whether a clear or a reset starts a new process differs: one of
  2026-12-24 seemed to keep it (issues/439 issuecomment-8044081643), two of 2026-12-26
  did not (issues/443 issuecomment-8093316060). Look each time.
- A count over transcripts prints counts only. A listing of the mod's `sessions`
  folder is one row per session, and it is long.
- The git guard reads a whole command line. A push goes alone, as `git push origin HEAD:<state
  branch>`; chained with a read that names `main` it is refused. A comment whose text quotes a
  push command is refused too when it is written in a heredoc: write the file with the Write
  tool and leave the command out (both seen on 2026-12-26).
- A failing plugin test, read whole: `git archive` of the branch's `plugins/owner-queue` into
  the scratchpad, `claude plugin test` on it into a file, then `grep -v '^(pass)'`. For the
  before-proof, put the old `register.tsx` and `parse.ts` beside the new test file; where the
  test imports a new function, the old file needs a stand-in, or the file does not load
  (issues/185 issuecomment-8100252155).
- Start the code reviewer from the main checkout (`ExitWorktree` first): while this session
  stands in its state worktree, the reviewer's `git -C <builder's worktree>` reads are refused
  (pull/519 issuecomment-8099490989).
- A builder's pytest `--basetemp` never goes under its worktree: the drift tests
  leave a broken link there, and `closeout.py` then refuses
  (seen on `t351-claim`; its record was not looked up on 2026-12-25).
- Builders stay refused `git commit --amend`, by Ben's button of 2026-12-23
  (pull/372 issuecomment-7998094976).
