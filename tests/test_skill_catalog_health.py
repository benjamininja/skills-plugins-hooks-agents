"""Tests for hooks/skill-catalog-health/check.sh (#477).

The hook runs at every session start with a 5 second limit. Starting an
external program per link (command substitution) is slow on Windows, so the
script must stay free of it.
"""

import os
import shutil
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parent.parent / "hooks" / "skill-catalog-health" / "check.sh"
BASH = shutil.which("bash")


def _run(home: Path) -> subprocess.CompletedProcess:
    env = dict(os.environ)
    env["HOME"] = str(home)
    env.pop("SKIP_SKILL_CATALOG_HEALTH", None)
    return subprocess.run(
        [BASH, str(SCRIPT), "sessionStart"],
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=60,
    )


def _make_link(link: Path, target: Path) -> None:
    try:
        os.symlink(target, link, target_is_directory=True)
    except (OSError, NotImplementedError) as exc:
        pytest.skip(f"this system does not let the test make a symlink: {exc}")


@pytest.fixture
def skills_dir(tmp_path: Path) -> Path:
    d = tmp_path / ".claude" / "skills"
    d.mkdir(parents=True)
    return d


needs_bash = pytest.mark.skipif(BASH is None, reason="bash is not on PATH")


@needs_bash
def test_broken_link_is_named_and_good_link_is_not(tmp_path, skills_dir):
    good_target = tmp_path / "good-target"
    good_target.mkdir()
    _make_link(skills_dir / "good-skill", good_target)
    _make_link(skills_dir / "broken-skill", tmp_path / "missing-target")

    result = _run(tmp_path)

    assert result.returncode == 0
    assert "broken-skill" in result.stdout
    assert "good-skill" not in result.stdout


@needs_bash
def test_only_good_links_give_no_output(tmp_path, skills_dir):
    good_target = tmp_path / "good-target"
    good_target.mkdir()
    _make_link(skills_dir / "good-skill", good_target)

    result = _run(tmp_path)

    assert result.returncode == 0
    assert result.stdout == ""


def test_script_has_no_command_substitution():
    lines = SCRIPT.read_text(encoding="utf-8").splitlines()
    code = [ln for ln in lines if not ln.lstrip().startswith("#")]
    offenders = [ln for ln in code if "$(" in ln or "`" in ln]
    assert offenders == [], f"command substitution starts a program per call: {offenders}"
