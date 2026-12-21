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

Last state-back: 2026-12-21, End of Day clear prep on Ben's word.
Read "After the rebuild" under Next first: it overrides the older items.

## Current

### Saved

2026-12-21T16:30Z, End of Day clear prep on Ben's word ("prepare for
end of day ... lossless clear preparation"; "make sure that
everything's not just local"), by session
e3bd3d85-94b4-4c3f-abcb-f794077fbced. Compacts since the last clear: 0.
A clear is due twice over: End of Day, and PR #394 changed
`session-rules`. **Sizes at this save** (the budget of PR #397 is 300
lines / 18,000 bytes, Decided included): the Current block is 485
lines, 27,700 bytes, of them 247 lines in Decided; the read list is
about 64,300 bytes (preferences 8,182, `CLAUDE.md` 6,055,
`PROJECT-RULES.md` 16,330, the queue file 5,996, this block).
**Over budget because of Decided:** without it the block is about 238
lines. The state PR #383 must merge to empty it (Next, first item).

**The machine was rebuilt on 2026-12-18.** Session ids, worktrees and
queue entries from before then are gone. `main` is at `9033610` (PR
#394 merged on 2026-12-21; both checkouts pulled by the manager).

**First thing after the clear:** tell the manager PR #397 is open and
asks one document review, then Ben's merge word (the manager prepared
for its clear before #397 opened, so it has not been told). Then ask
the state PR #383's merge.

### Next

**After the rebuild (2026-12-20 on).** These come first; the older
items below stand as of 2026-11-29 and are read through them.

- **State PR #383** (draft, the planner's state since 2026-11-25):
  mark it ready, take `main` in on the state branch (`git merge
  origin/main`, noreply email), and ask the manager for Ben's merge
  word. Its merge empties Decided, which brings this block under
  budget.
- **PR #397** (closes #391 and #393, refs #390), head `ef933c0`: the
  plan gate passed, four buttons (issues/391 issuecomment-7918435306).
  Next, the manager's: one document review, the planner answers it,
  the manager rules; then Ben's merge word. When it merges: the three
  planners and the managers get the merge commit; tell the
  personal-assistant its weekly sweep starts (#396); trim this block to
  budget at the next clear and post the sizes on #390.
- **#395 (low, held behind PR #372):** the mod's context trigger to
  200,000. Lift the hold when #372 merges; dispatch keeps Ben's go.
- **#396 (none):** the weekly sweep's record. The planner posts the
  assistant's counts there; a baseline up two weeks running goes to
  Ben by button.
- **R5, the manager's:** PR #372 (#111), builder `t111-askplanner` on
  Ben's go, may run overnight (main merged locally, not yet pushed, at
  the manager's last read). Merge words are Ben's in the manager's
  chat. Next for the planner: plan #295 again once #372 is in.
- **#217, the stale-copy gap after B6** (B6 done: dotclaude PR 18,
  `d81741c`, checked; issues/217 issuecomment-7918890442): the three
  copies in dotclaude go stale when the tools repo's files change. Ben
  by button: add the check to PR #397 (issues/217
  issuecomment-7918939471); it is on the PR at `ef933c0`. The gap
  closes when #397 merges.
- **#376 (owner-led):** Revision 3 is on main (PR #394, `9033610`).
  The manager counts each reviewer run's tokens; after the first ten
  two-pass PRs, and the first ten role PRs reviewed, the planner posts
  the counts on #376 and asks Ben again. The three planners have the
  merge commit.
- **#388 (medium, skills catalog):** vendor the `intent` plugin for
  Dugout Standard. Dispatch keeps Ben's go.
- **#389 (low):** `closeout.py --branches` also sweeps GitHub branches
  of merged PRs, and builder PRs merge with `--delete-branch`. Dispatch
  keeps Ben's go (gate text); the first real delete run is the
  manager's, on Ben's word after the merge.

**Older items, as of 2026-11-29, still open.**

