"""save_state.py: a role session's save in one call, on a scratch repository with a
bare remote in the test's own temporary folder. The real remote is never named."""
import importlib.util
import os
import stat
import subprocess
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = (ROOT / "plugins" / "session-dispatch-managers-build-review" / "scripts"
          / "save_state.py")

GIT_ENV = {
    "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
    "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com",
    "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_TERMINAL_PROMPT": "0",
}
BRANCH = "state/test-role"
FILE = ".claude/memory/STATE.md"


def git(cwd, *args, check=True):
    r = subprocess.run(["git", *args], cwd=str(cwd), capture_output=True, text=True,
                       encoding="utf-8", env={**os.environ, **GIT_ENV}, timeout=60)
    if check and r.returncode != 0:
        raise AssertionError("git %s failed: %s" % (" ".join(args), r.stderr))
    return r.stdout.strip()


def state_text(block_lines=5, extra=""):
    """A state file: the Current block is `## Current` plus block_lines - 1 lines."""
    body = "".join("line %d\n" % i for i in range(block_lines - 1))
    return "# State\n\n## Current\n" + body + extra + "## Reference\nslow facts\n"


class Scratch:
    def __init__(self, tmp_path):
        self.tmp = tmp_path
        self.remote = tmp_path / "remote.git"
        self.main = tmp_path / "main-checkout"
        self.state = tmp_path / "state-wt"
        self.other = tmp_path / "other-clone"
        git(tmp_path, "init", "--bare", "-b", "main", str(self.remote))
        git(tmp_path, "clone", str(self.remote), str(self.main))
        git(self.main, "config", "core.autocrlf", "false")
        (self.main / "README.md").write_text("hi\n", encoding="utf-8")
        git(self.main, "add", "README.md")
        git(self.main, "commit", "-m", "init")
        git(self.main, "push", "origin", "main")
        git(self.main, "worktree", "add", "-b", BRANCH, str(self.state))
        self.file = self.state / FILE
        self.file.parent.mkdir(parents=True)
        self.file.write_bytes(state_text().encode())
        git(self.state, "add", "-A")
        git(self.state, "commit", "-m", "state")
        git(self.state, "push", "origin", BRANCH)

    def write(self, text):
        self.file.write_bytes(text.encode())

    def head(self):
        return git(self.state, "rev-parse", "HEAD")

    def remote_head(self, ref=BRANCH):
        out = git(self.main, "ls-remote", str(self.remote), "refs/heads/" + ref)
        return out.split()[0] if out else None

    def remote_refs(self):
        return git(self.main, "ls-remote", str(self.remote))

    def run(self, *args, cwd=None):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *map(str, args)], cwd=str(cwd or self.main),
            capture_output=True, text=True, encoding="utf-8",
            env={**os.environ, **GIT_ENV}, timeout=120)

    def save(self, *extra):
        return self.run(BRANCH, FILE, *extra)

    def reject_pushes(self):
        hook = self.remote / "hooks" / "pre-receive"
        hook.write_text("#!/bin/sh\necho 'no pushes today' >&2\nexit 1\n")
        hook.chmod(hook.stat().st_mode | stat.S_IEXEC)
        return hook


@pytest.fixture
def s(tmp_path):
    return Scratch(tmp_path)


def out(r):
    return r.stdout + r.stderr


# ---- the happy path and its report -------------------------------------------

def test_saves_commits_pushes_and_reads_back(s):
    s.write(state_text(7))
    before = s.head()
    r = s.save()
    assert r.returncode == 0, out(r)
    assert s.head() != before
    assert s.remote_head() == s.head()
    assert git(s.state, "status", "--porcelain") == ""
    assert s.head() in r.stdout
    assert "block: 7 lines" in r.stdout
    assert "start line: not asked" in r.stdout


def test_runs_from_any_folder_in_the_repository(s):
    s.write(state_text(6))
    r = s.run(BRANCH, FILE, cwd=s.state / ".claude")
    assert r.returncode == 0, out(r)
    assert s.remote_head() == s.head()


def test_nothing_to_commit_still_reads_back(s):
    before = s.head()
    r = s.save()
    assert r.returncode == 0, out(r)
    assert s.head() == before
    assert "nothing to commit" in r.stdout
    assert s.remote_head() == before


