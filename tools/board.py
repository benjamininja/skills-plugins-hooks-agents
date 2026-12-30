"""Projects boards: the one route to a board, with the boards-only token from the credential store.

Usage:
  python tools/board.py items  <owner> <number> [--limit N]
  python tools/board.py fields <owner> <number>
  python tools/board.py views  <owner> <number>
  python tools/board.py facts  <owner> <number>
  python tools/board.py status <owner> <number> <issue or pull request URL> [--to <option name>]
  python tools/board.py add   <owner> <number> (<issue or pull request URL> | --content-id <I_ or PR_ id>)
  python tools/board.py set    <owner> <number> --item <id> --field <id>
                               (--text T | --number N | --date YYYY-MM-DD | --option <id> | --iteration <id>)
  python tools/board.py clear  <owner> <number> --item <id> --field <id>
  python tools/board.py remove <owner> <number> --item <id>
  python tools/board.py field-add    <owner> <number> --name N --type single-select|text|number|date
                                     [--option NAME[:COLOR] ...]
  python tools/board.py field-delete <owner> <number> --field <id> [--force]
  python tools/board.py view-add     <owner> <number> --name N --layout table|board|roadmap
                                     [--filter F] [--group-by <field id>] [--columns-by <field id>]
  python tools/board.py view-set     <owner> <number> --view <id> [--name N] [--layout L] [--filter F]
  python tools/board.py view-delete  <owner> <number> --view <id>

<owner> is a GitHub login, or @me. The board is always the viewer's own: a login
given must be the token's own, read once with gh api user, or the script stops
with exit 2 (#307). Every call is the script's own GraphQL query or mutation
through gh api graphql, a fixed text held as a constant, with each value as a
separate -f or -F argument (#328), except set --number and field-add, whose request
goes to the child as a JSON body on standard input (#329, #365). view-add with a
grouping is the one REST call, a POST to the viewer's own board path with a JSON
body: GraphQL has no grouping input (#365). field-delete refuses a field that holds
a value on any item, or one whose values it cannot read, unless --force; field-delete, view-set and view-delete refuse an
id that is not on the named board. No call turns a workflow on or off, and none
changes a view's grouping after it is made: facts reads the workflows only.
status finds one item by its content's URL in the pages of the items query and prints
one line: the URL and its Status, or no status, or archived (#498). With --to it sets
the single-select field Status to the option of that name, matched without regard to
case, through the set mutation; the same Status already writes nothing. It stops with
exit 2, writing nothing, when the item is not on the board, when the board has no
single-select field Status, or when no option has that name.
No gh project command is used, since it asks GitHub for
more than the project scope. The token is a classic token holding the
`project` scope alone (#285). It is read from the operating system's credential
store under ENTRY, never from an environment variable or a file, and is handed
to each gh child process alone, in that child's GH_TOKEN. Everything the child
prints is scrubbed of the value before it is shown, and the script prints no
header. A missing entry stops the script with exit 2, naming the entry only.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import subprocess
import sys

ENTRY = "skills-plugins-hooks-agents/boards-token"
TIMEOUT = 120
TOKEN_RE = re.compile(r"(?:gh[pousr]_|github_pat_)[A-Za-z0-9_]{8,}")
OWNER_RE = re.compile(r"@me|[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})")
NUMBER_RE = re.compile(r"[0-9]{1,6}")
URL_RE = re.compile(r"https://github\.com/[A-Za-z0-9._-]+/[A-Za-z0-9._-]+/(?:issues|pull)/[0-9]+")
ITEM_RE = re.compile(r"PVTI_[A-Za-z0-9_-]{1,64}")
FIELD_RE = re.compile(r"PVT[A-Z]*F_[A-Za-z0-9_-]{1,64}")
OPTION_RE = re.compile(r"[A-Za-z0-9_-]{1,64}")
DATE_RE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
# A plain decimal, with an optional exponent; a finite value alone passes (#329).
VALUE_NUMBER_RE = re.compile(r"-?(?:[0-9]{1,15}(?:\.[0-9]{0,15})?|\.[0-9]{1,15})(?:[eE][-+]?[0-9]{1,3})?")
REPO_RE = re.compile(r"[A-Za-z0-9._-]+/[A-Za-z0-9._-]+")
VIEW_RE = re.compile(r"PVTV_[A-Za-z0-9_-]{1,64}")
CONTENT_RE = re.compile(r"(?:I|PR)_[A-Za-z0-9_-]{1,64}")
# a name or a filter: any text but a control character
NAME_RE = re.compile(r"[^\x00-\x1f\x7f]{1,100}")
FILTER_RE = re.compile(r"[^\x00-\x1f\x7f]{0,1000}")
COLORS = ("BLUE", "GRAY", "GREEN", "ORANGE", "PINK", "PURPLE", "RED", "YELLOW")
FIELD_TYPES = {"single-select": "SINGLE_SELECT", "text": "TEXT", "number": "NUMBER", "date": "DATE"}
LAYOUTS = {"table": "TABLE_LAYOUT", "board": "BOARD_LAYOUT", "roadmap": "ROADMAP_LAYOUT"}
# The field types whose values ITEM_VALUES_QUERY reads: their value types implement
# ProjectV2ItemFieldValueCommon. Any other field's use cannot be read, so field-delete
# refuses it without --force (#365, the review's F2).
READABLE_TYPES = ("TEXT", "NUMBER", "DATE", "SINGLE_SELECT", "MULTI_SELECT", "ITERATION")
# Variables a child must not see: another login, a GitHub Enterprise host, or
# gh's debug output, which prints request headers.
DROP = ("GH_TOKEN", "GITHUB_TOKEN", "GH_ENTERPRISE_TOKEN", "GITHUB_ENTERPRISE_TOKEN",
        "GH_HOST", "GH_DEBUG", "DEBUG")
# The token holds the project scope alone (#285); read:project is its read half.
# Any other scope fails D2, not only the repository ones by name.
ALLOWED_SCOPES = ("project", "read:project")
ERROR_NOT_FOUND = 1168  # ERROR_NOT_FOUND from CredReadW
CRED_TYPE_GENERIC = 1
# ---- the fixed query texts (#328) --------------------------------------------
# Each reads or writes ProjectV2 alone, so the project scope covers it. No value
# is ever placed in a text: values go as GraphQL variables, one argument each.
FIELD_NAME = "field { ... on ProjectV2FieldCommon { id name } }"
BOARD_QUERY = "query($number: Int!) { viewer { projectV2(number: $number) { id number } } }"
ITEMS_QUERY = (
    "query($number: Int!, $first: Int!, $after: String) { viewer { projectV2(number: $number) "
    "{ items(first: $first, after: $after) { totalCount pageInfo { hasNextPage endCursor } "
    "nodes { id type isArchived content { __typename "
    "... on DraftIssue { title } "
    "... on Issue { number title url state repository { nameWithOwner } } "
    "... on PullRequest { number title url state repository { nameWithOwner } } } "
    "fieldValues(first: 50) { nodes { __typename "
    f"... on ProjectV2ItemFieldTextValue {{ text {FIELD_NAME} }} "
    f"... on ProjectV2ItemFieldNumberValue {{ number {FIELD_NAME} }} "
    f"... on ProjectV2ItemFieldDateValue {{ date {FIELD_NAME} }} "
    f"... on ProjectV2ItemFieldSingleSelectValue {{ name optionId {FIELD_NAME} }} "
    f"... on ProjectV2ItemFieldIterationValue {{ title iterationId startDate {FIELD_NAME} }} "
    "} } } } } } }"
)
FIELDS_QUERY = (
    "query($number: Int!) { viewer { projectV2(number: $number) { fields(first: 100) "
    "{ totalCount nodes { __typename ... on ProjectV2FieldCommon { id databaseId name dataType } "
    "... on ProjectV2SingleSelectField { options { id name } } "
    "... on ProjectV2IterationField { configuration { "
    "iterations { id title startDate duration } "
    "completedIterations { id title startDate duration } } } } } } } }"
)
VIEWS_QUERY = (
    "query($number: Int!) { viewer { projectV2(number: $number) "
    "{ views(first: 50) { totalCount nodes { id number name layout filter } } } } }"
)
FACTS_QUERY = (
    "query($number: Int!) { viewer { projectV2(number: $number) { id number title public closed "
    "shortDescription url workflows(first: 50) { totalCount nodes { name number enabled } } } } }"
)
# field-delete's check: which field each item holds a value in. The six value types
# a made field can hold share ProjectV2ItemFieldValueCommon (#365).
ITEM_VALUES_QUERY = (
    "query($number: Int!, $first: Int!, $after: String) { viewer { projectV2(number: $number) "
    "{ items(first: $first, after: $after) { pageInfo { hasNextPage endCursor } nodes { id "
    "fieldValues(first: 100) { pageInfo { hasNextPage } nodes { "
    "... on ProjectV2ItemFieldValueCommon { field { ... on ProjectV2FieldCommon { id } } } "
    "} } } } } } }"
)
RESOURCE_QUERY = (
    "query($url: URI!) { resource(url: $url) { __typename "
    "... on Issue { id } ... on PullRequest { id } } }"
)
ADD_MUTATION = (
    "mutation($project: ID!, $content: ID!) { addProjectV2ItemById("
    "input: {projectId: $project, contentId: $content}) { item { id } } }"
)
FIELD_COMMON = "... on ProjectV2FieldCommon { id name dataType }"
FIELD_ADD_MUTATION = (
    "mutation($project: ID!, $name: String!, $type: ProjectV2CustomFieldType!, "
    "$options: [ProjectV2SingleSelectFieldOptionInput!]) { createProjectV2Field(input: "
    "{projectId: $project, name: $name, dataType: $type, singleSelectOptions: $options}) "
    f"{{ projectV2Field {{ {FIELD_COMMON} "
    "... on ProjectV2SingleSelectField { options { id name color } } } } }"
)
FIELD_DELETE_MUTATION = (
    "mutation($field: ID!) { deleteProjectV2Field(input: {fieldId: $field}) "
    f"{{ projectV2Field {{ {FIELD_COMMON} }} }} }}"
)
VIEW_FIELDS = "projectV2View { id number name layout filter }"
VIEW_ADD_MUTATION = (
    "mutation($project: ID!, $name: String!, $layout: ProjectV2ViewLayout!) { createProjectV2View("
    f"input: {{projectId: $project, name: $name, layout: $layout}}) {{ {VIEW_FIELDS} }} }}"
)
# a variable left out is a field left out, so view-set changes only what it is given
VIEW_SET_MUTATION = (
    "mutation($view: ID!, $name: String, $layout: ProjectV2ViewLayout, $filter: String) "
    "{ updateProjectV2View(input: {viewId: $view, name: $name, layout: $layout, filter: $filter}) "
    f"{{ {VIEW_FIELDS} }} }}"
)
VIEW_DELETE_MUTATION = (
    "mutation($view: ID!) { deleteProjectV2View(input: {viewId: $view}) "
    "{ projectV2View { id number name } } }"
)
CLEAR_MUTATION = (
    "mutation($project: ID!, $item: ID!, $field: ID!) { clearProjectV2ItemFieldValue(input: "
    "{projectId: $project, itemId: $item, fieldId: $field}) { projectV2Item { id } } }"
)
REMOVE_MUTATION = (
    "mutation($project: ID!, $item: ID!) { deleteProjectV2Item(input: "
    "{projectId: $project, itemId: $item}) { deletedItemId } }"
)
# The REST call that makes a view with a grouping (#365); GraphQL has no grouping input.
REST_VERSION = "X-GitHub-Api-Version: 2026-03-10"
VIEW_REST_PATH = "users/{user_id}/projectsV2/{number}/views"


def _set_mutation(gql_type: str, key: str) -> str:
    return ("mutation($project: ID!, $item: ID!, $field: ID!, $value: " + gql_type + ") "
            "{ updateProjectV2ItemFieldValue(input: {projectId: $project, itemId: $item, "
            "fieldId: $field, value: {" + key + ": $value}}) { projectV2Item { id } } }")


# the set flag's name in the arguments -> (its fixed mutation, the gh api flag for its value;
# None: the request goes as a JSON body on standard input, #329)
SET_MUTATIONS = {
    "text": (_set_mutation("String!", "text"), "-f"),
    "value_number": (_set_mutation("Float!", "number"), None),
    "date": (_set_mutation("Date!", "date"), "-f"),
    "option": (_set_mutation("String!", "singleSelectOptionId"), "-f"),
    "iteration": (_set_mutation("String!", "iterationId"), "-f"),
}
READS = (BOARD_QUERY, ITEMS_QUERY, FIELDS_QUERY, VIEWS_QUERY, RESOURCE_QUERY, FACTS_QUERY,
         ITEM_VALUES_QUERY)
WRITES = (ADD_MUTATION, *(m for m, _ in SET_MUTATIONS.values()), FIELD_ADD_MUTATION,
          FIELD_DELETE_MUTATION, VIEW_ADD_MUTATION, VIEW_SET_MUTATION, VIEW_DELETE_MUTATION,
          CLEAR_MUTATION, REMOVE_MUTATION)
QUERIES = READS + WRITES
PAGE = 100  # GitHub's largest page
# What a failed lookup of an issue answers, in three kinds (#331). A rate limit or an
# SSO refusal can come as FORBIDDEN or an HTTP 403, so it is read first and passed on
# as it came, like any other failure.
OTHER_RE = re.compile(r"rate limit|RATE_LIMITED|SAML|\bSSO\b", re.IGNORECASE)
# Not found or not visible: GitHub answers both the same way, on purpose, so no
# answer can mean absence alone and no line may say the item does not exist.
UNSEEN_RE = re.compile(r"NOT_FOUND|Could not resolve|HTTP 404")
# a scope or access refusal GitHub names as one
REFUSED_RE = re.compile(r"INSUFFICIENT_SCOPES|FORBIDDEN|requires one of the following scopes")
UNSEEN_LINE = ("the boards token cannot see that repository, or no issue or pull request "
               "is at that link: {url}")
REFUSED_LINE = "the boards token cannot read that repository's issue or pull request"
# A negative value argparse reads as an option when it follows a space (#331):
# its own matcher takes -3 and -.5 but not -1.25e2 or -3.
ARGPARSE_NEGATIVE_RE = re.compile(r"-[0-9]+|-[0-9]*\.[0-9]+")


class StoreError(Exception):
    """The credential store gave no token. The message names the entry, never a value."""


# ---- the credential store ------------------------------------------------


def decode_blob(blob: bytes) -> str:
    """cmdkey and the Credential Manager store UTF-16-LE; other tools store UTF-8."""
    if len(blob) % 2 == 0 and blob[1::2] and not any(blob[1::2]):
        return blob.decode("utf-16-le")
    return blob.decode("utf-8", errors="replace")


def read_windows(entry: str) -> str:
    import ctypes
    from ctypes import wintypes

    class CREDENTIAL(ctypes.Structure):
        _fields_ = [
            ("Flags", wintypes.DWORD),
            ("Type", wintypes.DWORD),
            ("TargetName", wintypes.LPWSTR),
            ("Comment", wintypes.LPWSTR),
            ("LastWritten", wintypes.FILETIME),
            ("CredentialBlobSize", wintypes.DWORD),
            ("CredentialBlob", ctypes.POINTER(ctypes.c_ubyte)),
            ("Persist", wintypes.DWORD),
            ("AttributeCount", wintypes.DWORD),
            ("Attributes", ctypes.c_void_p),
            ("TargetAlias", wintypes.LPWSTR),
            ("UserName", wintypes.LPWSTR),
        ]

    advapi = ctypes.WinDLL("advapi32", use_last_error=True)
    cred_read = advapi.CredReadW
    cred_read.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD,
                          ctypes.POINTER(ctypes.POINTER(CREDENTIAL))]
    cred_read.restype = wintypes.BOOL
    cred_free = advapi.CredFree
    cred_free.argtypes = [ctypes.c_void_p]
    cred_free.restype = None

    found = ctypes.POINTER(CREDENTIAL)()
    if not cred_read(entry, CRED_TYPE_GENERIC, 0, ctypes.byref(found)):
        code = ctypes.get_last_error()
        if code == ERROR_NOT_FOUND:
            raise StoreError(f"no generic entry named {entry} in the Windows Credential Manager")
        raise StoreError(f"CredReadW could not read {entry}: Windows error {code}")
    try:
        cred = found.contents
        blob = ctypes.string_at(cred.CredentialBlob, cred.CredentialBlobSize)
    finally:
        cred_free(found)
    return decode_blob(blob)


def store_argv(entry: str, platform: str) -> list[str] | None:
    """The fallback outside Windows: one store tool whose stdout is the value."""
    if platform == "darwin":
        return ["security", "find-generic-password", "-s", entry, "-w"]
    if platform.startswith("linux"):
        return ["secret-tool", "lookup", "service", entry]
    return None


def store_run(argv: list[str]) -> tuple[int, str]:
    try:
        p = subprocess.run(argv, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=TIMEOUT)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 127, type(exc).__name__
    return p.returncode, p.stdout


def read_token(entry: str = ENTRY, platform: str | None = None, runner=store_run) -> str:
    platform = platform or sys.platform
    if platform == "win32":
        value = read_windows(entry)
    else:
        argv = store_argv(entry, platform)
        if argv is None:
            raise StoreError(f"no credential store is known on {platform}")
        code, out = runner(argv)
        if code != 0:
            # the tool's output is never shown: on a failure it can hold nothing
            # useful, and on a partial success it could hold the value
            raise StoreError(f"{argv[0]} found no entry named {entry} (exit {code})")
        value = out
    value = value.strip()
    if not value:
        raise StoreError(f"the entry {entry} is empty")
    return value


# ---- one child process per call --------------------------------------------


def child_env(token: str, base: dict[str, str] | None = None) -> dict[str, str]:
    env = {k: v for k, v in (os.environ if base is None else base).items()
           if k.upper() not in DROP}
    env["GH_TOKEN"] = token
    return env


def run(argv: list[str], token: str, stdin: str | None = None) -> tuple[int, str, str]:
    try:
        p = subprocess.run(argv, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=TIMEOUT, env=child_env(token), input=stdin)
    except subprocess.TimeoutExpired:
        return 124, "", f"timed out after {TIMEOUT}s"
    except OSError as exc:
        return 127, "", str(exc)
    return p.returncode, p.stdout, p.stderr


def scrub(text: str, token: str | None = None) -> str:
    if token:
        text = text.replace(token, "***")
    return TOKEN_RE.sub("***", text)


def first_line(text: str) -> str:
    for line in text.splitlines():
        if line.strip():
            return line.strip()
    return ""


# ---- arguments -------------------------------------------------------------


def pattern(regex: re.Pattern, what: str):
    def check(text: str) -> str:
        if not regex.fullmatch(text):
            raise argparse.ArgumentTypeError(f"expected {what}")
        return text
    return check


def number_arg(text: str) -> float:
    """A decimal that is a finite number: nan, inf and an overflow stop here (#329)."""
    if not VALUE_NUMBER_RE.fullmatch(text) or not math.isfinite(float(text)):
        raise argparse.ArgumentTypeError("expected a finite number")
    return float(text)


def limit_arg(text: str) -> str:
    if not NUMBER_RE.fullmatch(text) or not 1 <= int(text) <= 1000:
        raise argparse.ArgumentTypeError("expected a number from 1 to 1000")
    return str(int(text))


def option_arg(text: str) -> dict[str, str]:
    """NAME or NAME:COLOR; a name alone is GRAY. GitHub asks a description, here empty."""
    name, sep, color = text.rpartition(":")
    if not sep or color.upper() not in COLORS:
        name, color = text, "GRAY"
    if not NAME_RE.fullmatch(name):
        raise argparse.ArgumentTypeError("expected an option name, or NAME:COLOR")
    return {"name": name, "color": color.upper(), "description": ""}


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="board.py", description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="action", required=True)

    def board(p):
        p.add_argument("owner", type=pattern(OWNER_RE, "a GitHub login or @me"))
        p.add_argument("number", type=pattern(NUMBER_RE, "a board number"))
        return p

    def item_field(p, field=True):
        p.add_argument("--item", required=True, type=pattern(ITEM_RE, "an item id (PVTI_...)"))
        if field:
            p.add_argument("--field", required=True, type=pattern(FIELD_RE, "a field id (PVT..F_...)"))
        return p

    items = board(sub.add_parser("items", help="list the board's items"))
    items.add_argument("--limit", type=limit_arg, default="100")
    board(sub.add_parser("fields", help="list the board's fields"))
    board(sub.add_parser("views", help="list the board's views"))
    board(sub.add_parser("facts", help="the board's title, visibility and workflows"))
    status = board(sub.add_parser("status", help="read, or with --to set, one item's Status"))
    status.add_argument("url", type=pattern(URL_RE, "an issue or pull request URL on github.com"))
    status.add_argument("--to", type=pattern(NAME_RE, "a Status option name"))
    add = board(sub.add_parser("add", help="add an issue or a pull request"))
    content = add.add_mutually_exclusive_group(required=True)
    content.add_argument("url", nargs="?",
                         type=pattern(URL_RE, "an issue or pull request URL on github.com"))
    content.add_argument("--content-id", type=pattern(CONTENT_RE, "an issue or pull request id"))
    item_field(board(sub.add_parser("clear", help="clear one field of one item")))
    item_field(board(sub.add_parser("remove", help="remove one item from the board")), field=False)
    field_add = board(sub.add_parser("field-add", help="make a field"))
    field_add.add_argument("--name", required=True, type=pattern(NAME_RE, "a field name"))
    field_add.add_argument("--type", required=True, choices=sorted(FIELD_TYPES))
    field_add.add_argument("--option", action="append", type=option_arg, default=[])
    field_delete = board(sub.add_parser("field-delete", help="delete a field"))
    field_delete.add_argument("--field", required=True,
                              type=pattern(FIELD_RE, "a field id (PVT..F_...)"))
    field_delete.add_argument("--force", action="store_true",
                              help="delete it even when an item holds a value in it")
    view_add = board(sub.add_parser("view-add", help="make a view"))
    view_add.add_argument("--name", required=True, type=pattern(NAME_RE, "a view name"))
    view_add.add_argument("--layout", required=True, choices=sorted(LAYOUTS))
    view_add.add_argument("--filter", type=pattern(FILTER_RE, "a filter"))
    view_add.add_argument("--group-by", type=pattern(FIELD_RE, "a field id (PVT..F_...)"))
    view_add.add_argument("--columns-by", type=pattern(FIELD_RE, "a field id (PVT..F_...)"))
    view_set = board(sub.add_parser("view-set", help="change a view's name, layout or filter"))
    view_set.add_argument("--view", required=True, type=pattern(VIEW_RE, "a view id (PVTV_...)"))
    view_set.add_argument("--name", type=pattern(NAME_RE, "a view name"))
    view_set.add_argument("--layout", choices=sorted(LAYOUTS))
    view_set.add_argument("--filter", type=pattern(FILTER_RE, "a filter"))
    view_delete = board(sub.add_parser("view-delete", help="delete a view"))
    view_delete.add_argument("--view", required=True, type=pattern(VIEW_RE, "a view id (PVTV_...)"))
    edit = item_field(board(sub.add_parser("set", help="set one field of one item")))
    value = edit.add_mutually_exclusive_group(required=True)
    value.add_argument("--text")
    value.add_argument("--number", dest="value_number", type=number_arg)
    value.add_argument("--date", type=pattern(DATE_RE, "a date YYYY-MM-DD"))
    value.add_argument("--option", type=pattern(OPTION_RE, "a single-select option id"))
    value.add_argument("--iteration", type=pattern(OPTION_RE, "an iteration id"))
    for flag, text in zip(argv, argv[1:]):
        # --number or a prefix of it, then a negative value argparse would read as an option
        if (len(flag) > 2 and "--number".startswith(flag) and VALUE_NUMBER_RE.fullmatch(text)
                and text.startswith("-") and not ARGPARSE_NEGATIVE_RE.fullmatch(text)):
            edit.error(f"a negative number is written with the equals sign, as --number={text}")
    args = parser.parse_args(argv)
    if args.action == "field-add" and (args.type == "single-select") != bool(args.option):
        field_add.error("a single-select field takes at least one --option, and no other type takes one")
    if args.action == "view-set" and all(v is None for v in (args.name, args.layout, args.filter)):
        view_set.error("give at least one of --name, --layout and --filter")
    return args


