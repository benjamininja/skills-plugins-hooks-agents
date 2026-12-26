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

2026-12-26, 18:36 UTC, by session 2b5c1d3c-7884-46b5-a63f-2a099aee88a1, named
**tools-owner-queue-manager**. **Prepared** for the morning's reset, past the 300K alarm, at
Ben's soft end of day (issues/427 issuecomment-8100272320): no new builder, work in hand
finishes. No background command and no subagent runs. The builder has saved and is idle ("In flight").
Compacts since the last clear: 0. The session stands in its state worktree.
**`session-dispatch`:** Ben typed it in this session on 2026-12-26.
**Role in the mod:** held, by the start line Ben pasted.
**Accuracy pass:** made at this save, with `state_refs.py` and one read of each open item. Not
checked: whether the live checks under "Reads and checks due" have been seen since.

`main` stands at `49691ad` (PR #521, the general manager's); its tests still ran. The pull of
both checkouts to it is the general manager's. It changes `session-rules` (`builder.md`,
`ticket.md`) and `PROJECT-RULES.md`: read them new in the morning.
Sizes: the Current block has 159 lines, 9653 bytes (budget 300 / 18,000); the read list about
36509 bytes.

### Next

The order is the planner's of 2026-12-26 (#407's body). #234 and #350 are done and closed out.

1. **#185** (low: names only, no entry ids) is built and saved at `585e6e3`; the security review
   and the PR are left. It waits for Ben's answer in the queue ("Waiting"). Then a fresh
   builder on the same branch, on the same go: the review as Ben answers, the plugin test once
   more, the PR. After its green report: the re-proof, the code review, Ben's merge word.
2. **After #185's merge:** a line to the general manager for the pull, `main`'s tests, the
   closeout, and an Action for Ben, sent to the general manager, with the whole new `queues`
   setting to paste. Ben chooses the names; #185's body has the form.
3. **#527** (`tier:unset`), if the planner places it before #344: builders can't read a failing
   plugin test. It is mostly in `tools/`, so the general manager's lane may get it.
4. **#344,** then **#347:** both in Backlog; the planner updates each body at its turn. What
   still holds in the code: issues/350 issuecomment-8099122835. Ask when #185 has merged.
5. **#226** last. **#262** is closed: its half in the mod is built only if the count on #405
   (2027-01-04) asks for it.

### Waiting

- On Ben: the Decision `#185: how the security review of the project names reads the change`,
  sent to the general manager for the queue on 2026-12-26, with this session's id
  (issues/185 issuecomment-8100364452). Look first whether it stands in the file, and whether
  the clear moved its `Session:` line.
- On the general manager: its line that both checkouts are pulled to `49691ad`. No merge here
  before `main` is green on its newest commit.
- On the planner, holding nothing: a tier and a place for #527 (this manager's advice: before
  #344).

### In flight

- **`t185-queue-names`**, #185, tier low, no profile, the second builder on that branch, from
  `7a2427e`: session 4604775b-9beb-4cc7-9150-cec9a403a782 (short id 4604775b), branch
  `worktree-t185-queue-names`. The first (3c67a1cc) is stopped: `claude rm` for both at the
  closeout. **Head `585e6e3`:** 389 of 389 by the builder's own run; the manager's run was at
  `4b6702c`. Parked on a refused call of its review agent. **Ben let this
  manager run the plugin test and send the failing lines, for #185 only:** a clean export of
  the pushed branch, then the output without its `(pass)` lines.

**Second trial of #300** (to 2027-01-04): this manager dispatched four tickets without Ben's
word, #374 (PR #413), #473 (PR #479), #350 (PR #519) and #185. Nothing went wrong with the
first three; #185 is in flight.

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

### Decided since the last merged state PR

The older lines are on their tickets; the last full list is at `7b3933f` of this branch.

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
- 2026-12-25, Ben by button here: PR #458 merged at `c8993a0` as `cb69a32` (pull/458
  issuecomment-8069484404).
- 2026-12-25, the planner: #229, #455 and the card names are one brief (issues/455
  issuecomment-8067690809, issuecomment-8067884588).
- 2026-12-25, Ben by button in the planner's chat: #443's role fix goes in the pane PR
  (issues/443 issuecomment-8068908711).
- 2026-12-25, Ben by button in the planner's chat: a sent start line gives a role only when
  the role is free (issues/443 issuecomment-8067226317).
- 2026-12-25, Ben by button here: #229 and #455 right after #411 (issues/407
  issuecomment-8067181641), and #411 before #443's live run (issuecomment-8066855403).
- 2026-12-24, Ben by button here: PR #450 merged at `0fdfa10` as `28391c8` (pull/450
  issuecomment-8046563944).
- 2026-12-24, Ben in the pane: no new rule on `git restore`; a brief asks for the new
  tests first, seen to fail (issues/443 issuecomment-8045874709).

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
  `<main checkout>/.venv/Scripts/python.exe -m pre_commit run --from-ref
  origin/main --to-ref HEAD` in a subshell in the builder's worktree, or, from the state
  worktree after a fetch, with `--to-ref origin/<the builder's branch>`.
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
