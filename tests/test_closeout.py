"""Tests for the session-dispatch plugin's closeout (#250).

Part 1: what git itself does, on the platform the test runs on. Each
`test_q<n>_*` answers one question of the ticket's finding. Every repository
is a throwaway one under pytest's tmp_path.
"""
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pytest

GIT_ENV = {
    "GIT_AUTHOR_NAME": "t",
    "GIT_AUTHOR_EMAIL": "t@example.com",
    "GIT_COMMITTER_NAME": "t",
    "GIT_COMMITTER_EMAIL": "t@example.com",
    "GIT_CONFIG_NOSYSTEM": "1",
}
WIN = sys.platform == "win32"


def git(root, *args, check=True):
    return subprocess.run(
        ["git", *args], cwd=root, check=check, capture_output=True, text=True,
        env={**os.environ, **GIT_ENV}, timeout=60,
    )


def commit_file(root, name, text, msg):
    path = Path(root) / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    git(root, "add", name)
    git(root, "commit", "-q", "-m", msg)


def make_project(tmp_path):
    """A main checkout on `main` with one commit and the project's ignores."""
    main = tmp_path / "proj"
    main.mkdir()
    git(main, "init", "-q", "-b", "main")
    git(main, "config", "core.autocrlf", "false")
    commit_file(main, ".gitignore", ".claude/worktrees/\n.venv/\nbuilder-state/\n", "init")
    return main


def add_worktree(main, name, branch=None):
    path = main / ".claude" / "worktrees" / name
    branch = branch or f"worktree-{name}"
    git(main, "worktree", "add", "-q", "-b", branch, str(path))
    return path


def add_ignored_content(wt):
    (wt / ".venv" / "Lib" / "site-packages").mkdir(parents=True)
    (wt / ".venv" / "pyvenv.cfg").write_text("home = x\n", encoding="utf-8")
    (wt / ".venv" / "Lib" / "site-packages" / "pkg.py").write_text("x = 1\n", encoding="utf-8")
    (wt / "builder-state").mkdir()
    (wt / "builder-state" / "notes.md").write_text("notes\n", encoding="utf-8")


def make_link(link, target):
    """A directory junction on Windows, a symlink elsewhere."""
    if WIN:
        r = subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(target)],
                           capture_output=True, text=True)
        assert r.returncode == 0, r.stdout + r.stderr
    else:
        os.symlink(target, link, target_is_directory=True)


def is_link(path):
    """A symlink or a junction: a name-surrogate reparse point on Windows.

    Cloud-file placeholders (OneDrive) are reparse points too, but not name
    surrogates, so they do not count.
    """
    st = os.lstat(path)
    surrogate = getattr(st, "st_reparse_tag", 0) & 0x20000000
    return bool(surrogate) or os.path.islink(path)


# Q1 ---------------------------------------------------------------------------

def test_q1_ignored_only_worktree_is_removed_whole(tmp_path):
    main = make_project(tmp_path)
    wt = add_worktree(main, "b1")
    add_ignored_content(wt)

    status = git(wt, "status", "--porcelain").stdout
    assert status == ""  # ignored files print nothing

    r = git(main, "worktree", "remove", str(wt), check=False)
    assert r.returncode == 0, r.stderr
    assert not wt.exists()  # the whole folder, ignored content included
    assert not git(main, "worktree", "list", "--porcelain").stdout.count("/b1\n")


def test_q1_untracked_not_ignored_file_refuses(tmp_path):
    main = make_project(tmp_path)
    wt = add_worktree(main, "b1")
    add_ignored_content(wt)
    (wt / "stray.txt").write_text("x\n", encoding="utf-8")

    r = git(main, "worktree", "remove", str(wt), check=False)
    assert r.returncode != 0
    assert "untracked" in r.stderr or "modified" in r.stderr
    assert (wt / "stray.txt").exists() and (wt / ".venv").exists()


def test_q1_held_open_file(tmp_path):
    main = make_project(tmp_path)
    wt = add_worktree(main, "b1")
    add_ignored_content(wt)
    held = wt / ".venv" / "Lib" / "site-packages" / "pkg.py"
    admin = Path(git(wt, "rev-parse", "--absolute-git-dir").stdout.strip())

    probe = wt.with_name(wt.name + ".probe")
    with open(held, "rb"):
        # a pre-flight: a folder whose file is open cannot be renamed on Windows
        try:
            os.rename(wt, probe)
            os.rename(probe, wt)
            renamed = True
        except OSError:
            renamed = False
        r = git(main, "worktree", "remove", str(wt), check=False)
        left = sorted(str(p.relative_to(wt)).replace(os.sep, "/") for p in wt.rglob("*")) if wt.exists() else None
        listed = any(line.startswith("worktree ") and line.endswith("/b1")
                     for line in git(main, "worktree", "list", "--porcelain").stdout.splitlines())

    report = (f"renamed={renamed} rc={r.returncode} stderr={r.stderr.strip()!r} left={left} "
              f"listed={listed} admin_exists={admin.exists()}")
    print(report)
    if WIN:
        # The rename pre-flight sees the open file before git touches anything.
        assert not renamed, report
        # git stops at the first file it cannot delete, yet still drops its own
        # record: the folder is left behind, unknown to git, without its .git file.
        assert r.returncode != 0, report
        assert held.exists() and ".git" not in left, report
        assert not listed and not admin.exists(), report
    else:
        # POSIX renames and unlinks an open file: the removal finishes.
        assert renamed, report
        assert r.returncode == 0, report
        assert not wt.exists(), report


def test_q1_process_cwd_inside_blocks_rename(tmp_path):
    """A session still running in the worktree holds it, like an open file."""
    main = make_project(tmp_path)
    wt = add_worktree(main, "b1")
    marker = tmp_path / "started"
    proc = subprocess.Popen(
        [sys.executable, "-c", f"import time; open({str(marker)!r}, 'w').close(); time.sleep(30)"],
        cwd=wt)
    try:
        deadline = time.monotonic() + 20
        while not marker.exists() and time.monotonic() < deadline:
            time.sleep(0.1)
        assert marker.exists()
        try:
            os.rename(wt, wt.with_name("b1.probe"))
            os.rename(wt.with_name("b1.probe"), wt)
            renamed = True
        except OSError:
            renamed = False
    finally:
        proc.kill()
        proc.wait()
    assert renamed is not WIN


# Q2 ---------------------------------------------------------------------------

def squash_merge(main, branch, msg="squash"):
    git(main, "merge", "-q", "--squash", branch)
    git(main, "commit", "-q", "-m", msg)


def is_ancestor(root, a, b):
    return git(root, "merge-base", "--is-ancestor", a, b, check=False).returncode


def test_q2_cherry_after_squash_of_several_commits(tmp_path):
    main = make_project(tmp_path)
    wt = add_worktree(main, "b2")
    commit_file(wt, "a.txt", "a\n", "one")
    commit_file(wt, "b.txt", "b\n", "two")
    commit_file(wt, "a.txt", "a2\n", "three")
    squash_merge(main, "worktree-b2")

    cherry = git(main, "cherry", "main", "worktree-b2").stdout.split()
    # every commit of the branch shows as missing: cherry cannot see a squash
    assert cherry.count("+") == 3 and "-" not in cherry


def test_q2_cherry_after_squash_of_one_commit(tmp_path):
    main = make_project(tmp_path)
    wt = add_worktree(main, "b2")
    commit_file(wt, "a.txt", "a\n", "one")
    squash_merge(main, "worktree-b2")

    cherry = git(main, "cherry", "main", "worktree-b2").stdout.split()
    assert cherry == ["-", cherry[1]]  # one commit: same patch id, shown as present


def test_q2_merged_pr_head_ancestor_test(tmp_path):
    """The proposed test: local tip is the merged PR's head or an ancestor of it."""
    main = make_project(tmp_path)
    wt = add_worktree(main, "b2")
    commit_file(wt, "a.txt", "a\n", "one")
    commit_file(wt, "b.txt", "b\n", "two")
    commit_file(main, "m.txt", "m\n", "main moves on")
    git(wt, "merge", "-q", "-m", "merge main in", "main")  # a builder merges main in
    commit_file(wt, "c.txt", "c\n", "three")
    head = git(wt, "rev-parse", "HEAD").stdout.strip()
    squash_merge(main, "worktree-b2")

    # equal to the head
    assert is_ancestor(main, "worktree-b2", head) == 0
    # #215: local tip two commits behind the head
    git(wt, "reset", "-q", "--hard", "HEAD~2")
    assert is_ancestor(main, "worktree-b2", head) == 0
    # one commit the PR lacks
    commit_file(wt, "d.txt", "d\n", "after the PR")
    assert is_ancestor(main, "worktree-b2", head) == 1
    # a head object that is not local: git errors (128), so the test fails closed
    assert is_ancestor(main, "worktree-b2", "0123456789abcdef0123456789abcdef01234567") == 128


# Q3 ---------------------------------------------------------------------------

def test_q3_detached_worktree_cases(tmp_path):
    main = make_project(tmp_path)
    commit_file(main, "m.txt", "m\n", "on main")
    on_main = git(main, "rev-parse", "HEAD").stdout.strip()

    path = main / ".claude" / "worktrees" / "d1"
    git(main, "worktree", "add", "-q", "--detach", str(path), on_main)
    porcelain = git(main, "worktree", "list", "--porcelain").stdout
    blocks = [b for b in porcelain.split("\n\n") if b.strip()]
    block = [b for b in blocks if b.splitlines()[0].endswith("/d1")][0]
    assert "detached" in block and "branch " not in block
    assert is_ancestor(main, "HEAD", "main") == 0  # on main: removable

    commit_file(path, "x.txt", "x\n", "detached work")
    tip = git(path, "rev-parse", "HEAD").stdout.strip()
    assert is_ancestor(main, tip, "main") == 1  # its own commit: refused


# Q4 ---------------------------------------------------------------------------

def outside_sentinel(tmp_path):
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "keep.txt").write_text("keep\n", encoding="utf-8")
    return outside


def test_q4_git_worktree_remove_and_a_link_out(tmp_path):
    main = make_project(tmp_path)
    wt = add_worktree(main, "b4")
    add_ignored_content(wt)
    outside = outside_sentinel(tmp_path)
    link = wt / "builder-state" / "out"
    make_link(link, outside)
    assert is_link(link)
    assert git(wt, "status", "--porcelain").stdout == ""  # an ignored link is invisible to status

    r = git(main, "worktree", "remove", str(wt), check=False)
    version = git(main, "--version").stdout.strip()
    left = sorted(str(p.relative_to(wt)).replace(os.sep, "/") for p in wt.rglob("*")) if wt.exists() else None
    report = (f"{version} rc={r.returncode} stderr={r.stderr.strip()!r} left={left} "
              f"outside_exists={outside.exists()} keep_exists={(outside / 'keep.txt').exists()}")
    print(report)
    if WIN:
        # Git for Windows never removes it cleanly. Seen so far, by version: it
        # follows the junction and deletes what it points to, or it exits 0
        # and leaves the worktree folder behind.
        clean = not wt.exists() and (outside / "keep.txt").exists()
        assert not clean, report
    else:
        # git unlinks the symlink and does not descend: the target survives
        assert (outside / "keep.txt").exists(), report


