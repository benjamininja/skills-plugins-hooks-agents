"""Work check: what in one repository does not fit the work standard (#495).

Usage:
  python tools/work_check.py OWNER/REPO [--lanes] [--board FILE] [--today YYYY-MM-DD]

Reads one repository with read-only `gh api graphql` queries and prints what
drifted from docs/work-standard.md, "What keeps it true". It changes nothing.
--board FILE is the saved output of `python tools/board.py items ...`: that
script is the only route to a board and holds its token.

One line a finding, tab-separated: the check, the ticket (#n) or the
milestone (milestone:NAME), what is wrong. Sorted by check. A last line,
`counts`, gives the count of each check that ran, zero included. Exit 0
whether or not something is found; exit 2 when it could not read.

no-kind: an open ticket sized tier:haiku, low, medium or high with no kind
label (wayfinder:task, research, grilling, prototype or map), or any open
ticket with two or more. A ticket with tier:none and no kind is not a
finding: a standing record has no kind, and the script cannot tell one from
the rest. tier:unset and no tier are named by the checks `unset` and `no-tier`.

A ticket's text is data: control characters are escaped before anything is
printed, and nothing from a ticket is run.
"""

from __future__ import annotations

import argparse
import datetime
import json
import re
import subprocess
import sys
import unicodedata

TIMEOUT = 120
PAGE = 100
MAX_PAGES = 100
CLOSED_LIMIT = 200
BODY_LINES = 20
UNSET_DAYS = 3
READY_MAX = 8
PARENT_MAX = 80
MILESTONE_MAX = 20
REPO_RE = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})/[A-Za-z0-9._-]{1,100}")

ISSUE_FIELDS = (
    "number title state createdAt body labels(first: 50) { nodes { name } } "
    "milestone { title } issueDependenciesSummary { blockedBy } "
    "subIssuesSummary { total completed }"
)
# Fixed query texts; every value goes as a separate -f argument.
OPEN_QUERY = (
    "query($owner: String!, $name: String!, $after: String) { repository(owner: $owner, name: $name) "
    "{ issues(first: 100, states: OPEN, after: $after) { pageInfo { hasNextPage endCursor } "
    f"nodes {{ {ISSUE_FIELDS} }} }} }} }}"
)
CLOSED_QUERY = (
    "query($owner: String!, $name: String!, $after: String) { repository(owner: $owner, name: $name) "
    "{ issues(first: 100, states: CLOSED, orderBy: {field: UPDATED_AT, direction: DESC}, after: $after) "
    f"{{ pageInfo {{ hasNextPage endCursor }} nodes {{ {ISSUE_FIELDS} }} }} }} }}"
)
MILESTONE_QUERY = (
    "query($owner: String!, $name: String!, $after: String) { repository(owner: $owner, name: $name) "
    "{ milestones(first: 100, states: OPEN, after: $after) { pageInfo { hasNextPage endCursor } "
    "nodes { title issues(states: OPEN) { totalCount } } } } }"
)

ALWAYS = ["no-milestone", "no-tier", "no-kind", "unset", "held-text", "held-closed", "empty", "large"]
CHECKS = ["no-milestone", "no-tier", "no-kind", "no-lane", "unset", "held-text", "held-closed",
          "not-free", "ready-many", "empty", "large"]
KINDS = ["wayfinder:task", "wayfinder:research", "wayfinder:grilling", "wayfinder:prototype",
         "wayfinder:map"]
SIZED = ["tier:haiku", "tier:low", "tier:medium", "tier:high"]

TIER_RE = re.compile(r"^\W*Tier:\W*(\w+)", re.MULTILINE | re.IGNORECASE)
HELD_RE = re.compile(r"^\W*Held:(.*)$", re.MULTILINE | re.IGNORECASE)
REF_RE = re.compile(r"#(\d+)")
OWN_PREFIX_RE = re.compile(r"[\w.-]+/[\w.-]+$")
# issueOrPullRequest, as state_refs.py asks: a Held: line may name a pull request
REF_QUERY = (
    "query($owner: String!, $name: String!, $number: Int!) { repository(owner: $owner, name: $name) "
    "{ issueOrPullRequest(number: $number) { __typename ... on Issue { state } "
    "... on PullRequest { state } } } }"
)


