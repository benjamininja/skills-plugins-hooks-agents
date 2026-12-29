# Machine layout

Every machine that runs these projects uses the same folders. This
document names them, says what depends on each, and gives the order of a
cold setup. A session on a new or restored machine can start from here.

It holds layout only. It repeats no step that another document owns, and
nothing from the private settings files.

## The rule

**Every machine uses the same user name and the same four roots below.**
The owner's settings files hold absolute paths and are tracked as they
are (#217, choice 3). With one layout they are identical on every
machine, and nothing has to be built to adapt them. A machine that
differs gets no error: a path in a settings file or a link simply stops
resolving.

## The four roots

| Root | Path | What lives there |
|---|---|---|
| User folder | `C:\Users\benha` | The configuration folder and the live clone. |
| Configuration folder | `C:\Users\benha\.claude` | A clone of the owner's private configuration repository: the global `CLAUDE.md`, the settings files, cross-project memory. Also the skill, agent and hook links, which are made on each machine and not tracked. |
| GitHub folder | `C:\source\Github` | One main checkout per project, named for its repository. Role sessions and builders work in worktrees under a checkout's `.claude\worktrees`. It is outside the user folder and outside any synced folder (#235). |
| Live clone | `C:\Users\benha\claude-live\skills-plugins-hooks-agents` | A second clone of this repository that only ever holds merged `main` and is never edited by hand. |

## What depends on each

- **Configuration folder.** Claude Code reads its settings and the
  global `CLAUDE.md` from here. Each project's `CLAUDE.md` names the
  preferences file in it by full path.
- **GitHub folder.**
  - The skill, agent and hook links point into this repository's main
    checkout here ([ADR-0011](../adr/0011-unified-distribution-architecture.md),
    Revision 3). A junction holds an absolute path: if the checkout
    moves, every link breaks without a message.
  - The settings files name folders here by full path, among them each
    project's owner queue file.
  - The closeout pulls name this repository's main checkout
    ([PROJECT-RULES.md](../../.claude/memory/PROJECT-RULES.md),
    "Closeout pulls").
- **Live clone.**
  - Plugins load from its `plugins\` folders; the settings file names
    them by full path (#195).
  - The manager runs its re-proof from here, and pulls it with the main
    checkout after every merge (#112).
- **Inside a checkout, made on each machine and never tracked:** the
  project's `.venv`, its raw data folders, its worktrees, its owner
  queue file (`.claude\memory\NEEDS-OWNER.md`), and the owner's own files
  in its `.claude\` folder: `dispatch.json` (without it no dispatch
  runs), the builders' settings file that `dispatch.json` names, the
  profiles file that its `buildersProfiles` key names (without it
  `dispatch.ps1` refuses a ticket with a `Profile:` line) and any base
  settings file a profile names, and `settings.local.json` (the deny
  rules every desktop session in the folder loads). A fresh clone has
  none of them. Where saved copies of the settings files are kept is
  #603's, not this page's. The owner's list of projects,
  `dispatch-projects.json`, is not in a checkout: it sits in the
  configuration folder
  ([the plugin's README](../../plugins/session-dispatch-managers-build-review/README.md),
  "The owner's list of projects").

## A cold setup, in order

Each step is owned by the document it names. A step that no other
document owns is written out here.

1. Create the user with the same name. Install Git for Windows (it brings
   Git Bash, which the hooks and Claude Code need), the GitHub CLI,
   Python and Claude Code, and the Claude desktop app. Install Python
   from python.org, at the version that `python-version` names in
   [.github/workflows/test.yml](../../.github/workflows/test.yml), and not
   the Microsoft Store's `python.exe` stub, which the dispatch script
   passes over. In a new terminal, `py -3 --version` must print that
   version: the commands below use `py -3`, the form the dispatch script
   tries first, so that the stub is never reached. Then sign in to GitHub with the owner's account:
   `gh auth login`. The next step clones a private repository.
2. Restore the configuration folder from the owner's private
   configuration repository, by that repository's own restore guide.
   Then sign in again to Claude Code and the desktop app: credentials are
   never tracked.
   **From here to step 5, work in a terminal outside Claude Code.** The
   restored settings hold the `git-guardrails` hook, which refuses every
   shell command when its file cannot be run
   ([its README](../../hooks/git-guardrails/README.md), "Install"), and
   its link is made only in step 5.
3. Clone each project into the GitHub folder, under its repository's
   name: `git clone https://github.com/benjamininja/<name>.git
   C:\source\Github\<name>`. This repository is
   `skills-plugins-hooks-agents`. The other projects are the folders in
   the owner's list of projects (`dispatch-projects.json` in the
   configuration folder).
4. Clone this repository a second time as the live clone, at the path
   above, with the command in the first block of
   [README.md](../../README.md), "Installation".
5. Make the links: [README.md](../../README.md), "Installation". It says
   which checkout the links point at (the main checkout where a manager
   runs closeout pulls, the live clone elsewhere) and which folder to run
   the script from.
6. Per project: its virtual environment, its git hooks and the owner's
   untracked files.
   - **This repository's virtual environment** is `.venv` in the main
     checkout. The tools in `tools\` use only Python's standard library.
     The tests need `pytest` and `pyyaml`
     ([.github/workflows/test.yml](../../.github/workflows/test.yml)
     installs these two), and the commit hook needs `pre-commit`
     ([CLAUDE.md](../../CLAUDE.md), "Project-wide rules"):

     ```powershell
     cd C:\source\Github\skills-plugins-hooks-agents
     py -3 -m venv .venv
     .\.venv\Scripts\python.exe -m pip install pytest pyyaml pre-commit
     .\.venv\Scripts\python.exe -m pre_commit install
     ```

     A builder's light `.venv` reads this one's packages
     ([the plugin's README](../../plugins/session-dispatch-managers-build-review/README.md),
     "Setup"): if this one is moved or rebuilt, those break.
   - **Another project** has its own `CLAUDE.md` and rules file for this.
   - **The owner's untracked files** are listed under "What depends on
     each", the owner's queue file among them. A project that is already
     set up, such as this one, already holds the tracked files that the
     plugin's README, "What the project owner does by hand", steps 3 and
     5, would copy in (the agent files, the tracked memory files, the
     `.gitignore` lines), and the rulesets of its step 8 are held by
     GitHub, not by the machine. Do not copy the plugin's templates over
     them. A fresh clone lacks the untracked files only. Of step 3, the
     queue file is one of them: start it from the plugin's
     `templates\NEEDS-OWNER.md`, because the manager's role file reads it
     at its start.
   - **The hooks of Claude Code** are linked by step 5. Which entries the
     settings files must hold is in [hooks/README.md](../../hooks/README.md),
     "Installing the hooks".
7. Quit the Claude desktop app fully, tray icon included, and start it
   again. A session reads its plugin folders once, when the app starts
   it. [The `owner-queue` README](../../plugins/owner-queue/README.md),
   "Install", shows how to check which folders the settings name and
   that no user-level variable overrides them.
8. Start one role session: open the main checkout in the desktop app and
   paste the role's start line. The planner's is in
   [PROJECT-RULES.md](../../.claude/memory/PROJECT-RULES.md), "The
   planner's start line"; the manager's is in
   [its role file](../../.claude/agents/tools-central-builder-manager.md),
   "Start line". The session reads its state file and finds its work from
   there. Before a project's first dispatch, run `claude` once in its
   main checkout and accept the trust prompt (the plugin's README, "What
   the project owner does by hand", step 11).

## Checking a machine against this document

Each line must print `True`:

```powershell
Test-Path "C:\Users\benha\.claude\settings.json"
```

```powershell
Test-Path "C:\source\Github\skills-plugins-hooks-agents\skills"
```

```powershell
Test-Path "C:\Users\benha\claude-live\skills-plugins-hooks-agents\plugins"
```

The links are checked with a dry run, which changes nothing and must
report nothing to create or repoint. Run it from the main checkout:

```powershell
cd C:\source\Github\skills-plugins-hooks-agents
.\tools\relink_live.ps1 -Source C:\source\Github\skills-plugins-hooks-agents
```

The rest is checked by `tools/drift_check.py` (#219), which reads and
writes nothing. Run it from the same folder, after `git fetch origin`:

```powershell
py -3 tools\drift_check.py
```

It compares the two clones with `origin/main` and with each other (P1 to
P3), each plugin folder with the live clone and its version (P4, P5), the
settings templates with the real files (P6, P7), the tracked settings
files with their uncommitted changes (P8), the role files with their
templates (P9), and the links with the checkouts (P10, P11). It prints one
line per pair: `same`, `differs`, `unreadable` or `skipped`, and never a
path or a setting. `--remote` adds one line (P0) that asks GitHub for
`main`.

How to read it on a new machine:

- **P1 to P5, P10 and P11 must read `same`.** They say whether the
  clones, the plugin folders and the links are where this page puts
  them.
- **`differs` on P6, P7, P8 or P9 is not by itself a missing step.** The
  owner's real settings and role files hold more than the templates, and
  P8 counts uncommitted edits. A working machine does not end with exit 0
  for this reason.
- **`unreadable` names a side that is missing** (a list of projects, a
  live clone, the configuration folder), so on a machine not yet set up
  it points at a step still to do.
- **The check is not the whole list.** With no links made at all P11 still
  reads `same` (the relink dry run above is the check for those), and no
  pair looks at the `.venv`, the commit hook or `settings.local.json`.
- **The exit code:** 1 when any pair differs, whatever else is
  unreadable; 2 when none differs and one is unreadable; 0 otherwise.

## When the layout changes

A root is moved only by a change to this document first, in a PR, with
the settings files, the links and the closeout pulls brought along in
the same sitting. The GitHub folder's move out of OneDrive on
2026-11-19 (#235) was such a change.

## Not covered here

- What the settings files hold, and the order of the private restore:
  the owner's private configuration repository.
- How the links are made and kept: `README.md`, "Installation".
- How a role session starts and what it reads: the `session-rules`
  skill and each project's rules file.