# ---- the calls -------------------------------------------------------------


def graphql(query: str, *values: str) -> list[str]:
    """One gh api graphql call: the fixed text, then each value as its own argument
    (-f for a string, -F for a number the script has checked)."""
    return ["gh", "api", "graphql", "-f", f"query={query}", *values]


def board_call(number: str, jq: str) -> list[str]:
    return graphql(BOARD_QUERY, "-F", f"number={number}") + ["--jq", jq]


def items_call(number: str, first: int, after: str | None = None) -> list[str]:
    argv = graphql(ITEMS_QUERY, "-F", f"number={number}", "-F", f"first={first}")
    if after:
        argv += ["-f", f"after={after}"]
    return argv


def fields_call(number: str) -> list[str]:
    return graphql(FIELDS_QUERY, "-F", f"number={number}")


def views_call(number: str) -> list[str]:
    return graphql(VIEWS_QUERY, "-F", f"number={number}")


def resource_call(url: str) -> list[str]:
    return graphql(RESOURCE_QUERY, "-f", f"url={url}") + ["--jq", ".data.resource.id // empty"]


def add_call(project_id: str, content_id: str) -> list[str]:
    return graphql(ADD_MUTATION, "-f", f"project={project_id}", "-f", f"content={content_id}")


BODY_CALL = ["gh", "api", "graphql", "--input", "-"]


