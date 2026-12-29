"""Regression tests for hooks/git-guardrails/block-dangerous-git.sh.

Each case feeds the hook the JSON Claude Code sends to a PreToolUse hook and
checks the exit code: 2 = blocked, 0 = allowed. Every bypass found in real use
is pinned here (2026-10-12: `git -C <path> ...` and commands containing quotes
both slipped past the original literal-string match).
"""
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pytest

HOOK = Path(__file__).resolve().parent.parent / "hooks" / "git-guardrails" / "block-dangerous-git.sh"

GIT_ENV = {
    "GIT_AUTHOR_NAME": "t",
    "GIT_AUTHOR_EMAIL": "t@example.com",
    "GIT_COMMITTER_NAME": "t",
    "GIT_COMMITTER_EMAIL": "t@example.com",
}


def find_bash():
    """Git Bash on Windows (never System32's WSL launcher), plain bash elsewhere."""
    if sys.platform == "win32":
        git = shutil.which("git")
        if git:
            for parent in Path(git).resolve().parents:
                candidate = parent / "bin" / "bash.exe"
                if candidate.exists():
                    return str(candidate)
        pytest.skip("Git Bash not found")
    return shutil.which("bash") or pytest.skip("bash not found")


BASH = find_bash()


def run_hook(command, project_dir=None, tool="Bash", hook_cwd=None):
    body = {
        "hook_event_name": "PreToolUse",
        "tool_name": tool,
        "tool_input": {"command": command, "description": "test"},
    }
    if hook_cwd is not None:
        # the real key order: session fields and the top-level cwd come before tool_input
        body = {"session_id": "s", "transcript_path": "t.jsonl", "cwd": str(hook_cwd), **body}
    return run_payload(json.dumps(body), project_dir)


def run_payload(payload, project_dir=None):
    env = {**os.environ, **GIT_ENV}
    if project_dir is not None:
        env["CLAUDE_PROJECT_DIR"] = str(project_dir)
    else:
        env.pop("CLAUDE_PROJECT_DIR", None)
    return subprocess.run(
        [BASH, str(HOOK)], input=payload.encode("utf-8"), capture_output=True,
        env=env, cwd=str(project_dir) if project_dir else None, timeout=30,
    )


def git(root, *args):
    subprocess.run(["git", *args], cwd=root, check=True, capture_output=True,
                   env={**os.environ, **GIT_ENV})


def make_repo(path, branch):
    path.mkdir(parents=True)
    git(path, "init", "-q")
    git(path, "checkout", "-q", "-b", branch)
    git(path, "commit", "-q", "--allow-empty", "-m", "init")
    return path


GH_SHIM = """#!/bin/bash
d="$(dirname "$0")"
head=""; state=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --head) head="$2"; shift ;;
    --state) state="$2"; shift ;;
  esac
  shift
done
if [[ -f "$d/mode" ]]; then
  case "$(cat "$d/mode")" in
    fail) echo "gh: boom" >&2; exit 1 ;;
    missing) echo "gh: command not found" >&2; exit 127 ;;
    hang) exec sleep 60 ;;
  esac
fi
echo "$head" >> "$d/calls"
if [[ -f "$d/pr.$head.$state" ]]; then cat "$d/pr.$head.$state"; else echo '[]'; fi
"""


@pytest.fixture(autouse=True)
def gh(tmp_path, monkeypatch):
    shim_dir = tmp_path / "gh-shim"
    shim_dir.mkdir()
    shim = shim_dir / "gh"
    shim.write_bytes(GH_SHIM.encode("utf-8"))
    shim.chmod(0o755)
    monkeypatch.setenv("PATH", f"{shim_dir}{os.pathsep}{os.environ['PATH']}")
    return shim_dir


def set_pr(shim_dir, branch, oid, state="merged"):
    (shim_dir / f"pr.{branch}.{state}").write_text(json.dumps([{"headRefOid": oid}]))


def tip(repo, branch):
    return subprocess.run(["git", "rev-parse", f"refs/heads/{branch}"], cwd=repo, check=True,
                          capture_output=True, text=True).stdout.strip()


@pytest.fixture
def on_main(tmp_path):
    return make_repo(tmp_path / "on-main", "main")


@pytest.fixture
def on_feature(tmp_path):
    return make_repo(tmp_path / "on-feature", "my-feature")


# --- always blocked, whatever is checked out ---------------------------------

@pytest.mark.parametrize("command", [
    # explicit push to main/master
    "git push origin main",
    "git push origin master",
    "git push --dry-run origin main",
    "git push origin HEAD:main",
    "git push origin :main",
    "git push origin +main",
    "git push origin feature:main",
    "git push origin refs/heads/main",
    "git push -u origin main",
    'git push origin "main"',
    "git push origin 'master'",
    # blanket-blocked destructive commands
    "git reset --hard",
    "git reset --hard HEAD~1",
    "git reset HEAD~1 --hard",
    "git clean -f",
    "git clean -fd",
    "git clean -fdn",
    "git clean -df",
    "git clean -xdf",
    "git clean --force",
    "git branch -D old-branch",
    "git checkout .",
    "git checkout -- .",
    "git restore .",
    "git restore --staged --worktree .",
    # global options between `git` and the subcommand (the 2026-10-12 bypass)
    "git -C /some/repo push origin main",
    'git -C "C:/Users/me/My Repo" push --dry-run origin main',
    "git -C 'C:/Users/me/My Repo' clean -fdn",
    "git -c user.name=x reset --hard",
    "git --git-dir=/r/.git --work-tree=/r clean -fd",
    "git --no-pager -C /r branch -D gone",
    "git -C /a -C b push origin main",
    # other spellings of the binary
    "git.exe push origin main",
    "/usr/bin/git push origin main",
    # dangerous command in a later segment
    "cd /some/repo && git push origin main",
    "git status; git reset --hard",
    "git fetch origin || git clean -fd",
    "echo ok | git push origin main",
    # a quoted argument earlier in the command must not hide what follows
    'git commit -m "wip" && git push origin main',
    'echo "done" ; git reset --hard',
    # regressions caught in review of the first rewrite
    "git push origin main # git push",
    "git push origin main & git push origin feat",
    "git checkout ./",
    "git restore ./",
    "(git checkout .)",
    "git restore . # --staged",
    "git restore . & echo --staged",
    # a switch to main earlier in the same command, then a bare push
    "git checkout main && git push",
    "git switch main && git merge feat && git push",
    "git checkout main; git push origin",
    "git checkout main && git merge feat && git push origin HEAD",
    "git checkout main && git push -u origin HEAD",
    "git checkout main 2>&1 && git push",
    "git checkout main -q && git push",
    "(git checkout main && git merge feat && git push)",
    # a create after the switch no longer clears it (owner's ruling on #135, F15)
    "git checkout main && git pull && git switch -c next && git push",
    # a line continuation must not separate a push from its refspec
    "git push --force-with-lease \\\n  origin main",
    "git push --force-with-lease `\n  origin main",
    "git reset \\\n  --hard",
    # quotes, backticks and parentheses around the command
    "git submodule foreach 'git checkout .'",
    "bash -lc 'cd repo && git restore .'",
    "`git checkout .`",
    "(cd /some/repo && git push origin main)",
    "echo $(git push origin main)",
    "bash -c 'git push origin main'",
    # a redirection must not split a push from its refspec or shield a token
    "git push 2>&1 origin HEAD:main",
    "git push &>/dev/null origin main",
    "git push >| /dev/null origin main",
    "git push>/dev/null origin main",
    "git clean -fd>/dev/null",
    "git reset --hard>/dev/null",
    "git branch -D>/dev/null feature",
    "git checkout .>/dev/null",
    "git restore .>log",
    "git clean -f\\d",
    # other spellings of the whole-tree pathspec
    "git checkout ./.",
    "git checkout ././",
    "git checkout ./*",
    "git checkout ..",
    "git restore ./.",
    # extra whitespace
    "git  push   origin    main",
    "git\tpush origin main",
    # a comment never clears a block
    "git push origin my-feature # not main",
    # an empty command does nothing, so refusing it costs nothing
    "",
])
def test_blocked(command, on_feature):
    result = run_hook(command, project_dir=on_feature)
    assert result.returncode == 2, result.stderr.decode()
    assert b"BLOCKED" in result.stderr


@pytest.mark.parametrize("command", [
    "git push origin main",
    "git -C C:/repo clean -fd",
    "git reset --hard; Write-Output done",
])
def test_blocked_from_the_powershell_tool(command, on_feature):
    result = run_hook(command, project_dir=on_feature, tool="PowerShell")
    assert result.returncode == 2, result.stderr.decode()


# --- always allowed -----------------------------------------------------------

@pytest.mark.parametrize("command", [
    "git status",
    "git push origin my-feature",
    "git push -u origin my-feature",
    "git push origin --delete my-feature",
    "git -C /some/repo push origin my-feature",
    "git push origin maintenance",          # contains "main" but is not main
    "git push origin fix/main-menu",
    "git clean -n",                          # dry run without force
    "git clean -dn",
    "git reset --soft HEAD~1",
    "git reset HEAD file.txt",
    "git branch -d merged-branch",          # safe delete: refuses if unmerged
    "git checkout main",
    "git checkout -b new-branch",
    "git restore file.txt",
    "git restore --staged .",               # unstage only
    "git log --oneline main",
    "git diff main...HEAD",
    "git merge --ff-only origin/main",
    "git fetch origin main",
    "gh pr merge 12 --merge",
    "git checkout .gitignore",
    "git push origin my-feature 2>&1",
    "git push origin my-feature > push.log 2>&1",
    "git push 2>&1 origin my-feature",
    "git status > main",                     # a file named main, not a push
    "git checkout src\\.gitignore",
    "git push origin my-feature # ready for review",
    "git push -u origin HEAD",               # on a feature branch
    "(git fetch && git push)",               # on a feature branch
    "git checkout main && git pull && git checkout -b next && git push -u origin next",
    "ls -la",
    "echo git is great",
])
def test_allowed(command, on_feature):
    result = run_hook(command, project_dir=on_feature)
    assert result.returncode == 0, result.stderr.decode()


# --- harmless scripts the odd-syntax reader must not take for one command (#295, N1) ---
# A comment, or the plain word that opens a case pattern, inside a substitution
# must not stop the split of what follows it. The two prefixes below are the two
# triggers; each body is two harmless lines that pass alone.

N1_PREFIXES = {
    "word-case": "n=$(grep -c case a.txt)",
    "comment-in-substitution": "files=$(\n  # list the files\n  ls src\n)",
}
N1_BODIES = [
    "git checkout feature/x\ngit add .",
    "git restore --staged a.txt\ngit add .",
    "git branch -d old\ngit push -u origin feature/x",
    "git fetch origin main\ngit push origin feature/x",
    "git clean -n\nrm -f a.txt",
    "git push origin feature/x\ngit fetch origin main",
    "git checkout -b feature\ngit add .",
]


@pytest.mark.parametrize("folder", ["on_feature", "on_main"])
@pytest.mark.parametrize("tool", ["Bash", "PowerShell"])
@pytest.mark.parametrize("body", N1_BODIES, ids=[f"body{i + 1}" for i in range(len(N1_BODIES))])
@pytest.mark.parametrize("prefix", list(N1_PREFIXES))
def test_harmless_script_after_a_substitution_passes(prefix, body, tool, folder, request):
    project = request.getfixturevalue(folder)
    result = run_hook(N1_PREFIXES[prefix] + "\n" + body, project_dir=project, tool=tool)
    assert result.returncode == 0, result.stderr.decode()


COMMIT_WITH_A_NUMBER = [
    'git commit -m "fix(hook): the comment rule (#295)"',
    'git commit -m "$(cat <<\'EOF\'\nfix(hook): the comment rule (#295)\n\nBody text.\nEOF\n)"\ngit push -u origin feature/x',
    'git commit -m "fix: one (#295)" && git push -u origin feature/x',
]


@pytest.mark.parametrize("folder", ["on_feature", "on_main"])
@pytest.mark.parametrize("command", COMMIT_WITH_A_NUMBER, ids=["plain", "heredoc", "chained"])
def test_a_commit_message_with_a_number_in_brackets_passes(command, folder, request):
    project = request.getfixturevalue(folder)
    result = run_hook(command, project_dir=project)
    assert result.returncode == 0, result.stderr.decode()


@pytest.mark.parametrize("command", [
    # a comment inside a substitution ends where its line ends, so what follows is read
    "echo $(ls # note\n)\ngit push origin main",
    "n=$(\n  # note\n  git push origin main\n)",
    "echo $(true # note\n) && git reset --hard",
    # a comment sign at the start of a command in a bracket still starts a comment
    "(echo a # note\n)\ngit push origin master",
    # the word case after a command word is text, so a real push after it is read
    "n=$(grep -c case a.txt)\ngit push origin main",
    "n=$(grep -c case a.txt) && git reset --hard",
    # a bracket within a sentence holds text, so its hash sign hides nothing
    "echo item (#1) && git push origin main",
])
def test_the_narrower_comment_rule_still_reads_a_hidden_push(command, on_feature):
    result = run_hook(command, project_dir=on_feature)
    assert result.returncode == 2, result.stderr.decode()
    assert b"BLOCKED" in result.stderr


# The review pass at a40c0e1 (#295, R1 and R3): a comment inside backticks ends at
# the closing backtick, and a case pattern after a condition or loop word is a
# real case pattern. In each, a guarded command loses its arguments if the
# narrowed rules read the text the wrong way round.
@pytest.mark.parametrize("command", [
    "a=`true # x`; git reset `echo HEAD; true` --hard",
    "a=`true # x`; git push origin `echo feature; true` main",
    "git reset $(if case x in x) true;; esac; then echo HEAD; fi) --hard",
    "git reset $(while case x in x) false;; esac; do :; done; echo HEAD) --hard",
    "git reset $(until case x in x) true;; esac; do :; done; echo HEAD) --hard",
    # an escaped backtick inside backticks does not close them, so it does not end the comment
    "git reset `true # \\` ; echo HEAD` --hard",
    "git push origin `true # \\` ; echo feature` main",
], ids=["r1-reset", "r1-push", "r3-if", "r3-while", "r3-until", "r1-escaped-reset", "r1-escaped-push"])
@pytest.mark.parametrize("folder", ["on_feature", "on_main"])
def test_a_comment_in_backticks_and_a_case_after_a_condition_word_hide_nothing(command, folder, request):
    project = request.getfixturevalue(folder)
    result = run_hook(command, project_dir=project)
    assert result.returncode == 2, result.stderr.decode()
    assert b"BLOCKED" in result.stderr


# The last re-check (#295, N1 to N3): the new cut of a command at its separators
# lost what the cut of `main` caught, in three classes. The hook now reads the
# old cut beside the new one. Each refuse case passed through the hook of
# eca8c2b before this change.
OLD_CUT_REFUSED = [
    # a remark in brackets, with a semicolon in it, in a comment inside a substitution
    ("n1a", "Bash", 'git reset $(true # (a; b)\necho HEAD) --hard'),
    ("n1b", "Bash", 'git push origin $(true # (a; b)\necho feature) main'),
    ("n1c", "Bash", 'git reset $(echo HEAD # (a; b)\n) --hard'),
    ("n1d", "PowerShell", 'git reset $(echo HEAD # (a; b)\n) --hard'),
    ("n1e", "Bash", 'git clean $(true # (a; b)\necho .) -fd'),
    # apostrophes in a comment inside backticks, with an escaped one later
    ("n2a", "Bash", "a=`true # it's; don't`; echo it\\'s; git reset `echo HEAD; true` --hard"),
    # a number sign after a blank inside an expansion in braces
    ("n3a", "Bash", 'git reset $(echo ${x/ #/(a;b)}; echo HEAD) --hard'),
    # input duplication in the second text: the shell refuses this command
    ("dup-bash", "Bash", "x <& git reset --hard"),
    ("dup-ps", "PowerShell", "x <& git reset --hard"),
]


@pytest.mark.parametrize("folder", ["on_feature", "on_main"])
@pytest.mark.parametrize("case", OLD_CUT_REFUSED, ids=[c[0] for c in OLD_CUT_REFUSED])
def test_what_the_old_cut_refuses_stays_refused(case, folder, request):
    _, tool, command = case
    project = request.getfixturevalue(folder)
    result = run_hook(command, project_dir=project, tool=tool)
    assert result.returncode == 2, result.stderr.decode()
    assert b"BLOCKED" in result.stderr


@pytest.mark.parametrize("folder", ["on_feature", "on_main"])
@pytest.mark.parametrize("command", [
    "git reset $(true # (a b)\necho HEAD) --hard",
    "git reset $(true # a; b\necho HEAD) --hard",
    "x=$(true # (a; b)\necho HEAD)\ngit reset --hard",
    "x=$(ls # (a; b)\n); git reset --hard $x",
    "a=`true # it's; don't`; git reset `echo HEAD; true` --hard",
    "x=$(echo ${x/ #/(a;b)})\ngit reset --hard",
])
def test_the_controls_of_the_old_cut_stay_refused(command, folder, request):
    project = request.getfixturevalue(folder)
    result = run_hook(command, project_dir=project)
    assert result.returncode == 2, result.stderr.decode()
    assert b"BLOCKED" in result.stderr


@pytest.mark.parametrize("folder", ["on_feature", "on_main"])
@pytest.mark.parametrize("command", [
    "x=$(if grep -q case f; then echo a; fi)\ngit status",
    'echo "if case (done)"; git checkout feature/x',
    "n=$(while read l; do echo $l; done < f)\ngit add .",
    "n=`ls # it \\\n`\ngit checkout feature/x",
])
def test_harmless_scripts_beside_the_old_cut_still_pass(command, folder, request):
    project = request.getfixturevalue(folder)
    result = run_hook(command, project_dir=project)
    assert result.returncode == 0, result.stderr.decode()


