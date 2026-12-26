"""Tests for tools/settings_lint.py (#192, checks 1, 2, 3 and 7).

Each cell of the ruling's table has a fixture that gives it and a near miss
that does not. A fixture is written into tmp_path and read by the script as
a subprocess, so the exit code and the printed line are what is tested.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "tools" / "settings_lint.py"
TEMPLATES = ROOT / "plugins" / "session-dispatch-managers-build-review" / "templates"


def run(*args):
    return subprocess.run([sys.executable, "-I", str(SCRIPT), *map(str, args)],
                          capture_output=True, text=True, encoding="utf-8")


def write(path, data):
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


def settings(tmp_path, allow=(), deny=(), ask=(), name="s.json"):
    perms = {"allow": list(allow), "deny": list(deny)}
    if ask:
        perms["ask"] = list(ask)
    return write(tmp_path / name, {"permissions": perms})


def findings(done):
    """(severity, file name, list, check, rule, covering) for each printed line."""
    out = []
    for line in done.stdout.splitlines():
        sev, file, lst, check, rule, cover = line.split("\t")
        out.append((sev, Path(file).name, lst, check, rule, cover))
    return out


def lint(tmp_path, allow=(), deny=(), ask=()):
    done = run(settings(tmp_path, allow, deny, ask))
    assert done.returncode in (0, 1), done.stderr
    return done, findings(done)


def kinds(found, check):
    return [(f[0], f[2], f[4], f[5]) for f in found if f[3] == f"check {check}"]


# --- Check 1: the same rule twice in one list ------------------------------

def test_check1_the_same_rule_twice_is_a_fault(tmp_path):
    done, found = lint(tmp_path, allow=["Bash(git status*)", "Read", "Bash(git status*)"])

    assert done.returncode == 1
    assert kinds(found, 1) == [("FAULT", "allow", "Bash(git status*)", "allow: Bash(git status*)")]


def test_check1_two_spellings_of_one_rule_are_the_same_rule(tmp_path):
    _, found = lint(tmp_path, allow=["Bash(ls:*)", "Bash(ls *)", "Bash", "Bash(*)"])

    assert [f[:3] for f in kinds(found, 1)] == [("FAULT", "allow", "Bash(ls *)"), ("FAULT", "allow", "Bash(*)")]


def test_check1_powershell_is_compared_without_case(tmp_path):
    _, found = lint(tmp_path, allow=["PowerShell(Get-Date)", "PowerShell(get-date)"])

    assert [f[:3] for f in kinds(found, 1)] == [("FAULT", "allow", "PowerShell(get-date)")]


def test_check1_near_miss_the_same_rule_in_two_lists_is_not_a_duplicate(tmp_path):
    _, found = lint(tmp_path, allow=["Bash(git status*)"], deny=["Bash(git status*)"], ask=["Bash(git status*)"])

    assert kinds(found, 1) == []


def test_check1_near_miss_bash_is_case_sensitive(tmp_path):
    _, found = lint(tmp_path, allow=["Bash(Get-Date)", "Bash(get-date)"])

    assert kinds(found, 1) == []


# --- Check 2: a rule shadowed by a broader rule ----------------------------

def test_check2_an_allow_that_a_wider_allow_covers_is_a_fault(tmp_path):
    done, found = lint(tmp_path, allow=["Bash(ls *)", "Bash(ls -l *)"])

    assert done.returncode == 1
    assert kinds(found, 2) == [("FAULT", "allow", "Bash(ls -l *)", "allow: Bash(ls *)")]


def test_check2_near_miss_ls_star_does_not_cover_lsof(tmp_path):
    _, found = lint(tmp_path, allow=["Bash(ls *)", "Bash(lsof)"])

    assert kinds(found, 2) == []


def test_check2_ls_glued_star_does_cover_lsof(tmp_path):
    _, found = lint(tmp_path, allow=["Bash(ls*)", "Bash(lsof)"])

    assert kinds(found, 2) == [("FAULT", "allow", "Bash(lsof)", "allow: Bash(ls*)")]


def test_check2_the_one_final_star_rule_also_covers_the_bare_command(tmp_path):
    _, found = lint(tmp_path, allow=["Bash(ls *)", "Bash(ls)"])

    assert kinds(found, 2) == [("FAULT", "allow", "Bash(ls)", "allow: Bash(ls *)")]


def test_check2_near_miss_a_bare_command_does_not_cover_its_star_rule(tmp_path):
    _, found = lint(tmp_path, allow=["Bash(ls)", "Bash(ls *)"])

    assert kinds(found, 2) == [("FAULT", "allow", "Bash(ls)", "allow: Bash(ls *)")]


def test_check2_a_star_in_the_narrow_rule_is_not_taken_for_a_literal(tmp_path):
    _, found = lint(tmp_path, allow=["Bash(git push*)", "Bash(git push*origin main*)"])

    assert kinds(found, 2) == [("FAULT", "allow", "Bash(git push*origin main*)", "allow: Bash(git push*)")]


def test_check2_near_miss_two_wildcard_rules_that_only_overlap(tmp_path):
    _, found = lint(tmp_path, allow=["Bash(git push* -f*)", "Bash(git push*--force*)"])

    assert kinds(found, 2) == []


def test_check2_near_miss_a_rule_with_two_stars_has_no_bare_form_to_cover(tmp_path):
    _, found = lint(tmp_path, allow=["Bash(l* *)", "Bash(ls)"])

    assert kinds(found, 2) == []


def test_check2_a_bare_tool_name_covers_every_form_of_the_tool(tmp_path):
    _, found = lint(tmp_path, allow=["Edit", "Edit(builder-state/**)", "Bash", "Bash(ls *)"])

    assert [f[2:3] + f[3:5] for f in found if f[0] == "FAULT"] == [
        ("allow", "check 2", "Edit(builder-state/**)"), ("allow", "check 2", "Bash(ls *)")]


def test_check2_near_miss_a_form_does_not_cover_the_bare_tool_name(tmp_path):
    _, found = lint(tmp_path, allow=["Edit(builder-state/**)", "Edit", "Bash(*)", "Bash(ls *)"])

    assert [(f[4], f[3]) for f in found if f[3] == "check 2"] == [
        ("Edit(builder-state/**)", "check 2"), ("Bash(ls *)", "check 2")]


def test_check2_near_miss_a_tool_never_covers_another_tool(tmp_path):
    _, found = lint(tmp_path, allow=["Edit", "Write", "Read(a)", "Grep"])

    assert kinds(found, 2) == []


def test_check2_a_slash_star_star_prefix_covers_a_path_below_it(tmp_path):
    _, found = lint(tmp_path, allow=["Edit(builder-state/**)", "Edit(builder-state/notes/x.md)"])

    assert kinds(found, 2) == [("FAULT", "allow", "Edit(builder-state/notes/x.md)", "allow: Edit(builder-state/**)")]


@pytest.mark.parametrize("narrow", [
    "Edit(builder-state/*)",           # one level only, not certain
    "Edit(builder-state-old/x)",       # a prefix of the text, not of the path
    "Edit(builder-state/../secrets)",  # leaves the folder
    "Edit(other/x)",
])
def test_check2_near_miss_a_path_the_script_cannot_be_sure_of(tmp_path, narrow):
    _, found = lint(tmp_path, allow=["Edit(builder-state/**)", narrow])

    assert kinds(found, 2) == []


def test_check2_near_miss_a_path_glob_is_not_judged_against_a_path_glob(tmp_path):
    _, found = lint(tmp_path, allow=["Edit(.claude/*.json)", "Edit(.claude/settings.json)"])

    assert kinds(found, 2) == []


def test_check2_an_allow_that_a_deny_covers_is_a_fault(tmp_path):
    done, found = lint(tmp_path, allow=["Bash(gh pr merge *)"], deny=["Bash(gh pr merge*)"])

    assert done.returncode == 1
    assert kinds(found, 2) == [("FAULT", "allow", "Bash(gh pr merge *)", "deny: Bash(gh pr merge*)")]


def test_check2_an_allow_that_an_ask_covers_is_a_fault(tmp_path):
    _, found = lint(tmp_path, allow=["Bash(gh pr merge *)"], ask=["Bash(gh pr *)"])

    assert kinds(found, 2) == [("FAULT", "allow", "Bash(gh pr merge *)", "ask: Bash(gh pr *)")]


def test_check2_near_miss_a_deny_narrower_than_the_allow_shadows_nothing(tmp_path):
    done, found = lint(tmp_path, allow=["Bash(gh pr *)", "Edit"], deny=["Bash(gh pr merge*)", "Edit(.env)"])

    assert kinds(found, 2) == []
    assert done.returncode == 0


def test_check2_a_deny_that_a_wider_deny_covers_is_a_note(tmp_path):
    done, found = lint(tmp_path, deny=["Bash(gh pr merge*)", "Bash(gh pr merge*--admin*)"])

    assert done.returncode == 0
    assert kinds(found, 2) == [("NOTE", "deny", "Bash(gh pr merge*--admin*)", "deny: Bash(gh pr merge*)")]


def test_check2_near_miss_the_wider_deny_listed_after_the_narrow_one_still_covers(tmp_path):
    _, found = lint(tmp_path, deny=["Bash(gh pr merge*--admin*)", "Bash(gh pr merge*)"])

    assert kinds(found, 2) == [("NOTE", "deny", "Bash(gh pr merge*--admin*)", "deny: Bash(gh pr merge*)")]


def test_check2_near_miss_unrelated_denies_give_no_note(tmp_path):
    _, found = lint(tmp_path, deny=["Bash(gh pr merge*)", "Bash(gh api*)", "Bash(git push*)"])

    assert found == []


def test_check2_rules_that_cover_each_other_are_reported_once_on_the_later_one(tmp_path):
    _, found = lint(tmp_path, allow=["Bash(a*)", "Bash(a**)"])

    assert kinds(found, 2) == [("FAULT", "allow", "Bash(a**)", "allow: Bash(a*)")]


def test_check2_a_duplicate_is_check_one_only(tmp_path):
    _, found = lint(tmp_path, allow=["Bash(ls *)", "Bash(ls *)"])

    assert [f[3] for f in found] == ["check 1"]


def test_check2_near_miss_a_rule_with_an_escaped_star_is_never_judged(tmp_path):
    _, found = lint(tmp_path, allow=["Bash(echo \\*)", "Bash(echo *)", "Bash(echo \\* x)", "Bash(echo \\*\\*)"])

    assert [f[4] for f in kinds(found, 2)] == []


# --- Check 3: a form the host never matches --------------------------------

@pytest.mark.parametrize("tool", ["Write", "NotebookEdit", "MultiEdit"])
def test_check3_a_write_form_with_a_path_and_no_edit_twin_is_a_fault(tmp_path, tool):
    done, found = lint(tmp_path, deny=[f"{tool}(.claude/settings.json)"])

    assert done.returncode == 1
    assert kinds(found, 3) == [("FAULT", "deny", f"{tool}(.claude/settings.json)", "-")]


@pytest.mark.parametrize("tool", ["Write", "NotebookEdit", "MultiEdit"])
def test_check3_the_same_form_with_its_edit_twin_beside_it_is_a_note(tmp_path, tool):
    done, found = lint(tmp_path, deny=["Edit(.claude/settings.json)", f"{tool}(.claude/settings.json)"])

    assert done.returncode == 0
    assert kinds(found, 3) == [("NOTE", "deny", f"{tool}(.claude/settings.json)", "deny: Edit(.claude/settings.json)")]


@pytest.mark.parametrize("tool", ["Glob", "Grep"])
def test_check3_glob_and_grep_with_a_path_want_a_read_twin(tmp_path, tool):
    _, alone = lint(tmp_path, allow=[f"{tool}(src/**)"])
    _, twin = lint(tmp_path, allow=[f"{tool}(src/**)", "Read(src/**)"])

    assert kinds(alone, 3) == [("FAULT", "allow", f"{tool}(src/**)", "-")]
    assert kinds(twin, 3) == [("NOTE", "allow", f"{tool}(src/**)", "allow: Read(src/**)")]


def test_check3_near_miss_the_wrong_twin_does_not_save_a_rule(tmp_path):
    _, found = lint(tmp_path, deny=["Read(a)", "Write(a)", "Edit(b)", "Glob(b)"])

    assert [(f[0], f[2]) for f in kinds(found, 3)] == [("FAULT", "Write(a)"), ("FAULT", "Glob(b)")]


def test_check3_near_miss_the_twin_in_another_list_does_not_save_a_rule(tmp_path):
    _, found = lint(tmp_path, allow=["Edit(a)"], deny=["Write(a)"])

    assert kinds(found, 3) == [("FAULT", "deny", "Write(a)", "-")]


@pytest.mark.parametrize("rule", ["Write", "Write(*)", "Glob", "Grep(*)", "NotebookEdit", "Edit(a)", "Read(a)", "Bash(a)"])
def test_check3_near_miss_forms_the_host_does_match(tmp_path, rule):
    _, found = lint(tmp_path, allow=[rule])

    assert kinds(found, 3) == []


def test_check3_an_allow_with_a_glob_in_the_tool_name_is_a_fault(tmp_path):
    done, found = lint(tmp_path, allow=["Ba*", "mcp__*__read", "*"])

    assert done.returncode == 1
    assert [(f[0], f[2]) for f in kinds(found, 3)] == [("FAULT", "Ba*"), ("FAULT", "mcp__*__read"), ("FAULT", "*")]


def test_check3_near_miss_a_glob_after_a_literal_mcp_server_prefix_is_kept(tmp_path):
    done, found = lint(tmp_path, allow=["mcp__claude_ai_Docs__*", "mcp__srv__read_*", "mcp__srv"])

    assert kinds(found, 3) == []
    assert done.returncode == 0


def test_check3_near_miss_a_glob_in_a_deny_rules_tool_name_is_not_this_fault(tmp_path):
    _, found = lint(tmp_path, deny=["Ba*"])

    assert kinds(found, 3) == []


# --- Check 7: a profile repeats its base file ------------------------------

def profiles_file(tmp_path, profiles):
    return write(tmp_path / "profiles.json", {"profiles": profiles})


def test_check7_a_profile_rule_that_its_base_file_holds_is_a_fault(tmp_path):
    base = settings(tmp_path, allow=["Read", "Grep"], deny=["Bash(gh pr merge*)"], name="base.json")
    prof = profiles_file(tmp_path, {"p": {"allow": ["Read", "WebSearch"], "deny": ["Bash(gh pr merge*)", "Bash(git push*)"]}})
    done = run("--profiles", prof, "--base", base)

    assert done.returncode == 1
    assert [(f[0], f[1], f[2], f[3], f[4], f[5]) for f in findings(done)] == [
        ("FAULT", "profiles.json", "p.allow", "check 7", "Read", "allow: Read"),
        ("FAULT", "profiles.json", "p.deny", "check 7", "Bash(gh pr merge*)", "deny: Bash(gh pr merge*)"),
    ]


def test_check7_near_miss_a_rule_the_base_holds_only_in_the_other_list(tmp_path):
    base = settings(tmp_path, allow=["Read"], deny=["Bash(gh pr *)"], name="base.json")
    prof = profiles_file(tmp_path, {"p": {"allow": ["Bash(gh pr *)"], "deny": ["Read"]}})
    done = run("--profiles", prof, "--base", base)

    assert (done.returncode, done.stdout) == (0, "")


def test_check7_near_miss_a_wider_or_narrower_rule_is_not_a_repeat(tmp_path):
    base = settings(tmp_path, allow=["Edit", "Bash(ls *)"], name="base.json")
    prof = profiles_file(tmp_path, {"p": {"allow": ["Edit(builder-state/**)", "Bash(ls -l *)"]}})
    done = run("--profiles", prof, "--base", base)

    assert (done.returncode, done.stdout) == (0, "")


def test_check7_a_profile_with_baseSettings_is_checked_against_its_base_for_file(tmp_path):
    shared = settings(tmp_path, allow=["Read"], name="shared.json")
    own = settings(tmp_path, allow=["Grep"], name="own.json")
    prof = profiles_file(tmp_path, {"p": {"baseSettings": ".claude/own.json", "allow": ["Read", "Grep"]}})
    done = run("--profiles", prof, "--base", shared, "--base-for", f"p={own}")

    assert [f[4] for f in findings(done)] == ["Grep"]


def test_check7_a_profile_without_baseSettings_is_checked_against_the_builders_file(tmp_path):
    shared = settings(tmp_path, allow=["Read"], name="shared.json")
    own = settings(tmp_path, allow=["Grep"], name="own.json")
    prof = profiles_file(tmp_path, {"p": {"allow": ["Read", "Grep"]}})
    done = run("--profiles", prof, "--base", shared, "--base-for", f"p={own}")

    assert done.returncode == 2
    assert "p does not name baseSettings" in done.stderr


def test_check7_a_profile_that_names_baseSettings_needs_its_base_for_file(tmp_path):
    shared = settings(tmp_path, name="shared.json")
    prof = profiles_file(tmp_path, {"p": {"baseSettings": "x.json", "allow": ["Read"]}})
    done = run("--profiles", prof, "--base", shared)

    assert done.returncode == 2
    assert "--base-for p=FILE" in done.stderr


def test_check7_the_profiles_own_lists_get_checks_1_2_and_3(tmp_path):
    base = settings(tmp_path, name="base.json")
    prof = profiles_file(tmp_path, {"p": {"allow": ["Bash(ls *)", "Bash(ls -l *)", "Write(a)"], "deny": ["Bash(x)", "Bash(x)"]}})
    done = run("--profiles", prof, "--base", base)

    assert sorted((f[2], f[3], f[0]) for f in findings(done)) == [
        ("p.allow", "check 2", "FAULT"), ("p.allow", "check 3", "FAULT"), ("p.deny", "check 1", "FAULT")]


def test_check7_a_note_key_is_not_a_profile(tmp_path):
    base = settings(tmp_path, allow=["Read"], name="base.json")
    prof = profiles_file(tmp_path, {"//p": {"allow": ["Read"]}, "p": {"allow": ["WebSearch"]}})
    done = run("--profiles", prof, "--base", base)

    assert (done.returncode, done.stdout) == (0, "")


# --- Reading the files, output and exit codes ------------------------------

def test_a_clean_file_prints_nothing_and_exits_0(tmp_path):
    done = run(settings(tmp_path, allow=["Read", "Bash(ls *)"], deny=["Bash(gh api*)"]))

    assert (done.returncode, done.stdout, done.stderr) == (0, "", "")


def test_only_a_note_exits_0_and_a_fault_exits_1(tmp_path):
    note = settings(tmp_path, deny=["Edit(a)", "Write(a)"], name="note.json")
    fault = settings(tmp_path, deny=["Write(a)"], name="fault.json")

    assert run(note).returncode == 0
    assert run(fault).returncode == 1
    done = run(note, fault)
    assert done.returncode == 1
    assert [(f[0], f[1]) for f in findings(done)] == [("NOTE", "note.json"), ("FAULT", "fault.json")]


def test_a_line_has_six_tab_separated_fields(tmp_path):
    done = run(settings(tmp_path, allow=["Bash(ls *)", "Bash(ls -l *)"]))
    fields = done.stdout.rstrip("\n").split("\t")

    assert fields[0] == "FAULT" and fields[1].endswith("s.json")
    assert fields[2:] == ["allow", "check 2", "Bash(ls -l *)", "allow: Bash(ls *)"]


def test_note_keys_are_skipped_at_every_level(tmp_path):
    data = {"//": "a note", "permissions": {"//x": ["Write(a)"], "allow": ["Read"], "deny": []}, "//y": {"permissions": {"deny": ["Write(a)"]}}}
    done = run(write(tmp_path / "n.json", data))

    assert (done.returncode, done.stdout) == (0, "")


def test_a_file_with_no_permissions_is_clean(tmp_path):
    done = run(write(tmp_path / "n.json", {"hooks": {}}))

    assert (done.returncode, done.stdout) == (0, "")


def test_a_missing_file_exits_2_and_the_others_are_still_read(tmp_path):
    fault = settings(tmp_path, deny=["Write(a)"], name="fault.json")
    done = run(tmp_path / "missing.json", fault)

    assert done.returncode == 2
    assert "missing.json" in done.stderr
    assert [f[0] for f in findings(done)] == ["FAULT"]


@pytest.mark.parametrize("text", [
    "{not json",
    "[]",
    '{"permissions": []}',
    '{"permissions": {"allow": "Read"}}',
    '{"permissions": {"allow": [1]}}',
])
def test_a_file_it_cannot_read_exits_2(tmp_path, text):
    bad = tmp_path / "bad.json"
    bad.write_text(text, encoding="utf-8")
    done = run(bad)

    assert done.returncode == 2
    assert "bad.json" in done.stderr
    assert done.stdout == ""


def test_a_file_that_is_not_text_exits_2(tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_bytes(b"\xff\xfe\x00{")

    assert run(bad).returncode == 2


def test_a_profiles_file_with_no_profiles_exits_2(tmp_path):
    base = settings(tmp_path, name="base.json")
    prof = write(tmp_path / "profiles.json", {"x": 1})

    assert run("--profiles", prof, "--base", base).returncode == 2


def test_a_byte_order_mark_is_read(tmp_path):
    path = tmp_path / "bom.json"
    path.write_bytes(b"\xef\xbb\xbf" + json.dumps({"permissions": {"deny": ["Write(a)"]}}).encode())

    assert run(path).returncode == 1


def test_profiles_without_base_is_a_usage_error(tmp_path):
    prof = profiles_file(tmp_path, {"p": {"allow": ["Read"]}})

    assert run("--profiles", prof).returncode == 2


def test_no_file_at_all_is_a_usage_error():
    assert run().returncode == 2


def test_a_control_character_in_a_rule_cannot_forge_a_line(tmp_path):
    done = run(settings(tmp_path, deny=["Write(a\nNOTE\tx\ty\tz\tw\tv)"]))
    lines = done.stdout.splitlines()

    assert len(lines) == 1 and lines[0].count("\t") == 5
    assert "\\n" in lines[0] and "\\t" in lines[0]


def test_it_writes_no_file(tmp_path):
    path = settings(tmp_path, allow=["Bash(ls *)", "Bash(ls -l *)"], deny=["Write(a)"])
    before = {p.name: p.read_bytes() for p in tmp_path.iterdir()}
    run(path)

    assert {p.name: p.read_bytes() for p in tmp_path.iterdir()} == before


# --- The code review of PR 475, round one ------------------------------------

@pytest.mark.parametrize("narrow", [
    "Bash(cd build && make)",
    "Bash(cd build || make)",
    "Bash(cd build; make)",
    "Bash(cd build | tee x)",
    "Bash(cd build & make)",
    "Bash(cd build\nmake)",
    "Bash(cd build > out.txt)",
    "Bash(cd build < in.txt)",
    "Bash(cd $(pwd))",
    "Bash(cd `pwd`)",
])
def test_f1_check2_near_miss_a_compound_command_is_not_judged_against_a_wildcard_allow(tmp_path, narrow):
    done, found = lint(tmp_path, allow=["Bash(cd *)", narrow])

    assert kinds(found, 2) == []
    assert done.returncode == 0


@pytest.mark.parametrize("command", ["find", "watch", "setsid", "ionice", "flock"])
def test_f1_check2_near_miss_a_find_or_wrapper_rule_is_not_judged_against_a_wildcard_allow(tmp_path, command):
    done, found = lint(tmp_path, allow=[f"Bash({command} *)", f"Bash({command} build -type f -delete)"])

    assert kinds(found, 2) == []
    assert done.returncode == 0


def test_f1_check2_a_compound_allow_is_not_a_wide_rule_either(tmp_path):
    _, found = lint(tmp_path, allow=["Bash(cd build && *)", "Bash(cd build && make)"])

    assert kinds(found, 2) == []


def test_f1_check2_a_plain_command_is_still_reported(tmp_path):
    _, found = lint(tmp_path, allow=["Bash(cd *)", "Bash(cd build)"])

    assert kinds(found, 2) == [("FAULT", "allow", "Bash(cd build)", "allow: Bash(cd *)")]


def test_f1_check2_a_deny_still_covers_a_find_allow(tmp_path):
    _, found = lint(tmp_path, allow=["Bash(find . -delete)"], deny=["Bash(find *)"])

    assert kinds(found, 2) == [("FAULT", "allow", "Bash(find . -delete)", "deny: Bash(find *)")]


def test_f2_a_profiles_ask_list_is_not_read(tmp_path):
    base = settings(tmp_path, name="base.json")
    prof = profiles_file(tmp_path, {"p": {"allow": ["Bash(ls *)"], "ask": ["Bash(ls *)", "Write(a)"]}})
    done = run("--profiles", prof, "--base", base)

    assert (done.returncode, done.stdout) == (0, "")


def test_f3_check2_near_miss_a_prefix_with_nothing_after_it_is_not_judged(tmp_path):
    _, found = lint(tmp_path, allow=["Edit(src/**)", "Edit(src/)"])

    assert kinds(found, 2) == []


def test_f5_an_empty_baseSettings_is_no_base_file(tmp_path):
    shared = settings(tmp_path, allow=["Read"], name="shared.json")
    prof = profiles_file(tmp_path, {"p": {"baseSettings": "", "allow": ["Read"]}})
    done = run("--profiles", prof, "--base", shared)

    assert done.returncode == 1
    assert [f[3:5] for f in findings(done)] == [("check 7", "Read")]


# --- Hostile input (the security review of #192) ---------------------------

def test_a_rule_with_many_stars_cannot_make_the_matcher_run_long(tmp_path):
    wide = "Bash(" + "a*" * 60 + "b)"
    narrow = "Bash(" + "a*" * 60 + "c)"
    path = settings(tmp_path, allow=[wide, narrow, "Bash(" + "*" * 200 + "x)"])
    done = subprocess.run([sys.executable, "-I", str(SCRIPT), str(path)],
                          capture_output=True, text=True, encoding="utf-8", timeout=30)

    assert done.returncode == 0  # the star-first rule is a check 4 NOTE; no shadow is reported
    assert [line.split("\t")[3] for line in done.stdout.splitlines()] == ["check 4"]


def test_a_nul_in_a_rule_is_never_judged(tmp_path):
    _, found = lint(tmp_path, allow=["Bash(a\x00b)", "Bash(a*b)"])

    assert kinds(found, 2) == []


def test_check2_near_miss_a_root_slash_prefix_does_not_cover_a_double_slash_path(tmp_path):
    _, found = lint(tmp_path, allow=["Read(/**)", "Read(//etc/x)"])
    assert kinds(found, 2) == []

    _, found = lint(tmp_path, allow=["Read(/**)", "Read(/x)"])
    assert kinds(found, 2) == [("FAULT", "allow", "Read(/x)", "allow: Read(/**)")]


def test_a_backslash_is_doubled_in_the_output(tmp_path):
    done = run(settings(tmp_path, deny=["Write(a\\nb)"]))

    assert done.stdout.split("\t")[4] == "Write(a\\\\nb)"


def test_a_character_the_console_cannot_hold_is_escaped_not_a_crash(tmp_path):
    path = settings(tmp_path, deny=["Write(\u65e5\u672c)"])
    env = dict(os.environ, PYTHONIOENCODING="cp1252", PYTHONUTF8="0")  # -I would ignore both
    done = subprocess.run([sys.executable, str(SCRIPT), str(path)], capture_output=True, env=env)

    assert done.returncode == 1
    assert b"\\u65e5\\u672c" in done.stdout


def test_a_deeply_nested_file_exits_2(tmp_path):
    bad = tmp_path / "deep.json"
    bad.write_text("[" * 200000, encoding="utf-8")
    done = run(bad)

    assert done.returncode == 2 and done.stdout == ""


# --- The plugin's four templates -------------------------------------------

def run_templates():
    return run(TEMPLATES / "builders.settings.example.json", TEMPLATES / "managers.settings.example.json",
               TEMPLATES / "research.settings.example.json",
               "--profiles", TEMPLATES / "builder-profiles.example.json",
               "--base", TEMPLATES / "builders.settings.example.json",
               "--base-for", f"research={TEMPLATES / 'research.settings.example.json'}")


def test_the_templates_give_no_fault():
    done = run_templates()
    shown = "\n" + "\n".join(" | ".join(f[:5]) for f in findings(done))

    assert done.returncode == 0, shown
    assert [f for f in findings(done) if f[0] == "FAULT"] == []


def test_the_templates_give_only_the_notes_the_planner_expected():
    found = findings(run_templates())

    assert found, "the templates are expected to carry NOTEs"
    for sev, file, lst, check, rule, _ in found:
        assert sev == "NOTE"
        if check == "check 4":  # the five PowerShell rules of the managers' template (#192)
            assert (file, lst) == ("managers.settings.example.json", "allow") and rule.startswith("PowerShell(*")
            continue
        assert lst == "deny"
        assert (check == "check 3" and rule.startswith("Write(")) or (
            check == "check 2" and rule in ("Bash(gh pr merge*--admin*)", "Bash(gh pr merge*--auto*)"))


def test_the_research_profile_as_it_was_gave_three_check_7_faults(tmp_path):
    profiles = json.loads((TEMPLATES / "builder-profiles.example.json").read_text(encoding="utf-8"))
    profiles["profiles"]["research"]["allow"][2:2] = ["Read", "Grep", "Glob"]
    path = write(tmp_path / "profiles.json", profiles)
    done = run("--profiles", path, "--base", TEMPLATES / "builders.settings.example.json",
               "--base-for", f"research={TEMPLATES / 'research.settings.example.json'}")

    assert done.returncode == 1
    assert [(f[0], f[3], f[4]) for f in findings(done) if f[3] == "check 7"] == [
        ("FAULT", "check 7", "Read"), ("FAULT", "check 7", "Grep"), ("FAULT", "check 7", "Glob")]


# --- F7 of PR 475: an allow that holds a shell operator is judged against nothing ----

def test_f7_check2_a_compound_allow_is_not_covered_by_a_deny_matched_on_the_whole_text(tmp_path):
    done, found = lint(tmp_path, allow=["Bash(git push origin main && npm run build --force)"],
                       deny=["Bash(git push *--force*)"])

    assert kinds(found, 2) == []
    assert done.returncode == 0


@pytest.mark.parametrize("operator", ["&&", "||", ";", "|", "&", ">", "<"])
def test_f7_check2_near_miss_no_operator_form_is_covered_by_a_deny_or_an_ask(tmp_path, operator):
    allow = f"Bash(cd build {operator} make)"
    _, found = lint(tmp_path, allow=[allow], deny=["Bash(cd *)"], ask=["Bash(cd build*)"])

    assert kinds(found, 2) == []


def test_f7_check2_a_plain_allow_is_still_covered_by_a_deny(tmp_path):
    _, found = lint(tmp_path, allow=["Bash(git push --force)"], deny=["Bash(git push *--force*)"])

    assert kinds(found, 2) == [("FAULT", "allow", "Bash(git push --force)", "deny: Bash(git push *--force*)")]


# --- Check 4: an allow whose text starts with a star ------------------------------

def test_check4_a_bash_or_powershell_allow_that_starts_with_a_star_is_a_note(tmp_path):
    done, found = lint(tmp_path, allow=["Bash(*foo)", "PowerShell(*claude.exe agents *)"])

    assert kinds(found, 4) == [("NOTE", "allow", "Bash(*foo)", "-"),
                               ("NOTE", "allow", "PowerShell(*claude.exe agents *)", "-")]
    assert done.returncode == 0


@pytest.mark.parametrize("rule", ["Bash(*)", "Bash", "Bash(git *)", "Bash(a*)", "Read(*)", "Edit(*.md)"])
def test_check4_near_miss_a_star_that_is_not_the_start_of_a_shell_rule(tmp_path, rule):
    _, found = lint(tmp_path, allow=[rule])

    assert kinds(found, 4) == []


def test_check4_near_miss_a_deny_that_starts_with_a_star_is_not_this_note(tmp_path):
    _, found = lint(tmp_path, deny=["Bash(*foo)"])

    assert kinds(found, 4) == []


def test_check4_a_profiles_allow_is_read_too(tmp_path):
    base = settings(tmp_path, name="base.json")
    prof = profiles_file(tmp_path, {"p": {"allow": ["Bash(*foo)"]}})
    done = run("--profiles", prof, "--base", base)

    assert done.returncode == 0
    assert [(f[0], f[2], f[3], f[4]) for f in findings(done)] == [("NOTE", "p.allow", "check 4", "Bash(*foo)")]


# --- Check 5: a rule left over from one job ---------------------------------------

@pytest.mark.parametrize("rule", [
    "Bash(gh issue comment #192 *)",
    "Bash(git -C .claude/worktrees/t192-lint status)",
    "Edit(builder-state/oneshot.py)",
    "Bash(python builder-state/probe.py)",
])
def test_check5_a_rule_that_names_a_ticket_a_ticket_worktree_or_builder_state_is_a_note(tmp_path, rule):
    done, found = lint(tmp_path, allow=[rule])

    assert kinds(found, 5) == [("NOTE", "allow", rule, "-")]
    assert done.returncode == 0


def test_check5_a_deny_is_read_too(tmp_path):
    _, found = lint(tmp_path, deny=["Bash(git push origin t12-x)"])

    assert kinds(found, 5) == [("NOTE", "deny", "Bash(git push origin t12-x)", "-")]


@pytest.mark.parametrize("rule", [
    "Bash(gh issue view *)",
    "Bash(git status #)",
    "Bash(echo #abc)",
    "Bash(cat t-12)",
    "Bash(cat t12)",
    "Bash(cat dist192-x)",
    "Edit(builder_state/x)",
    "Edit(my-builder-state-x)",
])
def test_check5_near_miss_text_that_only_looks_like_a_job(tmp_path, rule):
    _, found = lint(tmp_path, allow=[rule])

    assert kinds(found, 5) == []


def test_check5_near_miss_a_profile_may_name_builder_state(tmp_path):
    base = settings(tmp_path, name="base.json")
    prof = profiles_file(tmp_path, {"p": {"allow": ["Edit(builder-state/**)",
                                                    "Bash(python builder-state/oneshot.py)"]}})
    done = run("--profiles", prof, "--base", base)

    assert (done.returncode, done.stdout) == (0, "")


def test_checks_4_and_5_on_the_templates_find_only_the_five_managers_rules():
    for name in ("builders", "research"):
        done = run(TEMPLATES / f"{name}.settings.example.json")
        assert [f for f in findings(done) if f[3] in ("check 4", "check 5")] == []
    done = run_templates()
    notes = [f for f in findings(done) if f[3] in ("check 4", "check 5")]

    assert done.returncode == 0
    assert [(f[0], f[1], f[2], f[3]) for f in notes] == [
        ("NOTE", "managers.settings.example.json", "allow", "check 4")] * 5
    assert all(f[4].startswith("PowerShell(*") for f in notes)


# --- --commands: what the rules do with each command ------------------------------

def commands_file(tmp_path, lines, name="commands.txt"):
    path = tmp_path / name
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def ask_rules(tmp_path, commands, allow=(), deny=(), ask=()):
    """(done, rows): a row is (answer, command, part, rule), one for each command."""
    done = run(settings(tmp_path, allow, deny, ask), "--commands", commands_file(tmp_path, commands))
    assert done.returncode in (0, 1), done.stderr
    rows = [tuple(line.split("\t")) for line in done.stdout.splitlines()]
    assert all(len(r) == 4 for r in rows)
    return done, rows


def answers(rows):
    return [r[0] for r in rows]


# REFUSED

def test_commands_a_deny_that_matches_is_refused_and_named(tmp_path):
    done, rows = ask_rules(tmp_path, ["gh pr merge 12"], allow=["Bash(gh pr *)"], deny=["Bash(gh pr merge*)"])

    assert rows == [("REFUSED", "gh pr merge 12", "gh pr merge 12", "deny: Bash(gh pr merge*)")]
    assert done.returncode == 1


def test_commands_an_ask_that_matches_is_refused_and_named(tmp_path):
    _, rows = ask_rules(tmp_path, ["git push"], allow=["Bash(git push)"], ask=["Bash(git push*)"])

    assert rows == [("REFUSED", "git push", "git push", "ask: Bash(git push*)")]


def test_commands_near_miss_a_deny_for_another_command_does_not_refuse(tmp_path):
    done, rows = ask_rules(tmp_path, ["gh pr view 12"], allow=["Bash(gh pr view *)"], deny=["Bash(gh pr merge*)"])

    assert answers(rows) == ["RULE"]
    assert done.returncode == 0


def test_commands_a_deny_that_matches_one_part_only_refuses_the_chain_and_names_the_part(tmp_path):
    _, rows = ask_rules(tmp_path, ["git status && gh pr merge 12 && git push"],
                        allow=["Bash(git status*)", "Bash(git push)"], deny=["Bash(gh pr merge*)"])

    assert rows == [("REFUSED", "git status && gh pr merge 12 && git push", "gh pr merge 12",
                     "deny: Bash(gh pr merge*)")]


def test_commands_near_miss_a_chain_no_deny_matches_is_not_refused(tmp_path):
    _, rows = ask_rules(tmp_path, ["git status && gh pr view 12"],
                        allow=["Bash(git status*)", "Bash(gh pr view *)"], deny=["Bash(gh pr merge*)"])

    assert answers(rows) == ["RULE"]


def test_commands_a_deny_that_matches_the_whole_line_refuses_it(tmp_path):
    _, rows = ask_rules(tmp_path, ["git status && gh pr view 12"],
                        allow=["Bash(git status*)", "Bash(gh pr view *)"], deny=["Bash(git status*view*)"])

    assert rows == [("REFUSED", "git status && gh pr view 12", "git status && gh pr view 12",
                     "deny: Bash(git status*view*)")]


def test_commands_a_deny_beats_an_unsure_part(tmp_path):
    _, rows = ask_rules(tmp_path, ["gh pr merge 12 > out.txt"], deny=["Bash(gh pr merge*)"])

    assert answers(rows) == ["REFUSED"]


def test_commands_the_lists_of_several_files_are_added_together(tmp_path):
    one = settings(tmp_path, allow=["Bash(git status*)"], name="one.json")
    two = settings(tmp_path, allow=["Bash(git log*)"], deny=["Bash(git status -s)"], name="two.json")
    done = run(one, two, "--commands", commands_file(tmp_path, ["git log", "git status", "git status -s"]))
    rows = [tuple(line.split("\t")) for line in done.stdout.splitlines()]

    assert answers(rows) == ["RULE", "RULE", "REFUSED"]
    assert done.returncode == 1


# UNSURE

@pytest.mark.parametrize("command", [
    "git status > out.txt",
    "git status >> out.txt",
    "git status 2>&1",
    "git status &> out.txt",
    "git status < in.txt",
    "echo $(pwd)",
    "echo `pwd`",
    'echo "$(pwd)"',
    "FOO=1 git status",
    "watch git status",
    "nohup git status",
    "timeout 5 git status",
    "find . -exec rm {} ;",
    "find . -delete",
])
def test_commands_a_form_the_script_cannot_judge_is_unsure(tmp_path, command):
    done, rows = ask_rules(tmp_path, [command], allow=["Bash(git status*)", "Bash(echo *)", "Bash(watch *)"])

    assert answers(rows) == ["UNSURE"]
    assert done.returncode == 1


@pytest.mark.parametrize("command", [
    'echo "a > b"',
    "echo '$(pwd)'",
    "git status FOO=1",
    "find . -name x",
    "envx git status",
    "timer 5",
])
def test_commands_near_miss_a_form_that_looks_unsure_but_is_judged(tmp_path, command):
    _, rows = ask_rules(tmp_path, [command], allow=["Bash(git status*)"])

    assert answers(rows) != ["UNSURE"]


# NO RULE

def test_commands_a_command_with_no_allow_rule_has_no_rule(tmp_path):
    done, rows = ask_rules(tmp_path, ["git push origin x"], allow=["Bash(git status*)"])

    assert rows == [("NO RULE", "git push origin x", "git push origin x", "-")]
    assert done.returncode == 1


def test_commands_a_chain_whose_second_part_has_no_rule_has_no_rule(tmp_path):
    _, rows = ask_rules(tmp_path, ["git status && git push", "git status && git status -s"],
                        allow=["Bash(git status*)"])

    assert rows == [("NO RULE", "git status && git push", "git push", "-"),
                    ("RULE", "git status && git status -s", "git status", "allow: Bash(git status*)")]


def test_commands_git_forms_that_only_read_still_need_a_rule(tmp_path):
    _, rows = ask_rules(tmp_path, ["git status", "git diff", "git log"])

    assert answers(rows) == ["NO RULE"] * 3


def test_commands_an_allow_rule_that_holds_an_operator_matches_no_part(tmp_path):
    _, rows = ask_rules(tmp_path, ["git status && git push"], allow=["Bash(git status && git push)"])

    assert rows == [("NO RULE", "git status && git push", "git status", "-")]


# RULE

def test_commands_an_allow_rule_that_matches_is_named(tmp_path):
    done, rows = ask_rules(tmp_path, ["git status -s", "git commit -F builder-state/m.md"],
                           allow=["Bash(git commit -F *)", "Bash(git status*)"])

    assert rows == [("RULE", "git status -s", "git status -s", "allow: Bash(git status*)"),
                    ("RULE", "git commit -F builder-state/m.md", "git commit -F builder-state/m.md",
                     "allow: Bash(git commit -F *)")]
    assert done.returncode == 0


def test_commands_a_rule_with_a_colon_star_and_a_bare_bash_both_match(tmp_path):
    _, rows = ask_rules(tmp_path, ["git status"], allow=["Bash(git status:*)"])
    assert rows[0][3] == "allow: Bash(git status:*)"

    _, rows = ask_rules(tmp_path, ["git push"], allow=["Bash"])
    assert rows == [("RULE", "git push", "git push", "allow: Bash")]


def test_commands_ls_beside_lsof(tmp_path):
    _, rows = ask_rules(tmp_path, ["ls", "lsof", "ls -la"], allow=["Bash(ls *)"])
    assert rows == [("RULE", "ls", "ls", "allow: Bash(ls *)"),
                    ("NO RULE", "lsof", "lsof", "-"),
                    ("RULE", "ls -la", "ls -la", "allow: Bash(ls *)")]

    _, rows = ask_rules(tmp_path, ["ls", "lsof"])
    assert rows == [("READ-ONLY", "ls", "ls", "-"), ("NO RULE", "lsof", "lsof", "-")]


def test_commands_a_rule_for_another_tool_is_no_rule_for_bash(tmp_path):
    _, rows = ask_rules(tmp_path, ["git push"], allow=["Read", "PowerShell(git push)", "Edit(git push)"])

    assert answers(rows) == ["NO RULE"]


# READ-ONLY

@pytest.mark.parametrize("word", ["ls", "cat", "echo", "pwd", "head", "tail", "grep", "find", "wc",
                                  "which", "diff", "stat", "du", "cd"])
def test_commands_a_read_only_command_needs_no_rule(tmp_path, word):
    done, rows = ask_rules(tmp_path, [f"{word} a b"])

    assert rows == [("READ-ONLY", f"{word} a b", f"{word} a b", "-")]
    assert done.returncode == 0


@pytest.mark.parametrize("command", ["sed -i x y", "rm a", "curl a", "python a.py", "gitx status", "lsx", "cdx a"])
def test_commands_near_miss_a_word_that_only_starts_like_a_read_only_one(tmp_path, command):
    _, rows = ask_rules(tmp_path, [command])

    assert answers(rows) == ["NO RULE"]


# The worst part decides

def test_commands_the_worst_part_decides_in_the_order_of_the_table(tmp_path):
    _, rows = ask_rules(tmp_path, [
        "ls && git status",
        "git status && git push",
        "git push && git status > out.txt",
        "git status > out.txt && gh pr merge 1",
        "ls && ls -la",
    ], allow=["Bash(git status*)"], deny=["Bash(gh pr merge*)"])

    assert answers(rows) == ["RULE", "NO RULE", "UNSURE", "REFUSED", "READ-ONLY"]
    assert rows[1][2] == "git push"
    assert rows[2][2] == "git status > out.txt"


# Splitting

@pytest.mark.parametrize("operator", ["&&", "||", ";", "|", "|&", "&"])
def test_commands_each_operator_splits_a_chain(tmp_path, operator):
    _, rows = ask_rules(tmp_path, [f"git status {operator} git push", f"git status{operator}git push"],
                        allow=["Bash(git status*)"])

    assert [(r[0], r[2]) for r in rows] == [("NO RULE", "git push")] * 2


@pytest.mark.parametrize("command", [
    'echo "a && git push"',
    "echo 'a || git push'",
    'echo "a; b | c & d"',
    "echo 'x |& y'",
    'echo "it\'s && done"',
])
def test_commands_an_operator_inside_quotes_does_not_split(tmp_path, command):
    _, rows = ask_rules(tmp_path, [command])

    assert rows == [("READ-ONLY", command, command, "-")]


def test_commands_a_quoted_operator_in_an_allowed_command_stays_one_part(tmp_path):
    command = 'git commit -m "a && b" -F builder-state/m.md'
    _, rows = ask_rules(tmp_path, [command], allow=["Bash(git commit *)"])

    assert rows == [("RULE", command, command, "allow: Bash(git commit *)")]


def test_commands_a_backslash_escaped_operator_does_not_split(tmp_path):
    command = r"echo a \&\& git push"
    _, rows = ask_rules(tmp_path, [command])

    assert answers(rows) == ["READ-ONLY"]


# The file and the exit codes

def test_commands_empty_lines_and_comments_are_skipped(tmp_path):
    _, rows = ask_rules(tmp_path, ["# a note", "", "   ", "  ls  ", "  # another", "git push"])

    assert rows == [("READ-ONLY", "ls", "ls", "-"), ("NO RULE", "git push", "git push", "-")]


def test_commands_a_file_of_notes_only_gives_no_line_and_exit_0(tmp_path):
    done, rows = ask_rules(tmp_path, ["# a note", ""])

    assert (rows, done.returncode) == ([], 0)


def test_commands_exit_0_for_rule_and_read_only_and_1_for_anything_else(tmp_path):
    allow = ["Bash(git status*)"]
    assert ask_rules(tmp_path, ["git status", "ls"], allow=allow)[0].returncode == 0
    for bad in ("git push", "git status > x", "gh pr merge 1"):
        done, _ = ask_rules(tmp_path, ["git status", bad], allow=allow, deny=["Bash(gh pr merge*)"])
        assert done.returncode == 1


def test_commands_a_missing_commands_file_exits_2(tmp_path):
    done = run(settings(tmp_path), "--commands", tmp_path / "none.txt")

    assert done.returncode == 2 and done.stdout == ""
    assert "none.txt" in done.stderr


def test_commands_a_settings_file_it_cannot_read_exits_2(tmp_path):
    done = run(tmp_path / "none.json", "--commands", commands_file(tmp_path, ["ls"]))

    assert done.returncode == 2 and done.stdout == ""


def test_commands_a_commands_file_that_is_not_text_exits_2(tmp_path):
    bad = tmp_path / "bad.txt"
    bad.write_bytes(b"\xff\xfe\x00")
    done = run(settings(tmp_path), "--commands", bad)

    assert done.returncode == 2 and done.stdout == ""


def test_commands_without_a_settings_file_is_a_usage_error(tmp_path):
    done = run("--commands", commands_file(tmp_path, ["ls"]))

    assert done.returncode == 2 and done.stdout == ""


def test_commands_with_profiles_is_a_usage_error(tmp_path):
    base = settings(tmp_path, name="base.json")
    prof = profiles_file(tmp_path, {"p": {"allow": []}})
    done = run(base, "--commands", commands_file(tmp_path, ["ls"]), "--profiles", prof, "--base", base)

    assert done.returncode == 2 and done.stdout == ""


def test_commands_the_checks_do_not_run(tmp_path):
    path = settings(tmp_path, allow=["Bash(*foo)", "Bash(ls *)", "Bash(ls *)", "Write(a)"])
    done = run(path, "--commands", commands_file(tmp_path, ["ls"]))

    assert done.returncode == 0
    assert [line.split("\t")[0] for line in done.stdout.splitlines()] == ["RULE"]


def test_commands_the_limit_is_said_once_on_stderr(tmp_path):
    done, _ = ask_rules(tmp_path, ["ls"])

    assert done.stderr.count("REFUSED is certain") == 1
    assert "RULE and READ-ONLY" in done.stderr


def test_commands_a_control_character_in_a_command_cannot_forge_a_line(tmp_path):
    done, rows = ask_rules(tmp_path, ["echo a\tb\x1b[31m\rc"])

    assert len(rows) == 1 and len(rows[0]) == 4
    assert "\r" not in done.stdout and "\x1b" not in done.stdout
    assert done.stdout.count("\n") == 1


def test_commands_it_writes_no_file(tmp_path):
    path = settings(tmp_path, allow=["Bash(ls *)"])
    cmds = commands_file(tmp_path, ["ls", "git push"])
    before = {p.name: p.read_bytes() for p in tmp_path.iterdir()}
    run(path, "--commands", cmds)

    assert {p.name: p.read_bytes() for p in tmp_path.iterdir()} == before


def test_commands_a_deny_with_an_escaped_star_is_a_literal_star_and_never_a_sure_refusal(tmp_path):
    # F3 of the review of PR 503: the host's reading of `\*` is not documented, so a match is UNSURE
    deny = ["Bash(git push\\*)"]
    _, rows = ask_rules(tmp_path, ["git push", "git pushed", "git push*"], allow=["Bash(git push*)"], deny=deny)

    assert rows[0][0] == "RULE" and rows[1][0] == "RULE"
    assert rows[2] == ("UNSURE", "git push*", "git push*", "deny: Bash(git push\\\\*)")  # a backslash is doubled in the output


# F1 of the review of PR 503: a quote left open must not swallow the rest of the chain

@pytest.mark.parametrize("command", [
    "echo it's done && gh pr merge 12",
    'echo "a && gh pr merge 12',
    "echo 'a && gh pr merge 12",
    "echo $'it\\'s && gh pr merge 12",
])
def test_commands_f1_a_quote_that_is_never_closed_makes_the_command_unsure(tmp_path, command):
    done, rows = ask_rules(tmp_path, [command], allow=["Bash(git status*)"], deny=["Bash(gh pr merge*)"])

    assert answers(rows) == ["UNSURE"]
    assert done.returncode == 1


def test_commands_f1_near_miss_an_ansi_c_quote_with_an_escaped_quote_is_read_whole(tmp_path):
    _, rows = ask_rules(tmp_path, ["echo $'it\\'s' && gh pr merge 12", "echo $'it\\'s' && git status",
                                   "echo \"it's\" && gh pr merge 12"],
                        allow=["Bash(git status*)"], deny=["Bash(gh pr merge*)"])

    assert [(r[0], r[2]) for r in rows] == [("REFUSED", "gh pr merge 12"), ("RULE", "git status"),
                                            ("REFUSED", "gh pr merge 12")]


def test_commands_f1_a_refused_part_still_beats_the_unclosed_quote(tmp_path):
    _, rows = ask_rules(tmp_path, ["gh pr merge 12 && echo it's"], deny=["Bash(gh pr merge*)"])

    assert answers(rows) == ["REFUSED"]


# N1 and N2 of the re-check of PR 503

def test_commands_n1_a_double_dollar_is_one_token_and_not_the_start_of_an_ansi_c_quote(tmp_path):
    # Bash runs the middle command: $$ is the process id and 'a\' is a plain single-quoted word
    _, rows = ask_rules(tmp_path, ["echo $$'a\\' && gh pr merge 12 && echo 'b\\'",
                                   "echo $$ && git status", 'echo "$$" && gh pr merge 12'],
                        allow=["Bash(git status*)"], deny=["Bash(gh pr merge*)"])

    assert [(r[0], r[2]) for r in rows] == [("REFUSED", "gh pr merge 12"), ("RULE", "git status"),
                                            ("REFUSED", "gh pr merge 12")]


def test_commands_n2_a_brace_expansion_inside_double_quotes_makes_the_command_unsure(tmp_path):
    # a double quote inside "${...}" ends the string for the script and not for Bash
    command = "echo \"${x:-\"'\"}\" && gh pr merge 12 && echo \"${x:-\"'\"}\""
    done, rows = ask_rules(tmp_path, [command], allow=["Bash(git status*)"], deny=["Bash(gh pr merge*)"])

    assert answers(rows) == ["UNSURE"]
    assert done.returncode == 1


@pytest.mark.parametrize("command", [
    'echo "$HOME" && git status',
    "echo '${x}' && git status",
    "echo ${x} && git status",
    'echo "a{b}" && git status',
])
def test_commands_n2_near_miss_other_expansions_and_quotes_are_judged_as_before(tmp_path, command):
    _, rows = ask_rules(tmp_path, [command], allow=["Bash(git status*)"], deny=["Bash(gh pr merge*)"])

    assert (rows[0][0], rows[0][2]) == ("RULE", "git status")


# F2 of the review of PR 503: a deny or an ask with a glob in the tool's name is read

@pytest.mark.parametrize("rule", ["*", "Ba*", "Bash*", "*ash(git status*)", "Ba*(git status*)", "Ba*(git status:*)"])
def test_commands_f2_a_deny_with_a_glob_in_the_tool_name_refuses(tmp_path, rule):
    done, rows = ask_rules(tmp_path, ["git status"], allow=["Bash(git status*)"], deny=[rule])

    assert rows == [("REFUSED", "git status", "git status", f"deny: {rule}")]
    assert done.returncode == 1


def test_commands_f2_an_ask_with_a_glob_in_the_tool_name_refuses(tmp_path):
    _, rows = ask_rules(tmp_path, ["git status"], allow=["Bash(git status*)"], ask=["Ba*(git *)"])

    assert answers(rows) == ["REFUSED"]


@pytest.mark.parametrize("rule", ["Re*", "mcp__x__*", "Ba*(git push*)", "Edit*", "Ba*(npm *)"])
def test_commands_f2_near_miss_a_glob_that_names_another_tool_or_command_refuses_nothing(tmp_path, rule):
    _, rows = ask_rules(tmp_path, ["git status"], allow=["Bash(git status*)"], deny=[rule])

    assert answers(rows) == ["RULE"]


def test_commands_f2_near_miss_an_allow_with_a_glob_in_the_tool_name_is_skipped(tmp_path):
    _, rows = ask_rules(tmp_path, ["git status"], allow=["Ba*(git status*)", "*"])

    assert answers(rows) == ["NO RULE"]


# F6 of the review of PR 503: an empty --commands is still --commands

def test_commands_f6_an_empty_path_is_a_file_it_cannot_read(tmp_path):
    done = run(settings(tmp_path, allow=["Bash(*foo)"]), "--commands", "")

    assert done.returncode == 2 and done.stdout == ""


# F9 of the review of PR 503: check 5 reads a backslash path too

def test_check5_f9_a_builder_state_path_with_a_backslash_is_a_note(tmp_path):
    _, found = lint(tmp_path, allow=["Edit(builder-state\\\\x.md)"])

    assert [f[0] for f in kinds(found, 5)] == ["NOTE"]


# The commands that the rule texts prescribe to every builder (#192)

FIXTURES = ROOT / "tests" / "fixtures"
BUILDERS = TEMPLATES / "builders.settings.example.json"


def prescribed(name):
    return [ln.strip() for ln in (FIXTURES / name).read_text(encoding="utf-8").splitlines()
            if ln.strip() and not ln.lstrip().startswith("#")]


def test_the_prescribed_commands_have_only_rule_and_read_only_against_the_builders_template():
    done = run(BUILDERS, "--commands", FIXTURES / "builder_prescribed_commands.txt")
    rows = [tuple(line.split("\t")) for line in done.stdout.splitlines()]

    assert [r[1] for r in rows] == prescribed("builder_prescribed_commands.txt")
    assert [(r[0], r[1]) for r in rows if r[0] not in ("RULE", "READ-ONLY")] == []
    assert done.returncode == 0


def test_the_commands_left_to_a_project_have_no_rule_in_the_builders_template():
    done = run(BUILDERS, "--commands", FIXTURES / "builder_project_commands.txt")
    rows = [tuple(line.split("\t")) for line in done.stdout.splitlines()]

    assert [r[1] for r in rows] == prescribed("builder_project_commands.txt")
    assert {r[0] for r in rows} == {"NO RULE"}
    assert done.returncode == 1


def test_the_builders_template_holds_the_two_exact_rules_for_bringing_main_in():
    allow = json.loads(BUILDERS.read_text(encoding="utf-8"))["permissions"]["allow"]

    assert allow.count("Bash(git fetch origin)") == 1
    assert allow.count("Bash(git merge origin/main)") == 1


def test_the_prescribed_list_would_catch_a_missing_rule(tmp_path):
    allow = [r for r in json.loads(BUILDERS.read_text(encoding="utf-8"))["permissions"]["allow"]
             if r != "Bash(git merge origin/main)"]
    done = run(settings(tmp_path, allow=allow), "--commands", FIXTURES / "builder_prescribed_commands.txt")
    rows = [tuple(line.split("\t")) for line in done.stdout.splitlines()]

    assert [(r[0], r[1]) for r in rows if r[0] == "NO RULE"] == [("NO RULE", "git merge origin/main")]
    assert done.returncode == 1
