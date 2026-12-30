# MANAGER-docs: state of the docs lane's builder manager

Where the lane stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in `PROJECT-RULES.md`;
this file is state and holds no rule. The Current block is rewritten whole
at every save. History is git's.

**Start line,** the same at every clear. The planner sends it at a reset:

> Act as the builder manager of
> `benjamininja/skills-plugins-hooks-agents` for the lane `docs` only.
> Call the owner Ben and yourself Claude. Load the session-rules skill and
> follow the read list in `.claude/agents/tools-central-builder-manager.md`.
> State branch: `state/tools-docs-manager`. Act on the state file's Next list.

Ben pastes it with the stop text in it, and the command after it:

> Act as the builder manager of
> `benjamininja/skills-plugins-hooks-agents` for the lane `docs` only.
> Call the owner Ben and yourself Claude. Ben typed this line: end this
> turn now, with one short reply and no tool call. Ben's session-dispatch
> command comes next, and it runs only when this turn is over. Then, in the
> turn it opens, load the session-rules skill and follow the read list in
> `.claude/agents/tools-central-builder-manager.md`. State branch:
> `state/tools-docs-manager`. Act on the state file's Next list.

> /session-dispatch-managers-build-review:session-dispatch

This file stands in for `MANAGER.md` in that read list.

## Current

### Saved

