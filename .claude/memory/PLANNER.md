# PLANNER: state of the Tools planner

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in
[PROJECT-RULES.md](PROJECT-RULES.md); this file is state. GitHub issues are
the record; this file links to them and does not repeat them.

**Shape (Ben, 2026-11-22, #243: "One Current block").** One Current block,
then Reference. Each state-back rewrites Current in place. Older state is
in this file's git history:
`git log -p origin/state/tools-central-planner -- .claude/memory/PLANNER.md`.

Last state-back: 2026-12-25, 14:24 UTC, the prep for a clear.

## Current

### Saved

2026-12-25, 14:24 UTC, by session fa66c308-2e7c-4549-9c59-595b630cd391 (app id
`local_067af4c2-4976-499b-9490-ff0135bdfd03`, which a clear keeps). **Prepared** for its clear, at about
315,000 tokens. Compacts since the last clear: 0. tools-builder-manager was reset by this planner at about
14:23 UTC; tools-owner-queue-manager is at work, at about 250,000 tokens at 14:16 UTC. Read again today:
items 1 to 4 and 11, Waiting, and what was decided today; the rest on 2026-12-24. The block is 153 lines and
11588 bytes (budget 300 / 18,000).

### Next

**The primary task is item 1** (Ben asked for it on 2026-12-25; #405 issuecomment-8066920098).

0. **First, a ruling that a builder waits for:** PR #458, a header of its own for each request, for example
   "d1 k3f", or another way (the queue manager's question, findings and advice: pull/458
   issuecomment-8068476438). It changes the words of the final question, which ADR-0014 fixes (`d2`, `a1`):
   weigh whether that is Ben's to decide. **Then the read of PR #462** (#203, Green at `a3a7359`): "no breach" or
   "plan breach"; Ben's merge word is asked after it. Then the open point of #454, whose PR #457 has merged: what
   counts as the last run of state saves (pull/457 issuecomment-8068631494). Then **#461** (unset): its tier and place; it can ride with the
   private note's item 7. Then look whether tools-builder-manager's sent start line gave it its role (#443).
   **Then two buttons for Ben** (he raised both today). (a) The label `waits:planner`, for sessions that
   wait for a planner: into #404's text PR (the planner's advice), or not; facts and proposal: issues/456
   issuecomment-8068487237. (b) The mod fix below (item 2) right after PR #458, ahead of #229 with #455, whose
   place he set by button: the planner's advice is yes, as a low ticket of its own.
1. **#404's text PR, "Competence first".** #405 is the tools side's focal point (Ben) and is decided
   (#405 issuecomment-8044464758); the plan gate has passed (#404 issuecomment-8044465270). All that the PR
   holds: #404 issuecomment-8044863419. The first draft is `docs/competence-first-404` (`726ed46`), no PR yet.
   **The comparison is done and ruled: #404 issuecomment-8068487652.** **Next:** mend the draft by that table,
   with the two lines on a reset (#427 issuecomment-8068486761) and, on Ben's yes, the label; take `main` in;
   then steps 2 to 5 of issuecomment-8067882541: the catalog, the security review, the PR, the exam, one
   document review, Ben's merge word. The exam stays off GitHub because of its answer key: the private note,
   item 6, names its place. Open: who works the owner-queue tickets (or leave it to item 7). Work in the
   worktree `competence-404` by path, never by `cd`: the app moves the session with it.
2. **#443: the live run is done, and a sent start line gives no role** (issues/443 issuecomment-8068486239: cause,
   fix, and what a reset manager does until then). File the fix as a low ticket on Ben's answer to 0 (b).
   Then part two's brief: F11 as decided (issuecomment-8067226317), what is left of F3 to F5 (pull/450
   issuecomment-8045444727), and lines 130 to 132 of ADR-0021.
3. **The brief of #192.** #203's is done (issues/203 issuecomment-8068330317): the manager dispatches it, and
   this planner reads its PR before Ben's merge word. Ben's order is #203, #192, #191 (#433
   issuecomment-8035614730). #192's first step needs `code.claude.com`, which the builders' settings do not
   allow: the planner reads those pages and puts the matching rules in the brief. #192 and #191 cite ADR-0018
   and take #190's leftovers (issues/190 issuecomment-7244329463).
4. **#460** (low, held): the alarm's lines name the save file. Take the hold off when item 1's PR has merged.
5. **#400, two rulings:** what the builder half still needs, with a hook cancelled at a builder's start
   (issuecomment-8044052298), and why 7 of 122 sessions past the limit got no alarm (#405
   issuecomment-8042657727).
6. **#427, the daily routine:** the end-of-day pass (issuecomment-8044727734, and in dynasty's words
   issuecomment-8044758824), Ben's daily review of what
   each role reads at its start (issuecomment-8037100247), the planner's "Good morning" sequence with the
   managers' reset in it, by that name (Ben, issuecomment-8066694692), and the look-back, with Dugout's draft
   (Dugout-Standard-App issues/30 issuecomment-8007003442). Draft it, then his plan gate by button.
7. **#401's PR one,** after item 1: branch `docs/lanes-401` (`317ae65`), no PR yet. Work notes:
   issuecomment-7998815336; changes 2 to 8 of the plan: issuecomment-7995919245; evidence for the merge
   wait: pull/440 issuecomment-8043366299. Take `main` in first, and work in it by path, never by `cd`.
   `lanes.md` then goes to the other two planners, with the six trial reports for Dugout's
   (Dugout-Standard-App issues/30 issuecomment-7997928527). It closes #232. #430 follows it.
8. **The rule-text PR 6a,** after item 7, with its own plan gate: all it holds is in #212
   issuecomment-8044863088, with two points from Dugout (issuecomment-8067691950). It closes #212, #356,
   #358 and #359.
9. **#390:** the assistant's five findings, a ticket or "rejected" each (issuecomment-7998097579), with
   the second item of the private memory note `parked-messages-2026-12-23` (read it at the start).
10. **#433:** Dugout's eight facts, a place for each (issuecomment-8038208887).
11. **#456, the inbox** (owner-led): nothing to do before the count of 2027-01-04 (below).
12. **One sitting for Ben's hand,** to be written out in full: the `--delete-branch` lines and the line on
    who types a clear in his preferences file; a deny rule for that flag in the managers' settings
    (F6, pull/445); the line on a compact at a seam in his root `CLAUDE.md` (#410); and
    `readLine` in his `.claude/dispatch.json` (R19 of #404 issuecomment-8068487652).

**Later, each with its trigger**

- **The git hook's file, one writer at a time** (#295 issuecomment-7257522316): PR #442 (#289) has merged
  (`cea6811`). **Next on it, and ready to be filed:** one small change that the private note names (item 7),
  on Ben's go. Then #295 (high, to be planned again; design: issuecomment-7257949311), #200 (held, also behind
  #295), #213, #215.
- **The mod's file, one writer at a time** (#407 issuecomment-8037840823, issuecomment-8039877933): #443
  (item 2), #411, #343 (ask Ben its one choice first, by button), #438 with #334 and #448 in one brief,
  #262's half in the mod, #350, #185 (check its three questions of 2026-11-14 first), #344, #347.
- **#431 and #432** (held): when it is settled who builds in `project-memory-template`, and from which
  checkout. Until then the `check-in-hygiene` run at re-proof reads nothing (#410
  issuecomment-8005265081).
- **When #366 has merged:** one line to the Dugout planner (its ticket 76) and the dynasty planner (#357).
- **#382** (held): the baseball handoff, when 6a's PR and the shorter start have merged, or on Ben's word.
- **#51, #52, #53** take the vendored skill updates; Ben chose Hold on #43.
- **#233** starts with the host's documentation, so its find-out needs Ben's button first.
- **#209:** ask the dynasty planner whether it can go.
- **#379:** left is section J of the second draft advisory.
- **Actions to write later:** #235 step 11, after dynasty's prune and the Fabric clone check; #193's
  second ruleset, after #191; the account setting of #371 (issuecomment-7259107035).

### Waiting

- **On Ben:** the two buttons of item 0, not asked yet. The merge words come from the managers.
- **On the tools manager:** #459 (the save script, medium) on Ben's go. #454 is merged, #203 is PR #462.
- **On the queue manager:** #411 (PR #458, re-check running at `fa00023`; read by this planner at `feffb8e`: no breach,
  pull/458 issuecomment-8068213554; a second read only if the round goes past F1 to F5), then #229 with #455 on one brief (issues/455 issuecomment-8067690809; the card
  names first, issuecomment-8067884588).
- No subagent of this planner is running.

### Peers

A send to a session's app id reaches it and starts it when it is not running;
a send by name does not (issues/356 issuecomment-8004565828). The app ids hold
across a clear; the other managers are in the app's session list.

- tools-builder-manager: `local_16fb63ef-dbeb-445a-8e53-894900befbd4`
- tools-owner-queue-manager: `local_cebbdac0-e37f-4974-91ef-046c7178ad30`
- dff-planner: `local_2b9a633e-4b20-432e-9ad2-7c13190f1f54`
- dugout-standard-planner: `local_c7832ab2-0100-4f84-8ce1-b1984368d05a`
- personal-assistant: `local_28031f8d-7a44-45fd-be03-942abadaed2a`

### Reads and checks due

- **From 2026-12-26:** the count that the private note names.
- **2026-12-30:** the assistant's first weekly report goes on #396; then #390 closes. A baseline that is up
  two weeks running goes to Ben by button.
- **2027-01-04, one run of `tools/usage.py` over 2026-12-21 to that day,** and from it: ADR-0022's first
  count (#449), by role; resets, typed compacts and app compacts apart, split at 12-24 (#405
  issuecomment-8036603942); the trial of #300 with Ben's button (its list: issues/436
  issuecomment-8044048832); the wave-manager trial (#323); one button on the model, then #403 is lifted;
  #426, the restart after a clear; and #456, late and lost messages before and after #404's merge, with Ben's
  question (issues/456 issuecomment-8068258314).
- **End of January:** ADR-0022's count for planners alone.
- **#417:** count the starts that Ben types: one of ten so far, and one in a wrong chat counted apart
  (issuecomment-8043324622).
- **#376:** after ten two-pass PRs and ten reviewed role PRs, the token counts and Ben's button.
- **When #295's PR merges:** tell the dynasty planner.
- **When the head of a one-writer line changes:** send the assistant the new Featured list.

### Decided since the last merged state PR

State PR #441 is merged (`500a008`, 2026-12-24).

- 2026-12-24, Ben by button: the save at 300,000 for all as a test, with its evidence and factors in an
  ADR; the deny lists, with pages kept in dynasty; "Competence first" (#405 issuecomment-8044464758).
  The save is live since about 21:00 UTC (`fdc57ea`).
- 2026-12-24, Ben, by his own hand: the automatic compact at 500,000 for Opus 5.6 and 400,000 for every
  other model (issues/449 issuecomment-8046287883), committed as dotclaude PR #24.
- 2026-12-24, Ben, typed: the accuracy pass is done at the end of the day (#427 issuecomment-8044727734).
- 2026-12-24, Ben, typed: #405 is the focal point of the tools side (#405, "Ben's words").
- 2026-12-24, Ben by button: the chat `tools-planner` stays the planner's (#417 issuecomment-8042783185).
- 2026-12-24, the planner: #258 and #264 are closed, #447 is low, #448 is medium and held.
- 2026-12-25, Ben, typed: the managers' reset belongs to the planner's "Good morning" sequence (#427
  issuecomment-8066694692).
- 2026-12-25, Ben by button: a builder for #454 today (issues/454 issuecomment-8066918298).
- 2026-12-25, Ben by button: a sent start line gives a role only when the role is free (issues/443
  issuecomment-8067226317).
- 2026-12-25, the planner: #411 goes ahead of the rest of #443 (#407 issuecomment-8066704370).
- 2026-12-25, Ben by button: #456 is counted first; nothing is built now (issues/456 issuecomment-8068258314).
- 2026-12-25, Ben, typed: the other planners reset their managers when it is needed, as this one does. Checked,
  with four gaps, and both planners told (#427 issuecomment-8068486761).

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
- **Planner PRs** come from a worktree of their own, on a fresh branch
  from `origin/main`; the state worktree stays on the state branch. Run
  one plain git command per call. Body text goes in a file made with Write. Commit with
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

**Rules learned, kept.** A ruling that only narrows what is written, in
the safe direction, is the planner's; a choice with two defensible
answers is Ben's, by button. Two PRs that set the same version do not
conflict in git: the second to merge bumps again (PR #352). A link is copied from
the command's output; a time is read from `date -u`. A local branch is
deleted with `git branch -d` first; the hook's refusal of the forced
form is a hand step for Ben. A `tools/` ticket proved by pytest says
`venv: light`; one proved by the plugin's own test command says
`venv: no`, unless its PR may change the catalog (Ben, #349).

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
