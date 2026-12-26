"""The dry run of plugins/session-dispatch-managers-build-review/scripts/dispatch.ps1.

Only the dry run is tested: it reads, refuses or prints, and changes nothing.
A real start needs the Claude CLI and a login, so it is proven by hand
(docs/adr/0013). Windows only: the script is Windows PowerShell.
"""
import json
import re
import shutil
import subprocess
import sys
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
_PLUGINS = {}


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
    shutil.copy(SCRIPT, plugin / "scripts" / "dispatch.ps1")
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
    # -Apply cannot run in a test: it needs the owner's list in the user
    # profile and the claude CLI. So the executed command is the printed
    # array, and no second spelling of it may stand in the script.
    text = SCRIPT.read_text(encoding="utf-8")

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
# -Apply cannot run in a test (the owner's list of projects is read from the
# real user profile), so each hold is reached through the dry run's verdict.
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

    # The projects read are this one and the owner's list, which a test cannot set.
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


def test_close_mark_drops_the_process_lines_and_keeps_the_rest(tmp_path):
    text = SCRIPT.read_text(encoding="utf-8")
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
    text = SCRIPT.read_text(encoding="utf-8")
    refuse = text[text.index("function Refuse"):text.index("if ($Name -notmatch")]

    assert "Close-Mark" in refuse and refuse.index("Close-Mark") < refuse.index("exit 2")
    assert "trap { Close-Mark; break }" in text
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
    # F1: the config's claude command is run only for a project on the list. A
    # test cannot be listed, so the real script and a marker program stand in.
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
    text = SCRIPT.read_text(encoding="utf-8")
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
    text = SCRIPT.read_text(encoding="utf-8")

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
    text = SCRIPT.read_text(encoding="utf-8")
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


def test_the_real_reader_gives_an_available_figure():
    done = subprocess.run(
        [POWERSHELL, "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-File",
         str(PLUGIN / "scripts" / "read-memory.ps1")],
        capture_output=True, text=True, timeout=60,
    )
    figure = json.loads(done.stdout)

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
    done = subprocess.run(
        [POWERSHELL, "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-File", str(broken)],
        capture_output=True, text=True, timeout=60,
    )
    figure = json.loads(done.stdout)

    assert done.returncode == 0, done.stderr
    assert figure["availableMB"] > 0
    assert figure["pagesInPerSec"] is None and figure["commitPercent"] is None


def test_the_real_script_dry_run_reads_the_real_memory(project):
    out = dispatch(project, "-Tier", "low", real=True).stdout
    line = memory_line(out)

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
    help_text = SCRIPT.read_text(encoding="utf-8").split("#>", 1)[0]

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
