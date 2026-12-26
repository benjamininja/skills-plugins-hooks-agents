"""Save a role session's state file in one call: size check, commit, push, read-back, start line.

    save_state.py <state branch> <state file> [--check] [-m <message>]
                  [--start-line-from <file> [--pick N] --start-line-to <path>]

Python 3.8 or later, standard library only, git by argument lists, no shell. Run it
from any folder of the repository. The session edits its state file itself; this
script never writes, trims or rewords it. <state file> is its path in the repository.

In this order, stopping at the first step that fails:

1. Finds the worktree that has <state branch> checked out. None, or a branch whose
   name does not begin with `state/`: refused.
2. Refuses if anything but the one state file is changed or staged there, and
   names what it found (untracked files do not count: only the state file is added).
   Also refused: the state file unmerged, or holding conflict marker lines.
3. Counts the block from `## Current` to `## Reference` (to the end of the file when
   there is no Reference line), in lines and bytes, as git would commit it (the
   clean filters of `core.autocrlf` and `.gitattributes` applied). Over 300 lines or
   18,000 bytes it stops before anything is committed and says by how much.
   --check ends here and prints the numbers, so the session can write them into the
   file before the real call.
4. Fetches the branch from origin. A remote head that is not an ancestor of the
   local one is a stop, never a merge. Then commits the file (a hook that refuses the
   commit is a stop; there is no --no-verify) and pushes
   `refs/heads/<branch>:refs/heads/<branch>`. A push is skipped when the remote
   already holds the local head, so a second run after a failure finishes the work.
   It never forces, never touches a branch outside `state/`, never changes `main`.
5. Reads the branch's head back from origin and compares it with the local commit.
6. Stores the start line when given --start-line-from and --start-line-to: the
   block quote under the first mention of "start line" in that file, up to the next
   heading. More than one quote, or none, stores nothing and says so, unless
   --pick N names the quote (1-based). The quote must be a start line as the mod
   reads one (begins `Act as the`, holds `state branch`) and name the branch being
   saved, else nothing is stored and the old file stays. It is always written whole
   (a temporary file, then a replace), even when its
   text is unchanged, so its file time moves (the owner-queue mod calls a start
   line fresh only when its file time is at or after the session's last turn
   start). The target is an existing folder named `start-lines`, a `.md` file.
7. Prints a short report: the commit, the remote head, the block's lines and bytes,
   whether the start line was stored.

Exit codes: 0 done; 1 a stop (over budget, remote head not an ancestor, commit or
push refused, read-back differs, start line asked for and not stored): the output
says what is saved and what is not; 2 refused (arguments, no worktree, other
changes), nothing done.
"""
import argparse
import os
import re
import subprocess
import sys

MAX_LINES = 300
MAX_BYTES = 18000
BRANCH_OK = re.compile(r"^state/[A-Za-z0-9._/-]+$")
START_WORDS = "start line"


class Done(Exception):
    """Ends the run with an exit code; the lines were printed already."""

    def __init__(self, code):
        Exception.__init__(self, code)
        self.code = code


# ---- plumbing -----------------------------------------------------------------

def run(args, cwd):
    """Run a command; never raise. Returns (code, stdout bytes, stderr bytes)."""
    try:
        r = subprocess.run(args, cwd=cwd, capture_output=True, stdin=subprocess.DEVNULL,
                           timeout=300)
        return r.returncode, r.stdout, r.stderr
    except (OSError, subprocess.SubprocessError) as e:
        return 127, b"", str(e).encode("utf-8", "replace")


def text(b):
    return b.decode("utf-8", errors="replace")


def git(cwd, *args):
    code, out, err = run(["git", *args], cwd)
    return code, text(out).strip(), text(err).strip()


def say(*lines):
    for line in lines:
        print(line)


def warn(*lines):
    for line in lines:
        print(line, file=sys.stderr)


def refuse(*lines):
    warn(*("refused: " + lines[0],) + tuple(lines[1:]))
    raise Done(2)


def stop(*lines):
    warn(*lines)
    raise Done(1)


def plural(n, word):
    return "%d %s%s" % (n, word, "" if n == 1 else "s")


# ---- the steps ----------------------------------------------------------------