1. **#111, PR #372 (high):** see R5. Brief issues/111
   issuecomment-7255701228 and issuecomment-7256996684. It keeps Ben's
   word and carries the pane's `VERSION` bump (pull/352
   issuecomment-7258779062). The planner reads it when the manager asks.
2. **#351's build (high): the way in and the claim.** Brief issues/351
   issuecomment-7256996313 (Ben's round three: issuecomment-7256995875).
   Its PR closes #351, #354, #225 and #345. After the PRs for #111 and
   #334; Ben's go is the manager's to ask.
3. **#368 (medium): `reproof.py`'s pytest item hits its 5400 s
   limit.** Ben's go is on it; the manager dispatches once at most two
   builders are testing, after #289's timings (issuecomment-7258669765):
   a find-out, Ben's button, then the build, before #167 (same file).
4. **The one-writer line on the hook's file**
   (`hooks/git-guardrails/block-dangerous-git.sh`; issues/295
   issuecomment-7257522316): #295 (design approved,
   issuecomment-7257949311; planned again after #372), #289 step 2,
   #200 (held), #213, #215. #289 step 1 is ruled (issues/289
   issuecomment-7258695744); its route waits (Reads).
5. **6a, the planner's next text PR** (`parking.md`, `session-rules`;
   plan gate with Ben first). It closes #212, #356, #358 and #359 and
   carries: #358's three text findings (issues/358
   issuecomment-7257972517, issuecomment-7257999081); #356's live-lookup
   paragraph (issuecomment-7259643554); #359's `web-fetch` route
   (issuecomment-7258054000); #360's two closeout sentences and
   ADR-0020's not-locked item (issues/360 issuecomment-7259696464);
   #363's `done` row with no message and the reviewers' ticket read
   (issuecomment-7259067509); #366's rule text, its milestone sentence
   (issuecomment-7259066799), PR #370's F4 and the lines on maps and
   sub-issues (issues/357 issuecomment-7259561413); the assistant's
   role file, line 193, three boards (issuecomment-7258082335); PR
   #381's F1 (the Closeout text and a Never line follow Ben's sweep,
   read by Ben) and F6 (ADR-0020's `--list` line) (pull/381
   issuecomment-7260809604), and one sentence on where a worktree may
   be made (#378). At the plan gate, also: one PR or two; a standing
   `PROJECT-RULES.md` line for hook tickets whose detail is in the
   draft advisory (issues/295 issuecomment-7257685576; saves the
   buttons of #200, #213, #215); the kind of queue entry a wave start
   is (issues/358 issuecomment-7260196237; read `session-dispatch`,
   Before a dispatch, first). After #351's build: `PROJECT-RULES.md`'s
   planner paragraph, if it needs the kind.
6. **Lifted, the manager's to dispatch:** #353 (low;
   issuecomment-7260976258), #374 (low; issuecomment-7260977089), #373
   (low, PR #369's three advisories), #380 (item 7).
7. **#380 (medium): a memory check before a builder starts.** Brief
   issues/380 issuecomment-7260678626; Ben's go is the manager's to ask;
   its PR keeps Ben's word. When it opens, tell the other two planners.
   From its merge on, every brief carries a `Heavy:` line; the manager
   posts the figure at the first ten dispatches, then one tune by button.
8. **#363 (medium):** the stop check (PR #369) runs after the rebuild
   (issues/363 issuecomment-7912707266). The manager's count of the ten
   briefs (7 of 10 at 2026-11-29) decides the subagent line: in only if
   at most 1 of the ten stops (issuecomment-7258333936).
9. **#357, boards:** board 4 is set up and grouped. When #366 has
   merged: one line to the Dugout Standard planner (its ticket 76) and
   to the dynasty planner. **Standing:** the planner sets a milestone on
   each ticket it files, and on a builder's ticket when it sets the tier
   (issues/357 issuecomment-7259066383).
10. **#379 (owner-led): the machine's memory.** Ben has chosen none of
    its plugin-trim options; the assistant asks him. When it reports:
    record it on #379, bring section J of the second draft advisory up
    to date, and ask the assistant for a new measurement.
11. **#382 (medium, held): the baseball handoff.** Lift it when most of
    these have merged, or on Ben's word: #111 with #334, #351's build,
    6a's PR, #380, #376's Revision 3. Then the brief lists what merged
    since `1bbf198`, with line 168 and the table's version (the mod
    re-keys after a clear).
12. **The one-writer line on the mod's file**
    (`plugins/owner-queue/hooks/register.tsx`), in order: #111 (PR
    #372), #334 (held), #351's build, #262's mod half (held; lift when
    #351's PR merges, issues/262 issuecomment-7257001604; its trigger
    now follows #391), #350 (held), #185 (check its three questions of
    2026-11-14 before its brief), #343, #344, #347 (held).
