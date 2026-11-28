# MANAGER: state-back of the builder manager session

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in `PROJECT-RULES.md`
(the table of checks and "Merging on Green" since #292); this file is
state.

## Current

### Saved

2026-11-28, by Tools-builder-manager, queue id
`0e714f8a-9e39-453b-aa53-f3f91e9431ec`, at a clear prep on Ben's word (19:15 UTC).
A compact keeps the id; a clear changes it, and then the new session
sends its new id to the peers and Ben types
`/session-dispatch-managers-build-review:session-dispatch` again before
any dispatch, merge or closeout. Compacts since the last clear: 1 (a clear follows this prep; the count restarts at 0). `origin/main` is at `4d92356` (#336), main's CI is green
there, and both checkouts are at `4d92356`. session-dispatch must be armed again after
the clear before any dispatch, merge or closeout.

**The trial line is live** (#309 as `d1b920c`, under #303's conditions):
from 2026-11-28 to 2026-12-12, low and haiku tickets dispatch without a
go. Before each one, read the ticket's labels and body: a `held` label,
a `Held:` line or `Profile: oneshot` (#322) means Ben's word is needed.
List each such dispatch below and mark any that went wrong. Medium and
high, gate text and merge words keep Ben's word as before.

### Next

0. **First after the clear**, in order:
   - **#326 merge** (`reproof.py` finished GREEN across the prep,
     posted at pull/326 issuecomment-7244483191; PR CLEAN at
     `d3f4d10`): read main's last run and the PR's checks, then merge
     pinned to `d3f4d1051bda549591c46feaaf6aa3b57fb4cc60` (Ben's word
     given), with item 1's notice, pulls, closeout and live check. The
     machine lock is free, so #211's hook tests (item 2) can run too.
   - **#188 re-check, Ben's go given** (pane 13:13, answer (a); recorded
     issues/188 issuecomment-7244398239): dispatch `t188-recheck`,
     medium, `-NoSetup`, brief in the scratchpad's `brief-188.md` if it
     survived, else rebuilt from the planner's brief on #188
     (issuecomment-7244330929; read-only, posts one table comment, venv
     no). Its apply was refused by the permission check during this
     prep; it was not retried.
   - **#235 step 3, Ben's (a)** (pane 13:13; issuecomment-7244398539):
     remove the ten merged worktrees and their local branches
     (`worktree-s70-guard`, `docs/manager-boundary-262`,
     `docs/assistant-board-285`, `docs/start-lines-294`,
     `docs/never-line-300`, `docs/rule-texts-300`,
     `docs/trial-line-300`, `session-dispatch-plugin`,
     `builder-state-rules`, `fix/dispatch-plugin-dir`); check each for
     uncommitted work first; leave `owner-queue-060` and open-PR
     worktrees; post the list on #235.
   - **PR #338** (replaces #182; `t175-fix` reports green at
     `22beb8a`, CLEAN, diff the one paragraph plus version 0.7.1;
     issues/175 issuecomment-7245070010): close #182 with a link to #338;
     write the queue Action for the two template lines on #338's branch
     (see item 3); then re-proof once Ben's commit lands (a light review,
     no `reproof.py`: no `plugins/owner-queue/` path), the dynasty
     planner's read, and a queue Decision for Ben's merge word.
   - **PR #339** (#337, trial, `t337-tokencheck` reports green at
     `98a1111`, tools/ and tests/ only; issues/337
     issuecomment-7245245915): re-proof (full review, low; check the one
     test whose refusal text changed to permission denied, asserts
     unchanged, against the brief's unchanged rule). Point 3 (the README
     line) is parked: no README section names the script; NOT yet sent to the
     planner (it was mid-clear, unreachable): send it to rule or draft a Decision. The PR says Refs #337; if
     point 3 stays out, it merges on Green (tools/ and tests/ only).
   - Builders running: `t175-fix` (#182 repair) and `t337-tokencheck`
     (#337, trial). Watch for their messages; after a clear, send them
     the new id if they need to reach the manager (they reach it by
     name).

1. **#240, PR #326** (`t240-rekey`, medium, head `d3f4d10`): **Ben's
   merge word is given for `d3f4d10`** (in the manager's chat,
   2026-11-28: approved to merge 326 when green). Done: CI green, CLEAN;
   hygiene passes; the high-effort review found no blocking finding
   (pull/326 issuecomment-7243566325, four advisories; F2 is as the
   planner intended, F1, F3, F4 are #334). Running: `tools/reproof.py
   326 d3f4d10...` from the live clone, started about 18:05 UTC (see
   Waiting). On its pass: post part 3, read main and Green, merge pinned
   to `d3f4d1051bda549591c46feaaf6aa3b57fb4cc60`, notice to the other
   manager and both planners (the owner-queue mod moves), closeout pulls,
   close out `t240-rekey`, then the brief's live check (watch for F2's
   case: a moved queue with the old file still on disk), and one line to
   the planner. On a fail: post it, PR back to the builder.
2. **#211** (`t168-gitgate`, high, head `d76b272`, builder stopped): F11
   re-check accepted, closed (pull/211 issuecomment-7243554689); hygiene
   passes. Owed: the hook tests run by the manager
   (`.venv/Scripts/python.exe -m pytest tests/test_git_guardrails.py`,
   from the main checkout's interpreter against a detached worktree of
   the head) once `reproof.py` frees the machine lock; then a queue
   Decision for Ben's merge word at the head, naming #295's four classes
   as left open. Then #295, #289 step 2, #200.
3. **#175, PR #182 repair** (`t175-fix`, low, session
   `ac2fe9ae-e20b-48bb-8755-d5794af57d71`, base `5632555`): dispatched
   2026-11-28 on Ben's button, after the resume of the old builder
   `t175-reproofrule` was refused ("Workspace not trusted", its folder
   is the old OneDrive copy; the CLI keeps the message for that
   session). It opens a new PR that replaces #182 (pull/182
   issuecomment-7244195705). After its push: the queue Action with the
   brief's two template lines (allow line
   `Bash(.venv/Scripts/python.exe scripts/reproof.py *)` after the `git
   worktree list` line; note sentence: Name the project's tracked
   re-proof script here, one exact rule), then close #182 with a link.
   The new PR keeps Ben's merge word and needs the dynasty planner's
   read. At its merge: close out `t175-fix` and the old
   `t175-reproofrule` (and `claude rm 9144aeda`).
4. **#289 step 1** (high, find-out) when no test run is on the machine.
5. **#324** (PR #304 F1, low): held behind PR #326; then #334 behind it.

### Waiting

- On Ben: queue Actions for the relink run (#235) and the mod's hand
  copy (#217 A1); #204's revoke is ticked (the planner's). Four
  Decisions answered at 13:13 (#188, #235, #183, #43) stand in the file
  under the planner's Session line; the planner records them and they
  leave then. #326's merge word is recorded on its PR. #211's merge word becomes a queue Decision once
  its hook tests pass.
- On the planner: the two-week `usage.py tags` run
  after #322.
- **Background task, running across this compact:** `tools/reproof.py`
  for PR #326 at `d3f4d10`, run from the live clone with the main
  checkout's `.venv` interpreter, holding the machine-wide test lock,
  about 80 minutes. It waits for nothing; its completion notice gives
  its output and exit code. Its output had printed nothing yet at 70
  minutes (it may buffer to the end). If no notice has come by about
  19:45 UTC, check the lock and the process before anything else.
- Left for Ben, unchanged: worktree `s70-guard`, `t112-closeout-pulls`,
  branch `t161-reset-prompt-pointer`, `~/.claude` on
  `settings/shared-rule-trial` until dotclaude#12 merges.

### In flight

| Builder | Ticket | Tier | Session | PR | Stage |
|---|---|---|---|---|---|
| `t240-rekey` | #240 | medium | `82127938-63d7-4e04-b800-af2112abb1bf` | #326 at `d3f4d10` | stopped; reproof.py running; merge word given |
| `t168-gitgate` | #168 | high | `2b73b5ff-0140-485b-a518-27a4fb54c994` | #211 at `d76b272` | stopped; hook tests owed |
| `t175-reproofrule` | #175 | low | `9144aeda-5d4c-49ea-b294-f854aade6daf` | #182 at `5632555` | DIRTY; not resumable; replaced by `t175-fix` |
| `t175-fix` | #175 | low | `ac2fe9ae-e20b-48bb-8755-d5794af57d71` | #338 at `22beb8a` | green by builder; template lines owed |
| `t337-tokencheck` | #337 | low (trial) | `8d2116c6-fcee-49fb-a32a-c2bbb35241f9` | #339 at `98a1111` | green by builder; README point parked |

Trial dispatches, all 2026-11-28: #307 (PR #321, `f50dac1`; stopped
once after its security review and was resumed), #312 (PR #316,
`13481f0`), #319 (PR #320, `6fd5dae`), #325 (PR #327, `6db4e43`), #329
(PR #333, `14891d6`), #331 (PR #335, `fa628dc`; **marked: a blocking
finding was upheld**, F1, fixed in the round on the planner's ruling), #337 (running).
None outgrew its tier or was reverted.

Open PRs: 326, 211, 182.

Worktree count (closeout.py list, at this prep): merged and still there
7; no commit of its own 0; unknown 0; open PR 3; locked 1; no readable
HEAD 0; refused for another reason 2; outside the folder 4.

### Peers

Tools-central-planner (`ad27c4f7-ccae-4f9d-aab0-2be31444a3f3`),
personal-assistant, dff-central-builder-manager, dff-central-planner
(their new ids since today's clears are not recorded; reach them by name
with ListAgents). All four have the manager's id `0e714f8a-...`.

### Reads and checks due

- Main's last finished run before each merge; CI on main's new commit
  after each merge.
- `tools/reproof.py` takes the full 40-character head sha, holds a
  machine-wide lock and runs about 80 minutes. It is only for PRs that
  touch `plugins/owner-queue/`. Before one, message the other manager
  and wait for its answer.
- Hygiene: the system Python's `-m pre_commit run check-in-hygiene
  --from-ref origin/main --to-ref HEAD`, in a temporary detached worktree
  of the PR head made and removed in one Bash call (never cd the
  PowerShell tool into it; its folder stays held).
- Code review: `pr-code-reviewer`. The Skill tool doesn't find
  `tools-code-review`; the packet lets it read the ruleset with
  `git -C <main checkout> show origin/main:skills/tools-code-review/SKILL.md`.
  A packet whose ticket matters summarizes the ticket's settled design,
  since `gh issue view` is outside its limits.
- Closeout: `claude stop <short id>`, check the pid is dead, `git worktree
  unlock` if locked, closeout.py dry run then `--apply`, then
  `claude rm <short id>` (the short id, not the full session id). Then
  the pulls, with a notice first when a role file, session-rules,
  session-dispatch, a hook or the owner-queue mod moves.
- Dispatch: the PowerShell tool, `dispatch.ps1 -Project <main checkout>`;
  a brief's `venv:` must be light, full or no (#262's said yes; sent as
  light and told the planner).
- A builder's local proof is `.venv/Scripts/python.exe -m pytest ...`
  with the worktree's own interpreter, so a brief whose proof runs tests
  needs `venv: light` at least.
- A builder's parked denied call goes in Ben's queue (and to the
  planner), unless Ben already ruled that case.
- Builders may WebFetch `docs.github.com` (Ben's rule, 2026-11-28, #328).
- Never `cd` into a builder worktree. Edit the queue file with the Edit
  or Write tool only, never with a script.
- **What waits on Ben goes in the queue** (Ben's correction, relayed by
  the planner, 2026-11-28), not only in chat or a state file. A merge
  word Ben has already given in this chat is recorded on its PR and
  needs no entry.

### Decided since the last merged state PR

- 2026-11-28, Ben: merge #256 on Green (`672db7d`); dispatch #328
  (issues/328 issuecomment-7241547879); a queue Decision on builders
  reading docs, answered (b) (issues/328 issuecomment-7241629184), rule
  added by Ben (issuecomment-7241660686); #328 runs before its merge
  (issues/328 issuecomment-7241637480, in the planner's chat).
- 2026-11-28, the Tools planner: #328's plan has no breach, the
  whole-number narrowing stands, decimals are #329 (issues/328
  issuecomment-7241599804).
- 2026-11-28, Ben's D rows passed six of six; PR #330 merged on Green
  as `1abdfe1` (pull/330 issuecomment-7243279315).
- 2026-11-28, trial: #329 (PR #333, `14891d6`) and #331 (PR #335,
  `fa628dc`) dispatched and merged on Green; #335's F1 upheld and fixed
  on the planner's ruling (issues/331 issuecomment-7243795970).
- 2026-11-28, Ben: merge #326 when Green (manager's chat; recorded at
  pull/326); dispatch #262's rule text, answer (a) (issues/262
  issuecomment-7243751351); merge #336 once the dynasty planner's read
  is in, answer (a) (pull/336 issuecomment-7243967215).
- 2026-11-28, the Tools planner: #326's open points ruled, no breach
  (issues/240 issuecomment-7243576768); #336 no breach
  (pull/336 issuecomment-7243919392).
- 2026-11-28: PR #336 merged on Green as `4d92356` once the dynasty
  planner's read was posted (pull/336 issuecomment-7244124593).
- 2026-11-28, Ben, by button: resume #182's old builder; on its refusal,
  a fresh low builder `t175-fix` and a new PR replacing #182; remove the
  half-made `t175-repair` worktree and branch (worktree removed, branch
  refused by the hook, queued) (pull/182 issuecomment-7244195705).
- 2026-11-28, the manager for the planner: #235's three proofs run
  (issues/235 issuecomment-7244373859: relink dry run not clean, Action
  queued); #243's state trim done (issuecomment-7244374207).
- 2026-11-28, Ben, pane 13:13: #188 go; #235 remove the ten; #183 go
  for the planner's text PR; #43 hold for #51 to #53.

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