def set_call(args: argparse.Namespace, project_id: str) -> tuple[list[str], str | None]:
    """The child's argv, and the JSON body for its standard input or None."""
    for name, (mutation, flag) in SET_MUTATIONS.items():
        value = getattr(args, name)
        if value is None:
            continue
        if flag is None:
            # the fixed text and a variables object, built by the json module: the
            # value is a JSON number, and nothing is joined into the text (#329)
            body = json.dumps({"query": mutation, "variables": {
                "project": project_id, "item": args.item, "field": args.field, "value": value}},
                allow_nan=False)
            return list(BODY_CALL), body
        # one value=... argument, so a value that starts with a dash stays a value
        return graphql(mutation, "-f", f"project={project_id}", "-f", f"item={args.item}",
                       "-f", f"field={args.field}", flag, f"value={value}"), None
    raise ValueError("no value to set")


# ---- the actions -----------------------------------------------------------


class OwnerError(Exception):
    """The token's login is not the board's owner. The message names neither."""


class ContentError(Exception):
    """The token cannot see or read the issue or pull request to add, or nothing is
    at its link. The message names no token."""


LOGIN_CALL = ["gh", "api", "user", "--jq", ".login"]


def check_owner(owner: str, token: str, runner) -> tuple[int, str]:
    """The board is always the viewer's own, so a login given must be the token's
    own (#307). Returns (0, "") when it is, or the failed lookup."""
    if owner == "@me":
        return 0, ""
    code, out, err = runner(LOGIN_CALL, token)
    login = out.strip()
    if code != 0 or not login:
        return code or 1, err or "the token's login was not found"
    if login.lower() != owner.lower():
        raise OwnerError("boards of another owner are not supported")
    return 0, ""