13. **Owed briefs:** #191, #192 and #203 cite ADR-0018 and take #190's
    leftovers (issues/190 issuecomment-7244329463); #51, #52 and #53
    take the vendored skill updates (Ben chose Hold on #43). A find-out
    that starts with the host's documentation (#233, #264) needs Ben's
    button first: the builders' file allows one web host,
    `docs.github.com`.
14. **#323 (owner-led):** the wave manager trial in Dugout Standard, to
    its tenth merged builder PR or 2026-12-31. Then one `usage.py` run
    on Ben's word, the figures on #323 and a button.
15. **Later Actions the planner writes:** #235 step 11 (remove the old
    folder; where the key file goes), after dynasty's prune and the
    Fabric clone check; #193's second ruleset, after #191 merges. A
    later button on #371: the account's setting that refuses a push
    under the personal address, once no builder holds a commit made
    under it (issues/371 issuecomment-7259107035).
16. **The draft advisories:** GHSA-27j5-qx96-v8w3 is full; new detail
    goes in GHSA-rmcm-hp7c-7x2x. The dynasty planner's pointer is
    dynasty #564 issuecomment-7239843007; no date yet. No detail of an
    open gap goes on a public record.
17. The ADR index sentence; #167 (it changes `tools/reproof.py`, so it
    keeps Ben's word).

