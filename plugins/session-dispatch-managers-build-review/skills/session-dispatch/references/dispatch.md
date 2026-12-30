# The dispatch

## What the script does

`scripts/dispatch.ps1` (Windows PowerShell), from the plugin's folder:

```
dispatch.ps1 -Name <name> -Tier <haiku|low|medium|high> -PromptFile <file>
             [-Profile <name>] [-TurnCap <n>] [-Base origin/<branch>]
             [-FullSetup] [-NoSetup] [-Heavy [-Wait]] [-OverrideReason <text>]
             [-Ticket <number or full issue URL> | -NoTicket <reason>]
             [-Project <folder>] [-Apply]
```

`-Name` begins with the lane's builder prefix and the ticket's number
(`session-rules`, `references/lanes.md`), or, with no lane table, with
`<project>-` and the number. `-Ticket` is the ticket the dispatch is for: the script reads its body,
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
    and at work, with the test runs of step 12, as there are heavy places,
    and names them all. The places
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
    passes the line, and a run with it does not wait.
12. A test run's place (tools #648): `scripts/heavy-place.ps1`, run by a
    builder's browser test where `CLAUDE_HEAVY_PLACE` is set, waits in the
    same line and holds a place while the test runs (README, A test run's place).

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
