# Closeout

The steps, in order. What the script checks, its verdicts, its exit codes
and its list-only mode are in `closeout-script.md`: read it when the script
refuses or keeps something, and before `--list`.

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
   origin deletes the branch on GitHub; a `state/*` branch is
   kept. A PR that is not green is not merged; it is listed for the owner.
   On a PR the repo's ruleset reviews, start the reviewer before the
   re-proof is posted, and run the one round (`session-rules`,
   `references/code-review.md`). On a PR in the two-pass class (a high
   tier, 600 lines or more, a `Review: two` line, or the owner's word;
   a document review only by the last two),
   start both passes at once and merge their findings into one list
   first. Green waits for the round. The builder answers through
   `follow-up.md`, "Follow up".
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
   owner, run the closeout script for that builder:
   `closeout.py <main checkout> <builder name> [--branch <name>]...`, the
   dry run, then the same line with `--apply`. Name each other branch the
   builder opened a PR from with `--branch`. Never remove a worktree or delete a
   branch of a builder any other way.
4. Only when the script printed `removed` for that builder, run
   `claude rm <id>`. A refused worktree keeps its session, so the owner
   can resume it to finish the work.
5. Then run the branch sweep: `closeout.py <main checkout>
   --branches`, the dry run, then the same line with `--apply`. It
   deletes only a local branch no worktree holds whose tip is a merged
   PR's, by the same merged test as step 3, and then the same for the
   branches on origin. A branch it keeps is reported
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
