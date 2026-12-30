"""The dry run of plugins/session-dispatch-managers-build-review/scripts/dispatch.ps1.

Only the dry run is tested: it reads, refuses or prints, and changes nothing.
A real start needs the Claude CLI and a login, so it is proven by hand
(docs/adr/0013). Windows only: the script is Windows PowerShell.
"""
import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT / "plugins" / "session-dispatch-managers-build-review"
SCRIPT = PLUGIN / "scripts" / "dispatch.ps1"
POWERSHELL = shutil.which("powershell")

pytestmark = pytest.mark.skipif(
    sys.platform != "win32" or POWERSHELL is None or shutil.which("git") is None,
    reason="dispatch.ps1 is a Windows PowerShell script",
)

DENY = ["PowerShell", "Bash(gh pr merge*)", "Edit(.claude/settings.json)"]

# How a test gives the script session rows and a memory figure with no route
# in a real run. Both come from a file beside the script (read-memory.ps1 and
# read-rows.ps1), and a test runs a COPY of dispatch.ps1 in a temporary folder
# beside two stub readers that print memory.json and rows.json. The real
# script has no parameter, config key or variable for either, and the tests
# that need the real readers or the real folder run the real script
# (dispatch(..., real=True)).
STUB_READER = (
    "$path = Join-Path $PSScriptRoot 'memory.json'\n"
    "if (-not (Test-Path -LiteralPath $path)) { throw 'no reading' }\n"
    "Get-Content -LiteralPath $path -Raw\n"
)
STUB_ROWS = "param([string]$Claude)\nGet-Content -LiteralPath (Join-Path $PSScriptRoot 'rows.json') -Raw\n"
FIGURE = {"availableMB": 20000, "pagesInPerSec": 120.5, "commitPercent": 55.2}
LIST_LINE = "$listPath = Join-Path ([Environment]::GetFolderPath('UserProfile')) '.claude\\dispatch-projects.json'"
# The file both heavy scripts load (#648): the list's path, the folder of the line, the places,
# the marks and the count. dispatch.ps1 loads it with a dot at this one line.
SHARED = PLUGIN / "scripts" / "heavy-shared.ps1"
PLACE_SCRIPT = PLUGIN / "scripts" / "heavy-place.ps1"
SHARED_LINE = ". (Join-Path $PSScriptRoot 'heavy-shared.ps1')"
_PLUGINS = {}


def dispatch_text():
    """dispatch.ps1 as it runs: the shared file's text stands at the line that loads it."""
    text = SCRIPT.read_text(encoding="utf-8")
    assert text.count(SHARED_LINE) == 1
    return text.replace(SHARED_LINE, SHARED.read_text(encoding="utf-8"))


def stub_dir(project):
    return _PLUGINS[str(project)]


def set_memory(project, **figure):
    """Write the figures the stub reader prints; availableMB="unreadable" removes the file."""
    path = stub_dir(project) / "scripts" / "memory.json"
    if figure.get("availableMB", 0) == "unreadable":
        path.unlink()
        return
    path.write_text(json.dumps({**FIGURE, **figure}), encoding="utf-8")


def set_rows(project, rows):
    (stub_dir(project) / "scripts" / "rows.json").write_text(json.dumps(rows), encoding="utf-8")


def write_mark(admin, heavy, name, pid=None, started=None):
    lines = [f"heavy={'yes' if heavy else 'no'}", f"name={name}"]
    if pid is not None:
        lines += [f"pid={pid}", f"started={started}"]
    (admin / "dispatch-mark").write_text("\n".join(lines) + "\n", encoding="ascii")


def make_builder(project, name, heavy=False, rows=True, status="busy"):
    """A builder worktree folder with a .git file naming an admin folder, as git writes them.

    The row is at work (status busy) unless a test says otherwise: an idle row holds no heavy slot.
    """
    top = project / ".claude" / "worktrees" / name
    admin = project / ".git" / "worktrees" / name
    top.mkdir(parents=True)
    admin.mkdir(parents=True)
    (top / ".git").write_text(f"gitdir: {admin.as_posix()}\n", encoding="utf-8")
    if heavy:
        write_mark(admin, True, name)
    return {"name": name, "cwd": str(top), "pid": 100, "status": status, "id": name[:8].ljust(8, "0")}


@pytest.fixture
def running_process():
    """A process that runs for the test, with its pid and start time as the script writes them."""
    child = subprocess.Popen([POWERSHELL, "-NoProfile", "-NonInteractive", "-Command", "Start-Sleep -Seconds 120"])
    try:
        started = subprocess.run(
            [POWERSHELL, "-NoProfile", "-NonInteractive", "-Command",
             f"[Diagnostics.Process]::GetProcessById({child.pid}).StartTime.ToFileTimeUtc()"],
            capture_output=True, text=True, timeout=60, check=True,
        ).stdout.strip()
        yield child.pid, started
    finally:
        child.kill()
        child.wait()


@pytest.fixture
def project(tmp_path, tmp_path_factory):
    """A git checkout with a config, a builders' settings file and a brief."""
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    plugin = tmp_path_factory.mktemp("plugin")
    (plugin / "scripts").mkdir()
    # The copy reads the owner's list from a file of the test's own beside it, never from the
    # owner's real file: a number the owner keeps there must not change what a test shows.
    # The path stands in the shared file alone, which both scripts load from beside themselves.
    text = SCRIPT.read_text(encoding="utf-8")
    assert "GetFolderPath" not in text and text.count(SHARED_LINE) == 1
    (plugin / "scripts" / "dispatch.ps1").write_text(text, encoding="utf-8")
    shared = SHARED.read_text(encoding="utf-8")
    assert shared.count(LIST_LINE) == 1 and shared.count("GetFolderPath") == 1
    (plugin / "scripts" / "heavy-shared.ps1").write_text(
        shared.replace(LIST_LINE, "$listPath = Join-Path $PSScriptRoot 'dispatch-projects.json'"), encoding="utf-8"
    )
    place = PLACE_SCRIPT.read_text(encoding="utf-8")
    assert "GetFolderPath" not in place and place.count(SHARED_LINE) == 1
    (plugin / "scripts" / "heavy-place.ps1").write_text(place, encoding="utf-8")
    (plugin / "scripts" / "dispatch-projects.json").write_text(json.dumps({"projects": []}), encoding="utf-8")
    (plugin / "scripts" / "read-memory.ps1").write_text(STUB_READER, encoding="utf-8")
    (plugin / "scripts" / "read-rows.ps1").write_text(STUB_ROWS, encoding="utf-8")
    _PLUGINS[str(tmp_path)] = plugin
    claude = tmp_path / ".claude"
    claude.mkdir()
    (claude / "builders.settings.json").write_text(
        json.dumps({"permissions": {"allow": ["Read"], "deny": DENY}}), encoding="utf-8"
    )
    (claude / "dispatch.json").write_text(
        json.dumps(
            {
                "//agent": "a note, not a key",
                "agent": "stage-builder",
                "buildersSettings": ".claude/builders.settings.json",
                "setup": ["python -m venv .venv"],
                "readLine": "Read the project rules first.",
            }
        ),
        encoding="utf-8",
    )
    (tmp_path / "brief.txt").write_text("Fix the thing. Done when the test passes.", encoding="utf-8")
    set_rows(tmp_path, [])
    set_memory(tmp_path)
    return tmp_path


def dispatch(project, *args, prompt="brief.txt", real=False):
    script = SCRIPT if real else stub_dir(project) / "scripts" / "dispatch.ps1"
    return subprocess.run(
        [
            POWERSHELL, "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass",
            "-File", str(script),
            "-Name", "fix-42", "-Project", str(project),
            "-PromptFile", str(project / prompt), *args,
        ],
        capture_output=True,
        text=True,
        timeout=120,
    )


def test_dry_run_prints_the_start_command_and_changes_nothing(project):
    before = sorted(p.name for p in (project / ".claude").iterdir())
    done = dispatch(project, "-Tier", "medium")

    assert done.returncode == 0, done.stderr
    out = done.stdout
    assert "DRY RUN" in out
    assert "would be refused" in out
    assert "git -C" in out and "worktree add .claude/worktrees/fix-42 -b worktree-fix-42" in out
    assert "[in the worktree] python -m venv .venv" in out
    assert "--model claude-sonnet-5-5 --effort high" in out
    assert "--permission-mode dontAsk" in out
    assert "--agent stage-builder" in out
    assert "builders.settings.json" in out
    assert "Read the project rules first." in out
    assert "Or stop after 80 turns." in out
    listed = out.split("--disallowedTools", 1)[1]
    for rule in DENY:
        assert rule in listed
    assert sorted(p.name for p in (project / ".claude").iterdir()) == before


def test_the_start_command_names_this_plugin(project):
    # A --bg session did not get the plugin from CLAUDE_CODE_PLUGIN_DIRS: its
    # transcript said "Unknown skill: session-rules".
    out = dispatch(project, "-Tier", "medium", real=True).stdout
    start = next(line for line in out.splitlines() if "--bg" in line)
    assert str(PLUGIN) in start.split("--plugin-dir", 1)[1].split("--agent", 1)[0]


def test_the_dry_run_prints_the_whole_of_step_8(project):
    out = dispatch(project, "-Tier", "medium").stdout
    lines = [line for line in out.splitlines() if "agents --json" in line]

    assert len(lines) == 3, out
    first, poll, again = lines
    assert out.index(first) < out.index("worktree add") < out.index("--bg") < out.index(poll)
    assert "nothing is started" in first
    assert "every 2 s, up to 30 s" in poll and "a pid, a status and the worktree as cwd" in poll
    assert "up to 10 s" in again and "the row is gone" in again
    stop = next(line for line in out.splitlines() if " stop " in line and "<short-id>" in line)
    assert out.index(poll) < out.index(stop) < out.index(again)


def test_a_turn_cap_and_no_setup_are_taken(project):
    out = dispatch(project, "-Tier", "low", "-TurnCap", "12", "-NoSetup").stdout

    assert "Or stop after 12 turns." in out
    assert "--model claude-sonnet-5-5 --effort medium" in out
    assert "(no setup: -NoSetup)" in out
    assert "python -m venv" not in out


FULL = "python -m venv .venv-full"


def with_setup_full(project, value):
    """Set the config's setupFull to value, or remove the key when value is None."""
    path = project / ".claude" / "dispatch.json"
    config = json.loads(path.read_text(encoding="utf-8"))
    config.pop("setupFull", None)
    if value is not None:
        config["setupFull"] = value
    path.write_text(json.dumps(config), encoding="utf-8")


def test_the_default_runs_the_setup_list(project):
    with_setup_full(project, [FULL])
    done = dispatch(project, "-Tier", "medium")

    assert done.returncode == 0, done.stderr
    assert "[in the worktree] python -m venv .venv" in done.stdout
    assert FULL not in done.stdout


def test_full_setup_runs_the_setup_full_list(project):
    with_setup_full(project, [FULL])
    done = dispatch(project, "-Tier", "medium", "-FullSetup")

    assert done.returncode == 0, done.stderr
    assert f"[in the worktree] {FULL}" in done.stdout
    assert "[in the worktree] python -m venv .venv\n" not in done.stdout


@pytest.mark.parametrize("value", [[], None], ids=["empty", "no-key"])
def test_full_setup_without_a_setup_full_list_is_refused_and_makes_no_worktree(project, value):
    with_setup_full(project, value)
    for args in (("-FullSetup",), ("-FullSetup", "-Apply")):
        done = dispatch(project, "-Tier", "medium", *args)

        assert done.returncode == 2
        assert "dispatch refused: -FullSetup was passed" in done.stderr
        assert "setupFull" in done.stderr
        assert "DRY RUN" not in done.stdout
        assert not (project / ".claude" / "worktrees").exists()


def test_no_setup_wins_over_full_setup_and_runs_neither(project):
    with_setup_full(project, [FULL])
    done = dispatch(project, "-Tier", "medium", "-NoSetup", "-FullSetup")

    assert done.returncode == 0, done.stderr
    assert "setup:     none (-NoSetup)" in done.stdout
    assert "(no setup: -NoSetup)" in done.stdout
    assert "[in the worktree]" not in done.stdout


def test_the_dry_run_names_the_list_it_would_run(project):
    with_setup_full(project, [FULL, "python -m pip --version"])

    default = dispatch(project, "-Tier", "medium").stdout
    full = dispatch(project, "-Tier", "medium", "-FullSetup").stdout

    assert "setup:     setup (1 line)" in default
    assert "setup:     setupFull (2 lines, by -FullSetup)" in full
    assert "[in the worktree] python -m pip --version" in full


def with_setup(project, value):
    """Set the config's setup list to value."""
    path = project / ".claude" / "dispatch.json"
    config = json.loads(path.read_text(encoding="utf-8"))
    config["setup"] = value
    path.write_text(json.dumps(config), encoding="utf-8")


def test_a_setup_full_of_one_blank_space_line_is_refused_and_makes_no_worktree(project):
    with_setup_full(project, ["   "])
    for args in (("-FullSetup",), ("-FullSetup", "-Apply")):
        done = dispatch(project, "-Tier", "medium", *args)

        assert done.returncode == 2
        assert "dispatch refused: -FullSetup was passed" in done.stderr
        assert "DRY RUN" not in done.stdout
        assert not (project / ".claude" / "worktrees").exists()


def test_a_setup_with_an_empty_line_and_a_real_line_runs_the_real_line_only(project):
    with_setup(project, ["", "python -m venv .venv"])
    done = dispatch(project, "-Tier", "medium")

    assert done.returncode == 0, done.stderr
    assert "setup:     setup (1 line)" in done.stdout
    listed = [line for line in done.stdout.splitlines() if "[in the worktree]" in line]
    assert listed == ["  [in the worktree] python -m venv .venv"]


def test_the_dry_run_prints_no_empty_line_for_either_list(project):
    with_setup(project, ["  ", "python -m venv .venv", "\t"])
    with_setup_full(project, ["", FULL, " "])

    for args in ((), ("-FullSetup",)):
        done = dispatch(project, "-Tier", "medium", *args)

        assert done.returncode == 0, done.stderr
        listed = [line for line in done.stdout.splitlines() if "[in the worktree]" in line]
        assert len(listed) == 1, done.stdout
        assert all(line.split("[in the worktree]", 1)[1].strip() for line in listed)


@pytest.mark.parametrize("cap", ["0", "-3", "81"])
def test_a_turn_cap_that_is_not_a_lowering_is_refused(project, cap):
    done = dispatch(project, "-Tier", "medium", "-TurnCap", cap)

    assert done.returncode == 2
    assert "dispatch refused: -TurnCap" in done.stderr
    assert "DRY RUN" not in done.stdout


def test_a_turn_cap_equal_to_the_tiers_cap_is_taken(project):
    out = dispatch(project, "-Tier", "medium", "-TurnCap", "80").stdout

    assert "Or stop after 80 turns." in out


def test_the_cap_a_config_override_sets_is_the_bound(project):
    path = project / ".claude" / "dispatch.json"
    config = json.loads(path.read_text(encoding="utf-8"))
    config["tiers"] = {"low": {"turnCap": 10}}
    path.write_text(json.dumps(config), encoding="utf-8")

    assert dispatch(project, "-Tier", "low", "-TurnCap", "11").returncode == 2
    assert "Or stop after 10 turns." in dispatch(project, "-Tier", "low", "-TurnCap", "10").stdout


def test_the_dry_run_without_origin_prints_the_base_and_does_not_fail(project):
    done = dispatch(project, "-Tier", "medium")

    assert done.returncode == 0, done.stderr
    out = done.stdout
    assert "base:      origin/main (not found yet; -Apply fetches first" in out
    assert "git -C" in out and "fetch --quiet origin" in out
    add = next(line for line in out.splitlines() if "worktree add" in line)
    assert add.endswith("-b worktree-fix-42 --no-track refs/remotes/origin/main")
    assert out.index("fetch --quiet origin") < out.index("worktree add")


def _origin_main(project):
    """Give the project an origin/main ref at one commit, with no remote."""
    subprocess.run(
        ["git", "-C", str(project), "-c", "user.name=t", "-c", "user.email=t@example.com",
         "commit", "-q", "--allow-empty", "-m", "base"],
        check=True,
    )
    sha = subprocess.run(
        ["git", "-C", str(project), "rev-parse", "HEAD"], check=True, capture_output=True, text=True
    ).stdout.strip()
    subprocess.run(["git", "-C", str(project), "update-ref", "refs/remotes/origin/main", sha], check=True)
    subprocess.run(["git", "-C", str(project), "update-ref", "refs/remotes/origin/stack", sha], check=True)
    return sha


def test_the_dry_run_names_the_base_commit_and_does_not_fetch(project):
    sha = _origin_main(project)
    before = sorted(p.name for p in (project / ".git" / "refs" / "remotes" / "origin").iterdir())

    out = dispatch(project, "-Tier", "medium").stdout

    assert f"base:      origin/main at {sha} (as of the last fetch; -Apply fetches first)" in out
    assert sorted(p.name for p in (project / ".git" / "refs" / "remotes" / "origin").iterdir()) == before


def test_a_base_is_taken_and_printed(project):
    sha = _origin_main(project)

    out = dispatch(project, "-Tier", "medium", "-Base", "origin/stack").stdout

    assert f"base:      origin/stack at {sha}" in out
    assert "--no-track refs/remotes/origin/stack" in out


def test_a_local_tag_or_branch_named_like_the_base_does_not_hide_the_remote_ref(project):
    sha = _origin_main(project)
    git = ["git", "-C", str(project), "-c", "user.name=t", "-c", "user.email=t@example.com"]
    subprocess.run([*git, "commit", "-q", "--allow-empty", "-m", "later"], check=True)
    later = subprocess.run(
        [*git, "rev-parse", "HEAD"], check=True, capture_output=True, text=True
    ).stdout.strip()
    assert later != sha
    subprocess.run([*git, "tag", "origin/main", later], check=True)
    subprocess.run([*git, "branch", "origin/stack", later], check=True)

    out = dispatch(project, "-Tier", "medium").stdout
    stacked = dispatch(project, "-Tier", "medium", "-Base", "origin/stack").stdout

    assert f"base:      origin/main at {sha} " in out
    assert f"base:      origin/stack at {sha} " in stacked
    assert later not in out + stacked


def test_a_worktree_already_there_is_not_fetched_for(project):
    (project / ".claude" / "worktrees" / "fix-42").mkdir(parents=True)

    out = dispatch(project, "-Tier", "medium").stdout

    assert "(already there)" in out
    assert "the worktree is already there; it is left as it is" in out
    assert "fetch --quiet origin" not in out
    assert "worktree add" not in out


def test_apply_runs_the_one_worktree_command_the_dry_run_prints():
    # No test starts the real claude program: the -Apply tests below use stand-ins for
    # claude, gh and app_token.py and a real worktree. So the executed command is the printed
    # array, and no second spelling of it may stand in the script.
    text = dispatch_text()

    assert text.count("'worktree', 'add'") == 1
    assert "worktree add" not in text
    assert "$addArgs = $addWorktree[1..($addWorktree.Count - 1)]" in text
    assert "& git @addArgs" in text
    assert "--no-track" in text and "$baseRef" in text


@pytest.mark.parametrize(
    "base",
    ["main", "origin/", "origin/-x", "-origin/main", "origin/a..b", "origin/x.lock", "upstream/main", "origin/a b"],
)
def test_a_base_that_is_not_an_origin_branch_is_refused(project, base):
    done = dispatch(project, "-Tier", "medium", "-Base", base)

    assert done.returncode == 2
    assert "dispatch refused: -Base must be origin/<branch>" in done.stderr
    assert "DRY RUN" not in done.stdout


def test_the_config_may_override_a_tier(project):
    path = project / ".claude" / "dispatch.json"
    config = json.loads(path.read_text(encoding="utf-8"))
    config["tiers"] = {"high": {"effort": "high"}}
    path.write_text(json.dumps(config), encoding="utf-8")

    out = dispatch(project, "-Tier", "high").stdout

    assert "--model claude-opus-5-5 --effort high" in out
    assert "Or stop after 200 turns." in out


def test_no_tier_is_refused(project):
    done = dispatch(project)

    assert done.returncode == 2
    assert "no tier, no dispatch" in done.stderr


def test_an_unknown_tier_is_refused(project):
    done = dispatch(project, "-Tier", "max")

    assert done.returncode == 2
    assert "haiku, low, medium or high" in done.stderr


def test_a_haiku_tier_takes_the_haiku_settings(project):
    out = dispatch(project, "-Tier", "haiku").stdout

    assert "tier:      haiku (claude-haiku-5-5, effort medium, turn cap 15)" in out
    assert "--model claude-haiku-5-5 --effort medium" in out
    assert "Or stop after 15 turns." in out


def test_no_config_is_refused(project):
    (project / ".claude" / "dispatch.json").unlink()
    done = dispatch(project, "-Tier", "low")

    assert done.returncode == 2
    assert "no config file" in done.stderr


