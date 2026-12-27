"""tools/work_check.py: the weekly drift check of the work standard (#495).

No test reaches GitHub: every `gh` call goes to a fake runner that answers by
the query's label.
"""
import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("work_check", ROOT / "tools" / "work_check.py")
wc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(wc)

TODAY = "2026-12-26"
REPO = "someone/some-repo"
FRESH = "2026-12-25T10:00:00Z"
OLD = "2026-12-01T10:00:00Z"


def ticket(n, labels=("tier:low",), milestone="M1", state="OPEN", created=FRESH, body=None,
           blocked=0, sub_total=0, sub_done=0):
    if body is None:
        body = "Tier: low\n\ntext"
    return {
        "number": n, "title": f"t{n}", "state": state, "createdAt": created, "body": body,
        "labels": {"nodes": [{"name": x} for x in labels]},
        "milestone": {"title": milestone} if milestone else None,
        "issueDependenciesSummary": {"blockedBy": blocked},
        "subIssuesSummary": {"total": sub_total, "completed": sub_done},
    }


def ms(title, open_count):
    return {"title": title, "issues": {"totalCount": open_count}}


class Fake:
    """Answers each labelled query from fixtures, one page of `page` nodes at a time."""

    def __init__(self, open_=(), closed=(), milestones=(), page=100, fail=None, refs=None):
        self.open, self.closed, self.milestones = list(open_), list(closed), list(milestones)
        self.page, self.fail, self.calls, self.refs = page, fail, [], refs or {}

    def __call__(self, label, argv):
        self.calls.append((label, argv))
        if label == self.fail:
            return 1, "", "boom"
        if label == "ref":
            number = int(next(a[7:] for a in argv if a.startswith("number=")))
            state = self.refs.get(number)
            if state:
                return 0, json.dumps({"data": {"repository": {"issueOrPullRequest": {"state": state}}}}), ""
            # as the real gh answers a number that is nothing: exit 1, a null, the error on stderr
            body = {"data": {"repository": {"issueOrPullRequest": None}},
                    "errors": [{"type": "NOT_FOUND", "path": ["repository", "issueOrPullRequest"],
                                "message": f"Could not resolve to an issue or pull request with the number of {number}."}]}
            return 1, json.dumps(body), f"gh: Could not resolve to an issue or pull request with the number of {number}."
        pool = {"open": self.open, "closed": self.closed, "milestones": self.milestones}[label]
        after = next((a[6:] for a in argv if a.startswith("after=")), None)
        start = int(after) if after else 0
        nodes = pool[start:start + self.page]
        end = start + self.page
        more = end < len(pool)
        key = "milestones" if label == "milestones" else "issues"
        body = {"data": {"repository": {key: {
            "pageInfo": {"hasNextPage": more, "endCursor": str(end)}, "nodes": nodes}}}}
        return 0, json.dumps(body), ""


def run(open_=(), milestones=(), closed=(), argv=(), board=None, tmp=None, errs=None, **kw):
    fake = Fake(open_, closed, milestones, **kw)
    args = [REPO, "--today", TODAY, *argv]
    if board is not None:
        path = tmp / "board.json"
        path.write_text(json.dumps(board), encoding="utf-8")
        args += ["--board", str(path)]
    out = []
    code = wc.main(args, runner=fake, out=out.append, err=(errs.append if errs is not None else None))
    return code, out, fake


def finds(out, check):
    return [line for line in out if line.split("\t")[0] == check]


def board_item(n, status, repo=REPO):
    return {"content": {"__typename": "Issue", "number": n, "repository": {"nameWithOwner": repo}},
            "fieldValues": {"nodes": [{"__typename": "ProjectV2ItemFieldSingleSelectValue",
                                       "name": status, "field": {"name": "Status"}}]}}


def board(*items):
    return {"totalCount": len(items), "items": list(items)}


# ---- the checks, each with a hit and a near miss ----

