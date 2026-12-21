# PLANNER: state of the Tools planner

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in
[PROJECT-RULES.md](PROJECT-RULES.md); this file is state. GitHub issues are
the record; this file links to them and does not repeat them.

**Shape (Ben, 2026-11-22, #243: "One Current block").** One Current block,
then Reference. Each state-back rewrites Current in place. Older state is
in this file's git history:
`git log -p origin/state/tools-central-planner -- .claude/memory/PLANNER.md`.
The last stacked version, with 26 session blocks, is that branch's commit
before the #243 rewrite.

Last state-back: 2026-12-21, R4 closed (Next kept current). Read
"After the rebuild" under Next first: it overrides the older items.

## Current

### Saved

2026-12-21T18:00Z, clear prep on the word of Ben, by session
7bdc81d9-a799-44f5-8a46-64aae3499c6b (started from the start line after
the clear of 2026-12-20). Compacts since the last clear: 1. **A clear is due at the next
boundary:** the manager's closeout notice of 2026-12-21 says #381
changed `session-dispatch`.

**The machine was rebuilt on 2026-12-18.** Checked on 2026-12-20:

- Nothing merged since PR #352 (`f21d444`, 2026-11-29). `main`, the main
  checkout and the live clone are level. `main`'s last test run is green.
- Every session id, worktree and queue entry named below from before
  2026-12-18 is gone. The planner's worktree is now the one on this
  branch.
- Ben's word, in the planner's chat on 2026-12-20: the managers come
  back first, in phases, tools and then dynasty; the building starts on
  2026-12-21. He approved the plan for it there.

### Next

**After the rebuild (2026-12-20). This order comes first; the numbered
items below it stand as of 2026-11-29 and are read through it.**

- **R1, done 2026-12-20: the tools manager** is up as
  **tools-builder-manager**, state at `a55ae8e`. Ben placed the owner's
  files and invoked `session-dispatch` there; the dispatch dry run on
  #380 passed and changed nothing. Nothing is dispatched. The old
  builders (`t111-askplanner`, `t346-plainmsg`, `t378-branchsweep`,
  `t295-reader`) have no worktree. #111, #346 and #378 are resumed by a
  new dispatch on their pushed branches; #295 is planned again.
- **R2, done 2026-12-20:** sessions dff-builder-manager and
  dugout-standard-builder-manager are open, each started by its own
  planner. This planner sent them nothing and has not checked their
  state.
- **R3, 2026-12-21, first ticket (medium): Python 3.15.** Ben's answer
  in the planner's chat: CI moves too, if it causes no trouble on
  GitHub. Checked: GitHub's runners offer 3.15.3 as stable; the suite
  here on 3.15.3 gives 1,515 passed, 5 skipped and 5 failed. All five are
  in `tests/test_reproof.py`, from one cause: `export_tree` in
  `tools/reproof.py` unpacks to a long-path prefix, and Python 3.15
  refuses that once the archive holds folder entries. One PR fixes it and
  moves the four 3.12 lines (`test.yml` three, `vendor-check.yml` one);
  the 260-character path test stays. It keeps Ben's word. **Filed
  2026-12-21 as #385** (medium, venv light, milestone machine move).
  Ben's go is on #385 (the manager's record); the hold was released
  to the manager at about 13:20Z after R4. Next: read its PR's workflow
  change before the merge, and its PR against the ticket when asked.
- **R4, done 2026-12-21:** the rebuild had put a wide browser login back
  and lost the boards entry (issues/204 issuecomment-7912287588). Ben
  chose by button: redo first (issuecomment-7913104430). It is redone
  and checked: a new fine-grained token for the sessions, the boards
  entry back, the dynasty bot's token cut back to its own scope and
  renamed, the GitHub CLI browser login revoked (issuecomment-7913489581,
  issuecomment-7913923792 and the comment after it). Ben's check of the
  bot by one Discord command is his; Claude cannot read its host.
- **R5, handed to the manager 2026-12-21:** the planner read PR #386
  (#385) at `0734cfd`: no breach, workflow change is four
  python-version lines (pull/386 issuecomment-7915170857). Order sent
  to the manager: #386, then #381 at `5dbd6a8` (Ben's merge word only;
  re-read Green), then #377 at `7cd0767` (reproof.py after #386), then
  #372 at `3516fd2` (conflicting; the builder takes main in after #377,
  on Ben's go, tier high). Merge words are Ben's in the manager's chat.
  **#386 merged as `545d934` and #381 as `99337a4`** on Ben's one
  button in the manager's chat (2026-12-21). #377's reproof.py run is
  next, the manager's.
  Next for the planner: plan #295 again once #372 is in.
- **R6, done 2026-12-21.** (a) the count is on #300
  (issuecomment-7914307505); Ben chose Run it again
  (issuecomment-7914573921); PR #387 merged as `92f5501` on Ben's
  button in the manager's chat, so the second run, 2026-12-21 to
  2027-01-04, is live. Branch `docs/trial-again-300` and its worktree
  are left; removing them is the manager's or Ben's. (b) #317's run
  and (c) #262's re-measure both take the window 2026-12-21 to
  2027-01-04 on Ben's buttons (issues/317 issuecomment-7914791072,
  issues/262 issuecomment-7915005114); see Reads and checks due.
- **R7, decided 2026-12-21:** Ben chose by button to track the five
  set-up files (dispatch-projects.json, statusline.ps1, and this
  project's dispatch.json, builders.settings.json, settings.local.json)
  and dotclaude's 10 uncommitted lines in dotclaude, by Ben's own
  session there (issues/217 issuecomment-7915545188). The ready Action
  went to the manager for the queue (queued, not yet confirmed). Next:
  check the Action is in the queue file; when Ben ticks it, check the
  files are tracked there and note it on #217.
- **R8, in progress 2026-12-21: #376.** Point 7 decided, Ben by
  button: option 3, role PRs also get one light review
  (issuecomment-7915792512). Point 2 decided: A, same packet, both
  passes together, bar on `--comments` (issuecomment-7915964317).
  **Paused on Ben's wider question:** who organises review (each
  manager, or a reviewing offshoot of the manager per planner scope,
  where Ben leans). Views posted: the Tools planner's
  (issuecomment-7916038563: a review lead that starts fresh subagents,
  as a trial); the dynasty planner's (issuecomment-7916023749: keep
  fresh subagents in the manager; fixed short finding form, recurring
  rulings into the ruleset, the other role rules a role PR; dynasty
  had 2 builder reviews from 2026-11-30 to 2026-12-21). **Waiting:**
  the Dugout Standard planner's view, asked 2026-12-21. Then one
  button to Ben; then points 6, 1, 5, 8; then the planner's text PR
  (6a).