def find_links(root):
    """Every symlink or junction under root, found without following any."""
    found, stack = [], [str(root)]
    while stack:
        with os.scandir(stack.pop()) as it:
            for entry in it:
                if is_link(entry.path):
                    found.append(entry.path)
                elif entry.is_dir(follow_symlinks=False):
                    stack.append(entry.path)
    return found


def test_q4_scan_finds_link_without_following(tmp_path):
    main = make_project(tmp_path)
    wt = add_worktree(main, "b4")
    add_ignored_content(wt)
    outside = outside_sentinel(tmp_path)
    (outside / "deep").mkdir()
    (outside / "deep" / "x.txt").write_text("x\n", encoding="utf-8")
    make_link(wt / ".venv" / "out", outside)

    links = find_links(wt)
    assert [os.path.basename(p) for p in links] == ["out"]
    assert (outside / "deep" / "x.txt").exists()


# Part 2: scripts/closeout.py ---------------------------------------------------

SCRIPT = (Path(__file__).resolve().parent.parent / "plugins" / "session-dispatch-managers-build-review"
          / "scripts" / "closeout.py")
_spec = importlib.util.spec_from_file_location("closeout", SCRIPT)
closeout = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(closeout)


@pytest.fixture
def proj(tmp_path, monkeypatch):
    """A main checkout with an origin, origin/HEAD set, and a stand-in gh."""
    for k, val in GIT_ENV.items():
        monkeypatch.setenv(k, val)
    main = make_project(tmp_path)
    origin = tmp_path / "origin.git"
    git(tmp_path, "clone", "-q", "--bare", str(main), str(origin))
    git(main, "remote", "add", "origin", str(origin))
    git(main, "fetch", "-q", "origin")
    git(main, "remote", "set-head", "origin", "main")
    fakebin = tmp_path / "fakebin"
    fakebin.mkdir()
    if WIN:
        (fakebin / "gh.cmd").write_text(
            '@echo off\r\nif defined FAKE_GH_RC exit /b %FAKE_GH_RC%\r\n'
            'if "%1"=="api" (\r\n  if defined FAKE_GH_LOGIN_RC exit /b %FAKE_GH_LOGIN_RC%\r\n'
            '  echo %FAKE_GH_LOGIN%\r\n  exit /b 0\r\n)\r\ntype "%FAKE_GH_JSON%"\r\n',
            encoding="utf-8")
    else:
        gh = fakebin / "gh"
        gh.write_text('#!/bin/sh\n[ -n "$FAKE_GH_RC" ] && exit "$FAKE_GH_RC"\n'
                      'if [ "$1" = api ]; then\n  [ -n "$FAKE_GH_LOGIN_RC" ] && exit "$FAKE_GH_LOGIN_RC"\n'
                      '  echo "$FAKE_GH_LOGIN"\n  exit 0\nfi\ncat "$FAKE_GH_JSON"\n',
                      encoding="utf-8")
        gh.chmod(0o755)
    monkeypatch.setenv("PATH", str(fakebin) + os.pathsep + os.environ["PATH"])
    monkeypatch.delenv("FAKE_GH_RC", raising=False)
    monkeypatch.delenv("FAKE_GH_LOGIN_RC", raising=False)
    monkeypatch.setenv("FAKE_GH_LOGIN", "me")
    prs_file = tmp_path / "prs.json"
    monkeypatch.setenv("FAKE_GH_JSON", str(prs_file))

    class P:
        pass
    p = P()
    p.main, p.tmp, p.root = main, tmp_path, main / ".claude" / "worktrees"
    p.prs = []

    def set_prs(prs):
        p.prs = [{"state": "MERGED", "baseRefName": "main", "author": {"login": "me"}, **x}
                 for x in prs]
        prs_file.write_text(json.dumps(p.prs), encoding="utf-8")
    p.set_prs = set_prs
    set_prs([])
    return p


def builder(p, name, commits=2):
    wt = add_worktree(p.main, name)
    for i in range(commits):
        commit_file(wt, f"{name}-{i}.txt", f"{i}\n", f"{name} {i}")
    add_ignored_content(wt)
    return wt, git(wt, "rev-parse", "HEAD").stdout.strip()


def squash(p, branch):
    squash_merge(p.main, branch)
    git(p.main, "push", "-q", "origin", "main")
    git(p.main, "fetch", "-q", "origin")


def merged_builder(p, name, number=7, commits=2):
    wt, tip = builder(p, name, commits)
    squash(p, f"worktree-{name}")
    p.set_prs(p.prs + [{"number": number, "headRefName": f"worktree-{name}", "headRefOid": tip}])
    return wt, tip


def run_closeout(capsys, *args):
    code = closeout.main([str(a) for a in args])
    return code, capsys.readouterr().out


def has_branch(p, b):
    return git(p.main, "rev-parse", "--verify", "--quiet", f"refs/heads/{b}", check=False).returncode == 0


def snapshot(p):
    tree = sorted(str(x) for x in p.root.rglob("*")) if p.root.exists() else []
    return (git(p.main, "worktree", "list", "--porcelain").stdout,
            git(p.main, "branch", "--list").stdout, tree)


def test_removes_merged_clean_worktree(proj, capsys):
    wt, _ = merged_builder(proj, "b1")
    code, out = run_closeout(capsys, proj.main, "b1", "--apply")
    assert code == 0, out
    assert out.splitlines()[0].startswith("closeout: git version")
    assert "b1: removed (merged, PR #7)" in out
    assert "branch worktree-b1 deleted" in out
    assert not wt.exists() and not has_branch(proj, "worktree-b1")


def test_dry_run_changes_nothing(proj, capsys):
    merged_builder(proj, "b1")
    before = snapshot(proj)
    code, out = run_closeout(capsys, proj.main, "b1")
    assert code == 0, out
    assert "b1: would remove (merged, PR #7)" in out
    assert "would delete branch worktree-b1" in out
    assert ("in-use check runs at apply time" in out) is WIN
    assert snapshot(proj) == before


def test_refuses_unmerged_branch(proj, capsys):
    wt, _ = builder(proj, "b1")
    code, out = run_closeout(capsys, proj.main, "b1", "--apply")
    assert code == 1
    assert "b1: refused: commits and no merged or open PR" in out
    assert "refused, for the owner queue:" in out
    assert wt.exists() and has_branch(proj, "worktree-b1")


def test_refuses_commits_after_merged_pr(proj, capsys):
    wt, _ = merged_builder(proj, "b1")
    commit_file(wt, "late.txt", "late\n", "after the PR")
    code, out = run_closeout(capsys, proj.main, "b1", "--apply")
    assert code == 1 and "commits after merged PR #7" in out and wt.exists()


def test_refuses_tracked_change(proj, capsys):
    wt, _ = merged_builder(proj, "b1")
    (wt / "b1-0.txt").write_text("changed\n", encoding="utf-8")
    code, out = run_closeout(capsys, proj.main, "b1", "--apply")
    assert code == 1 and "uncommitted: 1 line(s)" in out and "b1-0.txt" in out
    assert wt.exists()


def test_refuses_untracked_file_not_ignored(proj, capsys):
    wt, _ = merged_builder(proj, "b1")
    (wt / "stray.txt").write_text("x\n", encoding="utf-8")
    code, out = run_closeout(capsys, proj.main, "b1", "--apply")
    assert code == 1 and "uncommitted" in out and "stray.txt" in out
    assert wt.exists()


def test_refuses_locked(proj, capsys):
    wt, _ = merged_builder(proj, "b1")
    git(proj.main, "worktree", "lock", "--reason", "kept", str(wt))
    code, out = run_closeout(capsys, proj.main, "b1", "--apply")
    assert code == 1 and "locked: kept" in out and wt.exists()


@pytest.mark.parametrize("name", ["..", "../x", "a/b", "B1", "-x"])
def test_refuses_path_outside_the_folder(proj, capsys, name):
    code, out = run_closeout(capsys, proj.main, name, "--apply")
    assert code == 2


def test_never_acts_on_a_worktree_outside_the_folder(proj, capsys):
    elsewhere = proj.tmp / "elsewhere"
    git(proj.main, "worktree", "add", "-q", "-b", "worktree-b5", str(elsewhere))
    code, out = run_closeout(capsys, proj.main, "b5", "--apply")
    assert code == 1 and "no worktree of that name" in out and elsewhere.exists()
    code, out = run_closeout(capsys, proj.main, "--list")
    assert "elsewhere: outside" in out and "never acted on" in out
    assert "outside the folder 1" in out.rstrip().splitlines()[-2]
    assert elsewhere.exists()


def test_refuses_folder_git_does_not_know(proj, capsys):
    ghost = proj.root / "ghost"
    ghost.mkdir(parents=True)
    (ghost / "f.txt").write_text("x\n", encoding="utf-8")
    code, out = run_closeout(capsys, proj.main, "ghost", "--apply")
    assert code == 1 and "unknown to git: listed, never removed" in out
    assert (ghost / "f.txt").exists()


def test_refuses_folder_link_out(proj, capsys):
    wt, _ = merged_builder(proj, "b1")
    outside = outside_sentinel(proj.tmp)
    make_link(wt / "builder-state" / "out", outside)
    code, out = run_closeout(capsys, proj.main, "b1", "--apply")
    assert code == 1 and "folder link" in out and "points out to" in out
    assert str(outside) in out or os.path.realpath(outside) in out
    assert wt.exists() and (outside / "keep.txt").exists()


def test_folder_link_inside_passes_the_scan(proj, capsys):
    wt, _ = merged_builder(proj, "b1")
    make_link(wt / "builder-state" / "in", wt / ".venv")
    code, out = run_closeout(capsys, proj.main, "b1")
    assert code == 0 and "b1: would remove" in out, out


def test_file_link_out_is_removed_as_a_link(proj, capsys):
    wt, _ = merged_builder(proj, "b1")
    outside = outside_sentinel(proj.tmp)
    try:
        os.symlink(outside / "keep.txt", wt / "builder-state" / "f-link")
    except OSError as e:
        pytest.skip(f"this platform cannot make a file symlink here: {e}")
    code, out = run_closeout(capsys, proj.main, "b1", "--apply")
    assert code == 0, out
    assert "b1: removed" in out and not wt.exists()
    assert (outside / "keep.txt").read_text(encoding="utf-8") == "keep\n"


def test_refuses_dangling_link(proj, capsys):
    wt, _ = merged_builder(proj, "b1")
    gone = proj.tmp / "gone"
    gone.mkdir()
    make_link(wt / "builder-state" / "dead", gone)
    gone.rmdir()
    code, out = run_closeout(capsys, proj.main, "b1", "--apply")
    assert code == 1 and "cannot be resolved" in out and wt.exists()


def test_refuses_planted_git_file_and_runs_nothing_from_it(proj, capsys):
    """A builder's .git file that names a repository of its own is never followed."""
    wt, _ = merged_builder(proj, "b1")
    evil = wt / "builder-state" / "evil"
    git(proj.tmp, "init", "-q", "--bare", str(evil))
    marker = proj.tmp / "ran.txt"
    git(evil, "config", "core.fsmonitor", f"echo ran > '{marker.as_posix()}'")
    with open(wt / ".git", "r+", encoding="utf-8") as f:  # r+: Windows refuses "w" on a hidden file
        f.write(f"gitdir: {evil.as_posix()}\n")
        f.truncate()
    for args in (("b1", "--apply"), ("--list",)):
        code, out = run_closeout(capsys, proj.main, *args)
        assert "does not point to the main checkout's worktree record" in out, out
    assert not marker.exists()
    assert wt.exists() and has_branch(proj, "worktree-b1")


