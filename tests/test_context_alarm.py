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

LIMIT = 300_000
FIRM = 335_000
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
    assert "has not compacted since its last clear" in text
    assert "A role session's clear boundary" in text
    assert not is_firm(text)


def test_the_size_is_the_three_fields_summed(env):
    role_transcript(env.transcript, assistant_line(3, 40_000, 275_000))
    text, _ = context_of(env.run())
    assert "315003 tokens" in text


def test_the_last_main_chain_message_counts_and_an_earlier_one_does_not(env):
    role_transcript(env.transcript, at(385_000), at(90_000))
    assert_silent(env.run())


def test_a_sidechain_message_does_not_count(env):
    role_transcript(env.transcript, at(90_000), at(400_000, sidechain=True))
    assert_silent(env.run())


def test_a_message_with_no_usage_is_skipped(env):
    role_transcript(env.transcript, at(315_000), assistant_line(0, 0, 0, model="<synthetic>"))
    text, _ = context_of(env.run())
    assert "315000 tokens" in text


# Who counts: a role session, typed or sent; a builder; nobody else


def test_a_session_of_neither_kind_gets_no_output(env):
    write_transcript(env.transcript, user_line(BUILDER_START), at(385_000))
    assert_silent(env.run())
    assert_silent(env.run("Stop"))
    assert env.marks() == []


def test_a_tool_result_that_starts_with_the_role_line_is_not_a_role(env):
    write_transcript(env.transcript, user_line(BUILDER_START), tool_result_line(ROLE_START), at(385_000))
    assert_silent(env.run())


def test_the_role_line_in_a_text_block_counts(env):
    first = j({"isSidechain": False, "type": "user", "message": {
        "role": "user", "content": [{"type": "text", "text": ROLE_START}]}})
    write_transcript(env.transcript, first, at(385_000))
    assert "385000 tokens" in context_of(env.run())[0]


def test_a_role_line_after_other_lines_counts(env):
    write_transcript(env.transcript, j({"type": "mode", "mode": "normal"}),
                     user_line("a reminder"), user_line(ROLE_START), at(385_000))
    assert "385000 tokens" in context_of(env.run())[0]


def test_a_start_line_sent_by_another_session_counts(env):
    write_transcript(env.transcript, j({"type": "mode", "mode": "normal"}), peer_line(ROLE_START), at(315_000))
    text, _ = context_of(env.run())
    assert "has not compacted since its last clear" in text


def test_a_peer_message_that_only_quotes_the_words_does_not_count(env):
    quoting = "Please ask the other session to Act as the planner. It starts with: Act as the x."
    write_transcript(env.transcript, user_line(BUILDER_START), peer_line(quoting), at(385_000))
    assert_silent(env.run())
    assert env.marks() == []


def test_a_peer_line_without_the_peer_record_does_not_count(env):
    line = peer_line(ROLE_START).replace('"origin":{"kind":"peer"}', '"origin":{"kind":"human"}')
    write_transcript(env.transcript, line, at(385_000))
    assert_silent(env.run())


def test_the_agent_record_alone_makes_a_builder(env):
    builder_transcript(env.transcript, at(315_000))
    text, _ = context_of(env.run())
    assert "builder" in text


def test_a_role_line_wins_over_an_agent_record(env):
    write_transcript(env.transcript, AGENT_RECORD, user_line(ROLE_START), at(315_000))
    text, _ = context_of(env.run())
    assert "has not compacted since its last clear" in text
    assert "builder" not in text


def test_another_agent_record_is_no_builder(env):
    other = j({"type": "agent-setting", "agentSetting": "Explore", "sessionId": "x"})
    write_transcript(env.transcript, other, user_line(BUILDER_START), at(385_000))
    assert_silent(env.run())


def test_the_agent_name_inside_a_message_is_no_record(env):
    # The same text inside a message arrives with its quotes escaped.
    write_transcript(env.transcript, user_line('{"agentSetting":"stage-builder"}'), at(385_000))
    assert_silent(env.run())


# Builders: a text of their own


def test_a_builder_past_the_limit_is_told_to_save_and_end_the_turn(env):
    builder_transcript(env.transcript, at(LIMIT))
    text, event = context_of(env.run())
    assert event == "UserPromptSubmit"
    assert f"{LIMIT} tokens" in text
    for part in ("commit", "push", "post your state on your ticket", "has not compacted yet",
                 "tell your manager and end the turn"):
        assert part in text
    assert "go on;" not in text and "start line" not in text
    assert not is_firm(text)


def test_a_builder_below_the_limit_is_silent(env):
    builder_transcript(env.transcript, at(LIMIT - 1))
    assert_silent(env.run())
    assert env.marks() == []


def test_a_builder_past_the_firm_limit_gets_the_firm_text(env):
    builder_transcript(env.transcript, COMPACT, at(FIRM))
    text, _ = context_of(env.run())
    assert is_firm(text)
    assert "has compacted once" in text
    assert "Stop now" in text
    assert "post your state on your ticket" in text
    assert "268000" not in text


def test_a_builder_stop_past_the_limit_blocks_with_the_builder_text(env):
    builder_transcript(env.transcript, at(315_000))
    data = json.loads(out(env.run("Stop")))
    assert data["decision"] == "block"
    assert "post your state on your ticket" in data["reason"]
    assert_silent(env.run("Stop", active=True))


def test_a_builder_after_a_compact_reads_its_ticket_and_branch_first(env):
    builder_transcript(env.transcript, at(385_000), COMPACT, COMPACT_SUMMARY)
    text, event = context_of(env.run("SessionStart"))
    assert event == "SessionStart"
    assert "state-back comment" in text and "branch log" in text
    assert "save, tell your manager and end the turn" in text
    assert "state file" not in text


def test_a_builder_reading_from_before_a_compact_does_not_count(env):
    builder_transcript(env.transcript, at(385_000), COMPACT, COMPACT_SUMMARY)
    assert_silent(env.run())


# The table: Stop


def test_stop_past_the_limit_blocks_with_the_reason(env):
    role_transcript(env.transcript, at(315_000))
    data = json.loads(out(env.run("Stop")))
    assert data["decision"] == "block"
    assert "315000 tokens" in data["reason"]
    assert "has not compacted since its last clear" in data["reason"]


def test_stop_below_the_limit_is_silent(env):
    role_transcript(env.transcript, at(100_000))
    assert_silent(env.run("Stop"))


def test_stop_hook_active_true_is_silent(env):
    role_transcript(env.transcript, at(385_000))
    assert_silent(env.run("Stop", active=True))
    assert env.marks() == []


def test_stop_hook_active_text_inside_the_message_does_not_count(env):
    # The payload's last_assistant_message holds the text {"stop_hook_active": true}.
    role_transcript(env.transcript, at(385_000))
    assert json.loads(out(env.run("Stop", active=False)))["decision"] == "block"


# The table: SessionStart after a compact


def test_session_start_after_a_compact_tells_a_role_to_read_its_state_first(env):
    role_transcript(env.transcript, at(335_000), COMPACT, COMPACT_SUMMARY)
    text, event = context_of(env.run("SessionStart"))
    assert event == "SessionStart"
    assert "state file Current block first" in text
    assert "did not ask for this compact it is a fault" in text
    assert "note it in Saved, then work on until the size alarm" in text