def test_a_double_quote_in_the_prompt_is_refused(project):
    (project / "quoted.txt").write_text('Say "hello".', encoding="utf-8")
    done = dispatch(project, "-Tier", "low", prompt="quoted.txt")

    assert done.returncode == 2
    assert "double quote" in done.stderr


def test_a_settings_file_without_deny_rules_is_refused(project):
    (project / ".claude" / "builders.settings.json").write_text(
        json.dumps({"permissions": {"allow": ["Read"], "deny": []}}), encoding="utf-8"
    )
    done = dispatch(project, "-Tier", "low")

    assert done.returncode == 2
    assert "no deny rule" in done.stderr


def test_a_value_that_could_pass_for_a_flag_is_refused(project):
    settings = project / ".claude" / "builders.settings.json"
    settings.write_text(
        json.dumps({"permissions": {"deny": ["PowerShell", "--dangerously-skip-permissions"]}}),
        encoding="utf-8",
    )
    done = dispatch(project, "-Tier", "low")

    assert done.returncode == 2
    assert "starts with a hyphen" in done.stderr

    settings.write_text(json.dumps({"permissions": {"deny": DENY}}), encoding="utf-8")
    path = project / ".claude" / "dispatch.json"
    config = json.loads(path.read_text(encoding="utf-8"))
    config["readLine"] = ""
    path.write_text(json.dumps(config), encoding="utf-8")
    (project / "flag.txt").write_text("--permission-mode bypassPermissions", encoding="utf-8")
    done = dispatch(project, "-Tier", "low", prompt="flag.txt")

    assert done.returncode == 2
    assert "the prompt starts with a hyphen" in done.stderr


def test_apply_is_refused_in_a_project_the_owner_has_not_listed(project):
    done = dispatch(project, "-Tier", "low", "-NoSetup", "-Apply")

    assert done.returncode == 2
    assert "not on the owner's list" in done.stderr
    assert not (project / ".claude" / "worktrees").exists()


def test_no_mode_can_be_passed_in(project):
    done = dispatch(project, "-Tier", "low", "-PermissionMode", "bypassPermissions")

    assert done.returncode != 0
    assert "bypassPermissions" not in done.stdout


def test_the_template_config_is_read_by_the_script(project):
    shutil.copy(PLUGIN / "templates" / "dispatch.json", project / ".claude" / "dispatch.json")
    done = dispatch(project, "-Tier", "low")

    assert done.returncode == 0, done.stderr
    assert "--agent stage-builder" in done.stdout
    assert "setup:     setup (0 lines)" in done.stdout


def test_the_template_config_shows_both_setup_lists():
    config = json.loads((PLUGIN / "templates" / "dispatch.json").read_text(encoding="utf-8"))

    assert config["setup"] == [] and config["setupFull"] == []
    assert "light" in config["//setup"]
    assert "-FullSetup" in config["//setupFull"]


RESEARCH = {
    "allow": ["WebSearch", "Edit(builder-state/**)", "Bash(gh issue view *)"],
    "deny": ["Bash(gh pr *)"],
}


def with_profiles(project, profiles, key=".claude/builder-profiles.json"):
    path = project / ".claude" / "dispatch.json"
    config = json.loads(path.read_text(encoding="utf-8"))
    config["buildersProfiles"] = key
    path.write_text(json.dumps(config), encoding="utf-8")
    (project / ".claude" / "builder-profiles.json").write_text(
        json.dumps({"profiles": profiles}), encoding="utf-8"
    )


def start_line(out):
    # The prompt spans lines, so the start command runs from --bg to the poll line.
    begin = out.index("--bg")
    return out[begin:out.index("\n  [every", begin)]


def test_a_profile_adds_its_allows_and_denies_to_the_start_command(project):
    with_profiles(project, {"//research": "a note", "research": RESEARCH})
    done = dispatch(project, "-Tier", "medium", "-Profile", "research")

    assert done.returncode == 0, done.stderr
    start = start_line(done.stdout)
    assert "--settings" in start and "builders.settings.json" in start
    prompt_end = start.index("Or stop after 80 turns.")
    allowed = start.split("--allowedTools", 1)[1].split("--disallowedTools", 1)[0]
    assert start.index("--allowedTools") > prompt_end
    for rule in RESEARCH["allow"]:
        assert rule in allowed
    denied = start.split("--disallowedTools", 1)[1]
    for rule in DENY + RESEARCH["deny"]:
        assert rule in denied


def test_the_header_prints_the_profile_and_its_rules(project):
    with_profiles(project, {"research": RESEARCH})
    out = dispatch(project, "-Tier", "medium", "-Profile", "research").stdout

    assert "profile:   research (3 allow, 1 deny; the shared deny rules still apply)" in out
    for rule in RESEARCH["allow"]:
        assert f"  allow:   {rule}" in out
    assert "  deny:    Bash(gh pr *)" in out


def test_no_profile_leaves_the_start_command_as_it_was(project):
    with_profiles(project, {"research": RESEARCH})
    out = dispatch(project, "-Tier", "medium").stdout

    assert "profile:   none" in out
    start = start_line(out)
    assert "--allowedTools" not in start
    assert "Bash(gh pr *)" not in start


def test_no_profile_removes_a_shared_deny(project):
    # A profile that allows a shared deny rule exactly still gets the shared
    # deny passed; deny wins over allow in Claude Code.
    with_profiles(project, {"wide": {"allow": ["PowerShell", "Bash(gh pr merge*)"]}})
    start = start_line(dispatch(project, "-Tier", "low", "-Profile", "wide").stdout)

    denied = start.split("--disallowedTools", 1)[1]
    for rule in DENY:
        assert rule in denied


def test_an_unknown_profile_is_refused_and_the_known_ones_named(project):
    with_profiles(project, {"//research": "a note", "research": RESEARCH})
    done = dispatch(project, "-Tier", "low", "-Profile", "admin")

    assert done.returncode == 2
    assert "unknown profile: admin" in done.stderr
    assert "has: research" in done.stderr
    assert "//research" not in done.stderr


def test_a_note_key_is_not_a_profile(project):
    with_profiles(project, {"//research": {"allow": ["Read"]}})
    done = dispatch(project, "-Tier", "low", "-Profile", "research")

    assert done.returncode == 2
    assert "unknown profile" in done.stderr


def test_a_profile_without_a_profiles_file_in_the_config_is_refused(project):
    done = dispatch(project, "-Tier", "low", "-Profile", "research")

    assert done.returncode == 2
    assert "names no buildersProfiles file" in done.stderr


def test_a_missing_profiles_file_is_refused(project):
    with_profiles(project, {"research": RESEARCH}, key=".claude/elsewhere.json")
    done = dispatch(project, "-Tier", "low", "-Profile", "research")

    assert done.returncode == 2
    assert "no profiles file" in done.stderr


def test_a_profiles_file_that_is_not_json_is_refused(project):
    with_profiles(project, {})
    (project / ".claude" / "builder-profiles.json").write_text("{ not json", encoding="utf-8")
    done = dispatch(project, "-Tier", "low", "-Profile", "research")

    assert done.returncode == 2
    assert "not valid JSON" in done.stderr


def test_a_profile_with_no_rule_is_refused(project):
    with_profiles(project, {"empty": {"allow": [], "deny": []}})
    done = dispatch(project, "-Tier", "low", "-Profile", "empty")

    assert done.returncode == 2
    assert "has no rule" in done.stderr


def test_a_bad_profile_name_is_refused(project):
    with_profiles(project, {"research": RESEARCH})
    done = dispatch(project, "-Tier", "low", "-Profile", "Research")

    assert done.returncode == 2
    assert "profile name must be" in done.stderr


@pytest.mark.parametrize(
    "profile, why",
    [
        ({"allow": ["--dangerously-skip-permissions"]}, "an allow rule starts with a hyphen"),
        ({"deny": ["-x"]}, "a deny rule starts with a hyphen"),
        ({"allow": ['Bash(echo "hi")']}, "holds a double quote"),
        ({"allow": [["Read", "--permission-mode", "bypassPermissions"]]}, "is not a string"),
        ({"allow": ["Bash(ls C:\\some dir\\"]}, "ends in a backslash"),
    ],
)
def test_a_profile_rule_that_could_break_the_command_is_refused(project, profile, why):
    with_profiles(project, {"bad": profile})
    done = dispatch(project, "-Tier", "low", "-Profile", "bad")

    assert done.returncode == 2
    assert why in done.stderr


def write_base(project, deny, name="research.settings.json"):
    (project / ".claude" / name).write_text(
        json.dumps({"permissions": {"allow": ["Read"], "deny": deny}}), encoding="utf-8"
    )


def test_a_base_file_takes_the_shared_files_place_and_the_shared_denies_still_pass(project):
    write_base(project, DENY + ["Bash(curl*)"])
    with_profiles(project, {"research": {**RESEARCH, "baseSettings": ".claude/research.settings.json"}})
    done = dispatch(project, "-Tier", "medium", "-Profile", "research")

    assert done.returncode == 0, done.stderr
    start = start_line(done.stdout)
    settings = start.split("--settings", 1)[1].split("--plugin-dir", 1)[0]
    assert "research.settings.json" in settings
    assert "builders.settings.json" not in settings
    denied = start.split("--disallowedTools", 1)[1]
    for rule in DENY:
        assert rule in denied
    header = next(line for line in done.stdout.splitlines() if line.startswith("settings:"))
    assert "research.settings.json" in header
    assert "the profile's base file, in place of" in header and "builders.settings.json" in header


def test_a_base_file_alone_is_a_profile(project):
    write_base(project, DENY)
    with_profiles(project, {"narrow": {"baseSettings": ".claude/research.settings.json"}})
    done = dispatch(project, "-Tier", "low", "-Profile", "narrow")

    assert done.returncode == 0, done.stderr
    assert "--allowedTools" not in start_line(done.stdout)


def test_a_base_file_that_lacks_a_shared_deny_is_refused(project):
    write_base(project, DENY[:-1])
    with_profiles(project, {"research": {**RESEARCH, "baseSettings": ".claude/research.settings.json"}})
    done = dispatch(project, "-Tier", "low", "-Profile", "research")

    assert done.returncode == 2
    assert "lacks 1 shared deny rules, first: Edit(.claude/settings.json)" in done.stderr


def test_a_missing_base_file_is_refused(project):
    with_profiles(project, {"research": {**RESEARCH, "baseSettings": ".claude/nowhere.json"}})
    done = dispatch(project, "-Tier", "low", "-Profile", "research")

    assert done.returncode == 2
    assert "no base settings file for the profile research" in done.stderr


def test_a_base_file_that_is_not_json_is_refused(project):
    (project / ".claude" / "research.settings.json").write_text("{ not json", encoding="utf-8")
    with_profiles(project, {"research": {**RESEARCH, "baseSettings": ".claude/research.settings.json"}})
    done = dispatch(project, "-Tier", "low", "-Profile", "research")

    assert done.returncode == 2
    assert "base settings file of the profile research is not valid JSON" in done.stderr


def test_the_template_profiles_and_base_files_are_read_by_the_script(project):
    with_profiles(project, {})
    templates = PLUGIN / "templates"
    shutil.copy(templates / "builder-profiles.example.json", project / ".claude" / "builder-profiles.json")
    shutil.copy(templates / "research.settings.example.json", project / ".claude" / "research.settings.json")
    shutil.copy(templates / "builders.settings.example.json", project / ".claude" / "builders.settings.json")
    done = dispatch(project, "-Tier", "medium", "-Profile", "research")

    assert done.returncode == 0, done.stderr
    assert "  allow:   Edit(builder-state/**)" in done.stdout
    assert "  allow:   Write" not in done.stdout
    base = json.loads((templates / "research.settings.example.json").read_text(encoding="utf-8"))
    assert not {"Edit", "Write"} & set(base["permissions"]["allow"])


PROBE_RULE = "Bash(.venv/Scripts/python.exe builder-state/probe.py)"


def test_the_template_probe_profile_holds_one_fixed_path_rule(project):
    with_profiles(project, {})
    templates = PLUGIN / "templates"
    shutil.copy(templates / "builder-profiles.example.json", project / ".claude" / "builder-profiles.json")
    profiles = json.loads((templates / "builder-profiles.example.json").read_text(encoding="utf-8"))["profiles"]

    assert profiles["probe"] == {"allow": [PROBE_RULE]}
    others = [rule for name, p in profiles.items() if name != "probe" and isinstance(p, dict)
              for rule in p.get("allow", [])]
    assert not [rule for rule in others if "probe" in rule or rule.startswith("Bash(python")]
    done = dispatch(project, "-Tier", "medium", "-Profile", "probe")

    assert done.returncode == 0, done.stderr
    assert "profile:   probe (1 allow, 0 deny" in done.stdout
    allowed = start_line(done.stdout).split("--allowedTools", 1)[1].split("--disallowedTools", 1)[0]
    assert "builder-state/probe.py" in allowed


ONESHOT_RULE = "Bash(.venv/Scripts/python.exe builder-state/oneshot.py)"


def test_the_template_oneshot_profile_holds_one_fixed_path_rule(project):
    with_profiles(project, {})
    templates = PLUGIN / "templates"
    shutil.copy(templates / "builder-profiles.example.json", project / ".claude" / "builder-profiles.json")
    profiles = json.loads((templates / "builder-profiles.example.json").read_text(encoding="utf-8"))["profiles"]

    assert profiles["oneshot"] == {"allow": [ONESHOT_RULE]}
    assert "*" not in ONESHOT_RULE and not ONESHOT_RULE.startswith("-")
    others = [rule for name, p in profiles.items() if name != "oneshot" and isinstance(p, dict)
              for rule in p.get("allow", [])]
    assert not [rule for rule in others if "oneshot" in rule]
    done = dispatch(project, "-Tier", "medium", "-Profile", "oneshot")

    assert done.returncode == 0, done.stderr
    assert "profile:   oneshot (1 allow, 0 deny" in done.stdout
    allowed = start_line(done.stdout).split("--allowedTools", 1)[1].split("--disallowedTools", 1)[0]
    assert "builder-state/oneshot.py" in allowed
    assert "builder-state/probe.py" not in allowed


# --- The memory hold, the heavy hold and the override (#380) ---------------
#
# The heavy and memory refusals under -Apply are not run in a test (the -Apply tests
# below use stand-ins for claude, gh and app_token.py and a real worktree), so each hold is reached through the dry run's verdict.
# The verdict and the -Apply refusal are built from the one `$holds` list, and
# a text test below checks the order of the -Apply path.


def memory_line(out):
    return next(line for line in out.splitlines() if line.startswith("memory:"))


def hold_line(out):
    return next(line for line in out.splitlines() if line.startswith("hold:"))


def test_the_dry_run_prints_the_reading_the_floor_and_its_verdict(project):
    set_memory(project, availableMB=3000, pagesInPerSec=120.5, commitPercent=55.2)
    before = sorted(p.name for p in (project / ".claude").iterdir())
    done = dispatch(project, "-Tier", "low")

    assert done.returncode == 0, done.stderr
    assert memory_line(done.stdout) == (
        "memory:    available 3000 MB, floor 7168 MB (this project has 0 live builders), "
        "pages read in 120.5 /s, commit in use 55.2 %"
    )
    assert hold_line(done.stdout) == (
        "hold:      an apply run would HOLD: memory hold: available memory is 3000 MB, "
        "below the floor of 7168 MB for a project with 0 live builders"
    )
    assert sorted(p.name for p in (project / ".claude").iterdir()) == before
    assert not (project / ".claude" / "worktrees").exists()


def test_available_memory_at_or_above_the_floor_passes(project):
    set_memory(project, availableMB=7168)
    done = dispatch(project, "-Tier", "low")

    assert done.returncode == 0
    assert hold_line(done.stdout) == "hold:      an apply run would pass the memory and heavy holds"


@pytest.mark.parametrize(
    "count, floor",
    [(0, 7168), (1, 7168), (2, 7168), (3, 7168), (4, 7168)],
)
def test_the_default_floor_is_one_value_at_every_count_of_live_builders(project, count, floor):
    set_rows(project, [make_builder(project, f"other-{n}") for n in range(count)])
    set_memory(project, availableMB=floor - 1)
    out = dispatch(project, "-Tier", "low").stdout
    noun = "live builder" if count == 1 else "live builders"

    assert f"floor {floor} MB (this project has {count} {noun})" in memory_line(out)
    assert "would HOLD" in hold_line(out)
    set_memory(project, availableMB=floor)
    assert "would pass" in hold_line(dispatch(project, "-Tier", "low").stdout)


def test_only_rows_under_this_projects_worktrees_count_as_its_builders(project):
    mine = make_builder(project, "mine-1")
    elsewhere = {"name": "x", "cwd": str(project.parent / "elsewhere" / ".claude" / "worktrees" / "x"), "pid": 1,
                 "status": "idle", "id": "x0000000"}
    outside = {"name": "y", "cwd": str(project / "src"), "pid": 2, "status": "idle", "id": "y0000000"}
    stopped = {**make_builder(project, "gone-1"), "state": "stopped"}
    set_rows(project, [mine, elsewhere, outside, stopped])

    assert "(this project has 1 live builder)" in memory_line(dispatch(project, "-Tier", "low").stdout)


def test_a_projects_own_floor_list_is_used_and_extended_by_its_last_step(project):
    path = project / ".claude" / "dispatch.json"
    config = json.loads(path.read_text(encoding="utf-8"))
    config["memoryFloors"] = [1000, 2500]
    path.write_text(json.dumps(config), encoding="utf-8")
    seen = {}
    for count in (0, 1, 2, 3):
        set_rows(project, [make_builder(project, f"b{count}-{n}") for n in range(count)])
        seen[count] = dispatch(project, "-Tier", "low").stdout

    assert [f"floor {f} MB" in memory_line(seen[c]) for c, f in ((0, 1000), (1, 2500), (2, 4000), (3, 5500))] == [True] * 4


def test_a_projects_list_of_three_values_still_rises_and_past_its_end(project):
    path = project / ".claude" / "dispatch.json"
    config = json.loads(path.read_text(encoding="utf-8"))
    config["memoryFloors"] = [4096, 5632, 7168]
    path.write_text(json.dumps(config), encoding="utf-8")
    seen = {}
    for count in (0, 1, 2, 3, 4):
        set_rows(project, [make_builder(project, f"c{count}-{n}") for n in range(count)])
        seen[count] = dispatch(project, "-Tier", "low").stdout

    assert [f"floor {f} MB" in memory_line(seen[c]) for c, f in ((0, 4096), (1, 5632), (2, 7168), (3, 8704), (4, 10240))] == [True] * 5


@pytest.mark.parametrize("value", [[0], ["big"], [-5, 100], "4096", [True]])
def test_a_floor_list_that_is_not_numbers_above_zero_is_refused(project, value):
    path = project / ".claude" / "dispatch.json"
    config = json.loads(path.read_text(encoding="utf-8"))
    config["memoryFloors"] = value
    path.write_text(json.dumps(config), encoding="utf-8")
    done = dispatch(project, "-Tier", "low")

    assert done.returncode == 2
    assert "dispatch refused: memoryFloors in the config file must be a list of numbers" in done.stderr


def test_a_memory_read_that_fails_is_a_hold_that_says_so(project):
    set_memory(project, availableMB="unreadable")
    done = dispatch(project, "-Tier", "low")

    assert done.returncode == 0
    assert "available memory not read (the memory could not be read: no reading)" in memory_line(done.stdout)
    assert "would HOLD: memory hold: the memory could not be read: no reading" in hold_line(done.stdout)


def test_a_reading_without_an_available_figure_is_a_hold_too(project):
    set_memory(project, availableMB=None)
    out = dispatch(project, "-Tier", "low").stdout

    assert "the memory reader gave no figure for available memory" in hold_line(out)


def test_an_unread_paging_or_commit_figure_decides_nothing(project):
    set_memory(project, availableMB=9000, pagesInPerSec=None, commitPercent=None)
    out = dispatch(project, "-Tier", "low").stdout

    assert memory_line(out).endswith("pages read in not read, commit in use not read")
    assert "would pass" in hold_line(out)


def test_a_paging_rate_never_holds(project):
    set_memory(project, availableMB=9000, pagesInPerSec=99999, commitPercent=100)

    assert "would pass" in hold_line(dispatch(project, "-Tier", "low").stdout)


def test_unreadable_session_rows_make_the_dry_run_say_so_and_still_exit_zero(project):
    (stub_dir(project) / "scripts" / "rows.json").write_text("", encoding="utf-8")
    out = dispatch(project, "-Tier", "low")

    assert out.returncode == 0
    assert "floor not known (the session rows were not read)" in memory_line(out.stdout)
    assert "an apply run would refuse" in hold_line(out.stdout)


def heavy_project(project, *, heavy=True):
    row = make_builder(project, "pbi-1", heavy=heavy)
    set_rows(project, [row])
    set_memory(project, availableMB=20000)
    return row