- **R8 update, 2026-12-21 evening:** #376 point 6 decided, A: pin
  `model: opus` in the reviewer agent (issuecomment-7916167652). Who
  organises review decided, option 1: fresh reviewers stay with the
  PR's manager, plus four fixes (short finding form; repeated rulings
  into the ruleset; the other role rules a role PR; product-choice
  findings to the planner) (issuecomment-7916129520; all three
  planners' views above it). **Next on #376:** points 1, 5, 8, one
  button each; then Revision 3 of ADR-0015 and the planner's PR.
- **Filed 2026-12-21, on Ben's buttons and words:** #389 (low; closeout
  sweeps GitHub branches of merged PRs, never `state/*`; dispatch keeps
  Ben's go; first real delete run on Ben's word; 93 loose remote
  branches today). #390 (low, planner's text PR: self-trim of the
  Current block to a budget at every clear, measured baseline and
  ceiling, weekly sweep by the personal-assistant; the self-heal is
  required, issuecomment-7916486833). #391 (low, planner's text PR:
  clear by default, one compact at most as a bridge, prep at about
  200K, re-read after a compact, builders re-dispatched; Ben's words
  quoted; #262 points to it). Action for Ben's `autoCompactWindow`
  300000 backstop is in the queue above B6 (manager's report). #392
  (medium, owner-queue: unreadable Options line refused at write, pane
  fails open; after #377 and #372). #111: Ben chose by button to change
  PR #372's Ask planner into Bring to chat, to the Session line's chat
  (issuecomment-7916760041); manager told; dynasty planner told.
- **The planner's Current block trim (#390) is in progress:** a
  subagent's trimmed draft is to be checked and pushed. If this
  session was cleared before that, the next session does the trim
  first: done items leave once their record exists, target about 200
  lines, and posts before and after sizes on #390.
- **#388 filed 2026-12-21** (medium, skills catalog): vendor the intent
  plugin for Dugout Standard, on that planner's report of Ben's button.
  Number sent back. Dispatch keeps Ben's go.

1. **#111 (high): dispatched on 2026-11-29 as `t111-askplanner`,**
   after PR #348 merged as `7bbe295`. It is the one writer on the
   mod's file now. Its brief is issues/111 issuecomment-7255701228
   with the correction of 2026-11-29 (issuecomment-7256996684): it
   builds `/owner role planner`. **Its PR is #372, head `3516fd2`
   at this save:** the builder says both blocking findings of the
   first re-proof are fixed at `06b7bc9`, and F7 and F8 of the
   manager's re-check at `3516fd2` (pull/372
   issuecomment-7259345148). It adds ADR-0014 and changes the
   mod, so it keeps Ben's word. The planner reads it against the
   ticket when the manager asks. If it merges before PR #352, #352
   bumps `plugin.json` once more and the pane's version line
   follows at #334's PR (the ruling on PR #352).
2. **#351's build (high): the way in and the claim, one build.** The
   grill is done in three rounds; Ben's answers of round three are
   issues/351 issuecomment-7256995875 and the brief is
   issuecomment-7256996313. Its PR closes #351, #354, #225 and #345.
   Order: after the PRs for #111 and #334. Ben's go for the dispatch is
   the manager's to ask in its turn. The brief's test names the eight
   start lines; the dynasty two are on dynasty PR 795, open at this
   save.
3. **PR #348 (#324): merged as `7bbe295` on 2026-11-29, on Ben's
   word.** Ben ruled for this PR only that CI's pytest stood in for
   the script's pytest item, which ran into its 5400 s limit twice
   with no test failed. **#368 (medium, venv light) is the ticket he
   asked for; it has Ben's go and the manager dispatches it when few
   builders are testing, after the timings of #289:** a find-out first (the durations, timed runs in four
   and six shards), then Ben's button (a longer limit, shards in
   parallel, or CI's pytest standing in by path), then the build.
   It changes `tools/reproof.py`, so its PR keeps Ben's word, and it
   is built before #167, which changes the same file.
4. **PR #352 (#349), head `3e11979` at this save (it has taken
   main in; the planner's read was at `04e2db3`):** the read and two
   rulings are posted (pull/352 issuecomment-7256280898). #348 has
   merged; #352 bumps both plugin versions (owner-queue 0.12.4,
   session-dispatch 0.7.3) and its builder reports green at that
   head. **The planner's read holds at `3e11979`, and the pane's
   `VERSION` (0.12.3 in `register.tsx`) does not block the merge:**
   #111's PR carries the bump, to 0.13.0 in both places (the ruling:
   pull/352 issuecomment-7258779062). Still to come: the manager's
   re-proof, the dynasty planner's read once at that head, then
   Ben's word.
5. **#353, the re-proof rule text** (low, held). PR #341 has merged;
   the hold waits on PR #352 alone. Lift it when that merges. Ben's
   answer is on it: a PR that changes a project's re-proof script
   keeps Ben's merge word, in `session-rules`.
6. **The one-writer line on the hook's file**
   (`hooks/git-guardrails/block-dangerous-git.sh`), set on the
   manager's question (issues/295 issuecomment-7257522316): #295
   (design first, parked with Ben before a build), #289 step 2, #200
   (held today; lift when #289 step 2's PR merges), #213, #215.
   #289 step 1 writes nothing and may run beside #295. Ben gave
   both goes by button in the manager's chat on 2026-11-29: #295 is
   dispatched as `t295-reader` (issues/295 issuecomment-7257552999);
   #289 step 1 is dispatched once PR #348's re-proof run has ended
   (issues/289 issuecomment-7257553608). **#295's design is approved
   by Ben** (button in the manager's chat, the manager's comment:
   issues/295 issuecomment-7257949311): as posted, with Option 1
   (the whole segment is tried as git), and one more class added that
   the manager found; its inputs went to the builder privately. The
   builder posts a short revision with its refusal count, then
   builds; a count far above 7 parks with Ben. The planner's read
   (issues/295 issuecomment-7257978707) reached the manager after
   Ben's answer; its two points (where the verb test is made; the
   splitter change for readable segments) are relayed to the builder
   for the revision. Next for the planner: read the revision and the
   PR against the ticket when asked. **#289 step 1's finding is
   ruled** (the finding: issues/289 issuecomment-7258662792; the
   ruling: issuecomment-7258695744): the route waits for #295's
   merge and the manager's timing table (Ben's button in the
   manager's chat: the manager runs the sixty timings, before #368);
   route 4 is out; routes 1 and 3 are the expected build; route 2
   (an early exit) is not in unless the timings ask for it; the
   differential run is step 2's proof; step 2 starts with a recount.
   Two rows are asked for in the table (bash alone; bash with one
   empty awk). When the table is in and #295 has merged: rule the
   route on #289.
6a. **The planner's next text PR: #212 with #356's sentence and
   #358's three text findings.** #212's
   three PRs (#180, #210, #184) have merged, so its PR is owed. It
   edits `parking.md` and `session-rules`, as PR #352 does, so it is
   opened after PR #352 merges. It closes #212, #356 and #358. From
   #358 (now `Tier: low`; the check and split is issues/358
   issuecomment-7257972517): two plain forms in "Command forms" (a
   PR's diff, a branch); one README step and one line in "Before a
   dispatch" on the command line's own trust of a project folder;
   closeout step 2 for a main checkout that is not on the main
   branch (fetched, not pulled), with one allow rule proposed for
   the managers' example. The trust step's facts are on the ticket
   (issues/358 issuecomment-7257999081): the command line prints
   `Workspace not trusted`, and the step is `claude` run once in the
   project's main checkout with the prompt accepted, by the owner; a
   refused first dispatch leaves a worktree behind, which the step
   says. **Also in this PR, from 2026-11-29:** #359's text (Ben's
   ruling, issues/359 issuecomment-7258054000: the `web-fetch`
   subagent is a third route when settings or a profile allow the
   hosts; `robots.txt` in a subagent call of its own first; each
   brief asks for the exact URL requested and the final URL), which
   closes #359; #360's two sentences (the closeout reads the
   builder's row first and does not stop a builder whose process has
   ended; the `locked` refusal is the host's own lock); and line 193
   of the assistant's role file, which says two boards where three
   are in use (issues/357 issuecomment-7258082335).
   **Also in this PR, from the review of PR #381 (#378), by the
   manager's report of 2026-11-29 (pull/381
   issuecomment-7260809604; read the two findings there before
   writing):** F1, the Closeout text of the `session-dispatch` skill
   (nothing else is deleted) and the Never line of `session-rules`
   (a branch is deleted only for a named ticket) no longer agree
   with the sweep of closeout step 5, which Ben decided on #378; the
   text follows that decision and is read by Ben at the plan gate,
   since it touches a Never line. F6, ADR-0020 still says `--list`
   ends with the worktree count line.
   Before the PR: the plan gate with Ben,
   and Ben's button on #356's sentence. **A second button with that
   plan, on the manager's proposal of 2026-11-29:** one standing line
   in `PROJECT-RULES.md` for a hook ticket whose detail is in the
   draft advisory (the rows reach its builder by the manager's
   relay; tests may hold the inputs; prose never does). Ben ruled so
   for #295 alone (issues/295 issuecomment-7257685576); #200, #213
   and #215 would meet the same refusal, so the line saves three
   buttons. Until Ben rules, each of those asks him again. **Also
   for a later text PR,
   after #351's build merges:** the paragraph of `PROJECT-RULES.md`
   on the planner, if its wording then needs the kind; line 168 and
   the version in the table of
   `docs/handoff/baseball-session-dispatch.md`, which still say the
   mod re-keys after a clear.
