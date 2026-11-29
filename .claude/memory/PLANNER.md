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

Last state-back: 2026-11-29, at a prep for a clear Ben asked for. A
clear gives this planner a new queue id: send it to the peers.

## Current

### Saved

2026-11-29, at a prep for a clear Ben asked for. The saving session
is ad27c4f7-ccae-4f9d-aab0-2be31444a3f3; the clear gives a new id.
**First step after the clear: send the new id to the manager**, since
two queue entries carry the old one (Next 1), and to the other peers.
Compacts since the last clear: 1 (the clear sets it back to 0). No
background task matters: a local test run of PR #341's branch was
left running and is not a gate. This block is whole: older blocks are
in this file's git history.

### Next

1. **Read the queue file. Two entries of this planner's were open at
   the save:**
   - **Action, #258:** Ben starts a session in his private repository
     and pastes one prompt; it adopts the short form of the
     preferences file by branch and PR and runs the stale-copy sweep
     (issues/258, the planner's comments of 2026-11-29). When that
     session or Ben reports the merge: record it on #258.
   - **Decision, a stable name on the `Session:` line (#188):
     answered** by button in the planner's chat on 2026-11-29 (One
     design, both held). The manager is told the entry can leave.
2. **PR #341, the planner's text PR for #183** (branch
   `docs/assistant-queue-183`, head `db369eb`, main taken in after PR
   #338). The dynasty planner's read of that head is asked. When it is
   on the PR: tell the manager, who re-proves and writes Ben's merge
   word entry. A new commit needs a new read.
3. **PR #348 (#324), head `64d5c5a`:** the builder added the check the
   planner ruled on (a staged option whose text changed is not
   written; issues/324 issuecomment-7255913783). **Owed: the
   planner's read of that head against the ruling**, posted on the
   PR. Its merge keeps Ben's word. When it merges the manager
   dispatches #262's mod half (Ben's go of 2026-11-29 06:42).
4. **File the follow-up ticket for the re-proof rule text:** PR #182's
   advisories F1, F3, F4 and F5 (pull/182, the two review comments),
   PR #338's F1 (the drift check counts the `scripts/reproof.py`
   template line as a lasting difference; pull/338
   issuecomment-7256099863) and the dynasty planner's two notes
   (pull/338 issuecomment-7255580159: the word exact has two senses).
   PR #338 merged as `c73b8b2`; PR #182 is closed as replaced.
5. **#351, session continuity across a clear** (medium; Ben's choice
   of 2026-11-29). The lead candidate is Ben's boundary file in an
   expected folder, written at the prep and consumed at the next
   start; it holds the hand-over only, never state. Its read-only
   find-out is the manager's to dispatch on Ben's go. When the
   finding is posted: grill the design with Ben (the `grilling`
   skill), then write the build brief, which says what becomes of its
   children #225 and #345 (both held behind it).
6. **The one-writer line on the mod's file**
   (`plugins/owner-queue/hooks/register.tsx`), in order: #324 (PR
   #348), #262's mod half (brief issues/262 issuecomment-7255685305,
   Ben's go), #334 (held; lift after the mod half's PR), #111 (brief
   issues/111 issuecomment-7255701228, Ben's go; the store crossing
   is confirmed), #350 (Accept recommended button, held), #185 (check
   its three questions of 2026-11-14 before its brief), #343, #344,
   #347 (all held), then #351's build. The planner lifts each hold in
   its turn. Outside the line: #342 (parse.ts, dispatched as
   `t342-parse`; it and #324 both edit `parse.ts`, so the second to
   merge takes main in), #346 (held behind #342), #349 (low, the
   queue tool requires a `Session:` line; a gate text, so the dynasty
   planner reads it and the merge keeps Ben's word), #340 (low,
   dispatched as `t340-c4row`).
