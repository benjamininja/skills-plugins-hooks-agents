#!/usr/bin/env python3
"""Get and renew the builders' one-hour GitHub token (tools #507, step 1 of #191).

Python's standard library alone. Five actions:

    store <file.pem> --app-id <n>   the owner, once: the App's key and id into the
                                    Windows Credential Manager; never deletes the file
    start <project folder>          mark the project in use for 12 hours, then renew
    renew --due                     the owner's timer: renew each project in use that
                                    has under 40 minutes left; a project no longer in
                                    use gets the word `expired` in place of its token
    renew <project folder>          renew one project, whatever time is left
    status                          one line per project

A project takes part by the key `builderToken` in its `.claude/dispatch.json`:
an object with `repository` (`owner/name`) and `folder` (a full path outside
every repository). The folder holds the `hosts.yml` that `gh` reads. The file
never stands without a token line: a new one is written beside it and put in
place in one step, and when no token can be had the old file stays, or
`expired` is written.

No value is printed, logged or kept but in `hosts.yml`: not the key, the JWT or
the token. An error is told by fixed words, a status code and GitHub's own
`message` field, with anything that looks like a secret taken out.

Exit codes: 0 done, 1 a renewal failed, 2 refused or bad arguments, 75 another
run holds the lock.
"""
from __future__ import annotations

import argparse
import base64
import binascii
import calendar
import contextlib
import dataclasses
import hashlib
import http.client
import json
import os
import re
import secrets
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Callable

API = "https://api.github.com"
ENTRY_KEY = "skills-plugins-hooks-agents/app-key"
ENTRY_ID = "skills-plugins-hooks-agents/app-id"
MAX_BLOB = 2560  # the Credential Manager's limit for one blob
HTTP_TIMEOUT = 20
MAX_ANSWER = 1_000_000
USE_SECONDS = 12 * 3600
DUE_SECONDS = 40 * 60
JWT_BACK = 60
JWT_LIFE = 8 * 60  # exp is 8 minutes ahead, 9 minutes after iat
FALLBACK_LIFE = 30 * 60
LOCK_STALE = 300
LOCK_REMOVE_TRIES = 100  # 50 ms apart
HOSTS_TRIES = 20
HOSTS_PAUSE = 0.25
EXIT_OK, EXIT_FAIL, EXIT_REFUSED, EXIT_LOCK = 0, 1, 2, 75

HOSTS_NAME = "hosts.yml"
STATE_NAME = "app-token-state.json"
LOCK_NAME = "app-token.lock"
EXPIRED = "expired"

# What the token may do: a builder's work and nothing more.
PERMISSIONS = {
    "contents": "write",
    "pull_requests": "write",
    "issues": "write",
    "checks": "read",
    "statuses": "read",
    "actions": "read",
    "metadata": "read",
}

SHA256_PREFIX = bytes.fromhex("3031300d060960864801650304020105000420")
RSA_OID = bytes.fromhex("2a864886f70d010101")

# Installation tokens are `ghs_<app id>_<JWT>` since 2026-04: long, and with dots (F1).
TOKEN_RE = re.compile(r"(?:gh[pousr]_|github_pat_)[A-Za-z0-9_.\-]{8,}")
JWT_RE = re.compile(r"eyJ[A-Za-z0-9_-]{6,}\.[A-Za-z0-9_-]{6,}\.[A-Za-z0-9_-]*")
PEM_RE = re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?(?:-----END [A-Z ]*PRIVATE KEY-----|\Z)", re.S)
OPAQUE_RE = re.compile(
    r"(?=[A-Za-z0-9+/=_-]*[A-Z])(?=[A-Za-z0-9+/=_-]*[a-z])(?=[A-Za-z0-9+/=_-]*[0-9])[A-Za-z0-9+/=_-]{40,}")
CONTROL_RE = re.compile(r"[\x00-\x1f\x7f]+")
TOKEN_OK_RE = re.compile(r"[A-Za-z0-9_.\-]{20,8192}")  # GitHub's advice: assume no length
REPO_RE = re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+")
APP_ID_RE = re.compile(r"[1-9][0-9]{0,18}")
# a token line holds a token or the word expired; `oauth_token: ""` is none
TOKEN_LINE_RE = re.compile(r"^[ \t]*oauth_token:[ \t]*([A-Za-z0-9_.\-]+)[ \t]*$", re.M)
USER_LINE_RE = re.compile(r"^[ \t]*user:[ \t]*(\S*)[ \t]*$", re.M)
TMP_NAMES = (HOSTS_NAME + ".*.tmp", STATE_NAME + ".*.tmp")