6b. **#359 (split from #358): done but for its text.** The
   find-out ran as `t359-webroute` and is closed out; its four facts
   are issues/359 issuecomment-7258041867 (the builder has no
   WebFetch tool; the subagent's fetches are judged by the builder
   session's rules; the request to a host no rule allows was
   refused, so nothing went to the advisory). Ben ruled by button in
   the manager's chat: allowed, with two conditions. The text is in
   Next 6a. The trial's first wave is closed out: 2 of #323's 10
   merged builder PRs.
6c. **#360 (medium, split from #358): a stopped builder's worktree
   stays locked. Ben's answer, by button in the planner's chat:
   measure, then decide** (issues/360 issuecomment-7258149230; it
   replaces text only, his earlier answer in the manager's chat).
   The find-out is issuecomment-7258121166: the lock is Claude
   Code's own, held while the session's process runs; `claude stop`
   kills the process and leaves it (about 20 of 24 closeouts where
   known); the host's own periodic sweep releases such a lock,
   timing not documented; 4 of 4 builders here whose process ended
   by itself carry no lock. **The measure** (the manager, on
   `t364-errline`, issuecomment-7258735807): locked at once and at
   about 1 minute after the stop, gone by itself at about 5 minutes.
   That fell between the two cases of Ben's answer, so the planner
   asked again. **Ben's answer, by button in the planner's chat:
   wait five minutes, counted over five closeouts**
   (issuecomment-7258810101). **Now, on the manager** (told
   2026-11-29): at the next five closeouts that need a stop, no
   unlock; the other steps first, the dry run again at about 5
   minutes, one line per closeout on #360 (if still locked, one more
   read at about 10 minutes, then the closeout as today). **Then:**
   gone at 5 minutes in all five: the wait becomes rule text in Next
   6a's PR, with what a manager does when a lock outlasts it, and
   the ticket closes with that PR. A lock outlasts 5 minutes in any
   of the five: the planner writes the medium brief on #360 for
   `closeout.py` to release a stale lock (reason exactly that
   builder's session, process gone; tests for a live process, a
   reused process id, another reason). No allow rule is proposed
   either way. **The count decided at its second closeout**
   (`t365-boardactions`, issuecomment-7259241987): the lock was
   still there at about 6 and about 10 minutes, and was unlocked by
   hand. **The brief is posted** (issuecomment-7259379668; medium,
   venv light, base `origin/main`): an apply run releases a lock
   only when its reason is exactly `claude session <name> (pid <n>)`
   for that worktree's own name, no process has that id, the check
   gave a clear answer, and every other check passes; it unlocks as
   the last step before the removal. A dry run and `--list` change
   nothing. The docstring, `dispatch.md` and the plugin's README
   follow in the same PR, which keeps Ben's word. **Dispatched on
   2026-11-29 as `t360-stalelock`,** on Ben's go in the manager's
   chat (issuecomment-7259404808). The timed waits have ended; the
   hand unlock stays until the build merges. **PR #375 merged as
   `0f12748` on 2026-11-29, on Ben's button in the manager's chat**
   (read on GitHub; #360 is closed). **The brief's
   gap, the planner's:** ADR-0020 still says the script never
   unlocks, and PR #375 rightly leaves `docs/adr/` alone; the
   planner's text PR corrects that item (issuecomment-7259696464).
6d. **#363 (medium): builders end their turn at the security-review
   skill. Ben's answer, by button in the planner's chat: both, in
   order** (issues/363 issuecomment-7258333936). The count: 16 of 37
   since 2026-11-23, on Opus and Sonnet alike, 0 of 5 before; it
   started with Claude Code 2.1.330; the text of #98 is in place in
   two files (the planner's read: issuecomment-7258270851). **Now,
   on the manager:** the next ten briefs carry the subagent line
   quoted in the answer, and its script counts stops and thin
   reports; and the stop check is built on the brief of
   issuecomment-7258334626 (medium, venv light, a new folder
   `hooks/builder-stop-check/`, on neither one-writer line; its PR
   keeps Ben's word; Ben's go is the manager's to ask). After the
   merge Ben adds one line by hand to each project's builders'
   settings file; the manager then checks at the first builder that
   a Stop hook runs in a background session (not documented).
   **Then:** the subagent line goes into `session-rules` and the
   role file only if at most 1 of the ten stops. For Next 6a's PR
   either way: a builder's row that shows `done` with no message is
   read by the manager at once. **PR #369 (the stop check) merged
   as `d49e138` on 2026-11-29, on Ben's word** (the manager's
   report; the merge is on `main`). Ben's hand steps (link the hook
   with `relink_live.ps1`, one `hooks` key in each of the three
   projects' builders' settings files) went to the manager as a
   ready Action on 2026-11-29, to be queued after its closeout
   pulls; at that time no file held a `hooks` key and the hook was
   not linked. The review's three advisories are **#373** (low, venv
   light, on neither one-writer line). **The reviewers' ticket
   read** (3 of 3 reviews strayed the same way): the planner's read
   is that the packet's limits name one more read, the packet's own
   ticket, as text in Next 6a's PR behind Ben's word (issues/363
   issuecomment-7259067509).
