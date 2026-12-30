# session-dispatch-managers-build-review

A Claude Code plugin for a project that is worked by three kinds of
session: a **planner**, a **builder manager** and **builders**. The
planner sets a tier on each ticket; the manager starts a builder at that
tier with one script; the builder works in its own worktree and opens a
PR, which the manager re-proves and merges.

Made for Windows: the dispatch scripts are Windows PowerShell 5.1, and
`app_token.py` keeps its key in the Windows Credential Manager.

## What is in it

| Part | What it is |
|---|---|
| `scripts/dispatch.ps1` | Starts one builder. A dry run unless `-Apply` is given. Holds a dispatch the machine has no memory for. |
| `scripts/read-rows.ps1` | Prints `claude agents --json` for `dispatch.ps1`'s first read of the session rows, and only when given the config's `claude` command (a listed project). Found beside the script; nothing points it elsewhere. |
| `scripts/read-memory.ps1` | Prints the machine's available memory, paging rate and commit share as one JSON line, for `dispatch.ps1`. Found beside the script; nothing points it elsewhere. |
| `scripts/closeout.py` | Closes out one builder: removes its worktree and branch when they hold nothing unmerged or uncommitted, and says why when it refuses. `--list` counts leftover worktrees and loose branches. `--branches` lists the local branches no worktree holds and, with `--apply`, deletes those of a merged PR, then the same for the branches on origin, taking only a merged PR the login `gh` is signed in as opened and counting the rest on one line. A dry run unless `--apply` is given. See [Closeout](#closeout). |
| `scripts/save_state.py` | A role session's save in one call (#459): `save_state.py <state branch> <state file> [--check] [--start-line-from <file> [--pick N] --start-line-to <path>]`. Finds the `state/` branch's worktree, refuses when any other file is changed or staged there, counts the state file's Current block (to its Reference line) against 300 lines and 18,000 bytes as git commits it, fetches and stops when the remote head is not an ancestor of the local one, commits, pushes without force, reads the remote head back and, when asked, stores the start line whole so its file time moves (only a quote that begins `Act as the` and names this state branch). It also refuses a state file that is unmerged or holds conflict markers. `--check` stops after the count. It never writes the state file, never forces, never touches a branch outside `state/`. Exit 0 done, 1 a stop (the output says what is and is not saved), 2 refused. |
| `scripts/state_refs.py` | Lists every issue and PR a state file names, with its live state (#471): `state_refs.py [--repo owner/name] <file>` or `--ref <git ref> <path>`. Reads `#n`, `issues/n`, `pull/n`, `owner/repo#n` and full links (not fenced blocks, not `issuecomment-`), asks GitHub through `gh api graphql` 100 numbers a call, prints closed or merged ones under Next or Waiting first, then other closed, then open, and ends with the size of the Current block and the Reference part. It only reads. Exit 0 done, 1 `gh` failed, 2 file or repository unreadable. |
| `scripts/app_token.py` | Gets and renews the builders' one-hour GitHub token from the owner's GitHub App, and writes it into the project's `hosts.yml` (#507, step 1 of #191). Python's standard library alone. `dispatch.ps1 -Apply` calls its `start` action in a project with `builderToken` (#526); the owner's timer for `renew --due` comes in a later step of #191. Five actions: `store`, `start`, `renew --due`, `renew <project>`, `status`. See [The builders' GitHub token](#the-builders-github-token). |
| `scripts/resume_plain.ps1` | Resumes a stopped builder with a follow-up message and no other flag. The manager uses it for a follow-up when SendMessage cannot reach the builder. |
| `hooks/hooks.json`, `hooks/context-alarm.sh` | One command hook that tells a role session to prepare for a clear past 300,000 tokens, a builder to save its state and end its turn, and each to read its record first after a compact, and gives a compact's keep text (what the compact must keep) to each. Loaded with the plugin. See [The context alarm](#the-context-alarm). |
| `skills/session-rules` | The rules every role keeps: tiers, briefs, the "Never" list, a denied call, parking, who may merge. Any session may load it. It starts nothing. `SKILL.md` is what every role reads at a start; the text for one step (a ticket, a save, a review, a merge, a queue entry, a reset, a second manager's lane, the end of the day and its morning) and a builder's own rules are in `references/`, each read right before its step, a builder's at its start. |
| `skills/session-dispatch` | The manager's procedures that change things: dispatch, merging a builder's PR, closeout. Manual only (`disable-model-invocation: true`): the owner invokes it in a manager's session. |
| `templates/` | Blank files for a new project: three role files and the code reviewer agent, the config, the queue file, the project rules file, two state files, three example settings files, an example profiles file, a brief and a gap ticket. |

## Install

Point Claude Code at the plugin folder, as for any plugin under
development:

- one session: `claude --plugin-dir <this folder>`;
- every session: name the folder in `CLAUDE_CODE_PLUGIN_DIRS`, in the `env`
  block of `~/.claude/settings.json` and nowhere else (the `owner-queue`
  README, Install, says why and how to check).

For every session, `<this folder>` is the plugin's folder in the live clone
(the central README, "Installation"), never in a checkout where work is in
progress. A running session keeps the plugins it started with: quit the desktop
app fully, tray icon included, and start it again.

`claude plugin validate <this folder>` checks the manifest.

## What the project owner does by hand

**A project that is already set up,** on a new machine: its clone brings the
tracked files, so do not copy the templates of steps 3 and 5 over them. What it
lacks is in the central repository's `docs/setup/machine-layout.md`, step 6.

No agent creates or edits these files. The plugin's skills forbid it, and
the builders' example settings file denies it. The managers' example file
limits nothing in a desktop session (step 4): there the owner's user
settings, the app's own check and the "Never" lines stand.

1. Copy `templates/dispatch.json` to `<main checkout>/.claude/dispatch.json`
   and edit it. Without this file the script refuses to run.
2. Copy `templates/dispatch-projects.json` to
   `<user profile>/.claude/dispatch-projects.json` and list the main
   checkout in it. `-Apply` acts only in a listed project.
3. Copy the four agent files from `templates/agents/` to
   `.claude/agents/`: the three role files, and `pr-code-reviewer.md`,
   the read-only reviewer the manager starts at re-proof
   (`session-rules`, `references/code-review.md`). A project with a
   Supabase database may also copy the fifth, `supabase-look.md`, and put
   its own server's name in the `tools` line: a look-only subagent with
   no SQL tool, for the planner and the manager (tools ADR-0019). Copy
   `PROJECT-RULES.md`, `NEEDS-OWNER.md`,
   `PLANNER.md` and `MANAGER.md` to `.claude/memory/`. Add
   `.claude/memory/NEEDS-OWNER.md` and `.claude/memory/NEEDS-OWNER.md.*.tmp`
   to the project's `.gitignore`: neither the queue nor the copy that a
   stopped write leaves is ever committed. Fill in
   `PROJECT-RULES.md`: the project's list of proofs ("Green"), its own
   "Never" lines, its stages.
4. Write the builders' and the managers' settings files, starting from
   the two `*.settings.example.json` files. Add the project's proof
   commands to the builders' allow list. A desktop session does not load
   the managers' file (tools #228, the trial). The deny rules that bind
   every role alike (on starting or re-running a workflow, on a
   deployment that waits for approval, on setting or deleting a secret,
   on `--admin` and `--auto` at a merge, and on `--no-verify`) apply
   only where the owner pastes them by hand into the project's local
   settings file, `.claude/settings.local.json`, which every desktop
   session in the folder loads; the file's other deny rules and its
   allow rules count only in a terminal start with the file named. A new manager session
   shows that a deny rule applies by one harmless call that is refused,
   such as `gh run rerun --help`, where `Bash(gh run rerun*)` stands.
   The managers' file needs an allow rule for the script; the example
   has one. The builders'
   example's `Stop` entry needs the `builder-stop-check` hook linked
   first, as `hooks/builder-stop-check/README.md` says; a project
   without the hook leaves the entry out.
   A project whose sessions can reach a database server adds that whole
   server to the builders' deny list, one line, `mcp__<server>`: its
   tools are then offered neither to a builder nor to a subagent it
   starts (seen live on 2026-11-23, tools #247).
5. Add the line `builder-state/` to the project's `.gitignore`. A
   builder keeps its working notes there; its lasting state is its
   ticket and its commits.
6. Keep deny rules for every settings file, for `.claude/dispatch.json`,
   for the profiles file and for the list of projects in the builders'
   file, so a builder cannot change its own fence. The same lines in the
   managers' file apply only in a terminal start with it named; in a
   desktop session the owner's user settings, the app's own check and
   the "Never" lines stand there. The deny rules that bind every
   role alike apply from the project's local settings file (step 4).
7. Optional: write a profiles file and any base settings file it names,
   starting from `templates/builder-profiles.example.json` and
   `templates/research.settings.example.json`, and name the profiles
   file under `buildersProfiles`. See [Profiles](#profiles).
8. On GitHub, add the two branch rulesets. See
   [Server-side rulesets](#server-side-rulesets).
9. Optional: narrow the owner's own GitHub login to the project's
   repositories with a fine-grained token, after a test. The central
   repository's `tools/token_check.py` runs that test; it writes only a
   throwaway issue, label, commit, PR and two branches, and closes or
   deletes them (tools #204).
10. Optional: lint the real settings files for rules that repeat, shadow
    each other or never match (tools #192, checks 1 to 5 and 7). The
    central repository's `tools/settings_lint.py` reads the files and
    writes nothing. It prints one line a finding, `FAULT` or `NOTE`, and
    exits 1 on a `FAULT`, 2 on a file it can't read. Check 4 (an allow
    that starts with `*`) and check 5 (a rule of a settings file, not of a
    profile, left over from one ticket, worktree or `builder-state/` path)
    are always a `NOTE`:

    ```
    python <central checkout>/tools/settings_lint.py <builders settings> <managers settings> --profiles <profiles file> --base <builders settings>
    ```

    A profile that names `baseSettings` also needs
    `--base-for <profile>=<its base file>`. A file given only after
    `--base` or `--base-for` is read for check 7 and gets no check 1, 2 or
    3: name it among the files too, as the command shows for the builders'
    file, to lint it. CI runs the linter on this
    plugin's templates only; a real file is linted by this run, and its
    output goes to the owner as text. The owner adds any allow rule for it.

    The same script answers a question before a dispatch: what the rules
    do with each command of a brief. Put the brief's Bash commands in a
    file, one a line (an empty line or one that starts with `#` is
    skipped), and run:

    ```
    python <central checkout>/tools/settings_lint.py <builders settings> --commands <file of commands>
    ```

    Several settings files are added together, as the host does. A command
    is split at `&&`, `||`, `;`, `|`, `|&` and `&` outside quotes, and its
    answer is that of its worst part, one line a command (answer, command,
    the part, the rule): `REFUSED` (a deny or an ask rule matches), `UNSURE`
    (a redirection, a substitution, a variable set in front, a wrapper such
    as `timeout`, or `find` with an action), `NO RULE`, `RULE` (an allow
    rule matches, named) or `READ-ONLY` (`ls`, `cat`, `echo`, `pwd`,
    `head`, `tail`, `grep`, `find`, `wc`, `which`, `diff`, `stat`, `du`,
    `cd`; git's own read-only forms are not in the list, so they need a
    rule). Exit 0 when every command is `RULE` or `READ-ONLY`, 1 when one
    is not, 2 for a file it can't read. `REFUSED` is certain; `RULE` and
    `READ-ONLY` are not a promise, because the host has forms it does not
    document. PowerShell commands are not judged, and no profile is read:
    for a brief with a `Profile:` line the answer leaves out the profile's
    own rules. The checks do not run
    with `--commands`. A test runs the commands that the rule texts
    prescribe to every builder against the builders' template.
11. Before the project's first dispatch, run `claude` once in its main
    checkout and accept the trust prompt. Trust given in the desktop app
    did not count for the command line when this was seen (tools #358).
    Without it the first dispatch is refused after its worktree is made.
    The same dispatch, run again, takes that worktree over as it stands.

## The config, `.claude/dispatch.json`

| Key | Meaning |
|---|---|
| `agent` | The agent a builder runs as: a file in `.claude/agents/`, without `.md`. |
| `buildersSettings` | The builders' settings file, from the main checkout. Its `permissions.deny` list is also passed to the session. |
| `buildersProfiles` | Optional. The owner's profiles file, from the main checkout, for `-Profile`. See [Profiles](#profiles). |
| `claude` | The Claude CLI: a name on `PATH` or a full path. |
| `setup` | PowerShell lines run in the new worktree before the session starts, by default. Meant to be the light list. They run as written, which is why only the owner writes this file. See [Setup](#setup). |
| `setupFull` | Optional. The full list, run in place of `setup` only with `-FullSetup`. Empty or missing: `-FullSetup` is refused. |
| `memoryFloors` | Optional. A list of numbers of MB, the floors of the memory hold, by the count of this project's live builders. Empty or missing: the one value `7168`, the same floor at every count; a longer list of the project's own still rises with each live builder. See [The memory hold](#the-memory-hold). The script reads it and never writes it. |
| `readLine` | The first lines of every builder's prompt. No double quote. |
| `tiers` | Optional overrides of the tier table: `model`, `effort`, `turnCap` per tier. |
| `builderToken` | Optional. An object that gives each builder its own GitHub login, a GitHub App's one-hour token, in place of the owner's: `repository` (`owner/name`), `folder` (a full path outside every repository, where `scripts/app_token.py` keeps the `hosts.yml` that `gh` reads) and `app` (the App's short name as `gh` lists its pull requests, `app/<name>` without the `app/`: small letters, hyphens for spaces, not the display name; `closeout.py --branches` takes that App's branches as the owner's own, and reads a name of any other form as no App, with no message). With it, the builders' settings file holds `env.GH_CONFIG_DIR` with the same folder and no `GH_TOKEN` or `GITHUB_TOKEN`, and `dispatch.ps1 -Apply` gets the token first and needs `-Ticket` or `-NoTicket`. Without it nothing changes. The template has a note and no live key, because the scripts refuse an empty one. See [The builders' GitHub token](#the-builders-github-token). |

A key that starts with `//` is a note and is not read.

## Setup

The config holds two lists of setup lines. The script runs one of them
in the new worktree, after it is made and before the session starts,
each line as `powershell.exe -NoProfile -NonInteractive -Command <line>`
from the worktree's top. A line that exits non-zero refuses the
dispatch. Nothing is put in place of a name in a line, and each line is
a new process, so a variable does not carry from one line to the next.

| The brief's `venv:` line | The manager passes | The list that runs |
|---|---|---|
| `light` | nothing | `setup` |
| `full` | `-FullSetup` | `setupFull` |
| `no` | `-NoSetup` | none |

`-NoSetup` wins over `-FullSetup`. With `-FullSetup` and an empty or
missing `setupFull`, the dispatch is refused before anything is made:
no fetch, no branch, no worktree. A config with no `setupFull` key runs
`setup` as before when the switch is not passed. The dry run prints the
list's name and its lines. A missed `-FullSetup` is not caught by the
script: the builder's work fails at the first missing package.

**The main checkout's own `.venv` comes first:** the owner makes it, once per
project. For the central repository the commands are in its
`docs/setup/machine-layout.md`, step 6.

**The light form.** A light `.venv` is a venv made with the main
checkout's `.venv\Scripts\python.exe` and no pip, plus one `.pth` file
in its `Lib\site-packages` that names the main checkout's
`.venv\Lib\site-packages`, so the builder runs with the main checkout's
packages and installs nothing. Its limits:

- The `.pth` holds the main checkout's path as it was when the worktree
  was made. If the main checkout moves, or its `.venv` is rebuilt or
  deleted, the light `.venv` breaks with no error until an import fails.
- A setup line calls no program of the main checkout's `.venv` but
  `python.exe`. Its other programs (`pytest.exe` and the like) name
  their interpreter by an absolute path that may be stale; the light
  form runs everything as `python.exe -m <module>`.
- The `.pth` is written without a byte-order mark (`Set-Content
  -Encoding ascii`). Windows PowerShell 5.1 writes one with `-Encoding
  utf8`, and Python then reads a path that names no folder.
- So a main checkout whose path has a character outside ASCII cannot
  use the light list: its `setup` is the full list.
- A hook that makes its own environment, such as a `language: python`
  pre-commit hook, is not affected by either list.

## The owner's list of projects

The config file sits in the project, and its setup lines run as
written. A session that may run the script could otherwise make a
folder of its own with its own config and its own weak settings file,
and run the script there. So `-Apply` acts only where the main checkout
is named in `<user profile>/.claude/dispatch-projects.json`:

```json
{ "projects": ["C:/path/to/the/main/checkout"] }
```

The file may also hold the key `heavyPlaces`, a whole number from 1 to 3:
how many heavy builders (`-Heavy`) may be at work at once across the
listed projects. Without it the number is 1. The owner writes it by hand
(`{ "projects": [...], "heavyPlaces": 2 }`), and goes back to one by
deleting the line or writing 1. The template carries the key only as a
note, `//heavyPlaces`, which begins with `Optional`, so
`tools/drift_check.py` reads a real file with the key and one without it
as the same. Any other value is refused by the dispatch script, with the
file and the value named, and that refusal stops every dispatch of every
listed project, heavy or not, until the number is put right. A per-project number is not read.

The script takes the profile folder from the system, not from an
environment variable. A dry run works in any project and says whether
`-Apply` would be refused there. In a project that is not on the list it
runs nothing from that project's config: the first read of the session
rows runs the config's `claude` command only for a listed project, and
the dry run elsewhere says the rows were not read. In a listed project
the dry run runs `claude agents --json` once, a read.

## Server-side rulesets

A hook and a deny rule are guards inside a session. A ruleset is held by
GitHub, for every login, the owner's included. The owner adds two on the
repository's Rules page (Settings, Rules, Rulesets), each Active and
with an empty bypass list:

| Ruleset | Target | Branch rules |
|---|---|---|
| `main: require PR` | the default branch | Require a pull request before merging (no approval count), Block force pushes, Restrict deletions |
| `all branches: no force push` | all branches | Block force pushes, and no other |

- **The one trap:** GitHub may pre-tick Restrict deletions on the second
  ruleset. Untick it, or no merged branch can be deleted.
- **The check:** `gh api repos/<owner>/<repo>/rulesets` lists both, and
  `gh api repos/<owner>/<repo>/rulesets/<id>` shows
  `current_user_can_bypass: never` for each.
- **The test, by the owner's hand only.** A force push is under "Never"
  for every agent. It uses a throwaway branch and two commits of the
  repository, the later one first:

  ```
  git push origin <later commit>:refs/heads/ruleset-test
  git push --force origin <earlier commit>:refs/heads/ruleset-test
  git push origin --delete ruleset-test
  ```

  GitHub must refuse the second push with `GH013` and "Cannot force-push
  to this branch". The first and the third must succeed.
- **Where a push to any branch starts workflows,** skip the test push:
  the proof is the API read and the next normal run.

The threat model is ADR-0018, and `threat-model-review.yml` opens an issue
for its review every three months.

## What the checks cost

GitHub's own runners are free for a public repository. For a private one
the plan pays an amount each month, and every minute counts against it:

| | |
|---|---|
| GitHub Free pays | $12 a month |
| GitHub Pro pays | $18 a month |
| A minute on Linux (2-core) | $0.006 |
| A minute on Windows (2-core) | $0.010 |

- **Each job is rounded to whole minutes,** so many short jobs cost more
  than their run time.
- **When the amount is used up** and the account has no payment method,
  GitHub blocks further runs. No required check can pass then, so nothing
  can be merged on Green.
- **Every push to a pull request runs its checks again.** Before the first
  builder of a private project starts, the owner decides which checks run
  there and which only on the main branch (`session-rules`,
  `references/merge.md`, "CI as a gate"), and looks at the account's usage
  after the first busy day.

Read on 2026-12-28 at
[GitHub's page on Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)
and [its prices](https://docs.github.com/en/billing/reference/actions-runner-pricing).
Prices change: read them there before a decision.

## The permission mode

There is no key for the permission mode. The script starts every builder
in `dontAsk`, and nothing in the config or on the command line can
change that.

## Tiers

| Tier | Model | Effort | Turn cap |
|---|---|---|---|
| haiku | claude-haiku-5-5 | medium | 15 |
| low | claude-sonnet-5-5 | medium | 30 |
| medium | claude-sonnet-5-5 | high | 80 |
| high | claude-opus-5-5 | medium | 200 |

No tier, no dispatch: the script refuses a run without `-Tier`.

The turn cap is advice, not a limit. The `claude` start command has no
turn-limit option (`claude --bg` is an interactive session, and the one
budget option, `--max-budget-usd`, works only with `--print`), so the
script adds "Or stop after N turns." to the prompt and nothing stops a
session that runs past it. What the script does enforce is the number:
`-TurnCap` can only lower the tier's cap. Raising a cap is the owner's, in
the config's `tiers`.

## Dispatch

```
dispatch.ps1 -Name <name> -Tier <haiku|low|medium|high> -PromptFile <file>
             [-Profile <name>] [-TurnCap <n>] [-Base origin/<branch>]
             [-FullSetup] [-NoSetup] [-Heavy [-Wait]] [-OverrideReason <text>]
             [-Ticket <number or issue URL> | -NoTicket <reason>]
             [-Project <folder>] [-Apply]
```

It is a Windows PowerShell script in this plugin's `scripts/` folder. Name it by
its full path in the live clone, and run it from the project's main checkout or
give that folder with `-Project`. Where PowerShell refuses to run a script,
start it as
`powershell.exe -NoProfile -ExecutionPolicy Bypass -File <path>\dispatch.ps1`,
with the same parameters after it.

Without `-Apply` the script reads the config, the brief, the deny list
and the profile, reads the session rows and the machine's memory and
says whether an apply run would hold (see
[The memory hold](#the-memory-hold)), prints every command it would
run, the setup list included by its name, and changes nothing.
Read that output, then run the same line with `-Apply`.

The script refuses, with exit code 2 and one line that begins
`dispatch refused:`, when:

- the config file is missing;
- no tier is given, or the tier is not in the table;
- the name is not lower-case letters, digits and hyphens;
- the brief or the read line holds a double quote;
- the builders' settings file is missing or has no deny rule;
- the agent, the model, the effort, the prompt, a deny rule or a
  profile's allow rule starts with a hyphen, so no value can pass for a
  flag of the CLI;
- `-Profile` is given and: the config names no profiles file, the file
  is missing or not JSON, the profile is not in it (the refusal lists
  the profiles that are), the name is not lower-case letters, digits and
  hyphens, the profile has no rule and no base file, a rule is not a
  string, holds a double quote or ends in a backslash, or its base file is missing, not JSON or lacks a shared
  deny rule;
- `-TurnCap` is zero, negative, or above the tier's cap;
- `-FullSetup` is given without `-NoSetup`, and the config's `setupFull`
  is empty or missing;
- `-Base` is not `origin/<branch>`, or starts with a hyphen;
- `-OverrideReason` is given empty (dry run or not);
- the `heavyPlaces` key of the owner's list of projects is no whole number
  from 1 to 3. This refuses every dispatch, heavy or not, dry run or not,
  in every project that uses the file, until the number is put right;
- `-Ticket` is given empty or as something other than an issue number or a
  full issue URL, `-NoTicket` is given empty, or both are given;
- `-Ticket` names an issue whose author or last editor is not the login `gh`
  is signed in as (type `User`), whose answer cannot be read, or that is in
  another repository than `builderToken.repository`;
- the project has `builderToken` and: the settings file the session gets
  has no `env.GH_CONFIG_DIR` or another folder than `builderToken.folder`, or
  holds `env.GH_TOKEN` or `env.GITHUB_TOKEN`, or either of those two is set
  in the shell that runs the script (`gh` takes them before the folder; the
  refusal names the variable, never its value);
  `-Apply` has neither `-Ticket` nor `-NoTicket`; no Python 3.8 or later is
  found; or `app_token.py start` exits with anything but 0 (see
  [The builders' GitHub token](#the-builders-github-token));
- the project has no `builderToken` and its settings file has
  `env.GH_CONFIG_DIR`;
- `-Apply` is given and the project is not on the owner's list;
- `-Apply` is given and the first read of the session rows fails;
- `-Apply` is given and the memory hold, the heavy hold or the line hold
  stands, with no override and no `-Wait` (see
  [The memory hold](#the-memory-hold) and [The heavy line](#the-heavy-line));
- `-Wait` is given without both `-Heavy` and `-Apply`; a run of the same
  project and name already waits in the heavy line; or a start that waited
  meets a refusal when it is judged again, or waits the longest wait;
- the config's `memoryFloors` is not a list of numbers above zero;
- `-Apply` is given, the worktree is not there yet, and `git fetch origin`
  fails in the main checkout, or the base (`refs/remotes/<base>`, so a
  local branch or tag of the same name cannot stand in for it) does not
  exist after it (nothing is started).

The dry run prints the base, `origin/main` unless `-Base` names another,
with its commit as of the last fetch. It does not fetch.

With `-Apply` it fetches `origin` in the main checkout (that moves no
file and not the checkout's branch), makes the worktree
`.claude/worktrees/<name>` on branch `worktree-<name>` at the base, with
no upstream, runs the chosen setup list (see [Setup](#setup)), starts the session in the
background, and checks that the session is alive and runs in its
worktree. If the check fails it stops the session and says so. A worktree
already there is left as it is, at whatever base it has, and no fetch is
made for it.

## The memory hold

Right after the first read of the session rows, and before the fetch and
the worktree, the script reads the machine's available physical memory
in MB (`scripts/read-memory.ps1`) and counts this project's live
builders: the rows of that same read whose working folder is under this
main checkout's `.claude\worktrees`. The floor for the new builder is
the value of the floor list at that count: the first with no live
builder, the second with one, and so on. Past the end of the list each
further builder adds the list's last step. The script's own list is
the one value `7168` (7 GB), so the floor is the same at every count. The
config's `memoryFloors` replaces it, so tuning is not a code change, and
a longer list of the project's own still rises with each live builder
as above. The script reads the key and never writes it.

| Live builders | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| Floor, default list (MB) | 7168 | 7168 | 7168 | 7168 | 7168 |

- **With `-Apply`**, available memory below the floor refuses the run:
  the line names the figure read, the floor and the count, and says that
  nothing was made. A memory read that fails refuses too, and says so.
- **The paging rate** (pages read in a second) and **the share of the
  commit limit in use** are read in a second call, after the available
  figure has been read in a call of its own, and printed on the same
  `memory:` line. They decide nothing. If the second call fails, only
  those two figures are `not read` and the run goes on with the available
  figure; they fail together, since one call reads both.
- **A dry run** prints the same line and a `hold:` line that says
  whether an apply run would hold. It refuses nothing on memory and
  changes nothing. In a listed project it reads the session rows with
  the `claude` command of the config, as `-Apply` does; in any other
  folder, or if they cannot be read, it says so and exits 0.
- **The count over-counts** one kind of row: a role session rooted in a
  worktree of the project (a state worktree, for example) is a row
  under `.claude\worktrees` and counts as a builder. The first floors
  are guesses, tuned from the readings the manager posts.

**`-Heavy`** marks the builder as heavy (the brief's `Heavy: yes`).
With `-Heavy` and `-Apply` the script refuses when as many live builders
of the projects on the owner's list (and this project) are marked heavy
as there are heavy places, and names all of them. A dispatch without
`-Heavy` is never held by a heavy builder, only by the floor.

- **The heavy places.** The number of heavy builders that may be at work
  at once is the key `heavyPlaces` of the owner's list of projects
  ([The owner's list of projects](#the-owners-list-of-projects)): a whole
  number from 1 to 3, the same for every listed project. Without the key
  it is 1. Any other value (0, 4, a text, a fraction, `null`, `true`) is
  refused, with the file and the value named, in a dry run too. The
  printed `heavy:` lines say `places: N, taken: M`. The memory hold, the
  mark, who counts as at work and `-OverrideReason` do not change with
  the number: a second heavy builder still needs the memory floor.

- **Only a builder at work holds.** A heavy builder whose rows all say
  `status: idle` does not hold the slot, whatever their `state` says (a
  builder that has ended its turn with its own command still running is
  `busy`, so it holds). One row of the worktree with another status
  holds, so does a row with no status, an unknown status, and a dispatch
  still in its setup. The printed `heavy:` line names a heavy builder
  passed over for this reason. After a review round such a builder may
  run its heavy work again while another has the slot, and a program an
  idle builder left open still counts only through the memory floor.

- **Where the mark is kept.** A file `dispatch-mark` in the worktree's
  own admin folder, `<main checkout>\.git\worktrees\<id>\`, of four
  lines: `heavy=yes` or `no`, the name, and the process id and start
  time of the `dispatch.ps1` that wrote it. The script writes it for
  every `-Apply` dispatch, after the worktree exists and before the
  setup list runs, and only the script does. It is not under any
  `.claude` folder, and git deletes it with the worktree (`git worktree
  remove`, or `git worktree prune` after the folder is gone).
- **When a worktree counts as live.** When a session row is in it, or
  when the process that wrote its mark still runs (the pid and the start
  time both match). The second case covers the setup list, before the
  session has a row: a second `-Heavy` dispatch is held by a heavy one
  that is still setting up, and the builder count behind the floor
  includes a dispatch in setup. A mark whose writer has ended and that
  has no row holds nothing. Run from an open window, the writer's
  process is the window's and outlives the run, so each run closes its
  own mark when it ends (on a refusal, on an uncaught error and when
  its session has a row): the process lines go, `heavy=` and `name=`
  stay. A run killed hard, such as Ctrl-C, cannot close its mark; it
  counts until its window closes.
- **How it is found for another project.** A linked worktree's top
  holds a `.git` file whose one line is `gitdir: <admin folder>`. From a
  live row's working folder, or from each folder under a listed
  project's `.claude\worktrees`, the script reads that line, so it needs
  no other project's main checkout. A row whose `.git` file cannot be
  read counts as not heavy, and the printed line says how many.
- A dispatch without `-Heavy` into a worktree where a heavy builder is
  live (a row, or a dispatch still running) leaves the heavy mark as it
  is. Otherwise a dispatch writes its own mark over the old one.
- **Heavy starts go one at a time to their mark** (tools #550, N1). A
  heavy `-Apply`, with or without `-Wait`, whose look finds no hold opens
  the go lock, `go.lock` in the folder of the line (below), with no
  sharing, judges once more under it, and holds it until its mark is
  written. A start that finds it taken meets the **go hold**: with
  `-Wait` it keeps or takes a place and looks again; without it, it is
  refused. So no start passes beside one that was let through and has no
  mark yet, whether it has a place, an old turn back or none. The cost:
  with two places free, the second start waits one look, or is refused
  without `-Wait`, while the first sets up. An override takes no lock.
  Rows that can't be read under the lock judge nothing: that is the rows
  hold, so the start waits with `-Wait` and is refused without it, and no
  start goes on, by any path or override, from a look whose rows were not
  read.
- **Known limit.** What is left: the instant in which a run's end rewrites
  its mark, which a look reads as empty and so as not heavy; a builder
  started without this script; and a start with `-OverrideReason`, which
  takes no lock, so another start can pass beside it before its mark: the
  override is the owner's word for one more builder.

### The heavy line

Heavy starts go in the order they asked (tools #550). A start made with
`-Heavy -Wait -Apply` that meets the memory hold, the heavy hold, the line
hold, the go hold or the rows hold does not end: it takes a place in the line
and looks again every 60 seconds, and goes on into the start when no hold
stands.

- **The place.** One small file for each start that waits, in the folder
  `heavy-line` beside the owner's list of projects
  (`<user profile>\.claude\heavy-line\`), named for the name and the main
  checkout. It holds the project, the name, when it first asked, the
  process id and start time of the run, and the time of its last look,
  in UTC (`yyyy-MM-ddTHH:mm:ss.fffZ`), as UTF-8 with no byte-order mark. It
  is written to a file of its own and then moved over the place, so a
  reader never meets half of one.
- **The order** is the time it first asked, then project, then name. A
  start's turn has come when fewer places stand before it than heavy places
  are free: with two places free, the first two go. A start with no place
  has every place before it, so a heavy `-Apply` without `-Wait` is refused
  with the line hold while anybody waits and as many wait as places are
  free, also when a place is free; with every place full the line hold
  stands beside the heavy hold. The refusal names who is first and how
  many wait.
- **A place counts while its process runs** (id and start time match). A
  turn outlives its process for 30 minutes: when the same project and name
  asks again with `-Wait` within 30 minutes of the last look, it gets its old
  time back; later it starts at the end. A dead place older than that is
  removed by the next heavy run with `-Apply`. A stop (Ctrl-C) leaves a dead
  place, as a killed run does.
- **One run per project and name.** A second heavy run of the same project
  and name, with or without `-Wait`, is refused while one waits, and nothing
  is made. A run without `-Heavy` does not read the line, so it is not
  refused; when the waiting run's turn comes and a builder of its name runs
  in the worktree by then (a row there, or a dispatch of it still running),
  the waiting run is refused and starts no second one.
- **Read again after the wait.** Before anything is made, the owner's list,
  the settings file the session gets, the ticket (body, author, editor), the
  rows, the memory and whether the worktree is there are judged afresh. A ticket that would be refused now is
  refused. A look whose read of the rows fails keeps the place and waits
  on, with one line, up to the longest wait; a memory read that fails is a
  memory hold and keeps the place too.
- **Its place and the go lock go** right after the heavy mark is written,
  so there is no moment in which neither shows, and at a refusal, an error
  and the longest wait, 8 hours, which refuses.
- **What it prints while it waits:** one line when it takes its place, one
  when its number in the line changes, one when it goes on. A place that
  can't be read, or is half written, holds nobody, stops no start and gets
  one line. The dry run writes nothing; with `-Heavy` it prints who waits,
  in order, with name, project and since when.
- **`-OverrideReason`** passes the line as it passes the holds, prints that
  it did, and a run with it does not wait.
- **A start without `-Heavy`** never reads the folder.
- **Known limits.** A waiting run lives in the chat that started it: a chat
  that the app closes, or that a tool clears, loses its waiting run and nobody
  is told; the place keeps its turn for 30 minutes for a fresh ask. A place
  can stand free for up to a minute, the time between two looks.

### A test run's place

A heavy place is needed only while a browser runs (tools #648). So a
builder's browser test run takes a place for itself, and the builder is
dispatched with `Heavy: no`. `Heavy: yes` stays for Power BI Desktop, a
local database or the full Windows test run, held for the builder's whole
time.

```
powershell -NoProfile -File <path> -ProcessId <test process id> -Label <short text>
```

`scripts/heavy-place.ps1` is called by the project's test start (a
Playwright `globalSetup`, a pytest fixture) by the path in the variable
`CLAUDE_HEAVY_PLACE`, from the test's own working folder. The variable is
set in the builders' settings of a project only; in CI, on another
developer's machine and in the owner's own runs it is not set, and nothing
changes. Taking the line out of the settings goes back to the old way.

- **It ends when the place is held.** Nothing is given back: the place
  counts while the test process runs (id and start time both match). A run
  that ends, fails or is killed frees it by ending. Exit 0 means held, or
  go on; exit 1 means the longest wait, 30 minutes, has passed, with one
  line that says so.
- **One count.** The places are `heavyPlaces` of the owner's list. Taken
  are the test runs that hold one and the builders started with `-Heavy`
  that are at work; `dispatch.ps1 -Heavy` counts the same way, and its
  heavy hold names both. The shared file `scripts/heavy-shared.ps1` holds
  the list, the folder, the places, the marks and the count for both.
- **One line.** A run's file, `run-<process>-<start>.place` in
  `heavy-line`, says `kind=run`, its label and `held=no` while it waits
  (it then names the waiting script's process), `held=yes` once it holds
  (it then names the test process). A waiting run stands in the same
  first-come line as the heavy starts; a held one counts as taken, never
  as ahead. A held one whose process has ended holds nobody, gives no turn
  back, and is removed by the next run of either script (`dispatch.ps1`
  with `-Apply` only).
- **The go lock.** A run whose look finds its turn takes `go.lock`, tries
  for up to 5 seconds while a heavy start holds it, judges once more under
  it and writes `held=yes` there only. So a run and a start can't both
  take the last place. It looks every 10 seconds.
- **Nobody waits for itself.** A run in the worktree of a builder whose
  mark says `heavy=yes` goes on at once and writes nothing: that builder
  holds a place for its whole time already.
- **The rows** are read only when some worktree of the listed projects has
  a heavy mark (only such a builder counts), and once in a look.
- **A fault stops no test.** No list, a list or config that can't be read,
  a bad `heavyPlaces`, a project not on the list, a folder of the line that
  can't be made, rows that can't be read, a process that does not run, any
  error: one line, its own place removed, exit 0, and the test goes on.
- **What it costs when a place is free,** measured on the owner's machine
  on 2026-12-30, three runs each from the start of `powershell.exe` to its
  end, by `test_what_a_run_with_a_free_place_costs_with_the_real_session_list`
  in `tests/test_session_dispatch.py` (a test folder and list, the real
  `claude agents --json`): **1.7 to 2.3 seconds** with no worktree marked
  heavy, most of it the start of PowerShell itself; **5.1 to 5.4 seconds**
  while a worktree is marked heavy, since the session rows are read then.
  With a stand-in for the rows, 1.4 to 1.9 seconds.
- **Known limits.** A manager's own test run is not counted, unless it
  sets the variable itself. A heavy mark stays in a worktree until git
  removes it, so an ended heavy builder's worktree makes each run read the
  rows. A heavy start that waits for memory stands before the test runs
  that ask after it, and so keeps a place from them.

**`-OverrideReason <text>`** lets the holds pass. With a non-empty
reason the script prints the figures it read, the word `override` and
the reason, and goes on. An empty reason is refused. It changes nothing
else: every other refusal stands, and it is passed only on the owner's
word (`skills/session-dispatch`, "Before a dispatch").

**Why no test route.** The memory figures come from `read-memory.ps1`
and the first read of the session rows from `read-rows.ps1`, both found
beside `dispatch.ps1`, with no parameter, config key or environment
variable that names another. A test runs a copy of the script next to
two stub readers. A real run has no such route.

`-Base` is for a stacked brief: the brief's `Base:` line names
`origin/<branch>` of an open PR in the same repository, and the manager
passes it on. The default is `origin/main`.

Follow-up is not in the script. Its commands are in
`skills/session-dispatch/references/follow-up.md`.

## Closeout

```
python closeout.py <main checkout> <builder name> [--branch <name>]... [--apply]
python closeout.py <main checkout> --list
python closeout.py <main checkout> --branches [--apply]
```

Python 3.8 or later, standard library only, so any project's
interpreter runs it. The manager runs it right after it merges a
builder's PR and pulls: first the dry run, then with `--apply`. It
removes the builder's worktree, then its local branch, only when the
branch is merged (the head of a PR merged into the main branch, or an
ancestor of one, or nothing of its own beyond the remote main branch; a
PR merged into any other base does not count) and has no open PR,
`git status --porcelain --untracked-files=normal --ignore-submodules=none`
prints nothing, whatever the git config says (lines that hold no content, a
line-ending flag with an empty diff or a deleted tracked file, are
restored first), the worktree is not locked, its HEAD can be read, no
folder link in it points out, and, on Windows, nothing in it is open.
One lock it releases itself, as the last step before the removal: a
stale session lock, whose reason is exactly `claude session <name>
(pid <n>)` for that worktree and whose process is no longer running.
Every other lock, a running process with that id, or a process check
that cannot tell, is refused. There is no force option.
Everything it refuses is printed as one list for the owner's queue and
left where it is.

`--list` changes nothing. It prints every worktree git knows with its
verdict, and ends with one `count of worktrees:` line, one bucket per
worktree: merged and still there, no commit of its own, unknown, open
PR, locked, no readable HEAD, refused for another reason, outside the
folder. A second line follows it, `count of loose branches:`, read as
`--branches` reads them. The manager runs it at every state-back.

`--branches` lists each loose branch, a local branch that no worktree
holds (the main checkout included) and that is neither the main branch nor
a `state/` branch, with its verdict and a count line. With `--apply` it deletes each one
whose verdict is merged, by the same test as a builder's branch, with no
open PR, and only when every read gave a clear answer: if `gh` fails or
its PR list may be cut short at its limit, nothing is deleted and each
branch is reported as could not be checked. A kept branch is printed
with its reason (open PR, tip differs from its merged PR's head, PR
closed without a merge, no PR, could not be checked) and is never
deleted another way. The manager runs it after each builder's closeout,
the dry run then the apply run; the first apply run in a project is on
the owner's word.

`--branches` then does the same for the branches on origin, read with
`git ls-remote --heads origin`, and ends with `count of remote
branches:`. With `--apply` it deletes one, by `git push origin --delete
<name>`, only when its tip is the head of a PR merged into the main
branch or an ancestor of one, every PR with its name or its tip as head was opened by the login `gh` is signed in as, or by the builders' App named in `builderToken.app` of the project's `dispatch.json` (`gh` lists it as `app/<name>` with `is_bot` true, and both have to match, so the key is the short name in small letters with hyphens; with no such key, or a name of another form, an App's PR is another's, with no message; another login's branch is left out and counted on one line, with no name; an author that cannot be read leaves it out and the run exits 1, and so does a user's branch when the login `gh` is signed in as cannot be read, while the App's own branches are still taken then), it has no open PR and is not the base of one, it is not the main
branch and does not start with `state/`, and no worktree holds a branch
of its name. If a read fails, none is deleted. Every PR is merged with
`gh pr merge <url> --squash`, never with the delete flag: `gh` would
remove the worktree before the script's checks. The script removes the
worktree, and the sweep of origin deletes the branch. The script also
refuses a worktree on a `state/` branch, and keeps a `state/` branch
named with `--branch`.

The script's own git calls are not seen by the git-guardrails hook,
which judges tool calls only. The script is the guard, which is why it
is one reviewed file under one allow rule that names the script, with a
wildcard only for its arguments, in the managers' settings file. That
file applies only in a terminal start with it named; in the desktop app
the deny rules that bind every role alike stand in the project's local
settings file, and the manager's "Never" lines hold also where no rule
does. The full rules are in
`skills/session-dispatch/references/closeout-script.md`, and the decision in ADR-0020 of the tools repository.

## Profiles

A profile is a named list of rules for one kind of ticket, so one
ticket's wider access is not an edit to the shared builders' file that
widens it for every builder running at the time. The owner writes the
profiles file; no agent does.

```json
{
  "profiles": {
    "research": {
      "baseSettings": ".claude/research.settings.json",
      "allow": ["WebSearch", "WebFetch", "Edit(builder-state/**)"],
      "deny": ["Bash(gh pr *)"]
    }
  }
}
```

With `-Profile <name>`:

- `allow` rules go to the session with `--allowedTools`, after the
  prompt. They add to the settings file's allow list, not replace it.
- `deny` rules go with `--disallowedTools`, after the shared deny list.
- The shared deny list is always passed. A deny wins over any allow, so
  no profile removes a shared deny.
- `baseSettings`, optional, names a settings file passed on
  `--settings` in place of the shared builders' file. A profile needs
  one to allow *less* than the shared file: the shared file allows bare
  `Edit` and `Write`, and a profile's rules only add, so an
  `Edit(builder-state/**)` rule narrows nothing while the shared file is
  on `--settings`. The script refuses a base file that is missing or
  whose deny list lacks any shared deny rule, and still passes the
  shared denies on `--disallowedTools`. A base file must allow every
  tool the project's `readLine` asks the builder to use.
- The header prints the profile, each of its rules, and which settings
  file is used. Without `-Profile` it prints `profile: none` and the
  start command is as before.

Scope a write with `Edit(path)`, never `Write(path)`: a `Write(path)`
rule matches nothing, and an `Edit(path)` rule covers the Write tool. A
relative path passed by flag is read from the session's working
directory, the worktree.

Probes have one profile, `probe`, with exactly one rule:
`Bash(.venv/Scripts/python.exe builder-state/probe.py)`. No argument,
no wildcard, never `builder-state/*.py`. The builder writes the script
at that fixed path, and it enforces its own `ALLOWED_HOSTS` on every
request and every redirect hop. The brief names the hosts, and the
manager reads `builder-state/probe.py` against them at closeout. A
script that changes data is not a probe. The rule never goes in the
shared builders' file or in another profile.

A script run once for one ticket that changes data that is not rebuilt
has one profile, `oneshot`, with exactly one rule:
`Bash(.venv/Scripts/python.exe builder-state/oneshot.py)`. No argument,
no wildcard, never `builder-state/*.py`. The brief names the data the
script may change. A ticket with `Profile: oneshot` is never dispatched
under the exception of `session-dispatch`, "Before a dispatch": it
keeps the owner's word, whatever its tier. The builder posts the script
whole on its ticket and parks before the run, which waits for the
owner's answer. The manager reads the script before the entry goes into
the owner's queue, before it relays the answer, and again at closeout.
A project whose profiles file holds no `oneshot` profile keeps a rule
the owner adds by hand. The rule never goes in the
shared builders' file or in another profile.

These points were tested in throwaway sessions (Claude Code 2.1.318),
recorded on tools issue #83: `--allowedTools` adds to the `--settings`
allow list under `dontAsk`; a settings-file deny beats an exact
`--allowedTools` allow; a relative `Edit(builder-state/**)` passed by
flag anchors at the working directory.

## The builders' GitHub token

`scripts/app_token.py` (#507, step 1 of #191) gets a GitHub token that
lasts an hour, for one repository, from the owner's GitHub App, and keeps
it fresh in a folder of the project's, so a builder does not act on GitHub
with the owner's own login. It is standard-library Python and prints no key,
JWT or token. `dispatch.ps1` calls its `start` action (below); the timer
comes in a later step of #191, and the first live dispatch is step 5.

| Action | Who runs it | What it does |
|---|---|---|
| `store <file.pem> --app-id <n>` | the owner, once | Puts the App's key (as its DER bytes) and the App's id in the Windows Credential Manager, reads both back and compares, and says the file can be deleted. It never deletes it. |
| `start <project folder>` | `dispatch.ps1 -Apply` | Marks the project in use for the next 12 hours, then renews it. |
| `renew --due` | the owner's timer | For each project in use with under 40 minutes left: a new token. A project no longer in use gets the word `expired` in place of its token. |
| `renew <project folder>` | a manager, when a builder lost its access | The same for one project, whatever time is left. |
| `status` | anyone | One line per project: in use or not, minutes left, the last error in words. |

**Where a project says it takes part.** The key `builderToken` in the
project's `.claude/dispatch.json`, which the owner writes:

```json
{ "builderToken": { "repository": "owner/name", "folder": "C:/full/path/outside/every/repository", "app": "the-apps-short-name" } }
```

`app` is read by `closeout.py --branches` only, and it is the name after
`app/` in `gh pr list`'s author, in small letters with hyphens, not the name
GitHub shows on the App's page.

The project's main checkout must also be on the owner's list of projects
(see [The owner's list of projects](#the-owners-list-of-projects)); a listed
project without `builderToken` is left out and counted. The script refuses a
`folder` that is not a full path, that lies inside a git repository, that is
`gh`'s own default config folder, that holds a `hosts.yml` whose user is not
`x-access-token` (a login of the owner's, not this script's), or that another
listed project names too. It does not read `GH_CONFIG_DIR`: the builders'
settings point that variable at this very folder.

**What it writes.** In `folder`: `hosts.yml` (what `gh` reads, with the user
`x-access-token`), `app-token-state.json` (the in-use time, the token's
expiry and the last error in words, never a value) and, while it runs,
`app-token.lock`. `hosts.yml` never stands without a token line: the new text
is written beside it and put in place in one step (tried again for about 5
seconds when Windows refuses because `gh` has the old file open), and when a
token can't be had the old file stays, or `expired` is written. One run at a
time per folder: a second waits a few seconds, then ends with exit code 75;
a lock older than 5 minutes is taken as a crashed run's. A project not in use
always has `expired` in its `hosts.yml`, also when the file was missing.
`renew <project>` on a project not in use makes no token and ends with 1: run
`start`. A token may be about 520 characters (the form `ghs_<app id>_<JWT>`);
the script assumes no length.

**What the token may do.** It is made for the one repository and for contents,
pull requests and issues write; checks, commit statuses and actions read;
metadata read. Only `https://api.github.com` is called, no redirect is
followed, each call has a 20-second timeout. An error is told by its status
code and GitHub's `message` field, with anything that looks like a token, a
JWT or a key taken out. Exit codes: 0 done, 1 a renewal failed, 2 refused,
75 the lock is held.

**What `dispatch.ps1` does with it** (#526, step 3 of #191), only in a
project whose `dispatch.json` has `builderToken`; without the key nothing
changes:

1. The settings file the session will get (the builders' file, or the
   profile's `baseSettings` file) has to hold `env.GH_CONFIG_DIR`, equal to
   `builderToken.folder` as a path (slashes, a trailing slash and case do not
   count). Missing or another folder is refused, in a dry run too: that
   builder would act with the owner's login. The other way round is refused:
   the `env` line in a project with no `builderToken`. `gh` takes `GH_TOKEN`,
   then `GITHUB_TOKEN`, before the folder's `hosts.yml`, so the run is also
   refused when that settings file holds either, and when either is set in
   the shell that runs the script: a builder is a child of that shell and a
   child takes its parent's environment, and nothing shows that the start
   drops them. The refusal names the variable and never its value; an empty
   variable counts as not set. The owner clears the variable in that shell
   and runs the dispatch again.
2. With `-Apply`, after the memory and heavy holds and before the fetch, the
   worktree, the mark and the session, it runs `app_token.py start <main
   checkout>`. An exit code other than 0 refuses the start and shows the
   script's last lines with anything that looks like a key, a JWT or a token
   taken out; on exit 0 it shows none of the script's output. Nothing is
   made then.
3. A dry run makes no token. It prints that a start would get one, the
   Python it found and whether the settings file matches.

*Which Python.* The script tries `py -3`, `python` and `python3`, in that
order, and takes the first that runs a one-line check for Python 3.8 or
later. Nothing else is needed, because `app_token.py` is standard library
only: it does not use a project's `.venv` (not every project has one, and the
live clone has none) and no package. The Microsoft Store's `python.exe` stub
fails the check and is passed over. When none passes, the start is refused
with one line ("no Python 3.8 or later was found"), before anything is made;
a dry run says the same and does not refuse.

**The ticket.** `dispatch.ps1 -Ticket <number or full issue URL>` reads the
issue's body, author, last editor and the time of its last edit
(`lastEditedAt`), and the login `gh` is signed in as, in one GraphQL call. It
refuses when the author, or the last editor, is not that login with the type
`User`: an App's name can begin with the owner's login or equal it, so the
whole login and the type are compared. No editor and no edit time means never
edited. No editor with an edit time means an editor whose account no longer
exists, and is refused. An answer that cannot be read, a `gh` that fails, or an issue
of another repository than `builderToken.repository` refuses the start. It
prints the `Tier:` and `Profile:` lines it found, and one line where
`-Tier` or `-Profile` differs from them (a stage can set a higher tier); the
run goes on. `-NoTicket '<reason>'` is for a job in no plan and is printed
as `-OverrideReason` is. With `builderToken`, `-Apply` with neither is
refused. Without the key `-Ticket` works the same when it is given (a bare
number then takes its repository from the `origin` remote). A dry run reads
the ticket too: it only reads.

**What the owner does by hand, once** (the real run is step 2 of #191):

1. Make the GitHub App and install it on the project's repository.
2. Run `python scripts/app_token.py store <the .pem file> --app-id <n>`.
3. Delete the key file when `store` says it can be deleted.
4. Put `builderToken` in the project's `.claude/dispatch.json`, with
   `repository`, `folder` and `app` (the App's short name as `gh` lists it,
   `app/<name>` without the `app/`), and `env.GH_CONFIG_DIR` (the same
   folder) in the builders' settings file. The key switches the token on.
5. Check that git's credential helper for github.com is `gh auth
   git-credential`. `GH_CONFIG_DIR` steers `gh`, not `git push`: with another
   helper a builder's push goes out with the owner's stored login, and
   nothing in the dispatch checks it.
6. Optional, where the repository has rulesets: add `re-proof` to the
   required checks of the main branch, with its source left at any. GitHub
   then refuses a builder's login a merge until a manager has set that mark
   (`session-rules`, `references/merge.md`, "The mark `re-proof`"). First
   check that no workflow has a job or a check named `re-proof`,
   `statuses: write`, `checks: write` or `write-all`, that the repository's
   default workflow permission is read, that auto-merge is off, and that
   every manager of the project has started since that text went live.

`tests/test_app_token.py` runs the script against a fake store and a fake
GitHub, with a test key made in memory. Not proven by any test: the Windows
Credential Manager calls of `store` and the real calls to GitHub's App
endpoints.

## The context alarm

`hooks/hooks.json` registers one script, `hooks/context-alarm.sh`, on five
events. It loads with the plugin, by either route (the owner's plugin
folders, or `dispatch.ps1 --plugin-dir`), and needs no settings edit. It is
bash, which Claude Code on Windows already needs (Git Bash).

| Event | When | A role session is told | A builder is told |
|---|---|---|---|
| `UserPromptSubmit` | context at or past 300,000 tokens | the size, and whether it has compacted since its last clear. Finish the current step, take no new work, prepare for a clear as `session-rules` says ("A role session's clear boundary") | the size, and whether it has compacted. Finish this step, commit, push, post your state on your ticket, tell your manager and end the turn; a fresh builder goes on from your branch |
| `PostToolBatch` | the same, after every batch of tool calls and before the next model request, so a long turn is warned too | the same, as context for the next request | the same |
| `Stop` | the same, and `stop_hook_active` is false | the same, as the reason of a block, on the same marks and step as the other events | the same |
| `PreCompact`, no matcher | before every compact, typed or automatic | what to keep: the role and its start line, the session id, the state file and last pushed commit, the owner's decisions in his own words, open questions, waits, background tasks, the step in hand. Printed as plain output, which the hooks page says becomes the compact's instructions. Nothing when the typed compact carries instructions of its own | what to keep: the ticket, branch, done condition and proof command, what is pushed, decisions and refused calls, the step in hand. Same rule for typed instructions |
| `SessionStart`, matcher `compact` | always | read the state file's Current block first and check the summary against it; a compact the owner did not ask for is a fault: save, note it, and work on until the size alarm | read your ticket's last state-back comment and your branch's log first; then save, tell your manager and end the turn |

At 335,000 tokens each gets a firmer text, once: "stop now, save and hand
over". From 360,000 (`LATE`) a role session is told that its clear should have
come before. The hand-over is the one `session-rules` names: a manager to its
planner, which resets it, and every role session, a manager too, to the
owner, with the lines to type. The firm text
has a mark of its own, so the 20,000 step
alone, which would give 320,000 and 340,000, does not decide when it comes.
`Stop` follows the same marks and the same 20,000 step as the other events. The
text past 360,000 comes at the first event after the firm text at which the
size is 360,000 or more and has grown 20,000 past the last mark, so it can come
up to 20,000 later. A session whose first reading past 335,000 is already
360,000 or more gets the text past 360,000 at once, and the firm text does not
come.

**Has it compacted?** Yes when its transcript holds a raw
`"subtype":"compact_boundary"` record anywhere (a clear starts a new
transcript). One `grep -F` over the file, run only when a warning is about to
be given, so a silent run costs what it did before. The same words quoted in a
tool result are escaped there and do not count.

- **Two kinds of session get output, each with its own text.** A role session
  is one whose transcript holds a user message that starts with `Act as the`,
  typed, or sent by another session (such a message is stored under a first
  line `Another Claude session sent a message:`, a `<cross-session-message>`
  tag, then the text, with an origin of kind peer; a peer message that only
  quotes the words further down does not count), given as the argument of a
  typed command, or delivered inside a running turn (recorded as a queued
  message, not a user message), or the same words behind the app's own notes (a
  user message or a queued message whose text opens with whole blocks of
  `<system-reminder>`, `<side-sessions-event>` or `<artifact-view-context>`, with only blanks and line
  breaks between them, then `Act as the` or the peer frame and the words; a start
  line inside a block, behind other words or in a tool result does not count;
  one `grep -P` over the first megabyte finds it, so a `grep` without `-P` finds
  no role by this form), or whose first user message holds a line
  `Task:` and, at once after it, a line that begins `Act as the` (a session its
  planner opened with the app's own start; the builder record decides before
  this form, and a later message or a tool result with the pair does not
  count). A tool result that quotes the words does not
  count. A builder is a session
  whose transcript's agent record (`agent-setting`) names `stage-builder`,
  the `agent` the config template names; the name is a constant at the top of
  the script, and a project that names another builder agent gets no builder
  text until it is changed. The role test comes first, except for the first-message form. Any other session gets
  no output, and neither does an event that carries an `agent_id` (a
  subagent's own tool batch): it reads and writes no mark. The worktree folder is not used: the planner's
  and the manager's state sessions and a subagent with worktree isolation sit
  in worktrees too.
- **A builder that stops at the limit** may have no PR yet, and
  `builder-stop-check` (a separate hook, in the builders' settings file) then
  refuses its first stop once. The alarm's `Stop` is silent once
  `stop_hook_active` is true, so the two never loop: one extra turn at most.
  How the host combines two `Stop` hooks that both refuse at once is not
  tested.
- **The size** is the last main-chain assistant message's `input_tokens` +
  `cache_creation_input_tokens` + `cache_read_input_tokens`, read from the end
  of the session's transcript. A reading from before the last compact does
  not count.
- **No nagging.** After a warning the next comes only when the size has grown
  by 20,000 more. The size at the last warning, and the size at the firm
  text, are kept in one small file each per session id (`<id>` and
  `<id>.firm`), under `claude-context-alarm` in the system's temp folder:
  never in a repository, and nothing a session has to clean up. A session's
  first warning removes marks older than 30 days.
- **A compact clears the marks.** A compact keeps the session id, so the hook
  removes that session's two marks when it sees one: at the `SessionStart`
  event, at a compact marker in the transcript, and at any reading under the
  limit. The next warning and the firm text then come as new, and a small
  drop in size with no compact does not warn again. A `PostToolBatch` never
  clears a mark.
- **A batch's input can be large** (it holds the tools' output). The script
  reads its first 8 KB, and its last 8 KB with one program only when a field
  is missing or a warning is about to be given. A field in neither place is
  no field and the script is silent, so it does not depend on the order of the
  fields. On the way out it reads the rest of the input to its end, so the
  host's write never meets a closed pipe.
- **It never blocks work by failing.** A missing or unreadable transcript, bad
  JSON, a changed format or any error exits 0 with no output. A mark that
  cannot be written means no warning.
- **It only reads,** apart from its own mark: no network call, no git call,
  and none of the transcript's text in its output.
- The limit (`LIMIT`), the firm limit (`FIRM`), `LATE`, the step (`STEP`) and the
  builder agent's name (`BUILDER_AGENT`) are named constants at the top of the
  script.

**What it rests on, and what it does not prove.** The transcript's format is
not documented: the hook reads the line fields `isSidechain`, `type`,
`usage`, the compact marker, the agent record, the origin of a message from
another session and the wrapper text of such a message as the desktop app
writes them today. A format change silences it, and it fails silent, not
loud. **The automatic compact is the backstop**, at the `autoCompactWindow`
the owner sets. It has to stand well above `LATE` for every model a session
runs on, or the compact comes before the alarm. The
hook also does not replace the `owner-queue` mod's idle trigger, End of Day or
a stored start line, and it
cannot type `/clear`. Its tests run on made-up transcripts under Git Bash;
whether each of the five events reaches a desktop role session is checked by
hand after the merge.

**Speed.** Under Git Bash every external program costs about 0.15 s, so the
script starts one (`tail -c`, which seeks to the end of the file) and does the
rest with bash itself. On a made-up transcript of 15 MB the three events that were
timed (`UserPromptSubmit`, `Stop` and `SessionStart`) took
0.25 to 0.5 s here; `tests/test_context_alarm.py` prints the times.

## The owner's queue

Every session leaves what waits on the owner in a project's
`.claude/memory/NEEDS-OWNER.md`: one queue per project, untracked, and
an entry goes to the queue of the repo its ticket lives in
(`session-rules`, `references/parking.md`). The `owner-queue` plugin of this
repository (0.5.0 or later) shows that file as a pane and carries an
answer back to the session that asked. This plugin works without it: the
queue is then read and answered in the file.

## Tests

`tests/test_session_dispatch.py`, at the repository root, runs the
script's dry run against a temporary project (Windows only; skipped
elsewhere). It covers each refusal, the start command for each tier, that a
dry run creates nothing, that `-Apply` is refused in a project
the owner has not listed, a profile's rules, base file and header, and
the memory hold, the floor's rise, the heavy hold and the override, each
through the dry run's `hold:` line, with a stub memory reader and stub
session rows (see [The memory hold](#the-memory-hold)). The copy of the
script that each test runs reads a list of projects of the test's own,
beside the copy, never the owner's file; the heavy places are tested
there: no key is one place, two places let a second heavy start through
and hold a third, three places hold a fourth, an idle heavy builder takes
no place, and 0, 4, a text, a fraction, `true` and `null` are refused.
The heavy line's folder is beside that copy too, and the copy's look and
longest wait are cut short. Its tests run `-Apply` with fakes for `claude`
and `gh`, start some runs in the background, and show the order of two
that wait, two that go with two places free, a dead place, the old turn
within 30 minutes and not after it, the memory hold that keeps a place, a
ticket edited during the wait, the override, the dry run, a broken place,
and that a start without `-Heavy` runs as before and leaves the folder alone.

`tests/test_closeout.py` builds throwaway repositories and runs
`closeout.py` against them on every platform: each refusal, a removal,
the dry run and list-only mode changing nothing, and what git itself
does with ignored files, an open file and a link out of a worktree.

`tests/test_context_alarm.py` runs the context alarm under Git Bash (or bash)
on made-up transcripts: each row of its table, each rule, and the time per
event on a transcript of 15 MB.

## Not proven

A start with the real `claude` program has not been run from this
plugin's tests. The token tests do run `-Apply`, with stand-ins for
`claude`, `gh` and `app_token.py` and a real worktree. The heavy and
memory refusals under `-Apply` are not run: a test reaches the same
verdict through the dry run, and a text test checks that `-Apply` refuses
on it after the first read of the rows and before the fetch. The writing of the mark, and its not being taken down by a dispatch
without `-Heavy`, also run only under `-Apply`: text tests pin their
order and the missing `Remove-Item`, and the reading of a mark, live by
a row or by its writer's process, is run by the tests through the dry
run. The heavy mark of another listed
project is read by the code the tests run for this project's own
builders, and the dry-run tests list a second project in their list of
their own and show the count across both. No test starts a real
`claude` program, so the first apply run with another listed project's
builder live is its check: read the `heavy:` line. Two heavy builders at work at once, with `heavyPlaces` at 2
in the owner's real file, has not been seen live: it is the owner's use
(#551), and the managers read the times of the first two.
One point to watch at the first one: whether `--disallowedTools` takes
path-scoped rules such as `Edit(.claude/settings.json)`. If it does not,
those rules are still enforced by the builders' settings file.