def test_session_start_for_a_peer_started_role_reads_its_state_first(env):
    write_transcript(env.transcript, peer_line(ROLE_START), COMPACT, COMPACT_SUMMARY)
    text = context_of(env.run("SessionStart"))[0]
    assert "state file Current block first" in text
    assert "it is a fault: save at once" in text and "work on until the size alarm" in text


def test_session_start_for_another_session_is_silent(env):
    write_transcript(env.transcript, user_line(BUILDER_START), COMPACT, COMPACT_SUMMARY)
    assert_silent(env.run("SessionStart"))


def test_a_reading_from_before_the_last_compact_does_not_count(env):
    role_transcript(env.transcript, at(385_000), COMPACT, COMPACT_SUMMARY)
    assert_silent(env.run())
    assert_silent(env.run("Stop"))
    assert env.marks() == []


def test_the_first_reading_after_a_compact_counts_again(env):
    role_transcript(env.transcript, at(385_000), COMPACT, COMPACT_SUMMARY, at(90_000))
    assert_silent(env.run())
    role_transcript(env.transcript, at(385_000), COMPACT, COMPACT_SUMMARY, at(310_000))
    assert "310000 tokens" in context_of(env.run())[0]


# Rule 3: no nagging, and the firm text once


def test_a_second_message_with_no_growth_is_silent(env):
    role_transcript(env.transcript, at(305_000))
    context_of(env.run())
    assert env.mark() == 305_000
    assert_silent(env.run())
    assert_silent(env.run("Stop"))
    assert env.mark() == 305_000


def test_growth_under_the_step_is_silent_and_the_step_warns_again(env):
    role_transcript(env.transcript, at(305_000))
    context_of(env.run())
    role_transcript(env.transcript, at(305_000 + STEP - 1))
    assert_silent(env.run())
    role_transcript(env.transcript, at(305_000 + STEP))
    text, _ = context_of(env.run())
    assert "325000 tokens" in text and not is_firm(text)
    assert env.mark() == 325_000


def test_a_stop_warns_after_the_prompt_warning_only_with_growth(env):
    role_transcript(env.transcript, COMPACT, at(305_000))
    context_of(env.run())
    role_transcript(env.transcript, COMPACT, at(325_000))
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
    # Warned at 301,000; compact; the next reading past the limit is 302,000.
    role_transcript(env.transcript, at(301_000))
    context_of(env.run())
    compact(env, at(301_000), grow_to=302_000)
    text, _ = context_of(env.run())
    assert "302000 tokens" in text and not is_firm(text)


def test_trigger_b_the_firm_text_comes_again_after_a_compact(env):
    # Firm text at 335,000; compact; readings of 300,000, 320,000 and 336,000.
    role_transcript(env.transcript, at(FIRM))
    assert is_firm(context_of(env.run())[0])
    compact(env, at(FIRM), grow_to=300_000)
    assert not is_firm(context_of(env.run())[0])
    role_transcript(env.transcript, at(FIRM), COMPACT, COMPACT_SUMMARY, at(320_000))
    assert not is_firm(context_of(env.run())[0])
    role_transcript(env.transcript, at(FIRM), COMPACT, COMPACT_SUMMARY, at(336_000))
    text, _ = context_of(env.run())
    assert is_firm(text) and "336000 tokens" in text


def test_trigger_c_one_long_turn_past_both_marks_is_not_silent(env):
    # Both marks at 340,000; compact; one long turn to 341,000.
    role_transcript(env.transcript, at(340_000))
    assert is_firm(context_of(env.run())[0])
    compact(env, at(340_000), grow_to=341_000)
    text, _ = context_of(env.run())
    assert is_firm(text) and "341000 tokens" in text


def test_a_compact_seen_only_in_the_transcript_clears_the_marks(env):
    # The SessionStart event never reached the hook; the compact marker did.
    role_transcript(env.transcript, at(315_000))
    context_of(env.run())
    role_transcript(env.transcript, at(315_000), COMPACT, COMPACT_SUMMARY)
    assert_silent(env.run())
    assert env.marks() == []
    role_transcript(env.transcript, at(315_000), COMPACT, COMPACT_SUMMARY, at(316_000))
    assert "316000 tokens" in context_of(env.run())[0]


def test_a_small_reading_after_a_warning_clears_the_marks(env):
    # A reading under the limit means the context was compacted or cleared.
    role_transcript(env.transcript, at(315_000))
    context_of(env.run())
    role_transcript(env.transcript, at(100_000))
    assert_silent(env.run())
    assert env.marks() == []
    role_transcript(env.transcript, at(305_000))
    assert "305000 tokens" in context_of(env.run())[0]


def test_a_small_drop_with_no_compact_does_not_warn_again(env):
    role_transcript(env.transcript, at(315_000))
    context_of(env.run())
    role_transcript(env.transcript, at(314_900))
    assert_silent(env.run())
    role_transcript(env.transcript, at(FIRM))
    assert is_firm(context_of(env.run())[0])
    role_transcript(env.transcript, at(FIRM - 100))
    assert_silent(env.run())


def test_session_start_clears_only_its_own_marks(env):
    role_transcript(env.transcript, at(315_000))
    context_of(env.run(session="a"))
    context_of(env.run(session="b"))
    env.run("SessionStart", session="a")
    assert env.marks() == ["b"]


def test_each_session_has_its_own_mark(env):
    role_transcript(env.transcript, at(305_000))
    context_of(env.run(session="a"))
    assert_silent(env.run(session="a"))
    context_of(env.run(session="b"))
    assert env.marks() == ["a", "b"]


def test_the_firm_text_comes_at_the_firm_limit(env):
    role_transcript(env.transcript, at(FIRM))
    text, _ = context_of(env.run())
    assert is_firm(text)
    assert f"{FIRM} tokens" in text
    assert "Stop now" in text and "has not compacted since its last clear" in text
    assert "268000" not in text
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
    # 300,000 then 320,000: the step gives 340,000 next, the firm text comes first.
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
    role_transcript(env.transcript, at(305_000))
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
        f.write(at(385_000)[:-40])
    assert_silent(env.run())


def test_a_changed_format_is_silent(env):
    changed = j({"isSidechain": False, "type": "assistant", "message": {"usage": {"tokens_in": 385_000}}})
    role_transcript(env.transcript, changed)
    assert_silent(env.run())


def test_a_usage_with_a_missing_field_is_silent(env):
    line = j({"isSidechain": False, "message": {"usage": {
        "input_tokens": 385_000, "output_tokens": 1}}, "type": "assistant"})
    role_transcript(env.transcript, line)
    assert_silent(env.run())


@pytest.mark.parametrize("payload", ["", "   \n", "not json", "[1, 2]", '{"cwd": ', "{}"])
def test_empty_or_broken_stdin_is_silent(env, payload):
    role_transcript(env.transcript, at(385_000))
    assert_silent(env.run(payload=payload))


@pytest.mark.parametrize("event", ["PreToolUse", "SessionEnd", ""])
def test_another_event_is_silent(env, event):
    role_transcript(env.transcript, at(385_000))
    assert_silent(env.run(event))


