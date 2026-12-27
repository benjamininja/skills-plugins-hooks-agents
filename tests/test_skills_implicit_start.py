"""A skill the model may start against its upstream's wish needs a written override.

A vendored skill's agents/openai.yaml says what upstream intends. When it says
allow_implicit_invocation: false, and the SKILL.md here has no
disable-model-invocation: true, the model may start a skill upstream wanted
manual. ADR-0006 allows that on purpose for some skills, but the override must
be written down: a known_local_edits reason in vendor-skills.json that names
disable-model-invocation.

The rule names no skill. A skill in forks[] or with no entry has no
known_local_edits, so no override is written down for it, and it fails.
"""
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
FLAG = "disable-model-invocation"


def _frontmatter(skill_md):
    text = skill_md.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return {}
    return yaml.safe_load(text.split("---", 2)[1]) or {}


def implicit_start_skills(root):
    """Names of skills whose openai.yaml forbids implicit start but whose SKILL.md allows it."""
    found = []
    for openai in sorted(Path(root).glob("skills/*/agents/openai.yaml")):
        data = yaml.safe_load(openai.read_text(encoding="utf-8")) or {}
        policy = data.get("policy") if isinstance(data.get("policy"), dict) else {}
        value = policy.get("allow_implicit_invocation", data.get("allow_implicit_invocation"))
        if value is not False:
            continue
        skill_dir = openai.parent.parent
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.exists():
            continue
        if _frontmatter(skill_md).get(FLAG) is True:
            continue
        found.append(skill_dir.name)
    return found


def override_written_down(root, name):
    """True when a known_local_edits reason of the skill's entry names disable-model-invocation."""
    catalog = json.loads((Path(root) / "vendor-skills.json").read_text(encoding="utf-8"))
    for entry in catalog.get("skills", []):
        if entry.get("local_path") == f"skills/{name}" or entry.get("name") == name:
            return any(
                FLAG in str(edit.get("reason", ""))
                for edit in entry.get("known_local_edits", [])
            )
    return False  # no entry, or a forks[] entry: no known_local_edits to read


def unrecorded_overrides(root):
    return [n for n in implicit_start_skills(root) if not override_written_down(root, n)]


def test_every_implicit_start_override_is_written_down():
    missing = unrecorded_overrides(ROOT)
    assert not missing, (
        f"model may start {missing} against upstream's allow_implicit_invocation: false, "
        f"and no known_local_edits reason in vendor-skills.json names {FLAG}"
    )


def _catalog(tmp_path, reasons, *, flag=False, fork=False):
    skill = tmp_path / "skills" / "demo"
    (skill / "agents").mkdir(parents=True)
    (skill / "agents" / "openai.yaml").write_text(
        "policy:\n  allow_implicit_invocation: false\n", encoding="utf-8"
    )
    extra = f"{FLAG}: true\n" if flag else ""
    (skill / "SKILL.md").write_text(
        f"---\nname: demo\ndescription: d\n{extra}---\nbody\n", encoding="utf-8"
    )
    entry = {"name": "demo", "local_path": "skills/demo"}
    data = {"skills": [], "forks": []}
    if fork:
        data["forks"].append(entry)
    else:
        entry["known_local_edits"] = [{"file": "SKILL.md", "reason": r} for r in reasons]
        data["skills"].append(entry)
    (tmp_path / "vendor-skills.json").write_text(json.dumps(data), encoding="utf-8")
    return tmp_path


def test_fails_when_no_reason_is_written(tmp_path):
    assert unrecorded_overrides(_catalog(tmp_path, [])) == ["demo"]


def test_fails_when_the_entry_is_for_another_reason(tmp_path):
    root = _catalog(tmp_path, ["/code-review -> /two-axis-code-review (fork rename)"])
    assert unrecorded_overrides(root) == ["demo"]


def test_passes_when_a_reason_names_the_flag(tmp_path):
    root = _catalog(tmp_path, ["disable-model-invocation removed per ADR-0006"])
    assert unrecorded_overrides(root) == []


def test_skill_with_the_flag_is_not_found(tmp_path):
    assert implicit_start_skills(_catalog(tmp_path, [], flag=True)) == []


def test_fork_has_no_override_written_down(tmp_path):
    assert unrecorded_overrides(_catalog(tmp_path, [], fork=True)) == ["demo"]