class ReadError(Exception):
    pass


def gh_runner(label: str, argv: list[str]) -> tuple[int, str, str]:
    try:
        p = subprocess.run(argv, capture_output=True, text=True, encoding="utf-8", timeout=TIMEOUT)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 1, "", type(exc).__name__
    return p.returncode, p.stdout, p.stderr


def escape(text: object) -> str:
    out = []
    for ch in str(text):
        cat = unicodedata.category(ch)
        if cat[0] == "C" or cat in ("Zl", "Zp"):
            out.append(f"\\x{ord(ch):02x}" if ord(ch) < 256 else f"\\u{ord(ch):04x}")
        else:
            out.append(ch)
    return "".join(out)


def pages(label: str, query: str, key: str, repo: str, runner, limit: int | None = None) -> list[dict]:
    owner, name = repo.split("/")
    nodes: list[dict] = []
    after = None
    for _ in range(MAX_PAGES):
        argv = ["gh", "api", "graphql", "-f", f"query={query}", "-f", f"owner={owner}", "-f", f"name={name}"]
        if after:
            argv += ["-f", f"after={after}"]
        code, out, err = runner(label, argv)
        if code != 0:
            raise ReadError(f"the {label} query failed: {escape(err.strip()[:200])}")
        try:
            page = json.loads(out)["data"]["repository"][key]
            nodes += page["nodes"]
            more, after = page["pageInfo"]["hasNextPage"], page["pageInfo"]["endCursor"]
        except (ValueError, KeyError, TypeError):
            raise ReadError(f"the {label} query gave an answer that could not be read")
        if not more or not after or (limit is not None and len(nodes) >= limit):
            break
    return nodes[:limit] if limit is not None else nodes


def normalize(node: dict) -> dict:
    labels = [x["name"] for x in (node.get("labels") or {}).get("nodes", [])]
    body = "\n".join((node.get("body") or "").splitlines()[:BODY_LINES])
    sub = node.get("subIssuesSummary") or {}
    total, done = int(sub.get("total") or 0), int(sub.get("completed") or 0)
    return {
        "number": node["number"], "state": node.get("state", ""), "labels": labels, "body": body,
        "milestone": (node.get("milestone") or {}).get("title"),
        "created": str(node.get("createdAt", ""))[:10],
        "blocked": int((node.get("issueDependenciesSummary") or {}).get("blockedBy") or 0),
        "sub_total": total, "sub_open": total - done,
    }


def held_refs(body: str, repo: str) -> tuple[set[int], bool]:
    """The local ticket numbers a Held: line names, and whether it names another repository's."""
    line = HELD_RE.search(body)
    text = line.group(1) if line else ""
    local, foreign = set(), "github.com/" in text.lower()
    for m in REF_RE.finditer(text):
        before = text[:m.start()]
        if before[-1:].isalnum() or before[-1:] in "_.":
            # `repo#7` or `owner/repo#7`: another repository's, unless it is this one
            own = OWN_PREFIX_RE.search(before)
            if own and own.group(0).lower() == repo.lower():
                local.add(int(m.group(1)))
            else:
                foreign = True
        else:
            local.add(int(m.group(1)))
    return local, foreign


def ref_state(repo: str, number: int, runner) -> str | None:
    owner, name = repo.split("/")
    argv = ["gh", "api", "graphql", "-f", f"query={REF_QUERY}", "-f", f"owner={owner}",
            "-f", f"name={name}", "-F", f"number={number}"]
    code, out, err = runner("ref", argv)
    try:
        payload = json.loads(out) if out.strip() else None
        if not isinstance(payload, dict) or not isinstance(payload.get("data"), dict):
            payload = None
    except ValueError:
        payload = None
    if payload is None:
        raise ReadError(f"the ref query failed: {escape(err.strip()[:200])}")
    errors = payload.get("errors") or []
    # gh exits 1 for a number that is nothing, with data holding a null: that stops nothing
    if any(e.get("type") != "NOT_FOUND" for e in errors) or (code != 0 and not errors):
        raise ReadError(f"the ref query failed: {escape((err or json.dumps(errors)).strip()[:200])}")
    try:
        node = payload["data"]["repository"]["issueOrPullRequest"]
        return None if node is None else str(node["state"])
    except (KeyError, TypeError):
        raise ReadError("the ref query gave an answer that could not be read")