def test_second_run_after_a_refused_push_finishes_the_work(s):
    s.write(state_text(8))
    hook = s.reject_pushes()
    first = s.save()
    assert first.returncode != 0
    committed = s.head()
    assert s.remote_head() != committed
    hook.unlink()
    second = s.save()
    assert second.returncode == 0, out(second)
    assert s.head() == committed  # no second commit
    assert s.remote_head() == committed


# ---- the refusals (exit 2) ---------------------------------------------------

def test_refuses_when_no_worktree_has_the_branch(s):
    r = s.run("state/nobody", FILE)
    assert r.returncode == 2
    assert "no worktree" in out(r)


def test_refuses_a_branch_not_beginning_with_state(s):
    s.write(state_text(9))
    before = s.remote_refs()
    r = s.run("main", "README.md")
    assert r.returncode == 2
    assert "state/" in out(r)
    assert s.remote_refs() == before


def test_refuses_when_another_file_is_changed(s):
    s.write(state_text(6))
    (s.state / "other.txt").write_text("x", encoding="utf-8")
    git(s.state, "add", "other.txt")
    git(s.state, "commit", "-m", "other")
    git(s.state, "push", "origin", BRANCH)
    (s.state / "other.txt").write_text("changed", encoding="utf-8")
    before = s.head()
    r = s.save()
    assert r.returncode == 2
    assert "other.txt" in out(r)
    assert s.head() == before


def test_refuses_when_another_file_is_staged(s):
    s.write(state_text(6))
    (s.state / "new.txt").write_text("x", encoding="utf-8")
    git(s.state, "add", "new.txt")
    before = s.head()
    r = s.save()
    assert r.returncode == 2
    assert "new.txt" in out(r)
    assert s.head() == before


def test_refuses_a_path_outside_the_repository(s):
    for bad in ("../x.md", "/etc/passwd", "C:/Windows/x.md"):
        r = s.run(BRANCH, bad)
        assert r.returncode == 2, bad
        assert "refused" in out(r) and "path" in out(r), bad


def test_refuses_a_state_file_that_is_missing(s):
    r = s.run(BRANCH, "no/such.md")
    assert r.returncode == 2
    assert "refused" in out(r) and "no/such.md" in out(r)


def test_refuses_a_file_with_no_current_block(s):
    s.write("# State\n\nno block here\n")
    r = s.save()
    assert r.returncode == 2
    assert "## Current" in out(r)


# ---- the budget ---------------------------------------------------------------

def test_exactly_at_the_budget_passes(s):
    s.write(state_text(300))
    r = s.save("--check")
    assert r.returncode == 0, out(r)
    assert "block: 300 lines" in r.stdout


def test_one_line_over_stops_before_the_commit(s):
    s.write(state_text(301))
    before = s.head()
    r = s.save()
    assert r.returncode == 1
    assert "over" in out(r) and "1 line" in out(r)
    assert s.head() == before
    assert s.remote_head() == before
    assert "not saved" in out(r)


def test_bytes_over_stops_before_the_commit(s):
    s.write(state_text(5, extra="x" * 18_100 + "\n"))
    before = s.head()
    r = s.save()
    assert r.returncode == 1
    assert "bytes" in out(r) and "over" in out(r)
    assert s.head() == before


def test_bytes_exactly_at_the_budget_passes(s):
    text = state_text(5)
    block = text[text.index("## Current"):text.index("## Reference")]
    pad = 18_000 - len(block.encode()) - 1
    s.write(state_text(5, extra="y" * pad + "\n"))
    r = s.save("--check")
    assert r.returncode == 0, out(r)
    assert "block: 6 lines, 18000 bytes" in r.stdout


def test_bytes_are_counted_as_git_commits_them(s):
    git(s.state, "config", "core.autocrlf", "true")
    text = state_text(50).replace("\n", "\r\n")
    s.write(text)
    r = s.save("--check")
    assert r.returncode == 0, out(r)
    lf = state_text(50)
    block = lf[lf.index("## Current"):lf.index("## Reference")]
    assert "%d bytes" % len(block.encode()) in r.stdout


def test_bytes_without_conversion_are_the_files_own(s):
    git(s.state, "config", "core.autocrlf", "false")
    text = state_text(50).replace("\n", "\r\n")
    s.write(text)
    r = s.save("--check")
    assert r.returncode == 0, out(r)
    block = text[text.index("## Current"):text.index("## Reference")]
    assert "%d bytes" % len(block.encode()) in r.stdout


