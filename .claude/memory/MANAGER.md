# MANAGER: state-back of the builder manager session

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in `PROJECT-RULES.md`
(the table of checks and "Merging on Green" since #292); this file is
state.

## Current

### Saved

2026-11-28, by Tools-builder-manager, queue id
`0e714f8a-9e39-453b-aa53-f3f91e9431ec`, at a compact prep on Ben's word.
A compact keeps the id; a clear changes it, and then the new session
sends its new id to the peers and Ben types
`/session-dispatch-managers-build-review:session-dispatch` again before
any dispatch, merge or closeout. Compacts since the last clear: 0 (this
is the first). `origin/main` is at `fa628dc` (#335), main's CI is green
there, and both checkouts are at `fa628dc`. session-dispatch is armed in
this session.

**The trial line is live** (#309 as `d1b920c`, under #303's conditions):
from 2026-11-28 to 2026-12-12, low and haiku tickets dispatch without a
go. Before each one, read the ticket's labels and body: a `held` label,
a `Held:` line or `Profile: oneshot` (#322) means Ben's word is needed.
List each such dispatch below and mark any that went wrong. Medium and
high, gate text and merge words keep Ben's word as before.

### Next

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
2. **#262, PR #336** (`t262-ruletext`, medium, head `77ef9b5`): re-proved
   Green, light review no finding (pull/336 issuecomment-7243886390); the
   Tools planner's read, no breach (issuecomment-7243919392). **Ben's
   merge word is given** for `77ef9b5`, on the condition that the dynasty
   planner's read is on the PR first (pull/336 issuecomment-7243967215).
   The read was asked of dff-central-planner. When it is posted with no
   breach: read Green, merge pinned to the head, notice first
   (session-rules moves), closeout pulls, close out `t262-ruletext`, tell
   Ben and the planner. A breach goes back to Ben.
3. **#211** (`t168-gitgate`, high, head `d76b272`, builder stopped): F11
   re-check accepted, closed (pull/211 issuecomment-7243554689); hygiene
   passes. Owed: the hook tests run by the manager
   (`.venv/Scripts/python.exe -m pytest tests/test_git_guardrails.py`,
   from the main checkout's interpreter against a detached worktree of
   the head) once `reproof.py` frees the machine lock; then a queue
   Decision for Ben's merge word at the head, naming #295's four classes
   as left open. Then #295, #289 step 2, #200.
4. **#182 repair** (`t175-reproofrule`, DIRTY): the planner's repair
   brief is posted (pull/182 issuecomment-7244037473), tier low, venv
   light. **Dispatch only after PR #336 merges.** Read the brief's lines
   first: under the trial unless it is held or keeps Ben's go. The builder
   takes main's settings template whole; after its push, write one queue
   Action for Ben with the two template lines the brief names at its end.
   The PR keeps Ben's merge word and needs the dynasty planner's read.
5. **#289 step 1** (high, find-out) when no test run is on the machine.
6. **#324** (PR #304 F1, low): held behind PR #326; then #334 behind it.

### Waiting

- On Ben: the queue is empty. Both merge words in hand are recorded on
  their PRs (#326, #336). #211's merge word becomes a queue Decision once
  its hook tests pass.
- On the dynasty planner: its read of PR #336 at `77ef9b5`.
- On the planner: the two-week `usage.py tags` run after #322.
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
| `t262-ruletext` | #262 | medium | `388ec2b2-0e84-4344-9f06-6d4c93b5434e` | #336 at `77ef9b5` | done; merge word given, waits for the dynasty planner's read |
| `t168-gitgate` | #168 | high | `2b73b5ff-0140-485b-a518-27a4fb54c994` | #211 at `d76b272` | stopped; hook tests owed |
| `t175-reproofrule` | #175 | low | `9144aeda-5d4c-49ea-b294-f854aade6daf` | #182 at `5632555` | DIRTY; waits for a brief |

Trial dispatches, all 2026-11-28: #307 (PR #321, `f50dac1`; stopped
once after its security review and was resumed), #312 (PR #316,
`13481f0`), #319 (PR #320, `6fd5dae`), #325 (PR #327, `6db4e43`), #329
(PR #333, `14891d6`), #331 (PR #335, `fa628dc`; **marked: a blocking
finding was upheld**, F1, fixed in the round on the planner's ruling).
None outgrew its tier or was reverted.

Open PRs: 336, 326, 211, 182.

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