@pytest.mark.parametrize("session", ["", "../x", "a b", "a/b", "a.firm"])
def test_a_session_id_that_is_no_file_name_is_silent(env, session):
    role_transcript(env.transcript, at(385_000))
    assert_silent(env.run(session=session))
    assert env.marks() == []


def test_an_unwritable_mark_folder_is_silent(env):
    role_transcript(env.transcript, at(385_000))
    (env.tmp / "claude-context-alarm").write_text("a file where the folder should be")
    assert_silent(env.run())


# Rule 5: it only reads, and quotes nothing


def test_the_output_holds_none_of_the_transcripts_text(env):
    role_transcript(env.transcript, assistant_line(2, 0, 385_000, text=CANARY))
    for event in ("UserPromptSubmit", "Stop"):
        assert CANARY not in out(env.run(event))
    write_transcript(env.transcript, user_line(ROLE_START + " " + CANARY), COMPACT)
    assert CANARY not in out(env.run("SessionStart"))
    builder_transcript(env.transcript, assistant_line(2, 0, 385_000, text=CANARY))
    assert CANARY not in out(env.run("UserPromptSubmit", session="b"))


def test_it_writes_only_its_marks(env):
    role_transcript(env.transcript, at(385_000))
    before = env.transcript.read_bytes()
    env.run()
    env.run("Stop")
    assert env.transcript.read_bytes() == before
    assert list(env.work.iterdir()) == []
    assert env.marks() == ["sess-1", "sess-1.firm"]


# Rule 6: the named constants


def test_the_constants_are_named_at_the_top_of_the_script():
    lines = HOOK.read_text(encoding="utf-8").splitlines()
    top = lines[:70]
    assert f"LIMIT={LIMIT}" in top
    assert f"FIRM={FIRM}" in top
    assert f"STEP={STEP}" in top
    assert "BUILDER_AGENT=stage-builder" in top


# hooks.json


def test_hooks_json_registers_the_five_events_on_one_script():
    data = json.loads(HOOKS_JSON.read_text(encoding="utf-8"))["hooks"]
    assert sorted(data) == ["PostToolBatch", "PreCompact", "SessionStart", "Stop", "UserPromptSubmit"]
    assert "matcher" not in data["PreCompact"][0]
    assert [entry.get("matcher") for entry in data["SessionStart"]] == ["compact"]
    assert "matcher" not in data["PostToolBatch"][0]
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
    lines.append(at(315_000))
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


# PostToolBatch (#416): after every batch of tool calls, inside a turn


def batch_payload(env, session="sess-1", big=0, agent_id=None, order="documented"):
    """A PostToolBatch input. `documented`: the common fields, then tool_calls, as the
    hooks page shows it. `late`: tool_calls first, so every field stands after the
    large one. `middle`: the event name stands after the large one, the rest before."""
    head = {"session_id": session, "transcript_path": str(env.transcript),
            "cwd": str(env.work), "permission_mode": "default"}
    if agent_id:
        head["agent_id"] = agent_id
        head["agent_type"] = "Explore"
    event = {"hook_event_name": "PostToolBatch"}
    # The big output quotes the keys the script looks for: inside a string, so escaped.
    quoted = ('"agent_id": "x", "hook_event_name": "Stop", "session_id": "other", '
              '"stop_hook_active": true ')
    calls = [{"tool_name": "Read", "tool_input": {"file_path": "a.py"}, "tool_use_id": "toolu_1",
              "tool_response": quoted + "x" * big}]
    parts = {"documented": [head, event, {"tool_calls": calls}],
             "late": [{"tool_calls": calls}, head, event],
             "middle": [head, {"tool_calls": calls}, event]}[order]
    merged = {}
    for part in parts:
        merged.update(part)
    return json.dumps(merged)


def batch(env, **kwargs):
    return env.run(payload=batch_payload(env, **kwargs))


def test_a_batch_below_the_limit_is_silent_and_writes_nothing(env):
    role_transcript(env.transcript, at(LIMIT - 1))
    assert_silent(batch(env))
    assert env.marks() == []


def test_a_batch_at_the_limit_warns_once(env):
    role_transcript(env.transcript, at(LIMIT))
    text, event = context_of(batch(env))
    assert event == "PostToolBatch"
    assert f"{LIMIT} tokens" in text and "has not compacted since its last clear" in text and not is_firm(text)
    assert_silent(batch(env))
    assert env.mark() == LIMIT


def test_a_batch_at_the_firm_limit_gives_the_firm_text_once(env):
    role_transcript(env.transcript, at(LIMIT))
    context_of(batch(env))
    role_transcript(env.transcript, at(FIRM))
    text, event = context_of(batch(env))
    assert event == "PostToolBatch" and is_firm(text) and f"{FIRM} tokens" in text
    assert_silent(batch(env))
    assert_silent(env.run("Stop"))


def test_a_batch_warns_again_only_a_step_on(env):
    role_transcript(env.transcript, at(305_000))
    context_of(batch(env))
    role_transcript(env.transcript, at(305_000 + STEP - 1))
    assert_silent(batch(env))
    role_transcript(env.transcript, at(305_000 + STEP))
    assert "325000 tokens" in context_of(batch(env))[0]


def test_a_batch_warning_holds_back_the_warning_of_the_next_prompt(env):
    role_transcript(env.transcript, at(305_000))
    context_of(batch(env))
    assert_silent(env.run())
    assert_silent(env.run("Stop"))


def test_a_batch_for_a_builder_gives_the_builder_text(env):
    builder_transcript(env.transcript, at(315_000))
    text, event = context_of(batch(env))
    assert event == "PostToolBatch" and "post your state on your ticket" in text


def test_a_batch_of_another_kind_of_session_is_silent(env):
    write_transcript(env.transcript, user_line(BUILDER_START), at(385_000))
    assert_silent(batch(env))
    assert env.marks() == []


def test_a_batch_reading_from_before_a_compact_is_silent(env):
    role_transcript(env.transcript, at(385_000), COMPACT, COMPACT_SUMMARY)
    assert_silent(batch(env))


def test_a_batch_never_clears_a_mark(env):
    role_transcript(env.transcript, at(315_000))
    context_of(env.run())
    assert env.marks() == ["sess-1"]
    role_transcript(env.transcript, at(100_000))
    assert_silent(batch(env))
    role_transcript(env.transcript, at(315_000), COMPACT, COMPACT_SUMMARY)
    assert_silent(batch(env))
    assert env.marks() == ["sess-1"]


def test_a_batch_after_a_compact_warns_again_once_the_marks_are_cleared(env):
    role_transcript(env.transcript, at(315_000))
    context_of(batch(env))
    role_transcript(env.transcript, at(315_000), COMPACT, COMPACT_SUMMARY)
    context_of(env.run("SessionStart"))
    role_transcript(env.transcript, at(315_000), COMPACT, COMPACT_SUMMARY, at(310_000))
    assert "310000 tokens" in context_of(batch(env))[0]


def test_the_quoted_keys_in_a_tools_output_are_no_fields(env):
    # The output quotes agent_id, another event name, another session and
    # stop_hook_active: all escaped inside the string, and none counts.
    role_transcript(env.transcript, at(315_000))
    for order in ("documented", "late", "middle"):
        for mark in (env.tmp / "claude-context-alarm").glob("*"):
            mark.unlink()
        text, event = context_of(batch(env, big=20_000, order=order))
        assert event == "PostToolBatch" and "315000 tokens" in text
        assert env.marks() == ["sess-1"]


