"""Keeps plugins/owner-queue/docs/how-it-works.md tied to the mod's source (#226).

The document cites each function it speaks of as a code span that ends in an
empty pair of parentheses, such as `refresh()`. This test reads the document and
the mod's source files under hooks/ (test files left out) as text, and fails
when:

* a cited function has no declaration in the source: a `function` of that
  name, or a `const` of that name bound to a function. Each such name is
  listed in the failure;
* the document cites no function at all;
* the document holds a line number: `line 12`, `lines 12-14`, or a file name
  followed by a colon and digits.

It searches the text and imports nothing, so a function that is not exported,
or one declared inside another (the pane's `shelves`, `part` and `row`), is
found all the same.

What it does not catch:

* a function that keeps its name and changes what it does. The document can
  then say something false and this test stays green;
* a rename of a cited function whose name another declaration under hooks/
  also holds, since all of hooks/ is searched as one text. Today that is
  `save`, `kindOf`, `clean`, `here` and `part`.

The steps of the document are read against the code at re-proof, and again by
whoever changes a function a step cites.

Standard library and pytest only.
"""

import re
from pathlib import Path

PLUGIN = Path(__file__).resolve().parent.parent / "plugins" / "owner-queue"
DOC = PLUGIN / "docs" / "how-it-works.md"
HOOKS = PLUGIN / "hooks"

# A code span whose whole text is a name and an empty pair of parentheses.
CITATION = re.compile(r"`([A-Za-z_$][\w$]*)\(\)`")

# `file name:digits`, `line 12`, `lines 12-14`.
LINE_NUMBER = re.compile(
    r"\blines?\s+\d+"
    r"|[\w.-]+\.(?:tsx?|jsx?|json|md|py|ya?ml|txt|sh):\d+",
    re.IGNORECASE,
)


def source_text(hooks: Path = HOOKS) -> str:
    """Every source file under hooks/ as one text; test files are left out."""
    files = sorted(
        path
        for path in hooks.rglob("*")
        if path.suffix in {".ts", ".tsx"} and ".test." not in path.name
    )
    return "\n".join(path.read_text(encoding="utf-8") for path in files)


def cited(doc: str) -> list[str]:
    """The function names the document cites, each once, in the order written."""
    return list(dict.fromkeys(CITATION.findall(doc)))


def is_declared(name: str, source: str) -> bool:
    """True when the source declares a function, or a function-valued const, of that name."""
    word = re.escape(name)
    as_function = re.search(rf"\bfunction\s+{word}\b", source)
    # `const name = (…) =>`, `const name = async x =>`, `const name = function`.
    as_const = re.search(
        rf"\bconst\s+{word}\s*(?::[^=\n]+)?=\s*"
        r"(?:async\s*)?(?:function\b|\([^)]*\)\s*(?::[^=>]+)?=>|[A-Za-z_$][\w$]*\s*=>)",
        source,
    )
    return bool(as_function or as_const)


def problems(doc: str, source: str) -> list[str]:
    """What is wrong with the document, one line each; empty when it holds up."""
    found: list[str] = []
    names = cited(doc)
    if not names:
        found.append("the document cites no function: write each as `name()`")
    for name in names:
        if not is_declared(name, source):
            found.append(f"cited function has no declaration in hooks/: {name}()")
    for number in LINE_NUMBER.finditer(doc):
        found.append(f"a line number stands in the document: {number.group(0)!r}")
    return found


def test_document_is_there():
    assert DOC.is_file(), f"missing: {DOC}"


def test_document_holds_up_against_the_source():
    found = problems(DOC.read_text(encoding="utf-8"), source_text())
    assert not found, "\n".join(found)


def test_a_renamed_cited_function_fails():
    # A scratch copy of the document with one cited name changed.
    doc = DOC.read_text(encoding="utf-8")
    name = cited(doc)[0]
    changed = doc.replace(f"`{name}()`", f"`{name}Renamed()`")
    found = problems(changed, source_text())
    assert f"cited function has no declaration in hooks/: {name}Renamed()" in found


def test_a_document_with_no_citation_fails():
    doc = DOC.read_text(encoding="utf-8")
    found = problems(CITATION.sub(lambda one: f"`{one.group(1)}`", doc), source_text())
    assert any("cites no function" in line for line in found)


def test_a_line_number_fails():
    for text in ("see line 12", "see lines 12-14", "see register.tsx:120"):
        assert any("line number" in line for line in problems(text, "")), text


def test_declarations_are_found_in_each_form():
    source = "\n".join(
        [
            "export async function refresh($: Engine): Promise<Queue> {}",
            "function shift<T>($: Engine) {}",
            "const two = (n: number) => String(n)",
            "const recordPath = ($: Engine, id: string) =>",
            "  `${id}`",
            "const part = (",
            "  mine: Item[],",
            ") => (<Box />)",
            "const quick = async x => x",
            "const named = function () {}",
        ]
    )
    for name in ("refresh", "shift", "two", "recordPath", "part", "quick", "named"):
        assert is_declared(name, source), name
    for name in ("rekey", "refres", "sift"):
        assert not is_declared(name, source), name


def test_a_const_that_is_not_a_function_is_not_found():
    assert not is_declared("EVERY_MS", "const EVERY_MS = 15000")
    assert not is_declared("queue", "const queue = atom(ref, EMPTY)")
