"""Tests for plugins/session-dispatch-managers-build-review/hooks/context-alarm.sh (#400).

Each case writes a made-up transcript (no real one is ever read), feeds the hook
the JSON a hook receives and checks its stdout: empty, or one JSON object.
The marks are kept in the folder TMPDIR names, which each test points at its own
temporary folder.
"""
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pytest

PLUGIN = Path(__file__).resolve().parent.parent / "plugins" / "session-dispatch-managers-build-review"
HOOK = PLUGIN / "hooks" / "context-alarm.sh"
HOOKS_JSON = PLUGIN / "hooks" / "hooks.json"

LIMIT = 215_000
FIRM = 250_000
STEP = 20_000

ROLE_START = "Act as the central-planner of `example/repo`. Call the owner Ben."
BUILDER_START = "Read the brief and build ticket 1."
CANARY = "CANARY-TEXT-THAT-MUST-NOT-APPEAR"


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


# The made-up transcript. Key order follows what the desktop app writes: the
# type of a line comes after its message, so the hook may not rely on order.


def j(obj):
    """Compact JSON, as the app writes a transcript line."""
    return json.dumps(obj, separators=(",", ":"))


def user_line(text, sidechain=False):
    return j({"parentUuid": None, "isSidechain": sidechain,
              "message": {"role": "user", "content": text}, "type": "user"})


def peer_line(text, wrapper_text=None):
    """A message from another session: its own first line, the tag, the message."""
    body = ("Another Claude session sent a message:\n"
            '<cross-session-message from="uds:example" from-session="local_1" '
            'from-name="planner" from-mode="prompting">\n' + (wrapper_text or text) +
            "\n</cross-session-message>")
    return j({"parentUuid": None, "isSidechain": False, "isMeta": True, "origin": {"kind": "peer"},
              "message": {"role": "user", "content": body}, "type": "user"})


def tool_result_line(text):
    return j({"isSidechain": False, "message": {"role": "user", "content": [
        {"tool_use_id": "t1", "type": "tool_result", "content": text}]}, "type": "user"})


def assistant_line(fresh=2, created=0, read=0, sidechain=False, text=CANARY, model="m"):
    usage = {"input_tokens": fresh, "cache_creation_input_tokens": created,
             "cache_read_input_tokens": read, "output_tokens": 9}
    return j({"parentUuid": None, "isSidechain": sidechain,
              "message": {"model": model, "role": "assistant",
                          "content": [{"type": "text", "text": text}], "usage": usage},
              "type": "assistant"})


def at(total, **kwargs):
    """An assistant line whose three fields sum to `total`."""
    return assistant_line(2, 0, total - 2, **kwargs)


COMPACT = j({"type": "system", "subtype": "compact_boundary", "isSidechain": False,
             "content": "Conversation compacted"})
COMPACT_SUMMARY = j({"isSidechain": False, "isCompactSummary": True,
                     "message": {"role": "user", "content": "summary"}, "type": "user"})
AGENT_RECORD = j({"type": "agent-setting", "agentSetting": "stage-builder", "sessionId": "x"})


def write_transcript(path, *lines):
    path.write_bytes(("\n".join(lines) + "\n").encode("utf-8"))  # LF, as the app writes it
    return path


def role_transcript(path, *lines):
    return write_transcript(path, user_line(ROLE_START), *lines)


def builder_transcript(path, *lines):
    return write_transcript(path, j({"type": "mode", "mode": "normal"}), AGENT_RECORD,
                            user_line(BUILDER_START), *lines)


