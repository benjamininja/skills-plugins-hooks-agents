import copy
import importlib.util
import json
import sys
import urllib.error
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location(
    "update_vendor_skills", ROOT / "tools" / "update_vendor_skills.py"
)
tus = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tus)

OLD = "a" * 40
NEW = "b" * 40
SKILL_PATH = "skills/s"
BUNDLE_PATH = "plugins/m/plugin.json"


def not_found(url):
    return urllib.error.HTTPError(url, 404, "Not Found", {}, None)


class FakeGitHub:
    def __init__(self):
        self.latest = {}
        self.contents = {}
        self.blobs = {}
        self.trees = {}
        self.calls = []

    def api(self, path, params=None):
        self.calls.append((path, params))
        if path.endswith("/commits"):
            sha = self.latest.get(params["path"])
            if sha is None:
                return []
            return [{"sha": sha, "commit": {"committer": {"date": "2026-11-01T00:00:00Z"}}}]
        if "/contents/" in path:
            key = path.split("/contents/", 1)[1]
            if key not in self.contents:
                raise not_found(path)
            return self.contents[key]
        if "/git/trees/" in path:
            return {"tree": self.trees[path.rsplit("/", 1)[1]], "truncated": False}
        raise AssertionError(f"unmocked GitHub call: {path}")

    def fetch_bytes(self, url):
        return self.blobs[url]


def file_item(path, blob_key):
    return {
        "type": "file",
        "name": path.rsplit("/", 1)[1],
        "path": path,
        "download_url": blob_key,
    }