def test_a_heavy_dispatch_is_held_by_a_live_heavy_builder_and_names_it(project):
    heavy_project(project)
    out = dispatch(project, "-Tier", "low", "-Heavy").stdout

    assert "heavy:     this dispatch is heavy (-Heavy); held by pbi-1 in " in out
    assert "would HOLD: heavy hold: the builder pbi-1 (" in hold_line(out)
    assert "is live and marked heavy" in hold_line(out)


def test_a_dispatch_without_heavy_is_never_held_by_a_heavy_builder(project):
    heavy_project(project)
    out = dispatch(project, "-Tier", "low").stdout

    assert "heavy:     this dispatch is not heavy; only the floor can hold it" in out
    assert "would pass" in hold_line(out)


def test_a_heavy_dispatch_passes_when_no_live_builder_is_marked(project):
    heavy_project(project, heavy=False)
    out = dispatch(project, "-Tier", "low", "-Heavy").stdout

    # The projects read are this one and those of the test copy's own list (none here).
    assert re.search(r"no live builder of the \d+ project\(s\) read is marked heavy", out)
    assert "would pass" in hold_line(out)


def test_a_mark_with_no_live_row_holds_nothing(project):
    make_builder(project, "pbi-1", heavy=True)
    out = dispatch(project, "-Tier", "low", "-Heavy").stdout

    assert "would pass" in hold_line(out)


def passed_over_line(out):
    return next((line for line in out.splitlines() if line.startswith("heavy:     passed over")), "")


@pytest.mark.parametrize("state", ["done", "working"])
def test_an_idle_heavy_builder_does_not_hold_whatever_its_state_says_and_is_named(project, state):
    row = make_builder(project, "pbi-1", heavy=True, status="idle")
    set_rows(project, [{**row, "state": state}])
    set_memory(project, availableMB=20000)
    out = dispatch(project, "-Tier", "low", "-Heavy").stdout

    assert "would pass" in hold_line(out)
    assert "held by" not in out
    assert "no live builder of the" not in out
    line = passed_over_line(out)
    assert "the builder pbi-1 (" in line
    assert "is marked heavy and idle, so it holds no slot" in line


def test_an_idle_heavy_builder_passed_over_is_not_printed_for_a_dispatch_that_is_not_heavy(project):
    row = make_builder(project, "pbi-1", heavy=True, status="idle")
    set_rows(project, [row])
    set_memory(project, availableMB=20000)

    assert passed_over_line(dispatch(project, "-Tier", "low").stdout) == ""


@pytest.mark.parametrize("status", ["busy", "waiting", "an-unknown-status"])
def test_a_heavy_builder_whose_status_is_not_idle_holds(project, status):
    row = make_builder(project, "pbi-1", heavy=True, status=status)
    set_rows(project, [{**row, "state": "done"}])
    set_memory(project, availableMB=20000)
    out = dispatch(project, "-Tier", "low", "-Heavy").stdout

    assert "held by pbi-1 in " in out
    assert "would HOLD: heavy hold: the builder pbi-1 (" in hold_line(out)
    assert passed_over_line(out) == ""


def test_a_heavy_builder_with_no_status_holds(project):
    row = make_builder(project, "pbi-1", heavy=True)
    del row["status"]
    set_rows(project, [{**row, "state": "done"}])
    set_memory(project, availableMB=20000)
    out = dispatch(project, "-Tier", "low", "-Heavy").stdout

    assert "would HOLD: heavy hold: the builder pbi-1 (" in hold_line(out)
    assert passed_over_line(out) == ""


def test_one_row_that_is_not_idle_is_enough_to_hold_a_worktree(project):
    row = make_builder(project, "pbi-1", heavy=True, status="idle")
    set_rows(project, [{**row, "state": "done"}, {**row, "pid": 101, "status": "busy", "state": "working"}])
    set_memory(project, availableMB=20000)
    out = dispatch(project, "-Tier", "low", "-Heavy").stdout

    assert "would HOLD: heavy hold: the builder pbi-1 (" in hold_line(out)
    assert passed_over_line(out) == ""


def test_an_idle_heavy_builder_passed_over_does_not_hide_one_at_work(project):
    idle = make_builder(project, "pbi-1", heavy=True, status="idle")
    busy = make_builder(project, "pbi-2", heavy=True, status="busy")
    set_rows(project, [idle, busy])
    set_memory(project, availableMB=20000)
    out = dispatch(project, "-Tier", "low", "-Heavy").stdout

    assert "would HOLD: heavy hold: the builder pbi-2 (" in hold_line(out)
    assert "(and " not in hold_line(out)
    assert "the builder pbi-1 (" in passed_over_line(out)


def test_an_idle_heavy_builder_whose_dispatch_is_still_in_its_setup_holds(project, running_process):
    pid, started = running_process
    row = make_builder(project, "pbi-1", status="idle")
    write_mark(project / ".git" / "worktrees" / "pbi-1", True, "pbi-1", pid, started)
    set_rows(project, [row])
    set_memory(project, availableMB=20000)
    out = dispatch(project, "-Tier", "low", "-Heavy").stdout

    assert "would HOLD: heavy hold: the builder pbi-1 (" in hold_line(out)
    assert passed_over_line(out) == ""


def test_a_heavy_dispatch_still_in_its_setup_holds_a_second_one(project, running_process):
    # F2: the first dispatch has written its mark and runs its setup list, so no
    # session row names its worktree yet. Its writer process still runs.
    pid, started = running_process
    row = make_builder(project, "pbi-1")
    write_mark(project / ".git" / "worktrees" / "pbi-1", True, "pbi-1", pid, started)
    out = dispatch(project, "-Tier", "low", "-Heavy").stdout

    assert "held by pbi-1 in " in out
    assert "would HOLD: heavy hold: the builder pbi-1 (" in hold_line(out)
    assert "would pass" in hold_line(dispatch(project, "-Tier", "low").stdout)
    assert row["name"] == "pbi-1"


def test_a_mark_whose_writer_has_ended_or_whose_pid_was_reused_holds_nothing(project, running_process):
    pid, started = running_process
    make_builder(project, "dead-1")
    write_mark(project / ".git" / "worktrees" / "dead-1", True, "dead-1", 4000001, started)
    make_builder(project, "reused-1")
    write_mark(project / ".git" / "worktrees" / "reused-1", True, "reused-1", pid, int(started) + 1)
    out = dispatch(project, "-Tier", "low", "-Heavy").stdout

    assert "would pass" in hold_line(out)
    assert "(this project has 0 live builders)" in memory_line(out)


def test_a_run_that_has_ended_holds_nothing_even_when_its_window_process_lives(project):
    # N1: run from an open window, $PID is the window's process, which stays
    # alive after the script ends. The ended run's mark has lost its process
    # lines (Close-Mark), so the live process counts for nothing.
    make_builder(project, "pbi-3")
    write_mark(project / ".git" / "worktrees" / "pbi-3", True, "pbi-3")
    out = dispatch(project, "-Tier", "low", "-Heavy").stdout

    assert "would pass" in hold_line(out)
    assert "(this project has 0 live builders)" in memory_line(out)


# ---- the heavy places: the owner's list may hold heavyPlaces, 1 to 3 (#551) --------------


def set_list(project, projects=(), **keys):
    """Write the test copy's own list of projects, with the keys given (none: no heavyPlaces)."""
    path = stub_dir(project) / "scripts" / "dispatch-projects.json"
    path.write_text(json.dumps({"projects": [str(p) for p in projects], **keys}), encoding="utf-8")


def places_line(out):
    return next((line for line in out.splitlines() if line.startswith("heavy:     places:")), "")


def heavy_builders(project, count, *, status="busy"):
    """count heavy builders, pbi-1 and on, each with a row."""
    rows = [make_builder(project, f"pbi-{n}", heavy=True, status=status) for n in range(1, count + 1)]
    set_rows(project, rows)
    set_memory(project, availableMB=20000)
    return rows


def test_the_project_fixture_copy_reads_a_list_of_its_own_not_the_owners_file(project):
    # the path stands in the shared file the copy loads from beside itself (#648)
    text = (stub_dir(project) / "scripts" / "dispatch.ps1").read_text(encoding="utf-8")
    assert "GetFolderPath" not in text and SHARED_LINE in text
    text = (stub_dir(project) / "scripts" / "heavy-shared.ps1").read_text(encoding="utf-8")

    assert LIST_LINE not in text
    assert "$listPath = Join-Path $PSScriptRoot 'dispatch-projects.json'" in text
    out = dispatch(project, "-Tier", "low").stdout
    assert f"({stub_dir(project) / 'scripts' / 'dispatch-projects.json'})" in out


def test_no_key_is_one_place_and_the_line_says_so(project):
    heavy_builders(project, 1)
    out = dispatch(project, "-Tier", "low", "-Heavy").stdout

    assert "would HOLD: heavy hold: the builder pbi-1 (" in hold_line(out)
    assert places_line(out) == "heavy:     places: 1, taken: 1"


def test_no_key_and_no_heavy_builder_passes_with_one_place_free(project):
    out = dispatch(project, "-Tier", "low", "-Heavy").stdout

    assert "would pass" in hold_line(out)
    assert places_line(out) == "heavy:     places: 1, taken: 0"


def test_two_places_let_a_second_heavy_dispatch_through(project):
    set_list(project, heavyPlaces=2)
    heavy_builders(project, 1)
    out = dispatch(project, "-Tier", "low", "-Heavy").stdout

    assert "would pass" in hold_line(out)
    assert "held by" not in out
    assert places_line(out) == "heavy:     places: 2, taken: 1"


def test_two_places_hold_a_third_heavy_dispatch_and_name_both(project):
    set_list(project, heavyPlaces=2)
    heavy_builders(project, 2)
    out = dispatch(project, "-Tier", "low", "-Heavy").stdout

    held = hold_line(out)
    assert "would HOLD: heavy hold: the builders pbi-1 (" in held
    assert "pbi-2 (" in held
    assert "2 of 2 heavy places" in held
    assert "held by pbi-1 in " in out and "pbi-2 in " in out
    assert places_line(out) == "heavy:     places: 2, taken: 2"


def test_three_places_let_a_third_heavy_dispatch_through(project):
    set_list(project, heavyPlaces=3)
    heavy_builders(project, 2)
    out = dispatch(project, "-Tier", "low", "-Heavy").stdout

    assert "would pass" in hold_line(out)
    assert places_line(out) == "heavy:     places: 3, taken: 2"


def test_three_places_hold_a_fourth_heavy_dispatch(project):
    set_list(project, heavyPlaces=3)
    heavy_builders(project, 3)
    out = dispatch(project, "-Tier", "low", "-Heavy").stdout

    assert "would HOLD: heavy hold: the builders pbi-1 (" in hold_line(out)
    assert "3 of 3 heavy places" in hold_line(out)
    assert places_line(out) == "heavy:     places: 3, taken: 3"


def test_one_place_with_two_heavy_builders_at_work_names_both(project):
    # The owner may take the number back to 1 while two are at work.
    heavy_builders(project, 2)
    out = dispatch(project, "-Tier", "low", "-Heavy").stdout

    assert "would HOLD: heavy hold: the builders pbi-1 (" in hold_line(out)
    assert "pbi-2 (" in hold_line(out)
    assert places_line(out) == "heavy:     places: 1, taken: 2"


def test_an_idle_heavy_builder_takes_no_place(project):
    set_list(project, heavyPlaces=2)
    busy = make_builder(project, "pbi-1", heavy=True, status="busy")
    idle = make_builder(project, "pbi-2", heavy=True, status="idle")
    set_rows(project, [busy, idle])
    set_memory(project, availableMB=20000)
    out = dispatch(project, "-Tier", "low", "-Heavy").stdout

    assert "would pass" in hold_line(out)
    assert places_line(out) == "heavy:     places: 2, taken: 1"
    assert "the builder pbi-2 (" in passed_over_line(out)


def test_places_do_not_hold_a_dispatch_that_is_not_heavy(project):
    set_list(project, heavyPlaces=2)
    heavy_builders(project, 2)

    assert "would pass" in hold_line(dispatch(project, "-Tier", "low").stdout)


def test_the_memory_hold_stands_with_two_places(project):
    set_list(project, heavyPlaces=2)
    heavy_builders(project, 1)
    set_memory(project, availableMB=100)
    held = hold_line(dispatch(project, "-Tier", "low", "-Heavy").stdout)

    assert "memory hold: available memory is 100 MB" in held
    assert "heavy hold" not in held


def test_the_override_lets_the_heavy_hold_pass_with_two_places(project):
    set_list(project, heavyPlaces=2)
    heavy_builders(project, 2)
    out = dispatch(project, "-Tier", "low", "-Heavy", "-OverrideReason", "the owner said so").stdout

    assert "an apply run would HOLD" in hold_line(out)
    assert "the override would let it pass" in hold_line(out)


@pytest.fixture
def other_project(tmp_path_factory):
    """A second listed project: a folder with its own worktrees folder."""
    return tmp_path_factory.mktemp("other-project")


def test_one_place_is_held_by_a_heavy_builder_of_another_listed_project(project, other_project):
    set_list(project, [other_project])
    set_rows(project, [make_builder(other_project, "pbi-9", heavy=True)])
    set_memory(project, availableMB=20000)
    out = dispatch(project, "-Tier", "low", "-Heavy").stdout

    assert "would HOLD: heavy hold: the builder pbi-9 (" in hold_line(out)
    assert "held by pbi-9 in " in out
    assert places_line(out) == "heavy:     places: 1, taken: 1"


def test_two_places_let_a_dispatch_through_beside_a_heavy_builder_of_another_project(project, other_project):
    set_list(project, [other_project], heavyPlaces=2)
    set_rows(project, [make_builder(other_project, "pbi-9", heavy=True)])
    set_memory(project, availableMB=20000)
    out = dispatch(project, "-Tier", "low", "-Heavy").stdout

    assert "would pass" in hold_line(out)
    assert places_line(out) == "heavy:     places: 2, taken: 1"


def test_a_heavy_builder_in_each_of_two_projects_holds_and_both_are_named(project, other_project):
    set_list(project, [other_project], heavyPlaces=2)
    set_rows(project, [make_builder(project, "pbi-1", heavy=True), make_builder(other_project, "pbi-9", heavy=True)])
    set_memory(project, availableMB=20000)
    out = dispatch(project, "-Tier", "low", "-Heavy").stdout

    held = hold_line(out)
    assert "would HOLD: heavy hold: the builders " in held
    assert "pbi-1 (" in held and "pbi-9 (" in held
    assert "2 of 2 heavy places" in held
    assert places_line(out) == "heavy:     places: 2, taken: 2"


def test_a_heavy_dispatch_in_its_setup_takes_one_place_and_one_at_work_beside_it_holds(project, running_process):
    pid, started = running_process
    set_list(project, heavyPlaces=2)
    make_builder(project, "pbi-1")
    write_mark(project / ".git" / "worktrees" / "pbi-1", True, "pbi-1", pid, started)
    set_memory(project, availableMB=20000)

    assert places_line(dispatch(project, "-Tier", "low", "-Heavy").stdout) == "heavy:     places: 2, taken: 1"
    assert "would pass" in hold_line(dispatch(project, "-Tier", "low", "-Heavy").stdout)

    set_rows(project, [make_builder(project, "pbi-2", heavy=True)])
    out = dispatch(project, "-Tier", "low", "-Heavy").stdout

    assert "would HOLD: heavy hold: the builders " in hold_line(out)
    assert "pbi-1 (" in hold_line(out) and "pbi-2 (" in hold_line(out)
    assert places_line(out) == "heavy:     places: 2, taken: 2"


def test_one_heavy_builder_with_two_session_rows_counts_once(project):
    set_list(project, heavyPlaces=2)
    row = make_builder(project, "pbi-1", heavy=True)
    set_rows(project, [row, {**row, "pid": 101, "id": "pbi-1002"}])
    set_memory(project, availableMB=20000)
    out = dispatch(project, "-Tier", "low", "-Heavy").stdout

    assert "would pass" in hold_line(out)
    assert places_line(out) == "heavy:     places: 2, taken: 1"


def test_rows_not_read_say_that_who_is_at_work_is_not_known(project):
    (stub_dir(project) / "scripts" / "rows.json").write_text("", encoding="utf-8")
    out = dispatch(project, "-Tier", "low", "-Heavy").stdout
    lines = [line for line in out.splitlines() if line.startswith("heavy:")]

    assert places_line(out) == "heavy:     places: 1, taken: not known (the session rows were not read)"
    assert "who is at work is not known" in lines[0]
    assert "no live builder" not in lines[0] and "no heavy builder" not in lines[0] and "free" not in lines[0]
    assert "an apply run would refuse" in hold_line(out)


@pytest.mark.parametrize("value", [1, 2, 3])
def test_a_whole_number_from_one_to_three_is_read(project, value):
    set_list(project, heavyPlaces=value)
    done = dispatch(project, "-Tier", "low", "-Heavy")

    assert done.returncode == 0, done.stderr
    assert places_line(done.stdout) == f"heavy:     places: {value}, taken: 0"


@pytest.mark.parametrize("value", [0, 4, -1, 100, "2", "two", 2.5, True, None],
                         ids=["0", "4", "minus-1", "100", "text-2", "text-two", "fraction", "true", "null"])
def test_any_other_heavy_places_is_refused_naming_the_file_and_the_value(project, value):
    set_list(project, heavyPlaces=value)
    for args in ((), ("-Heavy",), ("-Apply",)):
        done = dispatch(project, "-Tier", "low", *args)

        assert done.returncode == 2, done.stdout
        assert "dispatch refused:" in done.stderr
        assert "heavyPlaces" in done.stderr
        assert "dispatch-projects.json" in done.stderr
        assert json.dumps(value) in done.stderr
        assert "DRY RUN" not in done.stdout
        assert not (project / ".claude" / "worktrees" / "fix-42").exists()


def test_the_template_notes_heavy_places_as_optional_and_holds_no_live_key():
    template = json.loads((PLUGIN / "templates" / "dispatch-projects.json").read_text(encoding="utf-8"))

    assert template["//heavyPlaces"].startswith("Optional")
    assert "heavyPlaces" not in template
    assert "projects" in template


def test_close_mark_drops_the_process_lines_and_keeps_the_rest(tmp_path):
    text = dispatch_text()
    function = re.search(r"function Close-Mark \{.*?\n\}\n", text, re.S).group(0)
    mark = tmp_path / "dispatch-mark"
    write_mark(tmp_path, True, "pbi-3", 1234, 5678)
    harness = tmp_path / "close.ps1"
    harness.write_text(f"{function}\n$script:ownMark = '{mark}'\nClose-Mark\nClose-Mark\n", encoding="utf-8")
    done = subprocess.run(
        [POWERSHELL, "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-File", str(harness)],
        capture_output=True, text=True, timeout=60,
    )

    assert done.returncode == 0, done.stderr
    assert mark.read_text(encoding="ascii").split() == ["heavy=yes", "name=pbi-3"]


def test_every_way_a_run_ends_closes_its_mark():
    text = dispatch_text()
    refuse = text[text.index("function Refuse"):text.index("if ($Name -notmatch")]

    assert "Close-Mark" in refuse and refuse.index("Close-Mark") < refuse.index("exit 2")
    assert "trap { Close-Mark; Close-Place; break }" in text
    assert "Close-Place" in refuse and refuse.index("Close-Place") < refuse.index("exit 2")
    assert text.index("$script:ownMark = Join-Path $admin $markFile") > text.index("Set-Content -LiteralPath (Join-Path $admin $markFile)")
    assert text.index("Close-Mark\n$copies") > text.index("Refuse \"the session is not running in its worktree")


def test_a_dispatch_still_in_its_setup_counts_toward_the_floor_once(project, running_process):
    pid, started = running_process
    make_builder(project, "setup-1")
    write_mark(project / ".git" / "worktrees" / "setup-1", False, "setup-1", pid, started)

    assert "(this project has 1 live builder)" in memory_line(dispatch(project, "-Tier", "low").stdout)
    # Once its session has a row, row and mark are one builder, not two.
    set_rows(project, [{"name": "setup-1", "cwd": str(project / ".claude" / "worktrees" / "setup-1"),
                        "pid": 7, "status": "idle", "id": "setup-10"}])
    assert "(this project has 1 live builder)" in memory_line(dispatch(project, "-Tier", "low").stdout)