def test_refuses_top_folder_that_is_a_link(proj, capsys):
    wt, _ = merged_builder(proj, "b1")
    moved = proj.tmp / "moved-b1"
    os.rename(wt, moved)
    make_link(wt, moved)
    code, out = run_closeout(capsys, proj.main, "b1", "--apply")
    assert code == 1 and "top folder is a link" in out
    assert (moved / "b1-0.txt").exists()


@pytest.mark.skipif(not WIN, reason="an open file blocks a delete only on Windows")
def test_refuses_in_use_and_deletes_nothing(proj, capsys):
    wt, _ = merged_builder(proj, "b1")
    held = wt / ".venv" / "pyvenv.cfg"
    with open(held, "rb"):
        code, out = run_closeout(capsys, proj.main, "b1", "--apply")
    assert code == 1 and "in use" in out and "Close any terminal" in out
    assert (wt / "b1-0.txt").exists() and (wt / ".git").exists() and has_branch(proj, "worktree-b1")


def test_in_use_check_refuses_when_sibling_exists(tmp_path):
    wt = tmp_path / "b1"
    wt.mkdir()
    (tmp_path / ("b1" + closeout.INUSE_SUFFIX)).mkdir()
    ok, msg, fatal = closeout.in_use_check(str(wt))
    assert not ok and not fatal and "already exists" in msg and wt.exists()


def test_in_use_check_rename_back_fails(tmp_path, monkeypatch):
    wt = tmp_path / "b1"
    wt.mkdir()
    real, calls = os.rename, []

    def rename(a, b):
        calls.append((a, b))
        if len(calls) > 1:
            raise OSError("held")
        real(a, b)
    monkeypatch.setattr(closeout.os, "rename", rename)
    monkeypatch.setattr(closeout.time, "sleep", lambda s: None)
    ok, msg, fatal = closeout.in_use_check(str(wt))
    monkeypatch.undo()
    sibling = str(wt) + closeout.INUSE_SUFFIX
    assert not ok and fatal and len(calls) == 6
    assert "Rename" in msg and sibling in msg and "Nothing was deleted" in msg
    assert os.path.isdir(sibling) and not wt.exists()


def test_git_reports_success_but_leaves_the_folder(proj, capsys, monkeypatch):
    wt, _ = merged_builder(proj, "b1")
    real = closeout.git

    def fake(cwd, *args):
        if args[:2] == ("worktree", "remove"):
            return 0, "", ""
        return real(cwd, *args)
    monkeypatch.setattr(closeout, "git", fake)
    code, out = run_closeout(capsys, proj.main, "b1", "--apply")
    assert code == 3
    assert "removal did not finish (git exit 0)" in out and "git still lists it" in out
    assert "left:" in out and "b1: removed" not in out
    assert has_branch(proj, "worktree-b1")


def test_merged_pr_head_not_local_is_unknown(proj, capsys):
    wt, _ = builder(proj, "b1")
    proj.set_prs([{"number": 9, "headRefName": "worktree-b1", "headRefOid": "ab" * 20}])
    code, out = run_closeout(capsys, proj.main, "b1", "--apply")
    assert code == 1
    assert "unknown: PR #9 head not local" in out
    assert f"git -C {os.path.abspath(proj.main)} fetch origin pull/9/head" in out
    assert wt.exists()


def test_local_tip_behind_merged_head_215(proj, capsys):
    wt, tip = merged_builder(proj, "b1", commits=3)
    git(wt, "reset", "-q", "--hard", "HEAD~2")
    code, out = run_closeout(capsys, proj.main, "b1", "--apply")
    assert code == 0 and "b1: removed (merged, PR #7)" in out, out


def test_no_commit_of_its_own_is_removable(proj, capsys):
    wt = add_worktree(proj.main, "b1")
    add_ignored_content(wt)
    code, out = run_closeout(capsys, proj.main, "b1", "--apply")
    assert code == 0 and "b1: removed (no commit of its own" in out, out
    assert not wt.exists() and not has_branch(proj, "worktree-b1")


def test_detached_worktrees(proj, capsys):
    on_main = git(proj.main, "rev-parse", "HEAD").stdout.strip()
    d1 = proj.root / "d1"
    git(proj.main, "worktree", "add", "-q", "--detach", str(d1), on_main)
    d2 = proj.root / "d2"
    git(proj.main, "worktree", "add", "-q", "--detach", str(d2), on_main)
    commit_file(d2, "x.txt", "x\n", "detached work")
    d3 = proj.root / "d3"
    git(proj.main, "worktree", "add", "-q", "--detach", str(d3), on_main)
    commit_file(d3, "y.txt", "y\n", "detached PR head")
    head3 = git(d3, "rev-parse", "HEAD").stdout.strip()
    proj.set_prs([{"number": 11, "headRefName": "other", "headRefOid": head3}])

    code, out = run_closeout(capsys, proj.main, "d1", "--apply")
    assert code == 0 and "d1: removed (no commit of its own" in out
    code, out = run_closeout(capsys, proj.main, "d2", "--apply")
    assert code == 1 and "detached at" in out and d2.exists()
    code, out = run_closeout(capsys, proj.main, "d3", "--apply")
    assert code == 0 and "d3: removed (merged, PR #11)" in out


def test_gh_failure_removes_nothing(proj, capsys, monkeypatch):
    wt = add_worktree(proj.main, "b1")  # no commit of its own: would pass without gh
    monkeypatch.setenv("FAKE_GH_RC", "1")
    code, out = run_closeout(capsys, proj.main, "b1", "--apply")
    assert code == 1 and "unknown: gh failed" in out and wt.exists()


def test_pr_list_at_the_limit_says_it_may_be_cut(proj, capsys, monkeypatch):
    wt, _ = builder(proj, "b1")
    monkeypatch.setattr(closeout, "PR_LIMIT", 1)
    proj.set_prs([{"number": 1, "headRefName": "other", "headRefOid": "cd" * 20}])
    code, out = run_closeout(capsys, proj.main, "b1")
    assert code == 1 and "commits and no merged or open PR (the PR list stopped at 1 and may be cut)" in out


def test_main_checkout_in_another_case_and_slash(proj, capsys):
    wt, _ = merged_builder(proj, "b1")
    arg = str(proj.main)
    arg = arg.replace("\\", "/").upper() if WIN else arg + "/"
    code, out = run_closeout(capsys, arg, "b1", "--apply")
    assert code == 0 and "b1: removed" in out, out
    assert not wt.exists()


def test_extra_branches(proj, capsys):
    wt, _ = merged_builder(proj, "b1")
    git(wt, "branch", "feat-merged")
    git(wt, "branch", "feat-open", "HEAD")
    commit_file(wt, "z.txt", "z\n", "more")  # moves worktree-b1 only
    git(wt, "branch", "-f", "feat-open", "HEAD")
    git(wt, "reset", "-q", "--hard", "HEAD~1")
    code, out = run_closeout(capsys, proj.main, "b1", "--apply", "--branch", "feat-merged",
                             "--branch", "feat-open")
    assert "b1: removed" in out
    assert "branch feat-merged deleted (merged, PR #7)" in out
    assert "kept: branch feat-open" in out and code == 1
    assert not has_branch(proj, "feat-merged") and has_branch(proj, "feat-open")


def merged_state_worktree(proj, name="st", number=9):
    wt = add_worktree(proj.main, name, "state/planner")
    commit_file(wt, "PLANNER.md", "x\n", "state")
    tip = git(wt, "rev-parse", "HEAD").stdout.strip()
    squash(proj, "state/planner")
    proj.set_prs([{"number": number, "headRefName": "state/planner", "headRefOid": tip}])
    return wt


def test_state_worktree_refused_by_name(proj, capsys):
    wt = merged_state_worktree(proj)
    for extra in ((), ("--apply",)):
        code, out = run_closeout(capsys, proj.main, "st", *extra)
        assert code == 1, out
        assert "st: refused: state branch state/planner" in out
        assert wt.exists() and has_branch(proj, "state/planner")


def test_state_worktree_refused_in_list(proj, capsys):
    wt = merged_state_worktree(proj)
    code, out = run_closeout(capsys, proj.main, "--list")
    assert "st: refused: state branch state/planner" in out
    assert "would remove" not in out and wt.exists()


def test_state_branch_named_with_branch_is_kept(proj, capsys):
    wt, _ = merged_builder(proj, "b1")
    git(wt, "branch", "state/planner")
    for extra in ((), ("--apply",)):
        code, out = run_closeout(capsys, proj.main, "b1", *extra, "--branch", "state/planner")
        assert "kept: branch state/planner" in out and "state branch" in out
    assert has_branch(proj, "state/planner") and not has_branch(proj, "worktree-b1")


def test_list_mode(proj, capsys):
    merged_builder(proj, "m1", number=1)
    w2 = add_worktree(proj.main, "e1")  # no commit of its own
    builder(proj, "u1")
    proj.set_prs(proj.prs + [{"number": 3, "headRefName": "worktree-u1", "headRefOid": "ef" * 20}])
    dirty, _ = merged_builder(proj, "m2", number=2)
    (dirty / "stray.txt").write_text("x\n", encoding="utf-8")
    ghost = proj.root / "ghost"
    ghost.mkdir()
    outside = outside_sentinel(proj.tmp)
    make_link(ghost / "out", outside)
    (proj.root / ("e1" + closeout.INUSE_SUFFIX)).mkdir()
    gone = add_worktree(proj.main, "g1")
    shutil.rmtree(gone)

    before = snapshot(proj)
    code, out = run_closeout(capsys, proj.main, "--list")
    assert code == 0, out
    assert "m1: would remove (merged, PR #1)" in out
    assert "e1: would remove (no commit of its own" in out
    assert "u1: refused: unknown: PR #3 head not local" in out
    assert "m2: refused: uncommitted" in out
    assert "ghost: unknown to git: listed, never removed; folder link" in out
    assert f"e1{closeout.INUSE_SUFFIX}: an interrupted in-use check of e1" in out
    assert "g1: refused: git record only: the folder is gone" in out
    assert out.rstrip().splitlines()[-2] == (
        "count of worktrees: merged and still there 2; no commit of its own 1; unknown 1; "
        "open PR 0; locked 0; no readable HEAD 0; refused for another reason 1; "
        "outside the folder 0")
    assert out.rstrip().splitlines()[-1] == NO_LOOSE
    assert snapshot(proj) == before and w2.exists()


def test_list_takes_no_builder(proj, capsys):
    code, out = run_closeout(capsys, proj.main, "b1", "--list")
    assert code == 2


def test_refuses_a_linked_worktree_as_main(proj, capsys):
    wt, _ = merged_builder(proj, "b1")
    code, out = run_closeout(capsys, wt, "b1")
    assert code == 2 and "not the main checkout" in out