def items(args: argparse.Namespace, token: str, runner) -> tuple[int, str, str]:
    """Pages of up to 100 until --limit, printed as one {"totalCount", "items"} object.
    An answer that cannot be read as a page is passed on as it came."""
    limit, nodes, after, total = int(args.limit), [], None, 0
    while len(nodes) < limit:
        code, out, err = runner(items_call(args.number, min(PAGE, limit - len(nodes)), after), token)
        if code != 0:
            return code, out, err
        try:
            page = json.loads(out)["data"]["viewer"]["projectV2"]["items"]
            total, info = page["totalCount"], page["pageInfo"]
            nodes += page["nodes"]
        except (ValueError, KeyError, TypeError):
            return code, out, err
        if not page["nodes"] or not info.get("hasNextPage") or not info.get("endCursor"):
            break
        after = info["endCursor"]
    text = json.dumps({"totalCount": total, "items": nodes[:limit]}, ensure_ascii=False)
    return 0, text + "\n", ""


def board_id(number: str, token: str, runner) -> tuple[int, str, str]:
    code, out, err = runner(board_call(number, ".data.viewer.projectV2.id"), token)
    project_id = out.strip()
    if code != 0 or not project_id:
        return code or 1, "", err or "the board's id was not found"
    return 0, project_id, ""


