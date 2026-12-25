"""Tests for hooks/builder-stop-check/builder-stop-check.sh (#363).

Each case builds a temporary repository, feeds the hook the JSON a Stop hook
receives and checks the exit code: 2 = the stop is refused, 0 = it passes.
origin/* refs are written with update-ref, so nothing touches a network, and
`gh` is a stub first on PATH.
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

HOOK = Path(__file__).resolve().parent.parent / "hooks" / "builder-stop-check" / "builder-stop-check.sh"
FIRST_LINE = "builder-stop-check: this branch has work that is not on GitHub."

GIT_ENV = {
    "GIT_AUTHOR_NAME": "t",
    "GIT_AUTHOR_EMAIL": "t@example.com",
    "GIT_COMMITTER_NAME": "t",
    "GIT_COMMITTER_EMAIL": "t@example.com",
}


def find_bash():
    """Git Bash on Windows (never System32's WSL launcher), plain bash elsewhere."""
    if sys.platform == "win32":
        git = shutil.which("git")
        if git:
            for parent in Path(git).resolve().parents:
                candidate = parent / "bin" / "bash.exe"
                if candidate.exists():
                    return str(candidate)
        pytest.skip("Git Bash not found")
    return shutil.which("bash") or pytest.skip("bash not found")


BASH = find_bash()

GH_SHIM = """#!/bin/bash
d="$(dirname "$0")"
printf '%s\\n' "$*" >> "$d/calls"
if [[ -f "$d/mode" ]]; then
  case "$(cat "$d/mode")" in
    fail) echo "gh: boom" >&2; exit 1 ;;
    missing) echo "gh: command not found" >&2; exit 127 ;;
    garbage) echo "not json"; exit 0 ;;
  esac
fi
if [[ -f "$d/pr" ]]; then cat "$d/pr"; else echo '[]'; fi
"""


@pytest.fixture
def gh(tmp_path, monkeypatch):
    shim_dir = tmp_path / "gh-shim"
    shim_dir.mkdir()
    shim = shim_dir / "gh"
    shim.write_bytes(GH_SHIM.encode("utf-8"))
    shim.chmod(0o755)
    monkeypatch.setenv("PATH", f"{shim_dir}{os.pathsep}{os.environ['PATH']}")
    return shim_dir


def set_pr(shim_dir, state="OPEN"):
    (shim_dir / "pr").write_text(json.dumps([{"number": 7, "state": state}]))


def set_mode(shim_dir, mode):
    (shim_dir / "mode").write_text(mode)


def gh_calls(shim_dir):
    calls = shim_dir / "calls"
    return calls.read_text().splitlines() if calls.exists() else []


def git(root, *args):
    return subprocess.run(["git", *args], cwd=root, check=True, capture_output=True,
                          text=True, env={**os.environ, **GIT_ENV}).stdout.strip()


def make_repo(path, branch="feature"):
    """A repo whose origin/main is the first commit, on `branch` at origin/main."""
    path.mkdir(parents=True)
    git(path, "init", "-q")
    git(path, "checkout", "-q", "-b", "main")
    git(path, "commit", "-q", "--allow-empty", "-m", "init")
    git(path, "update-ref", "refs/remotes/origin/main", "HEAD")
    git(path, "update-ref", f"refs/heads/{branch}", "HEAD")
    git(path, "symbolic-ref", "HEAD", f"refs/heads/{branch}")
    return path


def commit(repo, msg="work"):
    git(repo, "commit", "-q", "--allow-empty", "-m", msg)


def push(repo, branch="feature"):
    """What a push leaves behind locally: origin/<branch> at the tip."""
    git(repo, "update-ref", f"refs/remotes/origin/{branch}", "HEAD")


def run_hook(repo=None, active=False, payload=None, run_cwd=None, extra=None):
    if payload is None:
        body = {
            "session_id": "s",
            "transcript_path": "t.jsonl",
            "cwd": str(repo),
            "permission_mode": "dontAsk",
            "hook_event_name": "Stop",
            "stop_hook_active": active,
            "last_assistant_message": "done",
        }
        body.update(extra or {})
        payload = json.dumps(body)
    return subprocess.run(
        [BASH, str(HOOK)], input=payload.encode("utf-8"), capture_output=True,
        env={**os.environ, **GIT_ENV}, cwd=str(run_cwd) if run_cwd else None, timeout=60,
    )


def stderr(result):
    return result.stderr.decode("utf-8", "replace")


def assert_refused(result):
    assert result.returncode == 2, stderr(result)
    assert stderr(result).splitlines()[0] == FIRST_LINE


# Rule 1


def test_stop_hook_active_passes_whatever_the_branch_holds(tmp_path, gh):
    repo = make_repo(tmp_path / "r")
    commit(repo)
    result = run_hook(repo, active=True)
    assert result.returncode == 0, stderr(result)
    assert gh_calls(gh) == []


def test_stop_hook_active_text_inside_the_message_does_not_count(tmp_path, gh):
    repo = make_repo(tmp_path / "r")
    commit(repo)
    result = run_hook(repo, extra={"last_assistant_message": '{"stop_hook_active": true}'})
    assert_refused(result)


# Rule 2


def test_no_commit_of_its_own_passes(tmp_path, gh):
    repo = make_repo(tmp_path / "r")
    result = run_hook(repo)
    assert result.returncode == 0, stderr(result)
    assert gh_calls(gh) == []


def test_no_origin_main_passes(tmp_path, gh):
    repo = make_repo(tmp_path / "r")
    git(repo, "update-ref", "-d", "refs/remotes/origin/main")
    commit(repo)
    assert run_hook(repo).returncode == 0


# Rule 3 and the message of rule 5


def test_commit_not_pushed_is_refused_naming_the_push(tmp_path, gh):
    repo = make_repo(tmp_path / "r")
    commit(repo)
    set_pr(gh)
    result = run_hook(repo)
    assert_refused(result)
    text = stderr(result)
    assert "Missing: the push." in text
    assert "Missing: the PR." not in text
    assert "Push, open the PR, post the state-back comment and message the manager." in text
    assert "if you parked on purpose, stop again." in text


def test_commit_after_the_push_is_refused_naming_the_push(tmp_path, gh):
    repo = make_repo(tmp_path / "r")
    commit(repo)
    push(repo)
    commit(repo, "later")
    set_pr(gh)
    result = run_hook(repo)
    assert_refused(result)
    assert "not the tip of origin/feature" in stderr(result)


def test_not_pushed_and_no_pr_names_both(tmp_path, gh):
    repo = make_repo(tmp_path / "r")
    commit(repo)
    result = run_hook(repo)
    assert_refused(result)
    assert "Missing: the push." in stderr(result)
    assert "Missing: the PR." in stderr(result)


def test_pushed_without_a_pr_is_refused_naming_the_pr(tmp_path, gh):
    repo = make_repo(tmp_path / "r")
    commit(repo)
    push(repo)
    result = run_hook(repo)
    assert_refused(result)
    assert "Missing: the PR." in stderr(result)
    assert "Missing: the push." not in stderr(result)


@pytest.mark.parametrize("state", ["OPEN", "MERGED", "CLOSED"])
def test_pushed_with_a_pr_in_any_state_passes(tmp_path, gh, state):
    repo = make_repo(tmp_path / "r")
    commit(repo)
    push(repo)
    set_pr(gh, state)
    result = run_hook(repo)
    assert result.returncode == 0, stderr(result)
    calls = gh_calls(gh)
    assert len(calls) == 1
    assert "--state all" in calls[0]
    assert "--head=feature" in calls[0]


# Rule 4


@pytest.mark.parametrize("mode", ["fail", "missing", "garbage"])
def test_a_failed_gh_read_passes(tmp_path, gh, mode):
    repo = make_repo(tmp_path / "r")
    commit(repo)
    set_mode(gh, mode)
    assert run_hook(repo).returncode == 0


@pytest.mark.parametrize("payload", ["", "   \n", "not json", "[1, 2]", '{"cwd": '])
def test_empty_or_non_json_stdin_passes(tmp_path, gh, payload):
    repo = make_repo(tmp_path / "r")
    commit(repo)
    # The hook's own folder is the repo, so only the stdin check lets it pass.
    assert run_hook(payload=payload, run_cwd=repo).returncode == 0


def test_cwd_that_is_not_a_folder_passes(tmp_path, gh):
    assert run_hook(tmp_path / "nowhere").returncode == 0


def test_detached_head_passes(tmp_path, gh):
    repo = make_repo(tmp_path / "r")
    commit(repo)
    git(repo, "checkout", "-q", "--detach")
    assert run_hook(repo).returncode == 0


def test_without_cwd_the_hooks_own_folder_is_read(tmp_path, gh):
    repo = make_repo(tmp_path / "r")
    commit(repo)
    payload = json.dumps({"hook_event_name": "Stop", "stop_hook_active": False})
    assert_refused(run_hook(payload=payload, run_cwd=repo))


# Names passed safely


def test_git_refuses_a_branch_name_with_a_space(tmp_path):
    repo = make_repo(tmp_path / "r")
    result = subprocess.run(["git", "update-ref", "refs/heads/a b", "HEAD"], cwd=repo,
                            capture_output=True, env={**os.environ, **GIT_ENV})
    assert result.returncode != 0


def test_a_folder_with_a_space_is_read(tmp_path, gh):
    repo = make_repo(tmp_path / "my repo")
    commit(repo)
    push(repo)
    assert_refused(run_hook(repo))
    set_pr(gh)
    assert run_hook(repo).returncode == 0


def test_a_branch_that_starts_with_a_hyphen_is_passed_safely(tmp_path, gh):
    repo = make_repo(tmp_path / "r", branch="-x")
    commit(repo)
    push(repo, "-x")
    result = run_hook(repo)
    assert_refused(result)
    assert "Missing: the PR." in stderr(result)
    assert "--head=-x" in gh_calls(gh)[0].split()
    set_pr(gh)
    assert run_hook(repo).returncode == 0


# Rule 6


def test_the_hook_writes_nothing(tmp_path, gh):
    repo = make_repo(tmp_path / "r")
    commit(repo)
    before = git(repo, "for-each-ref")
    run_hook(repo)
    assert git(repo, "for-each-ref") == before
    assert git(repo, "status", "--porcelain") == ""
