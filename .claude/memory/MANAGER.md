# MANAGER: state-back of the builder manager session

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in `PROJECT-RULES.md`
(the table of checks and "Merging on Green" since #292); this file is
state.

## Current

### Saved

2026-11-29 about 19:05 UTC, by Tools-builder-manager, session
`302e1e76-aab9-411e-8e7a-eefa885dab0d`, at a boundary prep on Ben's
word: **a clear** (the session id changes; the new session sends nothing
to re-key but the #384 queue entry's `Session:` line, which it re-keys
to its own id). Compacts since the last clear: 0 after this clear.
**Session-dispatch is not armed after the clear** until Ben invokes it
again. Nothing runs in the background.
**#352 merged** at `f21d444` on Ben's button (about 19:15 UTC); t349-session
closed out (closeout.py removed worktree and branch; no session row).
`origin/main` is at `f21d444`; **both checkouts pulled to `f21d444`**,
notice first (owner-queue and parking text) and heads sent to
dff-central-builder-manager and both planners; the planner lifts #353
and #380 and writes #359's text.
**Open with Ben:** the #381 merge word (asked by button, not answered
before the clear: ask again); the #384 takedown, a Decision in the
queue; **#372 is CONFLICTING** after #352: its builder (t111-askplanner, stopped)
is resumed after the clear to merge main in and bump the version line
(pull/372 comment of 19:15 UTC); then CI, hygiene, reproof, Ben's word.
#377 stays CLEAN (no version line): its reproof can go first.
**#384 Decision** (Options line fixed 19:25 UTC): after Ben's answer, act
on it, then note in draft advisory GHSA-rmcm-hp7c-7x2x (read fresh, write
back whole) that #295's inputs were public from the push (about 18:52 UTC)
to that answer; closing does not unpublish (GitHub keeps a closed PR's diff).
**Lifted by the planner after #352:** #353 (low), #374 (low), #380 (medium,
brief issues/380 issuecomment-7260678626, Ben's go). #353 and #380 both
touch session-rules: the second to merge takes main in.
**Peers:** the Tools planner was cleared about 19:00 UTC and sends its new
id; its state is draft PR #383 (not for merge or re-proof).

**The trial line is live** (#309): to 2026-12-12, low and haiku tickets
dispatch without a go. Read labels and body first: `held`, a `Held:`
line or `Profile: oneshot` keeps Ben's word.

**#360 decided** (planner, 17:00 UTC; Ben's answer issues/360
issuecomment-7258810101): t365's lock outlasted 5 and 10 min, so the
build goes ahead (closeout.py releases a stale lock; the planner writes
the medium brief on #360). Until it merges: close out as before, hand
`git worktree unlock` once the pid is checked gone; no 5 or 10 min
waits and no count lines on #360.

**Advisories** (Ben's button, issues/379): draft GHSA-27j5-qx96-v8w3 is
full; new details of an open gap go in GHSA-rmcm-hp7c-7x2x, read fresh
and written back whole, with the public pointer as before.

### Next

1. **#362 merged** on Ben's button at `770bcb6` after reproof GREEN
   (pull/362 issuecomment-7259720911); planner told (lifts #346).
   t342-parse closed out (no row, no lock).
2. **MERGED at `f21d444` on Ben's button; closed out.** PR #352 (#349, `t349-session`, session 76d6172a-9ea6-48c7-b329-52302bbeabdc)
   at `3e11979`: review clean at low (F1 advisory, now #374,
   pull/352 issuecomment-7258853940); VERSION ruled not blocking
   (pull/352 issuecomment-7258779062). **reproof.py GREEN** at `3e11979`
   (1493 passed, plugin 117; pull/352 issuecomment-7260910046). Dynasty
   planner: nothing blocks (pull/352 issuecomment-7260919003). Ben's word by button. At merge the planner
   lifts #353 and writes #359's text.
3. **PR #372** (#111, `t111-askplanner`, session 28e59738-4fe0-4885-9261-edc145d0a477)
   (head now `06b7bc9`): builder green (issues/111 issuecomment-7259084282).
   Hygiene passed (docs/adr in scope). Review at high: F1, F2 blocking, with the builder. It
   shares parking.md, the queue template and plugin.json with #352: the
   second to merge takes main in. Then reproof.py, the dynasty planner's
   read, Ben's word. At merge the planner tells the dynasty side and
   lifts #334.
4. **PR #372** at `3516fd211c0cd8729b964914ca6758f2c3a86239`: builder fixed F7 (and F8)
   (pull/372 issuecomment-7259345148). Manager: CI green, CLEAN, hygiene passed at
   that head. Re-check at high **clean** (pull/372 issuecomment-7259471059; F9
   advisory, untested press cases). Builder told to hold the head. Next:
   after the builder merges main in (CONFLICTING since #352): reproof.py (after #377's), the dynasty
   planner's read, Ben's word.
5. **Board 4 set up** and read back (issues/357 issuecomment-7259904414).
   Ben's group-by done (ticked). The
   Dugout Standard half of #323: Ben added it by hand, read back (80 items)
   and recorded at issues/323 issuecomment-7260351635; entry removed.
6. **Hook line:** #295 `t295-reader` (session 0297c772-e9a2-43ab-8fdb-9dbfc957934e)
   stopped before it pushed. On Ben's word (publish all work before a
   clear) the manager pushed its one commit, re-authored to noreply
   (`f53509f` became `234edd2`), as **draft PR #384** (issues/295
   issuecomment-7260857602). Next: resume or re-dispatch the builder for its
   tests, security review and state-back; then re-proof at high with the extra inputs
   (see issues/295 issuecomment-7257949311). **#289 timing table** owed
   by the manager once at most two builders are testing, before #368:
   twenty runs each, median and worst ms, hook on (a) no git, (b) one
   git segment, (c) three segments, (d) bash start and exit, (e) bash
   plus one empty awk; JSON on stdin from a file; post on #289.
7. **#368** (reproof limit, medium, venv light): Ben's go; dispatch once
   at most two builders are testing, after the #289 table.
8. **#363** stays open for the count: the brief line of
   issuecomment-7258333936 goes into the next ten briefs whose builder
   runs the review (7 of 10 used; t360 5th, t346 6th, t378 7th). Check the Stop hook runs at the first
   builder after Ben's settings line.
9. **One-writer line on the mod's file:** #372 now, then #334, #351's
   build (high; Ben's go), #262's mod half, #350, #185, #343, #344, #347.
   A PR that changes `tools/reproof.py` keeps Ben's word.
10. **#375 merged** on Ben's button at `0f12748` (#360 closed);
    t360-stalelock closed out by hand unlock. Its script is live once the
    pulls run. **PR #377** (#346, `t346-plainmsg`, low trial) at
    `7cd07671d8eac0548d436208b7b99ce4e40a2c3f`: CI green, CLEAN, review
    clean at low (F1 advisory; pull/377 issuecomment-7260092257). Next:
    **reproof.py first after the clear**, then Ben's word (plugin).
11. **#378** (`t378-branchsweep`, medium, Ben's go by button about 18:45
    UTC): building on the planner's brief (issues/378 issuecomment-7260117250),
    base `0f12748`; the one writer on closeout.py. **PR #381** at `5dbd6a8`: CI green,
    CLEAN, security agent 0 findings; review at high **no blocking** (pull/381
    issuecomment-7260809604; F1 ruled not blocking, Ben's decision on #378;
    F1 text and F6 sent to the planner). Builder holds the head. **Ready for
    Ben's merge button.** Four items for the planner in the PR
    body. Merge and first apply run of the sweep keep Ben's word.
    Three leftover branches deleted by Ben (issues/378 issuecomment-7260638733).
12. **#240 live check**, **#366** (planner's text PR, no dispatch),
    **#373** (low, from #369's advisories; keeps Ben's word), **#374**
    (low, held behind #352).

### Waiting

- On Ben, in the queue: the planner's Action to add Dugout Standard
  issue 49 (#323's other half) to board 4 by hand (checked not on the
  board at 79 items; Session: planner d2041ce9...). Otherwise nothing. The group-by Action was ticked and
  removed (issues/357 issuecomment-7259949089). The stop check is on
  (issues/363 issuecomment-7259910062): **t346-plainmsg is the first
  builder since: the hook ran there** (issues/363 issuecomment-7260075935).
- On the planner: the reviewer-limits text fix in its text PR
  (issues/363 issuecomment-7259067509); until it merges, a ticket read
  by a reviewer is recorded as a stray and holds no merge.
- Background tasks: `tools/reproof.py 352 3e1197939d1440d6f16c1278b40b720fd3f39dee`
  (PowerShell, background, from the live clone, started about 17:52 UTC);
  the #375 builder's answer to F1 (waits for its message). After
  the compact, read this block first.
- Left for Ben, unchanged: `t112-closeout-pulls`, branch
  `t161-reset-prompt-pointer`, `~/.claude` on
  `settings/shared-rule-trial` until dotclaude#12 merges.

### In flight

| Builder | Ticket | Tier | Session | PR | Stage |
|---|---|---|---|---|---|
| `t295-reader` | #295 | high (Ben's button) | `0297c772-e9a2-43ab-8fdb-9dbfc957934e` | none yet | building |
| `t111-askplanner` | #111 | high (Ben's go) | `28e59738-4fe0-4885-9261-edc145d0a477` | #372 at `3516fd2` | review clean; reproof after #362, #352 |
| `t346-plainmsg` | #346 | low (trial) | `b1d68437-76b9-40eb-b08d-f55b43918362` | #377 at `7cd0767` | review clean; reproof after #352 |
| `t378-branchsweep` | #378 | medium (Ben's go) | `f596b9b2-7ac5-4e7d-83fb-9738b3210250` | none yet | building |
| `t349-session` | #349 | low (trial) | `76d6172a-9ea6-48c7-b329-52302bbeabdc` | #352 at `3e11979` | reproof running |

Trial dispatches: #307, #312, #319, #325, #329, #331, #337, #324 (PR
#348), #340 (PR #361), #342, #349 (PR #352), #364 (PR #367), #346. None
outgrew its tier or was reverted.

Merged this session: #369 (Ben's word, `d49e138`), #370 (Green,
`e08795f`), #362 (Ben's word, `770bcb6`), #375 (Ben's word, `0f12748`). Closed out: t363-stopcheck,
t365-boardactions, t342-parse, t360-stalelock.

### Peers

Tools-central-planner (queue id d2041ce9-507c-4a06-acc0-d6f094ef821f
after its clear), dff-central-planner,
dff-central-builder-manager, personal-assistant,
dugout-standard-planner, dugout-standard-builder-manager. Find a peer by its title in the app's session list at the send; this
file holds peer names only (Ben's button, issues/356 issuecomment-7259643554).

### Reads and checks due

- Main's last finished run before each merge; CI on main's new commit
  after each merge.
- `tools/reproof.py <pr> <full head sha>` holds the machine lock, only
  for PRs touching `plugins/owner-queue/`. Its pytest now runs near the
  5400 s limit (green runs took 77 to 83 minutes; with five or more
  builders it timed out at 48 to 70%). A timeout with no failure goes to
  Ben by button: only he narrows the proof (for #348 only he let CI's
  pytest stand in).
- Hygiene: system Python `-m pre_commit run check-in-hygiene --from-ref
  origin/main --to-ref HEAD` in a temporary detached worktree of the
  head, made and removed in one Bash call. pre-commit is not in the
  repo's venv. For #361 and #367 hygiene was recorded as nothing in
  scope (paths only under tools/ and tests/); run it properly for any
  PR that touches `.claude/memory/`, `CLAUDE.md` or `docs/adr/`.
- Code review: `pr-code-reviewer` with the packet of
  session-rules references/code-review.md (effort by tier).
- Merge words are asked by button in this chat, not as queue Decisions.
- Closeout: `claude stop <short id>`, pid dead, `git worktree unlock`
  (the lock stays after a stop: #360), closeout.py
  `C:/source/Github/skills-plugins-hooks-agents <name>` dry run then
  `--apply`, `claude rm <short id>`; then the pulls, with a notice
  first when a gate or the owner-queue mod moves.
- Dispatch from the PowerShell tool with no `2>&1`. `venv: no` means
  `-NoSetup`.
- **Before a dispatch, check each command the brief names against
  `.claude/builders.settings.json`** (#289's timing brief named
  commands builders are refused). Builders may not run
  `claude agents`, `claude --version`, a scratch Python script, `gh api`
  or a hook script.
- Never `cd` into a worktree (slipped twice on 2026-11-29); use `git -C`
  and absolute paths.
- Long state text goes through the Write tool, not a shell heredoc.
- What waits on Ben goes in the queue, or a button here for a choice;
  queue edits by Edit or Write only.

### Decided since the last merged state PR

- 2026-11-29 (session 302e1e76): Ben's pane answer, #365: tools/board.py stays refused to builders; live board tests stay with the manager (issues/365 issuecomment-7258856763). #369 merged on Ben's word by button. #370 merged on Green after the live run (grouped REST view and private-repo add both need more than project scope: issues/365 issuecomment-7259090732). Planner: #352's VERSION does not block; #360 count rule; reviewer ticket reads are strays until its text PR.
- 2026-11-29 (this session, after the compact): #295 design approved
  with Option 1 plus verb hiding; advisory rows relayed privately; tests
  may hold inputs. #359 ruled: the web-fetch subagent is a builder route
  when settings allow the hosts, robots.txt first, exact and final URL
  named (planner writes the text). #360: Ben first chose text only,
  then in the planner's chat measure-then-decide. #363: both, in order
  (the brief line plus the stop check). #340's queue answer: builders
  stay refused `git config user.email`. #348: CI's pytest stood in for
  reproof's pytest (that PR only); merged. #361, #367 merged on Green.
  Gos: #295, #289 step 1, #359 step 1, #363 stop check, #365, #368
  (when builders thin out); #289 timings by the manager here.
- **#360 measure (t364-errline):** stopped 16:09:21 UTC; process gone at
  once; lock present at 0 s and at 16:10:37 (about 1 min);
  **no lock at 16:14:37** (about 5 min): it cleared on its own between 1 and 5 minutes, posted on #360. Closed out with no unlock.

## Reference

### Dispatch, as proven

- From the main checkout at its new path, with the dispatch script in
  the live clone's plugin folder: dry run, then `-Apply`, from
  PowerShell. Both #231 (medium) and #237 (low) started cleanly; setup
  makes the worktree's `.venv`.
- A brief must hold no file under `.claude/` (a builder's mode refuses
  the write) and no `pre-commit` proof line (no builder allow rule; the
  manager runs it). Told to the planner on #237.
- A brief's `Ticket: this issue` line is given as the ticket number in
  the prompt file.

### Lessons

- Never pipe the dispatch script with `2>&1` in PowerShell 5.1: git's
  progress line on stderr becomes an error, and the script stops after
  the worktree add. Check the half-made worktree, remove it if clean,
  and run again without the redirect.
- A builder's brief that merges another branch is refused: builders may
  merge only `origin/main`. Until #268 lands, a stacked builder waits for
  its base to merge.

- A re-proof that looks hung: check pytest's children
  (`Win32_Process` with `ParentProcessId=<pytest pid>`). New `bash.exe`
  children with fresh creation times mean the git-guardrails tests are
  still running; pytest's own CPU stays near zero while they do.

- The git-guardrails hook blocks a chained command that holds a push:
  one git command per call, and push with
  `git -C <worktree> push origin <branch>`.
- In Git Bash, `git show <branch>:<path>` needs `MSYS_NO_PATHCONV=1`,
  or the argument is rewritten into a Windows path.
- A reviewer runs read-only, so it may run during another manager's
  test line; only the full suite waits for the line.
- Run `dispatch.ps1` with no `2>&1`: in PowerShell 5.1 git's stderr
  line becomes an error and stops the script after the worktree step.
- In PowerShell 5.1, `claude agents --json | ConvertFrom-Json` gives one
  array object: unwrap with `ForEach-Object { $_ }` before filtering.
- A builder's idle notice can fire at a turn break while its test run
  goes on. To be woken at the run's end, run `Wait-Process` on the
  pytest process ids as a background command.
- A builder in dontAsk mode cannot use AskUserQuestion, Monitor or a
  memory probe; after a harness kill its Bash may be refused too. The
  manager reads its transcript and posts for it.
- Before a long full run, log memory (physical free, commit charge):
  Claude Code kills background runs when the machine is low.
- A builder that is no longer listed is followed up with
  `resume_plain.ps1`; it wakes with its saved options (settings, mode).
  A quiet transcript is not a stopped builder (it may sit in
  `gh pr checks --watch`): watch `claude agents` state instead.
- The re-proof runs the live clone's `reproof.py`, never a PR's copy:
  a change to the tool takes effect only after it merges and is pulled.
- Before `git worktree remove` on Windows, scan the worktree for
  reparse points: git follows a junction and deletes what it points
  to (#250 Part 1).
- A squash merge leaves `git cherry` listing the branch's commits as
  missing. Compare trees (`git diff origin/main <branch>`) and list the
  branch for Ben; the cherry rule is not met by a tree match alone.
- After a squash merge of a state PR, the state branch takes a merge
  of `origin/main`; the state file conflicts (add/add) and the
  branch's copy is kept.
- Peers: Tools-central-planner, dff-central-planner,
  dff-central-builder-manager. Find them with ListAgents by name; ids
  change at a relaunch.
- `resume_plain.ps1` on a builder that is still running in the
  background (idle) starts a copy session without the builders'
  settings, which is refused every tool. `claude stop <short id>` an
  idle builder first. Never `claude rm` a copy: rm removes the worktree.
- `claude rm <id>` removes a stopped builder's clean worktree and its
  branch when nothing is unpushed; a worktree locked by a session is
  removed that way, not by `git worktree remove`.
- The git-guardrails hook reads a `gh ... --body` text too: a comment
  that quotes a force branch delete is blocked. Post with `--body-file`.
- A full run took 26 minutes on 2026-11-24 (609 tests), not 59.
- A finding about deny rules goes to the planner; the rules live in
  Ben's settings files, which no session writes.
- Never `cd` (Bash) or `Set-Location` (PowerShell) into a builder
  worktree: the harness moves the session's working directory there.
  Use `git -C`, or run a script by its full path.
- Never add `2>&1` to a `dispatch.ps1` or other script call in Windows
  PowerShell 5.1: git writes progress to stderr, and the redirect turns
  it into an error that stops the script (2026-11-25, #251).
- A `.pth` or other file Python reads is written with `-Encoding ascii`
  in PowerShell 5.1; `utf8` adds a byte-order mark (#251).
