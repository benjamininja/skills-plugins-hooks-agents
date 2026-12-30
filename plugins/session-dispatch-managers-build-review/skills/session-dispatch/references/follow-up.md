# Watch a builder, and follow it up

## Watch

- `claude agents --json`: `status`, `state` and `waitingFor` per
  session.
- The session's transcript file. `claude logs` is not readable.
- Event-driven: a park, a PR reported green, a stopped or idle builder.
  One fallback look after 60 quiet minutes. No polling.

## Follow up

Only for a builder this session dispatched, on the same ticket.
While the builder is listed, use SendMessage. Otherwise, from the
builder's worktree, run `claude --resume <sessionId> --bg <message>`
with no flags, through `scripts/resume_plain.ps1 -Worktree <worktree>
-SessionId <sessionId> -MessageFile <file>` (it reads the CLI's path from
the project's `.claude/dispatch.json` only when the owner has listed
that project in `dispatch-projects.json`, as `dispatch.ps1 -Apply`
requires, else it uses `claude` on PATH; it refuses a missing worktree,
a session id that is not a session id or starts with a hyphen, and a
message with a double quote, a leading hyphen or a trailing backslash,
and prints `exit: <code>`). Never resume a builder that is still running, and never
pass flags: either one starts a copy without the builder settings.
The message holds no double quote.
A builder that ended at its save at 300K, or when the owner ended the day
(`session-rules`, `references/builder.md`, "A builder's state"), is replaced, not resumed. Run `claude stop <its short id>`, check
that the row has left `claude agents --json`, and that its commits are
pushed. Then run `dispatch.ps1` with the same `-Name`, tier and
`-Profile`, with `-Heavy -Wait` if its brief says so, in the background as
`dispatch.md`, "A heavy start waits in the line", says, with `-NoSetup`, and, in a
project whose `dispatch.json` has `builderToken`, with the same `-Ticket` (or
`-NoTicket '<reason>'` for a job in no plan), which `-Apply` needs there: the
worktree keeps its branch, its files and the environment of the first
run. The brief says to go on from the ticket's last state-back, and links
the decisions that count (`session-rules`, `references/ticket.md`).
If a resume starts a copy anyway, stop that copy at once with
`claude stop <its short id>`, check that it is gone, and record it on
the ticket. The copy and the builder can share a name, so tell them
apart by id: the builder's is the first 8 characters of the session id
on the `started:` line, and the copy is the other row. Never stop by
name.

## When GitHub refuses a builder

Only in a project whose `dispatch.json` has `builderToken`. What the builder
does is in `references/builder.md` of `session-rules`, "When GitHub refuses
the login".

- **A dead token.** The manager runs `scripts/app_token.py status` with the
  project's interpreter. In use: `scripts/app_token.py renew <main checkout>`.
  Not in use, as it is when the project's last dispatch was more than 12
  hours ago: `scripts/app_token.py start <main checkout>`. On `renewed` it
  tells the builder to go on. Exit 75 means that another run holds the lock:
  once more after a minute. Any other end is parked with the script's last
  lines.
- **A commit that changes a workflow file.** The manager reads every change
  under `.github/workflows/` in `origin/main...<commit>` against the brief,
  then pushes that commit and no later one, with its own login:
  `git -C <worktree> push origin <commit>:refs/heads/<branch>`. It is not
  pushed, and goes to the planner, when it changes a workflow file the brief
  does not name, or when a workflow in it has a job or a check named
  `re-proof`, `statuses: write`, `checks: write` or `write-all`: such a
  workflow could set the mark (`session-rules`, `references/merge.md`).
