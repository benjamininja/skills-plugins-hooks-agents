# git-guardrails

A Claude-Code-native `PreToolUse` hook adapted from
[mattpocock/skills](https://github.com/mattpocock/skills)'
[`skills/misc/git-guardrails-claude-code`](https://github.com/mattpocock/skills/tree/main/skills/misc/git-guardrails-claude-code).
Intercepts the Bash and PowerShell tools, and the desktop app's terminal
tool (`mcp__terminal__run_in_terminal`, #614), and blocks dangerous git
commands before they execute. Upstream's hook format already matches Claude
Code's; this is a behavior adaptation.

## What changed from upstream, and why

- **The terminal tool of the desktop app is read as a shell tool** (#614).
  It types a command into a tab of the Terminal panel; its input has the same
  `command` key. The hook knows it by its name in the hook input, so a Bash or
  PowerShell call starts no extra program for it, and an input of this tool
  with no readable command is blocked. The folder the command runs in is the
  tab's (the tool's own `cwd` for a new tab, unknown for a tab used again), and
  neither the input's top-level `cwd` nor `CLAUDE_PROJECT_DIR` says it. So for
  this tool, with no `-C` in the command, a push that names no branch (`HEAD`
  and `@` count as none) is blocked whatever is checked out, and the message
  asks for the branch by name or for `-C`; and a force branch delete is
  blocked, since the merged-PR check would ask in the wrong folder, and the
  message asks for `-C` with the folder, even for a branch whose pull request
  has merged. A `-C` counts only when its value is a full path written out
  (from the root or a drive, nothing the shell still has to fill in: no
  variable, tilde, substitution or glob); any other value, a relative folder
  included, is read as if no `-C` was given. With such a `-C` both are judged
  as for the other tools, and a push that names a feature branch passes. It
  reads this tool only when the settings that name the hook name the tool in
  the matcher (`settings-snippet.json`).
- **A `grep` or `sed` that fails blocks the command** (#614). The hook asks
  `grep` and `sed` for its readings of a command. When one of them cannot
  start or ends with an error, its empty output is not read as "nothing
  found": `grep` must end with 0 or 1, and `sed` with 0, or the command is
  blocked, as it already is when `awk` fails. Where the hook reads a helper's
  output and an empty answer already ends in a block, nothing changed. The
  other helpers are not covered: when the `git` run that reads the checked-out
  branch for a push that names no branch fails, the branch comes back empty
  and the push passes, as before.

- **`git push` is branch-aware, not blanket-blocked.** Upstream blocks
  every `git push`. This repo's actual need (see the direct-to-`main`
  incident this hook exists to prevent) is narrower: block pushes that
  *target* `main`/`master`, allow feature-branch pushes through. Detection:
  - An explicit `main`/`master` word in the push's own words, in any of its
    readings: the whole word, after a space, a colon, a plus sign or
    `refs/heads/` (covers `git push origin main`,
    `git push origin HEAD:main`, `git push origin :main` (delete),
    `git push origin feature:main`, `refs/heads/main`) → blocked regardless
    of what's currently checked out. A `main` in another segment of the
    command (`git status; echo main`) is not the push's word. A target
    spelled as a partial ref path is not that word and passes, on `main` too;
    the ruleset on `main` is the layer for it.
  - No explicit branch named at all (`git push`, `git push origin`,
    `git push -u origin`; `HEAD` and `@` name none) → implicitly targets
    whatever's checked out (from the terminal tool, with no `-C`, it is
    blocked instead, above);
    falls back to `git rev-parse --abbrev-ref HEAD` and blocks only if
    that's `main`/`master`. The branch is read in this order: the
    command's own `-C` path; then the top-level `cwd` field of the hook
    input, which is the folder the tool call starts in (the worktree, in a
    worktree session); then `CLAUDE_PROJECT_DIR` (the main checkout in a
    worktree session), then `$PWD`. So a plain push from a worktree on a
    feature branch passes while the main checkout sits on `main`, and the
    same push from a worktree on `main` still blocks.
  - **Rule B, an allowlist (owner's decision on #135, replacing a word
    list that kept finding new spellings).** The `cwd` is used, and so the
    `CLAUDE_PROJECT_DIR` lookup skipped, only when the whole command is
    exactly a plain push: one segment (no `;`, `&&`, `||`, `|`, `&`, no
    newline), no wrapper, subshell, substitution, backtick, variable, `$`
    or env prefix, and the words are `git push`, then optionally `-u` or
    `--set-upstream`, then optionally one bare remote name (letters,
    digits, `.`, `_`, `-`, not starting with `-` or `.`). No global git
    option (`-c`, `-C`, `--git-dir`, `--work-tree`, any other), no other
    push flag (`--mirror`, `--all`, `--tags`, `-f`...) and no refspec.
    Anything else, even a command close to a plain push, falls back to the
    old lookup (`-C`, then `CLAUDE_PROJECT_DIR`, then `$PWD`). The Bash and
    the PowerShell tool get the same rule. A directory change is never
    parsed, so a `cd` built any way at all falls back.
  - Only a string-valued `cwd` directly inside the outermost JSON object
    counts, not one nested in `tool_input`. JSON `\\` decodes to a
    backslash. A missing or empty `cwd`, or one that is not a repo, falls
    through to `CLAUDE_PROJECT_DIR`. A `cwd` that is used and is on a
    network path blocks, as a network `-C` path does, and is never given
    to git. Needs `awk` (Git Bash and Linux have it). Source: the Claude
    Code docs, [worktrees](https://code.claude.com/docs/en/worktrees.md)
    and [hooks](https://code.claude.com/docs/en/hooks.md) (#135).
  - An explicit non-main branch named (`git push origin my-feature`) →
    always allowed, even if `main` happens to be checked out locally.
- **`reset --hard` / `clean -f` / `checkout .` / `restore .` stay
  blanket-blocked** — these are destructive regardless of branch, so no
  branch-aware logic applies (kept per explicit decision when this hook was
  built, 2026-07-11). Matching is by meaning, not by one spelling: any flag
  cluster containing `f` on `clean` (`-df`, `-xdf`, `--force`), `--hard`
  anywhere after `reset`, `checkout -- .`. `git restore --staged .` is
  allowed (it only unstages).
- **A force branch delete is allowed only after its PR merged** (owner
  decision 2026-11-03; the repo squash-merges, so plain `-d` always refuses
  a merged branch). Any spelling counts: `-D`, bundles like `-Dq`, `-df`,
  `-fd`, `--delete --force`, `-d --force`, `-d -f`. It passes only when
  every branch it names has a merged PR
  (`gh pr list --head <branch> --state merged --json headRefOid`, run in the
  `-C` dir when one is given, 10 s cap) and the branch's local tip
  (`rev-parse refs/heads/<branch>`) equals that PR's `headRefOid`, so a
  commit made after the PR's last push stays blocked. It blocks when `gh` is
  missing, fails or times out, when no branch is named, when a name is a
  pattern or the segment holds `$` or a backtick, and when `-C` is a network
  path. The message says why (`no merged PR for 'x'`, `'x' has commits after
  its merged PR`). Text after a `#` never adds a name. Deleting the checked-out
  branch stays git's own refusal; `push --delete` is unchanged (the push rules
  cover it). Needs `gh` on `PATH` and a GitHub remote in the repo.
- **Global options are stripped before matching** (2026-10-12).
  `git -C <path> push origin main`, `git -c k=v reset --hard` and
  `git --git-dir=<dir> clean -fd` used to pass because the match was on the
  literal text `git push` / `git clean -f`. A bare push with `-C <path>`
  looks up the branch checked out in that path, not in the session's repo.
- **Each `&&` / `||` / `;` / `|` / `&` segment is checked on its own**, and
  a line continuation (`\` or a PowerShell backtick before a newline) is
  joined first, so a push cannot be separated from its refspec.
- **Shell punctuation is read as spaces.** Quotes, backticks, parentheses,
  braces and `$` become spaces before matching, so `(git push)`,
  `bash -c 'git restore .'` and `git submodule foreach 'git checkout .'`
  are judged like the plain command.
- **The command is also read the way the shell reads it** (#168, owner's
  ruling on the fail-closed design; [ADR-0017](../../docs/adr/0017-git-guardrails-reads-like-the-shell.md)).
  Each segment gets a Bash reading and a PowerShell reading, for both tools:
  quotes are removed and joined (`g''it`, `"git"`, `ma"in"`), escapes are
  resolved (`g\it`, PowerShell ``g`it``), and a word whose last path part is
  `git` in any case, with or without `.exe`, `.cmd`, `.bat` or `.com`,
  reads as `git` (`Git`, `GIT.EXE`, `& "C:\Program Files\Git\cmd\git.exe"`).
  `git-push` and the other guarded verbs spelled `git-<verb>` read as
  `git <verb>`, and the word after `git` is lowercased. Quoted text is read
  again, up to three passes, so `bash -c '"Git" reset --hard'` is seen too.
  The whole segment is read this way, so a quoted refspec such as
  `HEAD:ma''in` reads `main` and blocks. A word the hook cannot read (it
  holds `$`, or an unquoted `*`, `?` or `[`) that comes right before a
  guarded verb or a dash word is tried as `git`: `$g push origin main`
  blocks with "cannot tell whether '$g' is git — name git literally".
  The literal reading above still runs; a block from any reading stands,
  and an exemption holds only when it holds in every reading.
- **Odd syntax next to a guarded verb is read as git** (#295). The reader is
  not a full shell parser, so a backtick, a bracket of any kind, a `$` or a
  redirection can make it read past a git word or a verb it has not
  understood. Each segment that holds one of these marks gets three more
  readings, first with its quotes and escapes taken away as the shell does:
  a quoted or escaped sign is text, never a mark, a quoted text with blanks
  is also read once as one word, and an empty quoted word stays a word. A
  quoted text that holds quotes of its own, which an outer command may run
  again, is read once more with those quotes taken away. A guarded verb
  whose word before it is a mark, or follows one, is read as git, with its
  arguments split at the marks; a `$` stays on the word after it, so a name
  built at run time is never read as a plain one. A redirection with its
  target counts as one mark but no word, and a mark is never taken as its
  target: a substitution there keeps its brackets. The hook looks past a
  redirection for the word before the verb, and a literal git, or a name
  with a wildcard, found there counts too. And after a literal git, a word
  at the verb's place that holds a mark is tried as each guarded verb; an
  option value written in brackets or backticks, in either spelling of the
  option, is skipped whole first. These readings stay narrow, so that the
  ordinary commands of the counts of real calls on PR #529 are not refused:
  the value of a global option such as `-C` stays one word when it holds a
  variable and no bracket, so a push into a folder named by a variable is
  judged by that folder's branch, and a written-out `-C` folder is kept in
  these readings too; such an option counts as git's only right after git
  or after another of its options; a verb right after an opening bracket or
  backtick is a command's own name; a plain word right after a plain
  opening bracket is a command of its own; a plain word that closing
  brackets end is not tried as each verb; a curly bracket that stands
  alone, with blanks around it, where a command starts, opens or closes a
  block as a round bracket does, while one that touches a word, follows a
  `$` or stands among a command's arguments stays odd syntax; the search
  for the word before the verb stops at a command separator; the arguments
  end at a separator outside brackets, and at the bracket that closes a
  plain bracket around the verb, but go on past the end of a substitution;
  and a full stop that touches the end of a substitution of plain words is
  passed over when no redirection stands between it and the verb (a full
  stop that stands as a word of its own is not). When the command is split
  into its commands, the closing bracket of a case pattern, a comment and an
  expansion in braces inside a substitution are meant not to end it, so that
  a separator there does not cut a guarded verb from its later arguments. That
  holds for the plain cases only; some forms still cut them (see the limits
  below). **There are two cuts.** The hook also cuts the command as the hook
  before #295 did, word for word, beside the new cut. A piece of that old cut
  which holds more than one command, and which the new cut did not give, is
  read whole as well, by the readings that hook had and none of the
  odd-syntax readings of #295 (those would refuse harmless scripts again);
  the word reader of today is used, not the code of then. Those pieces are
  read before the pieces of the new cut and once more after them: a switch to
  `main` in such a piece must be known before a later push, and a push in
  such a piece must be judged after an earlier switch. So on the cut the hook
  is meant to refuse what the hook before #295 refused, in the classes tried.
  It does not in every spelling: five differences from that hook are known,
  by class. (1) An option of git of its own that stands after a later word
  that reads as git can swallow the word that was refused before; git itself
  does not take such an option there. (2) A push followed by a switch to
  `main` in such a piece is refused, where the hook before #295 passes it on
  a feature branch, since the old pieces are read first. (3) A push that
  names no branch, ended by a line end or a semicolon and followed by a plain
  switch to `main`, is refused on a feature branch when an earlier
  substitution or subshell in the same command holds a comment with an
  apostrophe, where the hook before #295 passes it. Way around it: the push
  and the switch as two calls. (4) A push piece that stands twice in the same
  words, once before and once after a switch to `main`, can be missed the
  second time, when the new cut is out of step there: the old piece is
  skipped by its text, not its place. The hook before #295 refuses it. (5) A
  push that names no branch, followed by a switch to `main`, is refused on a
  feature branch when the command also holds an input duplication, where the
  hook before #295 passes it. Apart from (3), a plain switch after a push
  that the new cut also gives still passes (a push that only an old piece
  shows is judged again after the switch, and is refused). Two of the rules
  of the new cut are narrow. A comment sign counts only inside a
  substitution, a process substitution, backticks, or a bracket that opens
  where a command starts; in a bracket inside a sentence, such as a ticket
  number in brackets in a commit message, it is text. A comment ends where
  its line ends, or, while backticks are open, at the next backtick that no
  backslash escapes. The hook
  reads a line end as a semicolon, so a semicolon inside a comment ends it
  too. And the word `case` opens a case pattern only where a command starts,
  which after a word is only `then`, `do`, `else`, `elif`, `if`, `while`,
  `until`, `time` or an exclamation mark, so `grep -c case` inside a
  substitution is plain text. Such a block
  says that the command was read as git because of shell syntax next to a
  guarded verb, and asks for the plain command. An unknown git option of
  the form `--word` or `--word=value` right after git no longer hides the
  verb; a long flag after a later word that ends in git stays a flag of the
  subcommand. Input duplication (`<&`) is dropped like output duplication
  in the first text, and neither is dropped there when an odd number of
  backslashes, or PowerShell's escape (a backtick), comes right before its
  sign: the sign is then a plain word, and the `&` or `|` still ends the
  command. PowerShell has no backslash escape, so the command is also read
  with every pair dropped; that second text is exactly the one of the hook
  before #295, so it drops `&>`, `>&` and `>|` and leaves `<&` alone: every
  input duplication keeps its sign there, so its `&` stays a separator in
  that text, whether or not the shell accepts the command.
  These readings cover the forms named here and no more: the classes that
  stay open are listed under "The odd-syntax reader is not complete", below.
- **Prose in a here-document can be refused.** The hook does not know that
  a here-document's lines are text, so a line of prose that names a guarded
  verb next to one of the marks can be read as a command. A placeholder in
  angle brackets in a sentence is not read that way, since the shell treats
  the brackets as redirections, unless it stands right after another mark:
  that is a real command form, and it stays refused. Where such a text is
  refused, write it with a file tool and pass the file.
- **Redirections are dropped before matching.** `2>&1`, `&>file`, `>file`
  and `<file` are removed with their target, so `git push 2>&1 origin main`
  and `git clean -fd>/dev/null` are judged like the plain command, and a
  log file is never mistaken for a refspec.
- **Every spelling of the whole tree is blocked** for `checkout` / `restore`:
  `.`, `./`, `./.`, `./*`, `..`.
- **`HEAD` and `@` count as "whatever is checked out"**, so
  `git push origin HEAD` gets a branch lookup like a bare `git push`. It is
  not a plain push (rule B), so the lookup reads the `-C` path, then
  `CLAUDE_PROJECT_DIR`, then `$PWD`, never the hook input's `cwd`. The block
  message says so when the hook input has a `cwd` that was not read.
- **A switch to `main` earlier in the same command blocks a later bare
  push** (`git checkout main && git merge x && git push`), because the
  lookup would otherwise see the branch from before the command ran. So
  does a create flag whose new branch is `main` or `master`
  (`git switch -c main`, `git checkout -B main`, `-bmain`, `-fbmain`,
  `--create=main`, a long option abbreviated with `=` such as `--cre=main`,
  a split name such as `ma''in`, `--ignore-other-worktrees -C main`).
  **Nothing clears the switch** (owner's ruling on #135): once an earlier
  segment of the command switches to `main`, a later bare push is held,
  whatever comes between, even a real create (`git checkout main; git
  checkout -b x; git push -u origin`), because the hook cannot see whether
  a create succeeded (git refuses `-d` with a create, and a branch that
  already exists fails). A push that names its target (`git push -u origin
  x`) is unaffected. The server-side ruleset on `main` is the layer that
  covers the rest.
- **When in doubt it blocks.** Text after a `#` still counts toward a
  block and never toward an exemption, so
  `git push origin my-feature # not main` is blocked. Reword the comment.
- **No `jq` dependency.** Upstream's script requires `jq` to parse
  `tool_input.command`; `jq` is not reliably on `PATH` in this machine's Git
  Bash, so extraction uses a regular expression in bash itself (`=~`; it
  was `sed` before #289, and still is for a hook input over 2,000
  bytes). It honors escaped quotes, so a command
  containing `"` (a quoted path, a commit message) is read in full — the
  original extraction stopped at the first quote and missed everything after
  it.
- **The input is read as bytes, in every locale** (#464). The hook sets
  `LC_ALL=C` first, so a byte that is not valid UTF-8 and an emoji read the
  same with a UTF-8 locale set and with none. An empty input ends with exit
  0. An input with no command in it is blocked, unless it names a tool that
  is not a shell tool (Bash, PowerShell or the terminal tool; any other
  exits 0). So is a command that is
  empty once its escapes are read, or empty once its line continuations
  are joined (a lone backslash before a newline).

## Layered-defense note

Every layer that stands today, from the outside in:

1. **A GitHub ruleset on `main`**: require a pull request, block force
   pushes, block deletion. GitHub then refuses any direct push to `main`
   however the command is spelled, from any tool or machine. Set it in every
   repo this hook guards. It is the layer that cannot be bypassed locally.
2. **The deny rules of the settings files** (the owner's files, and the
   builders' settings, which also leave a command that matches no allow rule
   refused). A deny rule refuses a command that names its pattern, not only
   one that runs it. They bind the sessions that load them, and each one is
   a pattern, not a reading of the shell.
3. **This hook**, the seatbelt in front of those: the second layer for pushes
   and, for the local destructive commands (`reset --hard`, `clean -f`,
   `checkout .`, `restore .`, a force branch delete), which the server never
   sees, the layer for every session; the builders' settings template also
   denies one of them.
4. **Work that is committed and pushed**, and GitHub's own restore of a
   branch that held a pull request. What keeps a loss small once the others
   have been passed.

**Known limits in a repo with no ruleset on `main`** (#168): these classes
still push to `main` past the hook. No form is printed here.

- A target name built at run time. A quoted target is read and blocked.
- A local `main` made by a switch that does not name it, when no local
  `main` exists.

**Accepted as known limits** (the owner, 2026-12-29, #614). Each is named by
class; none is fixed here.

- **#200:** a program start that is given git's words as a list of its own.
- **#213:** a push that deletes a remote branch with no delete flag. What
  limits it: the builders' settings in use here refuse it (the tracked
  template of those settings does not), a branch that held a pull request
  can be restored on GitHub, and `main` can't be deleted.
- **A word made at run time inside an exemption** (reported on #295, older
  than it): a substitution that prints nothing can hide a word that one of
  the hook's exemptions reads, the restore exemption and the target of a
  push.

This hook is a text match on one tool call made by **Claude Code itself**.
It does not see:

- git run from inside a script, a Makefile, or a shell alias/function
- `gh api` or any other tool that writes to the remote without `git push`
- a `cd` in an earlier tool call, or one built at run time. From Bash and
  PowerShell a bare `git push` is judged against the folder the hook input's
  `cwd` names (where the tool call starts) unless `-C <path>` is given or the
  command is not exactly a plain push (rule B above), which falls back to
  `CLAUDE_PROJECT_DIR`. From the terminal tool the folder is unknown, so a
  bare push needs a named branch or a full-path `-C`, and a force branch
  delete needs a full-path `-C`
- a push typed by hand in a terminal of any kind, or from another machine
- a git name built at run time that the hook cannot read, that does not
  sit right before a guarded verb or a dash word, and with none of the odd
  marks above next to the verb, such as a word built by syntax with no
  backtick, bracket, `$` or redirection in it
- a git name and its verb that are both built at run time, such as both
  kept in variables. Either one alone is read: a git name kept in a
  variable before a guarded verb, or a verb kept in one after a literal git
- a guarded verb whose word before it is plain, with the mark only further
  back, and a git global option of one dash the hook does not know
  (#200)

**The odd-syntax reader is not complete, and its search has ended** (#295).
Each review round of the reader closed the forms it was given, and the next
reviewer found a near neighbour in most classes. Ben chose on 2026-12-28 to
stop there: what the reader does now is kept, the one rule that refused
harmless commands is narrowed (above), the old cut runs beside the new one
(above), and these classes stay open. Over 40,433 real commands of the
sessions, odd syntax hid no harmful git command. The classes:

- A text nested in another, whose inner quotes are escaped, and one other
  kind of quoting with an escaped quote, can pass.
- An escaped redirection sign, or an escaped separator, inside an outer
  quoted command can pass.
- An empty quoted word that touches the sign before it can be lost.
- A global option whose value is a substitution that holds a redirection is
  not always skipped as one value.
- A folder with a blank in its name, and under PowerShell an unquoted
  Windows path, can be lost.
- A forced delete of a list of branch names, or of a name made at run time,
  still gets the merged-PR exemption.
- An option letter that follows another program's option can be taken for a
  git option.
- Some forms of a separator or a closing bracket inside a substitution still
  cut the arguments. Two of them: a semicolon inside a comment ends the
  comment, and a closing bracket later in that comment then ends the
  substitution; and a bracket that holds real code but opens neither after a
  substitution sign nor where a command starts is read as a bracket in a
  sentence, so its comment sign is text. The second is PowerShell's argument
  and array brackets and Bash's array assignment.
- A redirection from a substitution before a hidden verb can pass.

What keeps a loss small in all of these is work that is committed and
pushed, and the ruleset on `main` for a push to `main`.

The ruleset above is the layer that cannot be bypassed locally; this hook
is the seatbelt in front of it.

The force-delete exemption trusts `gh`'s answer for the current repo's remote,
asked in the folder the command names with `-C` or else the session's own
(from the terminal tool, only with a full-path `-C`); it does not see a branch
deleted from a script, an alias or a terminal.

## Install (global — one machine-wide install, works in every repo)

1. Link this folder into `~/.claude/hooks/git-guardrails` with
   `tools/relink_live.ps1` (see the repo README's Installation section).
2. Merge `settings-snippet.json`'s `hooks.PreToolUse` entry into
   `~/.claude/settings.json` (merge into the existing `PreToolUse` array if
   one is already there — don't overwrite other hooks or settings). The
   matcher is `Bash|PowerShell|mcp__terminal__run_in_terminal`: the three
   tools pass the command as `tool_input.command`. A settings file whose
   matcher is the older `Bash|PowerShell` leaves the terminal tool unread.
   With the snippet's `timeout` of 120 and `onFailure`
   of `block`, a command is refused when the hook can't judge it, and that
   needs Claude Code 2.1.295 or later; if the hook's own file is broken,
   every shell command is refused until it is mended from a terminal outside
   Claude Code.
3. No other dependencies: it works with the shell tools already present in
   Claude Code's Bash environment (`sed`, `awk`, `tr`, `grep`). Since #289
   a hook run starts few programs, and for a command in plain ASCII their
   number does not grow with the number of git segments: one `awk` run
   reads the hook input's `cwd` and builds every reading of the command,
   and, when some reading names git, two `sed` runs take the `-C` path and
   strip the global options for all readings at once. On plain ASCII the
   checks are bash's own `[[ =~ ]]` and parameter expansion. A reading
   with a byte above 127 is matched with `grep -E`, as before #289: one
   `grep` run asks of all such readings at once whether they name git,
   and each check of one that does starts a `grep` of its own. A push
   that is not blocked by its target adds
   five programs (`sed`, `tr`, `grep`, `tail`, `grep`), and a `git
   checkout` or `git switch` two `sed` runs; the lookups of a push that
   names no branch and of a force branch delete (`git`, `gh`, `grep`,
   `sed`) come on top. A hook input over 2,000 bytes is read out of
   its JSON with `tr` and `sed` as before #289, whose time grows in line
   with the input, where bash's own matching of the whole input grows
   faster. A test counts the starts on short commands, and another puts a
   time limit on long ones.

## Tests

`tests/test_git_guardrails.py` feeds the hook the JSON a `PreToolUse` hook
receives and asserts blocked (exit 2) or allowed (exit 0) for every pattern
and every bypass found so far; `gh` is a PATH shim there, so no network and no
branch is touched. It runs in CI on Ubuntu and Windows
(`.github/workflows/test.yml`). Locally: `pip install pytest pyyaml`, then
`python -m pytest -q tests`. A new bypass lands as a pinned case alongside
its fix.

## Verify

```bash
echo '{"tool_input":{"command":"git push origin main"}}' | ./block-dangerous-git.sh
# exit 2, BLOCKED message on stderr

echo '{"tool_input":{"command":"git push origin my-feature-branch"}}' | ./block-dangerous-git.sh
# exit 0, silent
```
