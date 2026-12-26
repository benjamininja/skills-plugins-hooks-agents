"""state_refs.py: every ticket a state file names, with its live state. `gh` and `git` are
replaced by a stand-in (the script's own `run`), so no test reaches the network."""
import importlib.util
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = (ROOT / "plugins" / "session-dispatch-managers-build-review" / "scripts"
          / "state_refs.py")

spec = importlib.util.spec_from_file_location("state_refs", SCRIPT)
sr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sr)

TOKEN = re.compile(r'(r\d+): repository\(owner: "([^"]+)", name: "([^"]+)"'
                   r'|(i\d+): issueOrPullRequest\(number: (\d+)\)')


class Fake:
    """Answers `gh api graphql` from `table`, {(owner, repo, number): node}, and records
    each call. A key missing from the table is a number GitHub does not know."""

    def __init__(self, table=None, gh_rc=0, remote="https://github.com/own/repo.git",
                 files=None):
        self.table = table or {}
        self.gh_rc = gh_rc
        self.remote = remote
        self.files = files or {}
        self.queries = []
        self.calls = []

    def __call__(self, args, **kw):
        self.calls.append(list(args))
        if args[0] == "gh":
            if self.gh_rc:
                return self.gh_rc, "", "gh: boom"
            query = args[args.index("-f") + 1] if "-f" in args else args[-1]
            query = query.split("query=", 1)[-1]
            self.queries.append(query)
            data, errors, repo = {}, [], None
            for m in TOKEN.finditer(query):
                if m.group(1):
                    repo = (m.group(2), m.group(3))
                    data[m.group(1)] = {}
                    alias = data[m.group(1)]
                else:
                    node = self.table.get(repo + (int(m.group(5)),))
                    alias[m.group(4)] = node
                    if node is None:
                        errors.append({"type": "NOT_FOUND"})
            out = {"data": data}
            if errors:
                out["errors"] = errors
            return (1 if errors else 0), json.dumps(out), ""
        if args[:3] == ["git", "remote", "get-url"]:
            return 0, self.remote + "\n", ""
        if args[:2] == ["git", "show"]:
            if args[2] in self.files:
                return 0, self.files[args[2]], ""
            return 128, "", "fatal: bad object"
        raise AssertionError("unexpected call %r" % (args,))


def node(kind, state, closed=None, title="A title", labels=()):
    n = {"__typename": kind, "state": state, "closedAt": closed, "title": title,
         "labels": {"nodes": [{"name": x} for x in labels]}}
    if state == "MERGED":
        n["mergedAt"] = closed
    return n


def run_main(monkeypatch, capsys, tmp_path, text, fake, *extra):
    f = tmp_path / "STATE.md"
    f.write_text(text, encoding="utf-8", newline="")
    monkeypatch.setattr(sr, "run", fake)
    rc = sr.main([str(f), *extra])
    return rc, capsys.readouterr().out


def refs(text, repo=("own", "repo")):
    return {k: v for k, v in sr.extract_refs(text, repo[0], repo[1]).items()}


# ---- step 1: what the text names -------------------------------------------------

def test_bare_number():
    assert list(refs("see #123 now")) == [("own", "repo", 123)]


def test_issues_path():
    assert list(refs("see issues/123")) == [("own", "repo", 123)]


def test_pull_path():
    assert list(refs("see pull/9")) == [("own", "repo", 9)]


def test_repo_name_without_owner_takes_the_owner():
    assert list(refs("Other-Repo issues/7")) == [("own", "Other-Repo", 7)]


def test_owner_repo_hash():
    assert list(refs("a/b#12")) == [("a", "b", 12)]


def test_full_links():
    text = ("https://github.com/a/b/issues/5 and https://github.com/c/d/pull/6, "
            "and https://github.com/e/f/issues/8#issuecomment-99 end")
    assert set(refs(text)) == {("a", "b", 5), ("c", "d", 6), ("e", "f", 8)}


def test_issuecomment_number_is_never_a_ticket():
    text = "#10 issuecomment-8070088931 and issues/10#issuecomment-555"
    assert list(refs(text)) == [("own", "repo", 10)]