def test_no_milestone():
    _, out, _ = run([ticket(1, milestone=None), ticket(2)], [ms("M1", 1)])
    assert [l.split("\t")[1] for l in finds(out, "no-milestone")] == ["#1"]


def test_no_tier_missing_two_and_differing():
    t = [ticket(1, labels=()), ticket(2, labels=("tier:low", "tier:high")),
         ticket(3, labels=("tier:high",), body="Tier: low\n"), ticket(4, labels=("tier:none",),
                                                                      body="Tier: none (owner-led)\n"),
         ticket(5)]
    _, out, _ = run(t, [ms("M1", 5)])
    assert [l.split("\t")[1] for l in finds(out, "no-tier")] == ["#1", "#2", "#3"]


def test_no_kind_sized_ticket_without_kind():
    t = [ticket(n, labels=(f"tier:{s}",), body=f"Tier: {s}\n")
         for n, s in enumerate(("haiku", "low", "medium", "high"), start=1)]
    t.append(ticket(5, labels=("tier:low", "wayfinder:map")))
    _, out, _ = run(t, [ms("M1", 5)])
    assert [l.split("\t")[1] for l in finds(out, "no-kind")] == ["#1", "#2", "#3", "#4"]
    assert finds(out, "no-kind")[0].split("\t")[2] == "no kind label"


def test_no_kind_two_kinds():
    t = [ticket(1, labels=("tier:low", "wayfinder:task", "wayfinder:research")),
         ticket(2, labels=("tier:none", "wayfinder:map", "wayfinder:prototype")),
         ticket(3, labels=("tier:low", "wayfinder:grilling"))]
    _, out, _ = run(t, [ms("M1", 3)])
    got = finds(out, "no-kind")
    assert [l.split("\t")[1] for l in got] == ["#1", "#2"]
    assert got[0].split("\t")[2] == "two kind labels"


def test_no_kind_tier_none_is_not_a_finding():
    t = [ticket(1, labels=("tier:none",), body="Tier: none\n")]
    _, out, _ = run(t, [ms("M1", 1)])
    assert finds(out, "no-kind") == []


def test_no_kind_unset_or_no_tier_is_not_a_finding():
    t = [ticket(1, labels=("tier:unset",), body="Tier: unset\n"), ticket(2, labels=())]
    _, out, _ = run(t, [ms("M1", 2)])
    assert finds(out, "no-kind") == []
    assert "no-kind=0" in out[-1]


def test_no_lane_only_with_flag():
    t = [ticket(1), ticket(2, labels=("tier:low", "lane:docs"))]
    _, out, _ = run(t, [ms("M1", 2)])
    assert finds(out, "no-lane") == []
    assert not any(l.startswith("no-lane") for l in out)
    _, out, _ = run(t, [ms("M1", 2)], argv=["--lanes"])
    assert [l.split("\t")[1] for l in finds(out, "no-lane")] == ["#1"]


def test_unset_older_than_three_days():
    t = [ticket(1, labels=("tier:unset",), created=OLD, body="Tier: unset\n"),
         ticket(2, labels=("tier:unset",), created="2026-12-23T12:00:00Z", body="Tier: unset\n"),
         ticket(3, labels=("tier:unset",), created="2026-12-22T12:00:00Z", body="Tier: unset\n")]
    _, out, _ = run(t, [ms("M1", 3)])
    assert [l.split("\t")[1] for l in finds(out, "unset")] == ["#1", "#3"]


def test_held_text():
    t = [ticket(1, labels=("tier:low", "held")),
         ticket(2, body="Tier: low\nHeld: behind PR #3\n"),
         ticket(3, labels=("tier:low", "held"), body="Tier: low\nHeld: by order\n"),
         ticket(4)]
    _, out, _ = run(t, [ms("M1", 4)])
    assert [l.split("\t")[1] for l in finds(out, "held-text")] == ["#1", "#2"]


