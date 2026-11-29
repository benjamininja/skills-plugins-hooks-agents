# MANAGER: state-back of the builder manager session

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in `PROJECT-RULES.md`
(the table of checks and "Merging on Green" since #292); this file is
state.

## Current

### Saved

2026-11-29 about 16:20 UTC, by Tools-builder-manager, session
`27099e78-7447-4c65-9f33-826fa09bed48`, at a boundary prep on Ben's
word. **This boundary is a clear** (Ben asked; session-rules and a hook
moved this session). Compacts since the last clear: 0 after it.
`origin/main` is at `8b73d98` (#367); both checkouts at `8b73d98`. CI on
main last read green at `89076d2`: read main's runs on `82c753b`,
`7bbe295` and `8b73d98` first thing (Next 0).
After a clear the new session has no session-dispatch until Ben
invokes it again: dispatch, merges and closeout wait for that. Ask him
to invoke it if the Next list needs it.

**The trial line is live** (#309): to 2026-12-12, low and haiku tickets
dispatch without a go. Read labels and body first: `held`, a `Held:`
line or `Profile: oneshot` keeps Ben's word. Medium and high, gate text
and merge words keep Ben's word.

**Every builder message from here arrives in a new session**, which no
builder knows yet: builders send to the name `Tools-builder-manager`. If
messages stop, check each builder's row with `claude agents --json`
(a row that shows done with no message to the manager is read at once:
16 of 42 builder transcripts since 11-08 ended at the security review,
#363).

### Next

0. **Read main's CI** on `82c753b`, `7bbe295`, `8b73d98`.
1. **#111** `t111-askplanner` (high, session 28e59738-4fe0-4885-9261-edc145d0a477,
   base `7bbe295`), building: the Ask planner button (brief
   issues/111 issuecomment-7255701228, corrected by
   issuecomment-7256996684; precondition met). Re-prove on its message:
   CI, hygiene, review at **high**, `tools/reproof.py` (may time out:
   see #368; if pytest times out with no failure, ask Ben by button),
   the dynasty planner reads the head, Ben's merge word by button. At
   merge the planner tells the dynasty side; the planner lifts #334.
2. **#362** (#342, `t342-parse`, session 09e43e6c-fc59-409e-a0aa-3558c6c4bb06,
   plugin, Ben's word): review at low, no blocking (pull/362 comment).
   **Builder reported green at new head
   `26ee2870d7d8c32b60d39727bd549410d5e176d3`** (16:15 UTC; main merged
   in with no conflict; the advisory was taken: ANSWER uses a space-star;
   plugin test 116/0; issues/342 issuecomment-7258714115). Next: re-check
   CI and CLEAN at that head; the review's one advisory is now changed
   code, so a light re-check of that line at low; hygiene; then
   `tools/reproof.py 362 26ee2870d7d8c32b60d39727bd549410d5e176d3` (about
   80 to 90 minutes; mind the #289 timing window); then Ben's merge word
   by button. At merge the planner
   lifts #346. #111 also writes the mod: merge #362 first if both are
   ready, then #111 takes main in.
3. **PR #352** (#349, `t349-session`, session 76d6172a-9ea6-48c7-b329-52302bbeabdc):
   **builder reported green at new head `3e11979`** (16:17 UTC; main
   merged in; owner-queue 0.12.4, session-dispatch 0.7.3; plugin test
   113/113; issues/349 issuecomment-7258730701). **Open point:** the
   pane's `VERSION` in `register.tsx` stays 0.12.3 (the brief kept that
   file out) while plugin.json says 0.12.4. Ask the planner whether that
   blocks, or whether #111 (now writing register.tsx) carries it. Then re-proof (CI, hygiene, review at low, reproof.py),
   the dynasty planner's read, Ben's merge word. At merge the planner
   lifts #353 and writes #359's text.
4. **Hook line** (issues/295 issuecomment-7257522316; one writer on the
   hook script and its test): **#295** `t295-reader` (session
   0297c772-e9a2-43ab-8fdb-9dbfc957934e) is building on Ben's approved design
   (Option 1, whole segment) plus the verb-hiding class the manager found
   (issuecomment-7257949311; build plan posted 15:26 UTC). The advisory's
   rows F3, F4, F6 and F7 and the verb-hiding inputs went to the builder
   privately; tests may hold the inputs, prose never (Ben's button,
   issuecomment-7257685576). At re-proof: CI, hygiene, review at high,
   run the hook tests, try one more input of each class plus the three
   verb-hiding inputs (a quoted brace group that builds reset, a
   substitution that prints reset, a quoted brace group that builds
   clean, each after `git` with a blocking argument), Ben's merge word.
   **#289**: step 1 is in (issuecomment-7258662792). The planner ruled
   (issuecomment-7258695744): the route waits for #295's merge and the
   manager's timing table. **The manager owes the table** (Ben's button
   in the manager chat: the manager runs it here, once at most two
   builders are testing, before #368): twenty runs each, median and
   worst in ms, of the hook on (a) a command that names no git, (b) a
   one-segment git command, (c) a three-segment one (all unguarded:
   echo hi; git status; git status then git log -1 then git diff --stat),
   plus the planner's two rows: (d) a script that only starts bash and
   exits, (e) one that starts bash and runs one empty awk. Feed the hook
   its JSON on stdin from a file (the shape: tool_name Bash,
   tool_input.command, cwd). Note the busy sessions before and after.
   Post it on #289. Then #289 step 2, #200 (held), #213, #215.
5. **#363**: the line in issuecomment-7258333936 goes word for word into
   the next ten briefs whose builder runs the review. Used: #364, #111,
   #363, #365 (4 of 10). Count stops at the review and thin reports for
   the ten (#364: the report came back, 0 findings, no stop). The stop
   check build is `t363-stopcheck` (medium, session
   90997ab0-a963-4b32-8249-0acc898bd013; its PR adds a hook: Ben's word).
6. **#365** `t365-boardactions` (medium, session
   f4300d51-8c58-48e2-af31-5fef99a5a104): plan first, build, two live
   board tests; merges on Green.
7. **#368** (the reproof limit, find-out, medium, venv light): Ben's go;
   dispatch once at most two builders are testing, after the #289 table.
   Built before #167.
8. **#360**: measure done on t364 (the lock cleared on its own within
   5 minutes; posted on #360). No dispatch on #360 until the planner brings Ben's button.
9. **One-writer line on the mod's file:** #111 now (and #362 on
   parse.ts), then #334, #351's build (high; ask Ben's go by button in
   its turn; its PR closes #351, #354, #225, #345), #262's mod half,
   then #350, #185, #343, #344, #347. **Ruling in force:** a PR that
   changes `tools/reproof.py` keeps Ben's merge word.
10. **#240 live check** at this fresh session (the clear loads the new
    mod).
11. **#366** (low, rule text): the planner's text PR; no dispatch.

### Waiting

- On Ben, in the queue: nothing.
- On the planner: #351's questions and grill; the follow-up ticket for
  #182's F1, F3, F4, F5 and #338's F1; #364 and #368 tiered (done).
- Background tasks: none survive this clear. The #360 measure finished
  before the prep.
- Left for Ben, unchanged: `t112-closeout-pulls`, branch
  `t161-reset-prompt-pointer`, `~/.claude` on
  `settings/shared-rule-trial` until dotclaude#12 merges.

### In flight

| Builder | Ticket | Tier | Session | PR | Stage |
|---|---|---|---|---|---|
| `t295-reader` | #295 | high (Ben's button) | `0297c772-e9a2-43ab-8fdb-9dbfc957934e` | none yet | building |
| `t111-askplanner` | #111 | high (Ben's go) | `28e59738-4fe0-4885-9261-edc145d0a477` | none yet | building |
| `t363-stopcheck` | #363 | medium (Ben's go) | `90997ab0-a963-4b32-8249-0acc898bd013` | none yet | plan, then build |
| `t365-boardactions` | #365 | medium (Ben's go) | `f4300d51-8c58-48e2-af31-5fef99a5a104` | none yet | plan, then build |
| `t342-parse` | #342 | low (trial) | `09e43e6c-fc59-409e-a0aa-3558c6c4bb06` | #362 at `26ee287` | green by builder; re-proof due |
| `t349-session` | #349 | low (trial) | `76d6172a-9ea6-48c7-b329-52302bbeabdc` | #352 at `3e11979` | green by builder; re-proof due |

Trial dispatches: #307, #312, #319, #325, #329, #331, #337, #324 (PR
#348), #340 (PR #361), #342, #349 (PR #352), #364 (PR #367). None
outgrew its tier or was reverted.

Open PRs: 352, 362. Closed out today: t324-staged, t340-c4row,
t359-webroute, t289-timing, t364-errline (all after the compact).

A builder's turn that ended (no pid) is resumed through
`scripts/resume_plain.ps1 -Worktree <wt> -SessionId <full id>
-MessageFile <file>`; it wakes with its saved options (checked: no copy).

### Peers

Tools-central-planner (was 39d5ae79-2e67-480c-9def-187bfc12eff5; it is
also clearing now, so its id changes), dff-central-planner,
dff-central-builder-manager, personal-assistant,
dugout-standard-planner, dugout-standard-builder-manager. Reach by name
with ListAgents. The planner asked that anything sent to it also stand
on its ticket.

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
