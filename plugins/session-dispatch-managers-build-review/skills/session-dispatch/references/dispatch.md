# Dispatch, watch, follow up, close out

## What the script does

`scripts/dispatch.ps1` (Windows PowerShell), from the plugin's folder:

```
dispatch.ps1 -Name <name> -Tier <haiku|low|medium|high> -PromptFile <file>
             [-Profile <name>] [-TurnCap <n>] [-Base origin/<branch>]
             [-FullSetup] [-NoSetup] [-Heavy [-Wait]] [-OverrideReason <text>]
             [-Ticket <number or full issue URL> | -NoTicket <reason>]
             [-Project <folder>] [-Apply]
```

`-Ticket` is the ticket the dispatch is for: the script reads its body,
author, last editor and time of last edit in one GraphQL call, and refuses
unless the author and the last editor, if any, are the login `gh` is signed in
as (type `User`: an App with the owner's name, or a name that begins with it,
does not pass), or if the body was edited by an account that no longer exists,
or if the answer cannot be read. It
prints the ticket's `Tier:` and `Profile:` lines and one line where `-Tier`
or `-Profile` differs from them; the run goes on, since a stage can set a
higher tier than a ticket. `-NoTicket '<reason>'` is for a job in no plan; the
reason is printed. In a project whose `dispatch.json` has `builderToken`,
`-Apply` with neither is refused, and the start first runs
`app_token.py start`, after the holds and before anything is made (see the
plugin README, "The builders' GitHub token"). There the start is also refused
when the builders' settings file, or the shell that runs the script, holds
`GH_TOKEN` or `GITHUB_TOKEN`: `gh` takes them before the builder's own
folder. The owner clears the variable in that shell. Without `builderToken` nothing
else changes, and `-Ticket` works the same when it is given.

It is a dry run unless `-Apply` is given. The dry run does not fetch: it
prints the base (`origin/main`, or the brief's `Base:` line passed as
`-Base`) with its commit as of the last fetch. In order:

1. Reads `<main checkout>/.claude/dispatch.json`. No file, no run.
2. Takes the tier's model, effort and turn cap. No tier, no dispatch.
   `-TurnCap` may only lower the cap; a value above it, zero or a
   negative is refused.
3. Reads the prompt file. A double quote in it is refused: PowerShell
   cuts a prompt off at the first one.
4. Reads `permissions.deny` from the builders' settings file the config
   names. The same rules are passed to the session with
   `--disallowedTools`, so the list is kept in one place. The settings
   file stays the fence; the flag can only deny, and it holds even if
   the file is not read.
   With `-Profile`, it reads that profile from the config's
   `buildersProfiles` file: its allows go on `--allowedTools`, its
   denies after the shared ones, and its `baseSettings` file, if any,
   takes the shared file's place on `--settings` only if it holds every
   shared deny. An unknown profile is refused. See the plugin README,
   Profiles.
   With `-Apply` it first checks that the main checkout is on the
   owner's list, `<user profile>/.claude/dispatch-projects.json`, and
   refuses if it is not.
