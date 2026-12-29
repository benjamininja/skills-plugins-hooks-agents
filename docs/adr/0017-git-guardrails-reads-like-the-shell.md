# git-guardrails reads commands by the shell's rules, and tries what it can't read as git

- Status: proposed. The decision text below is a draft for Ben to accept
  at PR review, before merge (Ben's ruling on #168, question 4). Revised
  2026-12-29 (Revision 1 below: the terminal tool, a failed helper, and the
  accepted limits of #200 and #213).
- Date: 2026-11-14
- Scope: `hooks/git-guardrails/block-dangerous-git.sh`, its README and
  `tests/test_git_guardrails.py`
- Ticket: tools #168; the design is #168 issuecomment-6885270333, and Ben's
  rulings are issuecomment-6885492170

## Context

The hook judges the text of one shell tool call. Its is-it-git gate and
every check matched the literal lowercase word `git`, followed by
whitespace. So `"git" reset --hard`, `g''it clean -f`, PowerShell
`Git checkout .` and `& "C:\Program Files\Git\cmd\git.exe" push origin
main` skipped every check, not only the push check (F5, found in the
review of PR #159). The server ruleset on `main` stops a push however it
is spelled, but it never sees the local destructive commands.

The obvious fix, adding those four spellings to the gate, is the pattern
#135 had to abandon. Rule A's word list of directory changes (PR #140) was
bypassed one spelling at a time (`$'\x63d'`, `$(printf c)d`, `${v}d`), and
Rule B replaced it with an allowlist. A gate list of git spellings has the
same next spellings waiting: `g\it`, `$'\x67it'`, `/usr/bin/g?t`,
`/usr/lib/git-core/git-push`.

## Decision

- **Read, don't list.** Each segment is read the way Bash reads it and the
  way PowerShell reads it: quotes removed and joined, escapes resolved. A
  word whose last path part is `git` in any case, with an optional
  `.exe`, `.cmd`, `.bat` or `.com`, is `git`. Both readings run for both
  tools.
- **The whole segment is read**, not only the git name (Ben, question 1).
  So a quoted refspec such as `HEAD:ma''in` reads `main` and blocks.
- **What the hook can't read is tried as git.** A word holding `$` or an
  unquoted glob, right before a guarded verb or a dash word, gets a
  reading with that word as `git`. If that reading blocks, the command
  blocks with "cannot tell whether '<word>' is git".
- **Add readings, never replace them.** The literal reading the hook had
  before still runs, and a block from any reading stands. So no earlier
  block can weaken, and an exemption holds only when it holds in every
  reading.
- **A future bypass of the same kind is fixed in the reading**, not by
  adding a form to a list.

## Alternatives rejected

- **A list of git spellings for the gate.** It is bypassed one spelling
  at a time, as #135's Rule A was.
- **Refuse instead of read**: block any segment with a guarded verb whose
  git-like word isn't plain lowercase `git`. It still needs a lexer to
  spot `g''it`. It also blocks ordinary PowerShell, such as
  `& "C:\Program Files\Git\cmd\git.exe" push origin my-feature`.
- **The reading for the git name only** (question 1, option 2). The hook
  would read the name one way and the refspec another, which is the
  mismatch F4 came from.

## Consequences

- The four F5 spellings, and the others of their class, are judged as
  git for every guarded command. Each has a test in Bash and PowerShell.
- The hook gains one `awk` program, the lexer. A command with quotes or
  a spelled name runs the checks once for each distinct reading (at most
  a few). A force-delete name is asked of `gh` once per command.
- Case-folding is stricter than Bash on Linux, where `GIT` is not git.
  That is the fail-closed side.
- Still out of reach: a refspec built at run time, F13,
  `git switch -c "$x"main`, a name built at run time that does not sit
  before a guarded verb, and unknown git global options of one dash (#200). The
  ruleset covers these only when they push to `main`. For the local
  destructive commands (`reset --hard`, `clean -f`, `checkout .`,
  `restore .`, a force branch delete) nothing behind the hook covers them.
- The reader is not a full shell parser. Since #295, odd syntax next to a
  guarded verb is read as git instead of parsed: a backtick, a bracket of
  any kind, a `$` or a redirection. The quotes and escapes are first taken
  away as the shell does, so a quoted or escaped sign is text and no mark;
  a quoted text that holds quotes of its own is read once more without
  them, for an outer command that runs it again. A guarded verb whose word
  before it is such a mark, or follows one, gets a reading as git, with its
  arguments split at the marks and a `$` kept on the word after it. A
  redirection with its target is one mark but no word, and a mark is never
  its target: the hook looks past it for the word before the verb, and a
  literal git, or a name with a wildcard, found there counts. After a
  literal git, a word at the verb's place that holds a mark is tried as
  each guarded verb, past an option value written in brackets or backticks.
  These readings are added to the others, as the decision above says. They
  were narrowed after the counts of real calls on PR #529, so that the
  ordinary commands those counts found pass: a global option's value that
  holds a variable and no bracket is one word, a written-out `-C` folder is
  kept, and such an option is git's only right after git or another of its
  options; a verb right after an opening bracket or backtick, and a word
  right after a plain opening bracket, are command names; a plain word that
  closing brackets end is not tried as each verb; a curly bracket that
  stands alone where a command starts is a block, as a round one is, and
  one that touches a word, follows a dollar sign or stands among a
  command's arguments stays odd syntax; separators end the search and the
  arguments; a plain bracket ends the arguments where it closes, a
  substitution does not; and a full stop that touches the end of a
  substitution of plain words is passed over when no redirection stands
  between it and the verb, since the other readings parse that case. Where
  the command is split into its commands, a case pattern's closing
  bracket, a comment or an expansion in braces inside a substitution is
  meant not to end the substitution, in the plain cases; some forms still
  do (see the limits below). A comment sign counts there only inside a
  substitution, a process substitution, backticks, or a bracket that opens
  where a command starts; in a bracket inside a sentence, such as a ticket
  number in brackets in a commit message, it is text. A comment ends where
  its line ends, or, while backticks are open, at the next backtick that no
  backslash escapes; a line
  end reads as a semicolon by then, so a semicolon inside a comment ends it
  too. The word `case` opens a case pattern only where a command starts,
  which after a word is only `then`, `do`, `else`, `elif`, `if`, `while`,
  `until`, `time` or an exclamation mark. Ben chose this smaller way over a
  list of all syntax that the reader parses (#295, 2026-12-26).
- Two cuts (#295, Ben's answer of 2026-12-28, "Fix it once more"). The new
  cut above replaced the one of the hook before #295, and each review round
  found a spelling in which the new cut loses what the old one caught, so
  the old cut runs beside it, word for word. A piece of the old cut that
  holds more than one command, and that the new cut did not give, is read
  whole as well, by the readings that hook had and none of the odd-syntax
  readings (with them, harmless scripts would be refused again); the word
  reader of today is used, not the code of then. Those pieces are read before
  the pieces of the new cut and once more after them: a switch to `main` in
  such a piece must be known before a later push, and a push in such a piece
  must be judged after an earlier switch (the re-check at 152f9cd found the
  order wrong: read last alone, a switch that only an old piece shows came
  after the push was judged). The text with every redirection pair reduced is
  exactly the one of the hook before #295, so it leaves input duplication
  alone, every pair of it; the first text still reduces it. On the cut the
  hook is meant to refuse what the hook before #295 refused, in the classes
  tried. It does not in every spelling: five differences from that hook are
  known, by class. (1) An option of git of its own that stands after a later
  word that reads as git can swallow the word that was refused before; git
  itself does not take such an option there. (2) A push followed by a switch
  to `main` in such a piece is refused, where the hook before #295 passes it
  on a feature branch, since the old pieces are read first. (3) A push that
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
  shows is judged again after the switch, and is refused).
- What #295 does not see: a guarded verb whose word before it is plain,
  with the odd syntax only further back; a git name built with none of the
  marks; a git name and its verb both built at run time, such as both kept
  in variables. A git option of the form `--word` or `--word=value` right
  after git no longer hides the verb; it is read so only there, never after
  a later word that ends in git. Every two-dash global option of git's own
  is known by name after a word before git too. A redirection sign after an
  odd number of backslashes, or after PowerShell's escape character, is a
  plain word, so the `&` or `|` beside it still ends the command; since
  PowerShell has no backslash escape, the command is also read with every
  such pair after a backslash reduced.
  A git global option of one dash that the hook does not know still can
  (#200).
- The reader is not complete, and the search for its gaps ended (#295, Ben's
  choice of 2026-12-28). Two review rounds each closed the forms they were
  given, and the next reviewer still found a near neighbour in most classes.
  Over 40,433 real commands of the sessions, odd syntax hid no harmful git
  command. So what the reader does is kept, the one rule that refused
  harmless commands is narrowed, the old cut runs beside the new one, and
  these classes stay open:
  - a text nested in another whose inner quotes are escaped, and one other
    kind of quoting with an escaped quote;
  - an escaped redirection sign, or an escaped separator, inside an outer
    quoted command;
  - an empty quoted word that touches the sign before it;
  - a global option whose value is a substitution that holds a redirection,
    which is not always skipped as one value;
  - a folder with a blank in its name, and under PowerShell an unquoted
    Windows path;
  - a forced delete of a list of branch names, or of a name made at run
    time, which still gets the merged-PR exemption;
  - an option letter that follows another program's option, taken for a git
    option;
  - some forms of a separator or a closing bracket inside a substitution,
    which still cut the arguments. Two of them: a semicolon inside a
    comment ends the comment, and a closing bracket later in that comment
    then ends the substitution; and a bracket that holds real code but
    opens neither after a substitution sign nor where a command starts,
    such as PowerShell's argument and array brackets and Bash's array
    assignment, is read as a bracket in a sentence, so its comment sign is
    text;
  - a redirection from a substitution before a hidden verb.

  What keeps a loss small in all of these is work that is committed and
  pushed, and the ruleset on `main` for a push to `main`. A sentence above
  that says the reader parses a form reads as true for the plain cases it
  names, and for no more than that.
- The cost: a line of prose in a here-document that names a guarded verb
  next to one of the marks can be refused, since the hook does not know
  that a here-document holds text. A placeholder in angle brackets in a
  sentence is not read as a mark before the word after it, so the commonest
  such prose passes; right after another mark it is a real command form and
  stays refused. The rest is written with a file tool.

## Revision 1 (2026-12-29): the terminal tool, a failed helper, and accepted limits

Ticket: tools #614, closing #200 and #213. The decision above does not change.

- The hook also reads the desktop app's terminal tool as a shell tool. Its
  folder is the tab's and unknown to the hook, so from that tool a push that
  names no branch and a force branch delete are refused unless the command
  gives the folder with `-C` as a full path written out.
- A `grep` or `sed` that fails where the hook reads its output for a reading
  of the command refuses the command, as a failed `awk` already did.
- The limit on a git global option of one dash that the hook does not know
  (#200, named twice under Consequences above) is
  accepted as a known limit by Ben on 2026-12-29, by class: a program start
  that is given git's words as a list of its own. #213, a push that deletes a
  remote branch with no delete flag, is accepted the same way. The hook's
  README lists both, with what keeps a loss small.