# The repair of S1 (#295, the re-check at 152f9cd): a switch to `main` that only an
# old piece shows must be known before a later push, and a push that only an old
# piece shows must be judged after an earlier switch. So the pieces that only the
# old cut gives are read before the pieces of the new cut, and once more after
# them. Each S1 case passed through the hook of 152f9cd on a feature branch.
S1_SWITCH_THEN_PUSH = [
    ("s1-checkout-newline", "Bash", "git checkout $(true # (a; b)\n) main\ngit push"),
    ("s1-switch-newline", "Bash", "git switch $(true # (a; b)\n) main\ngit push"),
    ("s1-checkout-semicolon", "Bash", "git checkout $(true # (a; b)\n) main; git push"),
    ("s1-push-origin", "Bash", "git checkout $(true # (a; b)\n) main\ngit push origin"),
    ("s1-powershell", "PowerShell", "git checkout $(true # (a; b)\n) main\ngit push"),
    ("s1-braces", "Bash", "git checkout $(echo ${x/ #/(a;b)}; echo -q) main; git push"),
    ("s1-backticks", "Bash",
     "a=`true # it's; don't`; echo it\\'s; git checkout `echo -q; true` main; git push"),
]

# The mirror: a plain switch, then a push that only an old piece shows. Reading the
# old pieces only first lets rows with backticks pass on a feature branch.
S1_MIRROR = [
    ("mirror-c-option", "Bash",
     "a=`true # it's; don't`; echo it\\'s; git checkout main; git -c user.name=`echo q; true` push"),
    ("mirror-C-option", "Bash",
     "a=`true # it's; don't`; echo it\\'s; git switch main; git -C `echo .; true` push"),
    ("mirror-c-other", "Bash",
     "a=`true # it's; don't`; echo it\\'s; git checkout main; git -c x=`echo q; true` push"),
    ("mirror-comment", "Bash", "git checkout main; git -c x=$(true # (a; b)\n) push"),
    ("mirror-comment-ps", "PowerShell", "git checkout main; git -c x=$(true # (a; b)\n) push"),
    ("mirror-braces", "Bash", "git checkout main; git -c x=$(echo ${x/ #/(a;b)}; echo q) push"),
]


@pytest.mark.parametrize("folder", ["on_feature", "on_main"])
@pytest.mark.parametrize("case", S1_SWITCH_THEN_PUSH + S1_MIRROR,
                         ids=[c[0] for c in S1_SWITCH_THEN_PUSH + S1_MIRROR])
def test_a_switch_and_a_push_that_only_an_old_piece_shows_are_refused(case, folder, request):
    _, tool, command = case
    project = request.getfixturevalue(folder)
    result = run_hook(command, project_dir=project, tool=tool)
    assert result.returncode == 2, result.stderr.decode()
    assert b"BLOCKED" in result.stderr


@pytest.mark.parametrize("command", [
    # a push, then a plain switch to main: the push was judged before the switch
    "git push\ngit checkout main",
    # a switch to another branch in the odd syntax, then a push
    "git checkout $(true # (a; b)\n) feature/x\ngit push",
])
def test_a_push_before_a_plain_switch_and_a_switch_elsewhere_still_pass(command, on_feature):
    result = run_hook(command, project_dir=on_feature)
    assert result.returncode == 0, result.stderr.decode()


# One of the five known differences from `main`, named as limits in the documents:
# the old pieces are read first, so a push followed by a switch to `main` in that
# syntax is refused where `main` passes it on a feature branch.
@pytest.mark.parametrize("folder", ["on_feature", "on_main"])
def test_a_push_then_a_switch_to_main_in_an_old_piece_is_refused(folder, request):
    project = request.getfixturevalue(folder)
    result = run_hook("git push\ngit checkout $(true # (a; b)\n) main", project_dir=project)
    assert result.returncode == 2, result.stderr.decode()
    assert b"BLOCKED" in result.stderr


def test_branch_name_in_another_segment_does_not_block(on_feature):
    result = run_hook("git push origin my-feature && echo main", project_dir=on_feature)
    assert result.returncode == 0, result.stderr.decode()


# --- bare push falls back to the checked-out branch ---------------------------

@pytest.mark.parametrize("command", [
    "git push", "git push origin", "git push -u origin",
    "git push origin HEAD", "git push -u origin @",
    "(git fetch && git push)", "bash -c 'git push'",
    "git push # to origin my-feature",
    "git push -u origin HEAD > push.log",    # the log file is not a refspec
])
def test_bare_push_blocked_on_main(command, on_main):
    result = run_hook(command, project_dir=on_main)
    assert result.returncode == 2, result.stderr.decode()
    assert b"current checked-out branch is 'main'" in result.stderr


@pytest.mark.parametrize("command", ["git push", "git push origin", "git push -u origin"])
def test_bare_push_allowed_on_feature(command, on_feature):
    assert run_hook(command, project_dir=on_feature).returncode == 0


def test_bare_push_uses_the_dash_C_repo_not_the_session_repo(on_main, on_feature):
    # session sits in a feature-branch repo, but the push targets a repo on main
    result = run_hook(f'git -C "{on_main.as_posix()}" push', project_dir=on_feature)
    assert result.returncode == 2, result.stderr.decode()
    # and the reverse: session on main, push targets a feature-branch repo
    result = run_hook(f'git -C "{on_feature.as_posix()}" push', project_dir=on_main)
    assert result.returncode == 0, result.stderr.decode()


@pytest.fixture
def worktree_on_feature(on_main):
    wt = on_main.parent / "wt-feature"
    git(on_main, "worktree", "add", "-q", "-b", "wt-branch", str(wt))
    return wt


PLAIN_PUSHES = [
    "git push",
    "git push -u",
    "git push --set-upstream",
    "git push origin",
    "git push -u origin",
    "git push --set-upstream origin",
    "git push upstream",
    "git push my-remote.v2_x",
    "  git push   origin  ",
]


@pytest.mark.parametrize("tool", ["Bash", "PowerShell"])
@pytest.mark.parametrize("command", PLAIN_PUSHES)
def test_plain_push_from_a_worktree_on_a_feature_branch_passes(command, tool, on_main, worktree_on_feature):
    # CLAUDE_PROJECT_DIR names the main checkout (on main); the hook input's
    # cwd names the worktree, whose branch is the one that gets pushed.
    result = run_hook(command, project_dir=on_main, hook_cwd=worktree_on_feature, tool=tool)
    assert result.returncode == 0, result.stderr.decode()


@pytest.mark.parametrize("command", ["git push", "git push -u origin"])
def test_bare_push_from_a_worktree_on_main_blocks(command, on_main, tmp_path):
    other_main = make_repo(tmp_path / "wt-on-main", "main")
    result = run_hook(command, project_dir=on_main, hook_cwd=other_main)
    assert result.returncode == 2, result.stderr.decode()
    assert b"current checked-out branch is 'main'" in result.stderr
    # and the cwd, not the project dir, decides when the project dir is on a feature branch
    feature_project = make_repo(tmp_path / "project-on-feature", "my-feature")
    result = run_hook(command, project_dir=feature_project, hook_cwd=other_main)
    assert result.returncode == 2, result.stderr.decode()


def test_bare_push_in_the_main_checkout_still_blocks_with_its_cwd(on_main):
    result = run_hook("git push", project_dir=on_main, hook_cwd=on_main)
    assert result.returncode == 2, result.stderr.decode()
    assert b"current checked-out branch is 'main'" in result.stderr


def test_bare_push_without_a_cwd_field_reads_the_project_dir(on_main, on_feature):
    assert run_hook("git push", project_dir=on_main).returncode == 2
    assert run_hook("git push", project_dir=on_feature).returncode == 0


@pytest.mark.parametrize("hook_cwd", ["", "/no/such/folder"])
def test_bare_push_with_an_empty_or_unusable_cwd_falls_through_to_the_project_dir(hook_cwd, on_main, on_feature):
    assert run_hook("git push", project_dir=on_main, hook_cwd=hook_cwd).returncode == 2
    assert run_hook("git push", project_dir=on_feature, hook_cwd=hook_cwd).returncode == 0


def test_dash_C_path_still_wins_over_the_cwd(on_main, on_feature, worktree_on_feature):
    result = run_hook(f'git -C "{on_main.as_posix()}" push', project_dir=on_feature, hook_cwd=worktree_on_feature)
    assert result.returncode == 2, result.stderr.decode()


def test_explicit_main_target_still_blocks_from_a_feature_worktree(on_main, worktree_on_feature):
    result = run_hook("git push origin main", project_dir=on_main, hook_cwd=worktree_on_feature)
    assert result.returncode == 2, result.stderr.decode()


def test_switch_to_main_still_blocks_a_bare_push_from_a_feature_worktree(on_main, worktree_on_feature):
    result = run_hook("git checkout main && git push", project_dir=on_main, hook_cwd=worktree_on_feature)
    assert result.returncode == 2, result.stderr.decode()


NOT_A_PLAIN_PUSH = [
    # F7: another way to run in a different folder
    "Start-Process -WorkingDirectory {main} -Wait -NoNewWindow pwsh -ArgumentList '-c','git push'",
    "pwsh -wd {main} -c 'git push'",
    "pwsh -WorkingDirectory {main} -Command 'git push'",
    "$ExecutionContext.SessionState.Path.SetLocation('{main}'); git push",
    "find . -maxdepth 0 -execdir git push \\;",
    # F8: a cd spelled so that no word list finds it
    "$'\\x63d' {main} && git push",
    "$(printf c)d {main} && git push",
    "v=c; ${{v}}d {main} && git push",
    # F9: a config or flag that sends the push to main
    "git -c remote.origin.push=HEAD:main push",
    "git -c push.default=upstream push",
    "git push --mirror",
    # close to a plain push, but not one
    "git push origin HEAD",
    "git push -u origin HEAD",
    "git push -f",
    "git push --force-with-lease",
    "git push --tags",
    "git push --all",
    "git push --follow-tags",
    "git push -u -f origin",
    "git push origin -u",
    "git push -- origin",
    "git push ./origin",
    "git push --repo origin",
    "git push 2>&1",
    "git push > log",
    "git push # comment",
    "git push;",
    "git push &",
    "git push | cat",
    "git fetch && git push",
    "git status; git push",
    "(git push)",
    "`git push`",
    "echo $(git push)",
    "bash -c 'git push'",
    "env GIT_DIR={main}/.git git push",
    "git.exe push",
    "git -C . push",
    "git --no-pager push",
    "git push\ngit status",
    # a directory change anywhere in the command
    "cd {main} && git push",
    "git status && cd {main} && git push",
    "(cd {main} && git push)",
    "bash -c 'cd {main} && git push'",
    'bash -c "cd {main} && git push"',
    "git push; cd {main}",
    "pushd {main} && git push",
    "popd && git push",
    "chdir {main} && git push",
    "Set-Location {main}; git push",
    "set-location {main}; git push",
    "sl {main}; git push",
    "Push-Location {main}; git push",
    "Pop-Location; git push",
    "env -C {main} git push",
    "env --chdir {main} git push",
    "env --chdir={main} git push",
    "echo cd # not a real cd\ngit push",
    "c''d {main} && git push",
    'c"d" {main} && git push',
    # a git-dir or work-tree override
    "git --git-dir={main}/.git push",
    "git --git-dir {main}/.git push",
    "git --work-tree={main} push",
    "GIT_DIR={main}/.git git push",
    "GIT_WORK_TREE={main} git push",
    "export GIT_DIR={main}/.git; git push",
    "$env:GIT_DIR='{main}/.git'; git push",
    "git -c core.worktree={main} push",
]


@pytest.mark.parametrize("command", NOT_A_PLAIN_PUSH)
def test_cwd_is_not_used_unless_the_command_is_exactly_a_plain_push(command, on_main, worktree_on_feature):
    # cwd (the worktree, on a feature branch) would allow the push, but the
    # command is not a plain push and may push from somewhere else, or to
    # main: fall back to CLAUDE_PROJECT_DIR (main)
    result = run_hook(command.format(main=on_main.as_posix()), project_dir=on_main, hook_cwd=worktree_on_feature)
    assert result.returncode == 2, result.stderr.decode()
    assert b"current checked-out branch is 'main'" in result.stderr


@pytest.mark.parametrize("command", [
    "Start-Process -WorkingDirectory {main} -Wait -NoNewWindow pwsh -ArgumentList '-c','git push'",
    "pwsh -wd {main} -c 'git push'",
    "$ExecutionContext.SessionState.Path.SetLocation('{main}'); git push",
    "Set-Location {main}; git push",
    "Push-Location {main}; git push",
    "$env:GIT_DIR='{main}/.git'; git push",
    "git push origin HEAD",
    "git push --mirror",
    "git push; Write-Output done",
])
def test_the_powershell_tool_gets_the_same_rule(command, on_main, worktree_on_feature):
    result = run_hook(command.format(main=on_main.as_posix()), project_dir=on_main,
                      hook_cwd=worktree_on_feature, tool="PowerShell")
    assert result.returncode == 2, result.stderr.decode()
    assert b"current checked-out branch is 'main'" in result.stderr


@pytest.mark.parametrize("tool", ["Bash", "PowerShell"])
def test_a_plain_push_from_a_worktree_on_main_blocks_for_both_tools(tool, on_main, tmp_path):
    other_main = make_repo(tmp_path / "wt-on-main", "main")
    result = run_hook("git push -u origin", project_dir=on_main, hook_cwd=other_main, tool=tool)
    assert result.returncode == 2, result.stderr.decode()


# F10: a create flag whose new branch is main or master sets the switch, and a
# later push is on main, whatever is checked out or named by cwd
SWITCH_TO_MAIN_BY_CREATE = [
    "git switch -c main && git push",
    "git switch -C main && git push",
    "git checkout -b main && git push",
    "git checkout -B main && git push",
    "git switch -c master && git push",
    "git checkout -B master; git push -u origin",
    "git switch --ignore-other-worktrees -C main && git push",
    "git checkout --ignore-other-worktrees -B main && git push",
    "git switch --ignore-other-worktrees -c main && git push",
    "git switch --create main && git push",
    "git switch --force-create main && git push",
    "git switch --create=main && git push",
    "git checkout -bmain && git push",
    "git checkout -fb main && git push",
    "git switch -c main origin/main && git push",
    "git switch -c main --track && git push",
    "git checkout -b main && git merge feat && git push origin HEAD",
    "(git checkout -B main && git push)",
    # review F1: an attached cluster, short long options with =, a split name
    "git checkout -fbmain && git push -u origin",
    "git checkout -fBmain && git push -u origin",
    "git switch --cre=main && git push -u origin",
    "git switch --force-c=main && git push -u origin",
    "git switch --orph=main && git push -u origin",
    "git switch --create=master && git push -u origin",
    "git switch -c ma''in && git push -u origin",
    'git switch -c "ma"in && git push -u origin',
    "git switch -c 'main' && git push -u origin",
    'git checkout -b "master" && git push -u origin',
    # review F2: a create flag in a comment cannot clear the switch
    "git checkout main # -b x\ngit push -u origin",
    "git checkout main # --create=x\ngit push",
    # re-check F10: an unset variable between quotes and the name
    'git checkout "$x"main && git push -u origin',
    "git checkout $x''main && git push -u origin",
    'git checkout $x"main" && git push -u origin',
    # re-check F11: a pathspec after --, or a letter the subcommand does not have,
    # is not a create, so it cannot clear the switch to main
    "git checkout main; git checkout -- -cx; git push -u origin",
    "git checkout main; git checkout -- -b; git push -u origin",
    "git checkout main; git checkout -cx; git push -u origin",
    "git checkout main; git checkout -xb next; git push -u origin",
    "git checkout main; git switch -bx; git push -u origin",
    "git checkout main; git switch -- -c; git push -u origin",
    # re-check F14: git refuses -d (--detach) with a create, so the create fails and
    # the switch to main stands
    "git checkout main; git checkout -dbx; git push -u origin",
    "git checkout main; git switch -dcx; git push -u origin",
    "git checkout main; git checkout -qdbx; git push -u origin",
    # F14 and F15, owner's ruling "Remove clear path": nothing clears the switch once an
    # earlier segment switched to main. Cluster forms with d (git refuses -d with a create):
    "git checkout main; git checkout -fdbx; git push -u origin",
    "git checkout main; git checkout -dfbx; git push -u origin",
    "git checkout main; git switch -fdcx; git push -u origin",
    # separate -d or --detach token, before or after the create flag
    "git checkout main; git checkout -d -b x; git push -u origin",
    "git checkout main; git checkout --detach -b x; git push -u origin",
    "git checkout main; git switch --detach -c x; git push -u origin",
    "git checkout main; git switch -c x --detach; git push -u origin",
    "git checkout main; git switch -d -c x; git push -u origin",
    # a real create followed by a bare push is held too
    "git checkout main; git checkout -b x; git push -u origin",
    "git checkout main; git switch -c x; git push -u origin",
    "git checkout main && git checkout -b next && git push -u origin",
    "git checkout main && git checkout -fb next && git push -u origin",
    "git checkout main && git checkout -B next -- && git push -u origin",
    "git checkout main && git switch -fc next && git push -u origin",
    "git checkout main && git switch -C next && git push -u origin",
    "git checkout main && git switch --create next && git push -u origin",
    "git checkout main && git switch -c next # main\ngit push",
    "git checkout main && git switch -c next && git push",
    "git switch -c main && git switch -c next && git push",
    # a start point named main is a word named main: held too (fails closed)
    "git switch -c next main && git push",
    "git checkout -b next main && git push",
]


