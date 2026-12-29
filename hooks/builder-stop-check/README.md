# builder-stop-check

A `Stop` hook for builder sessions only: it refuses a builder's stop once when the branch holds work that is not on GitHub (a commit not pushed, or no PR), and the second stop always passes. Built on #363, where builders on recent host versions ended their turn at the security review before the push, and nothing told the manager.

## What it does

The script reads the hook's JSON from stdin and the repository its top-level
`cwd` names (else the folder the hook runs in). Six rules:

1. `stop_hook_active` true: exit 0. It nudges once and never holds a builder.
2. No commit of the branch's own beyond `origin/main`: exit 0.
3. It refuses the stop when the branch's tip is not the tip of
   `origin/<branch>` (or there is none), or when no PR exists for the
   branch in any state (one `gh pr list --head=<branch> --state all` call,
   capped at 15 seconds).
4. Any read that fails or times out exits 0: a failed read never holds a
   builder. A detached HEAD, a missing `origin/main`, a missing or failing
   `gh`, and stdin that is empty or not a JSON object all count. Two of
   these branches fail open and no test covers them: `gh` still running
   at the 15-second cap, and a `rev-parse` exit other than 0 or 1.
5. A refusal is exit code 2 with the reason on stderr. The first line is
   fixed, so transcripts can be counted by it:

   ```text
   builder-stop-check: this branch has work that is not on GitHub.
   ```

   The lines after it name what is missing (the push, the PR), then: push,
   open the PR, post the state-back comment and message the manager; or, if
   the builder parked on purpose, stop again.
6. It only reads: no write, no push, no fetch, no network call but the one
   `gh` read. `origin/<branch>` is read as the local clone last saw it.

Needs `git`, `gh`, `awk`, `sed` and `timeout` (Git Bash and Linux have them).
No `jq`.

## Install (the owner, by hand, per project)

It runs for builders and nobody else, so it is registered only in a
project's builders' settings file, never in `~/.claude/settings.json`.

1. After the merge and the closeout pulls, link the folder into
   `~/.claude/hooks/builder-stop-check` with `tools/relink_live.ps1`, as
   the repo README's Installation section gives it (`-Source` names the
   checkout; `-Apply` makes the links). A machine set up after this hook
   was merged has the link already.
2. In each project's builders' settings file, add this `hooks` key at the
   top level, beside `permissions` (merge into an existing `hooks.Stop`
   array if there is one):

   ```json
   "hooks": {
     "Stop": [
       {
         "hooks": [
           {
             "type": "command",
             "command": "$HOME/.claude/hooks/builder-stop-check/builder-stop-check.sh",
             "timeout": 30
           }
         ]
       }
     ]
   }
   ```

   `Stop` takes no matcher. The same entry stands in
   `plugins/session-dispatch-managers-build-review/templates/builders.settings.example.json`.

## The host's contract it relies on

Read by the planner from the host's hooks documentation
(<https://code.claude.com/docs/en/hooks>) on 2026-11-29: stdin holds
`session_id`, `transcript_path`, `cwd`, `permission_mode`, `hook_event_name`,
and for `Stop` also `stop_hook_active` and `last_assistant_message`; exit
code 2 blocks the stop and stderr is what the session reads; on Windows a
command hook runs in Git Bash; the host ends the turn anyway after eight
refusals in a row.

**Not documented:** whether a `Stop` hook runs in a background session. The
script cannot prove it. The manager checks it at the first builder dispatched
after the owner has added the entry, and posts the result on #363.

## Tests

`tests/test_builder_stop_check.py` builds a temporary repository per case,
writes `origin/*` refs with `git update-ref` (no remote, no network) and puts
a `gh` stub first on `PATH`. It runs in CI on Ubuntu and Windows. Locally:
`python -m pytest -q tests/test_builder_stop_check.py`.