6e. **The boards (#357), round 2 as changed by Ben in the
   assistant's chat (its report, issues/357
   issuecomment-7258357173):** each project's sessions set up their
   own board through the script. **#365** (medium): `tools/board.py`
   gets actions for fields, views, a cleared cell and a board's
   facts, with two live tests; Ben's go is the manager's to ask.
   **#366** (low): the rule text on who writes a board, in Next 6a's
   PR, read by Ben first hand at its plan gate. **#365 merged as
   `e08795f` on 2026-11-29 (PR #370).** Its live test found two
   limits of the boards-only token: no view with a grouping, and no
   private repository's issue by node id. **Ben's answer, by button
   in the planner's chat: the token stays, and Ben sets Group by:
   Milestone by hand, once per board** (issues/357
   issuecomment-7259130338). **Board 4 is set up, and Ben ticked the
   grouping Action** (the manager's two comments on #357 of
   2026-11-29; the script's view read does not show a grouping, so
   the tick is its record). The Dugout Standard half of #323 comes onto
   board 4 by Ben's hand (that repository is private): the planner
   writes that Action once the Dugout Standard planner has named
   the issue. When #366 has also merged: one line to the Dugout
   Standard planner (its ticket 76 waits on both) and to the
   dynasty planner.
6f. **#364: done.** PR #367 merged on Green as `8b73d98` on
   2026-11-29.
6g. **PR #370 (#365, `tools/board.py`), head `3050e22` at this
   save:** two blocking findings upheld by the manager, so it is
   back with its builder (pull/370 issuecomment-7258937612). The
   planner reads it against its ticket when the manager asks. Its
   advisory F4 (the assistant's role file lists five board actions)
   is on #366 for Next 6a's PR.
6h. **Milestones: done on 2026-11-29, on Ben's button** (issues/357
   issuecomment-7259066383). A ticket's initiative is its
   milestone. Eight milestones, one on each open ticket: owner-queue,
   session-dispatch and rules, skills catalog, git-guardrails,
   threat model (#191, #192, #193, #201, #203), cost, machine move,
   boards. **Standing from now:** the planner sets a milestone on
   each ticket it files, and on a builder's ticket when it sets the
   tier. The sentence and board 4's two views (By initiative, No
   initiative) are on #366 (issuecomment-7259066799).
6i. **#371 (owner-led): commits carried Ben's personal address on a
   public repository.** Ben chose by button to fix both settings,
   and ticked the Action. **Done and closed on 2026-11-29:** the
   machine's global git setting holds the noreply address, and the
   first squash merge after the tick, `e08795f`, carries it as its
   author (issues/371 issuecomment-7259107035). Commits already
   pushed stay as they are. Left for a
   later button: the account's setting that refuses a command-line
   push under the personal address, once no builder holds a commit
   made under it.
6j. **#374 (low, held): the queue CLI accepts the template's literal
   Session placeholder** (PR #352's advisory F1). Lift the hold when
   PR #352 merges.
6k. **#376 (none, owner-led): two review passes for heavy code
   work, the second one cold, beside a document review and a
   bypass.** Handed over by the Dugout Standard planner on Ben's
   button there; the tools repository owns the shared rule. Eight
   open points are in the ticket's body. **The design session is
   open** (issues/376 issuecomment-7259958507): Ben confirmed the
   six-line reading of his words by button, so it is his and no
   longer a report. **The research, both planners' inputs and the
   planner's analysis are posted** (the findings: issues/376
   issuecomment-7260150572; Dugout Standard: issuecomment-7260259870;
   dynasty: issuecomment-7260586988; the analysis:
   issuecomment-7260737545). The two records together: 113 builder
   PRs, 30 with a blocking finding. **Point 3 is decided, Ben by
   button: floor plus line** (issuecomment-7260748356): two passes
   by default when the ticket's tier is high or the PR is 600 lines
   or more at re-proof; beyond that by a `Review:` line the planner
   sets, or by Ben's word; the manager can only add a pass; only Ben
   takes one away; a project's rules file may name more classes and
   never fewer; both numbers are first settings, counted again after
   the first ten two-pass PRs with their token cost, which the
   manager writes down from each reviewer run's own report. **Point
   4 is decided, Ben by button: Ben only, and the bypass drops the
   second pass only** (issuecomment-7260765570): for one named PR at
   its head; one review always stays; one line on the PR. **Point 7
   is prepared and not put:** the facts and three options are
   issuecomment-7260788404 (no builder PR here was text only in two
   weeks; 27 role-session PRs changed gate text with no review).
   **Now:** the button on point 7, then points 2, 6, 1, 5, 8, one at
   a time. For point 2, from the inputs: both passes can start
   together; the packet of both names the owner's decision the
   ticket serves; a bar on reading the PR's comments. For point 1:
   the manager rules each finding by a check against the code, never
   by overlap; one merged list of advisories. For point 8: a PR that
   is not the manager's to hold gets an advisory comment and a
   ticket only. **Then:** Revision 3 of
   ADR-0015, written from the answers at the plan gate; the
   planner's own PR for the ADR and
   `references/code-review.md`, with Ben's word. Count the cost on
   the first PRs run this way before the rule is standing. Today's
   one-reviewer rule stands until that merges. The Dugout Standard
   planner has the ticket's link; the three planners get the merge
   commit.
6l. **#378 (medium, lifted): `closeout.py` sweeps loose local
   branches of merged PRs.** Filed from the personal-assistant's
   report of 2026-11-29, counted again by the planner: 71 local
   branches, 61 held by no worktree, 54 of them the head of a merged
   PR, 59 not builders' branches, 18 added in the last week. **Ben's
   answer, by button in the planner's chat: the script sweeps them**
   (the answer and the brief: issues/378 issuecomment-7260117250).
   **The hold is lifted** (PR #375 merged; issues/378
   issuecomment-7260192225) and the manager is told; Ben's go for the
   dispatch is the manager's to ask. Its PR keeps Ben's
   word, and the first apply run is on his word. **The eight odd
   items are ruled: Ben, by button in the planner's chat, delete all
   eight** (the facts: issues/378 issuecomment-7260491700; the
   answer and the result: issuecomment-7260540501). None held work
   missing elsewhere. Five are gone by the planner's hand on that
   word, the stray worktree of `owner-queue-060` among them. The
   guard hook refused the forced delete of three
   (`t228-tools-manager-role`, `backup-230-6bbaecc`, `pr159`); they
   went to Ben as an Action, which he ticked at about 18:33Z; read
   back, all three are gone (issuecomment-7260702095). All eight
   are done. Remote branches were not touched. **Still owed, the planner's:**
   one sentence of rule text on where a worktree may be made, for
   Next 6a's PR.
6m. **#379 (none, owner-led): the machine's memory while the
   sessions run.** The personal-assistant's distilled report of
   2026-11-29, posted by the planner with what the planner checked
   (the builders' settings file allows no plugin tool; a local-scope
   plugin setting does not reach a builder's worktree). **Ben has
   chosen none of its options;** the assistant asks him in its chat.
   One finding on what the guard hooks cover is off the public page,
   in the second draft advisory (Reference, Advisory rule), on Ben's
   button. **Next:** when the assistant reports Ben's choice, record
   it on #379, read section J of the second draft advisory again
   and bring it up to date there, and ask the assistant for the new
   measurement. Nothing is built. **The assistant's
   second report is posted** (issues/379 issuecomment-7260573519): a
   snapshot at 18:27Z (about 1.1 GB a role session, 1.25 GB a
   builder, flat across model and effort) and three choices it
   reported as Ben's. **Ben confirmed them by button in the
   planner's chat and said to ticket now** (issuecomment-7260610181):
   that is #380 (Next 6n).
6n. **#380 (medium, held): a memory check before a builder starts.**
   Ben's three choices: a live check at dispatch with a rising floor
   per manager (first guesses 4, 5.5 and 7 GB available for its
   first, second and third builder; his word overrides a hold); a
   heavy line on the brief, one heavy builder at a time on the
   machine; standing sessions as a fixed reservation, trimmed by
   closing idle ones. **The find-out is posted** (issues/380
   issuecomment-7260642172): the script already reads every live
   row and the owner's list of projects before it makes anything; a
   memory read costs about 1 s; on today's three readings the first
   floors would hold most second builders. The planner's rulings
   there: the hold is decided on available memory alone, with
   paging and commit printed for tuning; standing sessions need no
   ledger. **Ben's answer, by button in the planner's chat: the
   script refuses, with an override switch that takes a reason.**
   **The brief is posted** (issuecomment-7260678626; medium, venv
   light, base `origin/main`), with the planner's ruling that a
   brief with no `Heavy:` line is read as not heavy. **Held behind
   PR #352** (same rule files): lift it when that merges and tell
   the manager, who asks Ben's go. From its merge on, every brief
   the planner writes carries a `Heavy:` line. Its PR keeps Ben's
   word; tell the other two planners when it opens, since it changes
   their dispatch too. The manager posts the figure read at each of
   the first ten dispatches; then one tune of the floors, by button.
   The assistant's two suggestions and what became of them are
   issuecomment-7260716877 (the race of two heavy dispatches at the
   same moment is a known limit, said in the README text).
6o. **#382 (medium, held): bring the baseball handoff up to date**
   (`docs/handoff/baseball-session-dispatch.md`, for SpunkyLlama).
   Filed on Ben's ask in the planner's chat on 2026-11-29 as a
   commitment, not started. Its last full update is 2026-11-12, at
   owner-queue 0.11.0. **Lift it when most of these have merged, or
   on Ben's word:** #111 (the Ask planner button, which Ben named as
   long waited for) with #334, #351's build, Next 6a's PR, #378,
   #380, #376's Revision 3. Then the planner writes the brief with
   the list of what merged since `1bbf198`.
7. **The one-writer line on the mod's file**
   (`plugins/owner-queue/hooks/register.tsx`), in order: #324
   (done), #111 (building), #334 (held; lift when #111's PR
   merges), #351's build, #262's mod half (held; lift when #351's PR
   merges; issues/262 issuecomment-7257001604), #350 (held), #185
   (check its three questions of 2026-11-14 before its brief), #343,
   #344, #347 (all held). The planner lifts each hold in its turn.
   Outside the line: #342 is done (PR #362 merged as `770bcb6` on
   2026-11-29, on Ben's button). **#346 (low, parse.ts) is lifted
   and ready to dispatch;** its body is the brief, and the manager
   is told (issues/346 issuecomment-7259766782). #340 is done: PR #361 merged as
   `82c753b` on 2026-11-29.
