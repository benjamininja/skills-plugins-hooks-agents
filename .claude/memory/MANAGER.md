# MANAGER: state-back of the builder manager session

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in `PROJECT-RULES.md`
(the table of checks and "Merging on Green" since #292); this file is
state.

## Current

### Saved

2026-11-29, by Tools-builder-manager, session
`27099e78-7447-4c65-9f33-826fa09bed48`, at a boundary prep on Ben's
word. **This boundary is a clear** (session-rules and a hook moved this
session: #341, #211). Compacts since the last clear: 2 (Ben typed a compact at 14:3x UTC); the clear resets
it to 0. `origin/main` is at `8b73d98` (#367), main's CI green at
`89076d2` (read 14:35 UTC); both checkouts at `89076d2`.
After a clear the new session has no session-dispatch until Ben
invokes it again: dispatch, merges and closeout wait for that.

**The trial line is live** (#309): to 2026-12-12, low and haiku tickets
dispatch without a go. Read labels and body first: `held`, a `Held:`
line or `Profile: oneshot` keeps Ben's word. Medium and high, gate text
and merge words keep Ben's word.

### Next

1. **#111** dispatched as `t111-askplanner` (high, session 28e59738,
   base `7bbe295`) right after #348 merged (`7bbe295`, Ben's word; for
   #348 only, CI's pytest stood in for reproof's pytest, Ben's button).
   Re-prove on its message: CI, hygiene, review at high, reproof.py
   (see #368), the dynasty planner reads the head, Ben's merge word. At
   merge, the planner tells the dynasty side about the button; the
   planner lifts #334.
2. **#362** (#342, `t342-parse`, plugin, Ben's word): review at low, no
   blocking. Resumed 16:00 UTC to merge in main (#348 touched parse.ts).
   Then reproof.py, then Ben's word. When it merges, the planner lifts
   #346.
3. **PR #352** (#349, `t349-session`): resumed about 16:05 UTC to merge
   in main and bump both plugin versions. Then re-proof (CI, hygiene,
   review at low, reproof.py), the dynasty planner's read, Ben's word.
   When it merges, the planner lifts #353 and writes #359's text.
4. **Hook line** (issues/295 issuecomment-7257522316): #295
   `t295-reader` building (design approved, Option 1, plus verb hiding;
   issuecomment-7257949311; inputs relayed privately; tests may hold
   inputs, prose never). Its PR keeps Ben's word: run the hook tests and
   retry the verb-hiding inputs at re-proof. **#289 step 1**
   `t289-timing` (high, read-only) running. Then #289 step 2, #200
   (held), #213, #215.
5. **#363**: the line from issuecomment-7258333936 goes word for word in
   the next ten briefs whose builder runs the review. Used so far: #364,
   #111, #363, #365 (4 of 10). Count stops at the review and thin
   reports for those ten. The stop check build is `t363-stopcheck`
   (medium, Ben's go; the PR keeps Ben's word).
6. **#365** `t365-boardactions` (medium, Ben's go) running; merges on
   Green.
7. **#368** (the reproof limit, find-out): Ben's go, dispatch once at
   most two builders are testing. It is built before #167.
8. **#360**: the measure is running on t364's closeout (stopped
   16:09:21 UTC, locked at t0). Post the 1 min and 5 min reads on #360,
   then unlock, closeout and claude rm 199b669a. No #360 dispatch until
   the measure is in.
9. **One-writer line on the mod's file:** #111 now, then #334, #351's
   build (high; ask Ben's go by button in its turn), #262's mod half,
   then #350, #185, #343, #344, #347. **Ruling in force:** a PR that
   changes `tools/reproof.py` keeps Ben's merge word.
10. **#240 live check** at the manager's next fresh session.

Merged today since the last prep: #361 (`82c753b`), #348 (`7bbe295`),
#367 (`8b73d98`). Ben's queue answer on #340: `git config user.email`
stays refused. #359 ruled (subagent route allowed, two conditions).

### Waiting

- On Ben, in the queue: nothing; the queue is empty (the ticked #258
  entry removed at this state-back, on the planner's word).
  Done: #182's old branch, deleted by Ben (local 07:29:57, remote
  07:36:33, issues/175 issuecomment-7256672436). #349 and #354's
  refused calls answered by button here (below); entries removed.
- On the planner: #351's nine questions and the grill with Ben; the
  follow-up ticket for #182's F1, F3, F4, F5 and #338's F1.
- **Background task running across this clear:**
  - `tools/reproof.py 348 64d5c5a7a2fbedbdeaaa40ed201e49551ed5cb2b`, the
    re-run, started about 14:20 UTC (08:20 local) from the live clone (then at
    `e9270b6`; pulled to `89076d2` since, two .md files only), holding
    the machine lock, about 90 minutes. A clear loses its notice: read
    the result file named in Next 1. If pytest times out again with no
    failure, ask Ben by button (the limit is his proof; never narrow it
    on a ruling).
- Left for Ben, unchanged: `t112-closeout-pulls`, branch
  `t161-reset-prompt-pointer`, `~/.claude` on
  `settings/shared-rule-trial` until dotclaude#12 merges.

### In flight

| Builder | Ticket | Tier | Session | PR | Stage |
|---|---|---|---|---|---|
| `t295-reader` | #295 | high (Ben's button) | `0297c772-e9a2-43ab-8fdb-9dbfc957934e` | none yet | design approved; revision for verb hiding, then build |
| `t342-parse` | #342 | low (trial) | `09e43e6c-fc59-409e-a0aa-3558c6c4bb06` | none yet | running |
| `t349-session` | #349 | low (trial) | `76d6172a-9ea6-48c7-b329-52302bbeabdc` | #352 at `04e2db3` | waits on #348 (#341 merged) |

Trial dispatches: #307, #312, #319, #325, #329, #331 (marked: a
blocking finding upheld), #337 (PR #339, merged), #324 (PR #348), #340,
#342, #349 (PR #352). None outgrew its tier or was reverted.

Open PRs: 352, 348. (#341 merged as `ee2e22c`, #211 as `e9270b6`,
#355 as `89076d2`; both checkouts pulled; `t168-gitgate`,
`t354-role` and the planner's `planner-text-349-353` closed out.)

Worktree count (closeout.py list, at this prep, before #351's
closeout): merged and still there 0; no commit of its own 0; unknown 0;
open PR 2; locked 5; no readable HEAD 0; refused for another reason 2;
outside the folder 2.

### Peers

Tools-central-planner (new id `39d5ae79-2e67-480c-9def-187bfc12eff5`
since its clear of 2026-11-29), dff-central-planner
(`8387f534-64b1-46c0-9b0c-9ea43fce74e5`), dff-central-builder-manager
(not running at this prep), personal-assistant, dugout-standard-planner.
Reach by name with ListAgents.

### Reads and checks due

- Main's last finished run before each merge; CI on main's new commit
  after each merge.
- `tools/reproof.py` takes the full head sha and holds the machine lock
  (the lock replaces the message to the other manager, PROJECT-RULES),
  only for PRs touching `plugins/owner-queue/`. A stopped run's pytest
  child can outlive it: check before a new run.
- Hygiene: system Python `-m pre_commit run check-in-hygiene --from-ref
  origin/main --to-ref HEAD` in a temporary detached worktree of the
  head, made and removed in one Bash call.
- Code review: `pr-code-reviewer` (the skill link exists now; the
  packet still names the `git show origin/main:` read).
- Merge words are asked by button in this chat, not as queue Decisions
  (role file).
- Closeout: `claude stop <short id>`, pid dead, `git worktree unlock`,
  closeout.py dry run then `--apply`, `claude rm <short id>`; then the
  pulls, with a notice first when a gate or the owner-queue mod moves.
- Dispatch from the PowerShell tool with no `2>&1`.
- `venv: no` in a brief means `-NoSetup` on the dispatch (dispatch.md
  step 6); missed once for `t354-role` on 2026-11-29, which led to a
  wrong claim on #349 that Ben had to re-answer.
- Never `cd` into a worktree (slipped once on 2026-11-29, corrected at
  once).
- Long state text goes through the Write tool, not a shell heredoc.
- What waits on Ben goes in the queue; queue edits by Edit or Write
  only.

### Decided since the last merged state PR

- 2026-11-28 lines, as before (#256 to #336, #328, #329, #331, #182's
  repair, #235 proofs, the pane answers of 13:13); see this branch's
  log.
- 2026-11-29: PR #326 merged as `4ca097d` (Ben's word for `d3f4d10`).
- 2026-11-29, Ben, by button here: dispatch #188's re-check; done,
  proof posted (issues/188 issuecomment-7255783203).
- 2026-11-29: PR #339 merged on Green as `e4b82c3`; #337 closed; #340
  filed and dispatched.
- 2026-11-29: #324, #340, #342, #349 dispatched under the trial.
- 2026-11-29, Ben, by button here: remove the last four of #235's
  worktrees; done, ten of ten (issues/235 issuecomment-7256057604).
- 2026-11-29, Ben, by button here: merge PR #338 at `a7cf67a`; merged
  as `c73b8b2`; #182 closed as replaced (issues/175
  issuecomment-7256252405).
- 2026-11-29, Ben, by button here: remove `t175-reproofrule` (worktree
  removed; branch refused by the hook, queued); dispatch #351's
  find-out, done, proof posted (issues/351 issuecomment-7256317644).
- 2026-11-29, Ben, by button here: on the stable Session name, Design
  now, both held, over the pane's 07:03 Answer (issues/188
  issuecomment-7256298774).
- 2026-11-29, Ben, by button here: merge PR #355 (the planner's text
  for #349, #353, #258) at `d28dfd2`; merged as `89076d2`
  (pull/355 issuecomment-7257317889). Ben's order for #111: right
  after #348 (issues/111 issuecomment-7256888190).
- 2026-11-29, Ben, by button here after the compact: merge PR #341 at
  `db369eb`; merged as `ee2e22c` (pull/341 issuecomment-7256399354).
- 2026-11-29, Ben, by button here: #349 Text line only (no settings
  change; the planner adds a command-form line), issues/349
  issuecomment-7256721629; #354 2(c) Claude searches here, done,
  issues/354 issuecomment-7256721256; merge PR #211 at `d76b272`,
  merged as `e9270b6` (pull/211 issuecomment-7256740200); discard
  t168's stale ADR draft, done. Ben asked where the 'bring to planner'
  button is: there is none; a choice goes to him by button here, with
  decision context.
- 2026-11-29, Ben, pane 06:42: Go for #262's mod half and #111; #188
  finding 9 (a) and finding 10 (a) (#349, #350).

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
