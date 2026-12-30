"""The marketplace file offers single skills only (#625, ADR-0011 Revision 5)."""

import json
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent
MARKETPLACE = REPO / ".claude-plugin" / "marketplace.json"

ENTRY_KEYS = {"name", "source", "description"}
BANNED_DIRS = (".claude-plugin", "hooks", "commands", "skills")
BANNED_FILES = (".mcp.json", ".lsp.json")


def head_problems(skill_md):
    """Return the rule breaks of a SKILL.md head: not YAML, or a hooks key."""
    text = skill_md.read_text(encoding="utf-8").replace("\r\n", "\n")
    parts = text.split("---\n", 2)
    if not text.startswith("---\n") or len(parts) < 3:
        return ["head is missing"]
    try:
        head = yaml.safe_load(parts[1])
    except yaml.YAMLError:
        return ["head is not YAML"]
    if not isinstance(head, dict):
        return ["head is not a mapping"]
    if "hooks" in head:
        return ["head has a hooks key"]
    return []


def entry_problems(entry, root):
    """Return the list of rule breaks of one entry, read against root."""
    problems = []
    if set(entry) != ENTRY_KEYS:
        problems.append(f"keys {sorted(entry)} differ from {sorted(ENTRY_KEYS)}")
    name = entry.get("name")
    if entry.get("source") != f"./skills/{name}":
        problems.append(f"source {entry.get('source')!r} is not ./skills/{name}")
    folder = root / "skills" / str(name)
    skill_md = folder / "SKILL.md"
    if not skill_md.is_file():
        problems.append("no SKILL.md")
    else:
        problems.extend(head_problems(skill_md))
    for d in BANNED_DIRS:
        if (folder / d).exists():
            problems.append(f"holds {d}/")
    for f in BANNED_FILES:
        if (folder / f).exists():
            problems.append(f"holds {f}")
    agents = folder / "agents"
    if agents.is_dir() and any(agents.rglob("*.md")):
        problems.append("holds agents/*.md")
    return problems


def test_every_entry_is_a_single_skill():
    data = json.loads(MARKETPLACE.read_text(encoding="utf-8"))
    assert "version" not in data
    assert data["plugins"]
    for entry in data["plugins"]:
        assert entry_problems(entry, REPO) == [], entry["name"]


def _skill(root, name="demo"):
    folder = root / "skills" / name
    folder.mkdir(parents=True)
    (folder / "SKILL.md").write_text("---\nname: demo\n---\n", encoding="utf-8")
    return folder


def _entry(name="demo"):
    return {"name": name, "source": f"./skills/{name}", "description": "d"}


def test_clean_made_up_entry_passes(tmp_path):
    _skill(tmp_path)
    assert entry_problems(_entry(), tmp_path) == []


def test_extra_key_fails(tmp_path):
    _skill(tmp_path)
    entry = _entry()
    entry["hooks"] = "./hooks"
    assert entry_problems(entry, tmp_path)


def test_head_with_hooks_key_fails(tmp_path):
    folder = _skill(tmp_path)
    (folder / "SKILL.md").write_text(
        "---\nname: demo\nhooks:\n  Stop: []\n---\n", encoding="utf-8"
    )
    assert entry_problems(_entry(), tmp_path)


def test_head_that_is_not_yaml_fails(tmp_path):
    folder = _skill(tmp_path)
    (folder / "SKILL.md").write_text(
        "---\nname: [unclosed\n---\n", encoding="utf-8"
    )
    assert entry_problems(_entry(), tmp_path)


def test_folder_with_hooks_fails(tmp_path):
    (_skill(tmp_path) / "hooks").mkdir()
    assert entry_problems(_entry(), tmp_path)