# ---- errors ------------------------------------------------------------------


class Failure(Exception):
    """A run went wrong. The message is fixed words and never a value."""


class StoreError(Failure):
    """The credential store could not be read."""


class StoreMissing(StoreError):
    """The store was read and holds no such entry."""


class KeyFormatError(Failure):
    pass


class GitHubError(Failure):
    pass


class HostsInUse(Failure):
    pass


class Refusal(Exception):
    """The request is refused before anything is written."""


class LockBusy(Exception):
    pass


def scrub(text: str, *secret_values: str, limit: int = 200) -> str:
    """Take anything that looks like a key, a JWT or a token out of a text."""
    for value in secret_values:
        if value:
            text = text.replace(value, "***")
    for pattern in (PEM_RE, JWT_RE, TOKEN_RE, OPAQUE_RE):
        text = pattern.sub("***", text)
    return CONTROL_RE.sub(" ", text).strip()[:limit]


# ---- the key and the signature -----------------------------------------------


def _node(buf: bytes, pos: int):
    """One DER node at pos: (tag, content start, content end)."""
    tag, length = buf[pos], buf[pos + 1]
    pos += 2
    if length & 0x80:
        count = length & 0x7F
        if count == 0 or count > 4:
            raise KeyFormatError("the key is not readable")
        length = int.from_bytes(buf[pos:pos + count], "big")
        pos += count
    end = pos + length
    if end > len(buf):
        raise KeyFormatError("the key is not readable")
    return tag, pos, end


def _children(buf: bytes, start: int, end: int):
    out = []
    while start < end:
        tag, s, e = _node(buf, start)
        out.append((tag, s, e))
        start = e
    if start != end:
        raise KeyFormatError("the key is not readable")
    return out


def _int(buf: bytes, node) -> int:
    tag, s, e = node
    if tag != 0x02 or e <= s:
        raise KeyFormatError("the key is not readable")
    return int.from_bytes(buf[s:e], "big")


def parse_rsa_key(der: bytes) -> tuple[int, int, int]:
    """(n, e, d) from a PKCS#1 or an unencrypted PKCS#8 RSA private key in DER."""
    try:
        tag, s, e = _node(der, 0)
        if tag != 0x30 or e != len(der):
            raise KeyFormatError("the key is not readable")
        items = _children(der, s, e)
        if len(items) >= 3 and items[1][0] == 0x30 and items[2][0] == 0x04:
            algo = der[items[1][1]:items[1][2]]
            if RSA_OID not in algo:
                raise KeyFormatError("the key is not an RSA key")
            return parse_rsa_key(der[items[2][1]:items[2][2]])
        if len(items) < 9:
            raise KeyFormatError("the key is not readable")
        n, pub, d = _int(der, items[1]), _int(der, items[2]), _int(der, items[3])
    except (IndexError, ValueError):
        raise KeyFormatError("the key is not readable") from None
    if n.bit_length() < 1024 or pub < 3 or d < 2 or d >= n:
        raise KeyFormatError("the key is not a usable RSA key")
    return n, pub, d