# Second amendment (points 16 to 20) ------------------------------------------

def flagged_with_empty_diff(p, name):
    """A merged worktree whose file git status flags while git diff shows nothing.

    Under core.autocrlf a file checked out with CRLF and rewritten with LF has
    the same content to git, the way tools/build_catalog.py leaves CATALOG.md.
    Returns (worktree, path) or skips where no git shows the flag.
    """
    git(p.main, "config", "core.autocrlf", "true")
    commit_file(p.main, "cat.md", "a\nb\n", "a catalog")
    git(p.main, "push", "-q", "origin", "main")
    git(p.main, "fetch", "-q", "origin")
    wt, _ = merged_builder(p, name)
    (wt / "cat.md").write_bytes(b"a\nb\n")
    status = git(wt, "status", "--porcelain").stdout
    diff = git(wt, "diff", "--quiet", "--", "cat.md", check=False).returncode
    if " M cat.md" not in status or diff != 0:
        pytest.skip(f"this git shows no flag with an empty diff here (status={status!r}, diff rc={diff})")
    return wt


def test_restores_flagged_file_with_empty_diff_then_removes(proj, capsys):
    wt = flagged_with_empty_diff(proj, "b1")
    code, out = run_closeout(capsys, proj.main, "b1")
    assert code == 0 and "after restoring, as lines with no content: cat.md" in out, out
    code, out = run_closeout(capsys, proj.main, "b1", "--apply")
    assert code == 0, out
    assert "b1: restored cat.md (no content)" in out and "b1: removed" in out
    assert not wt.exists()


def test_restores_deleted_tracked_file_then_removes(proj, capsys):
    wt, _ = merged_builder(proj, "b1")
    (wt / "b1-0.txt").unlink()
    code, out = run_closeout(capsys, proj.main, "--list")
    assert "b1: would remove (merged, PR #7); after restoring, as lines with no content: b1-0.txt" in out
    code, out = run_closeout(capsys, proj.main, "b1", "--apply")
    assert code == 0, out
    assert "b1: restored b1-0.txt (no content)" in out and "b1: removed" in out
    assert not wt.exists()


def test_modified_file_with_real_diff_refuses(proj, capsys):
    wt, _ = merged_builder(proj, "b1")
    (wt / "b1-0.txt").write_text("other\n", encoding="utf-8")
    code, out = run_closeout(capsys, proj.main, "b1", "--apply")
    assert code == 1 and "uncommitted: 1 line(s) of git status:  M b1-0.txt" in out
    assert (wt / "b1-0.txt").read_text(encoding="utf-8") == "other\n"


def test_staged_deletion_refuses(proj, capsys):
    wt, _ = merged_builder(proj, "b1")
    git(wt, "rm", "-q", "b1-0.txt")
    code, out = run_closeout(capsys, proj.main, "b1", "--apply")
    assert code == 1 and "D  b1-0.txt" in out and wt.exists()


def test_status_still_not_empty_after_restore_refuses(proj, capsys, monkeypatch):
    wt, _ = merged_builder(proj, "b1")
    (wt / "b1-0.txt").unlink()
    real = closeout.wt_git

    def fake(path, record, *args):
        if "restore" in args:
            return 0, "", ""  # a restore that changes nothing
        return real(path, record, *args)
    monkeypatch.setattr(closeout, "wt_git", fake)
    code, out = run_closeout(capsys, proj.main, "b1", "--apply")
    assert code == 1
    assert "restored b1-0.txt; git status still prints: no-content line still there: b1-0.txt" in out
    assert "nothing removed" in out and wt.exists() and has_branch(proj, "worktree-b1")


def test_no_readable_head_is_its_own_verdict(proj, capsys):
    wt, _ = merged_builder(proj, "b1")
    admin = Path(git(wt, "rev-parse", "--absolute-git-dir").stdout.strip())
    # the shape of a damaged record (#250, issuecomment-7132907231): no HEAD,
    # commondir or index; both links between record and worktree stay sound
    for name in ("HEAD", "commondir", "index"):
        (admin / name).unlink()
    assert (admin / "gitdir").exists() and (wt / ".git").exists()
    block = [b for b in git(proj.main, "worktree", "list", "--porcelain").stdout.split("\n\n")
             if b.strip() and b.strip().splitlines()[0].endswith("/b1")][0]
    assert "HEAD 0000000000" in block and "detached" in block
    code, out = run_closeout(capsys, proj.main, "b1", "--apply")
    assert code == 1 and "b1: refused: no readable HEAD: git cannot read" in out, out
    assert ".git" not in out.split("b1: refused:")[1].splitlines()[0]
    assert "detached at" not in out
    assert wt.exists()
    code, out = run_closeout(capsys, proj.main, "--list")
    assert "no readable HEAD 1" in out.rstrip().splitlines()[-2]


def test_lock_reason_printed_and_counted_as_locked(proj, capsys):
    wt = add_worktree(proj.main, "b1")  # no commit of its own, but locked
    git(proj.main, "worktree", "lock", "--reason", "claude session 1234 pid 99", str(wt))
    code, out = run_closeout(capsys, proj.main, "--list")
    assert "locked: claude session 1234 pid 99" in out
    last = out.rstrip().splitlines()[-2]
    assert "locked 1" in last and "no commit of its own 0" in last
    assert "locked" in git(proj.main, "worktree", "list", "--porcelain").stdout  # never unlocked


def test_open_pr_is_its_own_verdict(proj, capsys):
    wt, tip = builder(proj, "b1")
    proj.set_prs([{"number": 21, "headRefName": "worktree-b1", "headRefOid": tip, "state": "OPEN"}])
    code, out = run_closeout(capsys, proj.main, "b1", "--apply")
    assert code == 1 and "b1: refused: open PR: PR #21 is open" in out and wt.exists()
    code, out = run_closeout(capsys, proj.main, "--list")
    assert "open PR 1" in out.rstrip().splitlines()[-2]


# Code review round 1 (F1, F2, F5, F6) ----------------------------------------

def test_pr_merged_into_another_base_is_not_merged(proj, capsys):
    """F1: a stacked PR merged into a side branch never reached the main branch."""
    wt, tip = builder(proj, "b1")
    proj.set_prs([{"number": 31, "headRefName": "worktree-b1", "headRefOid": tip,
                   "baseRefName": "feature-a"}])
    code, out = run_closeout(capsys, proj.main, "b1", "--apply")
    assert code == 1 and "b1: refused: commits and no merged or open PR" in out
    assert wt.exists() and has_branch(proj, "worktree-b1")


def test_untracked_file_seen_whatever_status_config(proj, capsys):
    """F2: status.showUntrackedFiles=no in the owner's config hides nothing."""
    wt, _ = merged_builder(proj, "b1")
    git(proj.main, "config", "status.showUntrackedFiles", "no")
    (wt / "stray.txt").write_text("x\n", encoding="utf-8")
    assert git(wt, "status", "--porcelain").stdout == ""  # plain git status is blind here
    code, out = run_closeout(capsys, proj.main, "b1", "--apply")
    assert code == 1 and "?? stray.txt" in out and (wt / "stray.txt").exists()


def test_relative_record_gitdir_is_read_from_the_record(proj, capsys):
    """F5: a record whose gitdir is relative (git 2.48 relative links) still checks."""
    wt, _ = merged_builder(proj, "b1")
    admin = Path(git(wt, "rev-parse", "--absolute-git-dir").stdout.strip())
    rel = os.path.relpath(wt / ".git", admin).replace(os.sep, "/")
    (admin / "gitdir").write_text(rel + "\n", encoding="utf-8")
    code, out = run_closeout(capsys, proj.main, "b1")
    assert code == 0 and "b1: would remove" in out, out


def test_extra_branch_checked_out_elsewhere_is_kept(proj, capsys):
    """F6: an extra --branch checked out in another worktree is never deleted."""
    merged_builder(proj, "b1")
    other = add_worktree(proj.main, "b2", branch="feat-x")
    code, out = run_closeout(capsys, proj.main, "b1", "--apply", "--branch", "feat-x")
    assert "b1: removed" in out
    assert "kept: branch feat-x is checked out in a worktree" in out and code == 1
    assert has_branch(proj, "feat-x") and other.exists()


def test_failed_git_read_refuses_with_its_reason(proj, capsys, monkeypatch):
    """F6, point 17: a git read that fails is a refusal with that reason, never a guess."""
    wt = add_worktree(proj.main, "b1")  # would pass as no commit of its own
    real = closeout.git

    def fake(cwd, *args):
        if args[:1] == ("merge-base",):
            return 128, "", "fatal: broken"
        return real(cwd, *args)
    monkeypatch.setattr(closeout, "git", fake)
    code, out = run_closeout(capsys, proj.main, "b1", "--apply")
    assert code == 1 and "git merge-base failed" in out and "fatal: broken" in out
    assert wt.exists()


def test_refuses_without_origin_head(proj, capsys):
    merged_builder(proj, "b1")
    git(proj.main, "remote", "set-head", "origin", "--delete")
    code, out = run_closeout(capsys, proj.main, "b1", "--apply")
    assert code == 2 and "cannot tell the main branch" in out


# A stale session lock (#360) ------------------------------------------------

def dead_pid():
    """The id of a process that has finished, read as gone by the script's own check."""
    for _ in range(5):
        child = subprocess.Popen([sys.executable, "-c", "pass"])
        child.wait()
        if closeout.process_state(child.pid)[0] == closeout.GONE:
            return child.pid
    pytest.fail("no finished process id reads as gone")


@pytest.fixture
def live_child():
    """A running process that is not a Claude session: a reused process id."""
    child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(120)"])
    yield child.pid
    child.kill()
    child.wait()


def lock(p, wt, reason=None):
    extra = ["--reason", reason] if reason is not None else []
    git(p.main, "worktree", "lock", *extra, str(wt))


def lock_line(p, name):
    """The worktree's `locked` line in the porcelain list, or None."""
    for block in git(p.main, "worktree", "list", "--porcelain").stdout.split("\n\n"):
        lines = block.strip().splitlines()
        if lines and lines[0].endswith("/" + name):
            return next((x for x in lines if x == "locked" or x.startswith("locked ")), None)
    raise AssertionError(f"{name} is not listed")


def test_process_state_answers():
    assert closeout.process_state(os.getpid()) == (closeout.RUNNING, "")
    assert closeout.process_state(dead_pid()) == (closeout.GONE, "")
    for pid in (0, -1, closeout.PID_MAX + 1):
        state, why = closeout.process_state(pid)
        assert state is None and "not a process id" in why


@pytest.mark.skipif(WIN, reason="the POSIX check")
def test_posix_check_never_reads_gone_when_unsure(monkeypatch):
    def denied(pid, sig):
        raise PermissionError(1, "Operation not permitted")
    monkeypatch.setattr(closeout.os, "kill", denied)
    assert closeout.process_state(1234)[0] == closeout.RUNNING

    def broken(pid, sig):
        raise OSError(22, "Invalid argument")
    monkeypatch.setattr(closeout.os, "kill", broken)
    state, why = closeout.process_state(1234)
    assert state is None and "os.kill failed" in why

    def too_big(pid, sig):
        raise OverflowError("signed integer is greater than maximum")
    monkeypatch.setattr(closeout.os, "kill", too_big)
    state, why = closeout.process_state(1234)
    assert state is None and "os.kill failed" in why