**Rules learned, kept.** A ruling that only narrows what is written, in
the safe direction, is the planner's; a choice with two defensible
answers is Ben's, by button. Two PRs that set the same version do not
conflict in git: the second to merge bumps again (PR #352). A
recommendation rests on a count, and a design button on the cause and
three lenses (Ben, #351, #360; the memory index). A link is copied from
the command's output; a time is read from `date -u`. A local branch is
deleted with `git branch -d` first; the hook's refusal of the forced
form is a hand step for Ben. A `tools/` ticket proved by pytest says
`venv: light`; one proved by the plugin's own test command says
`venv: no`, unless its PR may change the catalog (Ben, #349).

### Waiting

- On Ben, one Action in the queue file, unticked at this save,
  with Session: e3bd3d85-94b4-4c3f-abcb-f794077fbced. After the clear,
  send the manager the new id to re-key it. Its content is on its
  ticket: Check the dynasty bot reads GitHub with its new token (#204,
  by `/cap`); the two ticked Actions (300K backstop, dotclaude B6, both
  checked done) leave the file at the manager's next state-back.
- If tools-builder-manager is cleared or restarted, Ben invokes
  `session-dispatch` there again.
- Coming for Ben: his merge word on PR #397, after its document
  review; the state PR #383's merge word; #379's plugin trim, which the
  assistant asks; the goes for #351, #380, #388, #389 and #395, and
  #389's first delete run; the 2027-01-04 buttons (#300, #262).
- On the manager: PR #397's document review; PR #372's builder (main
  merged locally, push asked); `main`'s CI at `9033610`, unread at its
  last save; #289's timing table and #368's timings; the count of the
  ten briefs on #363. The worktree `trial-again-300` (PR #387 merged) is
  left for the manager's closeout or Ben's word.
- On the dynasty planner: its reads of PR #372 and of #351's PR.
- End of Day relayed at 16:30Z, Ben's words quoted, to dff-builder-manager,
  dugout-standard-app-manager and dugout-standard-docs-manager; the tools
  manager was prepared already (state `d8b526e`).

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
- 2027-01-04: also the 200K trigger of #391, from the same run.
- When PR #372 merges: lift #334 and #395, plan #295 again, send the assistant
  the new Featured list, and read whether #374's PR must bump again.
- When #334's PR merges: #351's build is next; the manager asks Ben's
  go.
- When #351's PR merges: lift #262's mod half; send each planner and
  manager the one line its brief names.
- When #289 step 2's PR merges: lift #200.
- When #289's timing table is in and #295's PR has merged: rule the
  route on #289.
- When #295's PR merges: tell the dynasty planner (Next 16).
- When #368's times are posted: Ben's button on the limit.
- When the manager's count of the ten briefs is on #363: write the
  subagent line into 6a's PR, or drop it.
- When a head of a one-writer line changes: send the assistant the new
  Featured list.
- The next time a peer is missing from the agent list: try a send by
  its app id and post the result on #356.
- 2026-12-31 or Dugout Standard's tenth merged builder PR: #323.

### Decided since the last merged state PR

- 2026-12-21, Ben by four buttons in the planner's chat: the plan gate
  of the #391/#390/#393 text PR passed: Decided counts toward the
  budgets, #391 point 4 left out, the start-up context read by the
  weekly sweep, the plan approved (issues/391 issuecomment-7918435306);
  PR #397 opened; #395 and #396 filed.
- 2026-12-21, Ben by button in the planner's chat (#217): the weekly
  sweep compares root's set-up copies with their sources, added to PR
  #397 at `ef933c0` (issues/217 issuecomment-7918939471). B6 done
  (dotclaude PR 18, `d81741c`).
- 2026-12-21: PR #394 (#376) merged as `9033610` on Ben's word in the
  manager's chat (the manager's report).
- 2026-12-21, the planner: #393 is low, carried in the #390/#391 text
  PR; the `--json` refusal is Dugout-Standard-App's to find
  (issues/393 issuecomment-7917914385). PR #394 opened for #376.
- 2026-12-21, the planner: PR #394's F1-F5 accepted and fixed at
  `66408ef`; gate text in `tools-code-review` now includes `docs/adr/`,
  `.github/workflows/` and `PROJECT-RULES.md`, per Ben's wording of
  point 7 (pull/394 issuecomment-7918124975).
- 2026-12-21: PRs #387, #386 and #381 merged as `92f5501`, `545d934`
  and `99337a4`, on Ben's buttons in the manager's chat (pull/386
  issuecomment-7915313303); #385 and #378 are closed. PR #377 (#346)
  merged as `b29ac4e` on Ben's word (pull/377 issuecomment-7917689308,
  the manager's report).
- 2026-12-21, Ben by button in the planner's chat (#376): the plan gate
  of Revision 3 passed, pass two of an auditor-listed PR is a fresh run
  of the same auditor (issuecomment-7917534973).
- 2026-12-21, Ben by button in the planner's chat (#376): review is
  organised by the manager, plus four fixes (issuecomment-7916129520);
  point 6, the reviewer is pinned to Opus (issuecomment-7916167652).
- 2026-12-21, Ben by button in the planner's chat (#376): point 1, the
  manager reconciles (issuecomment-7917123089); point 5, one merged
  round (issuecomment-7917140731); point 8, the planner's reading of
  what holds (issuecomment-7917345228).
- 2026-12-21: #324 closed as done by PR #348 (`7bbe295`); #390's trim
  sizes posted (issuecomment-7916991010).
- 2026-12-21, Ben by button in the planner's chat: `closeout.py` sweeps
  GitHub branches of merged PRs too (#389); standing sessions self-trim,
  plus a weekly sweep (#390).
- 2026-12-21, Ben in the planner's chat: a role session clears by
  default, one compact at most (#391; it reverses #262's default,
  issues/262 issuecomment-7916487562).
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
