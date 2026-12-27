"""The vendor-check workflow's report text, for removed entries too (#52).

The step "Open, update or close the tracking issue" is a bash script inside the
workflow file. Each case reads that script out of the file, runs it with bash in
a temporary folder with a saved check.txt (rows as `check` in
tools/update_vendor_skills.py prints them, made-up names) and a stand-in `gh`
that writes down its arguments, then reads body.md and the calls.
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

WORKFLOW = Path(__file__).resolve().parent.parent / ".github" / "workflows" / "vendor-check.yml"
STEP_NAME = "Open, update or close the tracking issue"
TITLE = "Vendored skills: upstream updates available"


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

HEADER = (
    "skill                                      pinned   latest   status\n"
    + "-" * 78 + "\n"
)
OK_ROW = "alpha-skill                                abc1234  abc1234  up to date\n"
UPDATE_ROW = "beta-skill                                 abc1234  def5678  UPDATE available (2026-12-01)\n"
# A removed entry has no latest commit, so that column is blank.
GONE_ROW = "gamma-skill                                abc1234           REMOVED upstream: skills/gamma-skill\n"
ERROR_ROW = "delta-skill                                abc1234           error: HTTP 404\n"
MANIFESTS = "\n== plugin manifests (manifest-only bundles) ==\n"
GONE_HEADING = (
    "\nREMOVED upstream (--apply refuses these; decide to drop the entry or "
    "repoint source_path):\n  gamma-skill\n"
)
APPLY_SENTENCE = "To apply an update"
REMOVED_SENTENCE = "Drop the entry, or point it to its new home."


def steps():
    return yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))["jobs"]["check"]["steps"]


def step_script():
    return next(s["run"] for s in steps() if s.get("name") == STEP_NAME)


STUB_GH = """#!/bin/bash
echo "$@" >> calls.log
if [ "$1" = "issue" ] && [ "$2" = "list" ]; then
  echo "$EXISTING_ISSUE"
fi
"""


def run_step(tmp_path, check_text, existing=""):
    """Run the step's script; return (body text or None, list of gh calls)."""
    work = tmp_path / "work"
    stub = tmp_path / "stub"
    work.mkdir()
    stub.mkdir()
    (work / "check.txt").write_text(check_text, encoding="utf-8", newline="\n")
    (work / "step.sh").write_text(step_script(), encoding="utf-8", newline="\n")
    gh = stub / "gh"
    gh.write_text(STUB_GH, encoding="utf-8", newline="\n")
    gh.chmod(0o755)
    env = dict(os.environ)
    env.update({
        "PATH": str(stub) + os.pathsep + env.get("PATH", ""),
        "ISSUE_TITLE": TITLE,
        "GITHUB_RUN_ID": "42",
        "EXISTING_ISSUE": existing,
    })
    # GitHub runs a step's script with `bash -e`.
    done = subprocess.run([BASH, "-e", "step.sh"], cwd=work, env=env, capture_output=True,
                          text=True, encoding="utf-8")
    assert done.returncode == 0, done.stderr
    body = work / "body.md"
    calls = work / "calls.log"
    return (
        body.read_text(encoding="utf-8") if body.exists() else None,
        calls.read_text(encoding="utf-8").splitlines() if calls.exists() else [],
    )


def writes(calls, verb):
    return [c for c in calls if c.startswith(f"issue {verb} ")]


def test_one_removed_entry_and_no_update_opens_the_issue_and_names_it(tmp_path):
    body, calls = run_step(tmp_path, HEADER + OK_ROW + GONE_ROW + MANIFESTS + GONE_HEADING)
    assert len(writes(calls, "create")) == 1
    assert not writes(calls, "close")
    assert "gamma-skill" in body
    assert "REMOVED upstream: skills/gamma-skill" in body
    assert REMOVED_SENTENCE in body
    assert APPLY_SENTENCE not in body
    assert "alpha-skill" not in body  # an up-to-date row is not copied


def test_one_removed_entry_keeps_an_open_issue_and_edits_it(tmp_path):
    body, calls = run_step(tmp_path, HEADER + GONE_ROW + MANIFESTS, existing="7")
    assert len(writes(calls, "edit")) == 1
    assert "issue edit 7 " in calls[-1]
    assert not writes(calls, "create")
    assert not writes(calls, "close")
    assert "gamma-skill" in body


def test_one_update_and_no_removed_entry_works_as_before(tmp_path):
    body, calls = run_step(tmp_path, HEADER + OK_ROW + UPDATE_ROW + MANIFESTS)
    assert len(writes(calls, "create")) == 1
    assert "beta-skill" in body and "UPDATE available (2026-12-01)" in body
    assert APPLY_SENTENCE in body
    assert "--apply <name>" in body
    assert REMOVED_SENTENCE not in body
    assert "REMOVED upstream" not in body


def test_both_kinds_give_both_rows_and_both_sentences(tmp_path):
    body, calls = run_step(tmp_path, HEADER + UPDATE_ROW + GONE_ROW + MANIFESTS + GONE_HEADING)
    assert len(writes(calls, "create")) == 1
    assert "UPDATE available (2026-12-01)" in body
    assert "REMOVED upstream: skills/gamma-skill" in body
    assert APPLY_SENTENCE in body and REMOVED_SENTENCE in body
    # The heading and the bare names under it are not copied: the rows are enough.
    assert "decide to drop the entry" not in body


def test_neither_closes_an_open_issue(tmp_path):
    body, calls = run_step(tmp_path, HEADER + OK_ROW + MANIFESTS, existing="7")
    assert body is None
    assert len(writes(calls, "close")) == 1
    assert "issue close 7 " in calls[-1]
    assert not writes(calls, "create") and not writes(calls, "edit")


def test_an_http_error_row_never_closes_an_open_issue(tmp_path):
    body, calls = run_step(tmp_path, HEADER + OK_ROW + ERROR_ROW + MANIFESTS, existing="7")
    assert body is None
    assert not writes(calls, "close") and not writes(calls, "edit") and not writes(calls, "create")


def test_an_http_error_row_beside_an_update_still_reports_the_update(tmp_path):
    body, calls = run_step(tmp_path, HEADER + UPDATE_ROW + ERROR_ROW + MANIFESTS, existing="7")
    assert len(writes(calls, "edit")) == 1
    assert not writes(calls, "close")
    assert "beta-skill" in body


def test_the_check_step_runs_under_bash_so_a_crash_fails_the_run():
    # `shell: bash` is `bash -eo pipefail`; without it `python ... | tee check.txt`
    # passes when python crashes and the next step reads a cut-short file.
    check = next(s for s in steps() if s.get("name") == "Check upstream")
    assert check.get("shell") == "bash"
    assert "| tee check.txt" in check["run"]


def test_neither_and_no_open_issue_does_nothing(tmp_path):
    body, calls = run_step(tmp_path, HEADER + OK_ROW + MANIFESTS)
    assert body is None
    assert not writes(calls, "create") and not writes(calls, "edit") and not writes(calls, "close")
