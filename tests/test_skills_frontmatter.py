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
    block = frontmatter_block(text)
    assert block is not None, "no frontmatter block"
    return yaml.safe_load(block)


def test_there_are_skills_to_check():
    assert SKILLS


AUTORUN_KEYS = ("hooks", "allowed-tools", "shell")
# Inline form (bang, then a command in backticks; also a bang before a fence)
# and the documented multi-line form (a fence directly followed by a bang).
LOAD_TIME_COMMAND = re.compile(r"!`|`{3}!")
FRONTMATTER = re.compile(r"\A---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|\Z)", re.DOTALL)
HIDDEN_CATEGORIES = {"Cf", "Co", "Cs", "Zl", "Zp"}
# Invisible characters that stand in other categories.
HIDDEN_CODEPOINTS = {0x034F, 0x115F, 0x1160, 0x3164, 0xFFA0, 0x2800,
                     0x180B, 0x180C, 0x180D, 0x180F, 0x17B4, 0x17B5}
HIDDEN_RANGES = (
    (0xFE00, 0xFE0F),      # variation selectors
    (0xE0100, 0xE01EF),    # variation selectors supplement
)
IGNORABLE_RANGES = ((0x2065, 0x2065), (0xFFF0, 0xFFF8), (0xE0000, 0xE0FFF))
EMOJI_SELECTOR = 0xFE0F


def frontmatter_block(text):
    """The frontmatter text between the two marker lines, or None."""
    m = FRONTMATTER.match(text)
    return m.group(1) if m else None


def is_hidden(text, i):
    ch = text[i]
    cp = ord(ch)
    cat = unicodedata.category(ch)
    if cp == EMOJI_SELECTOR:
        # One selector directly after a symbol character is an ordinary emoji.
        return not (i > 0 and unicodedata.category(text[i - 1]).startswith("S"))
    if cat in HIDDEN_CATEGORIES or (cat == "Cc" and ch not in "\n\r\t"):
        return True
    if cp in HIDDEN_CODEPOINTS:
        return True
    if any(lo <= cp <= hi for lo, hi in HIDDEN_RANGES):
        return True
    return cat == "Cn" and any(lo <= cp <= hi for lo, hi in IGNORABLE_RANGES)


def autorun_findings(text):
    """What in one SKILL.md text runs by itself or hides from a reader."""
    found = []
    block = frontmatter_block(text)
    if block is not None:
        try:
            data = yaml.safe_load(block)
        except yaml.YAMLError:
            data = None
        if isinstance(data, dict):
            found += [f"key {k}" for k in AUTORUN_KEYS if k in data]
    if LOAD_TIME_COMMAND.search(text):
        found.append("load-time command")
    seen = set()
    for i, ch in enumerate(text):
        if ch not in seen and is_hidden(text, i):
            seen.add(ch)
            found.append(f"hidden character U+{ord(ch):04X}")
    return found


GOOD_TEXT = "---\nname: x\ndescription: d\n---\n\nUse `ls` and write a bang ! alone.\n"


def test_an_ordinary_text_has_no_findings():
    assert autorun_findings(GOOD_TEXT) == []


@pytest.mark.parametrize("key", AUTORUN_KEYS)
def test_a_running_frontmatter_key_is_caught(key):
    text = GOOD_TEXT.replace("description: d\n", f"description: d\n{key}: x\n")
    assert autorun_findings(text) == [f"key {key}"]


FENCE = "`" * 3


@pytest.mark.parametrize(
    "body",
    [
        "!`" + "echo hi" + "`",
        "!" + FENCE + "\necho hi\n" + FENCE,
        FENCE + "!\necho hi\n" + FENCE,
        FENCE + "!bash\necho hi\n" + FENCE,
    ],
    ids=["inline", "bang-before-fence", "documented-fenced", "documented-fenced-lang"],
)
def test_a_load_time_command_is_caught(body):
    assert autorun_findings(GOOD_TEXT + body + "\n") == ["load-time command"]


def test_an_ordinary_fence_is_not_a_load_time_command():
    text = GOOD_TEXT + FENCE + "bash\necho hi\n" + FENCE + "\n"
    assert autorun_findings(text) == []


@pytest.mark.parametrize(
    "ch",
    [
        "\u200b", "\u202e", "\u2066", "\ufeff", "\U000e0041", "\x1b", "\u2028",
        "\ufe00", "\ufe0e", "\ufe0f", "\U000e0100", "\U000e01ef",
        "\u034f", "\u115f", "\u1160", "\u3164", "\uffa0", "\u2800",
        "\u2065", "\U000e0080",
        "\u180b", "\u180c", "\u180d", "\u180f", "\u17b4", "\u17b5",
    ],
)
def test_hidden_unicode_is_caught(ch):
    found = autorun_findings(GOOD_TEXT + "a" + ch + "b\n")
    assert len(found) == 1 and found[0].startswith("hidden character")


def test_an_emoji_selector_after_a_symbol_passes():
    assert autorun_findings(GOOD_TEXT + "ok \u26a0\ufe0f and \u2705\ufe0f\n") == []


@pytest.mark.parametrize("tail", ["\ufe0f", "\ufe00", "\u200b"])
def test_a_second_selector_after_an_emoji_is_caught(tail):
    found = autorun_findings(GOOD_TEXT + "\u26a0\ufe0f" + tail + "\n")
    assert len(found) == 1 and found[0].startswith("hidden character")


def test_a_selector_after_a_letter_is_caught():
    found = autorun_findings(GOOD_TEXT + "a\ufe0f\n")
    assert len(found) == 1 and found[0].startswith("hidden character")


def test_a_key_after_a_dashes_inside_a_value_is_caught():
    text = "---\nname: x\ndescription: a --- b\nhooks: y\n---\n\nbody\n"
    assert autorun_findings(text) == ["key hooks"]


@pytest.mark.parametrize("path", SKILLS, ids=lambda p: p.parent.name)
def test_skill_runs_nothing_by_itself(path):
    assert autorun_findings(path.read_text(encoding="utf-8")) == []


@pytest.mark.parametrize("path", SKILLS, ids=lambda p: p.parent.name)
def test_skill_frontmatter_loads(path):
    data = frontmatter(path)
    assert data["name"].strip()
    assert data["description"].strip()