def _b64u(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def sign_jwt(der: bytes, app_id: str, now: float) -> str:
    """An RS256 JWT for the App: iat 60 seconds back, at most 9 minutes long."""
    n, e, d = parse_rsa_key(der)
    header = {"alg": "RS256", "typ": "JWT"}
    payload = {"iat": int(now) - JWT_BACK, "exp": int(now) + JWT_LIFE, "iss": str(app_id)}
    signing = ".".join(_b64u(json.dumps(part, separators=(",", ":")).encode()) for part in (header, payload))
    k = (n.bit_length() + 7) // 8
    info = SHA256_PREFIX + hashlib.sha256(signing.encode("ascii")).digest()
    if k < len(info) + 11:
        raise KeyFormatError("the key is too short to sign")
    block = b"\x00\x01" + b"\xff" * (k - 3 - len(info)) + b"\x00" + info
    m = int.from_bytes(block, "big")
    s = pow(m, d, n)
    if pow(s, e, n) != m:
        raise KeyFormatError("the key does not sign correctly")
    return f"{signing}.{_b64u(s.to_bytes(k, 'big'))}"


def pem_to_der(text: str) -> bytes:
    m = re.search(r"-----BEGIN (RSA PRIVATE KEY|PRIVATE KEY)-----\s*(.*?)\s*-----END \1-----", text, re.S)
    if not m or ":" in m.group(2):
        raise Refusal("the file is not an unencrypted RSA private key in PEM form (PKCS#1 or PKCS#8)")
    try:
        return base64.b64decode(re.sub(r"\s+", "", m.group(2)), validate=True)
    except (binascii.Error, ValueError):
        raise Refusal("the key file's text is not valid base64") from None


# ---- the credential store ----------------------------------------------------


class WinStore:
    """The Windows Credential Manager, generic entries, by ctypes."""

    def __init__(self):
        import ctypes
        from ctypes import wintypes

        class CREDENTIAL(ctypes.Structure):
            _fields_ = [
                ("Flags", wintypes.DWORD), ("Type", wintypes.DWORD),
                ("TargetName", wintypes.LPWSTR), ("Comment", wintypes.LPWSTR),
                ("LastWritten", wintypes.FILETIME), ("CredentialBlobSize", wintypes.DWORD),
                ("CredentialBlob", ctypes.POINTER(ctypes.c_ubyte)), ("Persist", wintypes.DWORD),
                ("AttributeCount", wintypes.DWORD), ("Attributes", ctypes.c_void_p),
                ("TargetAlias", wintypes.LPWSTR), ("UserName", wintypes.LPWSTR),
            ]

        advapi = ctypes.WinDLL("advapi32", use_last_error=True)
        advapi.CredReadW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD,
                                     ctypes.POINTER(ctypes.POINTER(CREDENTIAL))]
        advapi.CredReadW.restype = wintypes.BOOL
        advapi.CredWriteW.argtypes = [ctypes.POINTER(CREDENTIAL), wintypes.DWORD]
        advapi.CredWriteW.restype = wintypes.BOOL
        advapi.CredFree.argtypes = [ctypes.c_void_p]
        advapi.CredFree.restype = None
        self._c, self._cred, self._adv = ctypes, CREDENTIAL, advapi

    def read(self, name: str) -> bytes:
        c = self._c
        found = c.POINTER(self._cred)()
        if not self._adv.CredReadW(name, 1, 0, c.byref(found)):
            code = c.get_last_error()
            if code == 1168:  # ERROR_NOT_FOUND
                raise StoreMissing(f"no entry named {name} in the Windows Credential Manager")
            raise StoreError(f"the Windows Credential Manager could not read {name} (Windows error {code})")
        try:
            cred = found.contents
            return c.string_at(cred.CredentialBlob, cred.CredentialBlobSize)
        finally:
            self._adv.CredFree(found)

    def write(self, name: str, blob: bytes) -> None:
        c = self._c
        buf = (c.c_ubyte * len(blob)).from_buffer_copy(blob)
        cred = self._cred()
        cred.Type = 1  # CRED_TYPE_GENERIC
        cred.TargetName = name
        cred.CredentialBlobSize = len(blob)
        cred.CredentialBlob = c.cast(buf, c.POINTER(c.c_ubyte))
        cred.Persist = 2  # CRED_PERSIST_LOCAL_MACHINE
        if not self._adv.CredWriteW(c.byref(cred), 0):
            raise StoreError(f"could not write {name} to the Windows Credential Manager "
                             f"(Windows error {c.get_last_error()})")


def real_store():
    if sys.platform != "win32":
        raise StoreError("the Windows Credential Manager is the only store this script knows")
    return WinStore()


# ---- GitHub ------------------------------------------------------------------


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def real_http(method: str, url: str, headers: dict, body: bytes | None, timeout: float):
    """One call to api.github.com: (status, answer bytes). No redirect is followed."""
    if not url.startswith(API + "/"):
        raise GitHubError("refused a call outside https://api.github.com")
    opener = urllib.request.build_opener(NoRedirect)
    request = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with opener.open(request, timeout=timeout) as response:
            return response.status, response.read(MAX_ANSWER)
    except urllib.error.HTTPError as exc:
        try:
            return exc.code, exc.read(MAX_ANSWER)
        finally:
            exc.close()
    except TimeoutError:
        raise GitHubError(f"GitHub did not answer within {HTTP_TIMEOUT} s") from None
    except urllib.error.URLError as exc:
        if isinstance(exc.reason, TimeoutError):
            raise GitHubError(f"GitHub did not answer within {HTTP_TIMEOUT} s") from None
        raise GitHubError("api.github.com could not be reached") from None
    except (OSError, http.client.HTTPException) as exc:
        raise GitHubError(f"the call to GitHub failed ({type(exc).__name__})") from None


