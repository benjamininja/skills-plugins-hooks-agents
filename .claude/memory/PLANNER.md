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

Last state-back: 2026-11-28, at a prep for a clear Ben asked for. A
clear gives this planner a new queue id: send it to the peers.

## Current

### Saved

2026-11-29, kept current between preps. The session is still
ad27c4f7-ccae-4f9d-aab0-2be31444a3f3: the start line was typed on
2026-11-29 into the same session, so no clear took place and no new id
was sent. Compacts since the last clear: 1. A clear gives a new id, to
be sent to the five peers first thing. This block is whole: older
blocks are in this file's git history.

### Next

1. **PR #341, the text PR of #183** (Ben's go of 2026-11-28 13:13;
   branch `docs/assistant-queue-183`, head `2b0844d`). It holds the
   assistant's own queue in its role file, one sentence in
   `session-rules` Parking, the two advisories from PR #336's read,
   the README line of #204 and the version line at 0.7.2. Security
   review: no findings. CI was running at this save. **Owed:** after
   PR #338 merges, take main in (the version line conflicts) and set
   the line; then ask the dynasty planner's read of that head; then
   Ben's merge word as a queue entry. The local full-suite run was
   left running in the background and is not a gate: CI is.
   - **PR #338** (replaces #182, #175; head `22beb8a`): both reads
     are on the PR, no breach (the planner's pull/338
     issuecomment-7255518445; the dynasty planner's
     issuecomment-7255580159). The manager re-proves, then writes
     Ben's merge word entry and the Action for his two template
     lines. When it merges: close PR #182 as replaced; take main into
     PR #341; file the follow-up ticket for PR #182's advisories F1,
     F3, F4 and F5 with the dynasty planner's two notes (the word
     exact has two senses; see its comment).
   - **PR #339 merged** (`e4b82c3`, #337): the README line left #337
     and is in the #183 PR (pull/339 issuecomment-7255518792). Check
     #337 is closed.
   - **#188 is ruled and closed** (issues/188
     issuecomment-7255837092). Its split: #342 (low, parse.ts), #346
     (low, held behind #342), #343 (medium), #344 (low), #345
     (medium, after #225), #347 (medium), the last four held in the
     one-writer line. Folded: #142, #234, #185. **Ben's answers of
     2026-11-29 06:42:** finding 9, Require it, filed as #349 (low,
     gate text, outside the line); finding 10, one button per entry,
     filed as #350 (low, held after #111). **Open with Ben: the
     stable `Session:` name.** His Note asks for a boundary file in
     an expected folder, written at the prep and consumed at the next
     start. The planner's answer (issues/188 issuecomment-7256032581)
     recommends designing it after #111, as an owner-led ticket, with
     the file holding the hand-over only and no state. The corrected
     entry is sent to the manager. On his answer: open that design
     ticket (now or after #111), or none.
   - **#340** and **#342** are dispatched under the trial
     (`t340-c4row`, `t342-parse`). `t324-staged` also edits
     `parse.ts`, so whichever of #324 and #342 merges second takes
     main in first (issues/342 issuecomment-7255872704). The three
     #188 Decisions are in the queue file, by the manager's report.
   - **#235:** Ben chose Remove the ten; the manager's. After it and
     dynasty's prune: write the Action for step 11.
   - **#43:** Ben chose Hold; the briefs of #51, #52 and #53 take the
     vendored updates with them.
   - **Queue, 2026-11-29:** Ben ticked the relink Action (#235) and
     the hand copy Action (#217), both checked on disk and recorded.
     **#258:** Ben chose Adopt with fixes on 2026-11-29. The
     personal-assistant revised the short form and wrote the detail
     file (both drafts in its folder of root); the planner read the
     short form whole. The adoption Action is sent to the manager:
     a session Ben starts in his private repository makes the change
     by branch and PR and runs the stale-copy sweep (issues/258, the
     planner's comments of 2026-11-29). When that session reports the
     merge: record it on #258.
   - Two Decisions sent to the manager on 2026-11-29, check the file
     holds them: the go for #262's mod half and the go for #111.
2. **The owner-queue lane, one writer at a time on the mod's file.**
   PR #326 merged on 2026-11-29 (squash `4ca097d`). **#324 is lifted**
   (issues/324 issuecomment-7255535352) and goes first, since it is
   ready. **Both briefs have Ben's go** (pane, 2026-11-29 06:42):
   #262's mod half (issues/262 issuecomment-7255685305, medium, after
   PR #348) and #111 (issues/111 issuecomment-7255701228, high, after
   the mod half's PR). The manager dispatches each in its turn. The
   line's order: #324 (PR #348; the planner ruled on 2026-11-29 that
   a staged option whose text changed is not written, added to that
   PR before the merge, issues/324 issuecomment-7255913783), #262's
   mod half, #334 (lifted after the mod half's PR), #111, #350, #185,
   #225, #345, #343, #344, #347; the planner lifts each hold in its
   turn. Check
   #185's three questions of 2026-11-14 before its brief. The store
   crossing #111's brief asks for is confirmed (issues/111, the
   planner's comment of 2026-11-29).
3. (PR #182's replacement is PR #338, in Next 1.)
4. **Owed briefs:** #220 (medium, Ben's go of 2026-11-15; read B8 of
   #217 with it). #191's, #192's and #203's briefs cite ADR-0018 and
   take #190's leftovers (issues/190 issuecomment-7244329463).
5. **2026-12-12, buttons to Ben:** (a) the trial line of #300 (low and
   haiku dispatch without a go since 2026-11-28): post the manager's
   count on #300 and ask whether it becomes standing, runs again or
   ends; (b) one `usage.py tags` run for #317 (PR #322), compared on
   #317 with #263's figures; (c) the re-measure of #262 (PR #336
   merged 2026-11-28, squash `4d92356`) and, with it, model and effort
   per role (#258).
6. **#323** (owner-led): the wave manager trial in Dugout Standard:
   the first 10 merged builder PRs there, or 2026-12-31. Then one
   `usage.py` run on Ben's word, the figures on #323 and a button.
   Its set-up steps are on Dugout issue 49 and reach Ben in the
   Dugout planner's chat.
7. Reads and rulings as they post: **#337** (low, `token_check.py`,
   dispatched as `t337-tokencheck`; with the README line its PR keeps
   Ben's merge word); #289 step 1; #295's design (parks with Ben).
8. The draft advisory GHSA-27j5-qx96-v8w3: the dynasty planner's
   pointer is dynasty #564 issuecomment-7239843007; no date yet. Tell
   it when PR #211 merges and when #295's design is approved. No
   detail of an open gap goes on any public record.
9. The older list: the ADR index sentence; #167. Later Actions the
   planner writes: #193's second ruleset after #191 merges.

**Rules learned, kept:** a `tools/` ticket whose proof is pytest says
`venv: light`, never `no`. The tier review of 2026-11-28 ruled all 14
tickets with no build tier; every ruling is on its ticket (closed:
#148, #112, #247, #190, #243).

### Waiting

- **Ben, 2026-11-28: what waits on Ben is in the queue, never only in
  chat or in this section.** At each state-back, every line here has
  a queue entry or says what it still waits for.
- On Ben, in the queue file at this save: the two open Actions of
  Next 1. The four Decisions are answered.
- Coming later for Ben, no entry yet: the two template lines and the
  merge word for PR #182's replacement (after its builder's push);
  the merge word for PR #211 (the manager writes it when its hook
  tests are in); #235 step 11; #193's second ruleset.
- Not on Ben: PR #326 (his word is given for `d3f4d10`).
- On the manager: PR #326's re-proof and merge; the builders
  `t175-fix` and `t337-tokencheck`; the dispatch of #188's re-check;
  the removal of the ten worktrees (#235).
  The manager's report of 2026-11-28: its dispatch of #188 was
  refused by its permission check, so that dispatch and the removal
  come first after its own clear. Both the manager and this planner
  get new ids at their clears: take the manager's new id from its
  message or from the session list before sending.
- On the personal-assistant (cleared on 2026-11-28; its next session
  sends a new id): B6 of #217 and the per-role reading of #258, both
  on Ben's ask only; a read-back at its first real set of a number
  field (issues/329 issuecomment-7243651599). Choice 4 of #217 is
  confirmed and the short form is refreshed.
- On the dynasty manager, passed on by the dynasty planner on
  2026-11-29: the Daily Run read of #193, and step 10 and the prune
  of #235. The look subagent of #247 landed in dynasty (its PR 653).
- In the hook lane: PR #211, then #295, then #289 step 2, then #200.
- Builders dispatched after 2026-11-28 09:41 may read docs.github.com
  (one WebFetch allow rule Ben added by hand; issues/328
  issuecomment-7241659807).

### Peers

Ids of 2026-11-28, each as that session reported it after its own
clear unless said. dff-central-planner
8387f534-64b1-46c0-9b0c-9ea43fce74e5 (new on 2026-11-29); personal-assistant
db3a19a7-8572-4e0a-84a0-226b42a747c3 (new on 2026-11-29); dugout-standard-planner
b5f4cf26-115a-4e01-b766-e8504c065057; Tools-builder-manager
0e714f8a-9e39-453b-aa53-f3f91e9431ec; dff-central-builder-manager
10ea8a98-91e0-445b-bef3-77cb005def21.

### Reads and checks due

- When PR #326 merges: lift #324; the briefs of Next 2.
- When #324's PR merges: lift #334.
- 2026-12-12: the buttons of Next 5.
- 2026-12-31 or Dugout Standard's tenth merged builder PR: #323.
- The planner's worktrees with merged branches are in the #235
  Decision; removing them is the manager's on Ben's word.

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
  The limit is 65,535 characters, and it stood near 62,800 on 2026-11-15.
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
  state-back on this branch, then memory, then the reset prompt last. The
  reset prompt is a local, untracked `reset_prompt.md` in this worktree's
  `builder-state/`, and Ben gets its path plus a short pointer, each in
  its own code block.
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
- A reset prompt is stale once the session works on: keep it in a file
  and hand over a pointer, with no commit hashes.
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
