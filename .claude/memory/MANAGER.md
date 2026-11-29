# MANAGER: state-back of the builder manager session

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in `PROJECT-RULES.md`
(the table of checks and "Merging on Green" since #292); this file is
state.

## Current

### Saved

2026-11-29, by Tools-builder-manager, session
`27099e78-7447-4c65-9f33-826fa09bed48` (a new id since the clear of
2026-11-28; peers have it by name). A turn-end state-back, not a prep.
Compacts since the last clear: 0. `origin/main` is at `e4b82c3` (#339);
main's CI green at `4ca097d`, the run on `e4b82c3` not yet read. Both
checkouts at `e4b82c3`. session-dispatch is armed in this session.

**The trial line is live** (#309, under #303's conditions): from
2026-11-28 to 2026-12-12, low and haiku tickets dispatch without a go.
Before each one, read the ticket's labels and body: a `held` label, a
`Held:` line or `Profile: oneshot` means Ben's word is needed. Medium
and high, gate text and merge words keep Ben's word.

### Next

1. **#211** (`t168-gitgate`, high, head `d76b272`, CLEAN, builder
   stopped): the hook tests run now in the background
   (`.venv/Scripts/python.exe -m pytest tests/test_git_guardrails.py`,
   main checkout's interpreter, in a temporary detached worktree of the
   head under this session's scratchpad, removed by the same call). On
   pass: post on PR #211, then a queue Decision for Ben's merge word at
   `d76b272`, naming #295's four classes as left open. On fail: post,
   PR back. Its worktree holds an untracked
   `docs/adr/0016-git-guardrails-reads-like-the-shell.md`: ask the
   builder or Ben before closeout. Then #295, #289 step 2, #200.
2. **PR #338** (`t175-fix`, low, head `22beb8a`; both planners' reads
   posted, no breach, pull/338 issuecomment-7255580159): waits on Ben's
   queue Action (the two template lines of #175 step 4, on the PR's
   branch). After his push: re-proof at the new head (CI, hygiene, a
   full review at low since the ruleset counts `.json` as code), then
   a queue Decision for his merge word. After the merge: close PR #182
   as replaced, close out `t175-fix` and `t175-reproofrule` (`claude rm
   9144aeda`), tell the planner (it takes main into PR #341).
3. **#324, PR #348** (`t324-staged`, low, trial, session
   `9725fb54-14ab-461c-b432-c5c1e376160d`): at `e2eed2b` CI green,
   hygiene passes, review found nothing (pull/348
   issuecomment-7255925199). The planner's ruling on the builder's
   question (issues/324 issuecomment-7255913783) holds the merge: the
   builder adds a fourth case (option text changed) and test. The
   `reproof.py` run at `e2eed2b` was stopped. At the new head: CI,
   hygiene, a re-check of the review on the new commits, `reproof.py`
   (the lock replaces the message to the other manager, PROJECT-RULES),
   then a queue Decision for Ben's merge word. Then #334 (held behind
   it), then #262's mod half and #111 on Ben's go.
4. **#240 live check** at the manager's next fresh session (the mod
   0.12.2 loads then): a toast naming an unmoved path; counts and path
   spellings only, on #240 (issuecomment-7255809473).
5. **#340** (`t340-c4row`) and **#342** (`t342-parse`), trial, running.
   #340 merges on Green after hygiene and a review at low. #342: hygiene,
   review at low, `tools/reproof.py`, Ben's merge word; the second of
   #324 and #342 to merge takes a merge of main. Held behind them, by the
   planner's line on #188 (issuecomment-7255837092): #343, #344, #345,
   #347 (one-writer line), #346 behind #342.
6. **#289 step 1** (high, find-out) when no test run is on the machine.

### Waiting