8. **Owed briefs:** #191's, #192's and #203's briefs cite ADR-0018
   and take #190's leftovers (issues/190 issuecomment-7244329463).
   The briefs of #51, #52 and #53 take the vendored skill updates
   with them (Ben chose Hold on #43). **A find-out that starts with
   the host's documentation cannot go to a builder here as the
   settings stand:** the builders' file allows one web host,
   `docs.github.com`, and the project has no profiles file. #233 and
   #264 are such tickets; before either is dispatched, Ben is asked
   by button (the planner reads, one allow rule, or the research
   profile), as for #220.
9. **2026-12-12, buttons to Ben:** (a) the trial line of #300 (low
   and haiku dispatch without a go since 2026-11-28): post the
   manager's count on #300 and ask whether it becomes standing, runs
   again or ends; (b) one `usage.py tags` run for #317 (PR #322),
   compared on #317 with #263's figures; (c) the re-measure of #262
   (PR #336 merged 2026-11-28) and, with it, model and effort per
   role (#258).
10. **#323** (owner-led): the wave manager trial in Dugout Standard:
    the first 10 merged builder PRs there, or 2026-12-31. Then one
    `usage.py` run on Ben's word, the figures on #323 and a button.
11. **Later Actions the planner writes:** #235 step 11 (remove the
    old folder; where the key file goes), after dynasty's prune and
    the Fabric clone check; #193's second ruleset, after #191 merges.
12. The draft advisory GHSA-27j5-qx96-v8w3 (full since 2026-11-29;
    the second one is GHSA-rmcm-hp7c-7x2x, and the manager and the
    dynasty planner are told): the dynasty planner's
    pointer is dynasty #564 issuecomment-7239843007; no date yet.
    PR #211 merged as `e9270b6` on 2026-11-29 and the dynasty planner
    was told the same day, and told on 2026-11-29 that #295's design
    is approved. Tell it again when #295's PR merges. No detail of an
    open gap goes on any public record.
13. The older list: the ADR index sentence; #167 (its PR changes
    `tools/reproof.py`, so it keeps Ben's word by #353's answer).