def test_held_closed():
    closed = [ticket(10, labels=("held",), state="CLOSED"), ticket(11, state="CLOSED"),
              ticket(12, state="CLOSED")]
    t = [ticket(1, labels=("tier:low", "held"), body="Tier: low\nHeld: behind #11 and #12\n"),
         ticket(2, labels=("tier:low", "held"), body="Tier: low\nHeld: behind #11 and #3\n"),
         ticket(3)]
    _, out, _ = run(t, [ms("M1", 3)], closed=closed)
    assert [l.split("\t")[1] for l in finds(out, "held-closed")] == ["#1", "#10"]


def test_not_free_needs_board(tmp_path):
    t = [ticket(1, blocked=1), ticket(2, labels=("tier:low", "held"), body="Tier: low\nHeld: x\n"),
         ticket(3, labels=("tier:low", "waits:planner")), ticket(4), ticket(5, blocked=1)]
    b = board(board_item(1, "Ready"), board_item(2, "In progress"), board_item(3, "Ready"),
              board_item(4, "Ready"), board_item(5, "Backlog"), board_item(6, "Ready", repo="o/other"))
    _, out, _ = run(t, [ms("M1", 5)])
    assert not any(l.startswith("not-free") for l in out)
    _, out, _ = run(t, [ms("M1", 5)], board=b, tmp=tmp_path)
    assert [l.split("\t")[1] for l in finds(out, "not-free")] == ["#1", "#2", "#3"]


def test_ready_many(tmp_path):
    t = [ticket(n) for n in range(1, 10)]
    nine = board(*[board_item(n, "Ready") for n in range(1, 10)])
    eight = board(*[board_item(n, "Ready") for n in range(1, 9)])
    _, out, _ = run(t, [ms("M1", 9)], board=nine, tmp=tmp_path)
    assert len(finds(out, "ready-many")) == 1
    _, out, _ = run(t, [ms("M1", 9)], board=eight, tmp=tmp_path)
    assert finds(out, "ready-many") == []
    assert "ready-many=0" in out[-1]


def test_empty_milestone_and_map():
    t = [ticket(1, labels=("tier:low", "wayfinder:map"), sub_total=3, sub_done=3),
         ticket(2, labels=("tier:low", "wayfinder:map"), sub_total=3, sub_done=2),
         ticket(3, labels=("tier:low", "wayfinder:map"), sub_total=0)]
    _, out, _ = run(t, [ms("Done-ish", 0), ms("Upkeep", 0), ms("M1", 3)])
    assert [l.split("\t")[1] for l in finds(out, "empty")] == ["#1", "milestone:Done-ish"]


def test_large():
    t = [ticket(1, sub_total=81), ticket(2, sub_total=80)]
    _, out, _ = run(t, [ms("Big", 21), ms("Mid", 20), ms("M1", 2)])
    assert sorted(l.split("\t")[1] for l in finds(out, "large")) == ["#1", "milestone:Big"]


def test_large_upkeep_quarter():
    t = [ticket(n, milestone="Upkeep" if n <= 3 else "M1") for n in range(1, 13)]
    _, out, _ = run(t, [ms("Upkeep", 3), ms("M1", 9)])
    assert finds(out, "large") == []  # exactly a quarter
    t = [ticket(n, milestone="Upkeep" if n <= 4 else "M1") for n in range(1, 13)]
    _, out, _ = run(t, [ms("Upkeep", 4), ms("M1", 8)])
    assert [l.split("\t")[1] for l in finds(out, "large")] == ["milestone:Upkeep"]


# ---- output, reading and failure ----

def test_clean_repo_exit_zero_and_counts_with_zeros():
    code, out, _ = run([ticket(1, labels=("tier:low", "wayfinder:task"))], [ms("M1", 1)])
    assert code == 0
    assert len(out) == 1
    last = out[-1]
    assert last.startswith("counts\t")
    assert "no-milestone=0" in last and "large=0" in last and "no-kind=0" in last
    assert "no-lane" not in last and "not-free" not in last


