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


def test_f1_check2_a_deny_still_covers_a_compound_allow(tmp_path):
    _, found = lint(tmp_path, allow=["Bash(cd build && make)", "Bash(find . -delete)"],
                    deny=["Bash(cd *)", "Bash(find *)"])

    assert kinds(found, 2) == [("FAULT", "allow", "Bash(cd build && make)", "deny: Bash(cd *)"),
                               ("FAULT", "allow", "Bash(find . -delete)", "deny: Bash(find *)")]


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

    assert done.returncode == 0 and done.stdout == ""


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
    for sev, _, lst, check, rule, _ in found:
        assert sev == "NOTE" and lst == "deny"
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
