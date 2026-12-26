"""List every issue and PR a state file names, with its live state on GitHub.

    state_refs.py [--repo owner/name] <file>
    state_refs.py [--repo owner/name] --ref <git ref> <path>

Python 3.8 or later, standard library only. It only reads: it changes no file, no
ticket and no branch. `git` and `gh` are run by argument list, never through a shell.

It finds `#123`, `issues/123`, `pull/123`, `owner/repo issues/123`, `Repo-Name issues/123`,
`owner/repo#123` and full GitHub links (the scheme may be missing). A bare number belongs
to --repo, else to the `origin` remote. What stands in a fenced code block is left out,
and `issuecomment-...` is never read as a ticket.

The repository of a ticket is never guessed in silence. `owner/repo issues/123` names that
repository. A single word before `issues/` or `pull/` is one of three things:
  - a stop word (`PRs`, `See`, `Done`), a bullet or a word ending in punctuation: not a
    repository, the number is this repository's;
  - a word that can be a repository name (an inner `-`, `_` or `.`, or mixed case, such as
    `Repo-Name`, `GitHub`, `v0.9.22`): a guess, which has the same owner as the bare
    numbers. GitHub is asked. If it has that ticket, it is used and the line says
    `guessed`. If not, the number is read as this repository's and the line says `unsure`
    with the word;
  - any other plain word (`dynasty issues/884`): read as this repository's, and the line
    says `unsure` with the word.

It asks GitHub in GraphQL calls through `gh api graphql`, at most 100 numbers a call,
and prints one line per ticket: closed or merged ones named under a Next or Waiting
heading first, then the other closed ones, then the open ones, then numbers GitHub does
not know. It ends with the size of the Current block (`## Current` up to `## Reference`)
and of the Reference part, in lines and bytes with LF line endings, judged against nothing.

Exit 0 whenever it ran, a closed ticket in the file included. Exit 1 when `gh` fails.
Exit 2 when the file or the repository cannot be read.
"""
import argparse
import json
import re
import subprocess
import sys

BATCH = 100
MAX_NUMBER = 2147483647  # GraphQL's Int; a larger number is `not found`, never asked
TITLE_CUT = 60

LINK = re.compile(r"(?:https?://)?github\.com/([\w.-]+)/([\w.-]+)/(?:issues|pull)/(\d+)")
OWNER_REPO_HASH = re.compile(r"(?<![\w./-])([\w.-]+)/([\w.-]+)#(\d+)\b")
OWNER_REPO_PATH = re.compile(r"(?<![\w./-])([\w.-]+)/([\w.-]+)\s+(?:issues|pull)/(\d+)\b")
PATH = re.compile(r"(?<![\w/-])(?:([\w.-]+)\s)?(?:issues|pull)/(\d+)\b")
BARE = re.compile(r"(?<![\w&#])#(\d+)\b")
HEADING = re.compile(r"^#{1,6}\s+(.*)$")
NAMED_SECTION = re.compile(r"\b(next|waiting)\b", re.I)
FENCE = re.compile(r"^\s*(```|~~~)")
REPO_NAME = re.compile(r"^[\w.-]+$")


def run(args, **kw):
    """Run one command by argument list; return (exit code, stdout, stderr)."""
    try:
        r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=120, **kw)
    except (OSError, subprocess.TimeoutExpired) as e:
        return 127, "", str(e)
    return r.returncode, r.stdout, r.stderr


def _blank(line, m):
    return line[:m.start()] + " " * (m.end() - m.start()) + line[m.end():]


STOP_WORDS = frozenset("""a an and also as at before by closed done fixed for from held in
is issue issues merged next now of on open or per pr prs pull repo see then ticket tickets
the to via waiting was with after""".split())


def _repo_word_ok(word):
    """A word can be a repository name only when it starts with a letter or digit, does
    not end in punctuation, and holds an inner `-`, `_` or `.`, or is mixed case."""
    if word.lower() in STOP_WORDS:
        return False
    if not re.fullmatch(r"[A-Za-z0-9][\w.-]*[A-Za-z0-9_]", word):
        return False
    if re.search(r"[-_.]", word):
        return True
    return bool(re.search(r"[A-Z]", word[1:]) and re.search(r"[a-z]", word))


def _unsure_word(word):
    """A plain word that is no stop word: it may be a repository this script cannot name."""
    return bool(word) and word.isalpha() and word.lower() not in STOP_WORDS


