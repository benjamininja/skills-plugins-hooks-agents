"""Tests for hooks/root-memory-propagation/nudge.sh (#241).

Each case runs a copy of the hook in a temporary folder, beside a registry the
test writes, with USERPROFILE and HOME pointed at another temporary folder. No
case needs a real downstream repository on the machine.
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

HOOK_DIR = Path(__file__).resolve().parent.parent / "hooks" / "root-memory-propagation"
HOOK = HOOK_DIR / "nudge.sh"
TRACKED_REGISTRY = HOOK_DIR / "known-downstream-repos.json"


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


@pytest.fixture
def env(tmp_path):
    hook_copy = tmp_path / "hook"
    hook_copy.mkdir()
    shutil.copy(HOOK, hook_copy / "nudge.sh")
    home = tmp_path / "home"
    (home / ".claude" / "memory").mkdir(parents=True)
    return hook_copy, home


def write_registry(hook_copy, paths):
    (hook_copy / "known-downstream-repos.json").write_text(
        json.dumps({"_comment": "test", "repos": paths}, indent=2), encoding="utf-8")


def run(hook_copy, home, file_path, escaped=False):
    path = Path(file_path).as_posix()
    if escaped:
        # A Windows path as the app writes it: backslashes, JSON-escaped to two each.
        path = path.replace("/", "\\")
    payload = json.dumps({"tool_input": {"file_path": path}})
    e = dict(os.environ, USERPROFILE=str(home), HOME=str(home))
    return subprocess.run([BASH, str(hook_copy / "nudge.sh")], input=payload.encode(),
                          capture_output=True, timeout=30, env=e)


def root_file(home):
    return home / ".claude" / "memory" / "x.md"


def test_missing_path_is_reported_by_name(env, tmp_path):
    hook_copy, home = env
    write_registry(hook_copy, [str(tmp_path / "gone-repo")])
    r = run(hook_copy, home, root_file(home))
    out = r.stdout.decode()
    assert r.returncode == 0
    assert "does not exist" in out
    assert "gone-repo" in out


def test_existing_path_is_not_reported(env, tmp_path):
    hook_copy, home = env
    real = tmp_path / "real-repo"
    real.mkdir()
    write_registry(hook_copy, [str(real), str(tmp_path / "gone-repo")])
    r = run(hook_copy, home, root_file(home))
    out = r.stdout.decode()
    assert r.returncode == 0
    assert "gone-repo" in out
    assert "real-repo" not in out


def test_project_local_memory_prints_nothing(env, tmp_path):
    hook_copy, home = env
    write_registry(hook_copy, [str(tmp_path / "gone-repo")])
    local = tmp_path / "some-repo" / ".claude" / "memory" / "MEMORY.md"
    r = run(hook_copy, home, local)
    assert r.returncode == 0
    assert r.stdout.decode() == ""


def test_escaped_windows_path_prints_nudge_and_missing_line(env, tmp_path):
    hook_copy, home = env
    write_registry(hook_copy, [str(tmp_path / "gone-repo")])
    r = run(hook_copy, home, root_file(home), escaped=True)
    out = r.stdout.decode()
    assert r.returncode == 0
    assert "Root memory changed" in out
    assert "gone-repo" in out


def test_escaped_path_to_project_local_memory_prints_nothing(env, tmp_path):
    hook_copy, home = env
    write_registry(hook_copy, [str(tmp_path / "gone-repo")])
    local = tmp_path / "some-repo" / ".claude" / "memory" / "MEMORY.md"
    r = run(hook_copy, home, local, escaped=True)
    assert r.returncode == 0
    assert r.stdout.decode() == ""


def test_missing_registry_is_one_line_and_exit_zero(env):
    hook_copy, home = env
    r = run(hook_copy, home, root_file(home))
    lines = [ln for ln in r.stdout.decode().splitlines() if "Registry" in ln]
    assert r.returncode == 0
    assert len(lines) == 1
    assert "missing or unreadable" in lines[0]


def test_tracked_registry_lists_three_repositories():
    repos = json.loads(TRACKED_REGISTRY.read_text(encoding="utf-8"))["repos"]
    names = {p.replace("\\", "/").rsplit("/", 1)[-1] for p in repos}
    assert names == {"Python-PowerBI-DynastyFantasyFootball",
                     "skills-plugins-hooks-agents", "project-memory-template"}
    assert all(p.replace("\\", "/").startswith("C:/source/Github/") for p in repos)