class Env:
    def __init__(self, tmp_path):
        self.tmp = tmp_path / "tmp"
        self.tmp.mkdir()
        self.work = tmp_path / "work"
        self.work.mkdir()
        self.transcript = tmp_path / "session.jsonl"

    def run(self, event="UserPromptSubmit", active=False, payload=None, transcript=None, session="sess-1"):
        if payload is None:
            body = {"session_id": session,
                    "transcript_path": str(transcript or self.transcript),
                    "cwd": str(self.work), "permission_mode": "default",
                    "hook_event_name": event,
                    "last_assistant_message": '{"stop_hook_active": true}'}
            if event == "Stop":
                body["stop_hook_active"] = active
            payload = json.dumps(body)
        env = {**os.environ, "TMPDIR": str(self.tmp), "TEMP": str(self.tmp), "TMP": str(self.tmp)}
        return subprocess.run([BASH, str(HOOK)], input=payload.encode("utf-8"), capture_output=True,
                              env=env, cwd=str(self.work), timeout=60)

    def marks(self):
        folder = self.tmp / "claude-context-alarm"
        return sorted(p.name for p in folder.iterdir()) if folder.exists() else []

    def mark(self, session="sess-1"):
        return int((self.tmp / "claude-context-alarm" / session).read_text().split()[0])


@pytest.fixture
def env(tmp_path):
    return Env(tmp_path)


def out(result):
    assert result.returncode == 0, result.stderr.decode("utf-8", "replace")
    assert result.stderr == b""
    return result.stdout.decode("utf-8")


def context_of(result):
    """The additionalContext of a UserPromptSubmit or SessionStart result."""
    data = json.loads(out(result))
    return data["hookSpecificOutput"]["additionalContext"], data["hookSpecificOutput"]["hookEventName"]


def assert_silent(result):
    assert out(result) == ""


def is_firm(text):
    return "firm limit" in text


# The table: UserPromptSubmit


def test_below_the_limit_is_silent(env):
    role_transcript(env.transcript, at(LIMIT - 1))
    assert_silent(env.run())
    assert env.marks() == []


def test_at_the_limit_warns_with_the_size(env):
    role_transcript(env.transcript, at(LIMIT))
    text, event = context_of(env.run())
    assert event == "UserPromptSubmit"
    assert f"{LIMIT} tokens" in text
    assert "prepare for a clear" in text
    assert "A role session's clear boundary" in text
    assert not is_firm(text)


def test_the_size_is_the_three_fields_summed(env):
    role_transcript(env.transcript, assistant_line(3, 40_000, 190_000))
    text, _ = context_of(env.run())
    assert "230003 tokens" in text


def test_the_last_main_chain_message_counts_and_an_earlier_one_does_not(env):
    role_transcript(env.transcript, at(300_000), at(90_000))
    assert_silent(env.run())


def test_a_sidechain_message_does_not_count(env):
    role_transcript(env.transcript, at(90_000), at(400_000, sidechain=True))
    assert_silent(env.run())


def test_a_message_with_no_usage_is_skipped(env):
    role_transcript(env.transcript, at(230_000), assistant_line(0, 0, 0, model="<synthetic>"))
    text, _ = context_of(env.run())
    assert "230000 tokens" in text


# Who counts: a role session, typed or sent; a builder; nobody else


def test_a_session_of_neither_kind_gets_no_output(env):
    write_transcript(env.transcript, user_line(BUILDER_START), at(300_000))
    assert_silent(env.run())
    assert_silent(env.run("Stop"))
    assert env.marks() == []


def test_a_tool_result_that_starts_with_the_role_line_is_not_a_role(env):
    write_transcript(env.transcript, user_line(BUILDER_START), tool_result_line(ROLE_START), at(300_000))
    assert_silent(env.run())


def test_the_role_line_in_a_text_block_counts(env):
    first = j({"isSidechain": False, "type": "user", "message": {
        "role": "user", "content": [{"type": "text", "text": ROLE_START}]}})
    write_transcript(env.transcript, first, at(300_000))
    assert "300000 tokens" in context_of(env.run())[0]


def test_a_role_line_after_other_lines_counts(env):
    write_transcript(env.transcript, j({"type": "mode", "mode": "normal"}),
                     user_line("a reminder"), user_line(ROLE_START), at(300_000))
    assert "300000 tokens" in context_of(env.run())[0]