def extract_refs(text, owner, repo, notes=None, guesses=None):
    """{(owner, repo, number): [line numbers]} for every ticket the text names. `notes`,
    when given, gets {key: set of words} for a plain word that stood before `issues/n`
    and was not read as a repository. `guesses`, when given, gets {guessed key: this
    repository's key} for a word that looks like a repository: the guessed key is in the
    result, and the caller asks GitHub and falls back to the other key."""
    found = {}
    in_fence = False
    for no, line in enumerate(text.splitlines(), 1):
        if FENCE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue

        def add(o, r, n):
            lst = found.setdefault((o, r, int(n)), [])
            if no not in lst:
                lst.append(no)

        for m in list(LINK.finditer(line)):
            add(m.group(1), m.group(2), m.group(3))
            line = _blank(line, m)
        for m in list(OWNER_REPO_HASH.finditer(line)):
            add(m.group(1), m.group(2), m.group(3))
            line = _blank(line, m)
        for m in list(OWNER_REPO_PATH.finditer(line)):
            add(m.group(1), m.group(2), m.group(3))
            line = _blank(line, m)
        for m in list(PATH.finditer(line)):
            word = m.group(1)
            if word and _repo_word_ok(word):
                add(owner, word, m.group(2))
                if guesses is not None:
                    guesses[(owner, word, int(m.group(2)))] = (owner, repo, int(m.group(2)))
            else:
                add(owner, repo, m.group(2))
                if notes is not None and _unsure_word(word):
                    notes.setdefault((owner, repo, int(m.group(2))), set()).add(word)
            line = _blank(line, m)
        for m in BARE.finditer(line):
            add(owner, repo, m.group(1))
    return found


def line_sections(text):
    """For each line number, whether it falls under a Next or Waiting heading."""
    flags, current, in_fence = {}, False, False
    for no, line in enumerate(text.splitlines(), 1):
        if FENCE.match(line):
            in_fence = not in_fence
        elif not in_fence:
            h = HEADING.match(line)
            if h:
                current = bool(NAMED_SECTION.search(h.group(1)))
        flags[no] = current
    return flags


FRAGMENT = ("fragment F on IssueOrPullRequest { __typename "
            "... on Issue { state closedAt title labels(first: 50) { nodes { name } } } "
            "... on PullRequest { state closedAt mergedAt title "
            "labels(first: 50) { nodes { name } } } }")


def build_query(batch):
    by_repo = {}
    for o, r, n in batch:
        by_repo.setdefault((o, r), []).append(n)
    parts = []
    for i, ((o, r), nums) in enumerate(by_repo.items()):
        inner = " ".join("i%d: issueOrPullRequest(number: %d) { ...F }" % (n, n)
                         for n in nums)
        parts.append('r%d: repository(owner: "%s", name: "%s") { %s }' % (i, o, r, inner))
    return "query { %s } %s" % (" ".join(parts), FRAGMENT), list(by_repo)


def fetch(keys):
    """{(owner, repo, number): node or None}. Raises RuntimeError when gh fails."""
    out = {k: None for k in keys if k[2] > MAX_NUMBER}
    keys = [k for k in keys if k[2] <= MAX_NUMBER]
    for start in range(0, len(keys), BATCH):
        batch = keys[start:start + BATCH]
        query, repos = build_query(batch)
        rc, so, se = run(["gh", "api", "graphql", "-f", "query=" + query])
        try:
            payload = json.loads(so) if so.strip() else None
        except ValueError:
            payload = None
        if payload is None or not isinstance(payload.get("data"), dict):
            raise RuntimeError("gh api graphql failed (exit %s): %s"
                               % (rc, (se or so).strip()[:200]))
        errors = payload.get("errors") or []
        if any(e.get("type") != "NOT_FOUND" for e in errors):
            raise RuntimeError("gh api graphql returned an error: %s"
                               % json.dumps(errors)[:200])
        if rc != 0 and not errors:
            raise RuntimeError("gh api graphql failed (exit %s): %s" % (rc, se.strip()[:200]))
        for i, (o, r) in enumerate(repos):
            block = payload["data"].get("r%d" % i) or {}
            for oo, rr, n in batch:
                if (oo, rr) == (o, r):
                    out[(oo, rr, n)] = block.get("i%d" % n)
    return out


def origin_repo():
    rc, so, _ = run(["git", "remote", "get-url", "origin"])
    if rc != 0:
        return None
    m = re.search(r"github\.com[:/]([\w.-]+)/([\w.-]+?)(?:\.git)?/?\s*$", so.strip())
    return (m.group(1), m.group(2)) if m else None