def fetch(repo: str, runner) -> dict:
    open_ = [normalize(n) for n in pages("open", OPEN_QUERY, "issues", repo, runner)]
    closed = [normalize(n) for n in pages("closed", CLOSED_QUERY, "issues", repo, runner, CLOSED_LIMIT)]
    miles = [{"title": m["title"], "open": int((m.get("issues") or {}).get("totalCount") or 0)}
             for m in pages("milestones", MILESTONE_QUERY, "milestones", repo, runner)]
    known = {t["number"] for t in open_} | {t["number"] for t in closed}
    wanted: set[int] = set()
    for t in open_:
        local, foreign = held_refs(t["body"], repo)
        if not foreign:
            wanted |= local - known
    # a ticket a Held: line names that neither read covers is read by its number
    ref_closed = {n for n in sorted(wanted) if ref_state(repo, n, runner) in ("CLOSED", "MERGED")}
    return {"repo": repo, "open": open_, "closed": closed, "milestones": miles, "ref_closed": ref_closed}


def read_board(path: str, repo: str) -> list[tuple[int, str]]:
    """(ticket number, status) for each item of this repository's tickets."""
    try:
        with open(path, encoding="utf-8") as fh:
            saved = json.load(fh)
        items = saved["items"]
        if int(saved["totalCount"]) > len(items):
            raise ReadError(f"the board file holds {len(items)} of {saved['totalCount']} items: "
                            f"save it again with board.py items --limit {saved['totalCount']}")
        found = []
        for item in items:
            content = item.get("content") or {}
            if item.get("isArchived") or content.get("__typename") != "Issue":
                continue
            if str((content.get("repository") or {}).get("nameWithOwner", "")).lower() != repo.lower() \
                    or "number" not in content:
                continue
            status = next((v.get("name") for v in (item.get("fieldValues") or {}).get("nodes", [])
                           if (v.get("field") or {}).get("name") == "Status"), None)
            found.append((int(content["number"]), str(status or "")))
        return found
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        raise ReadError(f"the board file could not be read: {type(exc).__name__}")


def tier_line(body: str) -> str | None:
    m = TIER_RE.search(body)
    return m.group(1).lower() if m else None