@pytest.mark.parametrize("platform", ["cygwin", "msys", "freebsd13"])
def test_other_platform_cannot_tell(monkeypatch, platform):
    """F1 of the review: a Cygwin or MSYS2 os.kill reads its own pid table, not the system's."""
    def no_such(pid, sig):
        raise ProcessLookupError(3, "No such process")
    monkeypatch.setattr(closeout, "WIN", False)
    monkeypatch.setattr(closeout.sys, "platform", platform)
    monkeypatch.setattr(closeout.os, "kill", no_such)
    state, why = closeout.process_state(1234)
    assert state is None and f"no process check on {platform}" in why


def test_porcelain_splits_on_newline_only():
    """F2 of the review: a U+2028 in a lock reason does not end the line."""
    text = "worktree /x/b1\nHEAD " + "a" * 40 + "\nlocked claude session b1 (pid 5) more\n"
    wt = closeout.parse_worktrees(text)[0]
    assert wt["locked"] == "claude session b1 (pid 5) more"
    assert closeout.session_lock_pid(wt["locked"], "b1") is None


@pytest.mark.skipif(not WIN, reason="the Windows check")
def test_windows_check_never_reads_gone_when_unsure(monkeypatch):
    def no_dll():
        raise OSError("no kernel32")
    monkeypatch.setattr(closeout, "_kernel32", no_dll)
    state, why = closeout.process_state(1234)
    assert state is None and "kernel32 cannot be loaded" in why

    class K32:
        handle = 0
        wait = closeout.WAIT_OBJECT_0

        def OpenProcess(self, access, inherit, pid):
            return self.handle

        def WaitForSingleObject(self, handle, ms):
            return self.wait

        def CloseHandle(self, handle):
            return 1
    k32 = K32()
    monkeypatch.setattr(closeout, "_kernel32", lambda: k32)
    monkeypatch.setattr(closeout.ctypes, "get_last_error", lambda: 6)  # ERROR_INVALID_HANDLE
    state, why = closeout.process_state(1234)
    assert state is None and "Windows error 6" in why
    monkeypatch.setattr(closeout.ctypes, "get_last_error", lambda: closeout.ERROR_ACCESS_DENIED)
    assert closeout.process_state(1234)[0] == closeout.RUNNING
    monkeypatch.setattr(closeout.ctypes, "get_last_error", lambda: closeout.ERROR_INVALID_PARAMETER)
    assert closeout.process_state(1234) == (closeout.GONE, "")
    k32.handle, k32.wait = 99, 0xFFFFFFFF  # WAIT_FAILED
    state, why = closeout.process_state(1234)
    assert state is None and "WaitForSingleObject returned" in why
    k32.wait = closeout.WAIT_TIMEOUT
    assert closeout.process_state(1234)[0] == closeout.RUNNING


def test_stale_session_lock_is_released_and_removed(proj, capsys):
    wt, _ = merged_builder(proj, "b1")
    pid = dead_pid()
    lock(proj, wt, f"claude session b1 (pid {pid})")
    code, out = run_closeout(capsys, proj.main, "b1", "--apply")
    assert code == 0, out
    assert f"b1: released a stale session lock (pid {pid})" in out
    assert "b1: removed (merged, PR #7)" in out and "branch worktree-b1 deleted" in out
    assert not wt.exists() and not has_branch(proj, "worktree-b1")


def test_stale_session_lock_dry_run_changes_nothing(proj, capsys):
    wt, _ = merged_builder(proj, "b1")
    pid = dead_pid()
    lock(proj, wt, f"claude session b1 (pid {pid})")
    before = snapshot(proj)
    code, out = run_closeout(capsys, proj.main, "b1")
    assert code == 0, out
    assert f"b1: would release a stale session lock (pid {pid}), then remove (merged, PR #7)" in out
    assert snapshot(proj) == before
    assert lock_line(proj, "b1") == f"locked claude session b1 (pid {pid})"


def test_session_process_alive_refuses(proj, capsys):
    wt, _ = merged_builder(proj, "b1")
    lock(proj, wt, f"claude session b1 (pid {os.getpid()})")
    code, out = run_closeout(capsys, proj.main, "b1", "--apply")
    assert code == 1
    assert f"locked: claude session b1 (pid {os.getpid()}): the session's process is still running" in out
    assert wt.exists() and lock_line(proj, "b1") is not None


def test_reused_process_id_refuses(proj, capsys, live_child):
    """A live process that is not a Claude session holds the id: it reads as alive."""
    wt, _ = merged_builder(proj, "b1")
    lock(proj, wt, f"claude session b1 (pid {live_child})")
    code, out = run_closeout(capsys, proj.main, "b1", "--apply")
    assert code == 1 and "the session's process is still running" in out
    assert wt.exists() and lock_line(proj, "b1") is not None


def test_session_lock_of_another_builder_refuses(proj, capsys):
    wt, _ = merged_builder(proj, "b1")
    pid = dead_pid()
    lock(proj, wt, f"claude session b2 (pid {pid})")
    code, out = run_closeout(capsys, proj.main, "b1", "--apply")
    assert code == 1 and f"b1: refused: locked: claude session b2 (pid {pid})" in out
    assert "stale" not in out
    assert wt.exists() and lock_line(proj, "b1") is not None


@pytest.mark.parametrize("form", [
    "claude session b1 (pid {pid}) and more",
    "claude session b1 (pid {pid}).",
    "x claude session b1 (pid {pid})",
    "claude session b1 (pid {pid}x)",
    "claude session b1 (pid )",
    "claude session b1",
    None,
])
def test_other_lock_reasons_refuse(proj, capsys, form):
    wt, _ = merged_builder(proj, "b1")
    reason = form.format(pid=dead_pid()) if form else None
    lock(proj, wt, reason)
    code, out = run_closeout(capsys, proj.main, "b1", "--apply")
    assert code == 1
    assert f"b1: refused: locked: {reason or 'no reason given'}" in out
    assert "stale" not in out
    assert wt.exists() and lock_line(proj, "b1") is not None


def test_process_check_that_cannot_tell_refuses(proj, capsys, monkeypatch):
    wt, _ = merged_builder(proj, "b1")
    lock(proj, wt, "claude session b1 (pid 4242)")
    monkeypatch.setattr(closeout, "process_state", lambda pid: (None, "the check timed out"))
    code, out = run_closeout(capsys, proj.main, "b1", "--apply")
    assert code == 1
    assert ("locked: claude session b1 (pid 4242): the session's process could not be "
            "checked: the check timed out") in out
    assert wt.exists() and lock_line(proj, "b1") is not None


def test_stale_session_lock_on_unmerged_worktree_stays(proj, capsys):
    wt, _ = builder(proj, "b1")
    pid = dead_pid()
    lock(proj, wt, f"claude session b1 (pid {pid})")
    code, out = run_closeout(capsys, proj.main, "b1", "--apply")
    assert code == 1 and "b1: refused: commits and no merged or open PR" in out
    assert f"locked: a stale session lock (pid {pid}), kept while anything else refuses" in out
    assert "released" not in out
    assert wt.exists() and lock_line(proj, "b1") is not None


def test_session_process_back_at_the_second_check_refuses(proj, capsys, monkeypatch):
    wt, _ = merged_builder(proj, "b1")
    lock(proj, wt, "claude session b1 (pid 4242)")
    answers = iter([(closeout.GONE, ""), (closeout.RUNNING, "")])
    monkeypatch.setattr(closeout, "process_state", lambda pid: next(answers))
    code, out = run_closeout(capsys, proj.main, "b1", "--apply")
    assert code == 1
    assert "the session's process is still running; nothing removed" in out
    assert wt.exists() and lock_line(proj, "b1") is not None


def test_unlock_fails_removes_nothing(proj, capsys, monkeypatch):
    wt, _ = merged_builder(proj, "b1")
    lock(proj, wt, f"claude session b1 (pid {dead_pid()})")
    real = closeout.git

    def fake(cwd, *args):
        if args[:2] == ("worktree", "unlock"):
            return 128, "", "fatal: unlock refused by the test\n"
        return real(cwd, *args)
    monkeypatch.setattr(closeout, "git", fake)
    code, out = run_closeout(capsys, proj.main, "b1", "--apply")
    assert code == 1
    assert "git worktree unlock failed: fatal: unlock refused by the test; nothing removed" in out
    assert "released" not in out and "b1: removed" not in out
    assert wt.exists() and has_branch(proj, "worktree-b1") and lock_line(proj, "b1") is not None


def test_unlock_that_leaves_the_lock_removes_nothing(proj, capsys, monkeypatch):
    wt, _ = merged_builder(proj, "b1")
    lock(proj, wt, f"claude session b1 (pid {dead_pid()})")
    real = closeout.git

    def fake(cwd, *args):
        if args[:2] == ("worktree", "unlock"):
            return 0, "", ""  # says it passed, changes nothing
        return real(cwd, *args)
    monkeypatch.setattr(closeout, "git", fake)
    code, out = run_closeout(capsys, proj.main, "b1", "--apply")
    assert code == 1 and "git worktree unlock passed but it is still locked" in out
    assert "now unlocked" not in out
    assert wt.exists() and lock_line(proj, "b1") is not None


@pytest.mark.parametrize("answer, said", [
    ((128, "", "fatal: broken"), "git worktree list failed after the unlock, so the lock cannot be read"),
    ((0, "", ""), "git no longer lists it after the unlock"),
])
def test_unclear_read_after_unlock_removes_nothing(proj, capsys, monkeypatch, answer, said):
    """F4 of the review: the re-read after the unlock must show the worktree, unlocked."""
    wt, _ = merged_builder(proj, "b1")
    lock(proj, wt, f"claude session b1 (pid {dead_pid()})")
    real = closeout.git
    unlocked = []

    def fake(cwd, *args):
        if args[:2] == ("worktree", "unlock"):
            unlocked.append(True)
        elif args[:2] == ("worktree", "list") and unlocked:
            return answer
        return real(cwd, *args)
    monkeypatch.setattr(closeout, "git", fake)
    code, out = run_closeout(capsys, proj.main, "b1", "--apply")
    assert code == 1
    assert f"{said}; nothing removed; the worktree is now unlocked" in out
    assert wt.exists() and has_branch(proj, "worktree-b1") and lock_line(proj, "b1") is None


def test_removal_after_unlock_that_does_not_finish_says_unlocked(proj, capsys, monkeypatch):
    wt, _ = merged_builder(proj, "b1")
    lock(proj, wt, f"claude session b1 (pid {dead_pid()})")
    real = closeout.git

    def fake(cwd, *args):
        if args[:2] == ("worktree", "remove"):
            return 0, "", ""
        return real(cwd, *args)
    monkeypatch.setattr(closeout, "git", fake)
    code, out = run_closeout(capsys, proj.main, "b1", "--apply")
    assert code == 3 and "removal did not finish" in out
    assert "the worktree is now unlocked" in out
    assert wt.exists() and lock_line(proj, "b1") is None