- On Ben, in the queue: Decisions #262 go and #111 go (the planner's
  Session line), #235's last four worktrees (this session's); Actions
  #338's template lines (this session's) and #258 revise (the
  planner's); Decisions on #188 findings 9 and 10 and the stable
  Session name (the planner's).
- On the planner: nothing open from this session.
- **Background task:** the #211 hook tests (above). It waits for
  nothing; its notice gives the output.
- Left for Ben, unchanged: `t112-closeout-pulls`, branch
  `t161-reset-prompt-pointer`, `~/.claude` on
  `settings/shared-rule-trial` until dotclaude#12 merges; the four
  worktrees of #235's Decision.

### In flight

| Builder | Ticket | Tier | Session | PR | Stage |
|---|---|---|---|---|---|
| `t168-gitgate` | #168 | high | `2b73b5ff-0140-485b-a518-27a4fb54c994` | #211 at `d76b272` | stopped; hook tests running |
| `t175-reproofrule` | #175 | low | `9144aeda-5d4c-49ea-b294-f854aade6daf` | #182 at `5632555` | not resumable; replaced by #338 |
| `t175-fix` | #175 | low | `ac2fe9ae-e20b-48bb-8755-d5794af57d71` | #338 at `22beb8a` | waits on Ben's template lines |
| `t324-staged` | #324 | low (trial) | `9725fb54-14ab-461c-b432-c5c1e376160d` | #348 at `e2eed2b` | adding the planner's fourth case |
| `t340-c4row` | #340 | low (trial) | `764e161f-f302-4902-acbe-18e82d01eb48` | none yet | running; merges on Green |
| `t342-parse` | #342 | low (trial) | `09e43e6c-fc59-409e-a0aa-3558c6c4bb06` | none yet | running; shares `parse.ts` with #324 |

Trial dispatches: #307, #312, #319, #325, #329, #331 (marked: a
blocking finding upheld), #337 (PR #339, `e4b82c3`, merged 2026-11-29,
no blocking finding), #324, #340, #342 (running, 2026-11-29). None outgrew its tier
or was reverted.

Open PRs: 348, 338, 211, 182.

Worktree count (closeout.py list, 2026-11-29, before #324's dispatch
and after the closeouts): merged and still there 1 (`s70-guard`); open
PR 3; refused for another reason 3; outside the folder 4.

### Peers

Tools-central-planner (`ad27c4f7-ccae-4f9d-aab0-2be31444a3f3`),
dff-central-planner (`8387f534-64b1-46c0-9b0c-9ea43fce74e5`),
dff-central-builder-manager (`7591870c-7365-4c37-8fde-cc90985849f1`),
personal-assistant, dugout-standard-planner. Reach by name with
ListAgents.

### Reads and checks due

- Main's last finished run before each merge; CI on main's new commit
  after each merge (`e4b82c3` not yet read).
- `tools/reproof.py` takes the full head sha, holds a machine lock,
  runs about 80 minutes, only for PRs touching `plugins/owner-queue/`.
  Message the other manager first.
- Hygiene: system Python `-m pre_commit run check-in-hygiene --from-ref
  origin/main --to-ref HEAD` in a temporary detached worktree of the
  head, made and removed in one Bash call.
- Code review: `pr-code-reviewer`; the `tools-code-review` link exists
  since Ben's relink of 2026-11-29, but the packet still gives the
  `git show origin/main:` read.
- Closeout: `claude stop <short id>`, pid dead, `git worktree unlock`,
  closeout.py dry run then `--apply`, `claude rm <short id>`; then the
  pulls, with a notice first when a gate or the owner-queue mod moves.
- Dispatch from the PowerShell tool, with no `2>&1` (PowerShell 5.1
  turns git's progress line into an error; the worktree is kept and a
  rerun continues).
- What waits on Ben goes in the queue; queue edits by Edit or Write only.

### Decided since the last merged state PR

- 2026-11-28 lines, as in the last state-back (#256 to #336, #328,
  #329, #331, #182's repair, #235 proofs, the pane answers of 13:13);
  see git log of this branch.
- 2026-11-29: PR #326 merged as `4ca097d` on Ben's word of 2026-11-28
  for `d3f4d10` (pull/326 issuecomment-7255521921).
- 2026-11-29, Ben, by button in the manager's chat: dispatch #188's
  re-check (issues/188 issuecomment-7255585428). Done; proof posted
  (issuecomment-7255783203).
- 2026-11-29: PR #339 merged on Green as `e4b82c3` (pull/339
  issuecomment-7255597343); #337 closed; #340 filed for F1, F2.
- 2026-11-29, the Tools planner: #338 and #339 no breach; #337's
  README line moves to the planner's text PR; #324's hold lifted.
- 2026-11-29: #235 step 3, seven of ten removed (issuecomment-7255625052).
- 2026-11-29: #324 dispatched under the trial (issuecomment-7255800077).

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