def clean_path(raw):
    p = raw.replace("\\", "/")
    bad = (not p or p.startswith("/") or re.match(r"^[A-Za-z]:", p) is not None
           or any(seg in ("..", "") for seg in p.split("/")[:-1])
           or p.split("/")[-1] in ("", ".", ".."))
    if bad:
        refuse("the state file's path must be a path inside the repository: " + raw)
    return "/".join(seg for seg in p.split("/") if seg != ".")


def same_path(a, b):
    """Two repository paths are the same file; letter case counts only on Windows."""
    return os.path.normcase(a) == os.path.normcase(b)


def find_worktree(branch):
    code, out, err = git(None, "worktree", "list", "--porcelain")
    if code != 0:
        refuse("this folder is not in a git repository that lists its worktrees", err)
    path = None
    for line in out.splitlines():
        if line.startswith("worktree "):
            path = line[len("worktree "):]
        elif line == "branch refs/heads/" + branch and path:
            return path
    refuse("no worktree has " + branch + " checked out")


UNMERGED = ("DD", "AU", "UD", "UA", "DU", "AA", "UU")


def worktree_changes(worktree, rel):
    """(paths other than the state file that are changed or staged, whether the
    state file itself is unmerged)."""
    code, out, err = run(["git", "status", "--porcelain", "-z", "--untracked-files=no"],
                         worktree)
    if code != 0:
        refuse("git status failed in the state worktree", text(err).strip())
    entries = text(out).split("\0")
    found, unmerged, i = [], False, 0
    while i < len(entries):
        e = entries[i]
        i += 1
        if len(e) < 4:
            continue
        paths = [e[3:]]
        if e[0] in "RC" or e[1] in "RC":
            paths.append(entries[i])
            i += 1
        for p in paths:
            if not same_path(p, rel):
                found.append(p)
            elif e[:2] in UNMERGED:
                unmerged = True
    return found, unmerged


def has_conflict_markers(data):
    """A conflict's marker lines are in the text (a merge resolved by `git add` alone)."""
    lines = data.splitlines()
    return (any(x.startswith(b"<<<<<<< ") for x in lines)
            and any(x.startswith(b">>>>>>> ") for x in lines))


def committed_bytes(worktree, rel):
    """The state file as git would commit it, or None when git cannot say."""
    code, sha, err = git(worktree, "hash-object", "-w", "--path=" + rel,
                         os.path.join(worktree, rel))
    if code != 0:
        return None
    code, out, err = run(["git", "cat-file", "blob", sha], worktree)
    return out if code == 0 else None


def count_block(data):
    """(lines, bytes) of the Current block, or None when there is no `## Current`."""
    lines = data.splitlines(True)
    start = end = None
    for i, line in enumerate(lines):
        t = line.rstrip(b"\r\n").rstrip()
        if start is None and t == b"## Current":
            start = i
        elif start is not None and t == b"## Reference":
            end = i
            break
    if start is None:
        return None
    block = lines[start:end]
    return len(block), sum(len(x) for x in block)


class ReadFailed(Exception):
    """The remote branch could not be read."""


def remote_head(cwd, branch):
    code, out, err = git(cwd, "ls-remote", "origin", "refs/heads/" + branch)
    if code != 0:
        raise ReadFailed(err)
    for line in out.splitlines():
        sha, _, ref = line.partition("\t")
        if ref == "refs/heads/" + branch:
            return sha
    return None


def read_back(cwd, branch):
    return remote_head(cwd, branch)


def check_remote_ancestor(worktree, branch):
    """Fetch, and stop unless the remote head (if any) is an ancestor of HEAD."""
    try:
        remote = remote_head(worktree, branch)
    except ReadFailed as e:
        stop("not saved: could not read the remote branch: " + str(e),
             "nothing was committed or pushed.")
    if remote is None:
        return None
    code, out, err = git(worktree, "fetch", "origin", "refs/heads/" + branch)
    if code != 0:
        stop("not saved: fetch failed: " + err, "nothing was committed or pushed.")
    code, out, err = git(worktree, "merge-base", "--is-ancestor", remote, "HEAD")
    if code == 1:
        stop("stop: the remote head " + remote + " is not an ancestor of the local branch.",
             "not saved: nothing was committed or pushed. Bring the branch in line by hand.")
    if code != 0:
        stop("not saved: could not compare the remote head with the local one: " + err,
             "nothing was committed or pushed.")
    return remote