def test_fenced_block_is_left_out():
    text = "#1\n```\n#2\nissues/3\n```\n#4\n~~~\n#5\n~~~\n"
    assert sorted(k[2] for k in refs(text)) == [1, 4]


def test_lines_are_recorded():
    text = "#1\nx\n#1 and #2\n"
    r = refs(text)
    assert r[("own", "repo", 1)] == [1, 3]
    assert r[("own", "repo", 2)] == [3]


# ---- steps 2 to 4 -----------------------------------------------------------------

STATE = """# State

## Current
- Done #1 and ordinary #2.

## Next
- build #3, #4 (held), and gone #99

## Waiting
- on #5

## Reference
slow #6
"""


def table():
    own = ("own", "repo")
    return {
        own + (1,): node("PullRequest", "MERGED", "2026-12-20T10:00:00Z", "Merged one"),
        own + (2,): node("Issue", "OPEN", None, "Open two"),
        own + (3,): node("Issue", "CLOSED", "2026-12-21T10:00:00Z", "Closed in next"),
        own + (4,): node("Issue", "OPEN", None, "Held four", labels=("held",)),
        own + (5,): node("Issue", "CLOSED", "2026-12-22T10:00:00Z", "Closed waiting"),
        own + (6,): node("Issue", "CLOSED", "2026-12-23T10:00:00Z", "x" * 80),
    }


def test_order_and_content(monkeypatch, capsys, tmp_path):
    fake = Fake(table())
    rc, out = run_main(monkeypatch, capsys, tmp_path, STATE, fake)
    assert rc == 0
    lines = [ln for ln in out.splitlines() if re.match(r"#\d+ ", ln)]
    order = [int(re.match(r"#(\d+)", ln).group(1)) for ln in lines]
    # closed in Next/Waiting first (3, 5), then the other closed (1, 6), then open (2, 4),
    # then the number GitHub does not know (99)
    assert order == [3, 5, 1, 6, 2, 4, 99]
    by = {int(re.match(r"#(\d+)", ln).group(1)): ln for ln in lines}
    assert "closed 2026-12-21" in by[3]
    assert "merged 2026-12-20" in by[1]
    assert "held" in by[4] and "held" not in by[2]
    assert "lines 7" in by[4]
    assert "not found" in by[99]
    assert ("x" * 60) in by[6] and ("x" * 61) not in by[6]


def test_size_lines(monkeypatch, capsys, tmp_path):
    rc, out = run_main(monkeypatch, capsys, tmp_path, STATE.replace("\n", "\r\n"),
                       Fake(table()))
    cur = "".join(STATE.splitlines(True)[2:6])  # from ## Current up to ## Next, then on
    lines = STATE.splitlines(True)
    i_cur = lines.index("## Current\n")
    i_ref = lines.index("## Reference\n")
    n_cur = i_ref - i_cur
    b_cur = len("".join(lines[i_cur:i_ref]).encode())
    b_ref = len("".join(lines[i_ref:]).encode())
    assert "Current: %d lines, %d bytes" % (n_cur, b_cur) in out
    assert "Reference: %d lines, %d bytes" % (len(lines) - i_ref, b_ref) in out


def test_no_current_heading_reads_whole(monkeypatch, capsys, tmp_path):
    text = "just #1\nsecond\n"
    rc, out = run_main(monkeypatch, capsys, tmp_path, text, Fake(table()))
    assert rc == 0
    assert "no ## Current line" in out
    assert "2 lines, %d bytes" % len(text.encode()) in out


def test_101_numbers_make_two_calls(monkeypatch, capsys, tmp_path):
    text = " ".join("#%d" % i for i in range(1, 102))
    fake = Fake({("own", "repo", i): node("Issue", "OPEN") for i in range(1, 102)})
    rc, out = run_main(monkeypatch, capsys, tmp_path, text, fake)
    assert rc == 0
    assert len(fake.queries) == 2
    counts = sorted(len(re.findall(r"issueOrPullRequest\(", q)) for q in fake.queries)
    assert counts == [1, 100]
    assert len([ln for ln in out.splitlines() if re.match(r"#\d+ ", ln)]) == 101


