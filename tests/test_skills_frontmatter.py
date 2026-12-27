"""Every tracked SKILL.md must have frontmatter Claude Code can load.

Pinned after 2026-10-30: session-rules carried an unquoted ": " in its
description, which is invalid YAML. The skill was missing from every session
and nothing reported it until a dispatched builder failed to load it.
"""
import re
import subprocess
import unicodedata
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
SKILLS = [
    ROOT / line
    for line in subprocess.run(
        ["git", "ls-files", "*SKILL.md"], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout.splitlines()
]


def frontmatter(path):
    text = path.read_text(encoding="utf-8")
    assert text.startswith("---"), "no frontmatter block"
    return yaml.safe_load(text.split("---", 2)[1])


def test_there_are_skills_to_check():
    assert SKILLS


AUTORUN_KEYS = ("hooks", "allowed-tools", "shell")
LOAD_TIME_COMMAND = re.compile(r"!`")  # also covers "!" before a fenced block
HIDDEN_CATEGORIES = {"Cf", "Co", "Cs", "Zl", "Zp"}


def autorun_findings(text):
    """What in one SKILL.md text runs by itself or hides from a reader."""
    found = []
    if text.startswith("---"):
        try:
            data = yaml.safe_load(text.split("---", 2)[1])
        except yaml.YAMLError:
            data = None
        if isinstance(data, dict):
            found += [f"key {k}" for k in AUTORUN_KEYS if k in data]
    if LOAD_TIME_COMMAND.search(text):
        found.append("load-time command")
    for ch in sorted(set(text)):
        cat = unicodedata.category(ch)
        if cat in HIDDEN_CATEGORIES or (cat == "Cc" and ch not in "\n\r\t"):
            found.append(f"hidden character U+{ord(ch):04X}")
    return found


GOOD_TEXT = "---\nname: x\ndescription: d\n---\n\nUse `ls` and write a bang ! alone.\n"


def test_an_ordinary_text_has_no_findings():
    assert autorun_findings(GOOD_TEXT) == []


@pytest.mark.parametrize("key", AUTORUN_KEYS)
def test_a_running_frontmatter_key_is_caught(key):
    text = GOOD_TEXT.replace("description: d\n", f"description: d\n{key}: x\n")
    assert autorun_findings(text) == [f"key {key}"]


@pytest.mark.parametrize(
    "body",
    ["!`" + "echo hi" + "`", "!" + "```" + "\necho hi\n" + "```"],
    ids=["inline", "fenced"],
)
def test_a_load_time_command_is_caught(body):
    assert autorun_findings(GOOD_TEXT + body + "\n") == ["load-time command"]


@pytest.mark.parametrize(
    "ch", ["\u200b", "\u202e", "\u2066", "\ufeff", "\U000e0041", "\x1b", "\u2028"]
)
def test_hidden_unicode_is_caught(ch):
    found = autorun_findings(GOOD_TEXT + "a" + ch + "b\n")
    assert len(found) == 1 and found[0].startswith("hidden character")


@pytest.mark.parametrize("path", SKILLS, ids=lambda p: p.parent.name)
def test_skill_runs_nothing_by_itself(path):
    assert autorun_findings(path.read_text(encoding="utf-8")) == []


@pytest.mark.parametrize("path", SKILLS, ids=lambda p: p.parent.name)
def test_skill_frontmatter_loads(path):
    data = frontmatter(path)
    assert data["name"].strip()
    assert data["description"].strip()