def test_check_changes_nothing(s):
    s.write(state_text(12))
    before = s.head()
    status = git(s.state, "status", "--porcelain")
    r = s.save("--check")
    assert r.returncode == 0, out(r)
    assert "block: 12 lines" in r.stdout
    assert s.head() == before
    assert git(s.state, "status", "--porcelain") == status
    assert s.remote_head() == before


def test_check_over_budget_exits_one(s):
    s.write(state_text(310))
    r = s.save("--check")
    assert r.returncode == 1
    assert "10 lines" in out(r)


# ---- the stops (exit 1) -------------------------------------------------------

def test_remote_head_that_is_not_an_ancestor_stops_with_nothing_committed(s):
    git(s.main, "clone", str(s.remote), str(s.other))
    git(s.other, "checkout", BRANCH)
    (s.other / "elsewhere.txt").write_text("e", encoding="utf-8")
    git(s.other, "add", "elsewhere.txt")
    git(s.other, "commit", "-m", "someone else")
    git(s.other, "push", "origin", BRANCH)
    theirs = s.remote_head()
    s.write(state_text(9))
    before = s.head()
    r = s.save()
    assert r.returncode == 1
    assert "not an ancestor" in out(r)
    assert s.head() == before
    assert s.remote_head() == theirs


def test_a_refused_push_says_what_is_and_is_not_saved(s):
    s.write(state_text(8))
    s.reject_pushes()
    before_remote = s.remote_head()
    r = s.save()
    assert r.returncode != 0
    text = out(r)
    assert "committed" in text and "not saved" in text
    assert s.head() in text
    assert s.remote_head() == before_remote


