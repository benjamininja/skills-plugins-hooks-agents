# MANAGER: state-back of the builder manager session

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in `PROJECT-RULES.md`
(the table of checks and "Merging on Green" since #292); this file is
state.

## Current

### Saved

2026-11-29, by Tools-builder-manager, session
`27099e78-7447-4c65-9f33-826fa09bed48`, at a compact prep on Ben's word.
A compact keeps the id. Compacts since the last clear: 0 before this one
(this compact makes 1). `origin/main` is at `ee2e22c` (#341), main's CI
green at `c73b8b2` (CI on `ee2e22c` was running); main checkout at `ee2e22c`, live clone at `c73b8b2`. session-dispatch is armed in
this session and stays armed across a compact.

**The trial line is live** (#309): to 2026-12-12, low and haiku tickets
dispatch without a go. Read labels and body first: `held`, a `Held:`
line or `Profile: oneshot` keeps Ben's word. Medium and high, gate text
and merge words keep Ben's word.

### Next

1. **PR #348** (#324, `t324-staged`, head `64d5c5a`, CLEAN, CI green,
   hygiene passes, review of the delta no blocking finding, pull/348
   issuecomment-7256099471; planner read no breach,
   issuecomment-7256262090): `tools/reproof.py 348 64d5c5a...` is
   running (see Waiting). On GREEN: post part 2, ask Ben's merge word
   by button in this chat at `64d5c5a`; merge pinned; notice (the
   owner-queue mod moves) to the dynasty side and the planner; pulls;
   close out `t324-staged`; tell the planner at that merge (it lifts
   #334's hold; #334 takes the next turn on the mod's file). #262's mod
   half is NOT dispatched: held on Ben's button (label and Held line on
   #262), behind #354's find-out. When it is unheld, its brief gets the
   planner's added line (check whether a compact in the desktop app
   reports source compact, park if it cannot tell). On FAIL:
   post, back to the builder.
2. **Live clone pull to `ee2e22c` or later**, owed since #341 merged
   (session-rules moved; notice sent to both planners, the dynasty
   manager and dugout). It waits for reproof.py of #348, which runs
   from the live clone. Then a line to the dff side. Because
   session-rules moved, this session's next boundary is a clear.
3. **PR #352** (#349, `t349-session`, head `04e2db3`; planner read no
   breach, two rulings): after #348 and #341 merge, the builder takes
   main in and bumps both plugin versions; then re-proof at the new
   head (CI, hygiene, review at low, `reproof.py`), the dynasty
   planner's read (ask once, with #341's pull notice), Ben's merge word.
4. **#211** (`t168-gitgate`, high, head `d76b272`): the hook tests run
   in the background. On pass: post on PR #211, ask Ben's merge word by
   button at `d76b272`, naming #295's four classes as left open. Its
   worktree holds an untracked
   `docs/adr/0016-git-guardrails-reads-like-the-shell.md`: ask before
   closeout. Then #295, #289 step 2, #200.
5. **#340** (`t340-c4row`, merges on Green) and **#342** (`t342-parse`,
   a plugin, Ben's word): running; re-proof each on its message. #342
   shares `parse.ts` with #348.
6. **One-writer line on the mod's file**, after #348: #334 (its hold
   lifted by the planner at #348's merge), #262 mod half (held behind
   #354), #111 (high, Ben's Go of 06:42), #350, #185, #343, #344, #347,
   then #351's build once briefed. #225 and #345 are held behind #351's
   design (its find-out done, issues/351 issuecomment-7256317644; the
   planner's machine facts at issuecomment-7256480750). One bullet of
   #111's brief is parked (issues/111 issuecomment-7256490407); its
   order and Ben's go stand.
   **Ruling in force (Ben's button, #353):** a PR that changes
   `tools/reproof.py` keeps Ben's merge word, though tools/ otherwise
   merges on Green. #167's PR is one. #353 (low) is held behind #352.
7. **#240 live check** at the manager's next fresh session (a compact
   keeps the old mod in this one).

### Waiting

- On Ben, in the queue: the Action to delete the REMOTE copy of branch (Ben deleted the local one 07:29:57; Claude's remote delete was refused, issues/175 issuecomment-7256592803)
  `worktree-t175-reproofrule` (the hook refuses Claude, issues/175
  issuecomment-7256252405); the Action on t349's refused catalog check
  (#349). The #258 Action is ticked by Ben: it leaves once the planner
  records it on #258.
- On the planner: #351's nine questions and the grill with Ben; the
  follow-up ticket for #182's F1, F3, F4, F5 and #338's F1.
- **Background tasks running across this compact:**
  - `tools/reproof.py 348 64d5c5a7a2fbedbdeaaa40ed201e49551ed5cb2b`,
    from the live clone with the main checkout's interpreter, holding
    the machine re-proof lock, about 80 minutes, started about 13:20 UTC
    against main `e4b82c3` (#338 merged since and shares no file with
    #348). Its completion notice gives the output and exit code.
  - The #211 hook tests: `pytest tests/test_git_guardrails.py -q` in a
    temporary detached worktree of `d76b272`, started about 12:40 UTC;
    the same call removes the worktree. Its notice gives the output.
- Left for Ben, unchanged: `t112-closeout-pulls`, branch
  `t161-reset-prompt-pointer`, `~/.claude` on
  `settings/shared-rule-trial` until dotclaude#12 merges.

### In flight

| Builder | Ticket | Tier | Session | PR | Stage |
|---|---|---|---|---|---|
| `t168-gitgate` | #168 | high | `2b73b5ff-0140-485b-a518-27a4fb54c994` | #211 at `d76b272` | stopped; hook tests running |
| `t324-staged` | #324 | low (trial) | `9725fb54-14ab-461c-b432-c5c1e376160d` | #348 at `64d5c5a` | reproof.py running |
| `t340-c4row` | #340 | low (trial) | `764e161f-f302-4902-acbe-18e82d01eb48` | none yet | running |
| `t342-parse` | #342 | low (trial) | `09e43e6c-fc59-409e-a0aa-3558c6c4bb06` | none yet | running |
| `t349-session` | #349 | low (trial) | `76d6172a-9ea6-48c7-b329-52302bbeabdc` | #352 at `04e2db3` | waits on #348 (#341 merged) |
| `t354-role` | #354 | medium | `0ecd06a4-2b0d-4bb5-9545-09d547fabeaa` | none (read-only) | find-out running; engine types copied to its builder-state; read two claims on its link |

Trial dispatches: #307, #312, #319, #325, #329, #331 (marked: a
blocking finding upheld), #337 (PR #339, merged), #324 (PR #348), #340,
#342, #349 (PR #352). None outgrew its tier or was reverted.

Open PRs: 352, 348, 211. (#341 merged as `ee2e22c`; main checkout
pulled to it.)

Worktree count (closeout.py list, at this prep, before #351's
closeout): merged and still there 0; no commit of its own 0; unknown 0;
open PR 2; locked 5; no readable HEAD 0; refused for another reason 2;
outside the folder 2.

### Peers

Tools-central-planner (new id `366d5941-0dea-466b-a08f-ea90f77ab339`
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
- 2026-11-29, Ben, by button here after the compact: merge PR #341 at
  `db369eb`; merged as `ee2e22c` (pull/341 issuecomment-7256399354).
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