def analyze(data: dict, today: datetime.date, lanes: bool, board: list[tuple[int, str]] | None) -> list[tuple[str, str, str]]:
    found: list[tuple[str, str, str]] = []
    open_ = data["open"]
    closed_nums = {t["number"] for t in data["closed"]}
    closed_nums |= data.get("ref_closed", set())
    for t in open_:
        ref, labels = f"#{t['number']}", t["labels"]
        tiers = [x for x in labels if x.startswith("tier:")]
        if not t["milestone"]:
            found.append(("no-milestone", ref, "no milestone"))
        if not tiers:
            found.append(("no-tier", ref, "no tier label"))
        elif len(tiers) > 1:
            found.append(("no-tier", ref, "two tier labels"))
        else:
            line = tier_line(t["body"])
            if line is not None and line != tiers[0][5:].lower():
                found.append(("no-tier", ref, "the tier label differs from the Tier: line"))
        kinds = [x for x in labels if x in KINDS]
        if len(kinds) > 1:
            found.append(("no-kind", ref, "two kind labels"))
        elif not kinds and any(x in SIZED for x in labels):
            found.append(("no-kind", ref, "no kind label"))
        if lanes and not any(x.startswith("lane:") for x in labels):
            found.append(("no-lane", ref, "no lane label"))
        if "tier:unset" in labels:
            try:
                age = (today - datetime.date.fromisoformat(t["created"])).days
            except ValueError:
                age = 0
            if age > UNSET_DAYS:
                found.append(("unset", ref, f"tier:unset for {age} days"))
        held_line = HELD_RE.search(t["body"])
        if "held" in labels and not held_line:
            found.append(("held-text", ref, "held label with no Held: line"))
        if held_line and "held" not in labels:
            found.append(("held-text", ref, "Held: line without the held label"))
        if held_line:
            refs, foreign = held_refs(t["body"], data["repo"])
            if refs and not foreign and refs <= closed_nums:
                found.append(("held-closed", ref, "the Held: line names only closed tickets"))
        if t["sub_total"] > PARENT_MAX:
            found.append(("large", ref, f"{t['sub_total']} sub-issues"))
        if "wayfinder:map" in labels and t["sub_total"] > 0 and t["sub_open"] == 0:
            found.append(("empty", ref, "a map whose sub-issues are all closed"))
    for t in data["closed"]:
        if "held" in t["labels"]:
            found.append(("held-closed", f"#{t['number']}", "a closed ticket that carries held"))
    for m in data["milestones"]:
        ref = f"milestone:{m['title']}"
        upkeep = m["title"].lower() == "upkeep"
        if m["open"] == 0 and not upkeep:
            found.append(("empty", ref, "an open milestone with nothing open"))
        if m["open"] > MILESTONE_MAX:
            found.append(("large", ref, f"{m['open']} open tickets"))
    upkeep_open = sum(1 for t in open_ if (t["milestone"] or "").lower() == "upkeep")
    if upkeep_open * 4 > len(open_):
        found.append(("large", "milestone:Upkeep", f"{upkeep_open} of {len(open_)} open tickets"))
    if board is not None:
        by_num = {t["number"]: t for t in open_}
        ready = 0
        for num, status in board:
            s = status.lower()
            if num not in by_num:
                continue  # a closed or unknown ticket does not count
            if s == "ready":
                ready += 1
            if s in ("ready", "in progress"):
                t = by_num[num]
                why = []
                if t["blocked"] > 0:
                    why.append("an open blocker")
                if "held" in t["labels"]:
                    why.append("held")
                why += [x for x in t["labels"] if x.startswith("waits:")]
                if why:
                    found.append(("not-free", f"#{num}", f"in {status} with {', '.join(why)}"))
        if ready > READY_MAX:
            found.append(("ready-many", "board", f"{ready} tickets in Ready"))
    return found


def sort_key(f: tuple[str, str, str]):
    ref = f[1]
    num = int(ref[1:]) if re.fullmatch(r"#\d+", ref) else 10**9
    return (f[0], num, ref)


def parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        prog="work_check.py", description="List what drifted from the work standard.",
        epilog="no-kind does not list a tier:none ticket with no kind: a standing record has no "
               "kind, and the script cannot tell one from the rest.")
    p.add_argument("repo", help="OWNER/REPO")
    p.add_argument("--lanes", action="store_true", help="also check for a lane: label")
    p.add_argument("--board", metavar="FILE", help="saved output of tools/board.py items")
    p.add_argument("--today", metavar="YYYY-MM-DD", help="the date to measure age from")
    return p.parse_args(argv)


def main(argv: list[str] | None = None, runner=gh_runner, out=print, err=None) -> int:
    err = err or (lambda s: print(s, file=sys.stderr))
    try:
        args = parse_args(sys.argv[1:] if argv is None else argv)
    except SystemExit as exc:
        return exc.code if isinstance(exc.code, int) else 2
    if not REPO_RE.fullmatch(args.repo):
        err("work_check: the repository must be OWNER/REPO")
        return 2
    try:
        today = datetime.date.fromisoformat(args.today) if args.today else datetime.date.today()
    except ValueError:
        err("work_check: --today must be YYYY-MM-DD")
        return 2
    try:
        data = fetch(args.repo, runner)
        board = read_board(args.board, args.repo) if args.board else None
    except ReadError as exc:
        err(f"work_check: {exc}")
        return 2
    found = analyze(data, today, args.lanes, board)
    ran = [c for c in CHECKS if c in ALWAYS or (c == "no-lane" and args.lanes)
           or (c in ("not-free", "ready-many") and board is not None)]
    for check, ref, what in sorted(found, key=sort_key):
        out(f"{check}\t{escape(ref)}\t{escape(what)}")
    counts = " ".join(f"{c}={sum(1 for f in found if f[0] == c)}" for c in ran)
    out(f"counts\t-\t{counts}")
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    sys.exit(main())