**Rules learned, kept.** A `tools/` ticket whose proof is pytest says
`venv: light`; a ticket whose proof is the plugin's own test command
says `venv: no`, unless its PR may change what the catalog lists, and
then it says `venv: light` (Ben, #349). A ruling that only narrows
what is written, in the safe direction, is the planner's; a choice
with two defensible answers is Ben's, by button. Two PRs that set the
same version number do not conflict in git: the second to merge still
takes main in and bumps again (the ruling on PR #352). **Ben,
2026-11-29, in the grill of #351:** a recommendation rests on a count,
not on what is already there; the simplest method that the evidence
carries wins. The planner counts before it recommends. **Ben,
2026-11-29, on #360:** before a design button the planner also looks
for the cause and for what the owner of the thing already does (the
host's documentation), and weighs each option for token cost,
quality and safety, with where they pull against each other. **A
lesson of 2026-11-29:** a comment's link is copied from the command's
output, never written from memory; one wrong link went to the
assistant and was corrected in the next message. **Two more of
2026-11-29:** a time in a record is read from the clock
(`date -u`), never estimated; one reading on #380 was posted 23
minutes late and corrected. And a local branch is deleted with the
unforced `git branch -d` first: the guard hook refuses the forced
form unless the tip is the head of a merged PR, and that refusal
is a hand step for Ben, not a thing to try again.

### Waiting

- On Ben: the Action Track the five set-up files in dotclaude (#217
  B6), Session: 7bdc81d9-a799-44f5-8a46-64aae3499c6b, sent to the
  manager for the queue; If tools-builder-manager is cleared or
  restarted, he invokes `session-dispatch` there again.
- Coming later for Ben: the buttons of #376 (points 7, 2, 6, 1, 5, 8);
  #379's plugin trim, which the assistant asks; the goes for #351 and
  #380; the Jan 4 buttons (#300, #262).
- On the manager: #289's timing table and #368's timings;
  the count of the ten briefs on #363 (7 of 10 at 2026-11-29).
- On the dynasty planner: its reads of PR #372 and of #351's PR.
- On the Dugout Standard planner: its view on who organises review,
  for #376, asked 2026-12-21.

### Peers

A peer is found by its title in the app's session list at the time of a
send (Ben's answer of 2026-11-29, issues/356 issuecomment-7259643554).
This file holds names only. A name missing from the agent list is not
proof that its session has ended (#356).

Open on 2026-12-20: tools-builder-manager, personal-assistant,
dff-planner, dff-builder-manager, dugout-standard-planner,
dugout-standard-builder-manager, recovery-and-research.

### Reads and checks due

- 2027-01-04: run `tools/usage.py tags --only manager` over 2026-12-21
  to 2027-01-04 and post the shares on #317 beside #263's; the same
  day, the trial's second count on #300 and Ben's button (#387 merged
  as `92f5501`).
- 2027-01-04: run `tools/usage.py ledger` and `compacts` over
  2026-12-21 to 2027-01-04; post on #262 beside #258's baseline (by
  role, split by model; clears, compacts and replies per role per
  day); then one button to Ben on model and effort per role.
- When #111's PR merges: lift #334.
- When #334's PR merges: #351's build is next; the manager asks Ben's
  go.
- When #351's PR merges: lift #262's mod half; send each planner and
  manager the one line its brief names; see whether the later text
  PR of Next 6a is needed.
- When PR #352 has merged: lift #353, and plan #212's PR (Next 6a).
- When #289 step 2's PR merges: lift #200.
- The next time a peer is missing from the agent list: try a send by
  its app id and post the result on #356.
- When #368's times are posted: Ben's button on the limit (a longer
  limit, shards in parallel, CI's pytest standing in by path).
- When #289's timing table is in and #295's PR has merged: rule the
  route on #289.
- When #360's builder has posted its plan, or the manager asks: read
  its answer on the process check, and later its PR, against the
  brief (Next 6c). When the ten briefs are counted on #363: see
  Next 6d.
- At the plan gate of Next 6a's PR: propose one PR or two. It now
  carries #212, #356, #358, #359, #366, sentences for #360 and #363,
  and the assistant's role file. For #356 it takes the
  live-lookup paragraph (issuecomment-7259643554), by Ben's button;
  propose the split there, so no item waits on an unrelated one. With #366's
  milestone sentence it weighs the two lines on maps and sub-issues
  (issues/357 issuecomment-7259561413).
- When #295's PR merges: tell the dynasty planner (Next 12).
- When #360's build has merged: the two sentences of Next 6a's PR
  on the closeout still stand; the hand step leaves the text; and
  the same PR brings ADR-0020's not-locked item in line with the
  script, with a dated line (issues/360 issuecomment-7259696464).
- When PR #372 merges: lift #334 (Next 7), send the assistant the
  new Featured list, and read whether PR #352 or #374 must bump
  again.
- When the manager's count of the ten briefs is on #363: write the
  subagent line into Next 6a's PR, or drop it.
- When a head of a one-writer line changes: send the assistant the
  new Featured list.
- Board 4 is set up and its grouping is ticked (Next 6e). The Dugout
  Standard half of #323 is that repository's issue 49 (issues/323
  issuecomment-7260288693), and Ben ticked its Action on 2026-11-29:
  done. When #366 has also merged, the one line to the Dugout
  Standard planner and the dynasty planner is still owed (Next 6e).
- **#376, the design session, at its next button: point 7.** Read
  issues/376 issuecomment-7260788404 first (today's rule, the counts
  and the three options the planner means to put); it replaces
  reading the rule files again. Then points 2, 6, 1, 5, 8, one
  button each, each recorded on #376 with the option as put. The
  planners' inputs to weigh are issues/376 issuecomment-7260259870
  (Dugout Standard) and issuecomment-7260586988 (dynasty); the
  analysis is issuecomment-7260737545.
- When the assistant reports Ben's choice on #379: record it there
  (Next 6m).
- At the plan gate of Next 6a's PR, one more button: what kind of
  queue entry a wave start is (issues/358 issuecomment-7260196237).
  Read `session-dispatch`, Before a dispatch, first.
- Done 2026-11-29: PR #352 merged as `f21d444`; #353, #374 and
  #380 are lifted. What follows from it: the plan gate of Next 6a's
  PR.
- The stop check's Action (#363) is in the queue file and ticked.
  What is left is the manager's: the check at its next builder that
  a Stop hook runs in a background session.
- At each new ticket: set its milestone (Next 6h).
- 2026-12-12: the buttons of Next 9.
- 2026-12-31 or Dugout Standard's tenth merged builder PR: #323.
- The planner's worktree for PR #341 (branch
  `docs/assistant-queue-183`) is removed by the manager's closeout
  after the merge, or on Ben's word. PR #355's worktree and branch
  were closed out by the manager on 2026-11-29 (its report).
- Dynasty #786: Ben asked the Tools planner on 2026-11-29 why two
  answered Decisions still showed. Both answers are on dynasty #786.
  The planner told Ben that no dynasty manager session was running;
  that was wrong (its session was open, its process down: #356), and
  Ben was told so the same day. Nothing more is the Tools planner's.

### Decided since the last merged state PR

- 2026-12-21, Ben by button in the planner's chat: #204's switch is
  redone before the first builder (issues/204 issuecomment-7913104430);
  done and checked the same day (issuecomment-7913489581).
- 2026-12-21: R3 filed as #385; Ben's go for its dispatch, by the
  manager's record on #385.
- 2026-12-21, Ben by button in the planner's chat: the no-go trial runs
  again (issues/300 issuecomment-7914573921); PR #387.
- 2026-12-21, Ben by button: #317's re-measure takes a new window,
  2026-12-21 to 2027-01-04 (issues/317 issuecomment-7914791072).
- 2026-12-21, Ben by button: #262's re-measure takes the same window
  (issues/262 issuecomment-7915005114).
- 2026-12-21, Ben by button: #376 point 7, option 3
  (issuecomment-7915792512); point 2, A (issuecomment-7915964317).
- 2026-12-21, Ben by button: #217 B6, the set-up files are tracked in
  dotclaude (issues/217 issuecomment-7915545188).

- 2026-12-20, Ben in the planner's chat: the CI of this repository moves
  to Python 3.15, so long as it causes no trouble on GitHub (R3; its
  ticket will be the record).
- 2026-12-20, Ben in the planner's chat: tools first, then dynasty; he
  approved the plan for bringing the managers back. He asked for a
  critical look at #204: the planner finds it still relevant and
  recommends it before the first builder (R4). He has not answered yet.
- 2026-11-29, Ben by button in the planner's chat: a PR that changes a
  project's re-proof script keeps Ben's merge word, in every project
  (#353).
- 2026-11-29, the planner's rulings on PR #352: its changed test
  fixtures are accepted; the pane's version lag stays until #262's
  mod half; #348 merges before it (pull/352 issuecomment-7256280898).
- 2026-11-29, Ben by button: the mod half of #262 is held and a
  find-out goes first (#354; issues/262 issuecomment-7256525179).
- 2026-11-29, Ben by button, twice (#349): a brief whose PR may change
  the catalog says `venv: light`; a builder with a venv checks the
  catalog by the allowed rebuild and `git diff CATALOG.md`; no
  settings change (issues/349 issuecomment-7256616738 and
  issuecomment-7256907934).
- 2026-11-29, Ben by button, round two of #351's grill: the way in is
  the start line with `/owner role <name>` as fallback; the ended
  session's record is found by the claim; the transcript's first line
  is not read (issues/351 issuecomment-7256674098). The planner's
  ruling with it: `enroll` keeps a known role (issues/354
  issuecomment-7256653378).
- 2026-11-29, Ben by button, round three (issues/351
  issuecomment-7256995875): the mod matches a start line by its shape
  and reads the role's kind; one command, `/owner role <kind>`; three
  kinds, with the assistant in and the consultant out, on a count of
  sessions; the claim replaces the re-key inside one process, and
  #225 and #345 close with the claim's PR.
- 2026-11-29, Ben by button in the manager's chat, by the manager's
  comment: #111 is dispatched right after PR #348 (issues/111
  issuecomment-7256888190). The planner's ruling with it: #111 builds
  `/owner role planner` (issuecomment-7256996684), and the order on
  the mod's file is Next 7.
- 2026-11-29: the short form of the preferences file is adopted
  (issues/258 issuecomment-7256343386).
- 2026-11-29: PR #355 merged as `89076d2` on Ben's word in the
  manager's chat (the manager's report; the merge is on `main`).
- 2026-11-29, Ben by button, twice (#220): the planner does the read
  in place of a builder; the plugins stay on the folder path, and
  #220 is closed (issues/220 issuecomment-7257430952 and
  issuecomment-7257512890). The folder variable is documented from
  version 2.1.280.
- 2026-11-29, the planner's ruling: the order on the hook's file
  (issues/295 issuecomment-7257522316); #200 is held.
- 2026-11-29, Ben by button in the manager's chat, by the manager's
  comment: for #295 the manager relays the advisory's rows to the
  builder, and its tests may hold the inputs (issues/295
  issuecomment-7257685576).
- 2026-11-29: #356 filed from the dynasty planner's finding (a peer
  missing from the agent list is not proof that its session ended).
- 2026-11-29, the planner's ruling: #358 is `Tier: low` and keeps
  three text findings for the planner's text PR; two find-outs are
  split off as #359 and #360 (issues/358 issuecomment-7257972517).
- 2026-11-29, Ben by button in the manager's chat, by the manager's
  comment: #295's design is approved as posted, with Option 1, and
  one more class is added to the ticket (issues/295
  issuecomment-7257949311).
- 2026-11-29, the personal-assistant's report of Ben's buttons in
  its chat, posted by the planner as a report: the boards and
  Featured (issues/357 issuecomment-7257979123).
- 2026-11-29, Ben by button in the manager's chat, by the manager's
  comment: the `web-fetch` subagent is an allowed route, with two
  conditions (issues/359 issuecomment-7258054000).
- 2026-11-29, Ben by button in the planner's chat, twice (#360):
  first, find out more and weigh token cost, quality and safety;
  then, on the find-out, measure one closeout and decide by it
  (issues/360 issuecomment-7258149230).

- 2026-11-29, Ben by button in the planner's chat (#363): both, in
  order: the subagent line in the next ten briefs, and a stop check
  in code (issues/363 issuecomment-7258333936).
- 2026-11-29, the planner's ruling: #364 is `Tier: low`.
- 2026-11-29, the personal-assistant's report of Ben's changed plan
  for the boards, posted by the planner as a report (issues/357
  issuecomment-7258357173); #365 and #366 filed from it.

- 2026-11-29, Ben by button in the manager's chat, by the manager's
  comment on PR #348: for that PR only, CI's pytest stands in for
  the script's pytest item; the limit gets its own ticket (#368).
  Also by the manager's report: Ben's go for #363's stop check and
  for #365, both dispatched.

- 2026-11-29, the planner's ruling on #289 step 1's finding
  (issues/289 issuecomment-7258695744).
- 2026-11-29, by the manager's report: PR #367 (#364) merged as
  `8b73d98`; Ben's go for #368; Ben's button that the manager runs
  #289's timings.
- 2026-11-29, the planner's ruling on PR #352: the pane's `VERSION`
  does not block the merge, #111's PR carries the bump, and the
  planner's read holds at `3e11979` (pull/352
  issuecomment-7258779062).
- 2026-11-29, Ben by button in the planner's chat (#360): wait five
  minutes, counted over five closeouts; the build only if a lock
  outlasts the wait (issues/360 issuecomment-7258810101).
- 2026-11-29, Ben by button in the planner's chat (#371): fix both
  settings, the account's and the machine's, so commits carry the
  noreply address.
- 2026-11-29, Ben by button in the planner's chat (#357): milestones
  now, by the planner's regroup (issues/357
  issuecomment-7259066383).
- 2026-11-29, by the manager's report: PR #369 merged as `d49e138`
  on Ben's word in the manager's chat.
- 2026-11-29, the planner's rulings: #373 and #374 are `Tier: low`,
  #374 held behind PR #352; the reviewers' ticket read is proposed
  as text and not ruled (issues/363 issuecomment-7259067509).
- 2026-11-29: #371 closed, both settings confirmed (issues/371
  issuecomment-7259107035). PR #370 (#365) merged as `e08795f`, by
  the merge on `main`.