def test_a_start_line_sent_by_another_session_counts(env):
    write_transcript(env.transcript, j({"type": "mode", "mode": "normal"}), peer_line(ROLE_START), at(230_000))
    text, _ = context_of(env.run())
    assert "prepare for a clear" in text


def test_a_peer_message_that_only_quotes_the_words_does_not_count(env):
    quoting = "Please ask the other session to Act as the planner. It starts with: Act as the x."
    write_transcript(env.transcript, user_line(BUILDER_START), peer_line(quoting), at(300_000))
    assert_silent(env.run())
    assert env.marks() == []


def test_a_peer_line_without_the_peer_record_does_not_count(env):
    line = peer_line(ROLE_START).replace('"origin":{"kind":"peer"}', '"origin":{"kind":"human"}')
    write_transcript(env.transcript, line, at(300_000))
    assert_silent(env.run())


def test_the_agent_record_alone_makes_a_builder(env):
    builder_transcript(env.transcript, at(230_000))
    text, _ = context_of(env.run())
    assert "builder" in text


def test_a_role_line_wins_over_an_agent_record(env):
    write_transcript(env.transcript, AGENT_RECORD, user_line(ROLE_START), at(230_000))
    text, _ = context_of(env.run())
    assert "prepare for a clear" in text
    assert "builder" not in text


def test_another_agent_record_is_no_builder(env):
    other = j({"type": "agent-setting", "agentSetting": "Explore", "sessionId": "x"})
    write_transcript(env.transcript, other, user_line(BUILDER_START), at(300_000))
    assert_silent(env.run())


def test_the_agent_name_inside_a_message_is_no_record(env):
    # The same text inside a message arrives with its quotes escaped.
    write_transcript(env.transcript, user_line('{"agentSetting":"stage-builder"}'), at(300_000))
    assert_silent(env.run())


# Builders: a text of their own


def test_a_builder_past_the_limit_is_told_to_save_and_end_the_turn(env):
    builder_transcript(env.transcript, at(LIMIT))
    text, event = context_of(env.run())
    assert event == "UserPromptSubmit"
    assert f"{LIMIT} tokens" in text
    for part in ("commit", "push", "post your state on your ticket", "tell your manager", "end the turn",
                 "fresh builder"):
        assert part in text
    assert "state file" not in text and "start line" not in text
    assert not is_firm(text)


def test_a_builder_below_the_limit_is_silent(env):
    builder_transcript(env.transcript, at(LIMIT - 1))
    assert_silent(env.run())
    assert env.marks() == []


def test_a_builder_past_the_firm_limit_gets_the_firm_text(env):
    builder_transcript(env.transcript, at(FIRM))
    text, _ = context_of(env.run())
    assert is_firm(text)
    assert "Stop now" in text
    assert "post your state on your ticket" in text


def test_a_builder_stop_past_the_limit_blocks_with_the_builder_text(env):
    builder_transcript(env.transcript, at(230_000))
    data = json.loads(out(env.run("Stop")))
    assert data["decision"] == "block"
    assert "post your state on your ticket" in data["reason"]
    assert_silent(env.run("Stop", active=True))


def test_a_builder_after_a_compact_reads_its_ticket_and_branch_first(env):
    builder_transcript(env.transcript, at(300_000), COMPACT, COMPACT_SUMMARY)
    text, event = context_of(env.run("SessionStart"))
    assert event == "SessionStart"
    assert "state-back comment" in text and "branch log" in text
    assert "state file" not in text


def test_a_builder_reading_from_before_a_compact_does_not_count(env):
    builder_transcript(env.transcript, at(300_000), COMPACT, COMPACT_SUMMARY)
    assert_silent(env.run())


# The table: Stop


def test_stop_past_the_limit_blocks_with_the_reason(env):
    role_transcript(env.transcript, at(230_000))
    data = json.loads(out(env.run("Stop")))
    assert data["decision"] == "block"
    assert "230000 tokens" in data["reason"]
    assert "prepare for a clear" in data["reason"]


def test_stop_below_the_limit_is_silent(env):
    role_transcript(env.transcript, at(100_000))
    assert_silent(env.run("Stop"))


