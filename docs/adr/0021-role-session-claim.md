# A role session is known by its kind, its project and its state branch, and claims its role

- Status: accepted, revised (Revision 1, 2026-12-24: how the session is told)
- Date: 2026-12-23
- Scope: `plugins/owner-queue/` (`hooks/sessions.ts`, `hooks/register.tsx`,
  the README); the rule text on the Session line across a clear in
  `session-rules`' `references/parking.md` and `templates/NEEDS-OWNER.md`
- Ticket: tools #351, with #354, #225, #345 and #395; Revision 1: #439

## Context

The owner-queue mod tracked a session only when its start hook reported an
agent role on a list of four names. In the desktop app, where every role
session runs, no agent role is passed, so no role session was tracked (#354).
After a `/clear` the mod moved a session's queue entries and records by a
re-key: it kept the ended id in memory and moved everything to the next id
the same process answered, giving up after 60 seconds. In the desktop app a
clear reaches the hooks as a new start in what the mod sees as a new process,
so that re-key never ran there (#351, the planner's research of 2026-11-29).
Two tickets patched it: #225 (a second clear lost the middle id) and #345 (a
failed re-key was a toast the session never read).

## Decision

- **Three kinds:** planner, manager, assistant. A text gives a kind when it
  holds exactly one of the three words. The list of role names goes.
- **A role is known by its kind, its project and its state branch.** The
  project is the queue file path the mod already finds for the session's
  folder. The state branch tells apart two roles of one kind in one project,
  such as two managers (the owner's approval recorded on #398, 2026-12-23).
- **Three ways in, each ending in one claim:** the session's first prompt,
  when it is a start line (it begins `Act as the` and holds `state branch`,
  typed or sent by another session in its frame); the command
  `/owner role`, with a kind and, where needed, a state branch; an agent role at the start, which
  gives the kind and waits for the first prompt for the branch.
- **The claim takes over from the last session of that role:** every earlier
  record of the same kind, project and branch that no claim has ended, with
  its `Session:` lines, its delivered, noted and done records, its Bring to
  chat requests (sent again), its start line and, for a planner, the queue's
  planner registration. Each record taken over is marked ended. A running
  session whose record was ended stops tracking and is told so.
- **An id that changes inside one process** claims again by itself.
- **A take-over that stops part way is said in the session's prompt,** with
  what was not moved; a failed read counts as stopped.
- **The re-key by a previous id is retired,** with its wait and its toasts. A
  session with no role is no longer moved at a clear.
- **After a clear the owner types the start line, or a manager's planner
  sends it (#427), and the claim runs from it.** The mod sends nothing into a just-cleared chat: in the desktop app a
  clear ends the old session with reason `other` and the new one starts only
  at its first message, so no route the mod has could send it there (the
  planner's ruling on #351, 2026-12-23).

## Not built, and why

- **A boundary file written at the prep** (the ticket's first candidate): a
  second copy beside the state file, which the owner had dropped once (#217,
  #262), and it could not cover a clear with no prep.
- **The previous id from the first line of the new session's transcript:**
  the transcript's format is documented as internal, and the file does not
  exist when the start hook runs.
- **A listed name in every start line:** every project's start line would
  change, and the mod would need a release for each new project. The shape
  and kind match needs neither.

## Consequences

- A role session is tracked from its start line in the desktop app, with no
  new step for the owner.
- The match is loose by design: any first prompt of the start line's shape
  claims the role. A message that only quotes a start line does not.
- A cleared session restarts only when the owner types its start line. A
  restart by the mod is a ticket of its own, with the routes that are left.

## Revision 1 (2026-12-24): how the session is told

Ticket: tools #439, mod 0.15.0. Where this section differs from the text
above, this section is current.

**What changes.** The text above says that a take-over that stops part
way, and a lost role, are said "in the session's prompt", and the mod put
the role line there too. A live session keeps the composed prompt of its
first render, which it stored before the claim, so a session that claimed
by its start line was never told that it holds the role.

- **The session is told by `additionalContext`.** The role line, the
  stopped take-over, the records left alone and the lost role are handed
  over from the mod's `classic.UserPromptSubmit` hook, the route Bring to
  chat uses, beside the prompt. The composed prompt keeps only the
  session's own id. After a `/clear` that keeps the process, the new id's
  claim runs first, at that prompt.
- **A line goes when its text differs from what that session id was last
  sent:** once per change. A new id has been sent nothing. A compaction
  empties the list, so the lines that are true go again with the next
  prompt.
- **A line that stops being true is taken back, once.** A line handed over
  with a prompt stays in the conversation, and three of the four ask the
  session to do something. When a `stopped`, `unbranched` or `lost` line
  was sent and is no longer true, a later prompt carries one line saying
  that the earlier one no longer holds (the planner's ruling on #439). The
  role line has none. A changed text of a fact still true is sent and takes
  nothing back.
- **Only a claim that finished ends a fact,** and only a fact about the
  role it claimed (its kind and, for a line that names one, its branch).
  A claim that could not read every session record whole, or stopped part
  way, or was of another role, leaves the line as it was sent. A compaction
  empties the list, so a fact that ended just before it is not taken back.
- **A session opened again after another session claimed its role** finds
  its own record `ended`. It is told so with its next prompt, once, as a
  running session is; no claim, take-over or end mark changes, and it does
  not take the role back by itself (the planner's ruling on #439, F10 of
  PR #440).
- **A start line that another session sends** (a manager's planner at a
  reset, #427) does not claim live yet, so it is not told either; that is
  #443. The decision above still names it as a way in.