7. **Owed briefs:** #220 (medium, Ben's go of 2026-11-15; read B8 of
   #217 with it). #191's, #192's and #203's briefs cite ADR-0018 and
   take #190's leftovers (issues/190 issuecomment-7244329463). The
   briefs of #51, #52 and #53 take the vendored skill updates with
   them (Ben chose Hold on #43).
8. **2026-12-12, buttons to Ben:** (a) the trial line of #300 (low
   and haiku dispatch without a go since 2026-11-28): post the
   manager's count on #300 and ask whether it becomes standing, runs
   again or ends; (b) one `usage.py tags` run for #317 (PR #322),
   compared on #317 with #263's figures; (c) the re-measure of #262
   (PR #336 merged 2026-11-28) and, with it, model and effort per
   role (#258).
9. **#323** (owner-led): the wave manager trial in Dugout Standard:
   the first 10 merged builder PRs there, or 2026-12-31. Then one
   `usage.py` run on Ben's word, the figures on #323 and a button.
10. **Later Actions the planner writes:** #235 step 11 (remove the
    old folder; where the key file goes), after dynasty's prune and
    the Fabric clone check; #193's second ruleset, after #191 merges.
11. The draft advisory GHSA-27j5-qx96-v8w3: the dynasty planner's
    pointer is dynasty #564 issuecomment-7239843007; no date yet.
    Tell it when PR #211 merges and when #295's design is approved.
    No detail of an open gap goes on any public record.
12. The older list: the ADR index sentence; #167.

**Rules learned, kept.** A `tools/` ticket whose proof is pytest says
`venv: light`; a ticket whose proof is the plugin's own test command
says `venv: no`. A ruling that only narrows what is written, in the
safe direction, is the planner's; a choice with two defensible answers
is Ben's, by button. The tier review of 2026-11-28 and the split of
#188 on 2026-11-29 are on their tickets.

### Waiting

- **Ben, 2026-11-28: what waits on Ben is in the queue, never only in
  chat or in this section.** At each state-back, every line here has
  a queue entry or says what it still waits for.
- On Ben, in the queue file at this save: the adoption Action of #258.
- Coming later for Ben, no entry yet: the merge words for PR #341
  (after the dynasty planner's read and the re-proof), PR #348 (after
  the planner's read and the re-proof) and PR #211 (the manager
  writes it when its hook tests are in); the grill of #351 (after its
  finding); #235 step 11; #193's second ruleset.
- On the manager: the re-proofs of PR #348 and PR #341; the
  dispatches of #351's find-out, #262's mod half, #111 and #349 in
  their turn; the builders `t340-c4row` and `t342-parse`.
- On the dynasty planner: its read of PR #341 at `db369eb`.
- On the dynasty manager, passed on by the dynasty planner: the Daily
  Run read of #193, and step 10 and the prune of #235.
- On the personal-assistant: B6 of #217 and the per-role reading of
  #258, both on Ben's ask only; a read-back at its first real set of
  a number field (issues/329 issuecomment-7243651599).
- In the hook lane: PR #211, then #295, then #289 step 2, then #200.
- Builders dispatched after 2026-11-28 09:41 may read docs.github.com
  (one WebFetch allow rule Ben added by hand; issues/328
  issuecomment-7241659807).

### Peers

Ids as last reported; check by name with the session list before a
first send, since several sessions were cleared on 2026-11-29.
dff-central-planner 8387f534-64b1-46c0-9b0c-9ea43fce74e5 (2026-11-29);
personal-assistant db3a19a7-8572-4e0a-84a0-226b42a747c3 (2026-11-29);
Tools-builder-manager 0e714f8a-9e39-453b-aa53-f3f91e9431ec (2026-11-28;
it announced a clear and sent no new id);
dff-central-builder-manager 10ea8a98-91e0-445b-bef3-77cb005def21
(2026-11-28); dugout-standard-planner
b5f4cf26-115a-4e01-b766-e8504c065057 (2026-11-28).

### Reads and checks due

- When PR #348 merges: the mod half of #262 is dispatched; after its
  PR, lift #334.
- When #342's PR merges: lift #346.
- When #351's finding is posted: the grill with Ben.
- 2026-12-12: the buttons of Next 8.
- 2026-12-31 or Dugout Standard's tenth merged builder PR: #323.
- The planner's worktree for PR #341 (branch
  `docs/assistant-queue-183`) is removed by the manager's closeout
  after the merge, or on Ben's word.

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