@pytest.fixture
def world(tmp_path, monkeypatch):
    manifest = {
        "skills": [
            {
                "name": "s",
                "repo": "o/r",
                "branch": "main",
                "pinned_ref": OLD[:7],
                "pinned_commit": OLD,
                "source_path": SKILL_PATH,
                "local_path": "skills/s",
            }
        ],
        "plugin_manifests_only": [
            {
                "name": "m",
                "repo": "o/r",
                "branch": "main",
                "pinned_ref": OLD[:7],
                "pinned_commit": OLD,
                "source_path": BUNDLE_PATH,
                "local_path": "plugins/m.plugin.json",
            }
        ],
    }
    manifest_path = tmp_path / "vendor-skills.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    (tmp_path / "skills" / "s").mkdir(parents=True)
    (tmp_path / "skills" / "s" / "SKILL.md").write_bytes(b"old")
    (tmp_path / "plugins").mkdir()
    (tmp_path / "plugins" / "m.plugin.json").write_bytes(b"old-bundle")

    gh = FakeGitHub()
    monkeypatch.setattr(tus, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(tus, "MANIFEST_PATH", manifest_path)
    monkeypatch.setattr(tus, "api", gh.api)
    monkeypatch.setattr(tus, "fetch_bytes", gh.fetch_bytes)
    monkeypatch.setattr(tus, "_tree_cache", {})
    gh.root = tmp_path
    gh.manifest_path = manifest_path
    gh.manifest = manifest
    return gh


def removed_upstream(gh):
    gh.latest[SKILL_PATH] = NEW
    gh.latest[BUNDLE_PATH] = NEW


@pytest.mark.parametrize(
    "name, path",
    [("s", SKILL_PATH), ("m", BUNDLE_PATH)],
)
def test_apply_reports_removed_upstream_and_changes_nothing(world, name, path):
    removed_upstream(world)
    before = world.manifest_path.read_bytes()
    with pytest.raises(SystemExit) as exc:
        tus.apply_update(name)
    assert exc.value.code == f"REMOVED upstream: {path}"
    assert world.manifest_path.read_bytes() == before
    assert (world.root / "skills" / "s" / "SKILL.md").read_bytes() == b"old"
    assert (world.root / "plugins" / "m.plugin.json").read_bytes() == b"old-bundle"


def test_apply_path_never_on_upstream_is_also_removed(world):
    with pytest.raises(SystemExit) as exc:
        tus.apply_update("s")
    assert exc.value.code == f"REMOVED upstream: {SKILL_PATH}"


def test_apply_removed_exits_nonzero_through_main(world, monkeypatch):
    removed_upstream(world)
    monkeypatch.setattr(sys, "argv", ["update_vendor_skills.py", "--apply", "m"])
    with pytest.raises(SystemExit) as exc:
        tus.main()
    assert exc.value.code not in (0, None)


def test_apply_backstop_when_download_hits_404(world, monkeypatch):
    world.latest[SKILL_PATH] = NEW
    world.contents[SKILL_PATH] = [file_item("skills/s/SKILL.md", "u:skill")]
    world.trees[OLD] = [
        {"path": "skills/s/SKILL.md", "type": "blob", "sha": tus.blob_sha(b"old")}
    ]

    def gone(*args, **kwargs):
        raise not_found("contents")

    monkeypatch.setattr(tus, "download_tree", gone)
    with pytest.raises(SystemExit) as exc:
        tus.apply_update("s", NEW)
    assert exc.value.code == f"REMOVED upstream: {SKILL_PATH}"
    assert (world.root / "skills" / "s" / "SKILL.md").read_bytes() == b"old"


def test_check_reports_removed_instead_of_update(world, capsys):
    removed_upstream(world)
    tus.check(with_drift=False)
    out = capsys.readouterr().out
    assert f"REMOVED upstream: {SKILL_PATH}" in out
    assert f"REMOVED upstream: {BUNDLE_PATH}" in out
    assert "UPDATE available" not in out
    assert "Compare links" not in out


def test_check_still_reports_a_real_update(world, capsys):
    world.latest[SKILL_PATH] = NEW
    world.contents[SKILL_PATH] = [file_item("skills/s/SKILL.md", "u:skill")]
    world.latest[BUNDLE_PATH] = OLD
    tus.check(with_drift=False)
    out = capsys.readouterr().out
    assert "UPDATE available" in out
    assert "REMOVED" not in out


def test_apply_manifest_entry_downloads_file_and_moves_pin(world):
    world.latest[BUNDLE_PATH] = NEW
    world.contents[BUNDLE_PATH] = file_item(BUNDLE_PATH, "u:bundle")
    world.blobs["u:bundle"] = b"new-bundle"
    skills_before = copy.deepcopy(world.manifest["skills"])

    tus.apply_update("m", NEW)

    assert (world.root / "plugins" / "m.plugin.json").read_bytes() == b"new-bundle"
    saved = json.loads(world.manifest_path.read_text(encoding="utf-8"))
    entry = saved["plugin_manifests_only"][0]
    assert entry["pinned_commit"] == NEW
    assert entry["pinned_ref"] == NEW[:7]
    assert entry["source_path"] == BUNDLE_PATH
    assert entry["local_path"] == "plugins/m.plugin.json"
    assert saved["skills"] == skills_before
    assert (world.root / "skills" / "s" / "SKILL.md").read_bytes() == b"old"


def test_apply_manifest_entry_already_at_pin_writes_nothing(world, capsys):
    world.latest[BUNDLE_PATH] = OLD
    before = world.manifest_path.read_bytes()

    tus.apply_update("m")

    assert "nothing to do" in capsys.readouterr().out
    assert world.manifest_path.read_bytes() == before
    assert (world.root / "plugins" / "m.plugin.json").read_bytes() == b"old-bundle"


def test_apply_unknown_name_names_both_sections(world):
    with pytest.raises(SystemExit) as exc:
        tus.apply_update("nope")
    assert "plugin_manifests_only" in exc.value.code


def test_apply_skill_still_re_vendors_and_re_pins(world):
    world.latest[SKILL_PATH] = NEW
    world.contents[SKILL_PATH] = [file_item("skills/s/SKILL.md", "u:skill")]
    world.blobs["u:skill"] = b"new"
    world.trees[OLD] = [
        {"path": "skills/s/SKILL.md", "type": "blob", "sha": tus.blob_sha(b"old")}
    ]

    tus.apply_update("s", NEW)

    assert (world.root / "skills" / "s" / "SKILL.md").read_bytes() == b"new"
    saved = json.loads(world.manifest_path.read_text(encoding="utf-8"))
    assert saved["skills"][0]["pinned_commit"] == NEW
    assert saved["plugin_manifests_only"][0]["pinned_commit"] == OLD


# ------------------------------------------------ unsafe items in a download --

BAD_NAMES = ["..", ".", "..\\evil", "../evil", "a/b", "a\\b", "C:evil", "C:\\evil"]
SUB_PATH = "skills/s/sub"


def stage_in(world, monkeypatch):
    area = world.root / "stage-area"
    area.mkdir()

    def fake_mkdtemp(prefix=""):
        d = area / (prefix + "x")
        d.mkdir()
        return str(d)

    monkeypatch.setattr(tus.tempfile, "mkdtemp", fake_mkdtemp)
    return area


def prepare_update(world):
    world.latest[SKILL_PATH] = NEW
    world.trees[OLD] = [
        {"path": "skills/s/SKILL.md", "type": "blob", "sha": tus.blob_sha(b"old")}
    ]
    world.blobs["u:skill"] = b"new"
    world.blobs["u:deep"] = b"deep"


def assert_untouched(world, area):
    assert (world.root / "skills" / "s" / "SKILL.md").read_bytes() == b"old"
    saved = json.loads(world.manifest_path.read_text(encoding="utf-8"))
    assert saved["skills"][0]["pinned_commit"] == OLD
    assert list(area.iterdir()) == []
    assert not (world.root / "evil").exists()
    assert not (world.root.parent / "evil").exists()
    assert not (world.root / "skills" / "evil").exists()


@pytest.mark.parametrize("bad", BAD_NAMES)
@pytest.mark.parametrize("level", ["top", "nested"])
def test_apply_stops_on_unsafe_file_name(world, monkeypatch, bad, level):
    prepare_update(world)
    area = stage_in(world, monkeypatch)
    good = file_item("skills/s/SKILL.md", "u:skill")
    evil = {"type": "file", "name": bad, "path": f"{SKILL_PATH}/x", "download_url": "u:skill"}
    if level == "top":
        world.contents[SKILL_PATH] = [good, evil]
    else:
        world.contents[SKILL_PATH] = [
            good, {"type": "dir", "name": "sub", "path": SUB_PATH}]
        world.contents[SUB_PATH] = [file_item(SUB_PATH + "/ok.md", "u:deep"), evil]
    with pytest.raises(SystemExit) as exc:
        tus.apply_update("s", NEW)
    assert exc.value.code not in (0, None)
    assert repr(bad) in str(exc.value.code)
    assert_untouched(world, area)


@pytest.mark.parametrize("bad", BAD_NAMES)
def test_apply_stops_on_unsafe_dir_name(world, monkeypatch, bad):
    prepare_update(world)
    area = stage_in(world, monkeypatch)
    world.contents[SKILL_PATH] = [
        file_item("skills/s/SKILL.md", "u:skill"),
        {"type": "dir", "name": bad, "path": SUB_PATH},
    ]
    world.contents[SUB_PATH] = [file_item(SUB_PATH + "/ok.md", "u:deep")]
    with pytest.raises(SystemExit) as exc:
        tus.apply_update("s", NEW)
    assert exc.value.code not in (0, None)
    assert repr(bad) in str(exc.value.code)
    assert_untouched(world, area)


@pytest.mark.parametrize("kind", ["symlink", "submodule", "other", None])
@pytest.mark.parametrize("level", ["top", "nested"])
def test_apply_stops_on_item_of_another_type(world, monkeypatch, kind, level):
    prepare_update(world)
    area = stage_in(world, monkeypatch)
    odd = {"type": kind, "name": "odd", "path": f"{SKILL_PATH}/odd", "download_url": "u:skill"}
    good = file_item("skills/s/SKILL.md", "u:skill")
    if level == "top":
        world.contents[SKILL_PATH] = [good, odd]
    else:
        world.contents[SKILL_PATH] = [
            good, {"type": "dir", "name": "sub", "path": SUB_PATH}]
        world.contents[SUB_PATH] = [odd]
    with pytest.raises(SystemExit) as exc:
        tus.apply_update("s", NEW)
    assert exc.value.code not in (0, None)
    assert "'odd'" in str(exc.value.code)
    assert_untouched(world, area)


@pytest.mark.parametrize("url", [None, "missing"])
@pytest.mark.parametrize("level", ["top", "nested"])
def test_apply_stops_on_a_file_with_no_download_address(world, monkeypatch, url, level):
    prepare_update(world)
    area = stage_in(world, monkeypatch)
    odd = {"type": "file", "name": "odd", "path": f"{SKILL_PATH}/odd"}
    if url is None:
        odd["download_url"] = None
    good = file_item("skills/s/SKILL.md", "u:skill")
    if level == "top":
        world.contents[SKILL_PATH] = [good, odd]
    else:
        world.contents[SKILL_PATH] = [
            good, {"type": "dir", "name": "sub", "path": SUB_PATH}]
        world.contents[SUB_PATH] = [odd]
    with pytest.raises(SystemExit) as exc:
        tus.apply_update("s", NEW)
    assert exc.value.code not in (0, None)
    assert "'odd'" in str(exc.value.code)
    assert_untouched(world, area)


def test_download_tree_stops_on_a_path_outside_the_root(world, tmp_path):
    world.contents[SKILL_PATH] = [file_item("skills/s/SKILL.md", "u:skill")]
    world.blobs["u:skill"] = b"new"
    inside = tmp_path / "inside"
    outside = tmp_path / "outside"
    with pytest.raises(SystemExit) as exc:
        tus.download_tree("o/r", SKILL_PATH, NEW, outside, root=inside)
    assert "'SKILL.md'" in str(exc.value.code)
    assert not outside.exists()


def test_apply_ordinary_nested_folder_still_downloads(world, monkeypatch):
    prepare_update(world)
    stage_in(world, monkeypatch)
    world.contents[SKILL_PATH] = [
        file_item("skills/s/SKILL.md", "u:skill"),
        {"type": "dir", "name": "sub", "path": SUB_PATH},
    ]
    world.contents[SUB_PATH] = [
        file_item(SUB_PATH + "/deep.md", "u:deep"),
        {"type": "dir", "name": "more", "path": SUB_PATH + "/more"},
    ]
    world.contents[SUB_PATH + "/more"] = [file_item(SUB_PATH + "/more/x.md", "u:deep")]

    tus.apply_update("s", NEW)

    base = world.root / "skills" / "s"
    assert (base / "SKILL.md").read_bytes() == b"new"
    assert (base / "sub" / "deep.md").read_bytes() == b"deep"
    assert (base / "sub" / "more" / "x.md").read_bytes() == b"deep"
    saved = json.loads(world.manifest_path.read_text(encoding="utf-8"))
    assert saved["skills"][0]["pinned_commit"] == NEW


# ------------------------------------------------- the named commit (--at) --

OTHER = "c" * 40


def set_up_both(world):
    world.latest[SKILL_PATH] = NEW
    world.contents[SKILL_PATH] = [file_item("skills/s/SKILL.md", "u:skill")]
    world.blobs["u:skill"] = b"new"
    world.trees[OLD] = [
        {"path": "skills/s/SKILL.md", "type": "blob", "sha": tus.blob_sha(b"old")}
    ]
    world.latest[BUNDLE_PATH] = NEW
    world.contents[BUNDLE_PATH] = file_item(BUNDLE_PATH, "u:bundle")
    world.blobs["u:bundle"] = b"new-bundle"


def snapshot(world):
    return (
        world.manifest_path.read_bytes(),
        (world.root / "skills" / "s" / "SKILL.md").read_bytes(),
        (world.root / "plugins" / "m.plugin.json").read_bytes(),
    )


def downloads(world):
    # The branch-ref lookup is the removed-upstream check, not a download.
    return [c for c in world.calls
            if "/contents/" in c[0] and c[1] != {"ref": "main"}]


@pytest.mark.parametrize("name", ["s", "m"])
def test_apply_without_at_changes_nothing_and_prints_the_line(world, capsys, name):
    set_up_both(world)
    before = snapshot(world)
    with pytest.raises(SystemExit) as exc:
        tus.apply_update(name)
    assert exc.value.code not in (0, None)
    out = capsys.readouterr().out
    assert NEW in out
    assert "2026-11-01" in out
    assert f"https://github.com/o/r/compare/{OLD}..{NEW}" in out
    assert f"https://github.com/o/r/compare/{OLD}...{NEW}" not in out
    assert f"--apply {name} --at {NEW}" in out
    assert snapshot(world) == before
    assert downloads(world) == []


@pytest.mark.parametrize("name", ["s", "m"])
def test_apply_at_the_newest_commit_applies_that_commit(world, name):
    set_up_both(world)
    tus.apply_update(name, NEW)
    saved = json.loads(world.manifest_path.read_text(encoding="utf-8"))
    section = "skills" if name == "s" else "plugin_manifests_only"
    assert saved[section][0]["pinned_commit"] == NEW
    assert saved[section][0]["pinned_ref"] == NEW[:7]
    assert downloads(world)
    assert all(c[1] == {"ref": NEW} for c in downloads(world))


@pytest.mark.parametrize("name", ["s", "m"])
def test_apply_at_a_commit_that_is_no_longer_newest_changes_nothing(world, capsys, name):
    set_up_both(world)
    before = snapshot(world)
    with pytest.raises(SystemExit) as exc:
        tus.apply_update(name, OTHER)
    assert exc.value.code not in (0, None)
    out = capsys.readouterr().out
    assert OTHER in out and NEW in out
    assert f"https://github.com/o/r/compare/{OLD}..{NEW}" in out
    assert f"https://github.com/o/r/compare/{OLD}...{NEW}" not in out
    assert f"--apply {name} --at {NEW}" in out
    assert snapshot(world) == before
    assert downloads(world) == []


def run_main(monkeypatch, *args):
    monkeypatch.setattr(sys, "argv", ["update_vendor_skills.py", *args])
    return pytest.raises(SystemExit)


def test_at_without_apply_is_refused(world, monkeypatch, capsys):
    with run_main(monkeypatch, "--at", NEW) as exc:
        tus.main()
    assert exc.value.code not in (0, None)
    assert "--at needs --apply" in capsys.readouterr().err
    assert world.calls == []


@pytest.mark.parametrize(
    "bad",
    ["", "abc", NEW[:39], NEW + "b", "g" * 40, NEW[:7], "main", "-" + "b" * 39],
)
@pytest.mark.parametrize("name", ["s", "m"])
def test_at_that_is_not_a_full_sha_is_refused(world, monkeypatch, capsys, name, bad):
    set_up_both(world)
    before = snapshot(world)
    with run_main(monkeypatch, "--apply", name, "--at=" + bad) as exc:
        tus.main()
    assert exc.value.code not in (0, None)
    assert "40 hexadecimal" in capsys.readouterr().err
    assert world.calls == []
    assert snapshot(world) == before


def test_main_passes_the_named_commit_through(world, monkeypatch):
    set_up_both(world)
    monkeypatch.setattr(sys, "argv", ["update_vendor_skills.py", "--apply", "m", "--at", NEW])
    tus.main()
    saved = json.loads(world.manifest_path.read_text(encoding="utf-8"))
    assert saved["plugin_manifests_only"][0]["pinned_commit"] == NEW


# ---------------------------------------- up to date, second link, two dots --

def up_to_date(world, upstream_text=b"old"):
    """The skill's pinned commit is the newest; upstream text is given."""
    world.latest[SKILL_PATH] = OLD
    world.trees[OLD] = [
        {"path": "skills/s/SKILL.md", "type": "blob",
         "sha": tus.blob_sha(upstream_text)}
    ]


def annotate_known_edit(world):
    world.manifest["skills"][0]["known_local_edits"] = [
        {"file": "SKILL.md", "reason": "blessed",
         "local_sha": tus.blob_sha(b"old")}
    ]
    world.manifest_path.write_text(json.dumps(world.manifest, indent=2) + "\n",
                                   encoding="utf-8")


def test_apply_up_to_date_without_drift_says_so_and_stops(world, capsys):
    up_to_date(world)
    before = snapshot(world)
    tus.apply_update("s")
    out = capsys.readouterr().out
    assert "already at latest" in out and "nothing to do" in out
    assert "github.com" not in out
    assert "--at" not in out
    assert snapshot(world) == before
    assert downloads(world) == []


@pytest.mark.parametrize("known", [False, True])
def test_apply_up_to_date_with_drift_names_files_and_exits_nonzero(world, capsys, known):
    up_to_date(world, upstream_text=b"upstream")
    if known:
        annotate_known_edit(world)
    before = snapshot(world)
    with pytest.raises(SystemExit) as exc:
        tus.apply_update("s")
    assert exc.value.code not in (0, None)
    out = capsys.readouterr().out
    assert "SKILL.md" in out
    assert "put the pinned text back" in out
    assert f"--apply s --at {OLD}" in out
    assert "compare/" not in out
    assert snapshot(world) == before
    assert downloads(world) == []


def test_apply_up_to_date_with_drift_at_still_applies(world):
    up_to_date(world, upstream_text=b"upstream")
    world.contents[SKILL_PATH] = [file_item("skills/s/SKILL.md", "u:skill")]
    world.blobs["u:skill"] = b"upstream"
    tus.apply_update("s", OLD)
    assert (world.root / "skills" / "s" / "SKILL.md").read_bytes() == b"upstream"


@pytest.mark.parametrize("name, path", [("s", SKILL_PATH), ("m", BUNDLE_PATH)])
def test_apply_without_at_prints_the_path_commits_link(world, capsys, name, path):
    set_up_both(world)
    with pytest.raises(SystemExit):
        tus.apply_update(name)
    out = capsys.readouterr().out
    assert f"https://github.com/o/r/commits/{NEW}/{path}" in out
    assert "300" in out


def test_check_prints_compare_links_with_two_dots(world, capsys):
    set_up_both(world)
    tus.check(with_drift=False)
    out = capsys.readouterr().out
    assert f"https://github.com/o/r/compare/{OLD[:7]}..{NEW[:7]}" in out
    assert f"{OLD[:7]}...{NEW[:7]}" not in out