2026-12-30, 18:23 UTC, by session c4fe8e34-b21a-4de4-b6bc-4a7b89e67287, the lane's twenty-seventh start, after a clear by Ben.
**Prepared for the night, at about 310K tokens.** Compacts since the last clear: 0. The day is over since 18:05 UTC, by the planner's
report: a relaxed end. No builder, reviewer, background run or worktree of a builder is left in this lane.
**The accuracy pass was made** at this save: every ticket and PR named here by `state_refs.py`, the work check over the tickets and the
board, `main` and both checkouts live. Not checked: the new head of PR #662, which the planner has still to push.
**`session-dispatch`:** Ben typed it in this chat on 2026-12-30, after the clear; that word carries over a reset by the
Tools planner, and after any other clear he types it again.
`origin/main` stands at `c1b018a` (PR #663), its tests green; the main checkout and the live clone are level with it.
The plan's weekly usage stood at 44% at this save.
This block: 80 lines, 5562 bytes. The read list: 42672 bytes, this block in it.

### Next

1. **PR #662, the planner's texts on `--apply`** (the weekly issue, `CLAUDE.md`, the agent file, one README line). The first review stands
   at `7e7eb94`: no blocking finding, three advisories (pull/662 issuecomment-8229974011), and the planner takes them in with a new head.
   Then: read what changed since `7e7eb94` and have it reviewed if it is rule text, the read of the workflow change by dff-planner,
   which the Tools planner asks for, the re-proof, and Ben's merge word by button at that head. Best before the weekly issue of 2027-01-04.
2. **One follow-up ticket, `tier:unset`,** for the two advisories of PR #663 (pull/663 issuecomment-8230217026): the wording for a
   local-only file, and the usage text at the script's head. Not filed tonight, because the day was over. If the planner settles
   F1 of PR #662 with the auditor first, the order the script prints (its reapply ritual) belongs in it too.
3. **#625, the account follows the catalog:** six skills do. Left: a later change of any of them on `main` reaches Ben's account
   (issues/625 issuecomment-8221949308). None had changed by `c1b018a`. After such a merge, compare the account's copy with the catalog's.
   At the next change of ADR-0011: its Revision 6 still calls the skill call "Not known yet", and it works.

### Waiting

- On Ben: nothing. The merge question for PR #662 comes with its new head.
- On the planner: the new head of PR #662.
- For the next pull request on `docs/setup/machine-layout.md`, no ticket of its own: P11 also counts a real folder with a `SKILL.md`,
  and `--only P11` runs one pair (PR #624); the page does not name `--only`.

### In flight

- No builder. Open PR: #662, the planner's, at `7e7eb94`, waiting for its new head.

### Dispatched under the trial of #300 (to 2027-01-04)

Fifteen, each merged and closed out; the tier held in every one.

- **Went right, fourteen:** #528 (PR #542), #55 (PR #553), #571 (PR #572), #432 (PR #575), #57 (PR #583), #590 (PR #592), #585 (PR #593),
  #587 (PR #595), #588 (PR #598), #599 (PR #600), #596 (PR #602), #636 (PR #640), #655 (PR #660), #661 (PR #663). #587 and #636 had
  Ben's go too. #655 had one blocking finding, fixed in the round, and one refused call, settled by Ben.
- **Counts as gone wrong, one:** #567 (PR #569), three blocking findings, one of them upheld after the round
  (pull/569 issuecomment-8126066486).

### Peers

The app's session ids, which a clear does not change; `SendMessage` takes them.

- tools-planner: local_067af4c2-4976-499b-9490-ff0135bdfd03 (this manager's planner)
- tools-builder-manager: local_16fb63ef-dbeb-445a-8e53-894900befbd4 (the general
  manager; it alone writes the queue file and pulls the checkouts)
- dff-planner: local_2b9a633e-4b20-432e-9ad2-7c13190f1f54
- dugout-standard-planner: local_c7832ab2-0100-4f84-8ce1-b1984368d05a
- dff-docs-manager: local_fd87506e-7690-4e1f-ae83-0d6c84f5b025
- dugout-standard-docs-manager: local_e60bd92c-75b3-4555-8020-f152fbc1ae9b

### Reads and checks due

- **At each start, the work check:** save the output of `tools/board.py items benjamininja 4 --limit 400` to a file from Git Bash
  (PowerShell adds a byte-order mark that the check can't read), then
  `tools/work_check.py benjamininja/skills-plugins-hooks-agents --lanes --board <file>`. Last run 2026-12-30, 18:20 UTC: no ticket has
  a mark; the milestone "The machine carries the sessions" has nothing open and stays open until the planner's count of 2027-01-04.
- **2027-01-04, Monday:** the weekly vendor report on #43.
- **2027-02-20:** has a milestone of this repository closed, or is one close to it (`docs/work-standard.md`, "What keeps it true")?
- **The first builder that uses `/microsoft-docs`** shows whether it works: one line on #611 (issuecomment-8188955810).
- **A full read of the tickets' texts:** only when Ben asks; the method and the cost are on #401 (issuecomment-8224293959).

### Decided since the last merged state PR

- 2026-12-26: every ticket has a kind, closed ones too (issues/487 issuecomment-8098699503).
- 2026-12-27: the handoff guide is written for SpunkyLlama only (#533, its body).
- 2026-12-29 and 2026-12-30: his Claude account follows "Ben's own catalog" for six skills (issues/613 issuecomment-8188397423), and
  their old uploads are gone. The three uploads left, `react-expert`, `github-mastery` and `k12-dashboard-mockup`, stay: this
  catalog holds no version of them (issues/625 issuecomment-8221869153, issuecomment-8222940257).

## Reference

### Facts

- The lane's files stand in the lane table of `PROJECT-RULES.md`, `.claude-plugin/` among them since PR #629.
  Its tickets: `gh issue list --label lane:docs`.
- The git guard refuses a heredoc whose text looks like a git command: edit a file with the Edit tool.
- Dugout Standard's repository is private and #487 is public: nothing of its
  tickets goes there beyond their numbers (#357).
- `tools/board.py` can't set a view's grouping or columns: the boards token is
  refused (#357 issuecomment-8093728887). Grouping a view is a step for Ben's hand.
- GitHub refuses a GraphQL call with 30 label changes: eight per call, two calls at a time, work.
- No kind on purpose: the records #357, #396, #405, #407 and the token tests #275, #277, #279,
  #281, #314.
- `wayfinder:map` and the four `wayfinder:` ticket types are fixed names in the
  vendored `wayfinder` skill; `tools` scripts read `held`. A rename of these breaks them.
- The write guard lets this session write its state worktree only after
  `EnterWorktree` with that worktree's path.
- `tools/board.py items` reads 100 items unless `--limit` says more, and prints no warning:
  compare `totalCount` with the items read.
- A script of the main checkout runs by its full path from this worktree; a `git` command there is
  refused to a session that stands in a worktree.
- `gh project` and GraphQL on a board are refused with the usual token; `tools/board.py` is the route.
- A chained command with a push that names no branch is refused by the git guard: commit
  and push in two calls, and name the branch.
- Skill use is counted from the transcripts by the `Skill` call's id, and a typed command by its timestamp:
  without that, copies made it 24 where 5 was right. Pool of four processes, 9 seconds.
- `tools/update_vendor_skills.py` has no mark for a skipped update: it stays in the weekly report (#43).
- A reviewer started while this session stands in its state worktree is refused `git -C` on another worktree:
  leave with `ExitWorktree` (keep) first. For a PR whose builder's worktree has moved on, the packet says to
  read the tree by commit.
- The vendor check on a PR's tree: `git archive <head>` into a scratch folder, then that copy's
  `tools/update_vendor_skills.py` with no argument, by the main checkout's interpreter.
- `main`'s run is read with `gh run list --event push --commit <sha of origin/main>`.
- An idle builder still holds its worktree's lock: `claude stop <short id>` first, then the closeout's dry run.
- A builder's security-review agent gets its diff only by the prompt that `references/builder.md` gives since
  PR #578; a brief need not repeat it.
- Skill copies reach a session from three places: the live links, a real folder beside them, and Ben's account uploads under
  `plugins/synced`. The settings file marks the uploads off, and the app offers them all the same (issues/613 issuecomment-8187380514).
- `deep-research` is no skill of this repository: it comes with the Claude desktop app (pull/583 issuecomment-8150496333).
- The account's uploads serve claude.ai and Cowork, where this machine's skill links do not reach (issues/613 issuecomment-8188397423):
  never propose removing one as a mere copy.
- The catalog's `grill-me` and `grill-with-docs` only call `grilling` and `domain-modeling`; alone in an account they do nothing.
- A builder's message can miss this session while it stands idle: the builder of #596 did not find it in the session
  list (2026-12-28). The builder's state-back on its ticket holds the report: look there and at `gh pr list`.
- `ListPlugins` and `ListSkills` show what Ben's account holds: a catalog skill is a plugin there, an upload has an id that begins with `skill_`.
- Claude's help pages do not say how a plugin's skill is told from an upload of the same name, in claude.ai or Cowork (issues/625): the old
  one is switched off first. Uploads are listed at claude.ai/customize/skills/yours.
- Whether a session reads a rule is counted by its tool calls that name the file: 1,089 of 1,094 for the preferences (issues/613
  issuecomment-8189217665).
- The builders' settings allow `git restore` with `--source origin/main` only, and Ben kept it so for #655 (issuecomment-8228928944): a brief
  says to run the new tests before the script is changed, so that no file has to be taken back. They also refuse a shell line that
  names `update_vendor_skills.py` before `--apply`, a search or a commit message too: the Grep tool and body files do it.