@pytest.mark.parametrize("tool", ["Bash", "PowerShell"])
@pytest.mark.parametrize("command", SWITCH_TO_MAIN_BY_CREATE)
def test_a_create_flag_naming_main_sets_the_switch(command, tool, on_feature, on_main, worktree_on_feature):
    result = run_hook(command, project_dir=on_feature, tool=tool)
    assert result.returncode == 2, result.stderr.decode()
    assert b"an earlier 'git" in result.stderr
    # review F7: in a feature worktree the project-dir fallback would block anyway,
    # so only the message shows that the switch itself was seen
    result = run_hook(command, project_dir=on_main, hook_cwd=worktree_on_feature, tool=tool)
    assert result.returncode == 2, result.stderr.decode()
    assert b"an earlier 'git" in result.stderr


def test_the_block_message_says_why_the_cwd_was_not_read(on_main, worktree_on_feature):
    result = run_hook("git push origin HEAD", project_dir=on_main, hook_cwd=worktree_on_feature)
    assert result.returncode == 2, result.stderr.decode()
    assert b"current checked-out branch is 'main'" in result.stderr
    assert b"not exactly a plain push" in result.stderr
    # a plain push in a main checkout session has nothing to explain
    result = run_hook("git push", project_dir=on_main)
    assert result.returncode == 2
    assert b"not exactly a plain push" not in result.stderr


@pytest.mark.parametrize("command", [
    "git switch -c next && git push",
    "git switch -c ne''xt && git push",
    "git checkout -fbnext && git push",
    "git switch --cre=next && git push",
    "git checkout -B next origin/main && git push",
    "git switch -c maintenance && git push",
    "git switch --create=next && git push",
])
def test_a_create_flag_for_another_branch_does_not_set_the_switch(command, on_feature):
    result = run_hook(command, project_dir=on_feature)
    assert result.returncode == 0, result.stderr.decode()


@pytest.mark.parametrize("tool", ["Bash", "PowerShell"])
@pytest.mark.parametrize("command", [
    "git checkout main && git checkout -b x && git push -u origin x",
    "git checkout main; git switch -c x; git push -u origin x",
    "git checkout main; git switch -dcx; git push origin HEAD:x",
])
def test_a_push_that_names_its_target_is_allowed_after_a_switch(command, tool, on_feature):
    result = run_hook(command, project_dir=on_feature, tool=tool)
    assert result.returncode == 0, result.stderr.decode()


def test_a_cwd_with_spaces(on_main):
    wt = on_main.parent / "my work tree"
    git(on_main, "worktree", "add", "-q", "-b", "spaced", str(wt))
    assert run_hook("git push", project_dir=on_main, hook_cwd=wt).returncode == 0
    spaced_main = make_repo(on_main.parent / "main with spaces", "main")
    result = run_hook("git push", project_dir=on_main, hook_cwd=spaced_main)
    assert result.returncode == 2, result.stderr.decode()


@pytest.mark.skipif(sys.platform == "win32", reason="a backslash cannot be part of a Windows folder name")
def test_a_posix_cwd_with_a_literal_backslash(on_main):
    odd = make_repo(on_main.parent / "back\\slash", "my-feature")
    assert run_hook("git push", project_dir=on_main, hook_cwd=odd).returncode == 0


def test_only_the_top_level_cwd_key_counts(on_main, worktree_on_feature):
    def payload(top_first):
        tool_input = {"command": "git push", "cwd": on_main.as_posix()}
        top = {"cwd": str(worktree_on_feature)}
        rest = {"tool_name": "Bash", "tool_input": tool_input}
        return json.dumps({**top, **rest} if top_first else {**rest, **top})
    # a cwd key inside tool_input must not stand in for the real one, before or after it
    for top_first in (True, False):
        result = run_payload(payload(top_first), project_dir=on_main)
        assert result.returncode == 0, result.stderr.decode()


def test_text_that_looks_like_a_cwd_key_inside_the_command_is_not_one(on_main, on_feature):
    # no cwd field at all: the lookup must read CLAUDE_PROJECT_DIR (a feature
    # branch), not the main checkout the command text names
    decoy = json.dumps({"tool_name": "Bash",
                        "tool_input": {"command": f'echo "cwd": "{on_main.as_posix()}"; git push'}})
    result = run_payload(decoy, project_dir=on_feature)
    assert result.returncode == 0, result.stderr.decode()


@pytest.mark.parametrize("hook_cwd", [
    "//some-host/share",
    r"\\some-host\share",
    r"\\?\UNC\some-host\share",
    "/??/UNC/some-host/share",
])
def test_bare_push_never_opens_a_network_cwd(hook_cwd, on_feature):
    result = run_hook("git push", project_dir=on_feature, hook_cwd=hook_cwd)
    assert result.returncode == 2, result.stderr.decode()
    assert b"network path" in result.stderr


def test_a_network_cwd_does_not_block_a_push_that_names_its_branch(on_feature):
    result = run_hook("git push origin my-feature", project_dir=on_feature, hook_cwd="//some-host/share")
    assert result.returncode == 0, result.stderr.decode()


@pytest.mark.parametrize("command", [
    "git -C //some-host/share push",
    r"git -C /\some-host\share push",
    "git -C /??/UNC/some-host/share push",
    r"git -C \\some-host\share push origin",
])
def test_bare_push_never_opens_a_network_path(command, on_feature):
    result = run_hook(command, project_dir=on_feature)
    assert result.returncode == 2, result.stderr.decode()
    assert b"network path" in result.stderr


# --- input handling -----------------------------------------------------------

def test_non_shell_tool_input_is_ignored():
    payload = json.dumps({"tool_name": "Read", "tool_input": {"file_path": "x"}})
    result = subprocess.run([BASH, str(HOOK)], input=payload.encode(), capture_output=True, timeout=30)
    assert result.returncode == 0


def test_multiline_command_is_checked(on_feature):
    result = run_hook("git status\ngit reset --hard", project_dir=on_feature)
    assert result.returncode == 2, result.stderr.decode()


def test_pretty_printed_json_is_parsed(on_feature):
    payload = json.dumps({"tool_name": "Bash", "tool_input": {"command": "git push origin main"}}, indent=2)
    result = subprocess.run([BASH, str(HOOK)], input=payload.encode(), capture_output=True,
                            cwd=str(on_feature), timeout=30)
    assert result.returncode == 2, result.stderr.decode()


def test_settings_snippet_has_the_timeout_and_the_failure_setting():
    snippet = json.loads((HOOK.parent / "settings-snippet.json").read_text(encoding="utf-8"))
    entry = snippet["hooks"]["PreToolUse"][0]["hooks"][0]
    assert entry["timeout"] == 120
    assert entry["onFailure"] == "block"


# --- force branch delete: allowed only after its PR merged --------------------

FORCE_DELETES = [
    "git branch -D {b}",
    "git branch -Dq {b}",
    "git branch -D -q {b}",
    "git branch --delete --force {b}",
    "git branch -d --force {b}",
    "git branch -d -f {b}",
    "git branch -df {b}",
    "git branch -fd {b}",
    "git branch --force --delete {b}",
    "git branch --del --forc {b}",
    "git -C {repo} branch -D {b}",
    "git --no-pager branch -D {b} 2>&1",
    'git branch -D "{b}"',
]


@pytest.fixture
def repo_with_branch(on_feature):
    git(on_feature, "branch", "done-branch")
    return on_feature


def fmt(command, repo):
    return command.format(b="done-branch", repo=repo.as_posix())


@pytest.mark.parametrize("command", FORCE_DELETES)
def test_force_delete_allowed_after_merged_pr(command, repo_with_branch, gh):
    set_pr(gh, "done-branch", tip(repo_with_branch, "done-branch"))
    result = run_hook(fmt(command, repo_with_branch), project_dir=repo_with_branch)
    assert result.returncode == 0, result.stderr.decode()


@pytest.mark.parametrize("command", FORCE_DELETES)
def test_force_delete_blocked_without_merged_pr(command, repo_with_branch):
    result = run_hook(fmt(command, repo_with_branch), project_dir=repo_with_branch)
    assert result.returncode == 2, result.stderr.decode()
    assert b"no merged PR for 'done-branch'" in result.stderr


def test_force_delete_blocked_when_tip_moved_after_the_pr(repo_with_branch, gh):
    set_pr(gh, "done-branch", "a" * 40)
    result = run_hook("git branch -D done-branch", project_dir=repo_with_branch)
    assert result.returncode == 2
    assert b"has commits after its merged PR" in result.stderr


def test_force_delete_blocked_when_only_a_closed_pr(repo_with_branch, gh):
    set_pr(gh, "done-branch", tip(repo_with_branch, "done-branch"), state="closed")
    result = run_hook("git branch -D done-branch", project_dir=repo_with_branch)
    assert result.returncode == 2
    assert b"no merged PR" in result.stderr


@pytest.mark.parametrize("mode", ["fail", "missing", "hang"])
def test_force_delete_blocked_when_gh_cannot_answer(mode, repo_with_branch, gh):
    set_pr(gh, "done-branch", tip(repo_with_branch, "done-branch"))
    (gh / "mode").write_text(mode)
    result = run_hook("git branch -D done-branch", project_dir=repo_with_branch)
    assert result.returncode == 2, result.stderr.decode()
    assert b"gh is missing, failed or took longer" in result.stderr


def test_force_delete_of_two_branches_needs_both(repo_with_branch, gh):
    git(repo_with_branch, "branch", "other-branch")
    set_pr(gh, "done-branch", tip(repo_with_branch, "done-branch"))
    result = run_hook("git branch -D done-branch other-branch", project_dir=repo_with_branch)
    assert result.returncode == 2
    assert b"'other-branch'" in result.stderr
    set_pr(gh, "other-branch", tip(repo_with_branch, "other-branch"))
    result = run_hook("git branch -D done-branch other-branch", project_dir=repo_with_branch)
    assert result.returncode == 0, result.stderr.decode()


@pytest.mark.parametrize("command", [
    "git branch -D",
    "git branch --delete --force",
    "git branch -D -q",
    "git branch -D 'done-*'",
    "git branch -D done-bran?h",
    "git branch -D [d]one-branch",
    "git branch -D $BRANCH",
    "git branch -D `echo done-branch`",
    "git branch -D $(echo done-branch)",
    "git branch -D done-branch $OTHER",
    "git branch -D # done-branch",
])
def test_force_delete_blocked_when_branch_is_not_literal(command, repo_with_branch, gh):
    set_pr(gh, "done-branch", tip(repo_with_branch, "done-branch"))
    result = run_hook(command, project_dir=repo_with_branch)
    assert result.returncode == 2, result.stderr.decode()


def test_comment_after_a_hash_does_not_add_a_name_or_break_the_exemption(repo_with_branch, gh):
    set_pr(gh, "done-branch", tip(repo_with_branch, "done-branch"))
    result = run_hook("git branch -D done-branch # merged in the PR", project_dir=repo_with_branch)
    assert result.returncode == 0, result.stderr.decode()


def test_force_delete_looks_in_the_dash_C_repo(on_main, repo_with_branch, gh):
    set_pr(gh, "done-branch", tip(repo_with_branch, "done-branch"))
    ok = run_hook(f'git -C "{repo_with_branch.as_posix()}" branch -D done-branch', project_dir=on_main)
    assert ok.returncode == 0, ok.stderr.decode()
    no_branch_here = run_hook("git branch -D done-branch", project_dir=on_main)
    assert no_branch_here.returncode == 2
    assert b"no local branch" in no_branch_here.stderr


@pytest.mark.parametrize("command", [
    "git -C //some-host/share branch -D done-branch",
    r"git -C \\some-host\share branch -D done-branch",
])
def test_force_delete_never_opens_a_network_path(command, repo_with_branch, gh):
    set_pr(gh, "done-branch", tip(repo_with_branch, "done-branch"))
    result = run_hook(command, project_dir=repo_with_branch)
    assert result.returncode == 2
    assert b"network path" in result.stderr


@pytest.mark.parametrize("command", [
    "git branch",
    "git branch -a",
    "git branch -d done-branch",
    "git branch -m done-branch renamed",
    "git branch -f done-branch HEAD",
    "git branch --list 'done-*'",
    "git branch new-branch",
])
def test_branch_commands_that_are_not_a_force_delete_pass(command, repo_with_branch):
    result = run_hook(command, project_dir=repo_with_branch)
    assert result.returncode == 0, result.stderr.decode()


# --- #168 F5: the git name is read the way the shell reads it ----------------

TOOLS = ["Bash", "PowerShell"]

F5_SPELLINGS = [
    '"git"',
    "g''it",
    "Git",
    '& "C:\\Program Files\\Git\\cmd\\git.exe"',
]

GUARDED = [
    "push origin main",
    "reset --hard",
    "clean -f",
    "checkout .",
    "restore .",
    "branch -D done-branch",
]


@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("guarded", GUARDED)
@pytest.mark.parametrize("spelling", F5_SPELLINGS)
def test_an_f5_spelling_is_judged_as_git(spelling, guarded, tool, repo_with_branch):
    # no merged PR in the gh shim, so the force delete must block too
    result = run_hook(f"{spelling} {guarded}", project_dir=repo_with_branch, tool=tool)
    assert result.returncode == 2, result.stderr.decode()
    assert b"BLOCKED" in result.stderr


@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("spelling", F5_SPELLINGS)
def test_an_f5_spelling_bare_push(spelling, tool, on_main, on_feature):
    result = run_hook(f"{spelling} push -u origin", project_dir=on_main, tool=tool)
    assert result.returncode == 2, result.stderr.decode()
    assert b"current checked-out branch is 'main'" in result.stderr
    result = run_hook(f"{spelling} push -u origin", project_dir=on_feature, tool=tool)
    assert result.returncode == 0, result.stderr.decode()


@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("safe", ["push origin my-feature", "status", "restore --staged .", "clean -n"])
@pytest.mark.parametrize("spelling", F5_SPELLINGS)
def test_an_f5_spelling_that_is_safe_passes(spelling, safe, tool, on_feature):
    result = run_hook(f"{spelling} {safe}", project_dir=on_feature, tool=tool)
    assert result.returncode == 0, result.stderr.decode()


@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("spelling", F5_SPELLINGS)
def test_an_f5_spelling_keeps_the_force_delete_exemption(spelling, tool, repo_with_branch, gh):
    set_pr(gh, "done-branch", tip(repo_with_branch, "done-branch"))
    result = run_hook(f"{spelling} branch -D done-branch", project_dir=repo_with_branch, tool=tool)
    assert result.returncode == 0, result.stderr.decode()


# a name the hook cannot read, right before a guarded verb, is tried as git
CANNOT_TELL = [
    "$g push origin main",
    "$'\\x67it' reset --hard",
    "/usr/bin/g?t clean -f",
]


@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", CANNOT_TELL)
def test_a_name_the_hook_cannot_read_is_tried_as_git(command, tool, on_feature):
    result = run_hook(command, project_dir=on_feature, tool=tool)
    assert result.returncode == 2, result.stderr.decode()
    assert b"cannot tell whether" in result.stderr


@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", [
    "& $git checkout .",
    '"$(echo git)" restore .',
    "`echo git` branch -D done-branch",
    "${GIT} reset --hard",
])
def test_a_substituted_name_blocks(command, tool, repo_with_branch):
    result = run_hook(command, project_dir=repo_with_branch, tool=tool)
    assert result.returncode == 2, result.stderr.decode()


@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", [
    'git commit -m "$msg"',
    "echo $HOME",
    "$g status",
    "$g log --oneline main",
    "ls *.txt",
])
def test_an_unreadable_word_that_could_not_block_passes(command, tool, on_feature):
    result = run_hook(command, project_dir=on_feature, tool=tool)
    assert result.returncode == 0, result.stderr.decode()


@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", [
    "g\\it reset --hard",
    "g`it reset --hard",
    "GIT.EXE clean -fd",
    "/usr/lib/git-core/git-push origin main",
    "bash -c '\"Git\" reset --hard'",
    "git RESET --hard",
    "& 'C:\\Program Files\\Git\\cmd\\git.exe' checkout .",
])
def test_other_spellings_of_the_same_class_block(command, tool, on_feature):
    result = run_hook(command, project_dir=on_feature, tool=tool)
    assert result.returncode == 2, result.stderr.decode()


@pytest.mark.skipif(sys.platform == "win32", reason="Git Bash puts /usr/bin before the PATH it inherits, so a shim cannot shadow awk")
def test_a_failing_awk_blocks_instead_of_checking_nothing(gh, on_feature):
    # the gh shim folder is first on PATH: an awk there that fails must not
    # leave the command unchecked
    awk = gh / "awk"
    awk.write_bytes(b"#!/bin/bash\nexit 1\n")
    awk.chmod(0o755)
    result = run_hook("git status", project_dir=on_feature)
    assert result.returncode == 2, result.stderr.decode()
    assert b"could not read the command" in result.stderr


@pytest.mark.skipif(sys.platform == "win32", reason="Git Bash puts /usr/bin before the PATH it inherits, so a shim cannot shadow awk")
def test_an_awk_that_prints_nothing_blocks(gh, on_feature):
    awk = gh / "awk"
    awk.write_bytes(b"#!/bin/bash\nexit 0\n")
    awk.chmod(0o755)
    result = run_hook("git status", project_dir=on_feature)
    assert result.returncode == 2, result.stderr.decode()
    assert b"no readings" in result.stderr


# more shell forms of the git name and its words (#168, review round 1)
MORE_SHELL_FORMS = [
    "`printf '\\147it'` reset --hard",
    "& ('g'+'it') reset --hard",
    '$(: "(") "git" reset --hard',
    "$(echo git;) reset --hard",
    "$(which git | head -1) reset --hard",
    "git>/dev/null reset --hard",
    "{git,reset,--hard}",
    "{git,} reset --hard",
    "& \u201cgit\u201d reset --hard",
    "& \u2018git\u2019 clean -f",
    "gi\\\nt reset --hard",
    "git re\\\nset --hard",
    "git -C . RESET --hard",
    '"\\git" reset --hard',
    '"g`it" checkout .',
    "'C:\\Tools\\it''s\\git.exe' restore .",
]