# A field that stands after the large one is found, or the script is silent


@pytest.mark.parametrize("big", [0, 3_000, 50_000, 1_000_000])
def test_the_fields_after_a_large_tool_output_are_found(env, big):
    role_transcript(env.transcript, at(315_000))
    text, event = context_of(batch(env, big=big, order="late"))
    assert event == "PostToolBatch" and "315000 tokens" in text


def test_a_field_that_stands_beyond_both_windows_is_no_field(env):
    # tool_calls stands between the common fields and the event name, 1 MB wide:
    # the event name is in neither the first nor the last window of the input.
    role_transcript(env.transcript, at(315_000))
    payload = batch_payload(env, big=1_000_000, order="middle")
    tail = '"hook_event_name": "PostToolBatch"}'
    assert payload.endswith(tail)
    payload = payload[:-len(tail)] + ('"padding": "' + "p" * 20_000 + '"}')
    assert_silent(env.run(payload=payload))
    assert env.marks() == []


def test_the_session_after_the_large_output_still_marks_that_session(env):
    role_transcript(env.transcript, at(315_000))
    context_of(batch(env, session="late-one", big=100_000, order="late"))
    assert env.marks() == ["late-one"]


# A subagent's own tool batch neither gets the text nor uses the main mark


@pytest.mark.parametrize("order", ["documented", "late"])
@pytest.mark.parametrize("big", [0, 100_000])
def test_a_subagent_batch_gets_nothing_and_writes_no_mark(env, order, big):
    # The subagent's batch carries the main session's id and transcript.
    role_transcript(env.transcript, at(385_000))
    assert_silent(batch(env, agent_id="agent-1", order=order, big=big))
    assert env.marks() == []


def test_a_subagent_batch_leaves_the_main_sessions_marks_as_they_were(env):
    role_transcript(env.transcript, at(305_000))
    context_of(batch(env))
    before = {name: (env.tmp / "claude-context-alarm" / name).read_bytes() for name in env.marks()}
    role_transcript(env.transcript, at(305_000 + STEP))  # the main session grew a step
    assert_silent(batch(env, agent_id="agent-1"))
    assert_silent(batch(env, agent_id="agent-1", order="late", big=100_000))
    role_transcript(env.transcript, at(100_000))  # a read that would clear the marks
    assert_silent(batch(env, agent_id="agent-1"))
    assert {name: (env.tmp / "claude-context-alarm" / name).read_bytes() for name in env.marks()} == before
    # The main session's own batch, one step on, still gets the text the subagent did not use up.
    role_transcript(env.transcript, at(305_000 + STEP))
    assert "325000 tokens" in context_of(batch(env))[0]


def test_a_subagent_batch_over_the_firm_limit_does_not_use_up_the_firm_text(env):
    role_transcript(env.transcript, at(FIRM))
    assert_silent(batch(env, agent_id="agent-1"))
    assert env.marks() == []
    assert is_firm(context_of(batch(env))[0])


# The time of a run on a 1 MB input


@pytest.mark.parametrize("case", ["under the limit", "a warning", "a subagent"])
def test_time_of_a_batch_with_a_1_mb_input(env, case, capsys):
    role_transcript(env.transcript, at(100_000 if case == "under the limit" else 315_000))
    kwargs = {"big": 1_000_000, "agent_id": "agent-1" if case == "a subagent" else None}
    times = []
    for n in range(3):
        for mark in (env.tmp / "claude-context-alarm").glob("*"):
            mark.unlink()
        payload = batch_payload(env, session=f"s{n}", **kwargs)
        start = time.perf_counter()
        result = env.run(payload=payload)
        times.append(time.perf_counter() - start)
        assert (out(result) != "") == (case == "a warning")
    with capsys.disabled():
        print(f"\n[context-alarm time] PostToolBatch 1 MB, {case}: " +
              ", ".join(f"{t:.3f}s" for t in times))
    assert min(times) < 1.0


# The writer of a large input never sees a broken pipe (#416, F2): the host reports
# one as an error, and the old script read the whole input.


