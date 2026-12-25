"""The threat-model-review workflow opens the three-monthly ADR-0018 issue (#203)."""

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
WORKFLOW = ROOT / ".github" / "workflows" / "threat-model-review.yml"
TITLE = "Threat model: the three-monthly review (ADR-0018)"


def _load():
    return yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))


def _steps():
    jobs = _load()["jobs"]
    assert len(jobs) == 1
    (job,) = jobs.values()
    return job, job["steps"]


def _script():
    _, steps = _steps()
    assert len(steps) == 1
    return steps[0]["run"]


def test_triggers():
    data = _load()
    on = data["on"] if "on" in data else data[True]
    assert on["schedule"] == [{"cron": "23 13 1 1,4,7,10 *"}]
    assert "workflow_dispatch" in on


def test_permissions_only_issues_write():
    assert _load()["permissions"] == {"issues": "write"}


def test_no_action_used():
    job, steps = _steps()
    assert job["runs-on"] == "ubuntu-latest"
    assert all("uses" not in s for s in steps)


def test_script_compares_title_and_author():
    data_job, _ = _steps()
    script = _script()
    assert data_job["env"]["ISSUE_TITLE"] == TITLE
    assert "app/github-actions" in script
    assert ".title == $t" in script
    assert "--json number,title,author" in script
    assert "--limit 1000" in script
    assert "--app" not in script and "--author" not in script


def test_body_first_line_and_adr_link():
    script = _script()
    body = script.split("<<EOF\n", 1)[1].split("\nEOF", 1)[0]
    assert body.splitlines()[0] == "Tier: none (owner-led)"
    link = re.search(r"https://github\.com/benjamininja/skills-plugins-hooks-agents/blob/main/(\S+\.md)", body)
    assert link, "body links no ADR file"
    assert (ROOT / link.group(1)).is_file()