def test_stop_hook_active_true_is_silent(env):
    role_transcript(env.transcript, at(300_000))
    assert_silent(env.run("Stop", active=True))
    assert env.marks() == []


def test_stop_hook_active_text_inside_the_message_does_not_count(env):
    # The payload's last_assistant_message holds the text {"stop_hook_active": true}.
    role_transcript(env.transcript, at(300_000))
    assert json.loads(out(env.run("Stop", active=False)))["decision"] == "block"


# The table: SessionStart after a compact


def test_session_start_after_a_compact_tells_a_role_to_read_its_state_first(env):
    role_transcript(env.transcript, at(250_000), COMPACT, COMPACT_SUMMARY)
    text, event = context_of(env.run("SessionStart"))
    assert event == "SessionStart"
    assert "state file Current block first" in text
    assert "next boundary is a clear" in text


def test_session_start_for_a_peer_started_role_reads_its_state_first(env):
    write_transcript(env.transcript, peer_line(ROLE_START), COMPACT, COMPACT_SUMMARY)
    assert "state file Current block first" in context_of(env.run("SessionStart"))[0]


def test_session_start_for_another_session_is_silent(env):
    write_transcript(env.transcript, user_line(BUILDER_START), COMPACT, COMPACT_SUMMARY)
    assert_silent(env.run("SessionStart"))


def test_a_reading_from_before_the_last_compact_does_not_count(env):
    role_transcript(env.transcript, at(300_000), COMPACT, COMPACT_SUMMARY)
    assert_silent(env.run())
    assert_silent(env.run("Stop"))
    assert env.marks() == []


def test_the_first_reading_after_a_compact_counts_again(env):
    role_transcript(env.transcript, at(300_000), COMPACT, COMPACT_SUMMARY, at(90_000))
    assert_silent(env.run())
    role_transcript(env.transcript, at(300_000), COMPACT, COMPACT_SUMMARY, at(225_000))
    assert "225000 tokens" in context_of(env.run())[0]


# Rule 3: no nagging, and the firm text once


def test_a_second_message_with_no_growth_is_silent(env):
    role_transcript(env.transcript, at(220_000))
    context_of(env.run())
    assert env.mark() == 220_000
    assert_silent(env.run())
    assert_silent(env.run("Stop"))
    assert env.mark() == 220_000


def test_growth_under_the_step_is_silent_and_the_step_warns_again(env):
    role_transcript(env.transcript, at(220_000))
    context_of(env.run())
    role_transcript(env.transcript, at(220_000 + STEP - 1))
    assert_silent(env.run())
    role_transcript(env.transcript, at(220_000 + STEP))
    text, _ = context_of(env.run())
    assert "240000 tokens" in text and not is_firm(text)
    assert env.mark() == 240_000


def test_a_stop_warns_after_the_prompt_warning_only_with_growth(env):
    role_transcript(env.transcript, at(220_000))
    context_of(env.run())
    role_transcript(env.transcript, at(240_000))
    assert json.loads(out(env.run("Stop")))["decision"] == "block"


def compact(env, *before, grow_to):
    """A compact as the host reports it: the SessionStart event, then the session
    grows. The transcript keeps the old readings, a compact marker and the new one."""
    role_transcript(env.transcript, *before, COMPACT, COMPACT_SUMMARY)
    assert_silent_or_text(env.run("SessionStart"))
    role_transcript(env.transcript, *before, COMPACT, COMPACT_SUMMARY, at(grow_to))


def assert_silent_or_text(result):
    assert out(result) == "" or "compacted" in out(result)


def test_a_compact_clears_both_marks(env):
    role_transcript(env.transcript, at(FIRM))
    context_of(env.run())
    assert env.marks() == ["sess-1", "sess-1.firm"]
    role_transcript(env.transcript, at(FIRM), COMPACT, COMPACT_SUMMARY)
    context_of(env.run("SessionStart"))
    assert env.marks() == []