def run_with_writer(env, payload):
    """Writes the input straight into the script's stdin, as the host does, and
    reports an error of that write, which subprocess.run(input=...) hides."""
    envvars = {**os.environ, "TMPDIR": str(env.tmp), "TEMP": str(env.tmp), "TMP": str(env.tmp)}
    proc = subprocess.Popen([BASH, str(HOOK)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, env=envvars, cwd=str(env.work))
    error = None
    try:
        proc.stdin.write(payload.encode("utf-8"))
        proc.stdin.flush()
    except OSError as exc:  # BrokenPipeError, or EINVAL on Windows
        error = exc
    try:
        proc.stdin.close()
    except OSError as exc:
        error = error or exc
    stdout = proc.stdout.read()
    proc.stdout.close()
    proc.stderr.close()
    return proc.wait(timeout=60), stdout, error


@pytest.mark.parametrize("case", ["under the limit", "a warning", "a subagent", "another event",
                                  "a missing transcript", "a session of no kind", "after a warning"])
def test_a_large_input_is_read_to_its_end_on_every_path(env, case):
    role_transcript(env.transcript, at(100_000 if case == "under the limit" else 315_000))
    kwargs = {"big": 1_000_000}
    if case == "a subagent":
        kwargs["agent_id"] = "agent-1"
    if case == "a session of no kind":
        write_transcript(env.transcript, user_line(BUILDER_START), at(315_000))
    payload = batch_payload(env, **kwargs)
    if case == "another event":
        payload = payload.replace('"PostToolBatch"', '"PreToolUse"')
    if case == "a missing transcript":
        payload = payload.replace(str(env.transcript).replace("\\", "\\\\"), str(env.work / "nowhere.jsonl").replace("\\", "\\\\"))
    if case == "after a warning":
        context_of(env.run())
    code, stdout, error = run_with_writer(env, payload)
    assert error is None
    assert code == 0
    assert (stdout != b"") == (case == "a warning")


def test_a_large_input_for_a_stop_and_a_prompt_is_read_to_its_end_too(env):
    role_transcript(env.transcript, at(100_000))
    for event in ("Stop", "UserPromptSubmit"):
        body = json.loads(batch_payload(env))
        body["hook_event_name"] = event
        body["last_assistant_message"] = "x" * 1_000_000
        code, stdout, error = run_with_writer(env, json.dumps(body))
        assert error is None and code == 0 and stdout == b""


# The start line in two more forms (#416)


def command_line(args):
    """A typed command whose argument is the text, as the app records it."""
    content = (f"<command-message>session-dispatch</command-message>\n"
               f"<command-name>/session-dispatch</command-name>\n<command-args>{args}</command-args>")
    return j({"parentUuid": None, "isSidechain": False,
              "message": {"role": "user", "content": content}, "type": "user"})


def queued_line(text):
    """A message delivered inside a running turn: a queue record, not a user message."""
    return j({"type": "queue-operation", "operation": "enqueue", "timestamp": "2026-12-23T16:29:15.273Z",
              "sessionId": "x", "content": text})


def queued_peer_text(text):
    return ("Another Claude session sent a message:\n"
            '<cross-session-message from="uds:example" from-session="local_1" '
            'from-name="planner" from-mode="prompting">\n' + text + "\n</cross-session-message>")


def test_a_start_line_as_the_argument_of_a_typed_command_counts(env):
    write_transcript(env.transcript, command_line(ROLE_START), at(315_000))
    text, _ = context_of(env.run())
    assert "has not compacted since its last clear" in text
    assert env.mark() == 315_000


def test_a_typed_command_without_the_start_line_does_not_count(env):
    write_transcript(env.transcript, command_line("ticket 12"), command_line("please Act as the x"),
                     at(385_000))
    assert_silent(env.run())
    assert env.marks() == []


def test_a_command_argument_quoted_in_a_tool_result_does_not_count(env):
    quoted = j({"isSidechain": False, "message": {"role": "user", "content": [
        {"tool_use_id": "t1", "type": "tool_result",
         "content": f"<command-args>{ROLE_START}</command-args>"}]}, "type": "user"})
    write_transcript(env.transcript, user_line(BUILDER_START), quoted, at(385_000))
    assert_silent(env.run())


def test_a_start_line_delivered_inside_a_turn_counts(env):
    write_transcript(env.transcript, user_line(BUILDER_START), queued_line(ROLE_START), at(315_000))
    text, _ = context_of(env.run())
    assert "has not compacted since its last clear" in text


def test_a_start_line_delivered_inside_a_turn_as_a_peer_message_counts(env):
    write_transcript(env.transcript, queued_line(queued_peer_text(ROLE_START)), at(315_000))
    assert "has not compacted since its last clear" in context_of(env.run())[0]


def test_a_start_line_delivered_inside_a_turn_is_found_on_a_batch_and_a_stop(env):
    write_transcript(env.transcript, queued_line(ROLE_START), at(315_000))
    assert "has not compacted since its last clear" in context_of(batch(env))[0]
    write_transcript(env.transcript, queued_line(ROLE_START), at(345_000))
    assert json.loads(out(env.run("Stop")))["decision"] == "block"


def test_a_queued_message_that_is_no_start_line_does_not_count(env):
    queued = [queued_line("<task-notification>\n<task-id>a1</task-id>\n</task-notification>"),
              queued_line("please Act as the planner"),
              queued_line(queued_peer_text("Ask the other session to Act as the planner."))]
    write_transcript(env.transcript, user_line(BUILDER_START), *queued, at(385_000))
    assert_silent(env.run())
    assert env.marks() == []


def test_a_quote_of_the_command_form_in_a_builders_transcript_does_not_make_a_role(env):
    # A builder whose prompt, summary or queued notice quotes the typed-command form
    # further down is still a builder, and gets the builder text.
    quote = "Build ticket 416. The form <command-args>Act as the planner</command-args> is missed."
    summary = j({"isSidechain": False, "isCompactSummary": True, "type": "user",
                 "message": {"role": "user", "content": "A summary. " + quote}})
    for lines in ([user_line(quote)],
                  [summary],
                  [queued_line(quote)],
                  [queued_line("<task-notification>" + quote + "</task-notification>")],
                  [user_line("<command-message>x</command-message>\n" + quote)]):
        builder_transcript(env.transcript, *lines, at(315_000))
        text, _ = context_of(env.run())
        assert "builder" in text and "prepare for a clear" not in text
        for mark in (env.tmp / "claude-context-alarm").glob("*"):
            mark.unlink()


def test_a_queued_peer_wrapper_quoted_further_down_does_not_make_a_role(env):
    wrapper = queued_peer_text(ROLE_START)
    for text in ("Please forward this: " + wrapper, "Another Claude session sent a message: no tag here. " + ROLE_START,
                 queued_peer_text("Ask the other one: Act as the planner")):
        builder_transcript(env.transcript, queued_line(text), at(315_000))
        reply, _ = context_of(env.run())
        assert "builder" in reply and "prepare for a clear" not in reply
        for mark in (env.tmp / "claude-context-alarm").glob("*"):
            mark.unlink()


def test_a_queued_message_that_is_the_command_form_counts(env):
    content = f"<command-message>x</command-message>\n<command-name>/x</command-name>\n<command-args>{ROLE_START}</command-args>"
    write_transcript(env.transcript, user_line(BUILDER_START), queued_line(content), at(315_000))
    assert "has not compacted since its last clear" in context_of(env.run())[0]


def test_a_queue_record_quoted_in_a_tool_result_does_not_count(env):
    quoted = tool_result_line(queued_line(ROLE_START))
    write_transcript(env.transcript, user_line(BUILDER_START), quoted, at(385_000))
    assert_silent(env.run())


def test_a_queue_record_inside_a_user_message_does_not_count(env):
    write_transcript(env.transcript, user_line(queued_line(ROLE_START)), at(385_000))
    assert_silent(env.run())


# Compacted or not (#420): the table's rows, the marker quoted, and PreCompact

LATE = 360_000
NOT_YET = "has not compacted since its last clear"
DONE = "has compacted since its last clear"
KEEP_ROLE_START = "Keep: the role and its start line; the session id;"
KEEP_BUILDER_START = "Keep: the ticket number, the branch,"


def test_role_not_compacted_at_the_limit_and_each_step(env):
    role_transcript(env.transcript, at(LIMIT))
    text, _ = context_of(env.run())
    assert f"past the limit of {LIMIT} in session-rules, and it {NOT_YET}. Finish the current step" in text
    assert "take no new work, then prepare for a clear as session-rules says" in text
    assert "go on" not in text and "compacts it by itself" not in text
    role_transcript(env.transcript, at(LIMIT + STEP))
    text, _ = context_of(env.run())
    assert NOT_YET in text and not is_firm(text)


def test_role_not_compacted_at_the_firm_limit_once(env):
    role_transcript(env.transcript, at(FIRM))
    text, _ = context_of(env.run())
    assert f"past the firm limit of {FIRM}, and it {NOT_YET}. Stop now: take no new work" in text
    assert_silent(env.run())


def test_role_not_compacted_at_late_is_told_to_hand_over(env):
    role_transcript(env.transcript, at(LATE))
    text, _ = context_of(env.run())
    assert f"past {LATE}, the size its clear should come before, and it {NOT_YET}." in text
    assert "Take no new work, and hand over now as session-rules says" in text
    assert "/compact" not in text and is_firm(text) is False
    assert "268000" not in text


def test_role_compacted_at_the_limit_and_the_firm_limit(env):
    role_transcript(env.transcript, COMPACT, at(LIMIT))
    text, _ = context_of(env.run())
    assert f"past the limit of {LIMIT} in session-rules, and it {DONE}." in text
    assert "prepare for a clear" in text
    role_transcript(env.transcript, COMPACT, at(FIRM))
    text, _ = context_of(env.run())
    assert f"past the firm limit of {FIRM}, and it {DONE}. Stop now" in text
    assert "268000" not in text


def test_role_compacted_above_late_gets_the_late_text_too(env):
    role_transcript(env.transcript, COMPACT, at(LATE))
    text, _ = context_of(env.run())
    assert f"past {LATE}, the size its clear should come before, and it {DONE}." in text


def test_builder_not_compacted_at_the_limit_each_step_and_the_firm_limit(env):
    ends = "push, post your state on your ticket, tell your manager and end the turn; a fresh builder goes on from your branch."
    expected = f"and it has not compacted yet. Finish this step, then commit, {ends}"
    builder_transcript(env.transcript, at(LIMIT))
    assert expected in context_of(env.run())[0]
    builder_transcript(env.transcript, at(LIMIT + STEP))
    assert expected in context_of(env.run())[0]
    builder_transcript(env.transcript, at(FIRM))
    text, _ = context_of(env.run())
    assert f"past the firm limit of {FIRM}, and it has not compacted yet. Stop now. Commit, {ends}" in text


def test_builder_compacted_at_the_limit_and_the_firm_limit(env):
    builder_transcript(env.transcript, COMPACT, at(LIMIT))
    text, _ = context_of(env.run())
    assert f"past the limit of {LIMIT}, and it has compacted once. Finish this step" in text
    assert "end the turn" in text
    builder_transcript(env.transcript, COMPACT, at(FIRM))
    text, _ = context_of(env.run())
    assert f"past the firm limit of {FIRM}, and it has compacted once. Stop now." in text


def test_a_marker_quoted_in_a_tool_result_counts_as_not_compacted(env):
    quoted = tool_result_line(COMPACT)
    role_transcript(env.transcript, quoted, at(LIMIT))
    assert NOT_YET in context_of(env.run())[0]


def test_a_marker_far_back_in_the_transcript_counts(env):
    lines = [COMPACT] + [at(150_000)] * 3 + [tool_result_line("x" * 300_000)] * 3 + [at(LIMIT)]
    role_transcript(env.transcript, *lines)
    assert DONE in context_of(env.run())[0]


def test_stop_not_compacted_follows_the_step_through_the_firm_and_the_late_text(env):
    role_transcript(env.transcript, at(LIMIT))
    data = json.loads(out(env.run("Stop")))
    assert data["decision"] == "block" and NOT_YET in data["reason"]
    role_transcript(env.transcript, at(LIMIT + STEP))
    data = json.loads(out(env.run("Stop")))
    assert data["decision"] == "block" and NOT_YET in data["reason"]
    role_transcript(env.transcript, at(FIRM))
    assert is_firm(json.loads(out(env.run("Stop")))["reason"])
    role_transcript(env.transcript, at(LATE + STEP))
    reason = json.loads(out(env.run("Stop")))["reason"]
    assert f"past {LATE}, the size its clear should come before" in reason


def test_stop_past_late_but_under_one_step_from_the_last_mark_stays_silent(env):
    role_transcript(env.transcript, at(LATE - 1))
    assert out(env.run("Stop"))
    role_transcript(env.transcript, at(LATE + STEP - 2))
    assert_silent(env.run("Stop"))


def test_stop_with_less_than_one_step_of_growth_stays_silent(env):
    role_transcript(env.transcript, at(LIMIT))
    assert out(env.run("Stop"))
    role_transcript(env.transcript, at(LIMIT + STEP - 1))
    assert_silent(env.run("Stop"))


def test_a_batch_not_compacted_gets_the_new_text_and_never_clears_a_mark(env):
    role_transcript(env.transcript, at(LIMIT))
    text, event = context_of(batch(env))
    assert event == "PostToolBatch" and NOT_YET in text
    assert env.mark() == LIMIT


def test_a_subagent_batch_not_compacted_gets_no_text_and_no_mark(env):
    role_transcript(env.transcript, at(LATE))
    assert_silent(batch(env, agent_id="agent-1"))
    assert env.marks() == []


def precompact(env, session="sess-1", custom=None, **kwargs):
    body = {"session_id": session, "transcript_path": str(env.transcript), "cwd": str(env.work),
            "hook_event_name": "PreCompact", "trigger": "auto", "custom_instructions": custom}
    body.update(kwargs)
    return env.run(payload=json.dumps(body))


def test_precompact_for_a_role_prints_the_role_keep_text(env):
    role_transcript(env.transcript, at(100_000))
    text = out(precompact(env))
    assert text.startswith(KEEP_ROLE_START) and text.endswith("they are in the repository and on GitHub.\n")
    assert "Leave out file contents, command output and ticket text" in text
    assert env.marks() == []


def test_precompact_for_a_builder_prints_the_builder_keep_text(env):
    builder_transcript(env.transcript, at(100_000))
    text = out(precompact(env))
    assert text.startswith(KEEP_BUILDER_START) and text.endswith("Leave out file contents and command output.\n")
    assert "ticket text" not in text


def test_precompact_for_any_other_session_is_silent(env):
    write_transcript(env.transcript, user_line("hello"), at(100_000))
    assert_silent(precompact(env))


def test_precompact_with_custom_instructions_is_silent_for_both_kinds(env):
    role_transcript(env.transcript, at(100_000))
    assert_silent(precompact(env, custom="keep the poems", trigger="manual"))
    builder_transcript(env.transcript, at(100_000))
    assert_silent(precompact(env, custom="keep the poems", trigger="manual"))


def test_precompact_with_a_typed_compact_and_no_instructions_still_prints(env):
    role_transcript(env.transcript, at(100_000))
    assert out(precompact(env, trigger="manual")).startswith(KEEP_ROLE_START)


def test_precompact_from_a_subagent_or_with_no_transcript_is_silent(env):
    role_transcript(env.transcript, at(100_000))
    assert_silent(precompact(env, agent_id="agent-1"))
    env.transcript.unlink()
    assert_silent(precompact(env))


# The kind of session is found by grep over the first megabyte (#468)

PAD_LINE = j({"type": "system", "subtype": "pad", "content": "x" * 900})


def test_a_builder_with_a_manager_message_gets_its_text_in_time(env):
    messages = [peer_line(f"Go on with step {n} of ticket 468. " + "y" * 5000) for n in range(19)]
    builder_transcript(env.transcript, *messages, *([PAD_LINE] * 1300), at(LIMIT))
    assert env.transcript.stat().st_size > 1_048_576
    start = time.monotonic()
    result = env.run()
    assert time.monotonic() - start < 5
    text, _ = context_of(result)
    assert "post your state on your ticket" in text


def test_a_role_line_typed_late_in_the_first_megabyte_is_a_role(env):
    quoted = [tool_result_line("Act as the planner " + "z" * 3000) for _ in range(15)]
    write_transcript(env.transcript, *quoted, *([PAD_LINE] * 900), user_line(ROLE_START),
                     *([PAD_LINE] * 400), at(LIMIT))
    assert env.transcript.stat().st_size > 1_048_576
    start = time.monotonic()
    result = env.run()
    assert time.monotonic() - start < 5
    text, _ = context_of(result)
    assert "post your state on your ticket" not in text
    assert "prepare for a clear" in text


# Each text that points to session-rules names the file of the step (#460)

REFERENCES = PLUGIN / "skills" / "session-rules" / "references"


def _five_texts(env):
    """The five texts that name session-rules: label, text, file the text must name."""
    texts = []
    role_transcript(env.transcript, at(LIMIT))
    texts.append(("role soft", context_of(env.run())[0], "references/save.md"))
    role_transcript(env.transcript, at(FIRM))
    texts.append(("role firm", context_of(env.run(session="s2"))[0], "references/save.md"))
    role_transcript(env.transcript, at(360_000))
    texts.append(("role late", context_of(env.run(session="s3"))[0], "references/save.md"))
    role_transcript(env.transcript, at(335_000), COMPACT, COMPACT_SUMMARY)
    texts.append(("role start", context_of(env.run("SessionStart"))[0], "references/save.md"))
    builder_transcript(env.transcript, at(385_000), COMPACT, COMPACT_SUMMARY)
    texts.append(("builder start", context_of(env.run("SessionStart"))[0], "references/builder.md"))
    return texts


def test_each_of_the_five_texts_names_its_file(env):
    for label, text, name in _five_texts(env):
        assert f"read its {name}" in text, label


def test_the_file_each_text_names_exists_in_the_plugin(env):
    for label, text, name in _five_texts(env):
        assert name in text, label
        assert (PLUGIN / "skills" / "session-rules" / name).is_file(), label
    assert REFERENCES.is_dir()


# The kind is read from the head only; a line the edge cuts is judged on its head part (#460)


def test_a_role_line_that_starts_past_the_head_is_no_role(env):
    write_transcript(env.transcript, *([PAD_LINE] * 1200), user_line(ROLE_START), at(LIMIT))
    assert env.transcript.read_bytes().find(b"Act as the") > 1_048_576
    assert_silent(env.run())


def test_a_role_line_in_the_head_wins_over_long_matching_lines_past_it(env):
    quoted = [tool_result_line("Act as the planner " + "z" * 3000) for _ in range(30)]
    write_transcript(env.transcript, user_line(ROLE_START), *([PAD_LINE] * 1200), *quoted, at(LIMIT))
    assert env.transcript.stat().st_size > 1_048_576
    text, _ = context_of(env.run())
    assert "prepare for a clear" in text


# A role session opened by its planner: the first message holds Task: and the start line (#496)

APP_FIRST = "Notes of the app.\n\nBackground text of the planner.\n\nTask:\n" + ROLE_START + "\nMore text."


def test_a_first_message_with_task_and_the_start_line_counts(env):
    write_transcript(env.transcript, user_line(APP_FIRST), at(300_000))
    text, _ = context_of(env.run())
    assert "has not compacted since its last clear" in text
    assert "300000 tokens" in text


def test_the_task_pair_in_a_first_text_block_counts(env):
    first = j({"isSidechain": False, "type": "user", "message": {
        "role": "user", "content": [{"type": "text", "text": APP_FIRST}]}})
    write_transcript(env.transcript, first, at(300_000))
    assert "300000 tokens" in context_of(env.run())[0]


def test_the_task_pair_in_a_second_user_message_does_not_count(env):
    write_transcript(env.transcript, user_line(BUILDER_START), user_line(APP_FIRST), at(385_000))
    assert_silent(env.run())
    assert env.marks() == []


def test_the_task_pair_in_a_tool_result_does_not_count(env):
    write_transcript(env.transcript, user_line(BUILDER_START), tool_result_line(APP_FIRST), at(385_000))
    assert_silent(env.run())


def test_the_task_pair_in_a_session_with_the_builder_record_stays_a_builder(env):
    write_transcript(env.transcript, AGENT_RECORD, user_line(APP_FIRST), at(315_000))
    text, _ = context_of(env.run())
    assert "builder" in text and "prepare for a clear" not in text


def test_a_long_first_message_in_a_long_transcript_is_found_in_time(env):
    long_first = "Background text of the planner. " * 3750 + "\n\nTask:\n" + ROLE_START
    assert len(long_first) > 118_000
    for first in (long_first, long_first.replace("Task:\n", "Task: ")):
        write_transcript(env.transcript, user_line(first), *([PAD_LINE] * 1300), at(LIMIT))
        assert env.transcript.stat().st_size > 1_048_576
        start = time.monotonic()
        result = env.run()
        assert time.monotonic() - start < 3
        if first is long_first:
            assert "prepare for a clear" in context_of(result)[0]
        else:
            assert_silent(result)


def test_a_task_line_not_followed_at_once_by_the_start_line_does_not_count(env):
    for first in ("Task:\n\n" + ROLE_START, "Task: " + ROLE_START, "Do the Task:\nplease " + ROLE_START):
        write_transcript(env.transcript, user_line(first), at(385_000))
        assert_silent(env.run())
    assert env.marks() == []


# The start line behind the app's own notes (#633): a queued message and a plain user message

NOTE_ONE = "<system-reminder>\nA made-up note about another session.\n</system-reminder>"
NOTE_TWO = "<side-sessions-event>\nA made-up event of a side session.\n</side-sessions-event>"
NOTE_THREE = '<system-reminder foo="bar">\nA third made-up note, with a tag < inside.\n</system-reminder>'


def noted(text, blocks=1, between="\n\n"):
    """The text with `blocks` whole blocks of the app in front, as the app joins them."""
    notes = [NOTE_ONE, NOTE_TWO, NOTE_THREE][:blocks]
    return between.join(notes) + between + text


@pytest.mark.parametrize("blocks", [1, 3])
def test_a_start_line_behind_notes_in_a_queued_message_counts(env, blocks):
    write_transcript(env.transcript, user_line(BUILDER_START), queued_line(noted(ROLE_START, blocks)),
                     at(315_000))
    text, _ = context_of(env.run())
    assert "has not compacted since its last clear" in text
    assert "builder" not in text


@pytest.mark.parametrize("blocks", [1, 3])
def test_a_start_line_behind_notes_in_a_user_message_counts(env, blocks):
    write_transcript(env.transcript, user_line(BUILDER_START), user_line(noted(ROLE_START, blocks)),
                     at(315_000))
    text, _ = context_of(env.run())
    assert "has not compacted since its last clear" in text
    assert "builder" not in text


@pytest.mark.parametrize("between", ["\n", "\n\n", " ", "\r\n\r\n", ""])
def test_blanks_and_line_breaks_between_the_notes_and_the_line_count(env, between):
    write_transcript(env.transcript, user_line(noted(ROLE_START, 2, between)), at(315_000))
    assert "has not compacted since its last clear" in context_of(env.run())[0]
    write_transcript(env.transcript, queued_line(noted(ROLE_START, 2, between)), at(315_000))
    for mark in (env.tmp / "claude-context-alarm").glob("*"):
        mark.unlink()
    assert "has not compacted since its last clear" in context_of(env.run())[0]


def test_a_start_line_behind_notes_in_a_text_block_counts(env):
    first = j({"isSidechain": False, "type": "user", "message": {
        "role": "user", "content": [{"type": "text", "text": noted(ROLE_START, 3)}]}})
    write_transcript(env.transcript, user_line(BUILDER_START), first, at(315_000))
    assert "has not compacted since its last clear" in context_of(env.run())[0]


def test_a_start_line_sent_by_another_session_behind_notes_counts(env):
    write_transcript(env.transcript, queued_line(noted(queued_peer_text(ROLE_START), 2)), at(315_000))
    assert "has not compacted since its last clear" in context_of(env.run())[0]
    line = peer_line(ROLE_START, wrapper_text=ROLE_START).replace(
        "Another Claude session sent a message:",
        (NOTE_ONE + "\n\n").replace("\n", "\\n") + "Another Claude session sent a message:", 1)
    write_transcript(env.transcript, user_line(BUILDER_START), line, at(315_000))
    for mark in (env.tmp / "claude-context-alarm").glob("*"):
        mark.unlink()
    assert "has not compacted since its last clear" in context_of(env.run())[0]


NOTE_ARTIFACT = "<artifact-view-context>\nA made-up view of an artifact.\n</artifact-view-context>"


@pytest.mark.parametrize("make", [queued_line, user_line])
def test_a_start_line_behind_an_artifact_view_block_counts(env, make):
    write_transcript(env.transcript, user_line(BUILDER_START),
                     make(NOTE_ARTIFACT + "\n\n" + NOTE_ONE + "\n\n" + ROLE_START), at(315_000))
    text, _ = context_of(env.run())
    assert "has not compacted since its last clear" in text
    assert "builder" not in text


def test_a_start_line_inside_an_artifact_view_block_does_not_count(env):
    for text in (f"<artifact-view-context>\n{ROLE_START}\n</artifact-view-context>",
                 f"{NOTE_ARTIFACT}\n\n<artifact-view-context>\n{ROLE_START}"):
        for line in (queued_line(text), user_line(text)):
            write_transcript(env.transcript, user_line(BUILDER_START), line, at(385_000))
            assert_silent(env.run())
    assert env.marks() == []


def test_the_head_is_read_by_a_pipe_and_a_long_log_still_finds_the_line(env):
    assert "<<<" not in HOOK.read_text(encoding="utf-8")
    write_transcript(env.transcript, user_line(BUILDER_START), *([PAD_LINE] * 600),
                     queued_line(noted(ROLE_START, 1)), at(315_000))
    assert "has not compacted since its last clear" in context_of(env.run())[0]


def test_a_start_line_behind_notes_is_found_on_a_batch_and_a_stop(env):
    write_transcript(env.transcript, queued_line(noted(ROLE_START, 3)), at(315_000))
    assert "has not compacted since its last clear" in context_of(batch(env))[0]
    write_transcript(env.transcript, user_line(noted(ROLE_START, 3)), at(345_000))
    assert json.loads(out(env.run("Stop")))["decision"] == "block"


def test_a_start_line_inside_a_block_does_not_count(env):
    inside = [f"<system-reminder>\n{ROLE_START}\n</system-reminder>",
              f"<system-reminder>\nA note.\n{ROLE_START}\n</system-reminder>",
              f"{NOTE_ONE}\n\n<side-sessions-event>\n{ROLE_START}\n</side-sessions-event>",
              f"<system-reminder>\n{ROLE_START}"]  # a block that is never closed
    for text in inside:
        for line in (queued_line(text), user_line(text)):
            write_transcript(env.transcript, user_line(BUILDER_START), line, at(385_000))
            assert_silent(env.run())
    assert env.marks() == []


def test_a_start_line_behind_other_words_after_notes_does_not_count(env):
    behind = [noted("Please Act as the planner", 1), noted("Ask the other one: " + ROLE_START, 3),
              NOTE_ONE + " words " + ROLE_START, NOTE_ONE + "\n\nx\n\n" + ROLE_START,
              noted(queued_peer_text("Ask the other one to Act as the planner."), 2)]
    for text in behind:
        for line in (queued_line(text), user_line(text)):
            write_transcript(env.transcript, user_line(BUILDER_START), line, at(385_000))
            assert_silent(env.run())
    assert env.marks() == []


def test_words_in_front_of_the_notes_do_not_count(env):
    text = "Some words first. " + noted(ROLE_START, 1)
    for line in (queued_line(text), user_line(text)):
        write_transcript(env.transcript, user_line(BUILDER_START), line, at(385_000))
        assert_silent(env.run())


def test_notes_with_the_start_line_in_a_tool_result_do_not_count(env):
    write_transcript(env.transcript, user_line(BUILDER_START), tool_result_line(noted(ROLE_START, 3)),
                     at(385_000))
    assert_silent(env.run())
    write_transcript(env.transcript, user_line(BUILDER_START), tool_result_line(queued_line(noted(ROLE_START))),
                     at(385_000))
    assert_silent(env.run())
    assert env.marks() == []


def test_notes_alone_make_no_role(env):
    for text in (noted("A plain question.", 3), NOTE_ONE):
        for line in (queued_line(text), user_line(text)):
            write_transcript(env.transcript, user_line(BUILDER_START), line, at(385_000))
            assert_silent(env.run())


def test_a_builder_whose_notes_quote_the_start_line_stays_a_builder(env):
    quote = noted("Build ticket 633. The line Act as the planner is missed.", 2)
    for lines in ([user_line(quote)], [queued_line(quote)],
                  [user_line(f"<system-reminder>\n{ROLE_START}\n</system-reminder>")]):
        builder_transcript(env.transcript, *lines, at(315_000))
        text, _ = context_of(env.run())
        assert "builder" in text and "prepare for a clear" not in text
        for mark in (env.tmp / "claude-context-alarm").glob("*"):
            mark.unlink()


def test_long_notes_in_the_head_are_judged_in_time(env, capsys):
    long_note = "<system-reminder>\n" + "A made-up note line. " * 2500 + "\n</system-reminder>"
    assert len(long_note) > 50_000
    others = [user_line(noted("Words, not a start line.", 1).replace(NOTE_ONE, long_note)) for _ in range(12)]
    write_transcript(env.transcript, *others, queued_line(long_note + "\n\n" + ROLE_START),
                     *([PAD_LINE] * 300), at(LIMIT))
    assert env.transcript.stat().st_size > 700_000
    start = time.monotonic()
    result = env.run()
    took = time.monotonic() - start
    with capsys.disabled():
        print(f"\n[context-alarm time] 13 long note lines in the head: {took:.3f}s")
    assert took < 5
    assert "prepare for a clear" in context_of(result)[0]


def test_time_of_a_session_of_no_kind_with_a_full_head(env, capsys):
    # The path every session without a start line takes: the whole head is judged and no role found.
    write_transcript(env.transcript, user_line(BUILDER_START), user_line(noted("A plain question.", 3)),
                     *([PAD_LINE] * 1300), at(LIMIT))
    assert env.transcript.stat().st_size > 1_048_576
    times = []
    for _ in range(3):
        start = time.monotonic()
        assert_silent(env.run())
        times.append(time.monotonic() - start)
    with capsys.disabled():
        print("\n[context-alarm time] no kind, full head: " + ", ".join(f"{t:.3f}s" for t in times))
    assert min(times) < 3


@pytest.mark.parametrize("closed", [True, False])
def test_one_very_long_note_is_judged_in_time(env, closed, capsys):
    # One line of about 900 KB fills the head: a closed block with the start line behind
    # it counts, a block that is never closed gives no role, both in about the same time.
    body = "A made-up note line. " * 43_000
    note = "<system-reminder>\n" + body + ("\n</system-reminder>" if closed else "")
    builder_transcript(env.transcript, queued_line(note + "\n\n" + ROLE_START), at(LIMIT))
    assert env.transcript.stat().st_size > 900_000
    start = time.monotonic()
    result = env.run()
    took = time.monotonic() - start
    with capsys.disabled():
        print(f"\n[context-alarm time] one note of 900 KB, closed={closed}: {took:.3f}s")
    assert took < 5
    text = context_of(result)[0]
    assert ("prepare for a clear" in text) == closed
    assert ("post your state on your ticket" in text) == (not closed)