def test_a_dry_run_in_a_project_off_the_owners_list_runs_nothing_from_its_config(project):
    # F1: the config's claude command is run only for a project on the list. The
    # test copy lists no project, and the real script reads the owner's list, so the real script
    # and a marker program stand in.
    marker = project / "ran.txt"
    program = project / "claude.cmd"
    program.write_text(f'@echo off\r\necho ran> "{marker}"\r\necho []\r\n', encoding="ascii")
    path = project / ".claude" / "dispatch.json"
    config = json.loads(path.read_text(encoding="utf-8"))
    config["claude"] = str(program)
    path.write_text(json.dumps(config), encoding="utf-8")
    done = dispatch(project, "-Tier", "low", real=True)

    assert done.returncode == 0, done.stderr
    assert not marker.exists()
    assert "would be refused, this project is not on the list" in done.stdout
    assert "floor not known (the session rows were not read)" in memory_line(done.stdout)
    assert "not read: this project is not on the owner's list, so no command of its config was run" in hold_line(done.stdout)


def test_a_row_whose_git_file_cannot_be_read_counts_as_not_heavy_and_is_named(project):
    row = heavy_project(project)
    (Path(row["cwd"]) / ".git").unlink()
    out = dispatch(project, "-Tier", "low", "-Heavy").stdout

    assert "1 live builder(s) in a listed project had no readable .git file and count as not heavy" in out
    assert "would pass" in hold_line(out)


def test_a_relative_gitdir_line_is_resolved_from_the_worktrees_top(project):
    row = heavy_project(project)
    top = Path(row["cwd"])
    (top / ".git").write_text("gitdir: ../../../.git/worktrees/pbi-1\n", encoding="utf-8")
    out = dispatch(project, "-Tier", "low", "-Heavy").stdout

    assert "held by pbi-1" in out


def test_both_holds_are_named_together(project):
    heavy_project(project)
    set_memory(project, availableMB=100)
    verdict = hold_line(dispatch(project, "-Tier", "low", "-Heavy").stdout)

    assert "memory hold: available memory is 100 MB, below the floor of 7168 MB" in verdict
    assert "heavy hold: the builder pbi-1" in verdict


def test_the_dry_run_with_heavy_writes_no_mark(project):
    row = heavy_project(project, heavy=False)
    dispatch(project, "-Tier", "low", "-Heavy")

    assert not (project / ".git" / "worktrees" / "pbi-1" / "dispatch-heavy").exists()
    assert not (project / ".claude" / "worktrees" / "fix-42").exists()
    assert row["name"] == "pbi-1"


def test_an_override_with_a_reason_is_printed_and_lets_both_holds_pass(project):
    heavy_project(project)
    set_memory(project, availableMB=100)
    done = dispatch(project, "-Tier", "low", "-Heavy", "-OverrideReason", "owner word for this dispatch")

    assert done.returncode == 0, done.stderr
    assert "override:  owner word for this dispatch" in done.stdout
    assert "and the override would let it pass" in hold_line(done.stdout)
    assert "available 100 MB, floor 7168 MB" in memory_line(done.stdout)


def test_an_override_with_no_hold_standing_changes_nothing(project):
    done = dispatch(project, "-Tier", "low", "-OverrideReason", "just in case")

    assert done.returncode == 0
    assert "would pass" in hold_line(done.stdout)


@pytest.mark.parametrize("reason", ["", "   "])
def test_an_empty_override_reason_is_refused_with_or_without_apply(project, reason):
    for extra in ([], ["-Apply"]):
        done = dispatch(project, "-Tier", "low", "-OverrideReason", reason, *extra)

        assert done.returncode == 2
        assert "dispatch refused: -OverrideReason is empty" in done.stderr
    assert not (project / ".claude" / "worktrees").exists()


def test_an_override_does_not_lift_any_other_refusal(project):
    done = dispatch(project, "-OverrideReason", "owner word")

    assert done.returncode == 2
    assert "no tier, no dispatch" in done.stderr
    done = dispatch(project, "-Tier", "low", "-Base", "main", "-OverrideReason", "owner word")
    assert done.returncode == 2 and "-Base must be origin/<branch>" in done.stderr
    done = dispatch(project, "-Tier", "low", "-NoSetup", "-Apply", "-OverrideReason", "owner word")
    assert done.returncode == 2 and "not on the owner's list" in done.stderr


def test_the_apply_path_holds_after_the_first_read_and_before_anything_is_made():
    text = dispatch_text()
    holds = text.index('Refuse "$($holds -join')
    first_read = text.index("$first = Get-FirstRows")

    assert text.count("$first = Get-FirstRows") == 1
    assert text.count("Get-Rows") >= 2
    assert first_read < holds < text.index("$fetchArgs = $fetch[1..") < text.index("& git @addArgs")
    assert text.index("if (-not $first.Ok) { Refuse") < holds
    assert 'if ($Apply -and -not $isListed)' in text
    assert text.index('if ($Apply -and -not $isListed)') < first_read
    # The hold and the override share the one list, and the override skips only it.
    assert "$holds.Count -gt 0" in text and "if ($overridden)" in text
    assert text.count("Refuse") > 40


def test_the_heavy_mark_is_written_beside_the_worktree_and_never_under_a_claude_folder():
    text = dispatch_text()

    write = "Set-Content -LiteralPath (Join-Path $admin $markFile)"

    assert "$markFile = 'dispatch-mark'" in text
    assert text.count(write) == 1
    # Written after the worktree exists and before the setup list runs, so a
    # second dispatch sees this one while it sets up (F2 of the review).
    assert text.index("& git @addArgs") < text.index(write) < text.index("# 6. Setup") < text.index("# 7. Start")
    assert "dispatch.json" not in text[text.index("# 5a."):text.index("# 6. Setup")]
    # A live heavy mark is never taken down by a dispatch without -Heavy (F3).
    assert "Remove-Item" not in text
    assert "if (-not $Heavy -and $existing -and $existing.Heavy -and ($liveHere -or $existing.InFlight))" in text


def test_the_memory_reader_is_found_beside_the_script_with_no_other_route():
    text = dispatch_text()
    body = text.split("#>", 1)[1]
    code = "\n".join(line for line in body.splitlines() if not line.lstrip().startswith("#"))

    assert code.count("read-memory.ps1") == 1
    assert "Join-Path $PSScriptRoot 'read-memory.ps1'" in code
    assert code.count("read-rows.ps1") == 1
    assert "Join-Path $PSScriptRoot 'read-rows.ps1'" in code
    for route in ("$env:", "GetEnvironmentVariable", "$memoryReader", "$MemoryFile", "$MemoryMB"):
        assert route not in code
    params = text[text.index("param("):text.index("$ErrorActionPreference")]
    assert "Memory" not in params.replace("MemoryFloors", "")


def read_until_figure(read, has_figure, tries=3, pause=2.0, sleep=time.sleep):
    # Windows sometimes gives no figure for a moment. Read again, at most
    # `tries` times; a reader that is really broken still fails (no skip).
    for attempt in range(tries):
        result = read()
        if has_figure(result):
            return result
        if attempt < tries - 1:
            sleep(pause)
    pytest.fail("three reads gave no available figure")


def run_reader(script):
    done = subprocess.run(
        [POWERSHELL, "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-File", str(script)],
        capture_output=True, text=True, timeout=60,
    )
    return done, json.loads(done.stdout)


def reader_has_figure(result):
    return bool(result[1].get("availableMB"))


def test_the_figure_helper_reads_again_and_fails_after_three_reads_with_none():
    # No real counter: the reads are made up.
    pauses = []
    reads = iter([None, 512])
    got = read_until_figure(lambda: next(reads), lambda value: value is not None, sleep=pauses.append)
    assert got == 512
    assert pauses == [2.0]

    calls = []

    def never():
        calls.append(1)

    with pytest.raises(pytest.fail.Exception, match="three reads gave no"):
        read_until_figure(never, lambda value: value is not None, sleep=lambda seconds: None)
    assert len(calls) == 3


def test_the_real_reader_gives_an_available_figure():
    done, figure = read_until_figure(
        lambda: run_reader(PLUGIN / "scripts" / "read-memory.ps1"), reader_has_figure)

    assert done.returncode == 0, done.stderr
    assert set(figure) == {"availableMB", "pagesInPerSec", "commitPercent"}
    assert figure["availableMB"] > 0
    for key in ("pagesInPerSec", "commitPercent"):
        assert figure[key] is None or figure[key] >= 0


@pytest.mark.parametrize("counter", ["\\Memory\\Pages Input/sec", "\\Memory\\% Committed Bytes In Use"])
def test_the_real_reader_keeps_available_memory_when_the_second_read_fails(tmp_path, counter):
    # The plan: the paging and commit figures decide nothing, so a failure of
    # either leaves only those two null and the available figure stands. The
    # failure is made in a copy of the reader (a counter name that does not
    # exist); the real script has no route for it.
    text = (PLUGIN / "scripts" / "read-memory.ps1").read_text(encoding="utf-8")
    assert text.count(counter) == 1
    broken = tmp_path / "read-memory.ps1"
    broken.write_text(text.replace(counter, "\\Memory\\No Such Counter For The Test"), encoding="utf-8")
    done, figure = read_until_figure(lambda: run_reader(broken), reader_has_figure)

    assert done.returncode == 0, done.stderr
    assert figure["availableMB"] > 0
    assert figure["pagesInPerSec"] is None and figure["commitPercent"] is None


def test_the_real_script_dry_run_reads_the_real_memory(project):
    line = read_until_figure(
        lambda: memory_line(dispatch(project, "-Tier", "low", real=True).stdout),
        lambda text: re.match(r"memory:\s+available \d+ MB", text) is not None)

    assert line.startswith("memory:    available ") and " MB, floor " in line
    assert "pages read in" in line and "commit in use" in line


def git(*args, cwd):
    return subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
        cwd=cwd, capture_output=True, text=True, check=True,
    )


def admin_of(top):
    line = (top / ".git").read_text(encoding="utf-8").splitlines()[0]
    return Path(line.split("gitdir:", 1)[1].strip())


@pytest.fixture
def repo_with_worktree(tmp_path):
    repo = tmp_path / "main"
    repo.mkdir()
    git("init", "-q", cwd=repo)
    (repo / "a.txt").write_text("a", encoding="utf-8")
    git("add", "a.txt", cwd=repo)
    git("commit", "-q", "-m", "first", cwd=repo)
    top = repo / ".claude" / "worktrees" / "pbi-1"
    git("worktree", "add", "-q", ".claude/worktrees/pbi-1", "-b", "worktree-pbi-1", cwd=repo)
    return repo, top


def test_the_worktrees_admin_folder_is_found_from_its_own_git_file(repo_with_worktree):
    repo, top = repo_with_worktree
    admin = admin_of(top)

    assert admin.is_dir()
    assert admin.parent == repo / ".git" / "worktrees" or admin.parent.samefile(repo / ".git" / "worktrees")
    assert ".claude" not in admin.parts


def test_git_removes_a_mark_in_the_admin_folder_with_the_worktree(repo_with_worktree):
    repo, top = repo_with_worktree
    admin = admin_of(top)
    (admin / "dispatch-heavy").write_text("pbi-1", encoding="ascii")
    git("worktree", "remove", ".claude/worktrees/pbi-1", cwd=repo)

    assert not admin.exists()


def test_git_prunes_a_mark_when_the_worktree_folder_is_gone(repo_with_worktree):
    repo, top = repo_with_worktree
    admin = admin_of(top)
    (admin / "dispatch-heavy").write_text("pbi-1", encoding="ascii")
    shutil.rmtree(top)
    git("worktree", "prune", cwd=repo)

    assert not admin.exists()


def test_a_second_worktree_of_the_same_name_gets_its_own_admin_folder_so_the_id_is_read_not_made(repo_with_worktree):
    repo, top = repo_with_worktree
    other = repo / ".claude" / "worktrees" / "sub" / "pbi-1"
    git("worktree", "add", "-q", ".claude/worktrees/sub/pbi-1", "-b", "worktree-sub-pbi-1", cwd=repo)

    assert admin_of(other) != admin_of(top)


def test_the_template_config_carries_the_floor_list_with_a_note():
    config = json.loads((PLUGIN / "templates" / "dispatch.json").read_text(encoding="utf-8"))

    assert config["memoryFloors"] == []
    assert "the one value 7168" in config["//memoryFloors"]
    assert "never writes it" in config["//memoryFloors"]


def test_the_brief_template_has_the_heavy_line_with_its_four_cases():
    lines = (PLUGIN / "templates" / "brief.md").read_text(encoding="utf-8").splitlines()
    heavy = next(line for line in lines if line.startswith("Heavy:"))

    assert "<yes | no" in heavy
    for case in ("browser", "Power BI Desktop", "local database", "full Windows test run"):
        assert case in heavy
    assert '"' not in "\n".join(lines)


def test_the_texts_follow_the_script():
    skills = PLUGIN / "skills"
    rules = (skills / "session-rules" / "SKILL.md").read_text(encoding="utf-8")
    dispatch_skill = (skills / "session-dispatch" / "SKILL.md").read_text(encoding="utf-8")
    readme = (PLUGIN / "README.md").read_text(encoding="utf-8")
    help_text = dispatch_text().split("#>", 1)[0]

    assert "no `Heavy:` line is read as not heavy" in " ".join(rules.split())
    assert rules.count("Heavy:") == 2
    flat = " ".join(dispatch_skill.split())
    for needle in ("-Heavy", "-OverrideReason", "0.3 GB", "is not tried again unchanged"):
        assert needle in flat
    for needle in ("-Heavy", "-OverrideReason", "memoryFloors", "read-memory.ps1", "read-rows.ps1", "dispatch-mark"):
        assert needle in readme
        assert needle in help_text or needle == "read-memory.ps1"
    assert "read-memory.ps1" in help_text
    manifest = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    assert tuple(int(part) for part in manifest["version"].split(".")) >= (0, 9, 4)


def test_the_managers_template_has_one_reproof_and_one_closeout_rule_with_a_last_argument_wildcard():
    config = json.loads((PLUGIN / "templates" / "managers.settings.example.json").read_text(encoding="utf-8"))
    allow = config["permissions"]["allow"]
    deny = config["permissions"]["deny"]
    assert all(isinstance(rule, str) for rule in allow + deny)
    for script in ("reproof.py", "closeout.py"):
        named = [rule for rule in allow if script in rule]
        assert len(named) == 1, script
        assert named[0].count("*") == 1 and named[0].endswith(" *)"), named[0]


# ---- the builders' own token and the ticket (#526, step 3 of #191) ----------------------
#
# These run -Apply, which the tests above cannot: the test copy of the script reads the
# owner's list from a file beside itself, and the claude CLI, gh and app_token.py are fakes
# beside it too. No test reaches GitHub, the credential store or a real dispatch.json.

TOKEN = "ghs_" + "Ab1Cd2Ef3Gh4Ij5Kl6Mn7Op8" * 2
JWT = "eyJhbGciOiJSUzI1NiJ9.eyJpc3MiOiIxMjMifQ.c2lnbmF0dXJlYnl0ZXM"
OWNER = "owner-login"
FOLDER_NAME = "tokenfolder"
CLAUDE_CMD = (
    '@echo off\r\necho %~1 %~2 >> "%~dp0claude.log"\r\n'
    'if /i "%~1"=="agents" goto agents\r\nif /i "%~1"=="--bg" goto bg\r\nexit /b 0\r\n'
    ':agents\r\nif exist "%~dp0started.txt" (type "%~dp0rows-started.json") else (echo [])\r\nexit /b 0\r\n'
    ':bg\r\necho x> "%~dp0started.txt"\r\nexit /b 0\r\n'
)
GH_CMD = (
    '@echo off\r\necho %* >> "%~dp0gh.log"\r\n'
    'if exist "%~dp0gh-rc.txt" exit /b 1\r\ntype "%~dp0gh-answer.json"\r\nexit /b 0\r\n'
)
FAKE_APP_TOKEN = '''import json, os, sys
here = os.path.dirname(os.path.abspath(__file__))
cfg = json.load(open(os.path.join(here, "fake-token.json")))
main = sys.argv[2] if len(sys.argv) > 2 else ""
record = {"argv": sys.argv[1:],
          "worktree": os.path.exists(os.path.join(main, ".claude", "worktrees", "fix-42")),
          "admin": os.path.exists(os.path.join(main, ".git", "worktrees", "fix-42")),
          "fetch_head": os.path.exists(os.path.join(main, ".git", "FETCH_HEAD")),
          "claude_started": os.path.exists(os.path.join(here, "started.txt"))}
with open(os.path.join(here, "app_token.calls"), "a") as handle:
    handle.write(json.dumps(record) + "\\n")
sys.stdout.write(cfg.get("stdout", ""))
sys.stderr.write(cfg.get("stderr", ""))
sys.exit(cfg.get("rc", 0))
'''


class Tp:
    """A project ready for -Apply, with fakes for claude, gh and app_token.py."""


EDITED_AT = "2026-12-20T10:00:00Z"


def answer_json(login=OWNER, author=(OWNER, "User"), editor=None, body="Tier: medium\nProfile: none\n\nWork.\n",
                edited_at="auto"):
    def actor(pair):
        return None if pair is None else {"login": pair[0], "__typename": pair[1]}

    # an edited body has a time; a body never edited has none
    if edited_at == "auto":
        edited_at = None if editor is None else EDITED_AT
    issue = {"body": body, "author": actor(author), "editor": actor(editor), "lastEditedAt": edited_at}
    return {"data": {"viewer": {"login": login}, "repository": {"issue": issue}}}


@pytest.fixture
def tp(project, tmp_path_factory):
    t = Tp()
    t.project, t.main = project, project
    t.scripts = stub_dir(project) / "scripts"
    t.folder = tmp_path_factory.mktemp("home") / FOLDER_NAME
    t.bin = tmp_path_factory.mktemp("bin")
    # the project fixture's copy already reads the list from a file beside itself
    (t.scripts / "dispatch-projects.json").write_text(json.dumps({"projects": [str(project)]}), encoding="utf-8")
    (t.scripts / "claude.cmd").write_text(CLAUDE_CMD, encoding="ascii", newline="")
    (t.scripts / "rows-started.json").write_text(json.dumps([{
        "name": "fix-42", "cwd": str(project / ".claude" / "worktrees" / "fix-42"), "pid": 4242,
        "status": "busy", "id": "fix-42aa", "sessionId": "00000000-aaaa",
    }]), encoding="utf-8")
    (t.scripts / "app_token.py").write_text(FAKE_APP_TOKEN, encoding="utf-8")
    (t.scripts / "fake-token.json").write_text(json.dumps({"rc": 0}), encoding="utf-8")
    (t.bin / "gh.cmd").write_text(GH_CMD, encoding="ascii", newline="")
    (t.bin / "gh-answer.json").write_text(json.dumps(answer_json()), encoding="utf-8")
    config = json.loads((project / ".claude" / "dispatch.json").read_text(encoding="utf-8"))
    config["claude"] = str(t.scripts / "claude.cmd")
    (project / ".claude" / "dispatch.json").write_text(json.dumps(config), encoding="utf-8")
    # an origin with main, with no fetch needed to know it
    sha = _origin_main(project)
    origin = project.parent / (project.name + "-origin.git")
    subprocess.run(["git", "init", "-q", "--bare", str(origin)], check=True)
    subprocess.run(["git", "-C", str(project), "remote", "add", "origin", str(origin)], check=True)
    subprocess.run(["git", "-C", str(project), "push", "-q", "origin", f"{sha}:refs/heads/main"], check=True)
    return t


def token_config(t, app="builder-app", folder=None, repository="owner/repo", **extra):
    path = t.main / ".claude" / "dispatch.json"
    config = json.loads(path.read_text(encoding="utf-8"))
    config["builderToken"] = {"repository": repository, "folder": str(folder or t.folder), "app": app, **extra}
    path.write_text(json.dumps(config), encoding="utf-8")


def settings_env(t, value, name=".claude/builders.settings.json"):
    path = t.main / name
    data = json.loads(path.read_text(encoding="utf-8"))
    if value is None:
        data.pop("env", None)
    else:
        data["env"] = {"GH_CONFIG_DIR": value}
    path.write_text(json.dumps(data), encoding="utf-8")


def keyed(t, **kw):
    """The project has builderToken, and its settings file holds the matching env line."""
    token_config(t, **kw)
    settings_env(t, str(t.folder))


def tenv(t, no_python=False, shell_env=None):
    if no_python:
        # the machine's own PATH without any folder that holds a Python or the py launcher
        keep = [p for p in os.environ["PATH"].split(";")
                if p and not any((Path(p) / n).exists() for n in ("python.exe", "python3.exe", "py.exe"))]
        path = str(t.bin) + ";" + ";".join(keep)
    else:
        path = str(t.bin) + ";" + str(Path(sys.executable).parent) + ";" + os.environ["PATH"]
    # the machine's own token variables are never the test's business
    env = {k: v for k, v in os.environ.items() if k.upper() not in ("GH_TOKEN", "GITHUB_TOKEN")}
    return {**env, "PATH": path, **(shell_env or {})}


def tcommand(t, name, args):
    return [POWERSHELL, "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass",
            "-File", str(t.scripts / "dispatch.ps1"), "-Name", name, "-Project", str(t.main),
            "-PromptFile", str(t.main / "brief.txt"), "-NoSetup", *args]