def describe(key, node, lines, home, words=(), guessed=None):
    o, r, n = key
    name = "#%d" % n if (o, r) == home else "%s/%s#%d" % (o, r, n)
    where = "lines " + ",".join(str(x) for x in lines)
    if guessed:
        where += "  (repo word %s guessed as %s/%s)" % (guessed, o, guessed)
    if words:
        where += "  (repo word %s read as this repo, unsure)" % ",".join(sorted(words))
    if node is None:
        return "%s not found  %s" % (name, where)
    state = node["state"].lower()
    date = ((node.get("mergedAt") if state == "merged" else None)
            or node.get("closedAt") or "")[:10]
    labels = [x["name"] for x in (node.get("labels") or {}).get("nodes", [])]
    parts = [name, ("%s %s" % (state, date)).strip(),
             "PR" if node["__typename"] == "PullRequest" else "issue"]
    if "held" in labels:
        parts.append("held")
    parts.append(where)
    title = "".join(c if c.isprintable() else " " for c in (node.get("title") or ""))
    parts.append(title[:TITLE_CUT])
    return "  ".join(parts)


def _rank(node, named):
    if node is None:
        return 3
    if node["state"] != "OPEN":
        return 0 if named else 1
    return 2


def sizes(text):
    lines = text.splitlines(True)
    cur = next((i for i, ln in enumerate(lines) if re.match(r"##\s+Current\b", ln)), None)

    def measure(chunk):
        body = "".join(ln.rstrip("\r\n") + "\n" for ln in chunk)
        return len(chunk), len(body.encode("utf-8"))

    if cur is None:
        n, b = measure(lines)
        return ["no ## Current line: file read whole, %d lines, %d bytes" % (n, b)]
    ref = next((i for i, ln in enumerate(lines) if i > cur
                and re.match(r"##\s+Reference\b", ln)), None)
    end = ref if ref is not None else len(lines)
    out = ["Current: %d lines, %d bytes" % measure(lines[cur:end])]
    if ref is None:
        out.append("Reference: none")
    else:
        out.append("Reference: %d lines, %d bytes" % measure(lines[ref:]))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description="List the tickets a state file names.")
    ap.add_argument("path")
    ap.add_argument("--ref", help="read the file with `git show <ref>:<path>`")
    ap.add_argument("--repo", help="owner/name for bare numbers (default: origin)")
    a = ap.parse_args(argv)

    if a.ref:
        if a.ref.startswith("-"):
            print("refused: a ref may not start with '-'", file=sys.stderr)
            return 2
        rc, text, err = run(["git", "show", "%s:%s" % (a.ref, a.path)])
        if rc != 0:
            print("cannot read %s:%s: %s" % (a.ref, a.path, err.strip()), file=sys.stderr)
            return 2
    else:
        try:
            with open(a.path, encoding="utf-8", errors="replace", newline="") as f:
                text = f.read()
        except OSError as e:
            print("cannot read %s: %s" % (a.path, e), file=sys.stderr)
            return 2

    if a.repo:
        m = re.fullmatch(r"([\w.-]+)/([\w.-]+)", a.repo)
        home = (m.group(1), m.group(2)) if m else None
    else:
        home = origin_repo()
    if home is None:
        print("cannot tell the repository: give --repo owner/name", file=sys.stderr)
        return 2

    notes, guesses = {}, {}
    found = extract_refs(text, home[0], home[1], notes, guesses)
    named = line_sections(text)
    try:
        nodes = fetch(sorted(found)) if found else {}
        guessed = {}
        for gk, hk in guesses.items():
            if gk not in found:
                continue
            if nodes.get(gk) is not None:
                guessed[gk] = gk[1]
                continue
            lines = found.pop(gk)
            nodes.pop(gk, None)
            merged = found.setdefault(hk, [])
            merged.extend(x for x in lines if x not in merged)
            merged.sort()
            notes.setdefault(hk, set()).add(gk[1])
        missing = [k for k in found if k not in nodes]
        if missing:
            nodes.update(fetch(sorted(missing)))
    except RuntimeError as e:
        print("gh failed: %s" % e, file=sys.stderr)
        return 1
    keys = sorted(found)

    def order(k):
        in_named = any(named.get(x) for x in found[k])
        return (_rank(nodes.get(k), in_named), k[0], k[1], k[2])

    print("bare numbers read in %s/%s" % home)
    for k in sorted(keys, key=order):
        print(describe(k, nodes.get(k), found[k], home, notes.get(k, ()), guessed.get(k)))
    print("%d tickets named" % len(keys))
    for line in sizes(text):
        print(line)
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    sys.exit(main())