@dataclasses.dataclass
class Deps:
    store: object
    http: Callable
    now: Callable[[], float]
    sleep: Callable[[float], None]
    projects_file: Path
    gh_dirs: Callable[[], list]
    replace: Callable = os.replace
    lock_wait: float = 5.0


def profile_dir() -> Path:
    """The user profile folder, from the system and not from an environment variable."""
    if sys.platform == "win32":
        import ctypes
        buf = ctypes.create_unicode_buffer(520)
        if ctypes.windll.shell32.SHGetFolderPathW(0, 40, 0, 0, buf) == 0 and buf.value:
            return Path(buf.value)
    return Path.home()


def real_gh_dirs() -> list:
    # GH_CONFIG_DIR is left out on purpose: #191 sets it to the project's own token
    # folder, so naming it here would refuse the right folder. A folder holding a
    # hosts.yml this script did not write is refused by check_folder instead.
    dirs = []
    if os.environ.get("XDG_CONFIG_HOME"):
        dirs.append(Path(os.environ["XDG_CONFIG_HOME"]) / "gh")
    if os.environ.get("APPDATA"):
        dirs.append(Path(os.environ["APPDATA"]) / "GitHub CLI")
    dirs.append(Path.home() / ".config" / "gh")
    return dirs


def real_deps() -> Deps:
    return Deps(store=real_store(), http=real_http, now=time.time, sleep=time.sleep,
                projects_file=profile_dir() / ".claude" / "dispatch-projects.json",
                gh_dirs=real_gh_dirs, replace=os.replace)