5. Runs `git fetch origin` in the main checkout (it moves no file and not
   the checkout's branch), then makes the worktree
   `.claude/worktrees/<name>` on branch `worktree-<name>`, with no
   upstream, at the base: `origin/main`, or `-Base origin/<branch>` for a
   brief whose `Base:` line names the branch of an open PR in this
   repository. The base is read as `refs/remotes/<base>`. A failed fetch
   or a missing base refuses, and nothing is started. A worktree already
   there is left as it is, and no fetch is made for it.
6. Runs one of the config's two setup lists in the worktree, by the
   brief's `venv:` line. `setup`, the light list, runs by default, for
   `venv: light`. The manager passes `-FullSetup` for `venv: full`: it
   runs `setupFull` in place of `setup`, and an empty or missing
   `setupFull` is refused before step 5, so nothing is made. The manager
   passes `-NoSetup` for `venv: no`: no list runs, and it wins over
   `-FullSetup`. The dry run prints the list's name and its lines. A
   missed `-FullSetup` is not caught here: the builder's work fails at
   the first missing package. See the plugin README, Setup.
7. Starts the session in the background from the main checkout, in
   `dontAsk` mode, with the config's agent. The prompt is the config's
   read line, the brief, then "Or stop after N turns." That sentence is
   advice, not a limit: the start command has no turn-limit option, so a
   session that runs past it is stopped by hand.
8. Before step 5 it reads `claude agents --json` and sets aside the ids
   of rows already named `<name>`; if that read fails, nothing is
   started. After step 7 it reads the list every 2 seconds, for up to
   30 seconds, until a row that is not one of those has a pid, a status
   and the worktree as its cwd. (A new row names the main checkout, with
   no status, for the first few seconds. The default list holds live
   rows only: an exited or stopped session leaves it.) A list that
   fails to read, or is empty, counts as a look that failed; the next
   look follows. If 30 seconds pass without a good row, it runs
   `claude stop <short id>` (the row's `id`, not its `sessionId`) on
   each new row, then reads the list every 2 seconds, for up to 10
   seconds, until the row has left it, and refuses with what it saw:
   stopped and gone, or the row still listed, or the list unreadable,
   with the short id and what to do by hand. If it never read the list,
   or saw no new row, it says the session may be running and that
   nothing was stopped. Look before a second try.
   On a good dispatch it prints `started: <name>, pid <n>, session <id>`,
   and a `warning:` line if another new row has the same name.
9. Right after that first read, and before step 5, the memory hold:
   it reads the available memory (`scripts/read-memory.ps1`) and counts
   the project's live builders (rows under its `.claude\worktrees`). The
   floor is the config's `memoryFloors` value at that count (default
   the one value `7168`, the same at every count; a longer list in the
   project's config still rises with each live builder, and past the end
   each builder adds the last step).
   With `-Apply`, available memory below the floor, or a failed read,
   refuses and makes nothing; the paging rate and the commit share are
   printed on the same `memory:` line and decide nothing. A dry run
   prints the line and a `hold:` line, and refuses nothing on memory.
10. With `-Heavy` (the brief's `Heavy: yes`), the heavy hold: it refuses
    when as many live builders of the listed projects are marked heavy
    and at work as there are heavy places, and names them all. The places
    are the key `heavyPlaces` of the owner's list, a whole number from 1
    to 3; without the key there is one, and any other value is refused,
    with the file and the value named. The `heavy:` line prints how many
    places there are and how many are taken. A heavy builder whose rows all say `status: idle` holds
    nothing, whatever their `state` is; the script names it as passed
    over. A row with another status or none, and a dispatch still in its
    setup, hold. The mark is a file in the builder's worktree admin folder, which
    the script writes and git removes with the worktree. With
    `-OverrideReason <text>` (the owner's word, for that dispatch only)
    the holds print the figures, `override` and the reason, and let the
    run go on; every other refusal stands. See the plugin README, The
    memory hold.
11. With `-Heavy`, the heavy line (tools #550): heavy starts go in the
    order they asked. A heavy `-Apply` without `-Wait` is refused (the line
    hold) while as many starts wait as heavy places are free; the refusal
    names who is first. `-Wait`, only with `-Heavy` and `-Apply`, takes a
    place in the line when a hold stands, looks again every 60 seconds and
    goes on when no hold stands; before anything is made it reads the
    owner's list, the ticket, the rows, the memory and the worktree again.
    The longest wait is 8 hours. Heavy starts go one at a time from their
    last look to their mark (the go lock); one that meets another in those
    seconds waits a look, or without `-Wait` is refused. The override
    passes the line, and a run with it does not wait. See the plugin README,
    The heavy line.

Run it from PowerShell, never from Git Bash: Git Bash rewrites a prompt
that starts with a slash into a path.

## A heavy start waits in the line

- **The start check and the owner's go come first,** as for every start.
  Then a heavy start (the brief's `Heavy: yes`) is made with `-Heavy -Wait
  -Apply`, in the background, so that the app wakes the manager when the
  run ends. A run that waits is no held dispatch for the owner: it is in
  the line, and the manager tries nothing again by hand, writes to no
  other manager about a turn and asks the owner nobody's turn.
- **Its Saved names the waiting run** (the builder's name and since when).
  A reset does not wait for that run. A clear by tool and a chat that the
  app closes end it; a `/clear` typed by the owner does not
  (`session-rules`, `references/reset.md`). An ended run's place keeps its
  turn for 30 minutes: the fresh session reads its Saved and starts the
  same line again within 30 minutes, and gets the old turn back. If that
  start is refused with "already waits", the run still waits: it stays
  named in Saved and is not asked again.
- **The manager stops its waiting run** when the day ends, when the ticket
  is held, and when its go is taken back.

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
"A heavy start waits in the line" says, with `-NoSetup`, and, in a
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

## Close out, only when a builder has stopped

Never while it is still running. Two cases only: a builder this session
dispatched, and the worktree of a planner's or a manager's own PR that
this session merged on the owner's word, which that word covers. The
second is the worktree `closeout.py <main checkout> --list` shows as
`would remove (merged, PR #<n>)` for that PR; the script's checks
decide, and a refusal goes to the owner's queue. The pull, the dry run,
the same line with `--apply` and the branch sweep run for it as for a
builder; `claude rm` does not, the role session goes on. A
worktree on a `state/` branch is never removed.

1. For each open PR of that builder: re-prove Green, post the output on
   the PR, then squash-merge it with `gh pr merge <url> --squash`, never
   with `--delete-branch`: `gh` would remove the worktree before the
   script's checks. The script removes the worktree and the sweep of
   origin (below) deletes the branch on GitHub; a `state/*` branch is
   kept. A PR that is not green is not merged; it is listed for the owner.
   On a PR the repo's ruleset reviews, start the reviewer before the
   re-proof is posted, and run the one round (`session-rules`,
   `references/code-review.md`). On a PR in the two-pass class (a high
   tier, 600 lines or more, a `Review: two` line, or the owner's word;
   a document review only by the last two),
   start both passes at once and merge their findings into one list
   first. Green waits for the round. The builder answers through Follow
   up, above.
   For a builder dispatched with `-Profile probe`, first read its
   `builder-state/probe.py` against the hosts its brief names: its
   `ALLOWED_HOSTS` must hold no other host and be checked on every
   request and redirect hop, and the script must change no data.
   Anything else is listed for the owner.
   For a builder dispatched with `-Profile oneshot`, first read its
   `builder-state/oneshot.py` against the data its brief names and the
   copy it posted on its ticket: the script that ran must be the one the
   owner answered, and change nothing else. Anything else is listed for
   the owner. The same read is made earlier too, before the run's entry
   goes into the owner's queue and before the owner's answer is relayed
   (`session-rules`, `references/parking.md`, Relayed answers).
2. `git pull --ff-only` on the main checkout. If that checkout is not on
   the main branch, run `git fetch origin` there instead and say so: the
   closeout script reads the main branch from the remote.
3. Right after the merge and the pull, with no separate word from the
   owner, run the closeout script for that builder (below): the dry run,
   then the same line with `--apply`. Name each other branch the builder
   opened a PR from with `--branch`. Never remove a worktree or delete a
   branch of a builder any other way.
4. Only when the script printed `removed` for that builder, run
   `claude rm <id>`. A refused worktree keeps its session, so the owner
   can resume it to finish the work.
5. Then run the branch sweep (below): `closeout.py <main checkout>
   --branches`, the dry run, then the same line with `--apply`. It
   deletes only a local branch no worktree holds whose tip is a merged
   PR's, by the same merged test as step 3, and then the same for the
   branches on origin (below). A branch it keeps is reported
   with its reason and is never deleted another way. The first apply run
   of the sweep in a project is made on the owner's word; until that word
   is given, the manager runs the dry run only and reports its count
   line.
6. State-back, then report to the owner with the commands and their
   output. The script's `refused, for the owner queue:` list goes to the
   queue as one entry.

An `in use` refusal: close any terminal or editor in the folder, check
that the builder's session has ended, and run the script again. A second
`in use` refusal is listed for the owner. Anything unmerged, uncommitted
or not that builder's is listed for the owner and left where it is.

## The closeout script

`scripts/closeout.py` (Python 3.8 or later, standard library only), run
with the project's interpreter as one plain command:

```
closeout.py <main checkout> <builder name> [--branch <name>]... [--apply]
closeout.py <main checkout> --list
closeout.py <main checkout> --branches [--apply]
```

Without `--apply` it is a dry run and changes nothing. Its first line
names the git version. It acts only on a worktree that
`git worktree list --porcelain` names and that sits directly under
`<main checkout>/.claude/worktrees`, and removes it only when all hold:

- **merged:** the branch's tip is the head of a PR merged into the main
  branch (a PR merged into any other base does not count) or an ancestor
  of one, or the tip (a detached one too) is on the remote main branch and
  so holds no commit of its own; a detached HEAD also passes when it is
  exactly a merged PR's head. `git cherry` is not used: it shows every
  commit of a squash of several as missing;
- **clean:** `git status --porcelain --untracked-files=normal
  --ignore-submodules=none` prints nothing, so no config hides an
  untracked file or a submodule change. Ignored files
  (`.venv`, `builder-state/`) leave with the worktree. Two kinds of line
  hold no content and do not refuse (the owner's word, #250): a path
  modified in the working tree only whose `git diff` is empty (a
  line-ending effect, as `tools/build_catalog.py` leaves `CATALOG.md`),
  and a tracked path deleted from the working tree only. In an apply run,
  after every other check, the script restores exactly those paths with
  `git restore --worktree`; if the status is then not empty, it refuses
  and removes nothing. A staged change, an untracked file that is not
  ignored, a real diff or a conflict refuses;
- **not locked, or a stale session lock:** a stale session lock is the
  one Claude Code leaves on a builder's worktree after `claude stop` has
  killed the session's process (#360). It counts only when its reason
  is exactly `claude session <name> (pid <n>)`, with `<name>` the
  worktree's own folder name, no process with that id is running (a
  running process of any kind with that id refuses), and the process
  check gave a clear answer. In an apply run, once every other check
  has passed, it checks the process again, runs `git worktree unlock`
  on that one worktree, and removes only if the lock is then gone; if
  the unlock fails it prints git's line and removes nothing. A dry run
  says it would release the lock and names the process id. Every other
  lock refuses with its reason printed. Such a lock is removed by hand
  only when the manager has checked that the session's process is gone;
  a manager never unlocks a worktree whose session process is running;
- **its HEAD can be read:** a record whose HEAD git cannot read is
  `no readable HEAD` and is never judged further. It is repaired outside
  the script;
- **no open PR:** a branch with an open PR is `open PR`;
- **its `.git` file is the main checkout's:** it points to the main
  checkout's record of that worktree, and the record points back. Only
  then does any git call run against it;
- **no link out:** no junction or folder symlink in it points out of it,
  no link fails to resolve, and its top folder is not a link;
- **not in use** (Windows, at apply time): it renames the folder to
  `<name>.closeout-inuse` and back. An open file or a process running in
  the folder stops the rename, before anything is deleted.

There is no force option. Its only deletes are `git worktree remove`
without `--force`, then `git branch -D` of the builder's branches on the
same merged test, and the branch sweep's `git branch -D` (below); its only other writes are the restore above and the
unlock of a stale session lock, and the sweep's `git push origin --delete`
of a branch on origin (below). It never fetches, pushes anything else, unlocks any
other lock, prunes or deletes any other remote ref. It prints
`removed` only when the folder is gone and git no longer lists it,
whatever git's exit code; otherwise it prints what is left and exits 3.
When any git read it needs fails, the verdict is a refusal with that
reason. One `gh pr list --state all` call gives the merged and the open
PRs; if `gh` fails, nothing is removed. A merged PR head that is not local is
`unknown`, with the fetch to run (`git -C <main checkout> fetch origin
pull/<n>/head`); run it, then the script again. The main branch is read
from `refs/remotes/origin/HEAD`, so the pull or the fetch of step 2 comes first.

Exit codes: 0 done (or, in a dry run, would be); 1 something refused or
unknown; 2 the run itself refused; 3 a removal or the in-use check did
not finish.

**List-only mode** changes nothing. It prints every worktree git knows
with its verdict, whoever made it (a builder's, a planner's, a state
branch, one the app made), every folder under `.claude/worktrees` that
git does not know (never removed, scanned for links), and ends with one
count line, one bucket per worktree, then the count line of loose
branches (the branch sweep, below), read the same way:

```
count of worktrees: merged and still there <n>; no commit of its own <n>; unknown <n>; open PR <n>; locked <n>; no readable HEAD <n>; refused for another reason <n>; outside the folder <n>
count of loose branches: merged <n>; open PR <n>; tip differs from its merged PR's head <n>; PR closed without a merge <n>; no PR <n>; could not be checked <n>
```

A worktree outside the folder is printed and counted, and never acted
on. The manager runs list-only mode at every state-back and writes the
count line into the state file. A running builder's worktree is
normally locked by git and counts as locked; an unlocked worktree just
dispatched counts as "no commit of its own", so read that number
against the builders running. A folder git does not know, or a git
record whose folder is gone, is listed for the owner; pruning stays the
manager's command. Closeout itself stays for a builder this session
dispatched and for the worktree of a planner's or a manager's own PR
this session merged on the owner's word: for the first cleanup, the
owner names from the list any other worktree.

**The branch sweep** (`--branches`, #378) acts on loose branches: local
branches that no worktree holds, the main checkout included. It prints
each with its verdict and a count line by verdict. Without `--apply` it
changes nothing. With `--apply` it deletes, with `git branch -D`, each
branch whose verdict is `merged`, one line per branch deleted, and only
when all of these hold:

1. no worktree holds it, by `git worktree list --porcelain` read in the
   same run, and read again right before the deletes;
2. it is not the main branch, read from `refs/remotes/origin/HEAD`;
3. it is merged by the builder's test above, and no weaker one: its tip
   is the head of a PR merged into the main branch or an ancestor of
   one, or its tip is on the remote main branch and holds no commit of
   its own. A PR merged into any other base does not count;
4. it has no open PR;
5. every read the verdict rests on gave a clear answer. One `gh pr list
   --state all` call serves every branch. If `gh` fails, times out,
   prints no JSON list, or prints a list as long as its limit (so it may
   be cut short), no branch is deleted and each is `could not be
   checked`. Nothing is read as merged because it was not found.

A kept branch is printed with its verdict and reason: `open PR`, `tip
differs from its merged PR's head`, `PR closed without a merge`, `no PR`
(a PR merged into another base is reported here, by number and base) or
`could not be checked`. A kept branch is reported, never deleted another
way: it goes to the owner as its own ruling. If a delete fails, the
script prints git's line, goes on with the others and exits 1; a branch
that could not be checked also exits 1. A run that deleted nothing
because nothing was merged exits 0.

**The sweep of origin** (#389) follows the local sweep in the same run
and ends with its own line, `count of remote branches:`, the same
verdicts plus `left alone (state/ or held by a worktree)`. It reads the
branches with `git ls-remote --heads origin` (a read; it fetches
nothing). With `--apply` it deletes a branch on origin, one `git push
origin --delete <name>` and one printed line each, only when all hold:

1. its tip is the head of a PR merged into the main branch, or an
   ancestor of one. A tip that only sits on the remote main branch is
   kept: this is narrower than the local test. A tip not held locally
   is judged by equality with a merged PR's head alone; any other such
   branch is `could not be checked` until `git fetch origin` brings it;
2. it has no open PR and is not the base of one;
3. it is not the main branch and its name does not start with `state/`;
4. no worktree holds a branch of the same name, read again, with the
   tips on origin, right before the deletes; each push carries
   `--force-with-lease` on the tip read, so a commit pushed since is
   not lost;
5. every read gave a clear answer: `gh`, `git ls-remote` and the
   worktree list. If one fails, at the first read or at the second,
   none is deleted and the run exits 1.

Every other branch on origin is left alone. The first apply run against
GitHub is made on the owner's word, as the local one is.