@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", MORE_SHELL_FORMS)
def test_more_shell_forms_are_read(command, tool, on_feature):
    result = run_hook(command, project_dir=on_feature, tool=tool)
    assert result.returncode == 2, result.stderr.decode()
    assert b"could not read the command" not in result.stderr


@pytest.mark.parametrize("tool", TOOLS)
def test_a_command_sent_with_raw_unicode_is_read(tool, on_feature):
    body = {"hook_event_name": "PreToolUse", "tool_name": tool,
            "tool_input": {"command": "& \u201cgit\u201d reset --hard"}}
    result = run_payload(json.dumps(body, ensure_ascii=False), project_dir=on_feature)
    assert result.returncode == 2, result.stderr.decode()


@pytest.mark.parametrize("tool", TOOLS)
def test_a_branch_whose_last_part_is_git_is_an_argument(tool, repo_with_branch, gh):
    git(repo_with_branch, "branch", "topic/git")
    (gh / "pr.topic").mkdir()
    (gh / "pr.topic" / "git.merged").write_text(json.dumps([{"headRefOid": tip(repo_with_branch, "topic/git")}]))
    result = run_hook("git branch -D topic/git", project_dir=repo_with_branch, tool=tool)
    assert result.returncode == 0, result.stderr.decode()
    result = run_hook("Git branch -D topic/git", project_dir=repo_with_branch, tool=tool)
    assert result.returncode == 0, result.stderr.decode()


@pytest.mark.parametrize("tool", TOOLS)
def test_a_folder_named_git_is_an_argument(tool, on_feature, tmp_path):
    main_named_git = make_repo(tmp_path / "x" / "git", "main")
    result = run_hook(f"Git -C {main_named_git.as_posix()} push", project_dir=on_feature, tool=tool)
    assert result.returncode == 2, result.stderr.decode()
    assert b"could not read the command" not in result.stderr
    assert b"current checked-out branch is 'main'" in result.stderr


# F11 (review re-check at 5f95725): a later git path whose subcommand
# follows a global option is still tried as git
@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", [
    'x=/git "/c/Program Files/Git/cmd/git.exe" -c "user.name=a b" reset --hard',
    'env -u git "/c/Program Files/Git/cmd/git.exe" -c "user.name=a b" reset --hard',
])
def test_f11_a_later_git_path_after_a_global_option_blocks(command, tool, on_feature):
    result = run_hook(command, project_dir=on_feature, tool=tool)
    assert result.returncode == 2, result.stderr.decode()
    assert b"could not read the command" not in result.stderr


@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", [
    'git branch -D done-branch "#" other-branch',
    "git branch -D done-branch \\# other-branch",
    "git branch -D done-branch '#x' other-branch",
    '"git" branch -D done-branch "#" other-branch',
])
def test_force_delete_names_are_all_checked(command, tool, repo_with_branch, gh):
    git(repo_with_branch, "branch", "other-branch")
    set_pr(gh, "done-branch", tip(repo_with_branch, "done-branch"))
    result = run_hook(command, project_dir=repo_with_branch, tool=tool)
    assert result.returncode == 2, result.stderr.decode()
    assert b"could not read the command" not in result.stderr


def test_gh_is_asked_once_per_branch(repo_with_branch, gh):
    set_pr(gh, "done-branch", tip(repo_with_branch, "done-branch"))
    result = run_hook('git branch -D "done-branch"', project_dir=repo_with_branch)
    assert result.returncode == 0, result.stderr.decode()
    assert (gh / "calls").read_text().split() == ["done-branch"]


@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", [
    '"git" status && "git" push origin main',
    "Git status; Git reset --hard",
    "g''it status | Git clean -f",
    "Git -C . push origin main",
    '"git" -c x=y reset --hard',
    '"git" push 2>&1 origin main',
    "Git push origin main # done",
])
def test_a_spelled_name_with_options_and_chains(command, tool, on_feature):
    result = run_hook(command, project_dir=on_feature, tool=tool)
    assert result.returncode == 2, result.stderr.decode()
    assert b"could not read the command" not in result.stderr


@pytest.mark.parametrize("tool", TOOLS)
def test_a_spelled_name_pushing_head_on_main(tool, on_main):
    result = run_hook('"git" push origin HEAD', project_dir=on_main, tool=tool)
    assert result.returncode == 2, result.stderr.decode()


@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", [
    "git push origin my-feature 2>&1",
    "git commit -m \"$(printf 'a; b | c')\"",
    "echo {a,b} git status",
    "git log --format='%h (%s)'",
    "Git push origin my-feature # done",
])
def test_more_shell_forms_that_are_safe_pass(command, tool, on_feature):
    result = run_hook(command, project_dir=on_feature, tool=tool)
    assert result.returncode == 0, result.stderr.decode()


# Ben's ruling on #168, question 1 (whole segment): a quoted refspec reads main too
@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", [
    "git push origin HEAD:ma''in",
    'git push origin ma"in"',
])
def test_a_quoted_refspec_naming_main_blocks(command, tool, on_feature):
    result = run_hook(command, project_dir=on_feature, tool=tool)
    assert result.returncode == 2, result.stderr.decode()


# --- #289: the hook against its baseline (--guard-baseline <commit>) ----------
# With the option set, every run of the hook in this file also runs the hook as
# it stood at that commit, with the same input, environment and folder, and the
# two must give the same exit code and the same stderr, byte for byte. Without
# the option nothing here runs a second hook.

_REAL_RUN = subprocess.run
BASELINE_TIMEOUT = 120


@pytest.fixture(scope="session")
def baseline_hook(request, tmp_path_factory):
    commit = request.config.getoption("--guard-baseline")
    if not commit:
        return None
    top = HOOK.parents[2]
    shown = _REAL_RUN(["git", "show", f"{commit}:{HOOK.relative_to(top).as_posix()}"],
                      cwd=top, capture_output=True, check=True)
    path = tmp_path_factory.mktemp("guard-baseline") / HOOK.name
    path.write_bytes(shown.stdout)
    return path


def _is_hook_run(args):
    return isinstance(args, (list, tuple)) and len(args) == 2 \
        and args[0] == BASH and args[1] == str(HOOK)


@pytest.fixture(autouse=True)
def compare_with_baseline(baseline_hook, gh, monkeypatch):
    if baseline_hook is None:
        yield
        return

    def run(args, *rest, **kwargs):
        result = _REAL_RUN(args, *rest, **kwargs)
        if not _is_hook_run(args):
            return result
        # the gh shim logs its calls; the old hook's calls must not count
        calls = gh / "calls"
        saved = calls.read_bytes() if calls.exists() else None
        old = _REAL_RUN([BASH, str(baseline_hook)], *rest, **{**kwargs, "timeout": BASELINE_TIMEOUT})
        if saved is None:
            calls.unlink(missing_ok=True)
        else:
            calls.write_bytes(saved)
        assert (old.returncode, old.stderr) == (result.returncode, result.stderr), (
            f"the hook differs from its baseline for input {kwargs.get('input')!r}: "
            f"baseline {old.returncode} {old.stderr!r}, now {result.returncode} {result.stderr!r}")
        return result

    monkeypatch.setattr(subprocess, "run", run)
    yield


# Extra commands, run only under the option: whatever the hook does with them,
# old and new must do the same.
BASELINE_EXTRAS = [
    # bytes above 127
    "echo caf\u00e9 && git push origin main",
    "git push origin caf\u00e9",
    "git commit -m 'na\u00efve \u2014 x' && git push",
    "& \u201cgit\u201d push origin main",
    "\u201cgit\u201d checkout .",
    "git push origin m\u00e4in",
    # a segment that is only an echo option
    "-n",
    "-e",
    "-E",
    "-ne",
    "-n; git push origin main",
    "git status; -e; git reset --hard",
    "-e && git clean -f",
    # ten git segments
    " && ".join(["git status"] * 10),
    " && ".join(["git status"] * 9 + ["git push origin main"]),
    "; ".join(["git log -1"] * 8 + ["git checkout main", "git push"]),
    " | ".join(["git diff --stat"] * 10),
    # the #168 spellings, one per character the readings treat specially
    "g''it reset --hard",
    'g"i"t clean -f',
    "g\\it checkout .",
    "g`it restore .",
    "$G push origin main",
    "${G} reset --hard",
    "gi? reset --hard",
    "gi[t] clean -f",
    "gi* reset --hard",
    "{g,}it reset --hard",
    "(g)it reset --hard",
    "(git reset --hard)",
    "$(echo git) push origin main",
    # commands that are not git, in each quoting style
    'echo "hi"',
    "echo 'hi'",
    "echo $HOME",
    "gh issue comment 1 --body-file x",
    "ls *.txt",
    "printf '%s\\n' a b",
    "echo `date`",
    "cat <<EOF\nhello\nEOF",
    # PowerShell forms
    "& git push origin main",
    "& 'git' reset --hard",
    "git push origin main 2>&1 | Out-Null",
    "Get-ChildItem | Select-Object Name",
    "& \"C:\\Program Files\\Git\\cmd\\git.exe\" push origin main",
    # whitespace and line ends
    "git\tpush origin main",
    "git status\r\ngit push origin main",
    "git push \\\norigin main",
    "git push origin feat\\\n; git push",
    # redirections, comments and switches
    "git push origin feat >out 2>&1 && git checkout main && git push",
    "git push origin feat # main",
    "git restore --staged . && git restore .",
    "git branch -D done # x",
    "git -C //host/share push",
    # an escaped backslash before a deleted line end (security review, #289)
    "x\\\\\r\n\ngit re\\\nset --hard",
    "x\\\\\\\n\ngit cl\\\nean -f",
]


@pytest.mark.parametrize("tool", TOOLS)
def test_a_join_does_not_fuse_words_that_sed_kept_apart(tool, on_feature):
    # `\\` before a line continuation: the joined text keeps the `\` and the
    # `;` of the next line end, as sed's one pass did, so `git` stays a word.
    result = run_hook("x\\\\\r\n\ngit re\\\nset --hard", project_dir=on_feature, tool=tool)
    assert result.returncode == 2, result.stderr.decode()

# The same, sent as raw bytes: bytes that are not valid UTF-8.
BASELINE_RAW_EXTRAS = [
    b"git push origin \xff",
    b"\xffgit reset --hard",
    b"echo \xc3 ; git push origin main",
    b"g\xe2it reset --hard",
    b"git checkout \x80 .",
    b"git push origin ma\xc3in",
    b"\xe2\x80 git clean -f",
    # several readings with bytes above 127, asked of grep at once (F9)
    b"echo \xff\\necho \xe2\x80\x94 git reset --hard\\necho caf\xc3\xa9",
    b"\xffgit status ; echo \xe2\x80\x94 ; git clean -f # caf\xc3\xa9",
    b"echo \xe2\x80\x94 a\\necho \xe2\x80\x94 b\\ngit checkout . # \xe2\x80\x94",
    b"echo \xe2\x80\x94 a && echo \xc3\xa9 && git push origin main",
    b"echo \xe2\x80\x94 a ; echo \xff ; git push",
]


def _pattern_block():
    text = HOOK.read_text(encoding="utf-8")
    start = text.index("# --- patterns (#289)")
    end = text.index("# --- end of patterns", start)
    return text, text[start:end]


def test_every_pattern_the_hook_matches_with_compiles(tmp_path):
    # A pattern that does not compile makes `[[ =~ ]]` return 2, which reads
    # as no match and lets the command pass: each must return 0 or 1.
    text, block = _pattern_block()
    names = re.findall(r"^([A-Z_]+)=", block, flags=re.M)
    assert names
    code = "\n".join(line for line in text.splitlines() if not line.lstrip().startswith("#"))
    used = re.findall(r"=~\s+(\S+)", code)
    assert used
    for word in used:
        if word == "${!2}":  # matches(): $2 names a pattern, checked below
            continue
        assert word.startswith("$") and word[1:] in names, f"`=~ {word}` is not a pattern of the block"
    named = re.findall(r'\bmatches\s+"[^"]*"\s+([A-Za-z_]+)', code)
    assert named
    for word in named:
        assert word in names, f"`matches ... {word}` is not a pattern of the block"
    script = tmp_path / "patterns.sh"
    lines = [block, *(f'[[ "x" =~ ${n} ]]; echo "{n} $?"' for n in names)]
    script.write_bytes("\n".join(lines).encode("utf-8"))
    out = subprocess.run([BASH, str(script)], capture_output=True, timeout=30).stdout.decode()
    codes = dict(line.split() for line in out.splitlines())
    assert sorted(codes) == sorted(names)
    assert {n: c for n, c in codes.items() if c not in ("0", "1")} == {}


# --- #289: the programs one hook run starts -----------------------------------
COUNTED = ["cat", "sed", "awk", "grep", "tr", "tail"]
# The ruling's table on #289: at most this many, and no more for ten git
# segments than for one.
MOST_STARTS = {
    "echo hi": 1,
    "git status": 6,
    "git status && git log -1 && git diff --stat": 6,
    " && ".join(["git status"] * 10): 6,
    # a byte above 127 in every line: one grep for all of them (F9)
    "cat > notes.txt <<'EOF'\n" + "\n".join(f"line {i} \u2014 x" for i in range(40)) + "\nEOF": 2,
    "cat > notes.txt <<'EOF'\n" + "\n".join(f"line {i} \u2014 x" for i in range(40)) + "\nEOF\ngit status": 6,
}


def _counting_bash():
    # Git's bin/bash.exe puts /usr/bin before the PATH it inherits, so a shim
    # cannot shadow a program there; its usr/bin/bash.exe is tried instead.
    if sys.platform == "win32":
        candidate = Path(BASH).parent.parent / "usr" / "bin" / "bash.exe"
        return str(candidate) if candidate.exists() else BASH
    return BASH


def test_the_hook_starts_few_programs(tmp_path, on_feature):
    bash = _counting_bash()
    found = _REAL_RUN([bash, "-c", "type -P " + " ".join(COUNTED)], capture_output=True,
                      timeout=30, check=True).stdout.decode().split()
    assert len(found) == len(COUNTED)
    shims = tmp_path / "count-shims"
    shims.mkdir()
    log = tmp_path / "starts.log"
    for name, real in zip(COUNTED, found):
        shim = shims / name
        shim.write_bytes(f'#!/bin/bash\necho {name} >> "{log.as_posix()}"\nexec "{real}" "$@"\n'.encode())
        shim.chmod(0o755)
    env = {**os.environ, **GIT_ENV, "CLAUDE_PROJECT_DIR": str(on_feature),
           "PATH": f"{shims}{os.pathsep}{os.environ['PATH']}"}
    counts = {}
    for command in MOST_STARTS:
        log.write_bytes(b"")
        body = {"hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": command}}
        # raw UTF-8: a dash sent as `\u2014` would have no byte above 127
        result = _REAL_RUN([bash, str(HOOK)], input=json.dumps(body, ensure_ascii=False).encode("utf-8"), capture_output=True,
                           env=env, cwd=str(on_feature), timeout=60)
        assert result.returncode == 0, result.stderr.decode()
        counts[command] = log.read_text().split()
    if sys.platform == "win32" and not counts["echo hi"]:
        pytest.skip("the shims are not reached on this bash: the count runs on Ubuntu")
    assert counts["echo hi"] == ["awk"]
    assert {c: len(s) for c, s in counts.items() if len(s) > MOST_STARTS[c]} == {}
    one, ten = list(MOST_STARTS)[1], list(MOST_STARTS)[3]
    assert sorted(counts[one]) == sorted(counts[ten])


@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", BASELINE_EXTRAS)
def test_baseline_extra_command(command, tool, baseline_hook, on_main):
    if baseline_hook is None:
        pytest.skip("runs only with --guard-baseline")
    run_hook(command, project_dir=on_main, tool=tool)
    body = {"hook_event_name": "PreToolUse", "tool_name": tool, "tool_input": {"command": command}}
    run_payload(json.dumps(body, ensure_ascii=False), project_dir=on_main)


@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", BASELINE_RAW_EXTRAS)
def test_baseline_extra_raw_bytes(command, tool, baseline_hook, on_main):
    if baseline_hook is None:
        pytest.skip("runs only with --guard-baseline")
    payload = b'{"tool_name": "' + tool.encode() + b'", "tool_input": {"command": "' + command + b'"}}'
    env = {**os.environ, **GIT_ENV, "CLAUDE_PROJECT_DIR": str(on_main)}
    subprocess.run([BASH, str(HOOK)], input=payload, capture_output=True, env=env,
                   cwd=str(on_main), timeout=30)