def api_call(deps: Deps, method: str, path: str, jwt: str, body: dict | None, what: str, known: list):
    headers = {"Authorization": f"Bearer {jwt}", "Accept": "application/vnd.github+json",
               "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "session-dispatch-app-token"}
    data = None
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    try:
        status, raw = deps.http(method, API + path, headers, data, HTTP_TIMEOUT)
    except Failure:
        raise
    except TimeoutError:
        raise GitHubError(f"GitHub did not answer within {HTTP_TIMEOUT} s") from None
    except OSError as exc:
        raise GitHubError(f"the call to GitHub failed ({type(exc).__name__})") from None
    try:
        answer = json.loads(raw.decode("utf-8"))
    except ValueError:
        answer = None
    if not 200 <= status < 300:
        message = answer.get("message") if isinstance(answer, dict) else None
        tail = f": {scrub(message, *known)}" if isinstance(message, str) and message else ""
        raise GitHubError(f"GitHub refused {what} (HTTP {status}){tail}")
    if not isinstance(answer, dict):
        raise GitHubError(f"GitHub's answer to {what} was not JSON")
    return answer


def parse_time(text) -> float | None:
    try:
        return float(calendar.timegm(time.strptime(text, "%Y-%m-%dT%H:%M:%SZ")))
    except (TypeError, ValueError):
        return None


@dataclasses.dataclass
class Project:
    main: str
    repository: str
    folder: Path

    @property
    def name(self) -> str:
        return self.repository.split("/", 1)[1]


def get_token(project: Project, deps: Deps, known: list) -> tuple[str, float]:
    def read(entry: str, what: str) -> bytes:
        try:
            return deps.store.read(entry)
        except StoreMissing:
            raise StoreError(f"the App {what} is not in the credential store") from None
        except StoreError:
            raise StoreError(f"the credential store could not be read for the App {what}") from None

    key = read(ENTRY_KEY, "key")
    try:
        app_id = read(ENTRY_ID, "id").decode("ascii").strip()
    except UnicodeDecodeError:
        raise StoreError("the stored App id is not a number") from None
    if not APP_ID_RE.fullmatch(app_id):
        raise StoreError("the stored App id is not a number")
    try:
        jwt = sign_jwt(key, app_id, deps.now())
    except KeyFormatError:
        raise KeyFormatError("the stored key is not a readable RSA key") from None
    known.append(jwt)
    install = api_call(deps, "GET", f"/repos/{project.repository}/installation", jwt, None,
                       "the installation lookup", known)
    install_id = install.get("id")
    if not isinstance(install_id, int) or isinstance(install_id, bool) or install_id <= 0:
        raise GitHubError("GitHub's installation answer had no id")
    body = {"repositories": [project.name], "permissions": dict(PERMISSIONS)}
    answer = api_call(deps, "POST", f"/app/installations/{install_id}/access_tokens", jwt, body,
                      "the token request", known)
    token = answer.get("token")
    if not isinstance(token, str) or not TOKEN_OK_RE.fullmatch(token):
        raise GitHubError("GitHub's token answer held no usable token")
    known.append(token)
    expires = parse_time(answer.get("expires_at"))
    if expires is None:
        expires = deps.now() + FALLBACK_LIFE
    return token, expires


# ---- the project's folder: hosts.yml, state, lock ----------------------------


def norm(path) -> str:
    """One spelling of a path: realpath can add the \\\\?\\ prefix once the folder exists."""
    text = os.path.realpath(str(path))
    if text.startswith("\\\\?\\") and not text.startswith("\\\\?\\UNC\\"):
        text = text[4:]
    return os.path.normcase(text)


def check_folder(text, deps: Deps) -> Path:
    if not isinstance(text, str) or not os.path.isabs(text):
        raise Refusal("the folder in builderToken must be a full path")
    folder = Path(os.path.realpath(text))
    for gh_dir in deps.gh_dirs():
        if norm(gh_dir) == norm(folder):
            raise Refusal("the folder is gh's own config folder")
    probe = folder
    while True:
        if (probe / ".git").exists():
            raise Refusal("the folder lies inside a git repository")
        if probe.parent == probe:
            break
        probe = probe.parent
    existing = folder / HOSTS_NAME
    if existing.is_file():
        try:
            users = USER_LINE_RE.findall(existing.read_text(encoding="utf-8", errors="replace"))
        except OSError:
            users = []
        own = bool(users) and all(user == "x-access-token" for user in users)
        if not own:
            raise Refusal("the folder holds a hosts.yml this script did not write (its user is not x-access-token)")
    return folder


def hosts_text(token: str) -> str:
    return f"github.com:\n    user: x-access-token\n    oauth_token: {token}\n    git_protocol: https\n"


def hosts_token(folder: Path) -> str | None:
    try:
        text = (folder / HOSTS_NAME).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    m = TOKEN_LINE_RE.search(text)
    return m.group(1) if m else None


def _atomic(folder: Path, name: str, text: str, replace: Callable, retry: Callable | None):
    target = folder / name
    tmp = folder / f"{name}.{secrets.token_hex(6)}.tmp"
    try:
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        tries = HOSTS_TRIES if retry else 1
        for attempt in range(tries):
            try:
                replace(tmp, target)
                return
            except PermissionError:
                if retry and attempt < tries - 1:
                    retry(HOSTS_PAUSE)
        raise HostsInUse(f"{name} is in use by another program and could not be replaced")
    finally:
        with contextlib.suppress(OSError):
            os.remove(tmp)


def put_hosts(folder: Path, token: str, deps: Deps) -> None:
    _atomic(folder, HOSTS_NAME, hosts_text(token), deps.replace, deps.sleep)


def ensure_token_line(folder: Path, deps: Deps) -> None:
    if hosts_token(folder) is None:
        put_hosts(folder, EXPIRED, deps)


def read_state(folder: Path) -> dict:
    state = {"in_use_until": 0, "expires_at": None, "last_error": "", "repository": ""}
    try:
        raw = json.loads((folder / STATE_NAME).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return state
    if isinstance(raw, dict):
        for key in state:
            if key in raw:
                state[key] = raw[key]
    for key in ("in_use_until",):
        if not isinstance(state[key], (int, float)):
            state[key] = 0
    if state["expires_at"] is not None and not isinstance(state["expires_at"], (int, float)):
        state["expires_at"] = None
    if not isinstance(state["last_error"], str):
        state["last_error"] = ""
    if not isinstance(state["repository"], str):
        state["repository"] = ""
    return state


def write_state(folder: Path, state: dict, deps: Deps) -> None:
    try:
        _atomic(folder, STATE_NAME, json.dumps(state, indent=2) + "\n", os.replace, deps.sleep)
    except OSError:
        raise Failure("the state file could not be written") from None


def remove_leftovers(folder: Path) -> None:
    """Temp files of a run that was killed: one can hold a live token."""
    for pattern in TMP_NAMES:
        for path in folder.glob(pattern):
            with contextlib.suppress(OSError):
                path.unlink()


class Lock:
    """A lock file in the folder, made by exclusive create."""

    def __init__(self, folder: Path, wait: float):
        self.path, self.wait = folder / LOCK_NAME, wait
        self.mine = secrets.token_hex(8)

    def _stamp(self):
        """The lock file's time, by a stat alone: a waiting run never opens the file,
        so it can never be what keeps the holder from removing it (F3)."""
        try:
            return os.path.getmtime(self.path)
        except OSError:
            return None

    def _held(self):
        try:
            return self.path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            return None

    def __enter__(self):
        deadline = time.monotonic() + self.wait
        while True:
            try:
                fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
                with os.fdopen(fd, "w", encoding="utf-8") as handle:
                    handle.write(self.mine)
                return self
            except (FileExistsError, PermissionError):
                if time.monotonic() >= deadline:
                    raise LockBusy(str(self.path.parent)) from None
                stamp = self._stamp()
                if stamp is not None and time.time() - stamp > LOCK_STALE:
                    # a crashed run's lock: taken down only if it is still the one judged stale
                    held = self._held()
                    if self._stamp() == stamp and self._held() == held:
                        with contextlib.suppress(OSError):
                            os.remove(self.path)
                    continue
                time.sleep(0.05)

    def __exit__(self, *exc):
        # Windows refuses a remove while another run has the file open: try again for a while
        for _ in range(LOCK_REMOVE_TRIES):
            if self._held() != self.mine:
                break
            try:
                os.remove(self.path)
                break
            except FileNotFoundError:
                break
            except OSError:
                time.sleep(0.05)
        return False


# ---- the projects ------------------------------------------------------------


def listed_projects(deps: Deps) -> list:
    try:
        raw = json.loads(deps.projects_file.read_text(encoding="utf-8-sig"))
    except OSError:
        raise Refusal("the owner's list of projects could not be read") from None
    except ValueError:
        raise Refusal("the owner's list of projects is not valid JSON") from None
    items = raw.get("projects") if isinstance(raw, dict) else None
    if not isinstance(items, list):
        raise Refusal("the owner's list of projects has no projects list")
    return [p for p in items if isinstance(p, str)]


def builder_token_config(main: str):
    """The builderToken object of a project's dispatch.json, or None when it has none."""
    path = Path(main) / ".claude" / "dispatch.json"
    try:
        raw = json.loads(path.read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        return None
    except OSError:
        raise Refusal("the project's dispatch.json could not be read") from None
    except ValueError:
        raise Refusal("the project's dispatch.json is not valid JSON") from None
    if not isinstance(raw, dict) or "builderToken" not in raw:
        return None
    return raw["builderToken"]


def make_project(main: str, config, deps: Deps) -> Project:
    if not isinstance(config, dict):
        raise Refusal("builderToken must be an object")
    repository = config.get("repository")
    if (not isinstance(repository, str) or not REPO_RE.fullmatch(repository)
            or any(part in (".", "..") for part in repository.split("/"))):
        raise Refusal("builderToken.repository must be owner/name")
    return Project(main=main, repository=repository, folder=check_folder(config.get("folder"), deps))


def one_project(main: str, deps: Deps) -> Project:
    wanted = norm(main)
    if wanted not in {norm(p) for p in listed_projects(deps)}:
        raise Refusal(f"{main} is not on the owner's list of projects")
    found, _, refused = all_projects(deps)
    for project in found:
        if norm(project.main) == wanted:
            return project
    for other, why in refused:
        if norm(other) == wanted:
            raise Refusal(why)
    raise Refusal(f"{main} has no builderToken in its .claude/dispatch.json")


def all_projects(deps: Deps):
    """(projects, left out, [(main, refusal)]) over the owner's list. Two projects
    that name one folder are both refused: one's token would overwrite the other's."""
    found, left_out, refused = [], 0, []
    for main in listed_projects(deps):
        try:
            config = builder_token_config(main)
            if config is None:
                left_out += 1
                continue
            found.append(make_project(main, config, deps))
        except Refusal as exc:
            refused.append((main, str(exc)))
        except OSError as exc:
            refused.append((main, f"the folder could not be checked ({type(exc).__name__})"))
    keys = [norm(project.folder) for project in found]  # each spelled once
    clean = []
    for project, key in zip(found, keys):
        if keys.count(key) > 1:
            refused.append((project.main, "shares its folder with another listed project"))
        else:
            clean.append(project)
    return clean, left_out, refused


# ---- one renewal -------------------------------------------------------------


def _minutes(seconds: float) -> int:
    return max(0, int(seconds // 60))


def process(project: Project, deps: Deps, mode: str) -> tuple[str, str]:
    """mode: start, force or due. Returns (kind, words); kind is renewed, fresh,
    expired, idle or failed."""
    folder = project.folder
    if mode != "start" and not folder.is_dir():
        return "idle", "never started"
    folder.mkdir(parents=True, exist_ok=True)
    with Lock(folder, deps.lock_wait):
        remove_leftovers(folder)
        state = read_state(folder)
        before = dict(state)
        now = deps.now()
        if mode == "start":
            state["in_use_until"] = now + USE_SECONDS
        try:
            if state["in_use_until"] <= now:
                # not in use: a token line must still stand, and it must say expired
                if hosts_token(folder) == EXPIRED:
                    return "idle", "not in use"
                try:
                    put_hosts(folder, EXPIRED, deps)
                except Failure as exc:
                    state["last_error"] = scrub(str(exc), limit=400)
                    return "failed", state["last_error"]
                state["expires_at"] = None
                state["last_error"] = ""
                return "expired", "no longer in use, expired written"
            left = None if state["expires_at"] is None else state["expires_at"] - now
            held = hosts_token(folder)
            same_repository = state["repository"] == project.repository
            if (mode == "due" and left is not None and left >= DUE_SECONDS and same_repository
                    and held not in (None, EXPIRED)):
                return "fresh", f"{_minutes(left)} min left"
            known: list = []
            try:
                token, expires = get_token(project, deps, known)
                put_hosts(folder, token, deps)
            except Failure as exc:
                state["last_error"] = scrub(str(exc), *known, limit=400)
                try:
                    ensure_token_line(folder, deps)
                except Failure as again:
                    state["last_error"] = scrub(f"{state['last_error']}; {again}", *known, limit=400)
                return "failed", state["last_error"]
            state["expires_at"] = expires
            state["repository"] = project.repository
            state["last_error"] = ""
            return "renewed", f"token good for {_minutes(expires - now)} min"
        except (Failure, LockBusy):
            raise
        except Exception as exc:  # a fault we did not foresee: its type only, never its text
            state["last_error"] = f"unexpected error ({type(exc).__name__})"
            with contextlib.suppress(Exception):
                ensure_token_line(folder, deps)
            return "failed", state["last_error"]
        finally:
            if state != before:
                write_state(folder, state, deps)


# ---- the actions -------------------------------------------------------------


def do_store(args, deps: Deps) -> int:
    if not APP_ID_RE.fullmatch(args.app_id):
        raise Refusal("--app-id must be the App's number")
    path = Path(args.file)
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        raise Refusal("the key file could not be read as text") from None
    der = pem_to_der(text)
    try:
        parse_rsa_key(der)
    except KeyFormatError:
        raise Refusal("the file does not hold a usable RSA private key") from None
    if len(der) > MAX_BLOB:
        raise Refusal(f"the key is too large for the Credential Manager (limit {MAX_BLOB:,} bytes)")
    id_blob = args.app_id.encode("ascii")
    deps.store.write(ENTRY_KEY, der)
    deps.store.write(ENTRY_ID, id_blob)
    if deps.store.read(ENTRY_KEY) != der or deps.store.read(ENTRY_ID) != id_blob:
        print("The store's entries do not match what was written. Keep the key file and run store again.")
        return EXIT_FAIL
    print("Stored the App's key and id in the credential store and read both back: they match.")
    print("The key file can be deleted. This script does not delete it.")
    return EXIT_OK


def do_one(args, deps: Deps, mode: str) -> int:
    project = one_project(args.project, deps)
    kind, words = process(project, deps, mode)
    if mode == "force" and kind in ("idle", "expired"):
        # it made no token: the project is not in use, and `start` is what marks it
        print(f"{project.main}: {kind}, {words}; no token was made, run start to use the project again")
        return EXIT_FAIL
    print(f"{project.main}: {kind}, {words}")
    return EXIT_FAIL if kind == "failed" else EXIT_OK


def do_due(deps: Deps) -> int:
    projects, left_out, refused = all_projects(deps)
    counts = {"renewed": 0, "fresh": 0, "expired": 0, "idle": 0, "failed": 0}
    busy = 0
    for main, why in refused:
        print(f"{main}: refused, {why}")
        counts["failed"] += 1
    for project in projects:
        try:
            kind, words = process(project, deps, "due")
        except LockBusy:
            print(f"{project.main}: another run holds the lock, left for the next run")
            busy += 1
            continue
        except Failure as exc:
            kind, words = "failed", scrub(str(exc))
        except OSError as exc:
            kind, words = "failed", f"the file system refused ({type(exc).__name__})"
        counts[kind] += 1
        if kind in ("renewed", "expired", "failed"):
            print(f"{project.main}: {kind}, {words}")
    summary = ", ".join(f"{v} {k}" for k, v in counts.items() if v)
    print(f"renew --due: {summary or 'nothing to do'}")
    if left_out:
        print(f"{left_out} project{'s' if left_out != 1 else ''} left out (no builderToken)")
    if counts["failed"]:
        return EXIT_FAIL  # a failure is never hidden by another project's busy lock
    return EXIT_LOCK if busy else EXIT_OK


def do_status(deps: Deps) -> int:
    projects, left_out, refused = all_projects(deps)
    now = deps.now()
    for main, why in refused:
        print(f"{main}: refused, {why}")
    for project in projects:
        state = read_state(project.folder)
        in_use = state["in_use_until"] > now
        token = hosts_token(project.folder)
        if state["expires_at"] is not None and token not in (None, EXPIRED):
            left = state["expires_at"] - now
            held = f"{_minutes(left)} min left" if left > 0 else "token past its time"
        elif token == EXPIRED:
            held = "expired"
        elif token is not None:
            held = "token of unknown age"
        else:
            held = "no token"
        error = scrub(state["last_error"], limit=400) or "none"
        print(f"{project.main}: {'in use' if in_use else 'not in use'}, {held}, last error: {error}")
    if left_out:
        print(f"{left_out} project{'s' if left_out != 1 else ''} left out (no builderToken)")
    return EXIT_OK


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="app_token.py",
        description="Get and renew the builders' one-hour GitHub token. Prints no key, JWT or token.")
    sub = parser.add_subparsers(dest="action", required=True)
    s = sub.add_parser("store", help="the owner, once: put the App's key and id in the credential store")
    s.add_argument("file", help="the App's private key file (.pem); never deleted")
    s.add_argument("--app-id", required=True, help="the App's number")
    s = sub.add_parser("start", help="mark a project in use for 12 hours, then renew it")
    s.add_argument("project", help="the project's main checkout")
    s = sub.add_parser("renew", help="renew one project, or --due ones")
    s.add_argument("project", nargs="?", help="the project's main checkout")
    s.add_argument("--due", action="store_true", help="each project in use with under 40 minutes left")
    sub.add_parser("status", help="one line per project")
    return parser


def main(argv=None, deps: Deps | None = None) -> int:
    parser = build_parser()
    try:
        args = parser.parse_args(argv)
        if args.action == "renew" and bool(args.project) == bool(args.due):
            parser.error("renew takes a project folder or --due, one of the two")
    except SystemExit as exc:
        return exc.code if isinstance(exc.code, int) else EXIT_REFUSED
    try:
        deps = deps or real_deps()
        if args.action == "store":
            return do_store(args, deps)
        if args.action == "start":
            return do_one(args, deps, "start")
        if args.action == "renew":
            return do_due(deps) if args.due else do_one(args, deps, "force")
        return do_status(deps)
    except Refusal as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return EXIT_REFUSED
    except LockBusy as exc:
        print(f"another run holds the lock in {exc}; try again in a minute", file=sys.stderr)
        return EXIT_LOCK
    except Failure as exc:
        print(f"failed: {scrub(str(exc))}", file=sys.stderr)
        return EXIT_FAIL
    except OSError as exc:
        print(f"failed: the file system refused ({type(exc).__name__})", file=sys.stderr)
        return EXIT_FAIL


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        with contextlib.suppress(AttributeError, ValueError):
            stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