def test_list_counts_a_stale_session_lock_as_locked(proj, capsys):
    wt, _ = merged_builder(proj, "b1")
    pid = dead_pid()
    lock(proj, wt, f"claude session b1 (pid {pid})")
    before = snapshot(proj)
    code, out = run_closeout(capsys, proj.main, "--list")
    assert code == 0, out
    assert f"b1: would release a stale session lock (pid {pid}), then remove" in out
    assert out.rstrip().splitlines()[-2] == (
        "count of worktrees: merged and still there 0; no commit of its own 0; unknown 0; "
        "open PR 0; locked 1; no readable HEAD 0; refused for another reason 0; "
        "outside the folder 0")
    assert snapshot(proj) == before and lock_line(proj, "b1") is not None


# Loose branches (#378) ---------------------------------------------------------

NO_LOOSE = ("count of loose branches: merged 0; open PR 0; tip differs from its merged PR's head 0; "
            "PR closed without a merge 0; no PR 0; could not be checked 0")


def local_count(out):
    """The local count line: the remote one follows it."""
    return [x for x in out.splitlines() if x.startswith("count of loose branches")][-1]


def loose(p, name, commits=1):
    """A local branch with commits of its own that no worktree holds."""
    path = p.tmp / ("tmp-" + name)
    git(p.main, "worktree", "add", "-q", "-b", name, str(path))
    for i in range(commits):
        commit_file(path, f"{name}-{i}.txt", f"{i}\n", f"{name} {i}")
    tip = git(path, "rev-parse", "HEAD").stdout.strip()
    git(p.main, "worktree", "remove", str(path))
    return tip


def merged_loose(p, name, number):
    tip = loose(p, name)
    squash(p, name)
    p.set_prs(p.prs + [{"number": number, "headRefName": name, "headRefOid": tip}])
    return tip


def test_branches_merged_pr_head_dry_run_then_apply(proj, capsys):
    merged_loose(proj, "feat-a", 21)
    before = snapshot(proj)
    code, out = run_closeout(capsys, proj.main, "--branches")
    assert code == 0, out
    assert "would delete branch feat-a (merged, PR #21)" in out
    assert local_count(out) == NO_LOOSE.replace("merged 0", "merged 1")
    assert snapshot(proj) == before and has_branch(proj, "feat-a")
    code, out = run_closeout(capsys, proj.main, "--branches", "--apply")
    assert code == 0, out
    assert "branch feat-a deleted (merged, PR #21)" in out
    assert not has_branch(proj, "feat-a") and has_branch(proj, "main")


def test_branches_tip_on_remote_main_is_deleted(proj, capsys):
    git(proj.main, "branch", "feat-e", "main")
    code, out = run_closeout(capsys, proj.main, "--branches", "--apply")
    assert code == 0, out
    assert "branch feat-e deleted (no commit of its own, tip is on origin/main)" in out
    assert not has_branch(proj, "feat-e")


def _differs(p):
    tip = loose(p, "feat-x", commits=2)
    squash(p, "feat-x")
    head = git(p.main, "rev-parse", "feat-x~1").stdout.strip()
    p.set_prs([{"number": 31, "headRefName": "feat-x", "headRefOid": head}])
    return "tip differs from its merged PR's head: commits after merged PR #31"


def _other_base(p):
    tip = loose(p, "feat-x")
    p.set_prs([{"number": 32, "headRefName": "feat-x", "headRefOid": tip, "baseRefName": "release"}])
    return "no PR: PR #32 was merged into release, not main"


def _open(p):
    tip = loose(p, "feat-x")
    p.set_prs([{"number": 33, "headRefName": "feat-x", "headRefOid": tip, "state": "OPEN"}])
    return "open PR: PR #33 is open"


def _closed(p):
    tip = loose(p, "feat-x")
    p.set_prs([{"number": 34, "headRefName": "feat-x", "headRefOid": tip, "state": "CLOSED"}])
    return "PR closed without a merge: PR #34 was closed without a merge"


def _no_pr(p):
    loose(p, "feat-x")
    return "no PR: commits of its own and no PR"


@pytest.mark.parametrize("case", [_differs, _other_base, _open, _closed, _no_pr],
                         ids=["differs", "other-base", "open", "closed", "no-pr"])
def test_branches_kept_with_reason(proj, capsys, case):
    said = case(proj)
    code, out = run_closeout(capsys, proj.main, "--branches", "--apply")
    assert code == 0, out
    assert f"kept: branch feat-x: {said}" in out
    assert "deleted" not in out and has_branch(proj, "feat-x")
    verdict = said.split(":")[0]
    assert local_count(out) == NO_LOOSE.replace(f"{verdict} 0", f"{verdict} 1")


def test_branches_never_lists_held_or_main(proj, capsys):
    add_worktree(proj.main, "w1")  # no commit of its own: merged if it were loose
    git(proj.main, "checkout", "-q", "-b", "side")  # the main checkout holds side; main is free
    for args in (("--branches",), ("--branches", "--apply")):
        code, out = run_closeout(capsys, proj.main, *args)
        assert code == 0, out
        assert "worktree-w1" not in out and "side" not in out and "branch main" not in out
        assert local_count(out) == NO_LOOSE
    assert has_branch(proj, "worktree-w1") and has_branch(proj, "side") and has_branch(proj, "main")


def test_branches_gh_fails_deletes_nothing(proj, capsys, monkeypatch):
    merged_loose(proj, "feat-a", 21)
    git(proj.main, "branch", "feat-e", "main")
    monkeypatch.setenv("FAKE_GH_RC", "1")
    code, out = run_closeout(capsys, proj.main, "--branches", "--apply")
    assert code == 1, out
    assert "no branch could be checked and none is deleted" in out
    assert "kept: branch feat-a: could not be checked: gh failed" in out
    assert "kept: branch feat-e: could not be checked: gh failed" in out
    assert "deleted (" not in out
    assert has_branch(proj, "feat-a") and has_branch(proj, "feat-e")


def test_branches_list_that_may_be_cut_deletes_nothing(proj, capsys, monkeypatch):
    merged_loose(proj, "feat-a", 21)
    git(proj.main, "branch", "feat-e", "main")
    monkeypatch.setattr(closeout, "PR_LIMIT", 1)
    code, out = run_closeout(capsys, proj.main, "--branches", "--apply")
    assert code == 1, out
    assert "kept: branch feat-a: could not be checked: the PR list stopped at 1 and may be cut" in out
    assert "kept: branch feat-e: could not be checked" in out
    assert "deleted (" not in out
    assert has_branch(proj, "feat-a") and has_branch(proj, "feat-e")


def test_branches_gh_prints_no_list_deletes_nothing(proj, capsys):
    git(proj.main, "branch", "feat-e", "main")
    Path(os.environ["FAKE_GH_JSON"]).write_text("{}", encoding="utf-8")
    code, out = run_closeout(capsys, proj.main, "--branches", "--apply")
    assert code == 1 and "could not be checked: gh printed no JSON list" in out, out
    assert has_branch(proj, "feat-e")


def test_branches_pr_entry_without_head_deletes_nothing(proj, capsys):
    git(proj.main, "branch", "feat-e", "main")
    Path(os.environ["FAKE_GH_JSON"]).write_text(
        json.dumps([{"number": 5, "headRefName": "feat-e", "headRefOid": "", "state": "OPEN",
                     "baseRefName": "main"}]), encoding="utf-8")
    code, out = run_closeout(capsys, proj.main, "--branches", "--apply")
    assert code == 1 and "kept: branch feat-e: could not be checked: 1 entry(ies)" in out, out
    assert has_branch(proj, "feat-e")


def test_branches_one_failed_delete_goes_on(proj, capsys):
    merged_loose(proj, "feat-a", 21)
    merged_loose(proj, "feat-b", 22)
    common = Path(git(proj.main, "rev-parse", "--git-common-dir").stdout.strip())
    if not common.is_absolute():
        common = proj.main / common
    (common / "refs" / "heads" / "feat-a.lock").write_text("", encoding="utf-8")
    code, out = run_closeout(capsys, proj.main, "--branches", "--apply")
    assert code == 1, out
    assert "branch feat-a: git branch -D failed:" in out
    assert "branch feat-b deleted (merged, PR #22)" in out
    assert has_branch(proj, "feat-a") and not has_branch(proj, "feat-b")


def test_branches_takes_no_builder(proj, capsys):
    assert run_closeout(capsys, proj.main, "b1", "--branches")[0] == 2
    assert run_closeout(capsys, proj.main, "--branches", "--list")[0] == 2
    assert run_closeout(capsys, proj.main, "--branches", "--branch", "x")[0] == 2


def test_list_counts_loose_branches_after_worktrees(proj, capsys):
    merged_builder(proj, "b1", number=1)
    merged_loose(proj, "feat-a", 21)
    _ = loose(proj, "feat-n")
    before = snapshot(proj)
    code, out = run_closeout(capsys, proj.main, "--list")
    assert code == 0, out
    lines = out.rstrip().splitlines()
    assert lines[-2] == (
        "count of worktrees: merged and still there 1; no commit of its own 0; unknown 0; "
        "open PR 0; locked 0; no readable HEAD 0; refused for another reason 0; "
        "outside the folder 0")
    assert lines[-1] == NO_LOOSE.replace("merged 0", "merged 1").replace("no PR 0", "no PR 1")
    assert "feat-a" not in out and snapshot(proj) == before


# Branches on origin (#389) -----------------------------------------------------

NO_REMOTE = ("count of remote branches: merged 0; open PR 0; tip differs from its merged PR's head 0; "
             "PR closed without a merge 0; no PR 0; could not be checked 0; "
             "left alone (state/ or held by a worktree) 0")
LABELS = {"merged": "merged", "open": "open PR", "differs": "tip differs from its merged PR's head",
          "closed": "PR closed without a merge", "nopr": "no PR", "unchecked": "could not be checked",
          "alone": "left alone (state/ or held by a worktree)"}


def remote_count(out):
    return [x for x in out.splitlines()
            if x.startswith("count of remote branches") and "left out" not in x][-1]


def counted(**kw):
    line = NO_REMOTE
    for key, n in kw.items():
        line = line.replace(f"{LABELS[key]} 0", f"{LABELS[key]} {n}")
    return line


def push(p, branch):
    git(p.main, "push", "-q", "origin", branch)


def on_origin(p, branch):
    r = git(p.tmp / "origin.git", "rev-parse", "--verify", "--quiet", f"refs/heads/{branch}", check=False)
    return r.returncode == 0


def test_remote_merged_pr_head_dry_run_then_apply(proj, capsys):
    merged_loose(proj, "feat-a", 21)
    push(proj, "feat-a")
    code, out = run_closeout(capsys, proj.main, "--branches")
    assert code == 0, out
    assert "would delete remote branch feat-a (merged, PR #21)" in out
    assert remote_count(out) == counted(merged=1)
    assert on_origin(proj, "feat-a")
    code, out = run_closeout(capsys, proj.main, "--branches", "--apply")
    assert code == 0, out
    assert "remote branch feat-a deleted (merged, PR #21)" in out
    assert remote_count(out) == counted(merged=1)
    assert not on_origin(proj, "feat-a") and on_origin(proj, "main")


OTHER_LINE = "count of remote branches left out, not opened by the signed-in login: "