def test_trigger_a_a_warning_right_after_a_compact_is_not_held_by_the_old_mark(env):
    # Warned at 216,000; compact; the next reading past the limit is 217,000.
    role_transcript(env.transcript, at(216_000))
    context_of(env.run())
    compact(env, at(216_000), grow_to=217_000)
    text, _ = context_of(env.run())
    assert "217000 tokens" in text and not is_firm(text)


def test_trigger_b_the_firm_text_comes_again_after_a_compact(env):
    # Firm text at 250,000; compact; readings of 215,000, 235,000 and 251,000.
    role_transcript(env.transcript, at(FIRM))
    assert is_firm(context_of(env.run())[0])
    compact(env, at(FIRM), grow_to=215_000)
    assert not is_firm(context_of(env.run())[0])
    role_transcript(env.transcript, at(FIRM), COMPACT, COMPACT_SUMMARY, at(235_000))
    assert not is_firm(context_of(env.run())[0])
    role_transcript(env.transcript, at(FIRM), COMPACT, COMPACT_SUMMARY, at(251_000))
    text, _ = context_of(env.run())
    assert is_firm(text) and "251000 tokens" in text


def test_trigger_c_one_long_turn_past_both_marks_is_not_silent(env):
    # Both marks at 255,000; compact; one long turn to 256,000.
    role_transcript(env.transcript, at(255_000))
    assert is_firm(context_of(env.run())[0])
    compact(env, at(255_000), grow_to=256_000)
    text, _ = context_of(env.run())
    assert is_firm(text) and "256000 tokens" in text


def test_a_compact_seen_only_in_the_transcript_clears_the_marks(env):
    # The SessionStart event never reached the hook; the compact marker did.
    role_transcript(env.transcript, at(230_000))
    context_of(env.run())
    role_transcript(env.transcript, at(230_000), COMPACT, COMPACT_SUMMARY)
    assert_silent(env.run())
    assert env.marks() == []
    role_transcript(env.transcript, at(230_000), COMPACT, COMPACT_SUMMARY, at(231_000))
    assert "231000 tokens" in context_of(env.run())[0]


def test_a_small_reading_after_a_warning_clears_the_marks(env):
    # A reading under the limit means the context was compacted or cleared.
    role_transcript(env.transcript, at(230_000))
    context_of(env.run())
    role_transcript(env.transcript, at(100_000))
    assert_silent(env.run())
    assert env.marks() == []
    role_transcript(env.transcript, at(220_000))
    assert "220000 tokens" in context_of(env.run())[0]


def test_a_small_drop_with_no_compact_does_not_warn_again(env):
    role_transcript(env.transcript, at(230_000))
    context_of(env.run())
    role_transcript(env.transcript, at(229_900))
    assert_silent(env.run())
    role_transcript(env.transcript, at(FIRM))
    assert is_firm(context_of(env.run())[0])
    role_transcript(env.transcript, at(FIRM - 100))
    assert_silent(env.run())


def test_session_start_clears_only_its_own_marks(env):
    role_transcript(env.transcript, at(230_000))
    context_of(env.run(session="a"))
    context_of(env.run(session="b"))
    env.run("SessionStart", session="a")
    assert env.marks() == ["b"]


def test_each_session_has_its_own_mark(env):
    role_transcript(env.transcript, at(220_000))
    context_of(env.run(session="a"))
    assert_silent(env.run(session="a"))
    context_of(env.run(session="b"))
    assert env.marks() == ["a", "b"]


def test_the_firm_text_comes_at_the_firm_limit(env):
    role_transcript(env.transcript, at(FIRM))
    text, _ = context_of(env.run())
    assert is_firm(text)
    assert f"{FIRM} tokens" in text
    assert "Stop now" in text and "hand over" in text
    assert env.marks() == ["sess-1", "sess-1.firm"]


