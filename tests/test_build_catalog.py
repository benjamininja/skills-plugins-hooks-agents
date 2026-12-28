"""tools/build_catalog.py lists the plugins authored here (#518)."""
import importlib.util
import json
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "tools" / "build_catalog.py"


def load():
    spec = importlib.util.spec_from_file_location("build_catalog", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def make_tree(root: Path, plugins: dict[str, str]) -> None:
    (root / "skills").mkdir()
    (root / "manifest.json").write_text(
        json.dumps({"_tag_taxonomy": {"stage": ["a"], "domain": ["b"]}, "skills": [], "hooks": []}),
        encoding="utf-8",
    )
    (root / "vendor-skills.json").write_text(
        json.dumps({
            "skills": [],
            "forks": [],
            "plugin_manifests_only": [
                {"name": "m1", "repo": "o/r", "_comment": "A note."},
                {"name": "m2", "repo": "o/r", "_comment": "Another."},
            ],
        }),
        encoding="utf-8",
    )
    for name, desc in plugins.items():
        d = root / "plugins" / name / ".claude-plugin"
        d.mkdir(parents=True)
        (d / "plugin.json").write_text(
            json.dumps({"name": name, "version": "9.9.9", "description": desc}), encoding="utf-8"
        )
    # a plugin folder with no manifest is not listed
    (root / "plugins" / "fabric-collection").mkdir(parents=True, exist_ok=True)


def build(tmp_path, plugins):
    make_tree(tmp_path, plugins)
    mod = load()
    mod.ROOT = tmp_path
    mod.OUT = tmp_path / "CATALOG.md"
    assert mod.main() == 0
    return mod.OUT.read_text(encoding="utf-8")


def test_authored_plugins_listed_sorted_without_version(tmp_path):
    text = build(tmp_path, {"zeta": "Z does a | b. More text.", "alpha": "Alpha does a. Second."})
    section = text.split("## Plugins (authored here)")[1].split("## Plugins (manifest-only)")[0]
    assert "| **alpha** | Alpha does a. |" in section
    assert "| **zeta** | Z does a \\| b. |" in section
    assert section.index("alpha") < section.index("zeta")
    assert "9.9.9" not in text
    assert "fabric-collection" not in section
    assert "- **Plugins authored here** (2)" in text
    assert "- **Plugins** (2, manifest-only)" in text


def test_vendor_cache_count_zero_without_folder(tmp_path):
    text = build(tmp_path, {"alpha": "Alpha does a."})
    assert "- **Vendor cache** (0)" in text


def test_vendor_cache_count_one_folder(tmp_path):
    (tmp_path / "vendor-cache" / "some-skill").mkdir(parents=True)
    (tmp_path / "vendor-cache" / "a-file.txt").write_text("not a folder", encoding="utf-8")
    text = build(tmp_path, {"alpha": "Alpha does a."})
    assert "- **Vendor cache** (1)" in text


def test_second_build_changes_nothing(tmp_path):
    first = build(tmp_path, {"alpha": "Alpha does a."})
    mod = load()
    mod.ROOT = tmp_path
    mod.OUT = tmp_path / "CATALOG.md"
    assert mod.main() == 0
    assert mod.OUT.read_text(encoding="utf-8") == first