def two_authors(proj):
    merged_loose(proj, "feat-a", 21)
    merged_loose(proj, "feat-b", 22)
    prs = [dict(x) for x in proj.prs]
    for x in prs:
        if x["number"] == 22:
            x["author"] = {"login": "someone-else"}
    proj.set_prs(prs)
    push(proj, "feat-a")
    push(proj, "feat-b")


def test_remote_only_the_signed_in_logins_branch_is_taken(proj, capsys):
    two_authors(proj)
    code, out = run_closeout(capsys, proj.main, "--branches")
    assert code == 0, out
    assert "would delete remote branch feat-a (merged, PR #21)" in out
    assert "remote branch feat-b" not in out and "someone-else" not in out
    assert OTHER_LINE + "1" in out
    assert remote_count(out) == counted(merged=1)
    code, out = run_closeout(capsys, proj.main, "--branches", "--apply")
    assert code == 0, out
    assert "remote branch feat-a deleted (merged, PR #21)" in out
    assert "remote branch feat-b" not in out and "someone-else" not in out
    assert OTHER_LINE + "1" in out
    assert not on_origin(proj, "feat-a") and on_origin(proj, "feat-b")


def other_first(proj, name, other_head):
    """The branch's tip is the head of #25 (the signed-in login's); an earlier merged PR
    of another login comes first in the list."""
    tip = merged_loose(proj, name, 25)
    mine = proj.prs
    proj.set_prs([{"number": 21, "headRefName": name if other_head is None else "feat-old",
                   "headRefOid": other_head or ("1" * 40), "author": {"login": "someone-else"}}]
                 + [dict(x) for x in mine])
    push(proj, name)
    return tip


def test_remote_two_prs_of_one_name_by_two_logins_leaves_the_branch_out(proj, capsys):
    other_first(proj, "feat-a", None)
    for flag in ([], ["--apply"]):
        code, out = run_closeout(capsys, proj.main, "--branches", *flag)
        assert "remote branch feat-a" not in out.replace("count of", ""), out
        assert OTHER_LINE + "1" in out and "someone-else" not in out
        assert on_origin(proj, "feat-a")


def test_remote_two_prs_sharing_a_head_by_two_logins_leaves_the_branch_out(proj, capsys):
    tip = merged_loose(proj, "feat-a", 25)
    mine = proj.prs
    proj.set_prs([dict(x) for x in mine]
                 + [{"number": 26, "headRefName": "feat-other", "headRefOid": tip,
                     "author": {"login": "someone-else"}}])
    push(proj, "feat-a")
    for flag in ([], ["--apply"]):
        code, out = run_closeout(capsys, proj.main, "--branches", *flag)
        assert "remote branch feat-a" not in out.replace("count of", ""), out
        assert OTHER_LINE + "1" in out and "someone-else" not in out
        assert on_origin(proj, "feat-a")


@pytest.mark.parametrize("extra", [{"state": "MERGED", "baseRefName": "release"},
                                   {"state": "CLOSED"}], ids=["other-base", "closed"])
def test_remote_other_logins_pr_of_the_name_in_another_base_or_closed_leaves_it_out(
        proj, capsys, extra):
    merged_loose(proj, "feat-a", 25)
    mine = proj.prs
    proj.set_prs([dict(x) for x in mine]
                 + [{"number": 21, "headRefName": "feat-a", "headRefOid": "1" * 40,
                     "author": {"login": "someone-else"}, **extra}])
    push(proj, "feat-a")
    for flag in ([], ["--apply"]):
        code, out = run_closeout(capsys, proj.main, "--branches", *flag)
        assert "remote branch feat-a" not in out.replace("count of", ""), out
        assert OTHER_LINE + "1" in out and "someone-else" not in out
        assert on_origin(proj, "feat-a")


def test_remote_unreadable_login_leaves_the_branch_out(proj, capsys, monkeypatch):
    merged_loose(proj, "feat-a", 21)
    push(proj, "feat-a")
    monkeypatch.setenv("FAKE_GH_LOGIN_RC", "1")
    code, out = run_closeout(capsys, proj.main, "--branches", "--apply")
    assert code == 1, out
    assert "remote branch feat-a deleted" not in out
    assert on_origin(proj, "feat-a")


def test_remote_unreadable_author_leaves_the_branch_out(proj, capsys):
    merged_loose(proj, "feat-a", 21)
    merged_loose(proj, "feat-b", 22)
    prs = [dict(x) for x in proj.prs]
    prs[0]["author"] = None
    del prs[1]["author"]
    proj.set_prs([{k: v for k, v in x.items() if k not in ("state", "baseRefName")} for x in prs])
    # set_prs puts a default author back where the key is missing: write the file as is
    Path(os.environ["FAKE_GH_JSON"]).write_text(json.dumps(prs), encoding="utf-8")
    push(proj, "feat-a")
    push(proj, "feat-b")
    code, out = run_closeout(capsys, proj.main, "--branches", "--apply")
    assert code == 1, out
    assert "remote branch feat-a deleted" not in out and "remote branch feat-b deleted" not in out
    assert OTHER_LINE + "2" in out
    assert on_origin(proj, "feat-a") and on_origin(proj, "feat-b")


# The builders' own App (#526): a merged branch whose PR the App opened is the owner's own ---

def set_app(proj, app="builder-app", whole=None):
    """The App's name, as the owner puts it in the project's dispatch.json."""
    config = whole if whole is not None else {"builderToken": {"repository": "o/r", "folder": "C:/t", "app": app}}
    path = proj.main / ".claude" / "dispatch.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(config if isinstance(config, str) else json.dumps(config), encoding="utf-8")


def app_pr(proj, author, name="feat-a", number=21):
    merged_loose(proj, name, number)
    proj.set_prs([{**x, "author": author} if x["number"] == number else x for x in proj.prs])
    push(proj, name)


def test_app_branch_of_the_named_app_is_taken(proj, capsys):
    set_app(proj)
    app_pr(proj, {"login": "app/builder-app", "is_bot": True})
    code, out = run_closeout(capsys, proj.main, "--branches")
    assert code == 0, out
    assert "would delete remote branch feat-a (merged, PR #21)" in out
    assert OTHER_LINE not in out
    code, out = run_closeout(capsys, proj.main, "--branches", "--apply")
    assert code == 0, out
    assert "remote branch feat-a deleted (merged, PR #21)" in out
    assert not on_origin(proj, "feat-a")


@pytest.mark.parametrize("author", [
    {"login": "app/other-app", "is_bot": True},
    {"login": "builder-app", "is_bot": False},
    {"login": "builder-app", "is_bot": True},
    {"login": "app/builder-app", "is_bot": False},
    {"login": "app/builder-app"},
    {"login": "app/builder-app-two", "is_bot": True},
], ids=["other-app", "user-of-that-name", "bot-without-prefix", "prefix-but-not-a-bot", "no-is_bot", "longer-name"])
def test_app_branch_of_another_app_or_a_user_is_left_out(proj, capsys, author):
    set_app(proj)
    app_pr(proj, author)
    for flag in ([], ["--apply"]):
        code, out = run_closeout(capsys, proj.main, "--branches", *flag)
        assert "remote branch feat-a" not in out.replace("count of", ""), out
        assert OTHER_LINE + "1" in out
        assert on_origin(proj, "feat-a")


def test_app_branch_without_the_key_is_left_out_as_before(proj, capsys):
    app_pr(proj, {"login": "app/builder-app", "is_bot": True})
    for flag in ([], ["--apply"]):
        code, out = run_closeout(capsys, proj.main, "--branches", *flag)
        assert "remote branch feat-a" not in out.replace("count of", ""), out
        assert OTHER_LINE + "1" in out
        assert on_origin(proj, "feat-a")


@pytest.mark.parametrize("whole", [
    "{not json", {"builderToken": "builder-app"}, {"builderToken": {}}, {"builderToken": {"app": ""}},
    {"builderToken": {"app": 5}}, {"builderToken": {"app": "a/b"}}, {"other": 1},
], ids=["not-json", "not-an-object", "empty", "empty-name", "number", "slash", "no-key"])
def test_a_dispatch_file_that_names_no_app_changes_nothing(proj, capsys, whole):
    set_app(proj, whole=whole)
    app_pr(proj, {"login": "app/builder-app", "is_bot": True})
    code, out = run_closeout(capsys, proj.main, "--branches", "--apply")
    assert OTHER_LINE + "1" in out
    assert on_origin(proj, "feat-a")


def test_app_branch_and_the_signed_in_logins_branch_are_both_taken(proj, capsys):
    set_app(proj)
    app_pr(proj, {"login": "app/builder-app", "is_bot": True}, "feat-a", 21)
    merged_loose(proj, "feat-b", 22)
    push(proj, "feat-b")
    code, out = run_closeout(capsys, proj.main, "--branches", "--apply")
    assert code == 0, out
    assert not on_origin(proj, "feat-a") and not on_origin(proj, "feat-b")


def test_a_branch_with_an_app_pr_and_a_users_pr_of_the_name_is_left_out(proj, capsys):
    set_app(proj)
    app_pr(proj, {"login": "app/builder-app", "is_bot": True})
    proj.set_prs([dict(x) for x in proj.prs]
                 + [{"number": 30, "headRefName": "feat-a", "headRefOid": "1" * 40,
                     "author": {"login": "someone-else", "is_bot": False}}])
    code, out = run_closeout(capsys, proj.main, "--branches", "--apply")
    assert OTHER_LINE + "1" in out
    assert on_origin(proj, "feat-a")


def test_an_unreadable_login_still_leaves_a_users_branch_out_and_takes_the_apps(proj, capsys, monkeypatch):
    set_app(proj)
    app_pr(proj, {"login": "app/builder-app", "is_bot": True}, "feat-a", 21)
    merged_loose(proj, "feat-b", 22)
    push(proj, "feat-b")
    monkeypatch.setenv("FAKE_GH_LOGIN_RC", "1")
    code, out = run_closeout(capsys, proj.main, "--branches", "--apply")
    assert code == 1, out
    assert not on_origin(proj, "feat-a") and on_origin(proj, "feat-b")


def test_remote_ancestor_of_a_merged_pr_head_is_deleted(proj, capsys):
    tip = loose(proj, "feat-a", commits=2)
    squash(proj, "feat-a")
    older = git(proj.main, "rev-parse", "feat-a~1").stdout.strip()
    git(proj.main, "push", "-q", "origin", f"{older}:refs/heads/feat-a")
    proj.set_prs([{"number": 23, "headRefName": "feat-a", "headRefOid": tip}])
    code, out = run_closeout(capsys, proj.main, "--branches", "--apply")
    assert code == 0, out
    assert "remote branch feat-a deleted (merged, PR #23)" in out
    assert not on_origin(proj, "feat-a")


def test_remote_state_branch_is_never_deleted(proj, capsys):
    merged_loose(proj, "state/planner", 41)
    push(proj, "state/planner")
    code, out = run_closeout(capsys, proj.main, "--branches", "--apply")
    assert code == 0, out
    assert "kept: remote branch state/planner: a state branch" in out
    assert remote_count(out) == counted(alone=1)
    assert on_origin(proj, "state/planner") and "remote branch state/planner deleted" not in out