def test_the_firm_text_comes_once(env):
    role_transcript(env.transcript, at(FIRM))
    assert is_firm(context_of(env.run())[0])
    assert_silent(env.run())
    assert_silent(env.run("Stop"))
    # The firm mark also moved the step: the next text is a step on, and not firm.
    role_transcript(env.transcript, at(FIRM + STEP))
    text, _ = context_of(env.run())
    assert not is_firm(text)
    assert env.mark() == FIRM + STEP


def test_the_step_alone_would_not_have_reached_the_firm_text(env):
    # 215,000 then 235,000: the step gives 255,000 next, the firm text comes first.
    role_transcript(env.transcript, at(LIMIT))
    assert not is_firm(context_of(env.run())[0])
    role_transcript(env.transcript, at(LIMIT + STEP))
    assert not is_firm(context_of(env.run())[0])
    role_transcript(env.transcript, at(FIRM))
    assert is_firm(context_of(env.run())[0])


def test_the_firm_stop_blocks_with_the_firm_reason(env):
    role_transcript(env.transcript, at(FIRM))
    data = json.loads(out(env.run("Stop")))
    assert data["decision"] == "block"
    assert is_firm(data["reason"])


def test_old_marks_are_removed_when_a_new_one_is_written(env):
    folder = env.tmp / "claude-context-alarm"
    folder.mkdir()
    (folder / "old-session").write_bytes(f"1 {int(time.time()) - 40 * 86400}\n".encode())
    (folder / "old-session.firm").write_bytes(f"1 {int(time.time()) - 40 * 86400}\n".encode())
    (folder / "recent-session").write_bytes(f"1 {int(time.time()) - 5 * 86400}\n".encode())
    (folder / "no-time-session").write_bytes(b"1\n")
    role_transcript(env.transcript, at(220_000))
    context_of(env.run())
    assert env.marks() == ["no-time-session", "recent-session", "sess-1"]


# Rule 4: a failure is silent and exits 0


def test_a_missing_transcript_is_silent(env):
    assert_silent(env.run(transcript=env.work / "nowhere.jsonl"))


def test_an_empty_transcript_is_silent(env):
    env.transcript.write_text("")
    assert_silent(env.run())
    assert_silent(env.run("SessionStart"))


def test_a_transcript_of_garbage_is_silent(env):
    env.transcript.write_bytes(b"\x00\xff not json at all {{{ \n\xfe\xfe" * 50)
    assert_silent(env.run())
    assert_silent(env.run("Stop"))


def test_a_truncated_last_line_is_silent(env):
    role_transcript(env.transcript, at(90_000))
    with env.transcript.open("a", encoding="utf-8") as f:
        f.write(at(300_000)[:-40])
    assert_silent(env.run())


def test_a_changed_format_is_silent(env):
    changed = j({"isSidechain": False, "type": "assistant", "message": {"usage": {"tokens_in": 300_000}}})
    role_transcript(env.transcript, changed)
    assert_silent(env.run())


def test_a_usage_with_a_missing_field_is_silent(env):
    line = j({"isSidechain": False, "message": {"usage": {
        "input_tokens": 300_000, "output_tokens": 1}}, "type": "assistant"})
    role_transcript(env.transcript, line)
    assert_silent(env.run())


@pytest.mark.parametrize("payload", ["", "   \n", "not json", "[1, 2]", '{"cwd": ', "{}"])
def test_empty_or_broken_stdin_is_silent(env, payload):
    role_transcript(env.transcript, at(300_000))
    assert_silent(env.run(payload=payload))


@pytest.mark.parametrize("event", ["PreToolUse", "SessionEnd", ""])
def test_another_event_is_silent(env, event):
    role_transcript(env.transcript, at(300_000))
    assert_silent(env.run(event))


@pytest.mark.parametrize("session", ["", "../x", "a b", "a/b", "a.firm"])
def test_a_session_id_that_is_no_file_name_is_silent(env, session):
    role_transcript(env.transcript, at(300_000))
    assert_silent(env.run(session=session))
    assert env.marks() == []


def test_an_unwritable_mark_folder_is_silent(env):
    role_transcript(env.transcript, at(300_000))
    (env.tmp / "claude-context-alarm").write_text("a file where the folder should be")
    assert_silent(env.run())