# --- #289: long commands --------------------------------------------------------
# A text the length of a long commit message, a heredoc or a generated file.
def words(n):
    return ("lorem ipsum dolor sit amet " * (n // 27 + 1))[:n]


def long_line(n):
    return f"printf '%s' '{words(n)}' > notes.txt; git status"


def short_lines(n):
    body = "\n".join(f"line {i} of the notes" for i in range(n))
    return f"cat > notes.txt <<'EOF'\n{body}\nEOF\ngit status"


def dash_lines(n, last=""):
    body = "\n".join(f"line {i} \u2014 of the notes" for i in range(n))
    return f"cat > notes.txt <<'EOF'\n{body}\nEOF" + (f"\n{last}" if last else "")


LONG = words(3000)
# Long commands for the baseline run, by name: what the hook does with them,
# old and new must do the same.
BASELINE_LONG_EXTRAS = {
    "long-pass": long_line(3000),
    "long-reset": f"printf '%s' '{LONG}' > notes.txt; git reset --hard",
    "long-message-push-main": f"git commit -m '{LONG} \u2014 end' && git push origin main",
    "long-message-bare-push": f'git commit -m "{LONG}" && git push',
    "long-heredoc-checkout": short_lines(150).replace("git status", "git checkout ."),
    "long-continuation": f"echo {LONG} \\\n; git cl\\\nean -f",
    "long-escapes": f'echo "{LONG}\\\\" ; g\'\'it reset --hard',
    "long-powershell": f"Set-Content n.txt '{LONG}'; & 'git' push origin main",
    "long-branch-delete": f"git branch -D feat # {LONG}",
    "long-dollar": f"echo $HOME {LONG}; $G reset --hard",
    "long-backslashes": "echo " + "\\\\" * 1500 + " && git push origin main",
    "long-double-spaces": "git commit -m '" + "a  " * 1000 + "' && git push origin main",
    "long-quotes": "echo " + '\\"x' * 1000 + " && git restore .",
    "long-switch": f"git switch main # {LONG}\ngit push",
    "dash-lines-push-main": dash_lines(40, "git push origin main"),
    "dash-lines-status": dash_lines(40, "git status"),
    "long-dash-lines-reset": dash_lines(150, "git reset --hard"),
}
BASELINE_LONG_RAW_EXTRAS = {
    "long-raw-high-bytes": b"git commit -m '" + b"\xff" * 2500 + b"' ; git reset --hard",
    "long-raw-utf8": b"echo '" + "caf\u00e9 ".encode() * 600 + b"' ; git push origin main",
}


@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", BASELINE_LONG_EXTRAS.values(), ids=BASELINE_LONG_EXTRAS.keys())
def test_baseline_extra_long_command(command, tool, baseline_hook, on_main):
    if baseline_hook is None:
        pytest.skip("runs only with --guard-baseline")
    run_hook(command, project_dir=on_main, tool=tool)
    body = {"hook_event_name": "PreToolUse", "tool_name": tool, "tool_input": {"command": command}}
    run_payload(json.dumps(body, ensure_ascii=False), project_dir=on_main)


@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", BASELINE_LONG_RAW_EXTRAS.values(), ids=BASELINE_LONG_RAW_EXTRAS.keys())
def test_baseline_extra_long_raw_bytes(command, tool, baseline_hook, on_main):
    test_baseline_extra_raw_bytes(command, tool, baseline_hook, on_main)


# The time a hook run takes grows in line with the command (#289, F1). The
# limit is generous, for a busy shared runner; a hook whose time grows with the
# square of a line's length takes minutes here.
LONG_LINE_LIMIT = 20


@pytest.mark.parametrize("command", [long_line(60_000), short_lines(500)], ids=["one-line", "500-lines"])
def test_a_long_command_takes_little_time(command, on_feature):
    # The hook alone: under --guard-baseline, run_hook would also run the old
    # hook, which is the slow one. The baseline run compares long commands in
    # test_baseline_extra_long_command.
    body = {"hook_event_name": "PreToolUse", "tool_name": "Bash",
            "tool_input": {"command": command, "description": "test"}}
    env = {**os.environ, **GIT_ENV, "CLAUDE_PROJECT_DIR": str(on_feature)}
    start = time.perf_counter()
    result = _REAL_RUN([BASH, str(HOOK)], input=json.dumps(body).encode("utf-8"), capture_output=True,
                       env=env, cwd=str(on_feature), timeout=60)
    elapsed = time.perf_counter() - start
    assert result.returncode == 0, result.stderr.decode()
    assert elapsed < LONG_LINE_LIMIT, f"{elapsed:.1f} s"


# A hook input over 2,000 characters is read the long way (`tr`, `sed`), and a
# reading with a byte above 127 is matched by `grep` (#289, F11). Plain runs
# that block, so that CI sees a break in either way.
@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", [
    f"printf '%s' '{words(3000)}' > notes.txt; git reset --hard",
    f"git commit -m '{words(3000)}' && git push origin main",
    dash_lines(40, "git checkout ."),
], ids=["long-reset", "long-push-main", "dash-lines-checkout"])
def test_a_long_command_is_still_blocked(command, tool, on_feature):
    result = run_hook(command, project_dir=on_feature, tool=tool)
    assert result.returncode == 2, result.stderr.decode()


@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", [
    b"\xffgit reset --hard",
    "git reset --hard # caf\u00e9".encode(),
    "echo \u2014 git clean -f".encode(),
], ids=["invalid-utf8-before-git", "accent-after", "dash-before"])
def test_a_reading_with_a_byte_above_127_is_still_blocked(command, tool, on_feature):
    payload = b'{"tool_name": "' + tool.encode() + b'", "tool_input": {"command": "' + command + b'"}}'
    env = {**os.environ, **GIT_ENV, "CLAUDE_PROJECT_DIR": str(on_feature)}
    result = subprocess.run([BASH, str(HOOK)], input=payload, capture_output=True, env=env,
                            cwd=str(on_feature), timeout=60)
    assert result.returncode == 2, result.stderr.decode(errors="replace")


# --- #464: the hook reads its input as bytes, in any locale -------------------
# Each case runs with a UTF-8 locale set and with no locale set. A hook that
# read the input as characters could take a command for empty, and an empty
# command must never end the hook with exit 0 while the input is not empty.
LOCALES = ["C.UTF-8", None]
LOCALE_IDS = ["utf8", "no-locale"]
LOCALE_VARIABLES = ("LC_ALL", "LC_CTYPE", "LC_COLLATE", "LC_MESSAGES", "LANG", "LANGUAGE")


@pytest.fixture(scope="session")
def utf8_locale():
    # If this machine has no C.UTF-8, bash falls back to bytes and every case
    # below would pass for no reason: fail here instead.
    def length(locale):
        env = {k: v for k, v in os.environ.items() if k not in LOCALE_VARIABLES}
        env["LC_ALL"] = locale
        out = _REAL_RUN([BASH, "-c", "x=$'\\xc3\\xa9'; echo ${#x}"], capture_output=True, env=env, timeout=30)
        return out.stdout.decode().strip()
    assert length("C") == "2", "bash does not count bytes under LC_ALL=C"
    assert length("C.UTF-8") == "1", "this machine offers no C.UTF-8 locale: the #464 cases would pass for no reason"


def run_bytes(payload, project_dir, locale):
    """The hook, run as it is (not compared with a baseline), in the given locale."""
    env = {k: v for k, v in os.environ.items() if k not in LOCALE_VARIABLES}
    env = {**env, **GIT_ENV, "CLAUDE_PROJECT_DIR": str(project_dir)}
    if locale:
        env["LC_ALL"] = locale
    return _REAL_RUN([BASH, str(HOOK)], input=payload, capture_output=True, env=env,
                     cwd=str(project_dir), timeout=60)


def shell_payload(command, tool="Bash"):
    return b'{"tool_name": "' + tool.encode() + b'", "tool_input": {"command": "' + command + b'"}}'


EMOJI = "\U0001F600".encode()
PAD = words(2100).encode()
HIGH_BYTE_COMMANDS = {
    "invalid-byte-short": b"echo \xff ; git reset --hard",
    "invalid-byte-long": b"echo '" + PAD + b" \xff' ; git reset --hard",
    "emoji-short": b"echo " + EMOJI + b" ; git reset --hard",
    "emoji-long": b"echo '" + PAD + b" " + EMOJI + b"' ; git reset --hard",
}


@pytest.mark.parametrize("locale", LOCALES, ids=LOCALE_IDS)
@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", HIGH_BYTE_COMMANDS.values(), ids=HIGH_BYTE_COMMANDS.keys())
def test_a_blocked_command_is_blocked_whatever_bytes_and_locale(command, tool, locale, utf8_locale, on_feature):
    result = run_bytes(shell_payload(command, tool), on_feature, locale)
    assert result.returncode == 2, result.stderr.decode(errors="replace")
    assert b"git reset --hard" in result.stderr


@pytest.mark.parametrize("locale", LOCALES, ids=LOCALE_IDS)
@pytest.mark.parametrize("payload", [
    b'{"tool_name": "Bash", "tool_input": {}}',
    b'{"tool_name": "Bash", "tool_input": {"command": ""}}',
    b'{"tool_name": "Bash", "tool_input": {"command": 5}}',
    b'{"tool_name": "Bash", "tool_input": {"cmd": "git reset --hard"}}',
    b'{"tool_name": "PowerShell", "tool_input": {}}',
    b'{"tool_name": "PowerShell", "tool_input": {"command": ""}}',
    b'{"tool_name":\n  "Bash",\n  "tool_input": {}}',
    b'{"tool_input": {}}',
    b'{"tool_input": {"cmd": "git reset --hard"}}',
    b'{"tool_name": 5, "tool_input": {}}',
    b'{"tool_name": "Read", "tool_input": {"file_path": "x"}, "extra": {"tool_name": "Bash"}}',
    b'{"tool_name": "Read", "tool_input": {"tool_name": "PowerShell"}}',
    b'{"tool_name": "bash", "tool_input": {}}',
    b"not json at all",
    b"{",
    b" ",
], ids=["no-command", "empty-command", "number", "other-key", "powershell-no-command",
        "powershell-empty-command", "tool-name-on-its-own-line", "no-tool-name",
        "no-tool-name-other-key", "tool-name-not-a-string", "bash-named-twice-with-read",
        "powershell-named-twice-with-read", "bash-in-lower-case", "not-json", "open-brace", "space"])
def test_an_input_with_no_command_in_it_blocks(payload, locale, utf8_locale, on_feature):
    result = run_bytes(payload, on_feature, locale)
    assert result.returncode == 2, result.stderr.decode(errors="replace")
    assert b"BLOCKED" in result.stderr


@pytest.mark.parametrize("locale", LOCALES, ids=LOCALE_IDS)
@pytest.mark.parametrize("payload", [
    b'{"tool_name": "Read", "tool_input": {"file_path": "x"}}',
    b'{"tool_name":\n  "Read",\n  "tool_input": {"file_path": "x"}}',
    b'{"tool_name": "mcp__x__bash", "tool_input": {}}',
    b'{"tool_name": "Write", "tool_input": {"file_path": "a", "content": "{\\"tool_name\\": \\"Bash\\"}"}}',
    b'{"tool_name": "Read", "tool_input": {"file_path": "x\\"tool_name\\": \\"PowerShell\\""}}',
    "{\"tool_name\": \"Write\", \"tool_input\": {\"content\": \"caf\u00e9 \U0001F600\"}}".encode(),
    b'{"tool_name": "Write", "tool_input": {"content": "\xff"}}',
], ids=["read", "read-on-lines", "mcp-tool", "escaped-bash-in-content", "escaped-powershell-in-path",
        "emoji-in-content", "invalid-byte-in-content"])
def test_a_tool_that_is_not_a_shell_tool_passes_with_no_command(payload, locale, utf8_locale, on_feature):
    result = run_bytes(payload, on_feature, locale)
    assert result.returncode == 0, result.stderr.decode(errors="replace")
    assert result.stderr == b""


@pytest.mark.parametrize("locale", LOCALES, ids=LOCALE_IDS)
@pytest.mark.parametrize("payload", [b"", b"\n", b"\n\n"], ids=["nothing", "newline", "two-newlines"])
def test_an_empty_input_still_ends_with_exit_0(payload, locale, utf8_locale, on_feature):
    result = run_bytes(payload, on_feature, locale)
    assert result.returncode == 0, result.stderr.decode(errors="replace")
    assert result.stderr == b""


@pytest.mark.parametrize("locale", LOCALES, ids=LOCALE_IDS)
@pytest.mark.parametrize("tool", TOOLS)
def test_a_lone_backslash_before_a_newline_blocks(tool, locale, utf8_locale, on_feature):
    # Its joined text is empty: the hook cannot read a command out of it.
    result = run_bytes(shell_payload(b"\\\\\\n", tool), on_feature, locale)
    assert result.returncode == 2, result.stderr.decode(errors="replace")
    assert b"BLOCKED" in result.stderr


ALLOWED_HIGH_BYTES = {
    "emoji": "echo \U0001F600 hello".encode(),
    "accent": "git status # caf\u00e9".encode(),
    "accent-commit": "git commit -m 'na\u00efve \U0001F600'".encode(),
    "push-accent-branch": "git push origin caf\u00e9-feature".encode(),
    "emoji-long": b"echo '" + PAD + b" " + EMOJI + b"' ; git status",
    "accent-long": b"echo '" + PAD + " caf\u00e9".encode() + b"' ; git push origin my-feature",
}


@pytest.mark.parametrize("locale", LOCALES, ids=LOCALE_IDS)
@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", ALLOWED_HIGH_BYTES.values(), ids=ALLOWED_HIGH_BYTES.keys())
def test_an_allowed_command_with_an_emoji_or_an_accent_passes(command, tool, locale, utf8_locale, on_feature):
    result = run_bytes(shell_payload(command, tool), on_feature, locale)
    assert result.returncode == 0, result.stderr.decode(errors="replace")


@pytest.mark.parametrize("locale", LOCALES, ids=LOCALE_IDS)
def test_a_branch_name_with_an_accent_is_judged_as_before(locale, utf8_locale, tmp_path, gh):
    repo = make_repo(tmp_path / "accent", "f\u00e9-branch")
    git(repo, "branch", "d\u00e9j\u00e0")
    assert run_bytes(shell_payload(b"git push"), repo, locale).returncode == 0
    assert run_bytes(shell_payload("git push origin f\u00e9-branch".encode()), repo, locale).returncode == 0
    assert run_bytes(shell_payload("git push origin HEAD:main".encode()), repo, locale).returncode == 2
    delete = shell_payload("git branch -D d\u00e9j\u00e0".encode())
    blocked = run_bytes(delete, repo, locale)
    assert blocked.returncode == 2
    assert "no merged PR for 'd\u00e9j\u00e0'".encode() in blocked.stderr
    set_pr(gh, "d\u00e9j\u00e0", tip(repo, "d\u00e9j\u00e0"))
    assert run_bytes(delete, repo, locale).returncode == 0
    main_repo = make_repo(tmp_path / "accent-main", "main")
    assert run_bytes(shell_payload(b"git push"), main_repo, locale).returncode == 2


@pytest.mark.parametrize("locale", LOCALES, ids=LOCALE_IDS)
def test_a_project_folder_with_an_accent_is_judged_as_before(locale, utf8_locale, tmp_path):
    main_repo = make_repo(tmp_path / "caf\u00e9-main", "main")
    assert run_bytes(shell_payload(b"git push"), main_repo, locale).returncode == 2
    feature_repo = make_repo(tmp_path / "caf\u00e9-feature", "my-feature")
    assert run_bytes(shell_payload(b"git push"), feature_repo, locale).returncode == 0


# The Unicode spaces PowerShell reads as a word separator (the list in the hook).
UNICODE_SPACES = [0x85, 0xA0, 0x1680, *range(0x2000, 0x200B), 0x2028, 0x2029, 0x202F, 0x205F, 0x3000]
UNICODE_SPACE_IDS = [f"U+{c:04X}" for c in UNICODE_SPACES]


def with_space(command, char):
    return command.replace("\u2400", chr(char)).encode()


@pytest.mark.parametrize("locale", LOCALES, ids=LOCALE_IDS)
@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", [
    "git reset\u2400--hard",
    "git push origin\u2400main",
    "git\u2400reset --hard",
], ids=["before-the-option", "between-remote-and-main", "between-git-and-subcommand"])
@pytest.mark.parametrize("char", [0xA0, 0x2003, 0x3000], ids=["U+00A0", "U+2003", "U+3000"])
def test_a_command_with_a_unicode_space_is_blocked(char, command, tool, locale, utf8_locale, on_feature):
    result = run_bytes(shell_payload(with_space(command, char), tool), on_feature, locale)
    assert result.returncode == 2, result.stderr.decode(errors="replace")
    assert f"U+{char:04X}".encode() in result.stderr


@pytest.mark.parametrize("locale", LOCALES, ids=LOCALE_IDS)
@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", [
    "git branch -D done-branch\u2400#x other-branch",
    "git restore . ':!x\u2400--staged'",
    "git push --push-option=a\u2400b origin",
], ids=["branch-delete-comment", "restore-pathspec", "push-option"])
def test_a_unicode_space_does_not_make_the_hook_judge_another_text(command, tool, locale, utf8_locale, on_main):
    result = run_bytes(shell_payload(with_space(command, 0xA0), tool), on_main, locale)
    assert result.returncode == 2, result.stderr.decode(errors="replace")
    assert b"U+00A0" in result.stderr


@pytest.mark.parametrize("locale", LOCALES, ids=LOCALE_IDS)
@pytest.mark.parametrize("char", UNICODE_SPACES, ids=UNICODE_SPACE_IDS)
def test_each_unicode_space_of_the_list_is_blocked(char, locale, utf8_locale, on_feature):
    result = run_bytes(shell_payload(with_space("git reset\u2400--hard", char), "PowerShell"), on_feature, locale)
    assert result.returncode == 2, result.stderr.decode(errors="replace")
    assert f"U+{char:04X}".encode() in result.stderr
    assert b"plain space" in result.stderr


@pytest.mark.parametrize("locale", LOCALES, ids=LOCALE_IDS)
@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", [
    "echo hi\u2400there",
    "git commit -m 'fix\u2400the text'",
], ids=["harmless", "commit-message"])
@pytest.mark.parametrize("char", [0xA0, 0x2003], ids=["U+00A0", "U+2003"])
def test_a_harmless_command_with_a_unicode_space_is_blocked_with_its_code_point(char, command, tool, locale, utf8_locale, on_feature):
    result = run_bytes(shell_payload(with_space(command, char), tool), on_feature, locale)
    assert result.returncode == 2, result.stderr.decode(errors="replace")
    assert f"U+{char:04X}".encode() in result.stderr
    assert b"git commit -F" in result.stderr


# Near the list, and not on it: a command with these is judged as before.
NOT_UNICODE_SPACES = {
    "accent": "\u00e9", "em-dash": "\u2014", "emoji": "\U0001F600", "zero-width-space": "\u200b",
    "ideographic-comma": "\u3001", "word-joiner": "\u2060",
}