def test_sorted_by_check_and_exit_zero_with_findings():
    code, out, _ = run([ticket(2, milestone=None, labels=()), ticket(1, milestone=None)], [ms("M1", 0)])
    assert code == 0
    checks = [l.split("\t")[0] for l in out[:-1]]
    assert checks == sorted(checks)
    assert all(len(l.split("\t")) == 3 for l in out[:-1])


def test_control_characters_escaped():
    _, out, _ = run([ticket(1)], [ms("Bad\tname\x1b[31m\nx", 0)])
    line = finds(out, "empty")[0]
    assert len(line.split("\t")) == 3
    assert "\x1b" not in line and "\n" not in line
    assert "\\x1b" in line


def test_gh_failure_names_the_query():
    for label in ("open", "closed", "milestones"):
        errs = []
        out = []
        code = wc.main([REPO, "--today", TODAY], runner=Fake(fail=label), out=out.append, err=errs.append)
        assert code == 2
        assert label in " ".join(errs)
        assert out == []


def test_unreadable_answer_is_exit_two():
    errs = []
    code = wc.main([REPO], runner=lambda label, argv: (0, "not json", ""), out=lambda s: None, err=errs.append)
    assert code == 2 and "open" in errs[0]


def test_bad_board_file_is_exit_two(tmp_path):
    p = tmp_path / "b.json"
    p.write_text("nope", encoding="utf-8")
    errs = []
    code = wc.main([REPO, "--board", str(p)], runner=Fake(), out=lambda s: None, err=errs.append)
    assert code == 2


def test_bad_repo_argument():
    errs = []
    code = wc.main(["no-slash"], runner=Fake(), out=lambda s: None, err=errs.append)
    assert code == 2


def test_more_than_100_open_read_whole():
    t = [ticket(n, milestone=None) for n in range(1, 251)]
    _, out, fake = run(t, [ms("M1", 250)])
    assert len(finds(out, "no-milestone")) == 250
    assert sum(1 for label, _ in fake.calls if label == "open") == 3


def test_closed_read_is_capped_at_200():
    closed = [ticket(n, labels=("held",), state="CLOSED") for n in range(1, 301)]
    _, out, fake = run([], [], closed=closed)
    assert len(finds(out, "held-closed")) == 200
    assert sum(1 for label, _ in fake.calls if label == "closed") == 2


# ---- the review's answer round (F1 to F4, F6, F10) ----

def test_f1_board_cut_off_is_exit_two(tmp_path):
    b = board(*[board_item(n, "Backlog") for n in range(1, 101)])
    b["totalCount"] = 150
    errs = []
    code, out, _ = run([ticket(1)], [ms("M1", 1)], board=b, tmp=tmp_path, errs=errs)
    assert code == 2
    assert "--limit" in errs[0]
    assert out == []


def test_f2_repository_letter_case(tmp_path):
    t = [ticket(1, blocked=1)]
    b = board(board_item(1, "Ready", repo="Someone/Some-Repo"))
    _, out, _ = run(t, [ms("M1", 1)], board=b, tmp=tmp_path)
    assert [l.split("\t")[1] for l in finds(out, "not-free")] == ["#1"]


def test_f3_held_ticket_not_among_closed_is_read_by_number():
    t = [ticket(1, labels=("tier:low", "held"), body="Tier: low\nHeld: behind #50\n"),
         ticket(2, labels=("tier:low", "held"), body="Tier: low\nHeld: behind #51\n"),
         ticket(3, labels=("tier:low", "held"), body="Tier: low\nHeld: behind #11 and #50\n")]
    closed = [ticket(11, state="CLOSED")]
    _, out, fake = run(t, [ms("M1", 3)], closed=closed, refs={50: "CLOSED", 51: "OPEN"})
    assert [l.split("\t")[1] for l in finds(out, "held-closed")] == ["#1", "#3"]
    asked = sorted(next(a for a in argv if a.startswith("number=")) for label, argv in fake.calls
                   if label == "ref")
    assert asked == ["number=50", "number=51"]