def commit_and_push(worktree, branch, rel, message, remote):
    code, out, err = git(worktree, "add", "--", rel)
    if code != 0:
        stop("not saved: git add failed: " + err)
    code, out, err = git(worktree, "diff", "--cached", "--quiet")
    committed = False
    if code == 1:
        code, out, err = git(worktree, "commit", "-m", message)
        if code != 0:
            stop("not saved: the commit failed: " + (err or out),
                 "the state file is staged and uncommitted.")
        committed = True
    elif code != 0:
        stop("not saved: could not tell whether the file changed: " + err)
    code, head, err = git(worktree, "rev-parse", "HEAD")
    if code != 0:
        stop("not saved: could not read the local head: " + err)
    if remote != head:
        refspec = "refs/heads/%s:refs/heads/%s" % (branch, branch)
        code, out, err = git(worktree, "push", "origin", refspec)
        if code != 0:
            problem = err or out
            try:
                seen = read_back(worktree, branch)
            except ReadFailed as e:
                stop("stop: the push ended with an error: " + problem,
                     "committed locally as %s; the remote could not be read to see whether "
                     "it holds it (%s). Run the same call again." % (head, e))
            if seen != head:
                stop("stop: the push was refused: " + problem,
                     "committed locally as %s; not saved: the remote does not hold it. "
                     "Run the same call again once the cause is gone." % head)
            warn("note: the push ended with an error but the remote holds the commit: "
                 + problem)
    return head, committed


def extract_start_line(path, pick):
    """(text, None) or (None, reason)."""
    try:
        with open(path, encoding="utf-8-sig") as f:
            lines = f.read().splitlines()
    except (OSError, UnicodeError) as e:
        return None, "could not read " + path + ": " + str(e)
    mark = next((i for i, x in enumerate(lines) if START_WORDS in x.lower()), None)
    if mark is None:
        return None, 'no "start line" in ' + path
    groups, cur = [], None
    for x in lines[mark + 1:]:
        if x.startswith("#"):
            break
        if x.startswith(">"):
            if cur is None:
                cur = []
                groups.append(cur)
            cur.append(x[1:].strip())
        else:
            cur = None
    if not groups:
        return None, "no block quote after the words start line, before the next heading"
    if pick is None:
        if len(groups) > 1:
            return None, ("%d block quotes follow the words start line; name one with "
                          "--pick N" % len(groups))
        group = groups[0]
    elif 1 <= pick <= len(groups):
        group = groups[pick - 1]
    else:
        return None, "--pick %d, but %d block quote(s) follow the words" % (pick, len(groups))
    paras, line_run = [], []
    for x in group + [""]:
        if x:
            line_run.append(x)
        elif line_run:
            paras.append(" ".join(line_run))
            line_run = []
    return "\n\n".join(paras), None


def start_line_problem(body, branch):
    """Why the text is not this session's start line, or None. The owner-queue mod's
    own test (`startLineOf`, plugins/owner-queue/hooks/sessions.ts): the text begins
    `Act as the` and holds `state branch`; and here the branch it names is the one
    being saved, so another lane's line is never stored."""
    if not re.match(r"^act as the\s", body.lstrip(), re.I) or \
            not re.search(r"state branch", body, re.I):
        return 'the quote does not begin "Act as the" and hold "state branch"'
    named = re.search(r"state branch\s*:?\s*(`?)([^\s`]+)\1", body, re.I)
    found = re.sub(r"[.,;:]+$", "", named.group(2)) if named else None
    if found != branch:
        return "the quote names the state branch %s, not %s" % (found, branch)
    return None


def store_start_line(src, pick, dest, branch):
    """(True, note) when stored, else (False, reason)."""
    body, why = extract_start_line(src, pick)
    if body is None:
        return False, why
    why = start_line_problem(body, branch)
    if why:
        return False, why
    tmp = dest + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8", newline="\n") as f:
            f.write(body + "\n")
        os.replace(tmp, dest)
    except OSError as e:
        try:
            os.remove(tmp)
        except OSError:
            pass
        return False, "could not write " + dest + ": " + str(e)
    return True, "%d bytes at %s" % (len(body.encode("utf-8")) + 1, dest)


# ---- main ---------------------------------------------------------------------