def test_not_found_does_not_stop_the_rest(monkeypatch, capsys, tmp_path):
    fake = Fake({("own", "repo", 2): node("Issue", "OPEN", None, "Two")})
    rc, out = run_main(monkeypatch, capsys, tmp_path, "#1 #2", fake)
    assert rc == 0
    assert "#1 not found" in out or re.search(r"#1 .*not found", out)
    assert "Two" in out


def test_failing_gh_exits_1(monkeypatch, capsys, tmp_path):
    f = tmp_path / "STATE.md"
    f.write_text("#1", encoding="utf-8")
    monkeypatch.setattr(sr, "run", Fake(gh_rc=1))
    assert sr.main([str(f)]) == 1
    assert "gh failed" in capsys.readouterr().err


def test_closed_ticket_is_news_not_an_error(monkeypatch, capsys, tmp_path):
    fake = Fake({("own", "repo", 1): node("Issue", "CLOSED", "2026-12-01T00:00:00Z")})
    rc, out = run_main(monkeypatch, capsys, tmp_path, "## Next\n#1\n", fake)
    assert rc == 0


def test_repo_flag_owns_bare_numbers(monkeypatch, capsys, tmp_path):
    fake = Fake({("x", "y", 1): node("Issue", "OPEN", None, "Ex")})
    rc, out = run_main(monkeypatch, capsys, tmp_path, "#1", fake, "--repo", "x/y")
    assert rc == 0 and "Ex" in out
    assert not any(c[:2] == ["git", "remote"] for c in fake.calls)


def test_origin_remote_is_the_default(monkeypatch, capsys, tmp_path):
    for url in ("https://github.com/own/repo.git", "git@github.com:own/repo.git"):
        fake = Fake({("own", "repo", 1): node("Issue", "OPEN", None, "Ex")}, remote=url)
        rc, out = run_main(monkeypatch, capsys, tmp_path, "#1", fake)
        assert rc == 0 and "Ex" in out


def test_other_repo_is_named_in_the_line(monkeypatch, capsys, tmp_path):
    fake = Fake({("a", "b", 3): node("Issue", "OPEN", None, "Far")})
    rc, out = run_main(monkeypatch, capsys, tmp_path, "a/b#3", fake)
    assert "a/b#3" in out


def test_ref_reads_with_git_show(monkeypatch, capsys):
    fake = Fake({("own", "repo", 1): node("Issue", "OPEN", None, "Ex")},
                files={"origin/x:S.md": "## Current\n#1\n## Reference\nr\n"})
    monkeypatch.setattr(sr, "run", fake)
    rc = sr.main(["--ref", "origin/x", "S.md"])
    out = capsys.readouterr().out
    assert rc == 0 and "Ex" in out
    assert ["git", "show", "origin/x:S.md"] in fake.calls


@pytest.mark.parametrize("text", ["- issues/123", "Done. issues/123", "See issues/123",
                                  "PR pull/123", "Done: issues/123", "* issues/123"])
def test_f1_a_non_repo_word_before_issues_is_not_a_repo(text):
    assert list(refs(text)) == [("own", "repo", 123)]


def test_f1_an_unknown_plain_word_is_flagged_not_guessed(monkeypatch, capsys, tmp_path):
    fake = Fake({("own", "repo", 884): node("Issue", "OPEN", None, "Here")})
    rc, out = run_main(monkeypatch, capsys, tmp_path, "dynasty issues/884", fake)
    line = [ln for ln in out.splitlines() if ln.startswith("#884")][0]
    assert "dynasty" in line and "repo word" in line


def test_f1_a_stop_word_is_not_flagged(monkeypatch, capsys, tmp_path):
    fake = Fake({("own", "repo", 5): node("Issue", "OPEN", None, "Here")})
    rc, out = run_main(monkeypatch, capsys, tmp_path, "see issues/5", fake)
    assert "repo word" not in out


def test_f2_slash_between_two_numbers():
    assert sorted(k[2] for k in refs("#64/#65")) == [64, 65]