- 2026-11-29, Ben by button in the planner's chat (#357): the boards
  token stays as it is, and Ben sets the one grouping per board by
  hand (issues/357 issuecomment-7259130338).
- 2026-11-29: the medium brief for #360 is posted (issues/360
  issuecomment-7259379668), and the manager dispatched it as
  `t360-stalelock` on Ben's go (issuecomment-7259404808).
- 2026-11-29, Ben by two buttons in the planner's chat (#356): the
  rule text on finding a peer lands with the planner's text PR, not
  in a PR of its own (issues/356 issuecomment-7259579694); and a
  peer is found by live lookup in the app's session list, with no
  address kept in a state file and no registry in the mod
  (issuecomment-7259643554).
- 2026-11-29: the cause of a role session's process ending is the
  app's eviction under memory pressure, by the assistant's report,
  two log lines checked by the planner (issues/356
  issuecomment-7259671388). The rule text is unchanged by it.
- 2026-11-29: PR #362 (#342) merged as `770bcb6`; #346's hold is
  lifted (issues/346 issuecomment-7259766782). PR #375's review
  found one blocking finding, sent to its builder by the manager.
- 2026-11-29: #376 filed from the Dugout Standard planner's
  hand-over (two review passes; `Tier: none`, owner-led). Ben by
  button in the planner's chat: its design session runs first after
  a clear of the planner's session.
- 2026-11-29, the assistant's report of Ben's button in its chat:
  a ticket filed from a map is linked as that map's sub-issue; no
  map is invented; the milestone stays (issues/357
  issuecomment-7259561413).
- 2026-11-29, Ben by button in the planner's chat (#376): the
  six-line reading of his words on the two review passes is right.
  On point 3 he decided nothing and asked for research, the
  planners' input and a critical analysis first (issues/376
  issuecomment-7259958507).
- 2026-11-29, Ben by button in the planner's chat (#378):
  `closeout.py` sweeps the loose branches of merged PRs; the
  planner's ruling with it: `Tier: medium`, held behind PR #375
  (issues/378 issuecomment-7260117250).
- 2026-11-29: PR #375 (#360) merged as `0f12748` on Ben's button in
  the manager's chat, by the manager's report and the merge on
  `main`; #378's hold is lifted. The stop hook ran in a builder's
  background session, by the manager's report (issues/363
  issuecomment-7260075935).
- 2026-11-29, Ben by button in the planner's chat (#379): the first
  draft advisory is full, and a second one holds new details of an
  open gap from now on (issues/379, the planner's comment of that
  day). #379 itself is the assistant's report, posted as a report.
- 2026-11-29: Ben ticked the Action that puts the Dugout Standard
  half of #323 on board 4 (issues/323 issuecomment-7260311491; the
  manager's read-back is the comment after it).
- 2026-11-29: the Dugout Standard planner's report of Ben's note on
  a wave start raised as an Action, posted as a report and kept for
  the planner's text PR (issues/358 issuecomment-7260196237).
- 2026-11-29, Ben by button in the planner's chat (#378): the seven
  odd local branches and the stray worktree of `owner-queue-060` are
  deleted. Five done by the planner; three refused by the guard hook
  and left to Ben's hand as an Action (issues/378
  issuecomment-7260540501).
- 2026-11-29, Ben by button in the planner's chat (#379): the
  assistant's three reported choices on memory at dispatch are his,
  ticketed now as #380 (issues/379 issuecomment-7260610181).
- 2026-11-29, Ben by button in the planner's chat (#380): the
  dispatch script refuses below the floor, with an override switch
  that takes a reason and is passed only on his word; the brief is
  with it (issues/380 issuecomment-7260678626).
- 2026-11-29: Ben ticked the Action for the three leftover branches
  (#378); read back, they are gone (issues/378
  issuecomment-7260702095).
- 2026-11-29, Ben in the planner's chat: a ticket now for the
  update of the baseball handoff, not started; it is #382.
- 2026-11-29, Ben by button in the planner's chat (#376, point 3):
  floor plus line (issues/376 issuecomment-7260748356).
- 2026-11-29, Ben by button in the planner's chat (#376, point 4):
  the bypass is Ben's only and drops the second pass only
  (issues/376 issuecomment-7260765570).
- 2026-11-29: PR #352 merged as `f21d444` on Ben's word in the
  manager's chat (read on GitHub); the planner lifted #353, #374
  and #380, one comment on each.
- 2026-11-29, Ben by button in the planner's chat (#376): keep
  waiting for the dynasty planner's comment before the analysis
  (issues/376 issuecomment-7260610791).

## Reference

### Role

- **Tools-central-planner**, the standing planner for
  `benjamininja/skills-plugins-hooks-agents` (since 2026-11-07). Call the
  owner **Ben** or "the owner", and this session **Claude**, never "you"
  or "I".
- Answers for: tickets, tiers, `Profile:` lines and briefs here; rulings
  on findings and on builder PRs when the manager asks; gaps in the
  session-dispatch plugin and this repo; `PROJECT-RULES.md`, the
  `session-rules` text and ADR-0018; the baseball handoff doc.
- Also the owner-queue mod, since 2026-11-24 (#137
  issuecomment-7132702847). Never builds,
  never dispatches, never writes a settings file or `.claude/dispatch.json`.