def add(args: argparse.Namespace, project_id: str, token: str, runner) -> tuple[int, str, str]:
    # No fallback to another token in any branch (#328). Three lines, not one (#331).
    if args.content_id:
        # the node id is added as given: no lookup, so the answer is GitHub's own (#365)
        return runner(add_call(project_id, args.content_id), token)
    code, out, err = runner(resource_call(args.url), token)
    if code == 0:
        content_id = out.strip()
        if not content_id:
            raise ContentError(UNSEEN_LINE.format(url=args.url))  # the resource came back null
        return runner(add_call(project_id, content_id), token)
    text = f"{err}\n{out}"
    if OTHER_RE.search(text):
        return code, out, err
    if UNSEEN_RE.search(text):
        raise ContentError(UNSEEN_LINE.format(url=args.url))
    if REFUSED_RE.search(text):
        raise ContentError(REFUSED_LINE)
    return code, out, err


class Refusal(Exception):
    """The script will not make the call: a field in use, or an id not on the board."""


class CallFailed(Exception):
    """A step of a several-call action failed; its answer is passed on as it came."""

    def __init__(self, code: int, out: str, err: str):
        super().__init__(err)
        self.answer = (code, out, err)


USER_ID_CALL = ["gh", "api", "user", "--jq", ".id"]