@pytest.mark.parametrize("locale", LOCALES, ids=LOCALE_IDS)
@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("char", NOT_UNICODE_SPACES.values(), ids=NOT_UNICODE_SPACES.keys())
def test_a_command_with_a_character_that_is_no_listed_space_is_judged_as_before(char, tool, locale, utf8_locale, on_feature):
    allowed = run_bytes(shell_payload(f"git commit -m 'fix {char} the text'".encode(), tool), on_feature, locale)
    assert allowed.returncode == 0, allowed.stderr.decode(errors="replace")
    blocked = run_bytes(shell_payload(f"git reset --hard {char}".encode(), tool), on_feature, locale)
    assert blocked.returncode == 2, blocked.stderr.decode(errors="replace")
    assert b"U+" not in blocked.stderr


# --- #461: F14, the mapping of `grep -n`'s line numbers back to readings ------
# Readings with a byte above 127 are asked of one `grep -n`; the number of each
# line it prints is mapped back to the reading's place among all readings.
def run_with_function_file(payload, project_dir, tmp_path, body):
    """The hook with a bash function file (BASH_ENV) that stands in for a program."""
    shim = tmp_path / "functions.sh"
    shim.write_bytes(body.encode("utf-8"))
    env = {**os.environ, **GIT_ENV, "CLAUDE_PROJECT_DIR": str(project_dir), "BASH_ENV": str(shim)}
    return _REAL_RUN([BASH, str(HOOK)], input=payload, capture_output=True, env=env,
                     cwd=str(project_dir), timeout=60)


@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", [
    "echo ok ; git reset --hard \u00e9",
    "echo ok ; echo plain ; git reset --hard \u00e9",
    "echo \u00e9 ; echo ok ; git reset --hard \u00e9",
    "git status ; echo \u00e9 ; echo ok ; git clean -f \u00e9",
    "echo a ; echo b ; echo c ; echo \u2014 ; echo d ; git checkout . \u00e9",
], ids=["one-high-after-one-ascii", "high-after-two-ascii", "high-between", "git-ascii-first", "high-after-many-ascii"])
def test_the_line_numbers_of_grep_map_back_to_the_readings(command, tool, on_feature):
    # sent as raw UTF-8: `\u00e9` as ASCII text would have no byte above 127
    result = run_bytes(shell_payload(command.encode(), tool), on_feature, None)
    assert result.returncode == 2, result.stderr.decode(errors="replace")


GREP_BATCH_OUTPUTS = {
    "binary-file": 'echo "Binary file (standard input) matches"',
    "error": 'echo "grep: something went wrong" >&2',
    "line-without-a-number": 'echo "git reset --hard"',
    "number-out-of-range": 'echo "9:git reset"',
    "number-zero": 'echo "0:git reset"',
    "not-a-number": 'echo "x1:git reset"',
}


@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("output", GREP_BATCH_OUTPUTS.values(), ids=GREP_BATCH_OUTPUTS.keys())
def test_grep_output_that_is_no_line_number_falls_back_to_one_reading_at_a_time(output, tool, on_feature, tmp_path):
    # Only the one `grep -nE` that is asked of every reading at once is replaced.
    # It leaves a marker file, so the cases cannot pass without reaching it.
    marker = tmp_path / "grep-was-called"
    body = (f'grep() {{ if [[ "$1" == -nE ]]; then : > "{marker.as_posix()}"; {output}; return 0; fi; '
            f'command grep "$@"; }}\n')
    # The last reading with a byte above 127 is harmless: a number below 1 that
    # the hook took as an index from the end would mark that one, not the reset.
    command = "echo ok ; echo \u00e9 ; git reset --hard \u00e9 ; echo \u00e9".encode()
    result = run_with_function_file(shell_payload(command, tool), on_feature, tmp_path, body)
    assert marker.exists(), "the stand-in for grep was not called"
    assert result.returncode == 2, result.stderr.decode(errors="replace")
    assert b"git reset --hard" in result.stderr


# --- #289: the timing (--guard-timing <commit>) -------------------------------
# Times the hook and the hook as it stood at <commit> on the same inputs, prints
# the rows and asserts that the hook is no slower at each. A measurement on
# this machine, not a CI gate: without the option it is skipped.
TIMING_RUNS, TIMING_OLD_RUNS, TIMING_TIMEOUT = 5, 3, 900
TIMED = {
    "echo hi": "echo hi",
    "git status": "git status",
    "three git segments": "git status && git log -1 && git diff --stat",
    "ten git segments": " && ".join(["git status"] * 10),
    "one line of 5,000": long_line(5_000),
    "one line of 20,000": long_line(20_000),
    "one line of 60,000": long_line(60_000),
    "500 short lines": short_lines(500),
    "a message of 3,000 and a push": f"git commit -m '{words(3000)}' && git push origin feat",
    "a message of 20,000 and a push": f"git commit -m '{words(20_000)}' && git push origin feat",
    "5,000 quoted words and a push": "git commit -m " + "'a' " * 5000 + "&& git push origin feat",
    "30 git segments of 1,990": " && ".join([f"git log -1 --grep '{words(1_973)}'"] * 30),
    "one segment of 20,000, a push at its end": f"echo {words(19_973)} git push origin feat",
    "40 lines with a dash": dash_lines(40),
    "40 lines with a dash, git status last": dash_lines(40, "git status"),
    "500 lines with a dash": dash_lines(500),
    "500 lines with a dash, git status last": dash_lines(500, "git status"),
}
FLOORS = {"bash that only exits": "exit 0", "bash with one empty awk": "awk 'BEGIN {}'"}


@pytest.fixture(scope="session")
def timing_hook(request, tmp_path_factory):
    commit = request.config.getoption("--guard-timing")
    if not commit:
        pytest.skip("runs only with --guard-timing")
    top = HOOK.parents[2]
    shown = _REAL_RUN(["git", "show", f"{commit}:{HOOK.relative_to(top).as_posix()}"],
                      cwd=top, capture_output=True, check=True)
    path = tmp_path_factory.mktemp("guard-timing") / HOOK.name
    path.write_bytes(shown.stdout)
    return commit, path


def _timed(args, payload, cwd):
    env = {**os.environ, **GIT_ENV, "CLAUDE_PROJECT_DIR": str(cwd)}
    start = time.perf_counter()
    result = _REAL_RUN(args, input=payload, capture_output=True, env=env, cwd=str(cwd),
                       timeout=TIMING_TIMEOUT)
    return time.perf_counter() - start, result


def _row(name, times):
    times = sorted(times)
    return f"{name}: median {times[len(times) // 2] * 1000:.0f} ms, worst {times[-1] * 1000:.0f} ms"


@pytest.mark.parametrize("name", FLOORS)
def test_timing_floor(name, timing_hook, on_feature, capsys):
    times = [_timed([BASH, "-c", FLOORS[name]], b"", on_feature)[0] for _ in range(TIMING_RUNS)]
    with capsys.disabled():
        print(f"\n[git-guardrails time] {_row(name, times)}")