- **Peers** (address by name from ListAgents): Tools-builder-manager
  (dispatches, re-proves, merges and writes this repo's queue);
  dff-central-builder-manager and dff-central-planner (dynasty);
  personal-assistant (reports only, never Ben's approval). The
  supabase-consultant-dispatch session is retired (#247) and waits for
  its archive.

### Working rules

- **Every question to Ben goes through a button**, with summary, pros,
  cons, then the recommendation above it. A ready item gets a button that
  turn; an open item goes to Tools-builder-manager as a ready queue
  entry; never a prose list.
- **Second look, then a SWOT** before a rule or ADR question (Ben,
  2026-11-14).
- **A new ticket needs Ben's go before dispatch.** Record the go on the
  ticket; relay it word for word.
- **"Approve" is not "merge"**: ask whether the manager may merge on
  Green. The manager asks Ben again in its own chat for every PR.
- **After every merge** the manager pulls both checkouts. Check the heads
  by reading each checkout's `.git/refs/heads/main`.
- **Advisory rule:** an unrefused command form goes only in the draft
  advisory GHSA-27j5-qx96-v8w3, and the public ticket gets a pointer. Read
  it fresh before each write:
  `gh api repos/benjamininja/skills-plugins-hooks-agents/security-advisories/GHSA-27j5-qx96-v8w3 --jq .description`.
  The limit is 65,535 characters. **That advisory is full since
  2026-11-29** (65,514 characters) and takes no more text. **New
  details go in the second draft advisory, GHSA-rmcm-hp7c-7x2x,**
  made that day on Ben's button (issues/379, the planner's comment);
  read it the same way, by its own id, and write the whole text back.
  Its section J is the finding of #379.
- **Briefs:** nothing under `.claude/` in a builder brief. The proof line
  `pre-commit run --from-ref origin/main --to-ref HEAD` is the manager's,
  at re-proof.
- **Planner PRs** come from the worktree whose first branch was
  `t112-closeout-pulls` (`C:\source\Github\skills-plugins-hooks-agents`
  is the main checkout). Use a fresh branch from `origin/main`, then
  switch back to `docs/planner-state-1114c`. Run one plain git command
  per call. Body text goes in a file made with Write. Commit with
  `git -c user.email=38588919+benjamininja@users.noreply.github.com commit -F <file>`.
  Run `/security-review` on the committed diff before the PR.
- **pytest** runs with this repo's own `.venv` in the main checkout, in
  the background (about 20 minutes). Skip it for a text-only change while
  the manager needs a quiet machine, and say so on the PR.
  `tools/build_catalog.py` leaves a line-ending-only change in
  `CATALOG.md`: check it with `git diff --ignore-cr-at-eol` and drop it.
- **ADR numbers:** 0016 is in PR #184, 0017 is #168's builder's, 0018 is
  in PR #205, 0019 is in PR #249, 0020 is #250's builder's. The next free
  number is 0021.
- **The clear boundary** (`session-rules`): close the step, record, then
  state-back on this branch, then memory, then the hand-over last: what
  Ben types, each in its own code block (step 5 of the prep). No reset
  prompt file is kept (Ben, 2026-11-28, #262).
- `GEMINI.md` and `.agents/` belong to Ben's Gemini session; leave them.

### Gaps (not yet ticketed)

- An Action that ends in an app restart needs a quiet moment from every
  desktop session, asked by one session (#195); a candidate for #212.
- The three settings templates lag the real files (advisory I6). The
  builders' template has no fetch allow rule.
- A project with a database server needs a server-level deny rule in its
  builders' settings: without one, a builder is offered the server's
  tools (#247 issuecomment-7103503667). The plugin's builders template
  and setup guide do not say so. The same holds for a plugin's server
  that is not signed in: its sign-in tools are still offered
  (issuecomment-7103639275).
- Root preferences hold a caution, marked as the agent's own, against
  a junction inside a worktree. #250's tests now prove the hazard for
  the git on this machine; the line can say so at the next root-memory
  change (a private-repository PR, on Ben's word).
- Tracked `.claude/agents` files are deleted from the folder in some
  old worktrees in both projects; which tool did it is not known (#250
  issuecomment-7104579581, finding 3).
- `session-dispatch`'s `references/manager.md`, "Its own merges",
  deletes the manager's own or the planner's merged PR branch once
  `git cherry` shows nothing missing. `git cherry` compares commit by
  commit, so after a squash of several commits it still lists them and
  the test never passes. Reported by #250's builder
  (issuecomment-7104691933); the planner read the line and has not
  tested it. The fitting test is the closeout script's merged test, so
  the text change waits for PR #252 to merge.
- The hook README's layered-defense note names only the `main` ruleset;
  the fix sentence goes in #215's brief.
- The Tools planner has no role file; its read list goes into
  `PROJECT-RULES.md` with PR #210.
- #140 F11: a `-C` path is final even when it can't be resolved.
- The re-key text in `parking.md` stays until #188 finding 1 is live.
- To confirm in #191's first finding: whether an App with contents and PR
  write access can merge, and whether the API gives a body's last editor.
- The dynasty pipeline's App merges its own PR; dff-central-planner lists
  its limits.

### Lessons

- Read what the code does today before putting design options to Ben,
  and ask what a word of his means before building options on it. For
  "auto-close" the planner offered three ways to hide or remove an
  entry; Ben meant the entry collapsing, and the closed row already
  showed the staged choice (#137, #257, 2026-11-24).
- Before filing a ticket or planning a PR, search open issues and PRs
  for the same file. #245 and a planned PR duplicated #237, #239 and
  #241 (2026-11-22).
- Never `cd` into another repository in a shell call: the session is
  re-rooted there and cannot re-enter this worktree with EnterWorktree.
  Read another repository with `git -C` or with absolute paths. If it
  happens, `cd` back to the worktree's full path.
- A builder cannot write under `.claude/`, so a project's agent file or
  rules file is never a builder ticket: it is that project's planner's
  PR, or text queued for Ben (#247, dynasty PR #653).
- On a design question that touches safety or trust, Ben wants a second,
  critical pass before the recommendation: read the files line by line,
  check the claim against the ADRs, and say what changed (#247: the
  spoofable dispatch name, and "a tools line is a guard, not a limit").

- Address sessions by name; check checkouts and queue files before
  relaying a claim about them. A peer's finding is a report to check.
- Read a PR's comments before asking for its approval. An approval
  covers one head. Check `origin/main` before naming a merge commit.
- Start a safety rule from an allowlist; put the hard stop on the server.
  A limit is enforced outside the session; the rest are guards
  (ADR-0018). A personal token is its owner, to GitHub.
- A proof an agent may not run is the owner's step.
- Rate risk as likelihood times impact.
- A queue entry's Session line must name a session that will wake. Read
  the queue file at every start and after each wait.
- An allow rule must match the command actually run; a chained line
  never matches. The worktree session counts the word git in a path.
- A step called small may hide the hazard. Check what version actually
  runs, and that a file is loaded, before designing on it.
- On a public repo, check who wrote a ticket's text. A public ticket gets
  a pointer, never the open form: edit history keeps every revision.
- A date only a session remembers is missed: put the trigger on the
  server.
- "Done" or a ticked Action without output is checked in the files
  before it is recorded. Ask for missing output by button, with the
  commands shown.
- An Action's check step says what the screen shows on a pass and on a
  fail, and gives the folder as a full path. Ben ran the #247 session
  check, could not tell whether its output was a pass, and asked for
  help (2026-11-23).
- Check a gap's premise before offering its fix. The planner offered
  Ben a deny-rule line for PR #227 unchecked; the document excludes
  settings content and the settings file is tracked in the private
  repository. The PR's real fault was stale paths (2026-11-23).
- An unmerged PR written before a move or a role change goes stale
  without a conflict: read its text again before its turn (#227, #184).
- Git reads a changed file size as a change without comparing content.
  A file rewritten with other line endings stays flagged in
  `git status` with an empty diff until git records its size again
  (`git add`, `git restore`). Test a line-ending fix on a file checked
  out after the fix (#254).
- This session's guard refuses `git -C` into any other worktree of this
  repository, not only the main checkout. A claim about another
  worktree is checked in the planner's own, or recorded as the
  reporter's.
- A proof step that leaves a worktree not clean defeats closeout: check
  what each proof command leaves behind (#250, #254).
- An Action that says "replace line N" quotes what line N holds now.
  "Restarted" means the app quit fully, tray included. Leave "Undo:"
  lines out of the steps.
- Messages cross near a clear: after a peer's clear, send one message
  repeating what was owed, with links.
- A relayed answer of Ben's is confirmed before it is recorded. A
  question states its premise and the alternatives first.
- A hand-over is stale once the session works on: after the prep, any
  further work repeats the state-back and the hand-over message.
- Plan mode stops a clear prep: put the prep in the plan.
- A merge commit takes the default author: pass the noreply email on
  `git merge` too.
- Worktrees share branch refs; only `HEAD` is per worktree.
  `/security-review` sees only commits. A worktree session can't
  `git -C` the main checkout.
- A stacked state file grows without bound: 26 blocks reached 69 KB
  (#243). Rewrite Current in place.
- dotclaude changes go by branch and PR: the guard hook refuses a push
  to its `main`. The hook checks merged PRs only in the session's own
  repo, so it refuses a local delete of a merged dotclaude branch.