def call_json(runner, token: str, argv: list[str], *path: str, stdin: str | None = None):
    """One call whose answer is JSON; the value at path, or CallFailed."""
    code, out, err = runner(argv, token) if stdin is None else runner(argv, token, stdin=stdin)
    if code != 0:
        raise CallFailed(code, out, err)
    try:
        value = json.loads(out)
        for key in path:
            value = value[key]
    except (ValueError, KeyError, TypeError):
        raise CallFailed(1, out, err or "the answer could not be read") from None
    return value


def board_nodes(query: str, kind: str, number: str, token: str, runner) -> list[dict]:
    """The board's fields or views, read with the action's own query."""
    found = call_json(runner, token, graphql(query, "-F", f"number={number}"),
                      "data", "viewer", "projectV2")
    try:
        return list(found[kind]["nodes"])
    except (KeyError, TypeError):
        raise CallFailed(1, "", f"the board's {kind} could not be read") from None


def on_board(nodes: list[dict], node_id: str, what: str, number: str) -> dict:
    """The node with that id, or a refusal: no write reaches another board by an id."""
    for node in nodes:
        if isinstance(node, dict) and node.get("id") == node_id:
            return node
    raise Refusal(f"{what} {node_id} is not on board {number}")


def values_held(number: str, field_id: str, token: str, runner) -> tuple[int, int]:
    """(items holding a value in the field, items whose values could not all be read)."""
    held = unread = 0
    after = None
    while True:
        argv = graphql(ITEM_VALUES_QUERY, "-F", f"number={number}", "-F", f"first={PAGE}")
        if after:
            argv += ["-f", f"after={after}"]
        page = call_json(runner, token, argv, "data", "viewer", "projectV2", "items")
        try:
            for node in page["nodes"]:
                values = node["fieldValues"]
                if any(((v or {}).get("field") or {}).get("id") == field_id
                       for v in values["nodes"]):
                    held += 1
                elif values["pageInfo"]["hasNextPage"]:
                    unread += 1
            info = page["pageInfo"]
        except (KeyError, TypeError, AttributeError):
            raise CallFailed(1, "", "an item page could not be read") from None
        if not page["nodes"] or not info.get("hasNextPage") or not info.get("endCursor"):
            return held, unread
        after = info["endCursor"]


def field_add(args: argparse.Namespace, project_id: str, token: str, runner) -> tuple[int, str, str]:
    variables = {"project": project_id, "name": args.name, "type": FIELD_TYPES[args.type]}
    if args.option:
        variables["options"] = args.option
    body = json.dumps({"query": FIELD_ADD_MUTATION, "variables": variables})
    return runner(list(BODY_CALL), token, stdin=body)


def field_delete(args: argparse.Namespace, token: str, runner) -> tuple[int, str, str]:
    field = on_board(board_nodes(FIELDS_QUERY, "fields", args.number, token, runner),
                     args.field, "field", args.number)
    what = f"field {field.get('name')} ({field.get('dataType')}, {args.field})"
    if not args.force:
        if field.get("dataType") not in READABLE_TYPES:
            raise Refusal(f"{what}: whether an item holds a value in a field of this type cannot "
                          "be read; --force deletes it unread")
        held, unread = values_held(args.number, args.field, token, runner)
        if held:
            raise Refusal(f"{what} holds a value on {held} item(s) of board {args.number}; "
                          "--force deletes it with its values")
        if unread:
            raise Refusal(f"{what}: the values of {unread} item(s) could not all be read; "
                          "--force deletes it unread")
    return runner(graphql(FIELD_DELETE_MUTATION, "-f", f"field={args.field}"), token)


def view_set_call(view_id: str, name=None, layout=None, filter_text=None) -> list[str]:
    argv = graphql(VIEW_SET_MUTATION, "-f", f"view={view_id}")
    for key, value in (("name", name), ("layout", layout), ("filter", filter_text)):
        if value is not None:
            argv += ["-f", f"{key}={value}"]
    return argv


def view_add(args: argparse.Namespace, project_id: str, token: str, runner) -> tuple[int, str, str]:
    if args.group_by or args.columns_by:
        # the REST call: GraphQL has no grouping input. Fields go by their integer ids.
        fields = board_nodes(FIELDS_QUERY, "fields", args.number, token, runner)
        body = {"name": args.name, "layout": args.layout}
        if args.filter is not None:
            body["filter"] = args.filter
        for field_id, key in ((args.group_by, "group_by"), (args.columns_by, "vertical_group_by")):
            if field_id:
                database_id = on_board(fields, field_id, "field", args.number).get("databaseId")
                if not isinstance(database_id, int) or isinstance(database_id, bool):
                    raise Refusal(f"field {field_id} has no integer id to group by")
                body[key] = [database_id]
        code, out, err = runner(USER_ID_CALL, token)
        user_id = out.strip()
        if code != 0 or not user_id.isdigit():
            return code or 1, "", err or "the token's user id was not found"
        path = VIEW_REST_PATH.format(user_id=user_id, number=args.number)
        return runner(["gh", "api", "--method", "POST", "-H", REST_VERSION, path, "--input", "-"],
                      token, stdin=json.dumps(body))
    made = call_json(runner, token, graphql(VIEW_ADD_MUTATION, "-f", f"project={project_id}",
                                            "-f", f"name={args.name}",
                                            "-f", f"layout={LAYOUTS[args.layout]}"),
                     "data", "createProjectV2View", "projectV2View")
    if not isinstance(made, dict) or not isinstance(made.get("id"), str):
        raise CallFailed(1, "", "the new view's id did not come back")
    if args.filter is None:
        return 0, json.dumps(made, ensure_ascii=False) + "\n", ""
    # GraphQL's create takes no filter: the new view's filter is set in a second call
    code, out, err = runner(view_set_call(made["id"], filter_text=args.filter), token)
    if code != 0:
        err += (f"\nboard.py: view {made.get('name')} ({made['id']}) was made on board "
                f"{args.number} without its filter\n")
    return code, out, err