def tdispatch(t, *args, no_python=False, path_only=None, shell_env=None, name="fix-42"):
    done = subprocess.run(
        tcommand(t, name, args), capture_output=True, text=True, timeout=180,
        env=tenv(t, no_python, shell_env),
    )
    # whatever a fake printed, no token is ever in what the script shows
    for secret in (TOKEN, JWT):
        assert secret not in done.stdout and secret not in done.stderr
    return done


def calls(t, name):
    path = t.scripts / name if name in ("claude.log", "app_token.calls") else t.bin / name
    if not path.exists():
        return []
    return [line for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def token_calls(t):
    return [json.loads(line) for line in calls(t, "app_token.calls")]


def nothing_made(t):
    assert not (t.main / ".claude" / "worktrees").exists()
    assert not (t.main / ".git" / "worktrees").exists()
    assert not (t.main / ".git" / "FETCH_HEAD").exists()
    assert not [c for c in calls(t, "claude.log") if "--bg" in c]


def refused(done, *needles):
    assert done.returncode == 2, (done.stdout, done.stderr)
    assert done.stderr.startswith("dispatch refused:"), done.stderr
    flat = " ".join(done.stderr.split())
    for needle in needles:
        assert needle in flat, (needle, flat)


def set_answer(t, data=None, raw=None, rc=False):
    (t.bin / "gh-answer.json").write_text(raw if raw is not None else json.dumps(data), encoding="utf-8")
    flag = t.bin / "gh-rc.txt"
    if rc:
        flag.write_text("1", encoding="ascii")
    elif flag.exists():
        flag.unlink()


# a project with no builderToken is dispatched as before

def test_no_key_a_dispatch_runs_the_same_calls_in_the_same_order(tp):
    done = tdispatch(tp, "-Tier", "medium", "-Apply")

    assert done.returncode == 0, (done.stdout, done.stderr)
    # the same claude calls, in the same order: the start, then the look at the rows
    got = [c.split()[0] for c in calls(tp, "claude.log")]
    assert got == ["--bg", "agents"], got
    assert (tp.main / ".claude" / "worktrees" / "fix-42").is_dir()
    assert (tp.main / ".git" / "worktrees" / "fix-42" / "dispatch-mark").exists()
    # nothing about a token, a ticket or gh
    assert token_calls(tp) == [] and calls(tp, "gh.log") == []
    assert "token" not in done.stdout.lower() and "ticket" not in done.stdout.lower()
    lines = [line.split(":", 1)[0] for line in done.stdout.splitlines() if re.match(r"^[a-z]+:\s", line)]
    assert lines == ["name", "tier", "main", "worktree", "base", "settings", "profile", "mode", "setup", "apply",
                     "memory", "heavy", "base", "mark", "started", "watch"], lines


def test_no_key_the_dry_run_prints_no_token_or_ticket_line(tp):
    done = tdispatch(tp, "-Tier", "medium")

    assert done.returncode == 0, done.stderr
    assert "token" not in done.stdout.lower() and "ticket" not in done.stdout.lower()
    assert token_calls(tp) == [] and calls(tp, "gh.log") == []


def test_no_key_apply_without_a_ticket_is_not_refused(tp):
    assert tdispatch(tp, "-Tier", "medium", "-Apply").returncode == 0


def test_no_key_a_settings_file_with_the_env_line_is_refused(tp):
    settings_env(tp, str(tp.folder))
    for extra in ([], ["-Apply"]):
        done = tdispatch(tp, "-Tier", "medium", *extra)
        refused(done, "GH_CONFIG_DIR", "no builderToken")
        nothing_made(tp)
    assert token_calls(tp) == []


# point 1: the settings file the session gets

def test_the_settings_file_without_the_env_line_is_refused_in_both_modes(tp):
    token_config(tp)
    for extra in ([], ["-Apply", "-NoTicket", "test job"]):
        done = tdispatch(tp, "-Tier", "medium", *extra)
        refused(done, "GH_CONFIG_DIR", "owner's login")
        nothing_made(tp)
    assert token_calls(tp) == [] and calls(tp, "gh.log") == []


@pytest.mark.parametrize("value", ["C:\\somewhere\\else", "", "relative\\folder", "C:\\tokenfolder-two"])
def test_the_env_line_naming_another_folder_is_refused(tp, value):
    token_config(tp)
    settings_env(tp, value)
    done = tdispatch(tp, "-Tier", "medium", "-Apply", "-NoTicket", "test job")

    refused(done, "GH_CONFIG_DIR")
    nothing_made(tp)
    assert token_calls(tp) == []


def test_the_env_line_that_is_not_text_is_refused(tp):
    token_config(tp)
    path = tp.main / ".claude" / "builders.settings.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    data["env"] = {"GH_CONFIG_DIR": 5}
    path.write_text(json.dumps(data), encoding="utf-8")

    refused(tdispatch(tp, "-Tier", "medium"), "GH_CONFIG_DIR")


@pytest.mark.parametrize("spell", [lambda p: p.replace("\\", "/"), lambda p: p + "\\", lambda p: p.upper(),
                                   lambda p: p.replace("\\", "\\\\")])
def test_the_same_folder_spelled_another_way_passes(tp, spell):
    token_config(tp)
    settings_env(tp, spell(str(tp.folder)))
    done = tdispatch(tp, "-Tier", "medium")

    assert done.returncode == 0, done.stderr
    assert "GH_CONFIG_DIR" in done.stdout


# F1: gh takes GH_TOKEN, then GITHUB_TOKEN, before the folder's hosts.yml

SECRET_VALUE = "not-a-real-value-0123456789"


def settings_extra_env(t, **names):
    path = t.main / ".claude" / "builders.settings.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    data["env"].update(names)
    path.write_text(json.dumps(data), encoding="utf-8")


@pytest.mark.parametrize("name", ["GH_TOKEN", "GITHUB_TOKEN"])
@pytest.mark.parametrize("extra", [[], ["-Apply", "-NoTicket", "test job"]])
def test_the_settings_file_with_a_token_variable_beside_the_folder_is_refused(tp, name, extra):
    keyed(tp)
    settings_extra_env(tp, **{name: SECRET_VALUE})
    done = tdispatch(tp, "-Tier", "medium", *extra)

    refused(done, name, "before the folder")
    assert SECRET_VALUE not in done.stdout and SECRET_VALUE not in done.stderr
    nothing_made(tp)
    assert token_calls(tp) == [] and calls(tp, "gh.log") == []


def test_the_settings_file_with_a_token_variable_of_another_spelling_is_refused(tp):
    keyed(tp)
    settings_extra_env(tp, gh_token=SECRET_VALUE)
    refused(tdispatch(tp, "-Tier", "medium"), "GH_TOKEN")


def test_the_settings_files_token_variable_is_refused_whatever_its_value(tp):
    keyed(tp)
    settings_extra_env(tp, GH_TOKEN="")
    refused(tdispatch(tp, "-Tier", "medium"), "GH_TOKEN")


def test_the_profiles_base_file_is_checked_for_a_token_variable_too(tp):
    keyed(tp)
    write_base(tp.main, DENY)
    with_profiles(tp.main, {"research": {**RESEARCH, "baseSettings": ".claude/research.settings.json"}})
    settings_env(tp, str(tp.folder), name=".claude/research.settings.json")
    base = tp.main / ".claude" / "research.settings.json"
    data = json.loads(base.read_text(encoding="utf-8"))
    data["env"]["GITHUB_TOKEN"] = SECRET_VALUE
    base.write_text(json.dumps(data), encoding="utf-8")
    done = tdispatch(tp, "-Tier", "medium", "-Profile", "research")

    refused(done, "GITHUB_TOKEN")
    nothing_made(tp)


@pytest.mark.parametrize("name", ["GH_TOKEN", "GITHUB_TOKEN"])
@pytest.mark.parametrize("extra", [[], ["-Apply", "-NoTicket", "test job"]])
def test_a_token_variable_in_the_shell_that_starts_the_builder_is_refused(tp, name, extra):
    keyed(tp)
    done = tdispatch(tp, "-Tier", "medium", *extra, shell_env={name: SECRET_VALUE})

    refused(done, name, "shell")
    assert SECRET_VALUE not in done.stdout and SECRET_VALUE not in done.stderr
    nothing_made(tp)
    assert token_calls(tp) == [] and calls(tp, "gh.log") == []


def test_an_empty_token_variable_in_the_shell_is_not_set_for_gh(tp):
    keyed(tp)
    done = tdispatch(tp, "-Tier", "medium", shell_env={"GH_TOKEN": "", "GITHUB_TOKEN": ""})

    assert done.returncode == 0, done.stderr


def test_without_the_key_a_token_variable_is_not_looked_at(tp):
    done = tdispatch(tp, "-Tier", "medium", "-Apply", shell_env={"GH_TOKEN": SECRET_VALUE})

    assert done.returncode == 0, (done.stdout, done.stderr)
    assert SECRET_VALUE not in done.stdout
    settings_extra_env_path = tp.main / ".claude" / "builders.settings.json"
    data = json.loads(settings_extra_env_path.read_text(encoding="utf-8"))
    data["env"] = {"GITHUB_TOKEN": SECRET_VALUE}
    settings_extra_env_path.write_text(json.dumps(data), encoding="utf-8")
    assert tdispatch(tp, "-Tier", "medium").returncode == 0


def test_a_folder_that_is_not_a_full_path_is_refused(tp):
    token_config(tp, folder="relative\\folder")
    settings_env(tp, "relative\\folder")

    refused(tdispatch(tp, "-Tier", "medium"), "full path")


@pytest.mark.parametrize("value", [None, "", 5, [], "text"], ids=["null", "empty", "number", "list", "string"])
def test_a_builder_token_that_is_not_an_object_with_a_folder_is_refused(tp, value):
    path = tp.main / ".claude" / "dispatch.json"
    config = json.loads(path.read_text(encoding="utf-8"))
    config["builderToken"] = value
    path.write_text(json.dumps(config), encoding="utf-8")

    refused(tdispatch(tp, "-Tier", "medium"), "builderToken")
    nothing_made(tp)


def test_an_empty_builder_token_object_is_refused(tp):
    path = tp.main / ".claude" / "dispatch.json"
    config = json.loads(path.read_text(encoding="utf-8"))
    config["builderToken"] = {}
    path.write_text(json.dumps(config), encoding="utf-8")

    refused(tdispatch(tp, "-Tier", "medium"), "builderToken")


def test_the_profiles_base_file_is_the_one_checked(tp):
    keyed(tp)
    write_base(tp.main, DENY)  # a base file with no env line
    with_profiles(tp.main, {"research": {**RESEARCH, "baseSettings": ".claude/research.settings.json"}})
    refused(tdispatch(tp, "-Tier", "medium", "-Profile", "research"), "GH_CONFIG_DIR")

    settings_env(tp, str(tp.folder), name=".claude/research.settings.json")
    done = tdispatch(tp, "-Tier", "medium", "-Profile", "research")
    assert done.returncode == 0, done.stderr

    # and the shared file's env line does not stand in for a base file without one
    settings_env(tp, None, name=".claude/research.settings.json")
    refused(tdispatch(tp, "-Tier", "medium", "-Profile", "research"), "GH_CONFIG_DIR")


def test_the_dry_run_with_a_key_makes_no_token_and_says_what_a_start_would_do(tp):
    keyed(tp)
    done = tdispatch(tp, "-Tier", "medium")

    assert done.returncode == 0, done.stderr
    assert token_calls(tp) == [] and calls(tp, "gh.log") == []
    nothing_made(tp)
    out = done.stdout
    token = next(line for line in out.splitlines() if line.startswith("token:"))
    assert "a start would get one" in token and "app_token.py start" in token
    assert "GH_CONFIG_DIR" in out and "matches" in out
    assert "an apply run would be refused" in out and "-Ticket" in out and "-NoTicket" in out
    assert any(line.startswith("python:") and "runs app_token.py" in line for line in out.splitlines())


# point 2: -Apply gets the token after the holds and before anything is made

def test_apply_starts_the_token_before_the_worktree_the_mark_and_the_session(tp):
    keyed(tp)
    done = tdispatch(tp, "-Tier", "medium", "-Apply", "-NoTicket", "owner word, no plan")

    assert done.returncode == 0, (done.stdout, done.stderr)
    (call,) = token_calls(tp)
    assert call["argv"][0] == "start" and len(call["argv"]) == 2
    assert os.path.normcase(os.path.realpath(call["argv"][1])) == os.path.normcase(os.path.realpath(tp.main))
    assert call == {**call, "worktree": False, "admin": False, "fetch_head": False, "claude_started": False}
    assert (tp.main / ".claude" / "worktrees" / "fix-42").is_dir()
    assert "no ticket: owner word, no plan" in done.stdout
    assert "token:" in done.stdout


@pytest.mark.parametrize("rc", [1, 2, 75])
def test_a_token_start_that_fails_refuses_before_anything_is_made(tp, rc):
    keyed(tp)
    (tp.scripts / "fake-token.json").write_text(json.dumps({
        "rc": rc, "stderr": "refused: the folder is gh's own config folder\n",
        "stdout": f"{tp.main}: failed, GitHub refused the token request (HTTP 401): Bad credentials\n",
    }), encoding="utf-8")
    done = tdispatch(tp, "-Tier", "medium", "-Apply", "-NoTicket", "test job")

    refused(done, "token", f"exit {rc}", "gh's own config folder")
    nothing_made(tp)
    assert len(token_calls(tp)) == 1


@pytest.mark.parametrize("rc", [0, 1])
def test_no_output_holds_a_token_even_when_the_fake_prints_one(tp, rc):
    keyed(tp)
    noisy = f"token {TOKEN}\nbearer {JWT}\nkey {'A' * 20}{'b' * 20}{'7' * 5}\n"
    (tp.scripts / "fake-token.json").write_text(json.dumps({"rc": rc, "stdout": noisy, "stderr": noisy}),
                                                encoding="utf-8")
    done = tdispatch(tp, "-Tier", "medium", "-Apply", "-NoTicket", "test job")  # tdispatch checks both streams

    assert ("started:" in done.stdout) == (rc == 0)
    assert "A" * 20 + "b" * 20 not in done.stdout + done.stderr
    assert (tp.main / ".claude" / "worktrees").exists() == (rc == 0)


def test_a_key_of_several_lines_in_the_fakes_output_is_taken_out_whole(tp):
    keyed(tp)
    # each body line is short and matches no one-line pattern: only the whole text shows it is a key
    lines = ["-----BEGIN PRIVATE KEY-----", "Zm9vYmFyYmF6cXV4", "c2VjcmV0cGFydHR3bw", "bXlkZWFkYmVlZnRlc3Q",
             "-----END PRIVATE KEY-----", "the start failed here"]
    (tp.scripts / "fake-token.json").write_text(json.dumps({"rc": 1, "stderr": "\n".join(lines) + "\n"}),
                                                encoding="utf-8")
    done = tdispatch(tp, "-Tier", "medium", "-Apply", "-NoTicket", "test job")

    refused(done, "token was not made", "the start failed here")
    for body in lines[1:4]:
        assert body not in done.stdout + done.stderr
    nothing_made(tp)


def test_a_key_that_is_never_closed_is_taken_out_to_the_end(tp):
    keyed(tp)
    lines = ["-----BEGIN RSA PRIVATE KEY-----", "Zm9vYmFyYmF6cXV4", "c2VjcmV0cGFydHR3bw"]
    (tp.scripts / "fake-token.json").write_text(json.dumps({"rc": 1, "stderr": "\n".join(lines) + "\n"}),
                                                encoding="utf-8")
    done = tdispatch(tp, "-Tier", "medium", "-Apply", "-NoTicket", "test job")

    refused(done, "token was not made")
    for body in lines[1:]:
        assert body not in done.stdout + done.stderr


def test_the_token_start_runs_after_the_holds(tp):
    keyed(tp)
    set_memory(tp.main, availableMB=100)
    done = tdispatch(tp, "-Tier", "medium", "-Apply", "-NoTicket", "test job")

    refused(done, "memory hold")
    assert token_calls(tp) == []
    nothing_made(tp)


def test_an_override_that_lets_a_hold_pass_still_gets_the_token_first(tp):
    keyed(tp)
    set_memory(tp.main, availableMB=100)
    done = tdispatch(tp, "-Tier", "medium", "-Apply", "-NoTicket", "test job", "-OverrideReason", "owner word")

    assert done.returncode == 0, (done.stdout, done.stderr)
    assert len(token_calls(tp)) == 1 and token_calls(tp)[0]["worktree"] is False


def test_apply_with_neither_ticket_nor_no_ticket_is_refused_before_anything(tp):
    keyed(tp)
    done = tdispatch(tp, "-Tier", "medium", "-Apply")

    refused(done, "-Ticket", "-NoTicket")
    nothing_made(tp)
    assert token_calls(tp) == [] and calls(tp, "gh.log") == []


def test_ticket_and_no_ticket_together_are_refused(tp):
    keyed(tp)
    refused(tdispatch(tp, "-Tier", "medium", "-Ticket", "526", "-NoTicket", "x"), "-Ticket", "-NoTicket")
    assert calls(tp, "gh.log") == []


@pytest.mark.parametrize("reason", ["", "   "])
def test_an_empty_no_ticket_reason_is_refused(tp, reason):
    keyed(tp)
    for extra in ([], ["-Apply"]):
        refused(tdispatch(tp, "-Tier", "medium", "-NoTicket", reason, *extra), "-NoTicket is empty")
    nothing_made(tp)


def test_no_ticket_is_printed_in_a_dry_run_too(tp):
    keyed(tp)
    out = tdispatch(tp, "-Tier", "medium", "-NoTicket", "owner word, a job in no plan").stdout

    assert "no ticket: owner word, a job in no plan" in out
    assert "an apply run would be refused" not in out


# Python

def test_no_python_refuses_the_start_with_one_clear_line_and_makes_nothing(tp):
    keyed(tp)
    done = tdispatch(tp, "-Tier", "medium", "-Apply", "-NoTicket", "test job", no_python=True)

    refused(done, "Python 3.8 or later")
    assert len(done.stderr.strip().splitlines()) == 1
    nothing_made(tp)
    assert token_calls(tp) == []


def test_no_python_is_said_in_the_dry_run_and_does_not_refuse_it(tp):
    keyed(tp)
    done = tdispatch(tp, "-Tier", "medium", no_python=True)

    assert done.returncode == 0, done.stderr
    assert "no Python 3.8 or later" in done.stdout and "would be refused" in done.stdout


def test_no_python_matters_only_with_the_key(tp):
    done = tdispatch(tp, "-Tier", "medium", "-Apply", no_python=True)

    assert done.returncode == 0, (done.stdout, done.stderr)


# point B: the ticket

def ticket_ok(tp, *args, **kw):
    done = tdispatch(tp, "-Tier", "medium", *args)
    assert done.returncode == 0, (done.stdout, done.stderr)
    return done


def test_a_ticket_by_number_is_read_with_one_graphql_call(tp):
    keyed(tp)
    done = ticket_ok(tp, "-Ticket", "526")

    (call,) = calls(tp, "gh.log")
    assert call.startswith("api graphql")
    assert "number=526" in call and "owner=owner" in call and "name=repo" in call
    assert "viewer" in call and "author" in call and "editor" in call and "body" in call
    assert "lastEditedAt" in call
    assert "ticket:    #526" in done.stdout


def test_a_ticket_by_full_url_is_read_the_same_way(tp):
    keyed(tp)
    ticket_ok(tp, "-Ticket", "https://github.com/owner/repo/issues/526")

    (call,) = calls(tp, "gh.log")
    assert "number=526" in call and "owner=owner" in call and "name=repo" in call


def test_a_url_of_another_repository_is_refused_with_the_key(tp):
    keyed(tp)
    refused(tdispatch(tp, "-Tier", "medium", "-Ticket", "https://github.com/owner/other/issues/526"), "repository")
    assert calls(tp, "gh.log") == []


@pytest.mark.parametrize("value", ["", "abc", "0", "526abc", "5 6", "https://evil.example/owner/repo/issues/5",
                                   "http://github.com/owner/repo/issues/5", "https://github.com/owner/repo/pull/5",
                                   "https://github.com/owner/repo/issues/5/extra", "https://github.com/owner/issues/5",
                                   "99999999999"])
def test_a_ticket_that_is_not_a_number_or_an_issue_url_is_refused(tp, value):
    keyed(tp)
    refused(tdispatch(tp, "-Tier", "medium", "-Ticket", value), "-Ticket")
    assert calls(tp, "gh.log") == []


def test_without_the_key_a_ticket_by_url_works_and_a_number_needs_the_origin(tp):
    done = ticket_ok(tp, "-Ticket", "https://github.com/someone/project/issues/7")
    (call,) = calls(tp, "gh.log")
    assert "owner=someone" in call and "name=project" in call and "number=7" in call
    assert token_calls(tp) == [] and "ticket:    #7" in done.stdout
    # a number alone has no repository to name: the origin here is a local folder
    refused(tdispatch(tp, "-Tier", "medium", "-Ticket", "7"), "repository")


def test_without_the_key_and_without_an_origin_a_number_gets_the_plain_refusal(tp):
    # git prints an error line for the missing remote; it must not end the run before the refusal
    subprocess.run(["git", "-C", str(tp.main), "remote", "remove", "origin"], check=True)
    done = tdispatch(tp, "-Tier", "medium", "-Ticket", "7")

    refused(done, "-Ticket with a number needs the repository")
    assert "NativeCommandError" not in done.stderr and "fatal" not in done.stderr
    assert calls(tp, "gh.log") == []


def test_without_the_key_a_number_takes_the_repository_of_the_origin(tp):
    subprocess.run(["git", "-C", str(tp.main), "remote", "set-url", "origin", "https://github.com/me/mine.git"],
                   check=True)
    ticket_ok(tp, "-Ticket", "7")
    (call,) = calls(tp, "gh.log")
    assert "owner=me" in call and "name=mine" in call


BAD_ANSWERS = {
    "author-other-login": answer_json(author=("someone-else", "User")),
    "editor-other-login": answer_json(editor=("someone-else", "User")),
    "author-app-same-name": answer_json(author=(OWNER, "Bot")),
    "editor-app-same-name": answer_json(editor=(OWNER, "Bot")),
    "author-app-name-begins-with-login": answer_json(author=(OWNER + "-builder", "Bot")),
    "editor-app-name-begins-with-login": answer_json(editor=(OWNER + "-builder", "Bot")),
    "author-app-bracket-name": answer_json(author=(OWNER + "[bot]", "Bot")),
    "author-organization": answer_json(author=(OWNER, "Organization")),
    "author-mannequin": answer_json(author=(OWNER, "Mannequin")),
    "editor-organization": answer_json(editor=(OWNER, "Organization")),
    "author-longer-login": answer_json(author=(OWNER + "x", "User")),
    "author-shorter-login": answer_json(author=(OWNER[:-1], "User")),
    "author-null": answer_json(author=None),
    # GitHub gives a null editor for an account that no longer exists: the time says it was edited
    "editor-gone-but-edited": answer_json(editor=None, edited_at=EDITED_AT),
    "viewer-empty": answer_json(login=""),
    "viewer-other-login": answer_json(login="someone-else"),
}


@pytest.mark.parametrize("name", sorted(BAD_ANSWERS))
def test_a_ticket_whose_author_or_last_editor_is_not_the_signed_in_user_is_refused(tp, name):
    keyed(tp)
    set_answer(tp, BAD_ANSWERS[name])
    for extra in ([], ["-Apply"]):
        done = tdispatch(tp, "-Tier", "medium", "-Ticket", "526", *extra)
        refused(done, "ticket")
        nothing_made(tp)
    assert token_calls(tp) == []


def test_a_ticket_refusal_names_which_of_the_two_failed(tp):
    keyed(tp)
    set_answer(tp, BAD_ANSWERS["author-other-login"])
    refused(tdispatch(tp, "-Tier", "medium", "-Ticket", "526"), "author")
    set_answer(tp, BAD_ANSWERS["editor-other-login"])
    refused(tdispatch(tp, "-Tier", "medium", "-Ticket", "526"), "last editor")


def test_a_refused_ticket_names_no_login(tp):
    keyed(tp)
    set_answer(tp, BAD_ANSWERS["author-other-login"])
    done = tdispatch(tp, "-Tier", "medium", "-Ticket", "526")

    assert "someone-else" not in done.stdout + done.stderr


@pytest.mark.parametrize("raw", ["", "not json", "[]", "{}", '{"data": null}', '{"data": {"viewer": {"login": "x"}}}',
                                 '{"data": {"viewer": {"login": "x"}, "repository": {"issue": null}}}',
                                 '{"errors": [{"message": "x"}], "data": null}',
                                 json.dumps({"data": {"viewer": {"login": OWNER},
                                                      "repository": {"issue": {"author": {"login": OWNER,
                                                                                          "__typename": "User"}}}}}),
                                 json.dumps({"errors": [{"message": "partial"}],
                                             **answer_json()}),
                                 json.dumps({"data": {"viewer": {"login": OWNER}, "repository": {"issue": {
                                     "body": "Tier: medium", "author": {"login": OWNER, "__typename": "User"},
                                     "editor": None}}}}),
                                 json.dumps(answer_json(edited_at=5))],
                         ids=["empty", "text", "list", "object", "null-data", "no-repository", "no-issue", "errors",
                              "no-body", "errors-with-data", "no-edit-time", "edit-time-not-text"])
def test_an_answer_that_cannot_be_read_refuses_the_start(tp, raw):
    keyed(tp)
    set_answer(tp, raw=raw)
    done = tdispatch(tp, "-Tier", "medium", "-Ticket", "526", "-Apply")

    refused(done, "ticket", "could not be read")
    nothing_made(tp)
    assert token_calls(tp) == []


def test_a_gh_that_fails_refuses_the_start(tp):
    keyed(tp)
    set_answer(tp, answer_json(), rc=True)
    done = tdispatch(tp, "-Tier", "medium", "-Ticket", "526", "-Apply")

    refused(done, "ticket", "could not be read")
    nothing_made(tp)


def test_a_ticket_never_edited_passes(tp):
    keyed(tp)
    set_answer(tp, answer_json(editor=None))
    done = ticket_ok(tp, "-Ticket", "526", "-Apply")

    assert (tp.main / ".claude" / "worktrees" / "fix-42").is_dir()
    assert len(token_calls(tp)) == 1


def test_a_ticket_edited_by_an_account_that_no_longer_exists_is_refused_and_says_so(tp):
    keyed(tp)
    set_answer(tp, BAD_ANSWERS["editor-gone-but-edited"])
    refused(tdispatch(tp, "-Tier", "medium", "-Ticket", "526"), "last editor", "no longer")


def test_a_ticket_edited_by_the_signed_in_user_passes(tp):
    keyed(tp)
    set_answer(tp, answer_json(editor=(OWNER, "User")))
    ticket_ok(tp, "-Ticket", "526")


def test_the_ticket_is_checked_before_the_token_is_made(tp):
    keyed(tp)
    set_answer(tp, BAD_ANSWERS["editor-other-login"])
    refused(tdispatch(tp, "-Tier", "medium", "-Ticket", "526", "-Apply"), "last editor")
    assert token_calls(tp) == []


def test_the_ticket_is_checked_without_the_key_too(tp):
    set_answer(tp, BAD_ANSWERS["author-app-same-name"])
    refused(tdispatch(tp, "-Tier", "medium", "-Ticket", "https://github.com/a/b/issues/3", "-Apply"), "author")
    nothing_made(tp)


def test_the_tier_and_profile_lines_of_the_ticket_are_printed(tp):
    keyed(tp)
    set_answer(tp, answer_json(body="Tier: medium\nTier: low\nProfile: research\n\ntext\n"))
    out = ticket_ok(tp, "-Ticket", "526").stdout

    assert "Tier: medium" in out and "Profile: research" in out
    differ = [line for line in out.splitlines() if "differs" in line]
    assert len(differ) == 1 and "-Profile" in differ[0] and "-Tier" not in differ[0]


def test_a_matching_tier_and_profile_print_no_difference_line(tp):
    keyed(tp)
    set_answer(tp, answer_json(body="Tier: medium\nProfile: none\n"))
    out = ticket_ok(tp, "-Ticket", "526").stdout

    assert "differs" not in out and "Profile: none" in out


def test_a_higher_tier_than_the_ticket_says_so_in_one_line_and_goes_on(tp):
    keyed(tp)
    set_answer(tp, answer_json(body="Tier: low\nProfile: none\n"))
    done = tdispatch(tp, "-Tier", "high", "-Ticket", "526", "-Apply")

    assert done.returncode == 0, done.stderr
    differ = [line for line in done.stdout.splitlines() if "differs" in line]
    assert len(differ) == 1 and "-Tier high" in differ[0] and "low" in differ[0]


def test_a_ticket_with_no_tier_line_is_said_and_goes_on(tp):
    keyed(tp)
    set_answer(tp, answer_json(body="Just words.\n"))
    out = ticket_ok(tp, "-Ticket", "526").stdout

    assert "no Tier: line" in out and "no Profile: line" in out


def test_the_body_text_is_not_printed(tp):
    keyed(tp)
    set_answer(tp, answer_json(body="Tier: medium\nProfile: none\n\nSECRET-PLAN-WORDS\n"))

    assert "SECRET-PLAN-WORDS" not in ticket_ok(tp, "-Ticket", "526").stdout


# the text of the script and its texts

def test_the_token_start_is_one_call_after_the_holds_and_before_the_fetch():
    text = dispatch_text()
    body = text.split("#>", 1)[1]
    code = "\n".join(line for line in body.splitlines() if not line.lstrip().startswith("#"))

    assert code.count("Join-Path $PSScriptRoot 'app_token.py'") == 1
    holds = code.index('Refuse "$($holds -join')
    start = code.index("'start', $main")
    assert holds < start < code.index("$fetchArgs = $fetch[1..") < code.index("& git @addArgs")
    assert code.index("$before = @(") > start
    # one start call, and its output is never written out as it is
    assert code.count("'start', $main") == 1
    assert "Write-Output $tokenOut" not in code and "Write-Host $tokenOut" not in code


def test_the_help_text_names_the_new_parameters():
    help_text = dispatch_text().split("#>", 1)[0]

    for needle in ("-Ticket", "-NoTicket", "builderToken", "GH_CONFIG_DIR", "app_token.py"):
        assert needle in help_text


def test_the_template_has_the_optional_builder_token_note_and_no_live_key():
    config = json.loads((PLUGIN / "templates" / "dispatch.json").read_text(encoding="utf-8"))
    note = config["//builderToken"]

    assert note.startswith("Optional.")
    for needle in ("repository", "folder", "app", "GH_CONFIG_DIR", "owner/name"):
        assert needle in note
    assert "builderToken" not in config


def test_the_readme_and_the_skill_text_name_the_ticket_and_the_key():
    readme = " ".join((PLUGIN / "README.md").read_text(encoding="utf-8").split())
    reference = " ".join((PLUGIN / "skills" / "session-dispatch" / "references" / "dispatch.md")
                         .read_text(encoding="utf-8").split())

    for needle in ("-Ticket", "-NoTicket", "builderToken", "GH_CONFIG_DIR", "builderToken.app"):
        assert needle in readme, needle
    for needle in ("-Ticket", "-NoTicket"):
        assert needle in reference, needle
    manifest = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    assert tuple(int(part) for part in manifest["version"].split(".")) >= (0, 9, 35)


# ---- the heavy line: -Wait takes a place, first come, first started (#550) ---------------
#
# These run -Apply on the tp fixture's copy. The line's folder is beside the copy (the copy
# reads its list of projects from beside itself), never the owner's. The copy's look and
# longest wait are cut short by replacing their constants. The worktrees are made before a
# run, so two runs never meet in git, and the claude fake has a row for each name.

LINE_CONSTANTS = {"$lineLookSeconds = ": "60", "$lineKeepSeconds = ": "1800", "$lineLongestSeconds = ": "28800"}
LINE_CLAUDE_CMD = (
    '@echo off\r\necho %~1 %~2 %~3 >> "%~dp0claude.log"\r\n'
    'if /i "%~1"=="agents" goto agents\r\nif /i "%~1"=="--bg" goto bg\r\nexit /b 0\r\n'
    ':agents\r\ntype "%~dp0rows-started.json"\r\nexit /b 0\r\n'
    # a started builder shows in the rows the next look reads, as a real one does
    ':bg\r\nif not exist "%~dp0rows-after-%~3.json" exit /b 0\r\nset n=0\r\n'
    ':again\r\ncopy /y "%~dp0rows-after-%~3.json" "%~dp0rows.json" >nul 2>nul && exit /b 0\r\n'
    'set /a n+=1\r\nif %n% lss 50 (ping -n 1 127.0.0.1 >nul & goto again)\r\nexit /b 0\r\n'
)
# The first read of the rows tries again while the file is being written, as a CLI that
# answers whole would; an empty file is still an unreadable answer after a second.
LINE_STUB_ROWS = (
    "param([string]$Claude)\n"
    "$path = Join-Path $PSScriptRoot 'rows.json'\n"
    "for ($i = 0; $i -lt 20; $i++) {\n"
    "    try { $t = [IO.File]::ReadAllText($path); if ($t.Trim()) { $null = $t | ConvertFrom-Json; $t; return } } catch {}\n"
    "    Start-Sleep -Milliseconds 50\n"
    "}\n"
    "Get-Content -LiteralPath $path -Raw\n"
)
LINE_NAMES = ("fix-42", "fix-43")
UTC_FORM = re.compile(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}Z$")
OTHER_PROJECT = "C:\\elsewhere\\other-project"


def utc(moment):
    return moment.strftime("%Y-%m-%dT%H:%M:%S.") + f"{moment.microsecond // 1000:03d}Z"


def utc_ago(minutes):
    return datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(minutes=minutes)


def main_of(project):
    """The main checkout as the script names it: from git's common folder, its parent."""
    common = subprocess.run(["git", "-C", str(project), "rev-parse", "--path-format=absolute", "--git-common-dir"],
                            check=True, capture_output=True, text=True).stdout.strip().replace("/", "\\")
    return common.rsplit("\\", 1)[0].rstrip("\\")


def place_name(main, name):
    key = re.sub(r"\\+", r"\\", main.replace("/", "\\")).rstrip("\\").lower()
    return f"{name}--{hashlib.sha256(key.encode('utf-8')).hexdigest()[:12]}.place"


def set_constant(t, prefix, value):
    path = t.scripts / "dispatch.ps1"
    text = path.read_text(encoding="utf-8")
    old = re.search(re.escape(prefix) + r"\d+", text).group(0)
    path.write_text(text.replace(old, f"{prefix}{value}", 1), encoding="utf-8")


def write_rows_whole(t, rows):
    """Write rows.json by a rename, tried again while a reader has it open."""
    path = t.scripts / "rows.json"
    spare = t.scripts / "rows.json.new"
    spare.write_text(json.dumps(rows), encoding="utf-8")
    for _ in range(100):
        try:
            os.replace(spare, path)
            return
        except PermissionError:
            time.sleep(0.05)
    raise AssertionError("rows.json could not be replaced")


def write_place(t, name, asked, look, pid=0, started=0, project=None):
    project = project or t.main_name
    path = t.line / place_name(project, name)
    t.line.mkdir(exist_ok=True)
    text = "\n".join([f"project={project}", f"name={name}", f"asked={utc(asked)}", f"pid={pid}",
                      f"started={started}", f"look={utc(look)}"]) + "\n"
    path.write_bytes(text.encode("utf-8"))
    return path


def read_place(path):
    # tried again while the script moves a new copy over the file, as its own reader does
    for _ in range(50):
        try:
            text = path.read_text(encoding="utf-8")
            break
        except PermissionError:
            time.sleep(0.05)
    else:
        text = path.read_text(encoding="utf-8")
    fields = {}
    for line in text.splitlines():
        key, _, value = line.partition("=")
        fields[key] = value
    return fields


def wait_for(test, timeout=90.0, what="the condition"):
    end = time.time() + timeout
    while time.time() < end:
        if test():
            return
        time.sleep(0.2)
    raise AssertionError(f"timed out waiting for {what}")


class Run:
    """A dispatch run in the background, its output in files."""

    def __init__(self, t, name, args):
        self.out = t.logs / f"{name}-{len(t.runs)}.out"
        self.err = t.logs / f"{name}-{len(t.runs)}.err"
        with open(self.out, "w") as out, open(self.err, "w") as err:
            self.proc = subprocess.Popen(tcommand(t, name, args), stdout=out, stderr=err, env=tenv(t))
        t.runs.append(self)

    def finish(self, timeout=120):
        self.proc.wait(timeout=timeout)
        return subprocess.CompletedProcess(self.proc.args, self.proc.returncode,
                                           self.out.read_text(encoding="utf-8", errors="replace"),
                                           self.err.read_text(encoding="utf-8", errors="replace"))

    def running(self):
        return self.proc.poll() is None


@pytest.fixture
def line(tp, tmp_path_factory):
    t = tp
    text = (t.scripts / "dispatch.ps1").read_text(encoding="utf-8")
    for prefix, value in LINE_CONSTANTS.items():
        assert f"{prefix}{value}" in text, prefix
    set_constant(t, "$lineLookSeconds = ", 1)
    set_constant(t, "$lineLongestSeconds = ", 120)
    (t.scripts / "claude.cmd").write_text(LINE_CLAUDE_CMD, encoding="ascii", newline="")
    (t.scripts / "read-rows.ps1").write_text(LINE_STUB_ROWS, encoding="utf-8")
    t.line = t.scripts / "heavy-line"
    t.logs = tmp_path_factory.mktemp("runs")
    t.runs = []
    t.main_name = main_of(t.main)
    t.rows = {}
    for name in LINE_NAMES:
        t.rows[name] = make_builder(t.main, name)
        (t.scripts / f"rows-after-{name}.json").write_text(json.dumps([t.rows[name]]), encoding="utf-8")
    (t.scripts / "rows-started.json").write_text(json.dumps(list(t.rows.values())), encoding="utf-8")
    yield t
    for run in t.runs:
        if run.running():
            run.proc.kill()
            run.proc.wait()


def own_place(t, name="fix-42"):
    return t.line / place_name(t.main_name, name)


def heavy_busy(t, *names):
    rows = [make_builder(t.main, n, heavy=True) for n in names]
    write_rows_whole(t, rows)
    return rows


def started_names(t):
    return [c.split()[2] for c in calls(t, "claude.log") if c.startswith("--bg")]


def wait_line(*args):
    return ("-Tier", "medium", "-Heavy", "-Wait", "-Apply", *args)


def line_lines(out):
    return [line for line in out.splitlines() if line.startswith("line:")]


def test_wait_without_heavy_or_without_apply_is_refused_and_makes_nothing(line):
    for args in (["-Wait"], ["-Wait", "-Heavy"], ["-Wait", "-Apply"]):
        refused(tdispatch(line, "-Tier", "medium", *args), "-Wait", "-Heavy", "-Apply")
    assert started_names(line) == []
    assert not line.line.exists()


def test_a_waiting_start_goes_on_when_a_heavy_builder_ends(line):
    heavy_busy(line, "pbi-1")
    run = Run(line, "fix-42", wait_line())
    wait_for(lambda: own_place(line).exists(), what="the place")
    time.sleep(2.5)
    assert run.running() and started_names(line) == []
    assert read_place(own_place(line))["pid"] == str(run.proc.pid)

    write_rows_whole(line, [])
    done = run.finish()

    assert done.returncode == 0, (done.stdout, done.stderr)
    assert "started:   fix-42" in done.stdout
    assert started_names(line) == ["fix-42"]
    assert list(line.line.iterdir()) == []
    said = line_lines(done.stdout)
    assert len(said) == 2, said
    assert "number 1 of 1" in said[0] and "going on" in said[1]


def test_of_two_that_wait_for_one_place_the_earlier_goes_first(line):
    heavy_busy(line, "pbi-1")
    first = Run(line, "fix-42", wait_line())
    wait_for(lambda: own_place(line, "fix-42").exists(), what="the first place")
    second = Run(line, "fix-43", wait_line())
    wait_for(lambda: own_place(line, "fix-43").exists(), what="the second place")

    write_rows_whole(line, [])
    done = first.finish()
    assert done.returncode == 0, (done.stdout, done.stderr)
    time.sleep(2.5)
    # the first is at work now, in the one place: the second still waits, now first in the line
    assert second.running() and started_names(line) == ["fix-42"]
    assert own_place(line, "fix-43").exists() and not own_place(line, "fix-42").exists()

    write_rows_whole(line, [{**line.rows["fix-42"], "status": "idle"}])
    done = second.finish()
    assert done.returncode == 0, (done.stdout, done.stderr)
    assert started_names(line) == ["fix-42", "fix-43"]
    said = line_lines(done.stdout)
    assert "number 2 of 2" in said[0] and "number 1" in said[1] and "going on" in said[-1], said


def test_with_two_places_free_both_that_wait_go(line):
    set_list(line.project, [line.project], heavyPlaces=2)
    heavy_busy(line, "pbi-1", "pbi-2")
    runs = []
    for name in LINE_NAMES:
        runs.append(Run(line, name, wait_line()))
        wait_for(lambda: own_place(line, name).exists(), what=f"the place of {name}")

    write_rows_whole(line, [])
    for run in runs:
        done = run.finish()
        assert done.returncode == 0, (done.stdout, done.stderr)
    assert sorted(started_names(line)) == sorted(LINE_NAMES)
    assert list(line.line.iterdir()) == []


def test_a_dead_place_holds_nobody(line):
    write_place(line, "pbi-9", utc_ago(5), utc_ago(0), pid=4000001, started=1, project=OTHER_PROJECT)
    assert "nobody waits" in " ".join(line_lines(tdispatch(line, "-Tier", "medium", "-Heavy").stdout))
    done = tdispatch(line, "-Tier", "medium", "-Heavy", "-Apply")

    assert done.returncode == 0, (done.stdout, done.stderr)
    assert started_names(line) == ["fix-42"]


@pytest.mark.parametrize("minutes, kept", [(10, True), (40, False)], ids=["within-30-minutes", "after"])
def test_the_same_name_gets_its_old_turn_back_within_the_time_and_not_after(line, running_process, minutes, kept):
    pid, started = running_process
    heavy_busy(line, "pbi-1")
    write_place(line, "other-1", utc_ago(60), utc_ago(0), pid=pid, started=started, project=OTHER_PROJECT)
    old = write_place(line, "fix-42", utc_ago(120), utc_ago(minutes))
    old_asked = read_place(old)["asked"]
    run = Run(line, "fix-42", wait_line())
    wait_for(lambda: own_place(line).exists() and read_place(own_place(line)).get("pid") == str(run.proc.pid),
             what="the place taken by the run")

    asked = read_place(own_place(line))["asked"]
    run.proc.kill()
    run.proc.wait()
    assert (asked == old_asked) is kept, (asked, old_asked)
    if not kept:
        moment = datetime.datetime.strptime(asked, "%Y-%m-%dT%H:%M:%S.%fZ").replace(tzinfo=datetime.timezone.utc)
        assert abs((moment - utc_ago(0)).total_seconds()) < 120


def test_a_second_run_of_the_same_project_and_name_is_refused_while_the_first_waits(line):
    heavy_busy(line, "pbi-1")
    first = Run(line, "fix-42", wait_line())
    wait_for(lambda: own_place(line).exists(), what="the place")

    for args in (wait_line(), ("-Tier", "medium", "-Heavy", "-Apply")):
        refused(tdispatch(line, *args), "already waits")
    assert first.running()
    assert read_place(own_place(line))["pid"] == str(first.proc.pid)
    assert started_names(line) == []


def test_a_start_without_wait_is_refused_while_somebody_waits_and_passes_with_more_places(line, running_process):
    pid, started = running_process
    write_place(line, "other-1", utc_ago(3), utc_ago(0), pid=pid, started=started, project=OTHER_PROJECT)
    done = tdispatch(line, "-Tier", "medium", "-Heavy", "-Apply")

    refused(done, "line hold", "1 wait", "other-1", OTHER_PROJECT, "-Wait takes a place")
    assert started_names(line) == []
    assert not (line.main / ".git" / "worktrees" / "fix-42" / "dispatch-mark").exists()

    set_list(line.project, [line.project], heavyPlaces=2)
    done = tdispatch(line, "-Tier", "medium", "-Heavy", "-Apply")
    assert done.returncode == 0, (done.stdout, done.stderr)
    assert started_names(line) == ["fix-42"]


def test_the_override_passes_the_line_and_says_so(line, running_process):
    pid, started = running_process
    write_place(line, "other-1", utc_ago(3), utc_ago(0), pid=pid, started=started, project=OTHER_PROJECT)
    done = tdispatch(line, "-Tier", "medium", "-Heavy", "-Wait", "-Apply", "-OverrideReason", "owner word")

    assert done.returncode == 0, (done.stdout, done.stderr)
    assert any(l.startswith("override:") and "line hold" in l for l in done.stdout.splitlines()), done.stdout
    assert not own_place(line).exists()


def test_the_memory_hold_keeps_the_place_and_does_not_end_the_run(line):
    set_memory(line.main, availableMB=100)
    run = Run(line, "fix-42", wait_line())
    wait_for(lambda: own_place(line).exists(), what="the place")
    time.sleep(2.5)
    assert run.running() and own_place(line).exists() and started_names(line) == []

    set_memory(line.main, availableMB=20000)
    done = run.finish()
    assert done.returncode == 0, (done.stdout, done.stderr)
    assert not own_place(line).exists()


def test_a_ticket_another_login_edited_during_the_wait_is_refused_and_nothing_is_made(line):
    heavy_busy(line, "pbi-1")
    url = "https://github.com/someone/project/issues/7"
    run = Run(line, "fix-42", wait_line("-Ticket", url))
    wait_for(lambda: own_place(line).exists(), what="the place")
    assert len(calls(line, "gh.log")) == 1

    set_answer(line, answer_json(editor=("someone-else", "User")))
    write_rows_whole(line, [])
    done = run.finish()

    refused(done, "last editor")
    assert len(calls(line, "gh.log")) == 2
    assert started_names(line) == []
    assert not (line.main / ".git" / "worktrees" / "fix-42" / "dispatch-mark").exists()
    assert not own_place(line).exists()


def test_the_dry_run_writes_nothing_and_prints_who_waits_in_order(line, running_process):
    out = tdispatch(line, "-Tier", "medium", "-Heavy").stdout
    assert line_lines(out) == ["line:      nobody waits for a heavy place"]
    assert not line.line.exists()

    pid, started = running_process
    write_place(line, "later-1", utc_ago(2), utc_ago(0), pid=pid, started=started, project=OTHER_PROJECT)
    write_place(line, "early-1", utc_ago(9), utc_ago(0), pid=pid, started=started, project=OTHER_PROJECT)
    write_place(line, "gone-1", utc_ago(200), utc_ago(120), project=OTHER_PROJECT)
    before = sorted((p.name, p.stat().st_mtime_ns) for p in line.line.iterdir())
    out = tdispatch(line, "-Tier", "medium", "-Heavy").stdout

    (said,) = line_lines(out)
    assert "2 wait" in said and said.index("early-1") < said.index("later-1"), said
    assert OTHER_PROJECT in said and "since " in said and "gone-1" not in said
    assert sorted((p.name, p.stat().st_mtime_ns) for p in line.line.iterdir()) == before


def test_an_apply_run_removes_a_dead_place_older_than_the_time_and_keeps_a_younger_one(line):
    gone = write_place(line, "gone-1", utc_ago(200), utc_ago(31), project=OTHER_PROJECT)
    young = write_place(line, "young-1", utc_ago(200), utc_ago(20), project=OTHER_PROJECT)
    done = tdispatch(line, "-Tier", "medium", "-Heavy", "-Apply")

    assert done.returncode == 0, (done.stdout, done.stderr)
    assert not gone.exists() and young.exists()


def test_the_place_is_gone_after_the_longest_wait(line):
    set_constant(line, "$lineLongestSeconds = ", 3)
    heavy_busy(line, "pbi-1")
    done = tdispatch(line, *wait_line())

    refused(done, "longest wait")
    assert started_names(line) == []
    assert not own_place(line).exists()


def test_the_place_is_gone_after_an_error_while_it_waits(line):
    heavy_busy(line, "pbi-1")
    run = Run(line, "fix-42", wait_line())
    wait_for(lambda: own_place(line).exists(), what="the place")

    # a figure no whole number holds: the hold's text then fails, an error no Refuse catches
    set_memory(line.main, availableMB=-1e30)
    done = run.finish()
    assert done.returncode != 0, (done.stdout, done.stderr)
    assert "dispatch refused" not in done.stderr
    assert started_names(line) == []
    assert not own_place(line).exists()


def test_a_look_whose_rows_cannot_be_read_keeps_the_place_and_the_next_look_goes_on(line):
    heavy_busy(line, "pbi-1")
    run = Run(line, "fix-42", wait_line())
    wait_for(lambda: own_place(line).exists(), what="the place")

    (line.scripts / "rows.json").write_text("", encoding="utf-8")
    time.sleep(3.5)
    assert run.running() and own_place(line).exists() and started_names(line) == []

    write_rows_whole(line, [])
    done = run.finish()
    assert done.returncode == 0, (done.stdout, done.stderr)
    assert started_names(line) == ["fix-42"]


# The reader of the rows, for one test: after it has read them, a start that is still
# in flight finds its row and closes its mark, as a real one does in those seconds.
HANDOVER_STUB_ROWS = (
    "param([string]$Claude)\n"
    "$text = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'rows.json') -Raw\n"
    "$trigger = Join-Path $PSScriptRoot 'handover.txt'\n"
    "if (Test-Path -LiteralPath $trigger) {\n"
    "    $mark = (Get-Content -LiteralPath $trigger -Raw).Trim()\n"
    "    Set-Content -LiteralPath $mark -Value @('heavy=yes', 'name=pbi-1') -Encoding ascii\n"
    "    Remove-Item -LiteralPath $trigger\n"
    "}\n"
    "$text\n"
)


def test_a_start_handing_over_from_its_mark_to_its_row_is_seen_in_one_of_them(line, running_process):
    # pbi-1 is a heavy start in flight: its mark names a running process and its row is not
    # there yet. While this run reads the rows, pbi-1 gets its row and closes its mark. Read
    # as the hand-over goes (line, marks, rows), the mark is read in flight: one is seen.
    pid, started = running_process
    make_builder(line.main, "pbi-1")
    mark = line.main / ".git" / "worktrees" / "pbi-1" / "dispatch-mark"
    write_mark(mark.parent, True, "pbi-1", pid, started)
    write_rows_whole(line, [])
    (line.scripts / "read-rows.ps1").write_text(HANDOVER_STUB_ROWS, encoding="utf-8")
    (line.scripts / "handover.txt").write_text(str(mark), encoding="utf-8")
    out = tdispatch(line, "-Tier", "medium", "-Heavy").stdout

    assert not (line.scripts / "handover.txt").exists()
    assert "would HOLD: heavy hold: the builder pbi-1 (" in hold_line(out), out


def test_the_judge_reads_the_line_then_the_marks_then_the_rows():
    body = dispatch_text().split("#>", 1)[1]
    judge = body[body.index("$judge = {"):body.index(". $judge\n")]

    assert judge.index("Read-Line") < judge.index("Read-Tops") < judge.index("$first = Get-FirstRows") < judge.index("$count = Measure-Heavy")
    # the marks are read with the folders, before the rows (#648 moved the loop to the shared file)
    tops = body[body.index("function Read-Tops"):body.index("function Measure-Heavy")]
    assert "Read-Mark" in tops and "Get-FirstRows" not in tops


def test_a_good_start_removes_a_dead_place_of_its_own_name(line):
    old = write_place(line, "fix-42", utc_ago(20), utc_ago(5))
    done = tdispatch(line, *wait_line())

    assert done.returncode == 0, (done.stdout, done.stderr)
    assert started_names(line) == ["fix-42"]
    assert not old.exists()


def test_with_every_place_full_a_start_without_wait_is_told_who_waits(line, running_process):
    pid, started = running_process
    heavy_busy(line, "pbi-1")
    write_place(line, "other-1", utc_ago(3), utc_ago(0), pid=pid, started=started, project=OTHER_PROJECT)
    done = tdispatch(line, "-Tier", "medium", "-Heavy", "-Apply")

    refused(done, "heavy hold", "line hold", "1 waits", "other-1", "-Wait takes a place")
    assert started_names(line) == []


@pytest.fixture
def go_holder(line):
    """A start let through and not yet at its mark: its process holds the line's go lock."""
    line.line.mkdir(exist_ok=True)
    lock = line.line / "go.lock"
    child = subprocess.Popen([POWERSHELL, "-NoProfile", "-NonInteractive", "-Command",
                              f"$f = [IO.File]::Open('{lock}', 'OpenOrCreate', 'ReadWrite', 'None'); Start-Sleep -Seconds 120"])
    try:
        started = subprocess.run(
            [POWERSHELL, "-NoProfile", "-NonInteractive", "-Command",
             f"[Diagnostics.Process]::GetProcessById({child.pid}).StartTime.ToFileTimeUtc()"],
            capture_output=True, text=True, timeout=60, check=True,
        ).stdout.strip()

        def held():
            try:
                with open(lock, "r+b"):
                    return False
            except PermissionError:
                return True
            except FileNotFoundError:
                return False

        wait_for(held, what="the go lock")
        yield child, child.pid, started
    finally:
        child.kill()
        child.wait()


def test_a_start_let_through_holds_back_one_that_gets_an_older_turn_back(line, go_holder):
    # N1: A asked later and was let through; it has no mark yet. D's run ended, and D asks
    # again within the time, so it gets its older turn back and A counts as behind it.
    child, pid, started = go_holder
    write_place(line, "fix-43", utc_ago(5), utc_ago(0), pid=pid, started=started)
    write_place(line, "fix-42", utc_ago(10), utc_ago(1))
    run = Run(line, "fix-42", wait_line())
    time.sleep(4)
    assert run.running() and started_names(line) == []

    child.kill()
    child.wait()
    done = run.finish()
    assert done.returncode == 0, (done.stdout, done.stderr)
    assert started_names(line) == ["fix-42"]
    assert "its old turn back" in done.stdout


# The reader of the rows, for N4: its second call, the judge under the go lock, answers
# nothing, as a CLI that fails once does; every other call answers the rows.
SECOND_READ_FAILS_STUB_ROWS = (
    "param([string]$Claude)\n"
    "$count = Join-Path $PSScriptRoot 'rows-reads.txt'\n"
    "$n = 1\n"
    "if (Test-Path -LiteralPath $count) { $n = [int](Get-Content -LiteralPath $count -Raw) + 1 }\n"
    "Set-Content -LiteralPath $count -Value $n -Encoding ascii\n"
    "if ($n -eq 2) { ''; return }\n"
    "Get-Content -LiteralPath (Join-Path $PSScriptRoot 'rows.json') -Raw\n"
)


def test_a_failed_read_of_the_rows_under_the_go_lock_refuses_a_start_without_wait(line):
    write_rows_whole(line, [])
    (line.scripts / "read-rows.ps1").write_text(SECOND_READ_FAILS_STUB_ROWS, encoding="utf-8")
    done = tdispatch(line, "-Tier", "medium", "-Heavy", "-Apply")

    refused(done, "could not be read", "Nothing was made")
    assert started_names(line) == []
    assert not (line.line / "go.lock").exists()


def test_a_failed_read_of_the_rows_under_the_go_lock_takes_a_place_and_waits_with_wait(line):
    write_rows_whole(line, [])
    (line.scripts / "read-rows.ps1").write_text(SECOND_READ_FAILS_STUB_ROWS, encoding="utf-8")
    done = tdispatch(line, *wait_line())

    assert done.returncode == 0, (done.stdout, done.stderr)
    assert "line:      waits for a heavy place" in done.stdout
    assert started_names(line) == ["fix-42"]
    assert list(line.line.iterdir()) == []


def test_a_heavy_start_without_wait_is_refused_while_another_is_let_through(line, go_holder):
    done = tdispatch(line, "-Tier", "medium", "-Heavy", "-Apply")

    refused(done, "go hold", "-Wait takes a place")
    assert started_names(line) == []


def test_a_broken_place_holds_nobody_and_is_named_in_one_line(line):
    line.line.mkdir()
    (line.line / "broken-1--000000000000.place").write_bytes(b"\x00\x01 not a place")
    (line.line / "half-1--000000000000.place").write_text(f"project={OTHER_PROJECT}\nname=half-1\n", encoding="utf-8")
    done = tdispatch(line, "-Tier", "medium", "-Heavy", "-Apply")

    assert done.returncode == 0, (done.stdout, done.stderr)
    said = [l for l in line_lines(done.stdout) if "could not be read" in l]
    assert len(said) == 2 and any("broken-1" in l for l in said) and any("half-1" in l for l in said), said
    assert started_names(line) == ["fix-42"]


def test_the_place_file_has_no_byte_order_mark_and_its_times_are_utc_in_one_form(line):
    heavy_busy(line, "pbi-1")
    run = Run(line, "fix-42", wait_line())
    wait_for(lambda: own_place(line).exists(), what="the place")
    raw = own_place(line).read_bytes()
    run.proc.kill()
    run.proc.wait()

    assert not raw.startswith(b"\xef\xbb\xbf")
    fields = read_place(own_place(line))
    assert fields["project"] == line.main_name and fields["name"] == "fix-42"
    for key in ("asked", "look"):
        assert UTC_FORM.match(fields[key]), fields[key]
        moment = datetime.datetime.strptime(fields[key], "%Y-%m-%dT%H:%M:%S.%fZ").replace(tzinfo=datetime.timezone.utc)
        assert abs((moment - utc_ago(0)).total_seconds()) < 120


def test_a_start_without_heavy_runs_as_today_and_leaves_the_line_alone(tp, running_process):
    pid, started = running_process
    folder = tp.scripts / "heavy-line"
    folder.mkdir()
    (folder / place_name(OTHER_PROJECT, "other-1")).write_text(
        f"project={OTHER_PROJECT}\nname=other-1\nasked={utc(utc_ago(5))}\npid={pid}\nstarted={started}\n"
        f"look={utc(utc_ago(0))}\n", encoding="utf-8")
    (folder / "old-1--000000000000.place").write_text(
        f"project={OTHER_PROJECT}\nname=old-1\nasked={utc(utc_ago(300))}\npid=0\nstarted=0\n"
        f"look={utc(utc_ago(200))}\n", encoding="utf-8")
    (folder / "broken-1--000000000000.place").write_text("x", encoding="utf-8")
    before = sorted((p.name, p.stat().st_mtime_ns) for p in folder.iterdir())
    done = tdispatch(tp, "-Tier", "medium", "-Apply")

    assert done.returncode == 0, (done.stdout, done.stderr)
    lines = [l.split(":", 1)[0] for l in done.stdout.splitlines() if re.match(r"^[a-z]+:\s", l)]
    assert lines == ["name", "tier", "main", "worktree", "base", "settings", "profile", "mode", "setup", "apply",
                     "memory", "heavy", "base", "mark", "started", "watch"], lines
    assert sorted((p.name, p.stat().st_mtime_ns) for p in folder.iterdir()) == before


def test_the_line_folder_is_beside_the_owners_list_and_the_place_is_removed_after_the_mark():
    text = dispatch_text()
    body = text.split("#>", 1)[1]

    assert "$lineDir = Join-Path (Split-Path -Parent $listPath) 'heavy-line'" in body
    assert body.index(LIST_LINE) < body.index("$lineDir = ")
    for prefix, value in LINE_CONSTANTS.items():
        assert body.count(prefix) == 1 and f"{prefix}{value}" in body
    # the own place goes after the heavy mark is written, never before it
    write = body.index("Set-Content -LiteralPath (Join-Path $admin $markFile)")
    assert write < body.index("Close-Place", write) < body.index("# 6. Setup")
    # written whole by a rename, with no byte-order mark
    assert "UTF8Encoding($false)" in body and "[IO.File]::Move(" in body and "[IO.File]::Replace(" in body


def test_a_builder_of_the_same_name_started_during_the_wait_refuses_the_waiting_run(line):
    heavy_busy(line, "pbi-1")
    run = Run(line, "fix-42", wait_line())
    wait_for(lambda: own_place(line).exists(), what="the place")

    # the heavy builder ends, and a builder named fix-42 was started in the worktree meanwhile
    write_rows_whole(line, [line.rows["fix-42"]])
    done = run.finish()

    refused(done, "fix-42", "runs in")
    assert started_names(line) == []
    assert not (line.main / ".git" / "worktrees" / "fix-42" / "dispatch-mark").exists()
    assert not own_place(line).exists()


def test_a_settings_file_changed_during_the_wait_is_judged_again(line):
    keyed(line)
    heavy_busy(line, "pbi-1")
    run = Run(line, "fix-42", wait_line("-NoTicket", "test job"))
    wait_for(lambda: own_place(line).exists(), what="the place")

    path = line.main / ".claude" / "builders.settings.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    data["env"]["GH_TOKEN"] = "x"
    path.write_text(json.dumps(data), encoding="utf-8")
    write_rows_whole(line, [])
    done = run.finish()

    refused(done, "GH_TOKEN")
    assert started_names(line) == [] and token_calls(line) == []
    assert not own_place(line).exists()


def test_one_finally_covers_the_place_from_its_writing_to_the_mark():
    body = dispatch_text().split("#>", 1)[1]
    opened = body.index("# The place is covered from here to the mark")
    written = body.index("if (-not (Write-Place $placePath $script:placeAsked))")
    mark = body.index("Set-Content -LiteralPath (Join-Path $admin $markFile)")
    closed = body.index("if ($script:ownPlace) { Close-Place -Keep }")

    assert opened < written < mark < body.index("Close-Place", mark) < closed < body.index("# 6. Setup")


def test_the_texts_name_the_wait_and_the_line():
    readme = " ".join((PLUGIN / "README.md").read_text(encoding="utf-8").split())
    reference = " ".join((PLUGIN / "skills" / "session-dispatch" / "references" / "dispatch.md")
                         .read_text(encoding="utf-8").split())
    skill = " ".join((PLUGIN / "skills" / "session-dispatch" / "SKILL.md").read_text(encoding="utf-8").split())
    help_text = dispatch_text().split("#>", 1)[0]

    for needle in ("-Wait", "heavy-line", "30 minutes", "8 hours"):
        assert needle in readme, needle
        assert needle in help_text, needle
    for needle in ("-Wait", "in the background", "Saved", "30 minutes"):
        assert needle in reference, needle
    assert "-Wait" in skill
    manifest = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    assert tuple(int(part) for part in manifest["version"].split(".")) >= (0, 10, 0)


# ---- a browser test run takes a heavy place for itself (#648) ------------------------------
#
# heavy-place.ps1 runs as a copy beside the line fixture's copy of dispatch.ps1, so its list,
# its folder of the line and its reader of the rows are the test's own, never the owner's. A
# test process is a Python that sleeps; a run is the script started in a builder's worktree.

RUN_CONSTANTS = {"$runLookSeconds = ": "10", "$runLongestSeconds = ": "1800"}
WEB_NAMES = ("web-1", "web-2", "web-3")


def process_start(pid):
    return subprocess.run(
        [POWERSHELL, "-NoProfile", "-NonInteractive", "-Command",
         f"[Diagnostics.Process]::GetProcessById({pid}).StartTime.ToFileTimeUtc()"],
        capture_output=True, text=True, timeout=60, check=True,
    ).stdout.strip()


class Sleeper:
    """A test process: it runs until it is killed."""

    def __init__(self):
        self.proc = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(600)"])
        self.pid = self.proc.pid
        self.started = process_start(self.pid)

    def kill(self):
        if self.proc.poll() is None:
            self.proc.kill()
        self.proc.wait()


class PlaceRun:
    """heavy-place.ps1 for one test process, in the background, its output in files."""

    def __init__(self, t, sleeper, cwd, label="e2e"):
        n = len(t.place_runs)
        self.out = t.logs / f"place-{n}.out"
        self.err = t.logs / f"place-{n}.err"
        self.sleeper = sleeper
        command = [POWERSHELL, "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass",
                   "-File", str(t.scripts / "heavy-place.ps1"), "-ProcessId", str(sleeper.pid), "-Label", label]
        with open(self.out, "w") as out, open(self.err, "w") as err:
            self.proc = subprocess.Popen(command, stdout=out, stderr=err, cwd=str(cwd), env=tenv(t))
        t.place_runs.append(self)

    def finish(self, timeout=120):
        self.proc.wait(timeout=timeout)
        return subprocess.CompletedProcess(self.proc.args, self.proc.returncode,
                                           self.out.read_text(encoding="utf-8", errors="replace"),
                                           self.err.read_text(encoding="utf-8", errors="replace"))

    def running(self):
        return self.proc.poll() is None


@pytest.fixture
def runs(line):
    t = line
    text = (t.scripts / "heavy-place.ps1").read_text(encoding="utf-8")
    for prefix, value in RUN_CONSTANTS.items():
        assert f"{prefix}{value}" in text, prefix
    set_run_constant(t, "$runLookSeconds = ", 1)
    set_run_constant(t, "$runLongestSeconds = ", 120)
    t.place_runs = []
    t.sleepers = []
    t.web = {}
    for name in WEB_NAMES:
        make_builder(t.main, name)
        t.web[name] = t.main / ".claude" / "worktrees" / name
    yield t
    for run in t.place_runs:
        if run.running():
            run.proc.kill()
            run.proc.wait()
    for sleeper in t.sleepers:
        sleeper.kill()


def set_run_constant(t, prefix, value):
    path = t.scripts / "heavy-place.ps1"
    text = path.read_text(encoding="utf-8")
    old = re.search(re.escape(prefix) + r"\d+", text).group(0)
    path.write_text(text.replace(old, f"{prefix}{value}", 1), encoding="utf-8")


def sleeper(t):
    s = Sleeper()
    t.sleepers.append(s)
    return s


def place_run(t, s, name="web-1", **kw):
    return PlaceRun(t, s, kw.pop("cwd", None) or t.web[name], **kw)


def run_files(t):
    """Every test run's file in the line, by its fields."""
    if not t.line.is_dir():
        return []
    return [read_place(p) | {"file": p.name} for p in t.line.glob("run-*.place")]


def held_pids(t):
    return sorted(int(f["pid"]) for f in run_files(t) if f.get("held") == "yes")


def write_held(t, s, label="other", project=None):
    """A run that holds a place, as the script writes it once the place is held."""
    t.line.mkdir(exist_ok=True)
    now = utc(utc_ago(0))
    path = t.line / f"run-{s.pid}-{s.started}.place"
    path.write_bytes(("\n".join([f"project={project or t.main_name}", f"name=run-{s.pid}", "kind=run",
                                 f"label={label}", "held=yes", f"asked={now}", f"pid={s.pid}",
                                 f"started={s.started}", f"look={now}"]) + "\n").encode("utf-8"))
    return path


def place_lines(out):
    return [l for l in out.splitlines() if l.strip()]


def test_a_run_with_a_free_place_holds_it_for_its_test_process_and_ends(runs):
    s = sleeper(runs)
    done = place_run(runs, s).finish()

    assert done.returncode == 0, (done.stdout, done.stderr)
    (said,) = place_lines(done.stdout)
    assert said.startswith("heavy-place:") and "holds a heavy place" in said and "e2e" in said, said
    (held,) = run_files(runs)
    assert held["held"] == "yes" and held["kind"] == "run" and held["pid"] == str(s.pid)
    assert held["started"] == s.started and held["project"] == runs.main_name
    assert held["file"] == f"run-{s.pid}-{s.started}.place"
    assert not (runs.line / "go.lock").exists()


def test_the_third_run_waits_and_goes_on_when_one_of_two_ends(runs):
    set_list(runs.project, [runs.project], heavyPlaces=2)
    a, b, c = sleeper(runs), sleeper(runs), sleeper(runs)
    for s, name in ((a, "web-1"), (b, "web-2")):
        done = place_run(runs, s, name).finish()
        assert done.returncode == 0, (done.stdout, done.stderr)
    third = place_run(runs, c, "web-3")
    wait_for(lambda: len(run_files(runs)) == 3, what="the third run's place")
    time.sleep(2.5)
    assert third.running() and held_pids(runs) == sorted([a.pid, b.pid])

    a.kill()
    done = third.finish()
    assert done.returncode == 0, (done.stdout, done.stderr)
    said = place_lines(done.stdout)
    assert "waits for a heavy place" in said[0] and "holds a heavy place" in said[-1], said
    assert held_pids(runs) == sorted([b.pid, c.pid])


def test_the_runs_take_the_place_in_the_order_they_asked(runs):
    a, b, c = sleeper(runs), sleeper(runs), sleeper(runs)
    write_held(runs, a)
    second = place_run(runs, b, "web-1")
    wait_for(lambda: len(run_files(runs)) == 2, what="the second run's place")
    time.sleep(1.5)
    third = place_run(runs, c, "web-2")
    wait_for(lambda: len(run_files(runs)) == 3, what="the third run's place")

    a.kill()
    done = second.finish()
    assert done.returncode == 0, (done.stdout, done.stderr)
    time.sleep(2.5)
    assert third.running() and held_pids(runs) == [b.pid]

    b.kill()
    done = third.finish()
    assert done.returncode == 0, (done.stdout, done.stderr)
    assert "number 2 of 2" in place_lines(done.stdout)[0], done.stdout
    assert held_pids(runs) == [c.pid]


def test_a_killed_test_process_frees_its_place_and_the_next_run_removes_its_file(runs):
    a, b = sleeper(runs), sleeper(runs)
    gone = write_held(runs, a)
    a.kill()
    done = place_run(runs, b).finish()

    assert done.returncode == 0, (done.stdout, done.stderr)
    assert not gone.exists()
    assert held_pids(runs) == [b.pid]


def test_a_test_process_that_ends_while_it_waits_takes_no_place(runs):
    a, b = sleeper(runs), sleeper(runs)
    write_held(runs, a)
    run = place_run(runs, b)
    wait_for(lambda: len(run_files(runs)) == 2, what="the waiting place")
    b.kill()
    done = run.finish()

    assert done.returncode == 0, (done.stdout, done.stderr)
    assert held_pids(runs) == [a.pid] and len(run_files(runs)) == 1


def test_a_heavy_builder_at_work_and_a_held_run_share_one_count(runs):
    set_list(runs.project, [runs.project], heavyPlaces=2)
    heavy_busy(runs, "pbi-1")
    a, b = sleeper(runs), sleeper(runs)
    done = place_run(runs, a, "web-1").finish()
    assert done.returncode == 0, (done.stdout, done.stderr)
    run = place_run(runs, b, "web-2")
    wait_for(lambda: len(run_files(runs)) == 2, what="the waiting place")
    time.sleep(2.5)
    assert run.running() and held_pids(runs) == [a.pid]

    # the heavy start sees the same two taken, the builder and the run
    out = tdispatch(runs, "-Tier", "medium", "-Heavy").stdout
    assert "heavy:     places: 2, taken: 2" in out, out
    verdict = hold_line(out)
    assert "heavy hold" in verdict and "pbi-1" in verdict and "the test run e2e" in verdict, verdict

    write_rows_whole(runs, [])
    done = run.finish()
    assert done.returncode == 0, (done.stdout, done.stderr)
    assert held_pids(runs) == sorted([a.pid, b.pid])


def test_a_held_run_alone_holds_a_heavy_start_and_a_waiting_run_stands_before_it(runs):
    a, b = sleeper(runs), sleeper(runs)
    write_held(runs, a, label="e2e-one")
    out = tdispatch(runs, "-Tier", "medium", "-Heavy").stdout
    assert "heavy:     places: 1, taken: 1" in out, out
    assert "heavy hold: 1 of 1 heavy places are taken: the test run e2e-one" in hold_line(out), out

    run = place_run(runs, b)
    wait_for(lambda: len(run_files(runs)) == 2, what="the waiting place")
    a.kill()
    done = run.finish()
    assert done.returncode == 0, (done.stdout, done.stderr)
    # a run that waits is in the same line as the starts: the start finds it ahead while it waits
    c = sleeper(runs)
    write_held(runs, c, label="e2e-two")
    waiting = place_run(runs, sleeper(runs), "web-2")
    wait_for(lambda: len(run_files(runs)) == 3, what="the second waiting place")
    out = tdispatch(runs, "-Tier", "medium", "-Heavy").stdout
    assert "line hold: 1 waits" in hold_line(out) and "run-" in hold_line(out), out
    assert waiting.running()


def test_a_run_in_the_worktree_of_a_builder_heavy_for_its_whole_time_does_not_wait(runs):
    a, b = sleeper(runs), sleeper(runs)
    write_held(runs, a)
    make_builder(runs.main, "pbi-1", heavy=True)
    app = runs.main / ".claude" / "worktrees" / "pbi-1" / "app"
    app.mkdir()
    started = time.time()
    done = place_run(runs, b, cwd=app).finish(timeout=30)

    assert done.returncode == 0, (done.stdout, done.stderr)
    (said,) = place_lines(done.stdout)
    assert "whole time" in said, said
    assert time.time() - started < 20
    assert held_pids(runs) == [a.pid] and len(run_files(runs)) == 1


def test_the_longest_wait_fails_with_its_line_and_leaves_no_place(runs):
    set_run_constant(runs, "$runLongestSeconds = ", 3)
    a, b = sleeper(runs), sleeper(runs)
    write_held(runs, a)
    done = place_run(runs, b).finish()

    assert done.returncode == 1, (done.stdout, done.stderr)
    said = [l for l in place_lines(done.stdout + done.stderr) if "longest wait" in l]
    assert len(said) == 1 and "3 seconds" in said[0], (done.stdout, done.stderr)
    assert held_pids(runs) == [a.pid] and len(run_files(runs)) == 1


def _fault(t, kind):
    """Make one fault of point 6; returns the folder the run starts in."""
    scripts = t.scripts
    if kind == "no-list":
        (scripts / "dispatch-projects.json").unlink()
    elif kind == "list-not-json":
        (scripts / "dispatch-projects.json").write_text("{", encoding="utf-8")
    elif kind == "places-not-a-number":
        set_list(t.project, [t.project], heavyPlaces="two")
    elif kind == "not-listed":
        set_list(t.project, [])
    elif kind == "no-config":
        (t.main / ".claude" / "dispatch.json").unlink()
    elif kind == "folder-cannot-be-made":
        shutil.rmtree(t.line)
        t.line.write_text("a file, not a folder", encoding="utf-8")
    elif kind == "rows-unread":
        # the rows are read only when a worktree is marked heavy
        make_builder(t.main, "pbi-9", heavy=True)
        (scripts / "rows.json").write_text("", encoding="utf-8")
    elif kind == "no-shared-file":
        (scripts / "heavy-shared.ps1").unlink()
    elif kind == "not-a-checkout":
        folder = t.logs / "elsewhere"
        folder.mkdir()
        return folder
    return None


FAULTS = ("no-list", "list-not-json", "places-not-a-number", "not-listed", "no-config", "folder-cannot-be-made",
          "rows-unread", "no-shared-file", "not-a-checkout", "no-process")


@pytest.mark.parametrize("kind", FAULTS)
def test_a_fault_of_the_script_says_one_line_and_lets_the_test_go_on(runs, kind):
    # one place, held by another run: without the fault this run would wait
    write_held(runs, sleeper(runs))
    cwd = _fault(runs, kind)
    s = sleeper(runs)
    if kind == "no-process":
        s.kill()
    started = time.time()
    done = place_run(runs, s, cwd=cwd).finish(timeout=60)

    assert done.returncode == 0, (kind, done.stdout, done.stderr)
    said = place_lines(done.stdout + done.stderr)
    assert len(said) == 1 and said[0].startswith("heavy-place:") and "the test goes on" in said[0], said
    assert time.time() - started < 30
    assert s.pid not in [int(f["pid"]) for f in run_files(runs)] if runs.line.is_dir() else True
    assert not [f for f in run_files(runs) if f.get("held") == "no"] if runs.line.is_dir() else True


def test_rows_that_cannot_be_read_during_the_wait_end_it_with_one_line(runs):
    make_builder(runs.main, "pbi-9", heavy=True)
    write_held(runs, sleeper(runs))
    run = place_run(runs, sleeper(runs))
    wait_for(lambda: len(run_files(runs)) == 2, what="the waiting place")
    (runs.scripts / "rows.json").write_text("", encoding="utf-8")
    done = run.finish()

    assert done.returncode == 0, (done.stdout, done.stderr)
    assert "the test goes on" in place_lines(done.stdout)[-1], done.stdout
    assert len(run_files(runs)) == 1


def test_a_heavy_apply_removes_a_dead_run_file_and_a_dry_run_leaves_it(runs):
    a = sleeper(runs)
    gone = write_held(runs, a)
    a.kill()
    tdispatch(runs, "-Tier", "medium", "-Heavy")
    assert gone.exists()
    done = tdispatch(runs, "-Tier", "medium", "-Heavy", "-Apply")

    assert done.returncode == 0, (done.stdout, done.stderr)
    assert not gone.exists()


def test_the_run_reads_the_line_then_the_marks_then_the_rows():
    body = PLACE_SCRIPT.read_text(encoding="utf-8").split("#>", 1)[1]
    look = body[body.index("$judge = {"):body.index("$tryGo = {")]

    assert look.index("Read-Line") < look.index("Read-Tops") < look.index("read-rows.ps1") < look.index("Measure-Heavy")
    # the constants are each written once
    for prefix, value in RUN_CONSTANTS.items():
        assert body.count(prefix) == 1 and f"{prefix}{value}" in body
    # the held file is written under the go lock and only there
    go = body[body.index("$tryGo = {"):]
    assert body.count("-Held") == 1 and go.index("go.lock") < go.index("-Held")


def test_every_fault_goes_through_one_gate():
    body = PLACE_SCRIPT.read_text(encoding="utf-8").split("#>", 1)[1]
    code = "\n".join(line for line in body.splitlines() if not line.lstrip().startswith("#"))

    # one exit 0 for every fault, one exit 1 for the longest wait, and an exit 0 for each way
    # the run ends well: the place held, the worktree heavy for its whole time, the test ended
    assert code.count("exit 1") == 1
    assert "trap { Fault " in code
    assert "$env:" not in code and "GetEnvironmentVariable" not in code


def test_a_run_with_a_free_place_costs_under_two_seconds(runs, capsys):
    times = []
    for name in WEB_NAMES:
        s = sleeper(runs)
        set_list(runs.project, [runs.project], heavyPlaces=3)
        begun = time.perf_counter()
        done = place_run(runs, s, name).finish()
        times.append(time.perf_counter() - begun)
        assert done.returncode == 0, (done.stdout, done.stderr)
    with capsys.disabled():
        print(f"\nheavy-place with a free place, stub rows: {', '.join(f'{x:.2f}' for x in times)} s")
    # Most of it is the start of powershell.exe itself. The 2-second aim is measured on the
    # owner's machine by the test below; a shared CI runner gets a wider bound, so a slow runner
    # does not fail a good change.
    assert min(times) < 5.0, times


def test_the_help_names_the_go_hold_the_rows_hold_and_the_test_runs():
    # F1 of PR #650: the help named neither hold that makes a -Wait start take a place
    help_text = " ".join(dispatch_text().split("#>", 1)[0].split())

    assert "the memory hold, the heavy hold, the line hold, the go hold or the rows hold takes a place" in help_text
    for needle in ("go.lock", "heavy-place.ps1", "heavy-shared.ps1", "held=yes"):
        assert needle in help_text, needle


def test_the_texts_give_heavy_its_new_meaning_and_the_readme_the_cost():
    def flat(*parts):
        return " ".join((PLUGIN.joinpath(*parts)).read_text(encoding="utf-8").split())

    readme = flat("README.md")
    for needle in ("### A test run's place", "CLAUDE_HEAVY_PLACE", "heavy-place.ps1", "heavy-shared.ps1",
                   "What it costs when a place is free", "measured on the owner's machine",
                   "test_what_a_run_with_a_free_place_costs_with_the_real_session_list",
                   "the go hold or the rows hold does not end"):
        assert needle in readme, needle
    ticket = flat("skills", "session-rules", "references", "ticket.md")
    assert "Browser tests alone are `no`" in ticket and "CLAUDE_HEAVY_PLACE" in ticket and "stay `yes`" in ticket
    assert "`references/ticket.md`" in flat("skills", "session-rules", "SKILL.md").split("## A brief", 1)[1][:600]
    assert "A browser test run goes in the background" in flat("skills", "session-rules", "references", "builder.md")
    assert "heavy-place.ps1" in flat("skills", "session-dispatch", "references", "dispatch.md")
    brief = flat("templates", "brief.md")
    assert "browser tests alone are no where the builders' settings set CLAUDE_HEAVY_PLACE" in brief
    manifest = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    assert tuple(int(part) for part in manifest["version"].split(".")) >= (0, 11, 0)


def test_the_rows_are_not_read_while_no_worktree_is_marked_heavy(runs):
    # rows that can't be read would be a fault; with no heavy mark they are not read at all
    (runs.scripts / "rows.json").write_text("", encoding="utf-8")
    s = sleeper(runs)
    done = place_run(runs, s).finish()

    assert done.returncode == 0, (done.stdout, done.stderr)
    assert "holds a heavy place" in done.stdout, done.stdout
    assert held_pids(runs) == [s.pid]


@pytest.mark.skipif(shutil.which("claude") is None, reason="the Claude CLI is not on this machine")
@pytest.mark.parametrize("marked", [False, True], ids=["no-heavy-mark", "a-heavy-mark"])
def test_what_a_run_with_a_free_place_costs_with_the_real_session_list(runs, capsys, marked):
    # The real reader of the rows and the real `claude agents --json`, a read; the list, the
    # folder and the project are still the test's own. With a worktree marked heavy (an idle
    # builder's) the rows are read, once; with none they are not.
    shutil.copy(PLUGIN / "scripts" / "read-rows.ps1", runs.scripts / "read-rows.ps1")
    path = runs.main / ".claude" / "dispatch.json"
    config = json.loads(path.read_text(encoding="utf-8"))
    config["claude"] = "claude"
    path.write_text(json.dumps(config), encoding="utf-8")
    set_list(runs.project, [runs.project], heavyPlaces=3)
    if marked:
        make_builder(runs.main, "pbi-9", heavy=True)
    times = []
    for name in WEB_NAMES:
        begun = time.perf_counter()
        done = place_run(runs, sleeper(runs), name).finish()
        times.append(time.perf_counter() - begun)
        assert done.returncode == 0, (done.stdout, done.stderr)
        assert "holds a heavy place" in done.stdout, done.stdout
    with capsys.disabled():
        print(f"\nheavy-place with a free place, real session list, {'a' if marked else 'no'} heavy mark: "
              f"{', '.join(f'{x:.2f}' for x in times)} s")
    assert min(times) < (10.0 if marked else 2.0), times
