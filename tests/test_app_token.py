"""Tests for the session-dispatch plugin's app_token.py (#507, step 1 of #191).

A fake credential store and a fake GitHub stand in for the real ones: no test
reaches GitHub's App endpoints, the Windows Credential Manager or a real key.
The RSA test key is made inside the tests, in memory, and never written to a
tracked file.
"""
import base64
import hashlib
import importlib.util
import json
import os
import re
import secrets
import subprocess
import sys
import threading
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

SCRIPT = (Path(__file__).resolve().parent.parent / "plugins"
          / "session-dispatch-managers-build-review" / "scripts" / "app_token.py")


def load():
    spec = importlib.util.spec_from_file_location("app_token_under_test", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


app_token = load()

REPO = "octo/proj"
INSTALL_ID = 4242
APP_ID = "123456"
T0 = 1_800_000_000.0
EXPECTED_PERMISSIONS = {
    "contents": "write",
    "pull_requests": "write",
    "issues": "write",
    "checks": "read",
    "statuses": "read",
    "actions": "read",
    "metadata": "read",
}
SHA256_PREFIX = bytes.fromhex("3031300d060960864801650304020105000420")


# ---- a test key, made here ---------------------------------------------------


def _is_prime(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29):
        if n % p == 0:
            return n == p
    d, r = n - 1, 0
    while d % 2 == 0:
        d //= 2
        r += 1
    for _ in range(24):
        a = secrets.randbelow(n - 3) + 2
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    return True


def _gen_prime(bits, e):
    while True:
        c = secrets.randbits(bits) | (1 << (bits - 1)) | (1 << (bits - 2)) | 1
        if _is_prime(c) and (c - 1) % e != 0:
            return c


def _der(tag, content):
    n = len(content)
    if n < 0x80:
        length = bytes([n])
    else:
        raw = n.to_bytes((n.bit_length() + 7) // 8, "big")
        length = bytes([0x80 | len(raw)]) + raw
    return bytes([tag]) + length + content


def _der_int(i):
    raw = i.to_bytes(max(1, (i.bit_length() + 8) // 8), "big")
    return _der(0x02, raw)


def make_key():
    e = 65537
    while True:
        p, q = _gen_prime(512, e), _gen_prime(512, e)
        if p != q:
            n = p * q
            d = pow(e, -1, (p - 1) * (q - 1))
            if n.bit_length() == 1024:
                break
    parts = [0, n, e, d, p, q, d % (p - 1), d % (q - 1), pow(q, -1, p)]
    pkcs1 = _der(0x30, b"".join(_der_int(x) for x in parts))
    algo = _der(0x30, _der(0x06, bytes.fromhex("2a864886f70d010101")) + _der(0x05, b""))
    pkcs8 = _der(0x30, _der_int(0) + algo + _der(0x04, pkcs1))
    b64 = base64.b64encode(pkcs1).decode()
    wrapped = "\n".join(b64[i:i + 64] for i in range(0, len(b64), 64))
    pem = f"-----BEGIN RSA PRIVATE KEY-----\n{wrapped}\n-----END RSA PRIVATE KEY-----\n"
    return SimpleNamespace(n=n, e=e, d=d, pkcs1=pkcs1, pkcs8=pkcs8, pem=pem, b64=b64)


@pytest.fixture(scope="session")
def rsa():
    return make_key()


def b64u_decode(text):
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def verify_rs256(jwt, key):
    head, payload, sig = jwt.split(".")
    k = (key.n.bit_length() + 7) // 8
    em = pow(int.from_bytes(b64u_decode(sig), "big"), key.e, key.n).to_bytes(k, "big")
    digest = SHA256_PREFIX + hashlib.sha256(f"{head}.{payload}".encode()).digest()
    expected = b"\x00\x01" + b"\xff" * (k - 3 - len(digest)) + b"\x00" + digest
    return em == expected


def claims(jwt):
    head, payload, _ = jwt.split(".")
    return json.loads(b64u_decode(head)), json.loads(b64u_decode(payload))


# ---- the fakes ---------------------------------------------------------------


class Clock:
    def __init__(self, t=T0):
        self.t = t

    def __call__(self):
        return self.t

    def advance(self, seconds):
        self.t += seconds

    def iso(self, offset):
        return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(self.t + offset))


class FakeStore:
    def __init__(self):
        self.data = {}

    def read(self, name):
        if name not in self.data:
            raise app_token.StoreMissing(f"no entry named {name}")
        return self.data[name]

    def write(self, name, blob):
        self.data[name] = bytes(blob)


class FakeGitHub:
    """Answers the two App calls. `fail` picks how it goes wrong."""

    def __init__(self, key, clock):
        self.key, self.clock = key, clock
        self.repo = REPO
        self.long_tokens = False
        self.fail = None
        self.delay = 0.0
        self.calls = []
        self.jwts = []
        self.tokens = []
        self.mutex = threading.Lock()
        self.active = 0
        self.overlap = False

    def make_token(self):
        """A token: the old short form, or the new `ghs_<app id>_<JWT>` form of about 520 characters."""
        if self.long_tokens:
            part = lambda: secrets.token_urlsafe(130)[:170].replace("-", "a").replace("_", "b")  # noqa: E731
            token = f"ghs_{APP_ID}_{part()}.{part()}.{part()}"
        else:
            token = "ghs_" + secrets.token_hex(18)
        with self.mutex:
            self.tokens.append(token)
        return token

    def __call__(self, method, url, headers, body, timeout):
        assert url.startswith("https://api.github.com/")
        path = url[len("https://api.github.com"):]
        auth = headers["Authorization"]
        assert auth.startswith("Bearer ")
        jwt = auth[len("Bearer "):]
        with self.mutex:
            self.active += 1
            if self.active > 1:
                self.overlap = True
            self.calls.append((method, path, json.loads(body) if body else None, timeout))
            if jwt not in self.jwts:
                self.jwts.append(jwt)
        try:
            if self.delay:
                time.sleep(self.delay)
            assert verify_rs256(jwt, self.key), "the JWT's signature is wrong"
            echo = f"Bad credentials {jwt} ghs_abcdefghijklmnop1234567890"
            if self.fail == "timeout":
                raise TimeoutError("timed out")
            if method == "GET":
                assert path == f"/repos/{self.repo}/installation"
                if self.fail == "no_install":
                    return 404, json.dumps({"message": f"Not Found {echo}"}).encode()
                if self.fail == "not_json":
                    return 200, b"<html>gateway</html>"
                return 200, json.dumps({"id": INSTALL_ID}).encode()
            assert path == f"/app/installations/{INSTALL_ID}/access_tokens"
            if self.fail == "refused":
                return 403, json.dumps({"message": echo}).encode()
            if self.fail == "refused_long":
                return 403, json.dumps({"message": f"Bad credentials {self.make_token()} and more"}).encode()
            if self.fail == "not_json_token":
                return 201, b"not json at all"
            if self.fail == "bad_token":
                return 201, json.dumps({"token": "ghs_ok\nevil: yes", "expires_at": self.clock.iso(3600)}).encode()
            token = self.make_token()
            return 201, json.dumps({"token": token, "expires_at": self.clock.iso(3600)}).encode()
        finally:
            with self.mutex:
                self.active -= 1


@pytest.fixture
def env(tmp_path, rsa):
    clock = Clock()
    store = FakeStore()
    store.write(app_token.ENTRY_KEY, rsa.pkcs1)
    store.write(app_token.ENTRY_ID, APP_ID.encode())
    gh = FakeGitHub(rsa, clock)
    main_dir = tmp_path / "main"
    (main_dir / ".claude").mkdir(parents=True)
    token_dir = tmp_path / "tokens" / "proj"
    (main_dir / ".claude" / "dispatch.json").write_text(
        json.dumps({"builderToken": {"repository": REPO, "folder": str(token_dir)}}), encoding="utf-8")
    projects = tmp_path / "profile" / "dispatch-projects.json"
    projects.parent.mkdir()
    projects.write_text(json.dumps({"projects": [str(main_dir)]}), encoding="utf-8")
    sleeps = []
    deps = app_token.Deps(
        store=store, http=gh, now=clock, sleep=sleeps.append, projects_file=projects,
        gh_dirs=lambda: [tmp_path / "ghcfg"], replace=os.replace, lock_wait=0.5)
    return SimpleNamespace(tmp=tmp_path, clock=clock, store=store, gh=gh, main=main_dir,
                           token_dir=token_dir, projects=projects, deps=deps, sleeps=sleeps, key=rsa)


def run(env, capsys, *args):
    capsys.readouterr()
    code = app_token.main(list(args), env.deps)
    out = capsys.readouterr()
    return code, out.out + out.err


def hosts(env):
    return (env.token_dir / "hosts.yml").read_text(encoding="utf-8")


def token_of(env):
    m = re.search(r"^\s*oauth_token:\s*(\S+)\s*$", hosts(env), re.M)
    assert m, "hosts.yml has no token line"
    return m.group(1)


def state(env):
    return json.loads((env.token_dir / "app-token-state.json").read_text(encoding="utf-8"))


def assert_no_leak(env, output, skip=()):
    """No output and no file but hosts.yml holds the key, a JWT or a token."""
    key = env.key
    needles = [key.pkcs1, key.pkcs8, key.b64.encode(), key.b64[40:72].encode(),
               key.pem.encode(), format(key.d, "x")[10:40].encode()]
    needles += [j.encode() for j in env.gh.jwts] + [t.encode() for t in env.gh.tokens]
    needles += [j.split(".")[2][:30].encode() for j in env.gh.jwts]
    for text in (output,):
        for n in needles:
            assert n.decode("latin-1") not in text
    for f in env.tmp.rglob("*"):
        if not f.is_file() or f.name == "hosts.yml" or f in skip:
            continue
        blob = f.read_bytes()
        for n in needles:
            assert n not in blob, f"{f.name} holds a secret"
    hosts_file = env.token_dir / "hosts.yml"
    if hosts_file.exists():
        blob = hosts_file.read_bytes()
        for n in needles[:6] + [j.encode() for j in env.gh.jwts]:
            assert n not in blob


# ---- the signature -----------------------------------------------------------


@pytest.mark.parametrize("which", ["pkcs1", "pkcs8"])
def test_signature_is_right_by_the_public_half(rsa, which):
    jwt = app_token.sign_jwt(getattr(rsa, which), APP_ID, T0)
    assert verify_rs256(jwt, rsa)
    head, payload = claims(jwt)
    assert head == {"alg": "RS256", "typ": "JWT"}
    assert payload["iss"] == APP_ID
    assert payload["iat"] == T0 - 60
    assert payload["exp"] > T0
    assert payload["exp"] - payload["iat"] <= 9 * 60


def test_a_wrong_message_does_not_verify(rsa):
    jwt = app_token.sign_jwt(rsa.pkcs1, APP_ID, T0)
    head, payload, sig = jwt.split(".")
    tampered = f"{head}.{payload}x.{sig}"
    assert not verify_rs256(tampered, rsa)


@pytest.mark.parametrize("junk", [b"", b"junk", b"\x30\x03\x02\x01\x00", b"\x30\x82\xff\xff"])
def test_an_unreadable_key_is_refused(junk):
    with pytest.raises(app_token.KeyFormatError):
        app_token.sign_jwt(junk, APP_ID, T0)


# ---- the request -------------------------------------------------------------


def test_request_asks_for_one_repository_and_the_listed_permissions(env, capsys):
    code, out = run(env, capsys, "start", str(env.main))
    assert code == 0
    methods = [(m, p) for m, p, _, _ in env.gh.calls]
    assert methods == [("GET", f"/repos/{REPO}/installation"),
                       ("POST", f"/app/installations/{INSTALL_ID}/access_tokens")]
    body = env.gh.calls[1][2]
    assert body == {"repositories": ["proj"], "permissions": EXPECTED_PERMISSIONS}
    assert all(0 < c[3] <= 30 for c in env.gh.calls)
    assert token_of(env) == env.gh.tokens[-1]
    assert_no_leak(env, out)


def test_hosts_yml_layout(env, capsys):
    run(env, capsys, "start", str(env.main))
    lines = hosts(env).splitlines()
    assert lines[0] == "github.com:"
    body = {k.strip(): v.strip() for k, v in (ln.split(":", 1) for ln in lines[1:])}
    assert body == {"user": "x-access-token", "oauth_token": env.gh.tokens[-1], "git_protocol": "https"}


def test_start_marks_twelve_hours_and_renews(env, capsys):
    run(env, capsys, "start", str(env.main))
    st = state(env)
    assert st["in_use_until"] == T0 + 12 * 3600
    assert st["last_error"] == ""
    assert st["expires_at"] == pytest.approx(T0 + 3600, abs=1)


def test_the_real_http_follows_no_redirect_and_calls_only_the_api():
    assert app_token.NoRedirect().redirect_request(None, None, 302, "Found", {}, "https://evil.example/") is None
    with pytest.raises(app_token.GitHubError):
        app_token.real_http("GET", "https://evil.example/x", {}, None, 1)


# ---- a renewal that fails never leaves hosts.yml without a token line --------

OLD = "github.com:\n    user: x-access-token\n    oauth_token: ghs_oldoldoldoldoldoldold\n    git_protocol: https\n"
EXPIRED_RE = re.compile(r"^\s*oauth_token:\s*expired\s*$", re.M)


def break_it(env, mode):
    if mode == "no_key":
        del env.store.data[app_token.ENTRY_KEY]
    elif mode == "no_id":
        del env.store.data[app_token.ENTRY_ID]
    elif mode == "bad_key":
        env.store.data[app_token.ENTRY_KEY] = b"junk"
    else:
        env.gh.fail = mode


MODES = ["no_key", "no_id", "bad_key", "no_install", "refused", "refused_long", "timeout", "not_json",
         "not_json_token", "bad_token"]
WORDS = {"no_install": "404", "refused": "403", "refused_long": "403"}


@pytest.mark.parametrize("old", [True, False])
@pytest.mark.parametrize("mode", MODES)
def test_after_each_failure_hosts_yml_still_has_a_token_line(env, capsys, mode, old):
    env.token_dir.mkdir(parents=True)
    if old:
        (env.token_dir / "hosts.yml").write_text(OLD, encoding="utf-8")
    break_it(env, mode)
    code, out = run(env, capsys, "start", str(env.main))
    assert code == 1
    assert (env.token_dir / "hosts.yml").exists()
    if old:
        assert hosts(env) == OLD
    else:
        assert EXPIRED_RE.search(hosts(env))
    assert token_of(env)
    names = sorted(p.name for p in env.token_dir.iterdir())
    assert names == ["app-token-state.json", "hosts.yml"]
    err = state(env)["last_error"]
    assert err
    if mode in WORDS:
        assert WORDS[mode] in err
    code, status = run(env, capsys, "status")
    assert code == 0
    assert err in status
    assert_no_leak(env, out + status)


def test_a_file_without_a_token_line_gets_expired_after_a_failure(env, capsys):
    env.token_dir.mkdir(parents=True)
    (env.token_dir / "hosts.yml").write_text(
        "github.com:\n    user: x-access-token\n    git_protocol: https\n", encoding="utf-8")
    env.gh.fail = "refused"
    code, out = run(env, capsys, "start", str(env.main))
    assert code == 1
    assert EXPIRED_RE.search(hosts(env))
    assert_no_leak(env, out)


def test_a_file_in_use_keeps_the_old_file_and_leaves_no_temp_file(env, capsys):
    env.token_dir.mkdir(parents=True)
    (env.token_dir / "hosts.yml").write_text(OLD, encoding="utf-8")

    def refuse(src, dst):
        raise PermissionError(13, "in use")

    env.deps.replace = refuse
    code, out = run(env, capsys, "start", str(env.main))
    assert code == 1
    assert hosts(env) == OLD
    assert sorted(p.name for p in env.token_dir.iterdir()) == ["app-token-state.json", "hosts.yml"]
    assert "in use" in state(env)["last_error"]
    assert len(env.sleeps) >= 3
    assert_no_leak(env, out)


def test_a_file_in_use_is_tried_again_for_a_short_while(env, capsys):
    env.token_dir.mkdir(parents=True)
    (env.token_dir / "hosts.yml").write_text(OLD, encoding="utf-8")
    seen = []

    def flaky(src, dst):
        seen.append(1)
        if len(seen) <= 2:
            raise PermissionError(13, "in use")
        os.replace(src, dst)

    env.deps.replace = flaky
    code, out = run(env, capsys, "start", str(env.main))
    assert code == 0
    assert len(seen) == 3 and len(env.sleeps) == 2
    assert token_of(env) == env.gh.tokens[-1]
    assert_no_leak(env, out)


def test_a_good_renewal_after_a_failed_one_clears_the_error(env, capsys):
    env.gh.fail = "refused"
    run(env, capsys, "start", str(env.main))
    env.gh.fail = None
    code, out = run(env, capsys, "renew", str(env.main))
    assert code == 0
    assert state(env)["last_error"] == ""
    assert token_of(env) == env.gh.tokens[-1]
    assert_no_leak(env, out)


# ---- the due rule and a project that is no longer in use ---------------------


@pytest.mark.parametrize("elapsed_min,renewed", [(19, False), (20, False), (21, True)])
def test_due_renews_only_under_forty_minutes_left(env, capsys, elapsed_min, renewed):
    run(env, capsys, "start", str(env.main))
    first = token_of(env)
    before = len(env.gh.calls)
    env.clock.advance(elapsed_min * 60)
    code, out = run(env, capsys, "renew", "--due")
    assert code == 0
    assert (len(env.gh.calls) > before) is renewed
    assert (token_of(env) != first) is renewed
    assert_no_leak(env, out)


def test_a_project_no_longer_in_use_gets_expired(env, capsys):
    run(env, capsys, "start", str(env.main))
    env.clock.advance(12 * 3600 + 1)
    before = len(env.gh.calls)
    code, out = run(env, capsys, "renew", "--due")
    assert code == 0
    assert len(env.gh.calls) == before
    assert EXPIRED_RE.search(hosts(env))
    assert state(env)["expires_at"] is None
    code, status = run(env, capsys, "status")
    assert "not in use" in status
    assert_no_leak(env, out + status)


def test_a_project_never_started_is_left_alone(env, capsys):
    code, out = run(env, capsys, "renew", "--due")
    assert code == 0
    assert not env.token_dir.exists()
    assert env.gh.calls == []


def test_renew_one_project_renews_whatever_time_is_left(env, capsys):
    run(env, capsys, "start", str(env.main))
    first = token_of(env)
    code, out = run(env, capsys, "renew", str(env.main))
    assert code == 0
    assert token_of(env) != first
    assert len(env.gh.tokens) == 2


def test_renew_one_project_not_in_use_writes_expired(env, capsys):
    run(env, capsys, "start", str(env.main))
    env.clock.advance(13 * 3600)
    before = len(env.gh.calls)
    code, out = run(env, capsys, "renew", str(env.main))
    assert code == 1  # it got no token, so it does not say done
    assert len(env.gh.calls) == before
    assert EXPIRED_RE.search(hosts(env))
    assert "start" in out


def test_status_says_in_use_minutes_left_and_last_error(env, capsys):
    run(env, capsys, "start", str(env.main))
    env.clock.advance(15 * 60)
    code, out = run(env, capsys, "status")
    assert code == 0
    lines = [ln for ln in out.splitlines() if ln.strip()]
    assert len(lines) == 1
    assert "in use" in lines[0] and "45 min left" in lines[0]
    assert str(env.main) in lines[0]


def test_a_project_without_the_key_is_left_out_and_counted(env, capsys):
    other = env.tmp / "other"
    (other / ".claude").mkdir(parents=True)
    (other / ".claude" / "dispatch.json").write_text(json.dumps({"agent": "x"}), encoding="utf-8")
    nofile = env.tmp / "nofile"
    nofile.mkdir()
    env.projects.write_text(json.dumps({"projects": [str(env.main), str(other), str(nofile)]}), encoding="utf-8")
    run(env, capsys, "start", str(env.main))
    code, out = run(env, capsys, "renew", "--due")
    assert code == 0
    assert re.search(r"2 projects? left out", out)
    code, out = run(env, capsys, "status")
    assert str(other) not in out


def test_a_project_off_the_owners_list_is_refused(env, capsys):
    env.projects.write_text(json.dumps({"projects": []}), encoding="utf-8")
    code, out = run(env, capsys, "start", str(env.main))
    assert code == 2
    assert "not on the owner's list" in out
    assert env.gh.calls == [] and not env.token_dir.exists()


# ---- the folder --------------------------------------------------------------


def set_folder(env, folder):
    (env.main / ".claude" / "dispatch.json").write_text(
        json.dumps({"builderToken": {"repository": REPO, "folder": str(folder)}}), encoding="utf-8")


def test_a_folder_inside_a_repository_is_refused(env, capsys):
    repo = env.tmp / "somerepo"
    (repo / ".git").mkdir(parents=True)
    set_folder(env, repo / "deep" / "tokens")
    code, out = run(env, capsys, "start", str(env.main))
    assert code == 2
    assert "repository" in out
    assert env.gh.calls == []
    assert not (repo / "deep").exists()


def test_a_folder_that_is_a_repository_root_is_refused(env, capsys):
    repo = env.tmp / "somerepo"
    repo.mkdir()
    (repo / ".git").write_text("gitdir: elsewhere", encoding="utf-8")
    set_folder(env, repo)
    code, out = run(env, capsys, "start", str(env.main))
    assert code == 2 and env.gh.calls == []


def test_ghs_own_config_folder_is_refused(env, capsys):
    set_folder(env, env.tmp / "ghcfg")
    code, out = run(env, capsys, "start", str(env.main))
    assert code == 2
    assert "gh" in out
    assert env.gh.calls == [] and not (env.tmp / "ghcfg").exists()


def test_a_relative_folder_is_refused(env, capsys):
    set_folder(env, "tokens/proj")
    code, out = run(env, capsys, "start", str(env.main))
    assert code == 2 and env.gh.calls == []


@pytest.mark.parametrize("repository", ["noslash", "a/b/c", "a b/c", "../x/y", ""])
def test_a_bad_repository_name_is_refused(env, capsys, repository):
    (env.main / ".claude" / "dispatch.json").write_text(
        json.dumps({"builderToken": {"repository": repository, "folder": str(env.token_dir)}}), encoding="utf-8")
    code, out = run(env, capsys, "start", str(env.main))
    assert code == 2 and env.gh.calls == []


def test_a_refused_folder_in_the_timer_run_is_reported_and_writes_nothing(env, capsys):
    repo = env.tmp / "somerepo"
    (repo / ".git").mkdir(parents=True)
    set_folder(env, repo / "tokens")
    code, out = run(env, capsys, "renew", "--due")
    assert code == 1
    assert "repository" in out
    assert not (repo / "tokens").exists()


# ---- one run at a time -------------------------------------------------------


def test_two_runs_at_once_write_one_after_the_other(env, capsys):
    env.gh.delay = 0.1
    env.deps.lock_wait = 20
    codes = []

    def go():
        codes.append(app_token.main(["start", str(env.main)], env.deps))

    threads = [threading.Thread(target=go) for _ in range(2)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(60)
    assert codes == [0, 0]
    assert env.gh.overlap is False
    assert len(env.gh.tokens) == 2
    assert token_of(env) == env.gh.tokens[-1]
    assert not (env.token_dir / "app-token.lock").exists()
    out = capsys.readouterr()
    assert_no_leak(env, out.out + out.err)


def test_a_held_lock_ends_with_its_own_exit_code(env, capsys):
    env.token_dir.mkdir(parents=True)
    (env.token_dir / "app-token.lock").write_text("held", encoding="utf-8")
    env.deps.lock_wait = 0.2
    code, out = run(env, capsys, "start", str(env.main))
    assert code == app_token.EXIT_LOCK == 75
    assert "another run" in out
    assert env.gh.calls == []
    assert (env.token_dir / "app-token.lock").exists()


def test_a_stale_lock_is_taken(env, capsys):
    env.token_dir.mkdir(parents=True)
    lock = env.token_dir / "app-token.lock"
    lock.write_text("held", encoding="utf-8")
    old = time.time() - 3600
    os.utime(lock, (old, old))
    code, out = run(env, capsys, "start", str(env.main))
    assert code == 0
    assert not lock.exists()


def test_a_lock_that_cannot_be_made_ends_at_the_deadline(env, capsys, monkeypatch):
    env.token_dir.mkdir(parents=True)
    real_open = os.open

    def deny(path, flags, mode=0o777):
        if str(path).endswith("app-token.lock"):
            raise PermissionError(13, "denied")
        return real_open(path, flags, mode)

    monkeypatch.setattr(app_token.os, "open", deny)
    env.deps.lock_wait = 0.2
    code, out = run(env, capsys, "start", str(env.main))
    assert code == 75
    assert env.gh.calls == []


def test_a_lock_is_removed_only_by_its_own_run(env):
    env.token_dir.mkdir(parents=True)
    lock = app_token.Lock(env.token_dir, 1)
    with lock:
        (env.token_dir / "app-token.lock").write_text("another run's id", encoding="utf-8")
    assert (env.token_dir / "app-token.lock").read_text(encoding="utf-8") == "another run's id"


def test_the_lock_is_released_after_a_failure(env, capsys):
    env.gh.fail = "refused"
    run(env, capsys, "start", str(env.main))
    assert not (env.token_dir / "app-token.lock").exists()


# ---- the review's findings (PR 509, first round) -----------------------------


def add_project(env, name, folder, repository=REPO):
    main = env.tmp / name
    (main / ".claude").mkdir(parents=True)
    (main / ".claude" / "dispatch.json").write_text(
        json.dumps({"builderToken": {"repository": repository, "folder": str(folder)}}), encoding="utf-8")
    listed = json.loads(env.projects.read_text(encoding="utf-8"))["projects"]
    env.projects.write_text(json.dumps({"projects": listed + [str(main)]}), encoding="utf-8")
    return main


def test_f1_a_token_of_the_new_long_form_is_taken(env, capsys):
    env.gh.long_tokens = True
    code, out = run(env, capsys, "start", str(env.main))
    assert code == 0
    token = env.gh.tokens[-1]
    assert len(token) > 500 and token.count(".") == 2
    assert token_of(env) == token
    assert_no_leak(env, out)


def test_f1_the_scrub_takes_out_a_long_token_of_the_new_form():
    part = "A1b2" * 40
    token = f"ghs_{APP_ID}_{part}.{part}.{part}"
    clean = app_token.scrub(f"Bad credentials {token} and more", limit=2000)
    assert "ghs_" not in clean and part[:20] not in clean
    assert "Bad credentials" in clean and "and more" in clean


def test_f2_gh_config_dir_in_the_environment_does_not_make_the_script_refuse(env, capsys, monkeypatch):
    monkeypatch.setenv("GH_CONFIG_DIR", str(env.token_dir))
    assert app_token.norm(env.token_dir) not in [app_token.norm(d) for d in app_token.real_gh_dirs()]
    env.deps.gh_dirs = app_token.real_gh_dirs
    code, out = run(env, capsys, "start", str(env.main))
    assert code == 0
    assert token_of(env) == env.gh.tokens[-1]


def test_f2_a_folder_holding_a_hosts_yml_the_script_did_not_write_is_refused(env, capsys):
    env.token_dir.mkdir(parents=True)
    foreign = "github.com:\n    user: someone\n    oauth_token: gho_theowners0loginvalue\n    git_protocol: https\n"
    (env.token_dir / "hosts.yml").write_text(foreign, encoding="utf-8")
    code, out = run(env, capsys, "start", str(env.main))
    assert code == 2
    assert "hosts.yml" in out
    assert hosts(env) == foreign
    assert env.gh.calls == []
    code, out = run(env, capsys, "status")
    assert "refused" in out


def test_f2_a_hosts_yml_with_one_foreign_user_among_ours_is_refused(env, capsys):
    env.token_dir.mkdir(parents=True)
    mixed = ("github.com:\n    user: x-access-token\n    oauth_token: ghs_x1x1x1x1x1x1x1x1x1x1\n"
             "other.example:\n    user: someone\n    oauth_token: gho_x\n")
    (env.token_dir / "hosts.yml").write_text(mixed, encoding="utf-8")
    code, out = run(env, capsys, "start", str(env.main))
    assert code == 2 and hosts(env) == mixed and env.gh.calls == []


def test_f3_a_lock_whose_removal_is_refused_a_few_times_is_still_removed(env, capsys, monkeypatch):
    real_remove = os.remove
    refused = []

    def flaky(path, *a, **k):
        if str(path).endswith("app-token.lock") and len(refused) < 3:
            refused.append(1)
            raise PermissionError(32, "in use by a waiting run")
        return real_remove(path, *a, **k)

    monkeypatch.setattr(app_token.os, "remove", flaky)
    code, out = run(env, capsys, "start", str(env.main))
    assert code == 0
    assert len(refused) == 3
    assert not (env.token_dir / "app-token.lock").exists()


def test_f4_a_folder_that_is_a_file_ends_with_1_and_no_traceback(env, capsys):
    afile = env.tmp / "afile"
    afile.write_text("x", encoding="utf-8")
    set_folder(env, afile)
    code, out = run(env, capsys, "start", str(env.main))
    assert code == 1
    assert "failed" in out and "Traceback" not in out


def test_f4_one_projects_fault_does_not_end_the_loop(env, capsys, monkeypatch):
    first = add_project(env, "first", env.tmp / "tokens" / "first")
    second = add_project(env, "second", env.tmp / "tokens" / "second")
    env.projects.write_text(json.dumps({"projects": [str(first), str(second), str(env.main)]}), encoding="utf-8")
    for main in (first, second, env.main):
        run(env, capsys, "start", str(main))
    env.clock.advance(25 * 60)
    real_process = app_token.process

    def process(project, deps, mode):
        if project.main == str(first):
            raise OSError(5, "a fault of the file system")
        return real_process(project, deps, mode)

    monkeypatch.setattr(app_token, "process", process)
    before = len(env.gh.tokens)
    code, out = run(env, capsys, "renew", "--due")
    assert code == 1
    assert len(env.gh.tokens) == before + 2  # the two others were renewed
    assert "OSError" in out


def test_f5_a_folder_without_hosts_yml_gets_expired_when_the_project_is_not_in_use(env, capsys):
    run(env, capsys, "start", str(env.main))
    (env.token_dir / "hosts.yml").unlink()
    env.clock.advance(13 * 3600)
    code, out = run(env, capsys, "renew", "--due")
    assert code == 0
    assert EXPIRED_RE.search(hosts(env))


def test_f5_an_empty_quoted_token_is_no_token_line(env, capsys):
    env.token_dir.mkdir(parents=True)
    (env.token_dir / "hosts.yml").write_text(
        'github.com:\n    user: x-access-token\n    oauth_token: ""\n    git_protocol: https\n', encoding="utf-8")
    env.gh.fail = "refused"
    code, out = run(env, capsys, "start", str(env.main))
    assert code == 1
    assert EXPIRED_RE.search(hosts(env))


def test_f6_two_projects_sharing_one_folder_are_both_refused(env, capsys):
    add_project(env, "twin", env.token_dir)
    code, out = run(env, capsys, "renew", "--due")
    assert code == 1
    assert out.count("shares its folder") == 2
    assert env.gh.calls == [] and not env.token_dir.exists()
    code, out = run(env, capsys, "start", str(env.main))
    assert code == 2 and env.gh.calls == []


def test_f6_a_changed_repository_is_renewed_at_the_next_due_run(env, capsys):
    run(env, capsys, "start", str(env.main))
    (env.main / ".claude" / "dispatch.json").write_text(
        json.dumps({"builderToken": {"repository": "octo/other", "folder": str(env.token_dir)}}), encoding="utf-8")
    env.gh.repo = "octo/other"
    before = len(env.gh.tokens)
    code, out = run(env, capsys, "renew", "--due")
    assert code == 0
    assert len(env.gh.tokens) == before + 1
    assert env.gh.calls[-1][2]["repositories"] == ["other"]


def test_f7_a_store_that_cannot_be_read_is_told_apart_from_a_missing_entry(env, capsys):
    class Broken(FakeStore):
        def read(self, name):
            raise app_token.StoreError("Windows error 5")

    env.deps.store = Broken()
    code, out = run(env, capsys, "start", str(env.main))
    assert code == 1
    assert "could not be read" in state(env)["last_error"]
    assert "not in the credential store" not in state(env)["last_error"]
    del env.store.data[app_token.ENTRY_KEY]
    env.deps.store = env.store
    run(env, capsys, "start", str(env.main))
    assert "not in the credential store" in state(env)["last_error"]


def test_f8_a_failure_is_not_hidden_by_a_busy_lock(env, capsys):
    bad_dir = env.tmp / "tokens" / "bad"
    bad_dir.mkdir(parents=True)
    (bad_dir / "hosts.yml").write_text("github.com:\n    user: someone\n    oauth_token: gho_x1\n", encoding="utf-8")
    bad = add_project(env, "bad", bad_dir)
    busy_dir = env.tmp / "tokens" / "busy"
    busy = add_project(env, "busy", busy_dir)
    busy_dir.mkdir(parents=True)
    (busy_dir / "app-token.lock").write_text("held", encoding="utf-8")
    run(env, capsys, "start", str(env.main))
    env.projects.write_text(json.dumps({"projects": [str(busy), str(bad), str(env.main)]}), encoding="utf-8")
    # make the busy project "in use" so the run reaches its lock
    (busy_dir / "app-token-state.json").write_text(
        json.dumps({"in_use_until": T0 + 3600, "expires_at": None, "last_error": ""}), encoding="utf-8")
    env.deps.lock_wait = 0.2
    code, out = run(env, capsys, "renew", "--due")
    assert code == 1
    assert "another run holds the lock" in out


def test_f9_a_failed_write_of_expired_is_in_the_last_error(env, capsys):
    run(env, capsys, "start", str(env.main))
    env.clock.advance(13 * 3600)

    def refuse(src, dst):
        raise PermissionError(13, "in use")

    env.deps.replace = refuse
    code, out = run(env, capsys, "renew", "--due")
    assert code == 1
    assert "in use" in state(env)["last_error"]
    assert token_of(env) != "expired"
    code, status = run(env, capsys, "status")
    assert "in use" in status.split("last error:")[1]


def test_f10_the_state_file_is_put_in_place_again_when_windows_refuses(env, capsys, monkeypatch):
    real_replace = os.replace
    refused = []

    def flaky(src, dst):
        if str(dst).endswith("app-token-state.json") and len(refused) < 2:
            refused.append(1)
            raise PermissionError(13, "in use")
        return real_replace(src, dst)

    monkeypatch.setattr(app_token.os, "replace", flaky)
    code, out = run(env, capsys, "start", str(env.main))
    assert code == 0 and len(refused) == 2
    assert state(env)["in_use_until"] == T0 + 12 * 3600


def test_f11_a_temp_file_left_by_a_killed_run_is_removed_at_the_next_run(env, capsys):
    env.token_dir.mkdir(parents=True)
    left = [env.token_dir / "hosts.yml.abc123.tmp", env.token_dir / "app-token-state.json.def456.tmp"]
    for f in left:
        f.write_text("ghs_leftbehindtokenvalue123456", encoding="utf-8")
    code, out = run(env, capsys, "start", str(env.main))
    assert code == 0
    assert not any(f.exists() for f in left)


# ---- store -------------------------------------------------------------------


def write_pem(env, text):
    path = env.tmp / "owner" / "app.private-key.pem"
    path.parent.mkdir(exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def test_store_puts_the_key_and_id_in_the_store_and_deletes_nothing(env, capsys):
    env.store.data.clear()
    pem = write_pem(env, env.key.pem)
    code, out = run(env, capsys, "store", str(pem), "--app-id", APP_ID)
    assert code == 0
    assert env.store.data[app_token.ENTRY_KEY] == env.key.pkcs1
    assert env.store.data[app_token.ENTRY_ID] == APP_ID.encode()
    assert "can be deleted" in out
    assert pem.exists()
    assert_no_leak(env, out, skip=(pem,))
    assert APP_ID not in out


def test_store_takes_a_pkcs8_file_too(env, capsys):
    env.store.data.clear()
    b64 = base64.b64encode(env.key.pkcs8).decode()
    pem = write_pem(env, f"-----BEGIN PRIVATE KEY-----\n{b64}\n-----END PRIVATE KEY-----\n")
    code, out = run(env, capsys, "store", str(pem), "--app-id", APP_ID)
    assert code == 0
    assert env.store.data[app_token.ENTRY_KEY] == env.key.pkcs8
    run(env, capsys, "start", str(env.main))
    assert token_of(env) == env.gh.tokens[-1]


def test_store_refuses_a_readback_that_differs(env, capsys):
    pem = write_pem(env, env.key.pem)

    class Corrupting(FakeStore):
        def read(self, name):
            return super().read(name)[:-1] + b"?"

    env.deps.store = Corrupting()
    code, out = run(env, capsys, "store", str(pem), "--app-id", APP_ID)
    assert code == 1
    assert "can be deleted" not in out
    assert pem.exists()
    assert_no_leak(env, out, skip=(pem,))


@pytest.mark.parametrize("text", [
    "",
    "not a key",
    "-----BEGIN ENCRYPTED PRIVATE KEY-----\nAAAA\n-----END ENCRYPTED PRIVATE KEY-----\n",
    "-----BEGIN RSA PRIVATE KEY-----\nAAAA\n-----END RSA PRIVATE KEY-----\n",
    "-----BEGIN RSA PRIVATE KEY-----\nProc-Type: 4,ENCRYPTED\nAAAA\n-----END RSA PRIVATE KEY-----\n",
])
def test_store_refuses_a_file_that_is_no_usable_key(env, capsys, text):
    env.store.data.clear()
    pem = write_pem(env, text)
    code, out = run(env, capsys, "store", str(pem), "--app-id", APP_ID)
    assert code == 2
    assert env.store.data == {}


def test_store_refuses_a_key_over_the_stores_limit(env, capsys, monkeypatch):
    env.store.data.clear()
    monkeypatch.setattr(app_token, "MAX_BLOB", 100)
    pem = write_pem(env, env.key.pem)
    code, out = run(env, capsys, "store", str(pem), "--app-id", APP_ID)
    assert code == 2 and env.store.data == {}
    assert "2,560" in out or "too large" in out


@pytest.mark.parametrize("bad", ["abc", "-5", "0", "12 34", ""])
def test_store_refuses_a_bad_app_id(env, capsys, bad):
    env.store.data.clear()
    pem = write_pem(env, env.key.pem)
    code, out = run(env, capsys, "store", str(pem), "--app-id", bad)
    assert code == 2 and env.store.data == {}


def test_store_refuses_a_missing_file(env, capsys):
    code, out = run(env, capsys, "store", str(env.tmp / "nope.pem"), "--app-id", APP_ID)
    assert code == 2


# ---- the command line --------------------------------------------------------


def test_no_action_and_unknown_actions_end_with_2(env, capsys):
    assert app_token.main([], env.deps) == 2
    assert app_token.main(["frobnicate"], env.deps) == 2
    assert app_token.main(["renew"], env.deps) == 2
    assert app_token.main(["renew", "--due", str(env.main)], env.deps) == 2
    capsys.readouterr()


def test_the_script_runs_alone_and_prints_help():
    p = subprocess.run([sys.executable, str(SCRIPT), "--help"], capture_output=True, text=True, timeout=60)
    assert p.returncode == 0
    for word in ("store", "start", "renew", "status"):
        assert word in p.stdout


def test_the_script_imports_only_the_standard_library():
    text = SCRIPT.read_text(encoding="utf-8")
    mods = set(re.findall(r"^\s*(?:import|from)\s+([A-Za-z_][A-Za-z0-9_]*)", text, re.M))
    assert mods <= set(sys.stdlib_module_names) | {"__future__"}


def test_the_scrub_takes_out_every_secret_shape(rsa):
    jwt = app_token.sign_jwt(rsa.pkcs1, APP_ID, T0)
    text = f"a {jwt} b ghs_abcdefghij123456 c github_pat_abcdefgh12345 d {rsa.pem} e {rsa.b64}"
    clean = app_token.scrub(text)
    for bad in (jwt, "ghs_abcdefghij", "github_pat_abcdefgh", "BEGIN RSA", rsa.b64[:40]):
        assert bad not in clean