def test_f3_pull_request_and_missing_number_stop_nothing():
    t = [ticket(1, labels=("tier:low", "held"), body="Tier: low\nHeld: behind PR #303, by the planner's order\n"),
         ticket(2, labels=("tier:low", "held"), body="Tier: low\nHeld: behind PR #304\n"),
         ticket(3, labels=("tier:low", "held"), body="Tier: low\nHeld: behind #999\n")]
    code, out, _ = run(t, [ms("M1", 3)], refs={303: "MERGED", 304: "OPEN"})
    assert code == 0
    assert [l.split("\t")[1] for l in finds(out, "held-closed")] == ["#1"]
    assert out[-1].startswith("counts\t")


def test_f4_every_number_of_a_joined_line_is_read():
    closed = [ticket(11, state="CLOSED")]
    for joined in ("#11/#12", "#11-#12", "#11, #12"):
        t = [ticket(1, labels=("tier:low", "held"), body=f"Tier: low\nHeld: behind {joined}\n"),
             ticket(12)]
        _, out, _ = run(t, [ms("M1", 2)], closed=closed)
        assert finds(out, "held-closed") == [], joined
    for foreign in ("repo#11", "https://github.com/someone/other-repo/issues/11"):
        t = [ticket(1, labels=("tier:low", "held"), body=f"Tier: low\nHeld: behind {foreign}\n")]
        _, out, _ = run(t, [ms("M1", 1)], closed=closed)
        assert finds(out, "held-closed") == [], foreign


def test_f3_failed_ref_read_is_exit_two():
    t = [ticket(1, labels=("tier:low", "held"), body="Tier: low\nHeld: behind #50\n")]
    errs = []
    code, _, _ = run(t, [ms("M1", 1)], errs=errs, fail="ref")
    assert code == 2 and "ref" in errs[0]


def test_f4_reference_to_another_repository_is_no_local_ticket():
    t = [ticket(1, labels=("tier:low", "held"), body="Tier: low\nHeld: behind someone/other-repo#11\n"),
         ticket(2, labels=("tier:low", "held"), body="Tier: low\nHeld: behind #11 and someone/other-repo#12\n"),
         ticket(3, labels=("tier:low", "held"), body="Tier: low\nHeld: behind #11\n")]
    closed = [ticket(11, state="CLOSED"), ticket(12, state="CLOSED")]
    _, out, fake = run(t, [ms("M1", 3)], closed=closed)
    assert [l.split("\t")[1] for l in finds(out, "held-closed")] == ["#3"]
    assert not any(label == "ref" for label, _ in fake.calls)


def test_f6_only_open_unarchived_tickets_count_for_ready_many(tmp_path):
    t = [ticket(n) for n in range(1, 8)]
    items = [board_item(n, "Ready") for n in range(1, 8)] + [board_item(90, "Ready"), board_item(91, "Ready")]
    _, out, _ = run(t, [ms("M1", 7)], board=board(*items), tmp=tmp_path)
    assert finds(out, "ready-many") == []
    items = [board_item(n, "Ready") for n in range(1, 8)]
    for extra in (8, 9):
        item = board_item(extra, "Ready")
        item["isArchived"] = True
        items.append(item)
    _, out, _ = run(t + [ticket(8), ticket(9)], [ms("M1", 9)], board=board(*items), tmp=tmp_path)
    assert finds(out, "ready-many") == []


def test_f10_help_exits_zero(capsys):
    assert wc.main(["--help"]) == 0
    assert wc.main(["--nonsense"]) == 2


def test_runner_is_read_only_graphql():
    _, _, fake = run([ticket(1)], [ms("M1", 1)])
    for _, argv in fake.calls:
        assert argv[:3] == ["gh", "api", "graphql"]
        text = " ".join(argv)
        assert "mutation" not in text