def test_local_state_branch_is_never_swept(proj, capsys):
    merged_loose(proj, "state/planner", 41)
    code, out = run_closeout(capsys, proj.main, "--branches", "--apply")
    assert has_branch(proj, "state/planner"), out
    assert "state/planner" not in out.split("count of remote branches")[0]


def test_remote_branch_with_an_open_pr_is_kept(proj, capsys):
    tip = loose(proj, "feat-x")
    push(proj, "feat-x")
    proj.set_prs([{"number": 33, "headRefName": "feat-x", "headRefOid": tip, "state": "OPEN"}])
    code, out = run_closeout(capsys, proj.main, "--branches", "--apply")
    assert code == 0, out
    assert "kept: remote branch feat-x: open PR: PR #33 is open" in out
    assert remote_count(out) == counted(open=1)
    assert on_origin(proj, "feat-x")


def test_remote_tip_that_differs_from_its_merged_pr_head_is_kept(proj, capsys):
    _differs(proj)
    push(proj, "feat-x")
    code, out = run_closeout(capsys, proj.main, "--branches", "--apply")
    assert code == 0, out
    assert ("kept: remote branch feat-x: tip differs from its merged PR's head: "
            "commits after merged PR #31") in out
    assert remote_count(out) == counted(differs=1)
    assert on_origin(proj, "feat-x")


def test_remote_branch_of_a_pr_merged_into_another_base_is_kept(proj, capsys):
    _other_base(proj)
    push(proj, "feat-x")
    code, out = run_closeout(capsys, proj.main, "--branches", "--apply")
    assert code == 0, out
    assert "kept: remote branch feat-x: no PR: PR #32 was merged into release, not main" in out
    assert remote_count(out) == counted(nopr=1)
    assert on_origin(proj, "feat-x")


def test_remote_closed_and_no_pr_branches_are_kept(proj, capsys):
    _closed(proj)
    push(proj, "feat-x")
    loose(proj, "feat-y")
    push(proj, "feat-y")
    code, out = run_closeout(capsys, proj.main, "--branches", "--apply")
    assert code == 0, out
    assert remote_count(out) == counted(closed=1, nopr=1)
    assert on_origin(proj, "feat-x") and on_origin(proj, "feat-y")


def test_remote_branch_held_by_a_worktree_is_kept(proj, capsys):
    merged_builder(proj, "b1", number=7)
    push(proj, "worktree-b1")
    code, out = run_closeout(capsys, proj.main, "--branches", "--apply")
    assert code == 0, out
    assert "kept: remote branch worktree-b1: a worktree holds a branch of its name" in out
    assert remote_count(out) == counted(alone=1)
    assert on_origin(proj, "worktree-b1")


def test_remote_main_branch_is_never_listed_or_deleted(proj, capsys):
    git(proj.main, "checkout", "-q", "-b", "side")
    code, out = run_closeout(capsys, proj.main, "--branches", "--apply")
    assert code == 0, out
    assert "remote branch main" not in out and remote_count(out) == NO_REMOTE
    assert on_origin(proj, "main")


def test_remote_no_commit_of_its_own_is_kept(proj, capsys):
    push(proj, "main:refs/heads/feat-e")
    code, out = run_closeout(capsys, proj.main, "--branches", "--apply")
    assert code == 0, out
    assert "kept: remote branch feat-e: no PR: tip is on origin/main and no merged PR's head holds it" in out
    assert on_origin(proj, "feat-e")


def test_remote_gh_fails_deletes_nothing(proj, capsys, monkeypatch):
    merged_loose(proj, "feat-a", 21)
    push(proj, "feat-a")
    monkeypatch.setenv("FAKE_GH_RC", "1")
    code, out = run_closeout(capsys, proj.main, "--branches", "--apply")
    assert code == 1, out
    assert "kept: remote branch feat-a: could not be checked: gh failed" in out
    assert remote_count(out) == counted(unchecked=1)
    assert on_origin(proj, "feat-a")


def test_remote_list_that_may_be_cut_deletes_nothing(proj, capsys, monkeypatch):
    merged_loose(proj, "feat-a", 21)
    push(proj, "feat-a")
    monkeypatch.setattr(closeout, "PR_LIMIT", 1)
    code, out = run_closeout(capsys, proj.main, "--branches", "--apply")
    assert code == 1, out
    assert "kept: remote branch feat-a: could not be checked" in out
    assert on_origin(proj, "feat-a")


def test_remote_unreadable_origin_deletes_nothing(proj, capsys):
    merged_loose(proj, "feat-a", 21)
    git(proj.main, "remote", "set-url", "origin", str(proj.tmp / "no-such-origin.git"))
    code, out = run_closeout(capsys, proj.main, "--branches", "--apply")
    assert code == 1, out
    assert "count of remote branches: not read: git ls-remote failed" in out
    assert "deleted remote" not in out and "remote branch feat-a deleted" not in out


def test_remote_tip_not_local_is_checked_by_equality_only(proj, capsys):
    other = proj.tmp / "other"
    git(proj.tmp, "clone", "-q", str(proj.tmp / "origin.git"), str(other))
    git(other, "checkout", "-q", "-b", "feat-m")
    commit_file(other, "m.txt", "m\n", "m")
    tip = git(other, "rev-parse", "HEAD").stdout.strip()
    git(other, "push", "-q", "origin", "feat-m")
    git(other, "checkout", "-q", "-b", "feat-z")
    commit_file(other, "z.txt", "z\n", "z")
    git(other, "push", "-q", "origin", "feat-z")
    proj.set_prs([{"number": 51, "headRefName": "feat-m", "headRefOid": tip}])
    assert git(proj.main, "cat-file", "-e", tip, check=False).returncode != 0
    code, out = run_closeout(capsys, proj.main, "--branches", "--apply")
    assert code == 1, out
    assert "remote branch feat-m deleted (merged, PR #51)" in out
    assert "kept: remote branch feat-z: could not be checked" in out
    assert not on_origin(proj, "feat-m") and on_origin(proj, "feat-z")


def test_remote_one_failed_delete_goes_on(proj, capsys):
    merged_loose(proj, "feat-a", 21)
    merged_loose(proj, "feat-b", 22)
    push(proj, "feat-a")
    push(proj, "feat-b")
    hook = proj.tmp / "origin.git" / "hooks" / "pre-receive"
    hook.write_text('#!/bin/sh\nwhile read old new ref; do\n'
                    '  [ "$ref" = refs/heads/feat-a ] && exit 1\ndone\nexit 0\n', encoding="utf-8", newline="\n")
    hook.chmod(0o755)
    code, out = run_closeout(capsys, proj.main, "--branches", "--apply")
    assert code == 1, out
    assert "remote branch feat-a: git push --delete failed:" in out
    assert "remote branch feat-b deleted (merged, PR #22)" in out
    assert on_origin(proj, "feat-a") and not on_origin(proj, "feat-b")


def test_remote_branch_taken_by_a_worktree_before_the_delete_is_kept(proj, capsys, monkeypatch):
    merged_loose(proj, "feat-a", 21)
    push(proj, "feat-a")
    real = closeout.worktree_branches
    calls = []

    def later(project):
        calls.append(1)
        found = real(project)
        return found | {"feat-a"} if len(calls) > 1 else found
    monkeypatch.setattr(closeout, "worktree_branches", later)
    code, out = run_closeout(capsys, proj.main, "--branches", "--apply")
    assert code == 1, out
    assert "kept: remote branch feat-a: a worktree holds a branch of its name now" in out
    assert on_origin(proj, "feat-a")


def test_remote_tip_moved_before_the_delete_is_kept(proj, capsys, monkeypatch):
    merged_loose(proj, "feat-a", 21)
    push(proj, "feat-a")
    real = closeout.remote_branches
    calls = []

    def moved(project):
        names, err = real(project)
        calls.append(1)
        if len(calls) > 1 and names:
            names = {**names, "feat-a": "1" * 40}
        return names, err
    monkeypatch.setattr(closeout, "remote_branches", moved)
    code, out = run_closeout(capsys, proj.main, "--branches", "--apply")
    assert code == 1, out
    assert "kept: remote branch feat-a: could not be checked: its tip moved during the run" in out
    assert on_origin(proj, "feat-a")


def test_remote_first_worktree_read_fails_second_succeeds_deletes_nothing(proj, capsys, monkeypatch):
    merged_loose(proj, "feat-a", 21)
    push(proj, "feat-a")
    real = closeout.worktree_branches
    calls = []

    def flaky(project):
        calls.append(1)
        return None if len(calls) == 1 else real(project)
    monkeypatch.setattr(closeout, "worktree_branches", flaky)
    code, out = run_closeout(capsys, proj.main, "--branches", "--apply")
    assert code == 1, out
    assert "no remote branch is deleted" in out
    assert "kept: remote branch feat-a: could not be checked: git worktree list failed" in out
    assert remote_count(out) == counted(unchecked=1)
    assert on_origin(proj, "feat-a")


def test_remote_branch_that_is_the_base_of_an_open_pr_is_kept(proj, capsys):
    tip = loose(proj, "feat-a")
    squash(proj, "feat-a")
    push(proj, "feat-a")
    proj.set_prs([
        {"number": 61, "headRefName": "feat-a", "headRefOid": tip},
        {"number": 62, "headRefName": "feat-b", "headRefOid": "2" * 40, "state": "OPEN",
         "baseRefName": "feat-a"}])
    code, out = run_closeout(capsys, proj.main, "--branches", "--apply")
    assert code == 0, out
    assert "kept: remote branch feat-a: open PR: PR #62 is open with it as its base" in out
    assert remote_count(out) == counted(open=1)
    assert on_origin(proj, "feat-a")


def test_remote_tip_on_main_that_a_merged_pr_of_its_name_holds_is_deleted(proj, capsys):
    tip = loose(proj, "feat-a", commits=2)
    squash(proj, "feat-a")
    first = git(proj.main, "rev-parse", "main~1").stdout.strip()  # on origin/main, and under the PR head
    git(proj.main, "push", "-q", "origin", f"{first}:refs/heads/feat-a")
    proj.set_prs([{"number": 63, "headRefName": "feat-a", "headRefOid": tip}])
    code, out = run_closeout(capsys, proj.main, "--branches", "--apply")
    assert code == 0, out
    assert "remote branch feat-a deleted (merged, PR #63)" in out
    assert not on_origin(proj, "feat-a")


def test_remote_commit_pushed_after_the_last_read_is_not_deleted(proj, capsys, monkeypatch):
    merged_loose(proj, "feat-a", 21)
    push(proj, "feat-a")
    real = closeout.remote_branches
    calls = []

    def racing(project):
        names, err = real(project)
        calls.append(1)
        if len(calls) == 2:  # the read right before the deletes: a commit lands after it
            tip = names["feat-a"]
            new = git(project.main, "commit-tree", tip + "^{tree}", "-p", tip, "-m", "late").stdout.strip()
            git(project.main, "push", "-q", "origin", f"{new}:refs/heads/feat-a")
        return names, err
    monkeypatch.setattr(closeout, "remote_branches", racing)
    code, out = run_closeout(capsys, proj.main, "--branches", "--apply")
    assert code == 1, out
    assert "remote branch feat-a: git push --delete failed:" in out
    assert on_origin(proj, "feat-a")