def main(argv=None):
    ap = argparse.ArgumentParser(description="Save a role session's state file in one call.")
    ap.add_argument("branch", help="the state branch, state/<role>")
    ap.add_argument("file", help="the state file's path in the repository")
    ap.add_argument("--check", action="store_true",
                    help="steps 1 to 3 only: print the block's lines and bytes")
    ap.add_argument("-m", "--message", default=None)
    ap.add_argument("--start-line-from", default=None)
    ap.add_argument("--pick", type=int, default=None)
    ap.add_argument("--start-line-to", default=None)
    args = ap.parse_args(argv)
    try:
        return save(args)
    except Done as d:
        return d.code


def save(args):
    branch = args.branch
    if not BRANCH_OK.match(branch) or ".." in branch:
        refuse("the branch must be a state/ branch (state/<role>): " + branch)
    rel = clean_path(args.file)
    if (args.start_line_from is None) != (args.start_line_to is None):
        refuse("--start-line-from and --start-line-to go together")
    if args.pick is not None and args.start_line_from is None:
        refuse("--pick goes with --start-line-from")
    dest = args.start_line_to
    if dest is not None:
        folder = os.path.dirname(os.path.abspath(dest))
        if (not dest.lower().endswith(".md") or os.path.basename(folder) != "start-lines"
                or not os.path.isdir(folder)):
            refuse("the start line goes to a .md file in an existing folder named "
                   "start-lines: " + dest)

    worktree = find_worktree(branch)
    if not os.path.isfile(os.path.join(worktree, rel)):
        refuse("the state file is not in the state worktree: " + rel)
    others, unmerged = worktree_changes(worktree, rel)
    if others:
        refuse("other files are changed or staged in the state worktree: "
               + ", ".join(others))
    if unmerged:
        refuse("the state file is unmerged (a merge conflict): " + rel,
               "Resolve it, then call again.")

    data = committed_bytes(worktree, rel)
    if data is None:
        refuse("git could not read the state file: " + rel)
    if has_conflict_markers(data):
        refuse("the state file holds conflict marker lines (<<<<<<< and >>>>>>>): " + rel,
               "Resolve it, then call again.")
    counts = count_block(data)
    if counts is None:
        refuse("the state file has no `## Current` line: " + rel)
    n_lines, n_bytes = counts
    shown = "block: %s, %d bytes (budget %d lines, %d bytes)" % (
        plural(n_lines, "line"), n_bytes, MAX_LINES, MAX_BYTES)
    over = []
    if n_lines > MAX_LINES:
        over.append("%s over %d" % (plural(n_lines - MAX_LINES, "line"), MAX_LINES))
    if n_bytes > MAX_BYTES:
        over.append("%s over %d" % (plural(n_bytes - MAX_BYTES, "byte"), MAX_BYTES))
    if over:
        warn(shown, "stop: the Current block is over budget: " + ", ".join(over) + ".")
        if args.check:
            raise Done(1)
        stop("not saved: nothing was committed or pushed. Trim the block and call again.")
    if args.check:
        say(shown)
        return 0

    remote = check_remote_ancestor(worktree, branch)
    message = args.message or "docs(state): %s save" % branch
    head, committed = commit_and_push(worktree, branch, rel, message, remote)

    try:
        seen = read_back(worktree, branch)
    except ReadFailed as e:
        stop("stop: the push went through but the remote head could not be read back: "
             + str(e),
             "committed locally as %s and pushed; not confirmed: that the remote holds it. "
             "Run the same call again." % head)
    if seen != head:
        stop("stop: the remote head differs after the push: remote %s, local %s."
             % (seen, head),
             "committed locally as %s; not saved: the remote does not show that commit." % head)

    say("saved: " + (("committed %s" % head) if committed else
                     "nothing to commit, head %s" % head) + " on " + branch,
        "remote head: %s (read back, matches)" % seen, shown)

    if dest is None:
        say("start line: not asked")
        return 0
    ok, note = store_start_line(args.start_line_from, args.pick, dest, branch)
    if not ok:
        stop("start line: not stored (%s)" % note,
             "saved: the state file, committed and pushed. Not saved: the start line.")
    say("start line: stored (%s)" % note)
    return 0


if __name__ == "__main__":
    sys.exit(main())