# Rule 5: it only reads, and quotes nothing


def test_the_output_holds_none_of_the_transcripts_text(env):
    role_transcript(env.transcript, assistant_line(2, 0, 300_000, text=CANARY))
    for event in ("UserPromptSubmit", "Stop"):
        assert CANARY not in out(env.run(event))
    write_transcript(env.transcript, user_line(ROLE_START + " " + CANARY), COMPACT)
    assert CANARY not in out(env.run("SessionStart"))
    builder_transcript(env.transcript, assistant_line(2, 0, 300_000, text=CANARY))
    assert CANARY not in out(env.run("UserPromptSubmit", session="b"))


def test_it_writes_only_its_marks(env):
    role_transcript(env.transcript, at(300_000))
    before = env.transcript.read_bytes()
    env.run()
    env.run("Stop")
    assert env.transcript.read_bytes() == before
    assert list(env.work.iterdir()) == []
    assert env.marks() == ["sess-1", "sess-1.firm"]


# Rule 6: the named constants


def test_the_constants_are_named_at_the_top_of_the_script():
    lines = HOOK.read_text(encoding="utf-8").splitlines()
    top = lines[:60]
    assert f"LIMIT={LIMIT}" in top
    assert f"FIRM={FIRM}" in top
    assert f"STEP={STEP}" in top
    assert "BUILDER_AGENT=stage-builder" in top


# hooks.json


def test_hooks_json_registers_the_three_events_on_one_script():
    data = json.loads(HOOKS_JSON.read_text(encoding="utf-8"))["hooks"]
    assert sorted(data) == ["SessionStart", "Stop", "UserPromptSubmit"]
    assert [entry.get("matcher") for entry in data["SessionStart"]] == ["compact"]
    for event, entries in data.items():
        assert len(entries) == 1
        commands = entries[0]["hooks"]
        assert len(commands) == 1 and commands[0]["type"] == "command"
        assert "${CLAUDE_PLUGIN_ROOT}/hooks/context-alarm.sh" in commands[0]["command"]
        assert commands[0]["timeout"] <= 30
    assert HOOK.exists()


def test_the_script_has_unix_line_endings():
    assert b"\r" not in HOOK.read_bytes()


# Time per event on a made-up transcript of about 15 MB


@pytest.fixture(scope="module")
def big_transcript(tmp_path_factory):
    path = tmp_path_factory.mktemp("big") / "big.jsonl"
    filler = "lorem ipsum dolor sit amet " * 4000  # about 108 KB a line
    lines = [user_line(ROLE_START)]
    size = 0
    i = 0
    while size < 15 * 1024 * 1024:
        i += 1
        lines.append(at(150_000 + i * 100, text=filler))
        lines.append(tool_result_line(filler))
        size += 2 * (len(filler) + 400)
    lines.append(at(230_000))
    write_transcript(path, *lines)
    assert path.stat().st_size >= 15 * 1024 * 1024
    return path


@pytest.mark.parametrize("event", ["UserPromptSubmit", "Stop", "SessionStart"])
def test_time_per_event_on_15_mb(env, big_transcript, event, capsys):
    times = []
    for n in range(3):
        for mark in (env.tmp / "claude-context-alarm").glob("*"):
            mark.unlink()  # each run is a first warning
        start = time.perf_counter()
        result = env.run(event, transcript=big_transcript, session=f"s{n}")
        times.append(time.perf_counter() - start)
        assert out(result) != ""
    with capsys.disabled():
        print(f"\n[context-alarm time] {event}: " + ", ".join(f"{t:.3f}s" for t in times) +
              f" ({big_transcript.stat().st_size / 1024 / 1024:.1f} MB)")
    # The ticket's figure is under half a second on Windows; it is posted on the
    # PR from this output. The check allows a slower shared runner, and still
    # fails on a script that starts more programs or parses the whole file
    # (the first drafts took 1 to 30 seconds).
    assert min(times) < 1.0