def test_f7_a_number_too_large_is_not_found_and_not_asked(monkeypatch, capsys, tmp_path):
    fake = Fake({("own", "repo", 2): node("Issue", "OPEN", None, "Two")})
    rc, out = run_main(monkeypatch, capsys, tmp_path, "#2 #99999999999", fake)
    assert rc == 0 and "Two" in out and "not found" in out
    assert "99999999999" not in "".join(fake.queries)


def test_f8_the_output_names_the_repository_of_bare_numbers(monkeypatch, capsys, tmp_path):
    fake = Fake({("own", "repo", 1): node("Issue", "OPEN", None, "One")})
    rc, out = run_main(monkeypatch, capsys, tmp_path, "#1", fake)
    assert "own/repo" in out


@pytest.mark.parametrize("text", ["owner/Repo issues/12", "owner/Repo pull/12",
                                  "benjamininja/Python-PowerBI-DynastyFantasyFootball issues/368"])
def test_f9_owner_and_repo_before_issues_name_that_repo(text):
    o, r = text.split()[0].split("/")
    assert list(refs(text)) == [(o, r, int(text.rsplit("/", 1)[1]))]


def test_f9_output_shows_the_named_repo_not_this_one(monkeypatch, capsys, tmp_path):
    fake = Fake({("own", "repo", 368): node("Issue", "OPEN", None, "Wrong one"),
                 ("bn", "Dyn-Repo", 368): node("Issue", "CLOSED", "2026-12-01T00:00:00Z",
                                                "Right one")})
    rc, out = run_main(monkeypatch, capsys, tmp_path, "bn/Dyn-Repo issues/368", fake)
    assert "Right one" in out and "Wrong one" not in out
    assert "bn/Dyn-Repo#368" in out


@pytest.mark.parametrize("text", ["GitHub issues/192", "follow-up issues/449",
                                  "2026-12-26 pull/475", "v0.9.22 pull/467"])
def test_f1_a_guessed_word_falls_back_to_this_repo_and_says_unsure(
        monkeypatch, capsys, tmp_path, text):
    n = int(text.rsplit("/", 1)[1])
    fake = Fake({("own", "repo", n): node("Issue", "CLOSED", "2026-12-01T00:00:00Z", "Mine")})
    rc, out = run_main(monkeypatch, capsys, tmp_path, text, fake)
    line = [ln for ln in out.splitlines() if ln.startswith("#%d " % n)][0]
    assert "closed 2026-12-01" in line and "Mine" in line
    assert "unsure" in line and text.split()[0] in line
    assert "not found" not in out


def test_f1_a_stop_word_such_as_prs_is_never_a_guess():
    assert list(refs("PRs pull/475")) == [("own", "repo", 475)]


def test_f1_a_guessed_word_that_github_finds_is_used_and_said(monkeypatch, capsys, tmp_path):
    fake = Fake({("own", "Other-Repo", 7): node("Issue", "OPEN", None, "There")})
    rc, out = run_main(monkeypatch, capsys, tmp_path, "Other-Repo issues/7", fake)
    line = [ln for ln in out.splitlines() if "Other-Repo" in ln][0]
    assert "There" in line and "guess" in line


def test_a_link_without_a_scheme():
    assert list(refs("github.com/a/b/issues/5")) == [("a", "b", 5)]


def test_dash_ref_is_refused(monkeypatch, capsys):
    fake = Fake()
    monkeypatch.setattr(sr, "run", fake)
    assert sr.main(["--ref=--output=x", "S.md"]) == 2
    assert fake.calls == []


def test_control_characters_in_a_title_are_blanked(monkeypatch, capsys, tmp_path):
    fake = Fake({("own", "repo", 1): node("Issue", "OPEN", None, "a\x1b[31mb")})
    rc, out = run_main(monkeypatch, capsys, tmp_path, "#1", fake)
    assert "\x1b" not in out


def test_the_script_runs_no_shell():
    src = SCRIPT.read_text(encoding="utf-8")
    assert "shell=True" not in src and "os.system" not in src