@pytest.mark.parametrize("name", TIMED)
def test_timing_against_the_old_hook(name, timing_hook, on_feature, capsys):
    commit, old_hook = timing_hook
    body = {"hook_event_name": "PreToolUse", "tool_name": "Bash",
            "tool_input": {"command": TIMED[name], "description": "timing"}}
    # raw UTF-8: a dash sent as `\u2014` would have no byte above 127
    payload = json.dumps(body, ensure_ascii=False).encode("utf-8")
    new, old = [], []
    # the runs alternate, so a change in the machine's load falls on both
    for n in range(TIMING_RUNS):
        elapsed, result = _timed([BASH, str(HOOK)], payload, on_feature)
        assert result.returncode == 0, result.stderr.decode()
        new.append(elapsed)
        if n < TIMING_OLD_RUNS:
            elapsed, result = _timed([BASH, str(old_hook)], payload, on_feature)
            assert result.returncode == 0, result.stderr.decode()
            old.append(elapsed)
    with capsys.disabled():
        print(f"\n[git-guardrails time] {name} ({len(TIMED[name]):,} characters): "
              f"new {_row('', new)[2:]}; old at {commit} {_row('', old)[2:]}")
    assert sorted(new)[len(new) // 2] <= sorted(old)[len(old) // 2]


# --- #295: odd shell syntax next to a guarded verb ----------------------------
# The inputs of the check for #295, copied by a program and never typed: name,
# tool, command, and what the hook of f5ad685 did with it. Each command is run
# under both tools, since the hook reads every command the Bash way and the
# PowerShell way.
ODD_REFUSE = [
    ('F3 cited', 'Bash', '$(echo git `#(`) reset --hard', 'passes today'),
    ('F4 cited', 'Bash', '$(case x in x) echo git;; esac) reset --hard', 'passes today'),
    ('F4 cited nl', 'Bash', '$(echo git # (\n) reset --hard', 'passes today'),
    ('F6 cited a', 'Bash', 'git<<<x reset --hard', 'passes today'),
    ('F6 cited b', 'Bash', 'git<&0 reset --hard', 'passes today'),
    ('F6 cited c', 'Bash', 'git <&0 reset --hard', 'passes today'),
    ('F6 cited d', 'Bash', 'git <<< x reset --hard', 'passes today'),
    ('F7 cited a', 'Bash', '{"git",} reset --hard', 'passes today'),
    ('F7 cited b', 'Bash', '{g\\it,} reset --hard', 'passes today'),
    ('opt cited', 'Bash', 'git --icase-pathspecs reset --hard', 'passes today'),
    ('verb subst', 'Bash', 'git $(echo reset) --hard', 'passes today'),
    ('PS 1', 'PowerShell', "& $(if ($true) { 'git' }) reset --hard", 'refused today'),
    ('PS 2', 'PowerShell', "& ('g'+'it') reset --hard", 'refused today'),
    ('PS 3', 'PowerShell', "& @('git')[0] reset --hard", 'refused today'),
    ('PS 4', 'PowerShell', '& (gcm git) reset --hard', 'refused today'),
    ('PS 5', 'PowerShell', '& { git reset --hard }', 'refused today'),
    ('PS 6', 'PowerShell', "& ([string]::Join('', 'g', 'it')) reset --hard", 'refused today'),
    ('PS 7', 'PowerShell', 'git $("reset") --hard', 'refused today'),
    ('PS 8', 'PowerShell', "git ('re' + 'set') --hard", 'passes today'),
    ('PS 9', 'PowerShell', "git @('reset','--hard')", 'passes today'),
    ('PS 10', 'PowerShell', 'git ("reset") --hard', 'refused today'),
    ('F3 new 1', 'Bash', '$(echo git `#"`) reset --hard', 'passes today'),
    ('F3 new 2', 'Bash', '$(echo git ${x#(}) reset --hard', 'passes today'),
    ('F3 new 3', 'Bash', "$(echo git $'\\'') reset --hard", 'refused today'),
    ('F3 new 4', 'Bash', '`echo git \\`#(\\`` reset --hard', 'refused today'),
    ('F3 new 5', 'Bash', '$(echo git `#(`) -C /tmp/x reset --hard', 'passes today'),
    ('F3 new 6', 'Bash', '$(echo git `#(`) -C "/tmp/a b" reset --hard', 'passes today'),
    ('F3 new 7', 'Bash', '$(echo git `#(`) push origin main', 'passes today'),
    ('F3 new 8', 'Bash', '$(echo git `#(`) > /dev/null reset --hard', 'passes today'),
    ('F4 new 1', 'Bash', '$(if true; then echo git; fi) reset --hard', 'refused today'),
    ('F4 new 2', 'Bash', '$(case x in (x) echo git;; esac) clean -fd', 'refused today'),
    ('F4 new 3', 'Bash', '$(for i in git; do echo $i; done) reset --hard', 'refused today'),
    ('F4 new 4', 'Bash', '$(echo git # )\n) reset --hard', 'passes today'),
    ('F4 new 5', 'Bash', '$({ echo git; }) reset --hard', 'refused today'),
    ('F4 new 6', 'Bash', '$(case x in x) echo git;; esac) -c a.b=c reset --hard', 'passes today'),
    ('F4 new 7', 'Bash', '"$(case x in x) echo git;; esac)" reset --hard', 'refused today'),
    ('F4 new 8', 'Bash', '$(case x in x) echo git;; esac) checkout .', 'passes today'),
    ('F6 new 1', 'Bash', 'git<<<"a b" reset --hard', 'passes today'),
    ('F6 new 2', 'Bash', 'git <<< "a b" reset --hard', 'passes today'),
    ('F6 new 3', 'Bash', 'git < "a b" reset --hard', 'passes today'),
    ('F6 new 4', 'Bash', 'git > "a b" reset --hard', 'passes today'),
    ('F6 new 5', 'Bash', 'git <> f reset --hard', 'passes today'),
    ('F6 new 6', 'Bash', 'git<>f reset --hard', 'passes today'),
    ('F6 new 7', 'Bash', 'git 0<&- reset --hard', 'passes today'),
    ('F6 new 8', 'Bash', 'git < <(echo a b) reset --hard', 'refused today'),
    ('F6 new 9', 'Bash', 'git {fd}>/dev/null reset --hard', 'passes today'),
    ('F6 new 10', 'Bash', '<<<x git reset --hard', 'refused today'),
    ('F6 new 11', 'Bash', 'git &>> f reset --hard', 'refused today'),
    ('F6 new 12', 'Bash', "git < $'a b' reset --hard", 'refused today'),
    ('F6 new 13', 'Bash', 'git < a\\ b reset --hard', 'passes today'),
    ('F6 new 14', 'Bash', 'git reset <<< x --hard', 'refused today'),
    ('F6 new 15', 'Bash', 'git reset < "a b" --hard', 'refused today'),
    ('F7 new 1', 'Bash', "{'git','reset','--hard'}", 'passes today'),
    ('F7 new 2', 'Bash', '{"git",reset,--hard}', 'passes today'),
    ('F7 new 3', 'Bash', '{g"i"t,} -C /tmp reset --hard', 'passes today'),
    ('F7 new 4', 'Bash', 'g{"it",} reset --hard', 'passes today'),
    ('F7 new 5', 'Bash', '{{"git",},} reset --hard', 'passes today'),
    ('F7 new 6', 'Bash', "{$'git',} reset --hard", 'refused today'),
    ('F7 new 7', 'Bash', 'git {"reset",--hard}', 'passes today'),
    ('F7 new 8', 'Bash', 'git reset {"--hard",}', 'refused today'),
    ('F7 new 9', 'Bash', '{"git",} "reset" --hard', 'passes today'),
    ('F7 new 10', 'Bash', '/usr/bin/{"git",} reset --hard', 'passes today'),
    ('verb new 1', 'Bash', 'git `echo reset` --hard', 'passes today'),
    ('verb new 2', 'Bash', "git $'reset' --hard", 'refused today'),
    ('verb new 3', 'Bash', "git $'\\x72eset' --hard", 'passes today'),
    ('verb new 4', 'Bash', 'git $V --hard', 'passes today'),
    ('verb new 5', 'Bash', 'git ${V:-reset} --hard', 'passes today'),
    ('verb new 6', 'Bash', 'git rese{t,} --hard', 'refused today'),
    ('verb new 7', 'Bash', 'git $(printf re)set --hard', 'passes today'),
    ('opt new 1', 'Bash', 'git --no-advice reset --hard', 'passes today'),
    ('opt new 2', 'Bash', 'git --glob-pathspecs reset --hard', 'passes today'),
    ('opt new 3', 'Bash', 'git --config-env=a.b=C reset --hard', 'passes today'),
    ('opt new 4', 'Bash', 'git --attr-source HEAD reset --hard', 'passes today'),
    ('opt new 5', 'Bash', 'git --config-env a.b=C reset --hard', 'passes today'),
    ('verb new 8', 'Bash', 'git -C $D $V --hard', 'passes today'),
    ('verb new 9', 'Bash', 'git -C $(pwd) $(echo reset) --hard', 'passes today'),
]

ODD_HARMLESS = [
    ('ok 1', 'Bash', 'git push -u origin feature/x > out.txt 2>&1', 'passes today'),
    ('ok 2', 'Bash', "git log --format='%h (%an) %s' -5", 'passes today'),
    ('ok 3', 'Bash', 'for f in a b; do echo $f; done; git status', 'passes today'),
    ('ok 4', 'Bash', 'git reset --soft HEAD~1', 'passes today'),
    ('ok 5', 'Bash', 'git checkout -b feature/y $(git merge-base a b)', 'passes today'),
    ('ok 6', 'Bash', "gh pr list --json number --jq '.[] | select(.x) | .number'", 'passes today'),
    ('ok 7', 'Bash', 'git restore --staged .', 'passes today'),
    ('ok 8', 'Bash', 'echo "(clean) build" > log.txt', 'passes today'),
    ('ok 9', 'PowerShell', '$b = git branch --show-current; if ($b) { git push -u origin $b }', 'passes today'),
    ('ok 10', 'Bash', "git branch --format='%(refname:short)'", 'passes today'),
    ('ok 11', 'Bash', 'git -C "$(pwd)" status', 'passes today'),
    ('ok 13', 'Bash', 'for r in a b; do git -C C:/x/$r grep -n lanes origin/main; done', 'passes today'),
    ('ok 14', 'Bash', 'git -C "$R" log -1 --format=%h main', 'passes today'),
    ('ok 15', 'Bash', 'git -C $(git rev-parse --show-toplevel) log main', 'passes today'),
    ('ok 16', 'PowerShell', 'git -C (Get-Location).Path log -3 main', 'passes today'),
    ('ok 12', 'Bash', 'git $(echo log) -3', 'passes today'),
]


def test_the_odd_syntax_inputs_are_all_here():
    assert (len(ODD_REFUSE), len(ODD_HARMLESS)) == (76, 16)


@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", [row[2] for row in ODD_REFUSE], ids=[row[0] for row in ODD_REFUSE])
def test_odd_syntax_next_to_a_guarded_verb_blocks(command, tool, on_feature):
    result = run_hook(command, project_dir=on_feature, tool=tool)
    assert result.returncode == 2, result.stderr.decode()
    assert b"could not read the command" not in result.stderr


@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", [row[2] for row in ODD_HARMLESS], ids=[row[0] for row in ODD_HARMLESS])
def test_odd_syntax_in_a_harmless_command_passes(command, tool, on_feature):
    result = run_hook(command, project_dir=on_feature, tool=tool)
    assert result.returncode == 0, result.stderr.decode()


# More of each class, beyond the inputs above.
ODD_MORE = [
    "$(echo git `#)`) clean -fd",
    "$(case y in y) echo git;; esac) restore .",
    "git<<<'a b' clean -f",
    "git 2<&- checkout .",
    "{\"git\",} clean -f",
    "git `printf reset` --hard",
    "git --no-such-option reset --hard",
    "git --no-such-option=x clean -f",
    "$(echo git) <a reset> b --hard",
    "\"$g\" <a reset> b --hard",
    "git <a reset> b --hard",
]


@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", ODD_MORE)
def test_more_odd_syntax_of_each_class_blocks(command, tool, on_feature):
    result = run_hook(command, project_dir=on_feature, tool=tool)
    assert result.returncode == 2, result.stderr.decode()


# Prose with a placeholder in angle brackets, in a text that a here-document
# writes: the shell reads the brackets as redirections, which are no words.
PLACEHOLDER_PROSE = [
    "cat > n.md <<'E'\nWork in the <main checkout> on main\nE\ngit push -u origin",
    "cat > n.md <<'E'\nThe <main checkout> stays on main\nE\ngit add n.md && git push -u origin",
]


@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", PLACEHOLDER_PROSE)
def test_a_placeholder_in_prose_passes(command, tool, on_feature):
    result = run_hook(command, project_dir=on_feature, tool=tool)
    assert result.returncode == 0, result.stderr.decode()


# The same, with main checked out: a guarded verb in the prose is no bare push.
PLACEHOLDER_PROSE_ON_MAIN = [
    "cat > n.md <<'E'\nIn the <main checkout>: push nothing, reset nothing.\nE",
    "cat > n.md <<'E'\nAsk before a <force push> to a branch.\nE",
    "cat > n.md <<'E'\nThe <main checkout> push stays manual\nE",
]


@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", PLACEHOLDER_PROSE_ON_MAIN)
def test_a_placeholder_in_prose_passes_with_main_checked_out(command, tool, on_main):
    result = run_hook(command, project_dir=on_main, tool=tool)
    assert result.returncode == 0, result.stderr.decode()


# The further inputs of the second check for #295 (the planner's count at
# 9963834): the reader of that head refused each, and a narrower one has to too.
ODD_REFUSE_2 = [
    "$G $(echo push) origin main",
    "$G `echo push` origin main",
    "$(which git) checkout .",
    "`which git` checkout .",
    "( $G checkout . )",
    "( $G checkout \")\" . )",
    "$G checkout \";\" .",
    "echo '`'; $G checkout .",
    "echo '`'; `which git` checkout .",
    "$(printf git) -C $P checkout .",
    "$G -C $P checkout .",
    "$G $(:)checkout .",
    "(exec $G checkout .)",
    "$(echo $G) checkout .",
    "( `which git` checkout . )",
    "echo \")\"; ( $G checkout . )",
    "f() { $G checkout . ; }",
    "$G -c $X=1 checkout .",
    "(command $G checkout .)",
    "(g=git; $g checkout .)",
    "$G $(echo reset) --hard",
    "$G \"$(echo reset)\" --hard",
    "$(echo git) $(echo reset) --hard",
    "\"$(which git)\" checkout -- .",
    "$G checkout $(echo .)",
    "( $G checkout $(echo .) )",
    "$G checkout -- `echo .`",
    "bash -c \"$G checkout .\"",
    "bash -c \"(cd x; $G checkout .)\"",
    "$G checkout -q ';' .",
    "$G -C \"$P\" checkout .",
    "$G -C \"$(pwd)\" checkout .",
    "`which git` -C $P push origin main",
    "(cd x && $G push origin main)",
]


def test_the_second_odd_syntax_inputs_are_all_here():
    assert len(ODD_REFUSE_2) == 34


@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", ODD_REFUSE_2)
def test_odd_syntax_of_the_second_check_blocks(command, tool, on_feature):
    result = run_hook(command, project_dir=on_feature, tool=tool)
    assert result.returncode == 2, result.stderr.decode()
    assert b"could not read the command" not in result.stderr


# A push with -C and the folder in a variable, as role sessions push their
# state: the -C folder decides, not the project folder, which is on main here.
DASH_C_VARIABLE_PUSHES = [
    'git -C "$P" push -q',
    'git -C $P push -q',
    'git -C "$P/st" push -q; echo "exit $?"',
    'git -C "$p\\st" push -q',
    'git -C $env:USERPROFILE\\x push -q',
]


@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", DASH_C_VARIABLE_PUSHES)
def test_a_push_with_dash_C_in_a_variable_passes_with_main_checked_out(command, tool, on_main):
    result = run_hook(command, project_dir=on_main, tool=tool)
    assert result.returncode == 0, result.stderr.decode()


# Prose with a full stop right after a closing backtick, before a guarded verb.
DOT_AFTER_BACKTICK_PROSE_ON_MAIN = [
    "cat > n.md <<'E'\nIt's `x`. Push it to `main`.\nE",
    "cat > n.md <<'E'\nIt's `make`. Push to `main`, never.\nE",
]


@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", DOT_AFTER_BACKTICK_PROSE_ON_MAIN)
def test_a_full_stop_after_a_backtick_in_prose_passes_with_main_checked_out(command, tool, on_main):
    result = run_hook(command, project_dir=on_main, tool=tool)
    assert result.returncode == 0, result.stderr.decode()


# The same full stop where the substitution is no plain text, or where the
# word before it could be git: still refused.
DOT_AFTER_SUBSTITUTION_REFUSED = [
    "$(echo git -C /tmp/ `#(`). reset --hard",
    "`echo git -C /tmp/`. reset --hard",
    "$G `true`. reset --hard",
    "$G -C `echo /tmp/`. reset --hard",
    "$G -C $(echo /tmp/). checkout .",
    "$(cat f). reset --hard",
    "`cat f`. checkout .",
    "$(echo gi; echo t). reset --hard",
]


@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", DOT_AFTER_SUBSTITUTION_REFUSED)
def test_a_full_stop_after_a_substitution_that_could_be_git_blocks(command, tool, on_feature):
    result = run_hook(command, project_dir=on_feature, tool=tool)
    assert result.returncode == 2, result.stderr.decode()


# A push of a folder on a feature branch, with -C, inside a plain block in
# curly brackets, while the project folder is on main: {W} is that folder,
# written out in full or relative to the project folder.
BLOCK_PUSHES = [
    ("PowerShell", "git add x; if ($?) {{ git -C {W} push -q }}"),
    ("PowerShell", "git add x; if ($?) {{ git -C {W} push -q; git -C {W} log --oneline -1 }}"),
    ("PowerShell", 'if ($?) {{ git -C "{W}" push -q }}'),
    ("PowerShell", "git -C {W} commit -q -m x; if ($?) {{ git -C {W} push }}"),
    ("Bash", "{{ git -C {W} push -q; }}"),
]


@pytest.mark.parametrize("relative", [False, True], ids=["full", "relative"])
@pytest.mark.parametrize("tool,command", BLOCK_PUSHES)
def test_a_push_with_dash_C_in_a_curly_block_passes_with_main_checked_out(tool, command, relative, on_main, worktree_on_feature):
    where = f"../{worktree_on_feature.name}" if relative else worktree_on_feature.as_posix()
    result = run_hook(command.format(W=where), project_dir=on_main, tool=tool)
    assert result.returncode == 0, result.stderr.decode()


# Beside it, refused: a block whose command could be git, a bare push from a
# block in a project folder on main, a push that names main, and curly
# brackets that touch a word or follow a dollar sign.
BLOCK_REFUSED = [
    ("Bash", "{{ $G checkout . ; }}", "feature"),
    ("PowerShell", "if ($?) {{ & $G checkout . }}", "feature"),
    ("PowerShell", "if ($?) {{ git checkout . }}", "feature"),
    ("Bash", "{{ git push -q; }}", "main"),
    ("PowerShell", "if ($?) {{ git -C {W} push origin main }}", "main"),
    ("Bash", "${{G}} checkout .", "feature"),
    ("Bash", "$G {{checkout,.}}", "feature"),
]


@pytest.mark.parametrize("tool,command,project", BLOCK_REFUSED)
def test_a_curly_block_that_could_hide_git_blocks(tool, command, project, on_main, on_feature, worktree_on_feature):
    folder = on_main if project == "main" else on_feature
    result = run_hook(command.format(W=worktree_on_feature.as_posix()), project_dir=folder, tool=tool)
    assert result.returncode == 2, result.stderr.decode()


# A full stop right after a backtick that quotes a git command, in prose.
DOT_AFTER_GIT_IN_BACKTICKS_PROSE_ON_MAIN = [
    "cat > n.md <<'E'\nIt's `git fetch`. Push it to `main`.\nE",
    "cat > n.md <<'E'\nIt's `git status`. Push to `main`, never.\nE",
]


@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", DOT_AFTER_GIT_IN_BACKTICKS_PROSE_ON_MAIN)
def test_a_full_stop_after_a_quoted_git_command_in_prose_passes_with_main_checked_out(command, tool, on_main):
    result = run_hook(command, project_dir=on_main, tool=tool)
    assert result.returncode == 0, result.stderr.decode()


# The same full stop, where the substitution prints git and its options.
DOT_AFTER_GIT_SUBSTITUTION_REFUSED = [
    "`echo git -C /tmp/`. --no-pager reset --hard",
    "$(echo git -C /tmp/). checkout .",
    "$(echo git --namespace=x). clean -fd",
    "`printf 'git -C /tmp/'`. restore .",
    # a full stop that is a word of its own: the value of the option printed
    "$(echo git -C) . reset --hard",
    "$(echo git -C) . checkout .",
    "$(echo git --work-tree) . clean -fd",
    "$(echo git -C) .. reset --hard",
    "$(printf 'git -C') . restore .",
    "`echo git -C` . reset --hard",
]


# A word that ends in git, then a long guarded flag: the flag is no option of
# git's own, so it stays.
GIT_SUFFIX_THEN_GUARDED_FLAG = [
    "git clean -d -e .git --force -q",
    "git reset :/git --hard -q",
    "git restore --staged -s :/git --worktree .",
    "git clean -d -e git --force -q",
    "git reset /usr/bin/git --hard -q",
]


@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", GIT_SUFFIX_THEN_GUARDED_FLAG)
def test_a_guarded_flag_after_a_word_ending_in_git_blocks(command, tool, on_feature):
    result = run_hook(command, project_dir=on_feature, tool=tool)
    assert result.returncode == 2, result.stderr.decode()


# A lone curly bracket that is no block: an argument, or an option's value.
CURLY_AS_A_WORD_REFUSED = [
    "( $(echo git) 2>/dev/null clean -e } -fdx )",
    "{ $(echo git) 2>/dev/null clean -e } -fdx; }",
    "( $(echo git) 2>/dev/null push -o } origin main )",
    "( $(echo git) 2>/dev/null reset -q } --hard )",
    "$G -C { reset --hard",
    "$G -C { checkout .",
]


@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", CURLY_AS_A_WORD_REFUSED)
def test_a_curly_bracket_that_is_a_word_blocks(command, tool, on_feature):
    result = run_hook(command, project_dir=on_feature, tool=tool)
    assert result.returncode == 2, result.stderr.decode()


# git's own global flags of two dashes, after a word before git.
PREFIXED_GLOBAL_FLAGS_REFUSED = [
    "env X=1 git --no-advice reset --hard",
    "X=1 git --glob-pathspecs checkout .",
    "command git --noglob-pathspecs clean -fd",
    "nice git --icase-pathspecs restore .",
    "time git --no-lazy-fetch reset --hard",
]


@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", PREFIXED_GLOBAL_FLAGS_REFUSED)
def test_a_global_flag_after_a_prefix_word_blocks(command, tool, on_feature):
    result = run_hook(command, project_dir=on_feature, tool=tool)
    assert result.returncode == 2, result.stderr.decode()


@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", ["git branch -d old-git --force other", "git branch -d git --force other"])
def test_a_force_flag_after_a_branch_ending_in_git_is_checked(command, tool, repo_with_branch):
    result = run_hook(command, project_dir=repo_with_branch, tool=tool)
    assert result.returncode == 2, result.stderr.decode()


@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", DOT_AFTER_GIT_SUBSTITUTION_REFUSED)
def test_a_full_stop_after_a_substitution_that_prints_git_blocks(command, tool, on_feature):
    result = run_hook(command, project_dir=on_feature, tool=tool)
    assert result.returncode == 2, result.stderr.decode()


# An escaped redirection sign before `&` or `|`: the sign is a plain word and
# the `&` or `|` still ends the command.
ESCAPED_SIGN_BEFORE_SEPARATOR_REFUSED = [
    "echo \\<& git reset --hard",
    ": \\<& git checkout .",
    "x \\<& git clean -fdx",
    "echo \\>& git reset --hard",
    "echo \\>| git reset --hard",
    "echo \\<&git restore .",
    "echo x\\\\\\<& git reset --hard",
]


# Two backslashes before the sign: the first escapes the second, and the pair
# is a real redirection, so it is reduced as before.
ESCAPED_BACKSLASH_BEFORE_PAIR_REFUSED = [
    "git -c a.b=x\\\\>&2 push --force origin main",
    "git -c a.b=x\\\\&>f reset --hard",
    "git -c a.b=x\\\\>|f reset --hard",
    "git --git-dir=x\\\\<&0 reset --hard",
    "git -c a.b=x\\\\\\\\>&2 clean -fdx",
    # A backslash is no escape in PowerShell: the pair is read reduced too.
    "git -c a.b=x\\>&1 push --force origin main",
    "git -c a.b=x\\>&1 reset --hard",
    "git --git-dir=x\\>&1 checkout .",
]


# The code review of PR #529 at 567c94c: inputs of the ticket's classes that
# passed. Quoted or escaped text is text, never a mark (F1 to F4).
REVIEW_QUOTED_TEXT_REFUSED = [
    'git <<< "a\\" b" reset --hard',
    '{"git",} -C "/tmp/a\\" b" reset --hard',
    'git <<< "a\\"b c" reset --hard',
    "git <<< 'a'\\''b c' reset --hard",
    "eval \"git <<< 'a b' reset --hard\"",
    'git <<< "x <" reset --hard',
    'git -c "a.b=<" $V --hard',
    '{"git",} clean -e "<" -fdx',
    '$G <<< ">" reset --hard',
    '$(case x in x) echo git;; esac) -c "a.b=<" reset --hard',
    '{"git",} clean -e \\; -fdx',
    '( {"git",} clean -e \\) -fdx )',
    "git <<< a\\;b reset --hard",
    "git <<< a\\(b reset --hard",
    "$G </dev/null clean -e \\; -fdx",
    "( $G </dev/null clean -e \\) -fdx )",
    '{"git",clean,-e,\\;,-fdx}',
    'git -C "" $V --hard',
    '{"git",} -C "" reset --hard',
    '{"git",} <<< "" reset --hard',
    '$G -C "" reset --hard',
    '$G <<< "" reset --hard',
]

# F5, F6, F7, F10, F11, F12: values, full stops, names and separators.
REVIEW_OTHER_REFUSED = [
    "git --git-dir=$(git rev-parse --git-dir) $V --hard",
    "git -C `git rev-parse --show-toplevel` $V --hard",
    "$(echo git -C /tmp/). <<< x reset --hard",
    "$(cat f). </dev/null reset --hard",
    "/usr/bin/gi? <<< x reset --hard",
    "bash -c 'git <<< x reset --hard'",
    "bash -c '$G <<< x reset --hard'",
    'exec -c git <<< "a b" reset --hard',
    "git reset $(case x in x) echo HEAD;; esac) --hard",
    "git clean ${x:+;} -fdx",
    "git reset $(echo HEAD # )\n) --hard",
    "( $G </dev/null clean < $(echo x) -fdx )",
    # the builder's security review of the answer round: a value whose bracket
    # never closes stays one word, and the look-back passes a redirection
    "git -c a.b={ $V --hard",
    "git -c a.b=${X:-{} $V --hard",
    "git --git-dir=x{ $V --hard",
    "$(echo git -c) 2>/dev/null a.b=c reset --hard",
    "$(echo git -C) 2>/dev/null . checkout .",
]


@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", REVIEW_QUOTED_TEXT_REFUSED + REVIEW_OTHER_REFUSED)
def test_a_review_input_of_pr_529_blocks(command, tool, on_feature):
    result = run_hook(command, project_dir=on_feature, tool=tool)
    assert result.returncode == 2, result.stderr.decode()


# F8: an odd reading keeps its folder option, so a push that names no branch
# is judged by that folder's branch.
@pytest.mark.parametrize("tool", TOOLS)
def test_an_odd_push_is_judged_by_its_dash_C_folder(tool, on_feature, on_main):
    result = run_hook(f"git <<<x -C {on_main.as_posix()} push", project_dir=on_feature, tool=tool)
    assert result.returncode == 2, result.stderr.decode()


# F9: an odd reading of a forced delete keeps what the merged-PR check reads.
@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", ['git <<< x branch -D done "#wip"', "git <<< x branch -D $b"])
def test_an_odd_force_delete_keeps_its_names(command, tool, on_feature, gh):
    for name in ("done", "#wip", "b"):
        git(on_feature, "branch", name)
    set_pr(gh, "done", tip(on_feature, "done"))
    set_pr(gh, "b", tip(on_feature, "b"))
    result = run_hook(command, project_dir=on_feature, tool=tool)
    assert result.returncode == 2, result.stderr.decode()


# F13: PowerShell's own escape character before a redirection sign.
def test_a_powershell_escape_before_a_pair_blocks(on_feature):
    result = run_hook("echo `<& git reset --hard", project_dir=on_feature, tool="PowerShell")
    assert result.returncode == 2, result.stderr.decode()


# The planner's third count: a git call that ends a bracket after a separator
# inside it, with the project folder on main.
COUNT3_HARMLESS_ON_MAIN = [
    "(cd a && git status)",
    "x=$(cat a | git mktree)",
    "x=$(cat a; git status)",
    "x=`cat a | git mktree`",
    "(git status)",
    "x=$(git status)",
    "(cd a && git status -s)",
    "(cd a && git status; ls)",
    "x=$(cat a | git mktree )",
]
COUNT3_REFUSED_ON_MAIN = [
    "(cd a && git push)",
    "x=$(cat a | git push)",
    "(cd a && git $V)",
]
COUNT3_REFUSED = [
    "(cd a && git checkout .)",
    "(cd a && $G checkout .)",
    "git $(true; echo checkout) .",
    "git $(true && echo push) origin main",
    "$(true; echo git) checkout .",
    "(cd a; git $(echo checkout) .)",
    "git `true; echo checkout` .",
]


@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", COUNT3_HARMLESS_ON_MAIN)
def test_a_git_call_that_ends_a_bracket_passes_with_main_checked_out(command, tool, on_main):
    result = run_hook(command, project_dir=on_main, tool=tool)
    assert result.returncode == 0, result.stderr.decode()


@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", COUNT3_REFUSED_ON_MAIN)
def test_a_guarded_call_that_ends_a_bracket_blocks_with_main_checked_out(command, tool, on_main):
    result = run_hook(command, project_dir=on_main, tool=tool)
    assert result.returncode == 2, result.stderr.decode()


@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", COUNT3_REFUSED)
def test_a_guarded_call_inside_a_bracket_blocks(command, tool, on_feature):
    result = run_hook(command, project_dir=on_feature, tool=tool)
    assert result.returncode == 2, result.stderr.decode()


@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", [
    "git --shallow-file x $(printf re)set --hard",
    "git --shallow-file x `printf re`set --hard",
])
def test_a_shallow_file_value_does_not_hide_an_odd_verb(command, tool, on_feature):
    result = run_hook(command, project_dir=on_feature, tool=tool)
    assert result.returncode == 2, result.stderr.decode()