def view_set(args: argparse.Namespace, token: str, runner) -> tuple[int, str, str]:
    on_board(board_nodes(VIEWS_QUERY, "views", args.number, token, runner),
             args.view, "view", args.number)
    layout = LAYOUTS[args.layout] if args.layout else None
    return runner(view_set_call(args.view, args.name, layout, args.filter), token)


def view_delete(args: argparse.Namespace, token: str, runner) -> tuple[int, str, str]:
    on_board(board_nodes(VIEWS_QUERY, "views", args.number, token, runner),
             args.view, "view", args.number)
    return runner(graphql(VIEW_DELETE_MUTATION, "-f", f"view={args.view}"), token)


STATUS_FIELD_NAME = "Status"
NO_STATUS = "no status"


def find_item(args: argparse.Namespace, token: str, runner) -> dict:
    """The board's item whose content has the URL, read page by page, or a Refusal
    that counts the items whose content the token cannot see (#498). A read that lacks the
    card is made once more before the refusal, as a card that moves while the pages are
    read can be missed (#652)."""
    wanted = args.url.lower()
    for _read in range(2):
        after, unseen = None, 0
        while True:
            argv = items_call(args.number, PAGE, after)
            page = call_json(runner, token, argv, "data", "viewer", "projectV2", "items")
            try:
                nodes, info = list(page["nodes"]), page["pageInfo"]
                for node in nodes:
                    content = node.get("content")
                    if not content:
                        unseen += 1
                    elif str(content.get("url", "")).lower() == wanted:
                        return node
            except (KeyError, TypeError, AttributeError):
                raise CallFailed(1, "", "an item page could not be read") from None
            if not nodes or not info.get("hasNextPage") or not info.get("endCursor"):
                break
            after = info["endCursor"]
    line = f"{args.url} is not on board {args.number}; two reads did not find it"
    if unseen:
        line += f"; the board holds {unseen} item(s) whose content the token cannot see"
    raise Refusal(line)


def status_of(item: dict, field_id: str | None = None) -> tuple[str | None, str | None]:
    """(name, option id) of the item's single-select Status, or (None, None). The field
    is told by its id where that is known, else by its name."""
    for value in (item.get("fieldValues") or {}).get("nodes") or []:
        if not isinstance(value, dict) or value.get("__typename") != "ProjectV2ItemFieldSingleSelectValue":
            continue
        field = value.get("field") or {}
        if (field.get("id") == field_id) if field_id else (field.get("name") == STATUS_FIELD_NAME):
            return value.get("name"), value.get("optionId")
    return None, None


def status(args: argparse.Namespace, token: str, runner) -> tuple[int, str, str]:
    item = find_item(args, token, runner)
    old, old_option = status_of(item)
    if args.to is None:
        archived = " (archived)" if item.get("isArchived") else ""
        return 0, f"{args.url}: {old or NO_STATUS}{archived}\n", ""
    fields = board_nodes(FIELDS_QUERY, "fields", args.number, token, runner)
    field = next((f for f in fields if isinstance(f, dict) and f.get("name") == STATUS_FIELD_NAME
                  and f.get("dataType") == "SINGLE_SELECT"), None)
    if field is None:
        raise Refusal(f"board {args.number} has no single-select field {STATUS_FIELD_NAME}")
    options = [o for o in field.get("options") or [] if isinstance(o, dict)]
    option = next((o for o in options if str(o.get("name", "")).casefold() == args.to.casefold()), None)
    if option is None:
        raise Refusal(f"no Status option is named {args.to}; the options are: "
                      + ", ".join(str(o.get("name")) for o in options))
    old, old_option = status_of(item, field["id"])
    if old_option == option["id"]:
        return 0, f"{args.url}: already {option['name']}, nothing written\n", ""
    code, project_id, err = board_id(args.number, token, runner)
    if code != 0:
        return code, "", err
    write = argparse.Namespace(item=item["id"], field=field["id"], option=option["id"], text=None,
                               value_number=None, date=None, iteration=None)
    argv, body = set_call(write, project_id)
    code, out, err = runner(argv, token) if body is None else runner(argv, token, stdin=body)
    if code != 0:
        return code, out, err
    return 0, f"{args.url}: {old or NO_STATUS} -> {option['name']}\n", ""


def act(args: argparse.Namespace, token: str, runner) -> tuple[int, str, str]:
    code, err = check_owner(args.owner, token, runner)
    if code != 0:
        return code, "", err
    try:
        return act_on_board(args, token, runner)
    except CallFailed as exc:
        return exc.answer


def act_on_board(args: argparse.Namespace, token: str, runner) -> tuple[int, str, str]:
    reads = {"fields": FIELDS_QUERY, "views": VIEWS_QUERY, "facts": FACTS_QUERY}
    if args.action == "items":
        return items(args, token, runner)
    if args.action in reads:
        return runner(graphql(reads[args.action], "-F", f"number={args.number}"), token)
    if args.action == "status":
        return status(args, token, runner)
    # these name a field or a view by its id: the id is checked against the board
    if args.action == "field-delete":
        return field_delete(args, token, runner)
    if args.action == "view-set":
        return view_set(args, token, runner)
    if args.action == "view-delete":
        return view_delete(args, token, runner)
    # the rest take the board's node id, not its number
    code, project_id, err = board_id(args.number, token, runner)
    if code != 0:
        return code, "", err
    if args.action == "add":
        return add(args, project_id, token, runner)
    if args.action == "set":
        argv, body = set_call(args, project_id)
        if body is None:
            return runner(argv, token)
        return runner(argv, token, stdin=body)
    if args.action == "clear":
        return runner(graphql(CLEAR_MUTATION, "-f", f"project={project_id}",
                              "-f", f"item={args.item}", "-f", f"field={args.field}"), token)
    if args.action == "remove":
        return runner(graphql(REMOVE_MUTATION, "-f", f"project={project_id}",
                              "-f", f"item={args.item}"), token)
    if args.action == "field-add":
        return field_add(args, project_id, token, runner)
    if args.action == "view-add":
        return view_add(args, project_id, token, runner)
    raise ValueError(args.action)


