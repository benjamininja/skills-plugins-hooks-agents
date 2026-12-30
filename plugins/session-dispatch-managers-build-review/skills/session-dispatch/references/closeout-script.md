# The closeout script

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
from `refs/remotes/origin/HEAD`, so the pull or the fetch of step 2 of
`closeout.md` comes first.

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