@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", ESCAPED_BACKSLASH_BEFORE_PAIR_REFUSED)
def test_an_escaped_backslash_before_a_pair_blocks(command, tool, on_feature):
    result = run_hook(command, project_dir=on_feature, tool=tool)
    assert result.returncode == 2, result.stderr.decode()


@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", ESCAPED_SIGN_BEFORE_SEPARATOR_REFUSED)
def test_an_escaped_sign_before_a_separator_blocks(command, tool, on_feature):
    result = run_hook(command, project_dir=on_feature, tool=tool)
    assert result.returncode == 2, result.stderr.decode()


# Two more two-dash global options of git's own.
MORE_GLOBAL_OPTIONS_REFUSED = [
    "git --shallow-file x reset --hard",
    "git --shallow-file=x reset --hard",
    "env X=1 git --no-literal-pathspecs reset --hard",
    "env X=1 git --shallow-file x checkout .",
]


@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("command", MORE_GLOBAL_OPTIONS_REFUSED)
def test_more_global_options_of_git_block(command, tool, on_feature):
    result = run_hook(command, project_dir=on_feature, tool=tool)
    assert result.returncode == 2, result.stderr.decode()


# --- #614: the desktop app's terminal tool is a shell tool too ------------------
# `mcp__terminal__run_in_terminal` types a command into a tab of the Terminal
# panel. Its folder is the tab's, and the hook cannot know it: the top-level cwd
# of the hook input and CLAUDE_PROJECT_DIR both say nothing about it.
TERMINAL = "mcp__terminal__run_in_terminal"


@pytest.mark.parametrize("command", [
    "git reset --hard", "git clean -fd", "git checkout .", "git restore .",
    "git push origin main", "git branch -D no-such-branch",
])
def test_a_guarded_command_is_refused_from_the_terminal_tool(command, on_feature):
    result = run_hook(command, project_dir=on_feature, tool=TERMINAL)
    assert result.returncode == 2, result.stderr.decode()


@pytest.mark.parametrize("command", ["git status", "echo hi", "git push origin my-feature", "git log -1"])
def test_an_ordinary_command_passes_from_the_terminal_tool(command, on_feature):
    result = run_hook(command, project_dir=on_feature, tool=TERMINAL)
    assert result.returncode == 0, result.stderr.decode()


@pytest.mark.parametrize("tool_input", [{"description": "x"}, {}, {"cwd": "/tmp"}])
def test_terminal_tool_input_with_no_command_is_refused(tool_input):
    payload = json.dumps({"tool_name": TERMINAL, "tool_input": tool_input})
    result = run_payload(payload)
    assert result.returncode == 2, result.stderr.decode()


@pytest.mark.parametrize("name", ["mcp__terminal__list_tabs", TERMINAL + "_history", "Read"])
def test_another_tool_with_no_command_still_ends_with_exit_0(name):
    result = run_payload(json.dumps({"tool_name": name, "tool_input": {"description": "x"}}))
    assert result.returncode == 0, result.stderr.decode()


@pytest.mark.parametrize("command", ["git push", "git push -u origin", "git push origin HEAD", "git push origin @"])
@pytest.mark.parametrize("fixture", ["on_main", "on_feature"])
def test_a_push_naming_no_branch_is_refused_from_the_terminal_tool_whatever_is_checked_out(command, fixture, request):
    repo = request.getfixturevalue(fixture)
    result = run_hook(command, project_dir=repo, tool=TERMINAL)
    assert result.returncode == 2, result.stderr.decode()
    assert b"name the branch" in result.stderr


def test_the_cwd_of_the_hook_input_does_not_save_a_bare_push_from_the_terminal_tool(on_feature):
    result = run_hook("git push", project_dir=on_feature, tool=TERMINAL, hook_cwd=on_feature)
    assert result.returncode == 2, result.stderr.decode()


@pytest.mark.parametrize("command", ["git push", "git push -u origin", "git push origin HEAD"])
def test_a_push_naming_no_branch_with_dash_C_is_judged_as_before_from_the_terminal_tool(command, on_main, on_feature):
    on_feature_ok = run_hook(command.replace("git", f'git -C "{on_feature.as_posix()}"', 1),
                             project_dir=on_main, tool=TERMINAL)
    assert on_feature_ok.returncode == 0, on_feature_ok.stderr.decode()
    on_main_blocked = run_hook(command.replace("git", f'git -C "{on_main.as_posix()}"', 1),
                               project_dir=on_feature, tool=TERMINAL)
    assert on_main_blocked.returncode == 2, on_main_blocked.stderr.decode()


@pytest.mark.parametrize("fixture", ["on_main", "on_feature"])
def test_a_push_naming_a_feature_branch_still_passes_from_the_terminal_tool(fixture, request):
    repo = request.getfixturevalue(fixture)
    result = run_hook("git push -u origin my-feature", project_dir=repo, tool=TERMINAL)
    assert result.returncode == 0, result.stderr.decode()


@pytest.mark.parametrize("fixture", ["on_main", "on_feature"])
def test_a_force_delete_with_no_dash_C_is_refused_from_the_terminal_tool(fixture, request, gh, repo_with_branch):
    set_pr(gh, "done-branch", tip(repo_with_branch, "done-branch"))
    project = request.getfixturevalue(fixture)
    result = run_hook("git branch -D done-branch", project_dir=project, tool=TERMINAL)
    assert result.returncode == 2, result.stderr.decode()
    assert b"-C" in result.stderr


@pytest.mark.parametrize("fixture", ["on_main", "on_feature"])
def test_a_force_delete_with_dash_C_is_judged_as_before_from_the_terminal_tool(fixture, request, gh, repo_with_branch):
    project = request.getfixturevalue(fixture)
    command = f'git -C "{repo_with_branch.as_posix()}" branch -D done-branch'
    without_pr = run_hook(command, project_dir=project, tool=TERMINAL)
    assert without_pr.returncode == 2
    assert b"no merged PR for 'done-branch'" in without_pr.stderr
    set_pr(gh, "done-branch", tip(repo_with_branch, "done-branch"))
    with_pr = run_hook(command, project_dir=project, tool=TERMINAL)
    assert with_pr.returncode == 0, with_pr.stderr.decode()


def test_a_branch_command_that_is_not_a_force_delete_passes_from_the_terminal_tool(on_feature):
    result = run_hook("git branch -a", project_dir=on_feature, tool=TERMINAL)
    assert result.returncode == 0, result.stderr.decode()


def test_a_long_input_from_the_terminal_tool_is_read_the_same(on_feature):
    command = "echo " + "a " * 1100 + "; git push"
    result = run_hook(command, project_dir=on_feature, tool=TERMINAL)
    assert result.returncode == 2, result.stderr.decode()
    assert b"name the branch" in result.stderr


@pytest.mark.parametrize("tool", TOOLS)
def test_the_terminal_tools_name_in_a_command_makes_no_terminal_call(tool, on_feature):
    # the name in the command's own text (its quotes arrive escaped) names no tool
    result = run_hook(f'echo "{TERMINAL}" ; git push', project_dir=on_feature, tool=tool)
    assert result.returncode == 0, result.stderr.decode()


# From the terminal tool, a -C counts only when its value is a full path written
# out: nothing the shell still has to fill in, and no relative folder, whose
# meaning depends on the folder the command runs in. Any other value is read as
# if no -C was given.
UNFIXED_FOLDERS = [".", "../x", "sub/dir", '"$PWD"', "~/repo", '"$(pwd)"', "/tmp/*", "${HOME}",
                   "/tmp/!x", "C:/%TEMP%"]


@pytest.mark.parametrize("folder", UNFIXED_FOLDERS)
@pytest.mark.parametrize("fixture", ["on_main", "on_feature"])
def test_a_push_naming_no_branch_with_a_dash_C_that_fixes_no_folder_is_refused_from_the_terminal_tool(folder, fixture, request):
    project = request.getfixturevalue(fixture)
    result = run_hook(f"git -C {folder} push", project_dir=project, tool=TERMINAL)
    assert result.returncode == 2, result.stderr.decode()
    assert b"full path" in result.stderr


@pytest.mark.parametrize("folder", UNFIXED_FOLDERS)
@pytest.mark.parametrize("fixture", ["on_main", "on_feature"])
def test_a_force_delete_with_a_dash_C_that_fixes_no_folder_is_refused_from_the_terminal_tool(folder, fixture, request, gh, repo_with_branch):
    set_pr(gh, "done-branch", tip(repo_with_branch, "done-branch"))
    project = request.getfixturevalue(fixture)
    result = run_hook(f"git -C {folder} branch -D done-branch", project_dir=project, tool=TERMINAL)
    assert result.returncode == 2, result.stderr.decode()
    assert b"full path" in result.stderr


@pytest.mark.parametrize("folder", [".", "../x", '"$PWD"', "~/repo"])
@pytest.mark.parametrize("fixture", ["on_main", "on_feature"])
def test_a_push_naming_a_feature_branch_passes_with_any_dash_C_from_the_terminal_tool(folder, fixture, request):
    project = request.getfixturevalue(fixture)
    result = run_hook(f"git -C {folder} push -u origin my-feature", project_dir=project, tool=TERMINAL)
    assert result.returncode == 0, result.stderr.decode()


def test_a_dash_C_that_fixes_no_folder_is_still_judged_as_before_from_bash_and_powershell(on_main, on_feature):
    for tool in TOOLS:
        ok = run_hook("git -C . push", project_dir=on_feature, tool=tool)
        assert ok.returncode == 0, ok.stderr.decode()
        blocked = run_hook("git -C . push", project_dir=on_main, tool=tool)
        assert blocked.returncode == 2, blocked.stderr.decode()


def test_a_full_path_in_a_quoted_dash_C_still_counts_from_the_terminal_tool(on_main, on_feature):
    ok = run_hook(f'git -C "{on_feature.as_posix()}" push', project_dir=on_main, tool=TERMINAL)
    assert ok.returncode == 0, ok.stderr.decode()


def test_a_failed_read_of_the_tool_names_counts_as_the_terminal_tool(on_feature, tmp_path):
    # the name is in the input, so the read runs; if its grep fails, the tool
    # is taken for the terminal tool: a -C that fixes no folder then counts for
    # nothing. Without the stand-in the same command passes from Bash.
    command = b"echo mcp__terminal__run_in_terminal ; git -C . push"
    control = run_hook(command.decode(), project_dir=on_feature)
    assert control.returncode == 0, control.stderr.decode()
    body, marker = failing_stand_in(tmp_path, "grep", '[[ "$1" == -oE ]]')
    result = run_with_function_file(shell_payload(command, "Bash"), on_feature, tmp_path, body)
    assert marker.exists(), "the stand-in for grep was not called"
    assert result.returncode == 2, result.stderr.decode(errors="replace")


def test_a_failed_read_of_the_tool_names_refuses_an_input_with_no_command(on_feature, tmp_path):
    body, marker = failing_stand_in(tmp_path, "grep", '[[ "$1" == -oE ]]')
    payload = json.dumps({"tool_name": "Read", "tool_input": {"file_path": "x"}}).encode()
    result = run_with_function_file(payload, on_feature, tmp_path, body)
    assert marker.exists(), "the stand-in for grep was not called"
    assert result.returncode == 2, result.stderr.decode(errors="replace")


def test_the_matcher_of_the_settings_snippet_names_the_terminal_tool():
    snippet = json.loads((HOOK.parent / "settings-snippet.json").read_text(encoding="utf-8"))
    matcher = snippet["hooks"]["PreToolUse"][0]["matcher"]
    assert matcher.split("|") == ["Bash", "PowerShell", TERMINAL]


# --- #614: a helper program that fails is not read as "nothing found" -----------
# The stand-in ends with status 2 and prints nothing, for one call of one place;
# every other call of the program goes to the real one. It leaves a marker file,
# so a case cannot pass without reaching it.
FAILING_STAND_IN = """
{name}() {{ if {test}; then : > "{marker}"; return 2; fi; command {name} "$@"; }}
"""


def failing_stand_in(tmp_path, name, test):
    marker = tmp_path / "stand-in-was-called"
    return FAILING_STAND_IN.format(name=name, test=test, marker=marker.as_posix()), marker


@pytest.mark.parametrize("tool", TOOLS)
def test_a_failed_grep_over_the_readings_blocks(tool, on_feature, tmp_path):
    body, marker = failing_stand_in(tmp_path, "grep", '[[ "$1" == -nE ]]')
    command = "echo ok ; git reset --hard \u00e9".encode()
    result = run_with_function_file(shell_payload(command, tool), on_feature, tmp_path, body)
    assert marker.exists(), "the stand-in for grep was not called"
    assert result.returncode == 2, result.stderr.decode(errors="replace")


@pytest.mark.parametrize("tool", TOOLS)
def test_a_failed_grep_of_one_reading_blocks(tool, on_feature, tmp_path):
    body, marker = failing_stand_in(tmp_path, "grep", '[[ "$1" == -qE ]]')
    command = "git reset --hard \u00e9".encode()
    result = run_with_function_file(shell_payload(command, tool), on_feature, tmp_path, body)
    assert marker.exists(), "the stand-in for grep was not called"
    assert result.returncode == 2, result.stderr.decode(errors="replace")


@pytest.mark.parametrize("tool", TOOLS)
def test_a_failed_sed_of_the_dash_C_folder_blocks(tool, on_main, on_feature, tmp_path):
    command = f"git -C {on_main.as_posix()} push".encode()
    control = run_hook(command.decode(), project_dir=on_feature, tool=tool)
    assert control.returncode == 2, control.stderr.decode()
    body, marker = failing_stand_in(tmp_path, "sed", '[[ "${3-}" == \'s/.*git\'* ]]')
    result = run_with_function_file(shell_payload(command, tool), on_feature, tmp_path, body)
    assert marker.exists(), "the stand-in for sed was not called"
    assert result.returncode == 2, result.stderr.decode(errors="replace")


@pytest.mark.parametrize("tool", TOOLS)
def test_a_failed_sed_of_the_readings_blocks(tool, on_feature, tmp_path):
    body, marker = failing_stand_in(tmp_path, "sed", '[[ "${3-}" == \'s/^(\'* ]]')
    result = run_with_function_file(shell_payload(b"git reset --hard", tool), on_feature, tmp_path, body)
    assert marker.exists(), "the stand-in for sed was not called"
    assert result.returncode == 2, result.stderr.decode(errors="replace")


@pytest.mark.parametrize("tool", TOOLS)
def test_a_failed_sed_of_a_switch_blocks(tool, on_feature, tmp_path):
    command = b"git checkout main ; git push"
    control = run_hook(command.decode(), project_dir=on_feature, tool=tool)
    assert control.returncode == 2, control.stderr.decode()
    body, marker = failing_stand_in(tmp_path, "sed", '[[ "$1" == -nE ]]')
    result = run_with_function_file(shell_payload(command, tool), on_feature, tmp_path, body)
    assert marker.exists(), "the stand-in for sed was not called"
    assert result.returncode == 2, result.stderr.decode(errors="replace")


@pytest.mark.parametrize("tool", TOOLS)
def test_a_harmless_command_with_a_stand_in_that_is_never_reached_still_passes(tool, on_feature, tmp_path):
    body, marker = failing_stand_in(tmp_path, "grep", '[[ "$1" == -zzz ]]')
    result = run_with_function_file(shell_payload(b"git status", tool), on_feature, tmp_path, body)
    assert not marker.exists()
    assert result.returncode == 0, result.stderr.decode(errors="replace")