def test_a_read_back_that_differs_ends_non_zero(s, monkeypatch, capsys):
    spec = importlib.util.spec_from_file_location("save_state_rb", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    monkeypatch.setattr(mod, "read_back", lambda cwd, branch: "0" * 40)
    monkeypatch.chdir(s.main)
    for k, v in GIT_ENV.items():
        monkeypatch.setenv(k, v)
    s.write(state_text(8))
    code = mod.main([BRANCH, FILE])
    text = capsys.readouterr()
    assert code == 1
    assert "differs" in text.out + text.err
    assert "not saved" in text.out + text.err
    assert s.head() in text.out + text.err


# ---- what the script never does ----------------------------------------------

def test_never_forces_never_leaves_state_and_never_touches_main(s, monkeypatch):
    spec = importlib.util.spec_from_file_location("save_state_spy", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    calls = []
    real = mod.run

    def spy(args, cwd):
        calls.append(list(args))
        return real(args, cwd)

    monkeypatch.setattr(mod, "run", spy)
    monkeypatch.chdir(s.main)
    for k, v in GIT_ENV.items():
        monkeypatch.setenv(k, v)
    main_local = git(s.main, "rev-parse", "main")
    main_remote = s.remote_head("main")
    s.write(state_text(11))
    assert mod.main([BRANCH, FILE]) == 0
    assert calls, "the spy saw no git call"
    flat = [a for c in calls for a in c]
    assert not [a for a in flat if a.startswith("--force") or a == "-f" or a.startswith("+")]
    pushes = [c for c in calls if "push" in c]
    assert pushes
    for c in pushes:
        refspecs = [a for a in c[c.index("push") + 1:] if ":" in a]
        assert refspecs and all(a.startswith("refs/heads/state/") and
                                a.split(":")[1].startswith("refs/heads/state/")
                                for a in refspecs)
    for c in calls:
        assert not [a for a in c if a in ("reset", "checkout", "merge", "rebase", "switch")]
    assert git(s.main, "rev-parse", "main") == main_local
    assert s.remote_head("main") == main_remote


def test_other_remote_branches_stay_as_they_were(s):
    git(s.main, "branch", "feature")
    git(s.main, "push", "origin", "feature")
    refs = {l for l in s.remote_refs().splitlines() if "refs/heads/state/" not in l}
    s.write(state_text(11))
    assert s.save().returncode == 0
    after = {l for l in s.remote_refs().splitlines() if "refs/heads/state/" not in l}
    assert after == refs


# ---- the start line -----------------------------------------------------------

ONE_QUOTE = (
    "# Rules\n\nSome text.\n\n**The planner's start line,** the same at every clear:\n\n"
    "> Act as the central-planner of\n> `owner/repo`. Call the owner Ben.\n"
    "> Load the skill. State branch: `state/test-role`.\n\n## Next heading\n\n"
    "> not this one\n")
ONE_QUOTE_TEXT = ("Act as the central-planner of `owner/repo`. Call the owner Ben. "
                  "Load the skill. State branch: `state/test-role`.")
THREE_QUOTES = (
    "# Role\n\n## Start line\n\nThis line starts a session:\n\n"
    "> Act as the manager. Reset form. State branch: `state/test-role`.\n\n"
    "> Act as the manager. Ben typed this line: stop. State branch: `state/test-role`.\n\n"
    "> /some:command\n\n## Start\n\n> later quote\n")


def start_dir(tmp_path):
    d = tmp_path / "mod" / "start-lines"
    d.mkdir(parents=True)
    return d


def test_start_line_is_stored_whole(s, tmp_path):
    src = tmp_path / "rules.md"
    src.write_text(ONE_QUOTE, encoding="utf-8")
    dest = start_dir(tmp_path) / "abc.md"
    s.write(state_text(6))
    r = s.save("--start-line-from", src, "--start-line-to", dest)
    assert r.returncode == 0, out(r)
    assert dest.read_text(encoding="utf-8").strip() == ONE_QUOTE_TEXT
    assert "start line: stored" in r.stdout


def test_start_line_is_written_again_so_its_time_moves(s, tmp_path):
    src = tmp_path / "rules.md"
    src.write_text(ONE_QUOTE, encoding="utf-8")
    dest = start_dir(tmp_path) / "abc.md"
    s.write(state_text(6))
    assert s.save("--start-line-from", src, "--start-line-to", dest).returncode == 0
    old = time.time() - 3600
    os.utime(dest, (old, old))
    r = s.save("--start-line-from", src, "--start-line-to", dest)
    assert r.returncode == 0, out(r)
    assert "nothing to commit" in r.stdout
    assert dest.stat().st_mtime > old + 3000
    assert dest.stat().st_size > 0


def test_several_quotes_store_nothing_and_say_so(s, tmp_path):
    src = tmp_path / "role.md"
    src.write_text(THREE_QUOTES, encoding="utf-8")
    dest = start_dir(tmp_path) / "abc.md"
    s.write(state_text(6))
    r = s.save("--start-line-from", src, "--start-line-to", dest)
    assert r.returncode == 1
    assert not dest.exists()
    assert "not stored" in out(r) and "3" in out(r)
    assert s.remote_head() == s.head()  # the state itself was saved


def test_pick_names_the_quote_to_store(s, tmp_path):
    src = tmp_path / "role.md"
    src.write_text(THREE_QUOTES, encoding="utf-8")
    dest = start_dir(tmp_path) / "abc.md"
    s.write(state_text(6))
    r = s.save("--start-line-from", src, "--pick", "2", "--start-line-to", dest)
    assert r.returncode == 0, out(r)
    assert dest.read_text(encoding="utf-8").strip() == (
        "Act as the manager. Ben typed this line: stop. State branch: `state/test-role`.")


def test_pick_out_of_range_stores_nothing(s, tmp_path):
    src = tmp_path / "role.md"
    src.write_text(THREE_QUOTES, encoding="utf-8")
    dest = start_dir(tmp_path) / "abc.md"
    s.write(state_text(6))
    r = s.save("--start-line-from", src, "--pick", "4", "--start-line-to", dest)
    assert r.returncode == 1
    assert not dest.exists()


def test_no_quote_after_the_words_stores_nothing(s, tmp_path):
    src = tmp_path / "plain.md"
    src.write_text("# T\n\nNo such words here.\n> a quote\n", encoding="utf-8")
    dest = start_dir(tmp_path) / "abc.md"
    s.write(state_text(6))
    r = s.save("--start-line-from", src, "--start-line-to", dest)
    assert r.returncode == 1
    assert not dest.exists()
    assert "not stored" in out(r)


def test_start_line_path_must_be_in_a_start_lines_folder(s, tmp_path):
    src = tmp_path / "rules.md"
    src.write_text(ONE_QUOTE, encoding="utf-8")
    bad = tmp_path / "elsewhere"
    bad.mkdir()
    s.write(state_text(6))
    before = s.head()
    r = s.save("--start-line-from", src, "--start-line-to", bad / "abc.md")
    assert r.returncode == 2
    assert "refused" in out(r) and "start-lines" in out(r)
    assert s.head() == before
    assert not (bad / "abc.md").exists()


def test_start_line_folder_is_not_created(s, tmp_path):
    src = tmp_path / "rules.md"
    src.write_text(ONE_QUOTE, encoding="utf-8")
    dest = tmp_path / "nomod" / "start-lines" / "abc.md"
    s.write(state_text(6))
    r = s.save("--start-line-from", src, "--start-line-to", dest)
    assert r.returncode == 2
    assert "refused" in out(r)
    assert not dest.parent.exists()


def test_start_line_options_come_as_a_pair(s, tmp_path):
    src = tmp_path / "rules.md"
    src.write_text(ONE_QUOTE, encoding="utf-8")
    one = s.save("--start-line-from", src)
    two = s.save("--start-line-to", start_dir(tmp_path) / "a.md")
    for r in (one, two):
        assert r.returncode == 2
        assert "refused" in out(r) and "together" in out(r)


# ---- review round one (#467): F1 to F7 ----------------------------------------

def inproc(monkeypatch, s):
    """The script as a module, run in this process from the main checkout."""
    spec = importlib.util.spec_from_file_location("save_state_ip", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    monkeypatch.chdir(s.main)
    for k, v in GIT_ENV.items():
        monkeypatch.setenv(k, v)
    return mod


def old_start_line(s, tmp_path):
    """A stored start line the tests must see kept."""
    dest = start_dir(tmp_path) / "abc.md"
    dest.write_text("OLD GOOD LINE\n", encoding="utf-8")
    return dest


def test_f1_an_unmerged_state_file_refuses(s):
    base = s.head()
    topic = s.tmp / "topic-wt"
    git(s.main, "worktree", "add", "-b", "topic", str(topic), base)
    (topic / FILE).write_bytes(state_text(5).replace("line 0", "theirs").encode())
    git(topic, "commit", "-am", "theirs")
    s.write(state_text(5).replace("line 0", "ours"))
    git(s.state, "commit", "-am", "ours")
    git(s.state, "push", "origin", BRANCH)
    git(s.state, "merge", "topic", check=False)
    assert "UU" in git(s.state, "status", "--porcelain")
    before, remote = s.head(), s.remote_head()
    r = s.save()
    assert r.returncode == 2
    assert "refused" in out(r) and "unmerged" in out(r)
    assert s.head() == before
    assert s.remote_head() == remote
    assert "<<<<<<<" in s.file.read_text(encoding="utf-8")


def test_f1_conflict_marker_lines_in_the_file_refuse(s):
    s.write(state_text(5, extra="<<<<<<< HEAD\nours\n=======\ntheirs\n>>>>>>> topic\n"))
    before = s.head()
    r = s.save()
    assert r.returncode == 2
    assert "refused" in out(r) and "marker" in out(r)
    assert s.head() == before


def test_f2_a_slash_command_is_not_a_start_line(s, tmp_path):
    src = tmp_path / "role.md"
    src.write_text(THREE_QUOTES, encoding="utf-8")
    dest = old_start_line(s, tmp_path)
    s.write(state_text(6))
    r = s.save("--start-line-from", src, "--pick", "3", "--start-line-to", dest)
    assert r.returncode == 1
    assert "not stored" in out(r) and "Act as the" in out(r)
    assert dest.read_text(encoding="utf-8") == "OLD GOOD LINE\n"
    assert s.remote_head() == s.head()


def test_f2_another_lanes_start_line_is_not_stored(s, tmp_path):
    src = tmp_path / "role.md"
    src.write_text(ONE_QUOTE.replace("state/test-role", "state/other-lane"),
                   encoding="utf-8")
    dest = old_start_line(s, tmp_path)
    s.write(state_text(6))
    r = s.save("--start-line-from", src, "--start-line-to", dest)
    assert r.returncode == 1
    assert "not stored" in out(r) and "state/other-lane" in out(r)
    assert dest.read_text(encoding="utf-8") == "OLD GOOD LINE\n"


def test_f2_a_bare_quote_mark_is_not_stored(s, tmp_path):
    src = tmp_path / "bare.md"
    src.write_text("# T\n\nThe start line:\n\n>\n\n## H\n", encoding="utf-8")
    dest = old_start_line(s, tmp_path)
    s.write(state_text(6))
    r = s.save("--start-line-from", src, "--start-line-to", dest)
    assert r.returncode == 1
    assert dest.read_text(encoding="utf-8") == "OLD GOOD LINE\n"


def test_f3_a_failed_read_back_names_the_commit_and_the_push(s, monkeypatch, capsys):
    mod = inproc(monkeypatch, s)

    def broken(cwd, branch):
        raise mod.ReadFailed("network down")

    monkeypatch.setattr(mod, "read_back", broken)
    s.write(state_text(8))
    code = mod.main([BRANCH, FILE])
    text = capsys.readouterr()
    both = text.out + text.err
    assert code == 1
    assert "network down" in both and "pushed" in both and s.head() in both
    assert s.remote_head() == s.head()


def test_f4_a_push_that_errors_but_landed_is_not_called_unsaved(s, monkeypatch, capsys):
    mod = inproc(monkeypatch, s)
    real = mod.run

    def timed_out(args, cwd):
        code, o, e = real(args, cwd)
        return (1, b"", b"timed out") if "push" in args else (code, o, e)

    monkeypatch.setattr(mod, "run", timed_out)
    s.write(state_text(8))
    code = mod.main([BRANCH, FILE])
    both = "".join(capsys.readouterr())
    assert code == 0, both
    assert "remote holds the commit" in both
    assert s.remote_head() == s.head()


def test_f4_a_push_error_with_an_unreadable_remote_says_it_is_unknown(
        s, monkeypatch, capsys):
    mod = inproc(monkeypatch, s)
    real = mod.run

    def push_fails(args, cwd):
        return (1, b"", b"timed out") if "push" in args else real(args, cwd)

    def broken(cwd, branch):
        raise mod.ReadFailed("network down")

    monkeypatch.setattr(mod, "run", push_fails)
    monkeypatch.setattr(mod, "read_back", broken)
    s.write(state_text(8))
    code = mod.main([BRANCH, FILE])
    both = "".join(capsys.readouterr())
    assert code == 1
    assert "could not be read to see whether it holds it" in both
    assert "does not hold it" not in both


def test_f5_a_failed_start_line_write_keeps_the_old_one(s, tmp_path, monkeypatch, capsys):
    mod = inproc(monkeypatch, s)
    src = tmp_path / "rules.md"
    src.write_text(ONE_QUOTE, encoding="utf-8")
    dest = old_start_line(s, tmp_path)

    def broken(a, b):
        raise OSError("disk full")

    monkeypatch.setattr(mod.os, "replace", broken)
    s.write(state_text(6))
    code = mod.main([BRANCH, FILE, "--start-line-from", str(src),
                     "--start-line-to", str(dest)])
    both = "".join(capsys.readouterr())
    assert code == 1
    assert "not stored" in both
    assert dest.read_text(encoding="utf-8") == "OLD GOOD LINE\n"
    assert not list(dest.parent.glob("*.tmp"))


def test_f6_a_leading_dot_slash_names_the_same_file(s):
    s.write(state_text(6))
    r = s.run(BRANCH, "./" + FILE)
    assert r.returncode == 0, out(r)
    assert s.remote_head() == s.head()


def test_f7_a_commit_a_hook_refuses_is_a_stop(s):
    hook = s.main / ".git" / "hooks" / "pre-commit"
    hook.write_text("#!/bin/sh\necho 'hook says no' >&2\nexit 1\n")
    hook.chmod(hook.stat().st_mode | stat.S_IEXEC)
    s.write(state_text(6))
    before = s.head()
    r = s.save()
    assert r.returncode == 1
    assert "not saved" in out(r) and "commit failed" in out(r)
    assert s.head() == before
    assert s.remote_head() == before


def test_f7_an_unreadable_remote_stops_before_the_commit(s):
    git(s.main, "remote", "set-url", "origin", str(s.tmp / "nowhere.git"))
    s.write(state_text(6))
    before = s.head()
    r = s.save()
    assert r.returncode == 1
    assert "could not read the remote" in out(r) and "nothing was committed" in out(r)
    assert s.head() == before


def test_f7_a_failed_fetch_stops_before_the_commit(s, monkeypatch, capsys):
    mod = inproc(monkeypatch, s)
    real = mod.run

    def fetch_fails(args, cwd):
        return (1, b"", b"boom") if "fetch" in args else real(args, cwd)

    monkeypatch.setattr(mod, "run", fetch_fails)
    s.write(state_text(6))
    before = s.head()
    code = mod.main([BRANCH, FILE])
    both = "".join(capsys.readouterr())
    assert code == 1
    assert "fetch failed" in both and "nothing was committed" in both
    assert s.head() == before