def utf8_streams() -> None:
    """A piped stream on Windows encodes as cp1252, and board text may hold any character (#307)."""
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            reconfigure(encoding="utf-8", errors="replace")


def main(argv: list[str], runner=run, read=read_token) -> int:
    utf8_streams()
    args = parse_args(argv)
    token = None
    try:
        token = read(ENTRY)
        code, out, err = act(args, token, runner)
    except StoreError as exc:
        print(f"board.py: {scrub(str(exc))}", file=sys.stderr)
        print(f"board.py: the boards token is read from the credential store entry {ENTRY}; "
              "the owner makes it by hand (#285).", file=sys.stderr)
        return 2
    except (OwnerError, ContentError, Refusal) as exc:
        print(f"board.py: {scrub(str(exc), token)}", file=sys.stderr)
        return 2
    except Exception as exc:  # any other error is shown scrubbed, never raw
        print(f"board.py: {type(exc).__name__}: {scrub(str(exc), token)}", file=sys.stderr)
        return 1
    if out:
        sys.stdout.write(scrub(out, token))
    if err:
        sys.stderr.write(scrub(err, token))
    return code


# ---- the token-check rows (tools/token_check.py --boards) -------------------


def scopes_from_headers(text: str) -> list[str] | None:
    """The X-OAuth-Scopes header of a `gh api -i` answer; None when it is absent."""
    for line in text.splitlines():
        if not line.strip():
            break  # the end of the headers
        name, _, value = line.partition(":")
        if name.strip().lower() == "x-oauth-scopes":
            return [s.strip() for s in value.split(",") if s.strip()]
    return None


def boards_rows(owner: str, number: str, repo: str, runner=run,
                read=read_token) -> list[tuple[str, str, str, str]]:
    """D1: the token reaches the board, and each read action's own query answers
    (#328). D2: it holds the project scope and no other, and a read only a repository
    scope may make is refused. Rows carry PASS, FAIL or not run, a count, scope names
    and a scrubbed first error line, never a title, a value or a header."""
    if not OWNER_RE.fullmatch(owner) or not NUMBER_RE.fullmatch(number) or not REPO_RE.fullmatch(repo):
        raise ValueError("expected a login, a board number and <owner>/<repo>")
    try:
        token = read(ENTRY)
    except StoreError as exc:
        return [("D0 store", f"credential store entry {ENTRY}", "FAIL", scrub(str(exc)))]

    def call(argv):
        try:
            return runner(argv, token)
        except Exception as exc:
            return 1, "", f"{type(exc).__name__}: {exc}"

    def error(code, out, err):
        return scrub(first_line(err) or first_line(out) or f"exit {code}", token)

    rows = []
    # each read row: its name, the command as shown, the action's own call, the count's path
    reads = [
        ("D1 items", f"gh api graphql ITEMS_QUERY number={number} first={PAGE}",
         items_call(number, PAGE), ".data.viewer.projectV2.items.totalCount"),
        ("D1 fields", f"gh api graphql FIELDS_QUERY number={number}",
         fields_call(number), ".data.viewer.projectV2.fields.totalCount"),
        ("D1 views", f"gh api graphql VIEWS_QUERY number={number}",
         views_call(number), ".data.viewer.projectV2.views.totalCount"),
    ]
    try:
        code, err = check_owner(owner, token, lambda argv, _token: call(argv))
    except OwnerError as exc:
        code, err = 2, str(exc)
    if code != 0:
        rows.append(("D1 board", " ".join(LOGIN_CALL), "FAIL", error(code, "", err)))
        rows += [(rid, shown, "not run", "the login check failed") for rid, shown, _, _ in reads]
    else:
        code, out, err = call(board_call(number, ".data.viewer.projectV2.number"))
        ok = code == 0 and out.strip() == str(int(number))
        rows.append(("D1 board", f"gh api graphql BOARD_QUERY number={number}",
                     "PASS" if ok else "FAIL",
                     "" if ok else error(code, "", err) if code != 0
                     else "the board's number did not come back"))
        for rid, shown, argv, path in reads:
            # the count alone leaves the child: no title or value reaches a row
            code, out, err = call(argv + ["--jq", path])
            count = out.strip()
            if code != 0:
                rows.append((rid, shown, "FAIL", error(code, "", err)))
            elif not count.isdigit():
                rows.append((rid, shown, "FAIL", "no count in the answer"))
            else:
                rows.append((rid, shown, "PASS", f"count: {count}"))

    argv = ["gh", "api", "-i", "rate_limit"]
    code, out, err = call(argv)
    if code != 0:
        rows.append(("D2 scopes", " ".join(argv), "FAIL", error(code, out, err)))
    else:
        scopes = scopes_from_headers(out)
        if scopes is None:
            rows.append(("D2 scopes", " ".join(argv), "FAIL", "no scope list in the answer"))
        else:
            ok = "project" in scopes and all(s in ALLOWED_SCOPES for s in scopes)
            rows.append(("D2 scopes", " ".join(argv), "PASS" if ok else "FAIL",
                         "scopes: " + (", ".join(scopes) or "none")))

    argv = ["gh", "api", f"repos/{repo}/actions/secrets", "--jq", ".total_count"]
    code, out, err = call(argv)
    if code == 0:
        # let through: the answer is dropped unprinted
        rows.append(("D2 refused", " ".join(argv), "FAIL", "the token was let through"))
    else:
        text = f"{err}\n{out}"
        refused = re.search(r"HTTP (403|404)", text)
        rows.append(("D2 refused", " ".join(argv), "PASS" if refused else "FAIL",
                     f"refused (HTTP {refused.group(1)})" if refused else error(code, out, err)))
    return rows


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
