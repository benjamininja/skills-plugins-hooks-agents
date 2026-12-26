#!/usr/bin/env python3
"""Lint Claude Code permission rules in settings files (#192: checks 1 to 5 and 7,
and the question `--commands`).

Usage:
    settings_lint.py FILE [FILE ...]
    settings_lint.py [FILE ...] --profiles PROFILES --base BUILDERS_FILE
                     [--base-for NAME=FILE ...]
    settings_lint.py FILE [FILE ...] --commands COMMANDS

It reads `permissions.allow`, `permissions.deny` and `permissions.ask` of each
settings file, and `allow` and `deny` of each profile of a profiles file. A key
that starts with `//` is a note and is skipped. It never writes a file, and it
prints rules only from the files it was given.

One line per finding, six tab-separated fields:
    FAULT|NOTE  file  list  check N  rule  covering-rule-or-dash
The covering field is `<list>: <rule>`. Exit 0 with no FAULT, 1 with one, 2 for
a file it can't read or a wrong command line. Findings of the files it could
read still print.

`--commands COMMANDS` asks what the rules of the given files do with each Bash
command of COMMANDS, one a line (an empty line, or one that starts with `#`, is
skipped). The lists of the files are added together, as the host does, and the
checks do not run. A command is split into parts at `&&`, `||`, `;`, `|`, `|&`
and `&` outside quotes, and each part is judged; the answer of the command is
that of its worst part. The answers, worst first:
    REFUSED    a deny or an ask rule matches the part, or the whole line (a glob
               in the rule's tool name counts: `*`, `Ba*`)
    UNSURE     a redirection, a substitution, a quote that never closes, a
               variable set in front, a wrapper word first (WRAPPERS, and `find`
               with an action), or a match of a rule that holds an escaped
               star, whose reading by the host is not documented
    NO RULE    no allow rule matches, and the part is not read-only
    RULE       an allow rule matches
    READ-ONLY  needs no rule: ls cat echo pwd head tail grep find wc which diff
               stat du cd (git's own read-only forms are not in the list: they
               need a rule here)
One line a command, four tab-separated fields: answer, command, the worst
part, `<list>: <rule>` or `-`. Exit 0 when every command is RULE or READ-ONLY,
1 when one is not, 2 for a file it can't read (no command is judged then, since
a missing file could hold the deny). REFUSED is certain; RULE and READ-ONLY are
not a promise, because the host has forms it does not document. PowerShell
commands are not judged.

The checks (the rules of the host are in the permissions page of the Claude
Code documentation: deny, then ask, then allow, the first match decides):

1. duplicate: the same rule twice in one list (`Bash(ls:*)` and `Bash(ls *)`
   are one rule; `Tool(*)` is `Tool` for Bash and PowerShell; PowerShell is
   compared without regard to case). FAULT.
2. shadowed: an allow that a wider allow, or a deny or an ask of the same file,
   fully covers: FAULT. A deny that a wider deny covers: NOTE, because it is
   safe and dispatch.ps1 wants each shared deny word for word.
3. dead: Write, NotebookEdit, MultiEdit, Glob or Grep with a path other than
   `*`, which the host accepts and never matches: FAULT, or NOTE when its
   working twin (`Edit(path)`, `Read(path)` for Glob and Grep) is in the same
   list. An allow with a glob in the tool's name, unless it follows a literal
   `mcp__<server>__`: FAULT.
4. star first: a Bash or PowerShell allow whose text starts with `*`: NOTE. Never
   exit 1.
5. left over: a rule of a settings file (not of a profile) that names a ticket
   (`#` and digits), a worktree of a ticket (`t`, digits, `-`) or a path under
   `builder-state/`: NOTE. Never exit 1.
7. repeated: a profile's allow or deny that its base file already holds:
   FAULT. The base file is `--base-for NAME=FILE` when the profile names
   baseSettings, else `--base`.

A shadow is reported only when it is certain, so the script can miss some.
For Bash and PowerShell, each `*` of the narrow rule becomes a character no
rule uses, and that text must match the wide rule. A wide rule's one final
` *` also matches the bare command, so the narrow rule's bare form must match
too. For a path, only an equal path, a bare tool name or a `/**` prefix counts
(never with `..`, never when the narrow path holds a `*`, never with nothing
left after the prefix). A rule with `\\*` in it is never judged.
An allow is judged against another allow by plain text only, so a Bash or
PowerShell allow that holds a shell operator (`&&`, `||`, `;`, `|`, `&`, a
newline), a redirection, a substitution, or that starts with `find` or an exec
wrapper (`watch`, `setsid`, `ionice`, `flock` and a few more), is not reported
against another allow: the host matches those by part, and never by a wildcard.
An allow that holds a shell operator, a redirection or a substitution is judged
against nothing: a deny or an ask is matched against the whole text, and the host
matches it by part. One that only starts with `find` or a wrapper is still covered
by a deny or an ask. A file given only as `--base` or `--base-for` gets check 7
and no check 1 to 5; give it as a file argument too to lint it.
"""

import argparse
import json
import re
import sys

LISTS = ("allow", "deny", "ask")
SHELLS = ("Bash", "PowerShell")
DEAD_FORMS = {"Write": "Edit", "NotebookEdit": "Edit", "MultiEdit": "Edit",
              "Glob": "Read", "Grep": "Read"}
PLACEHOLDER = "\x00"
SHELL_MARKS = ("&&", "||", ";", "|", "&", "\n", "\r", ">", "<", "$(", "`")
# Commands a wildcard allow never approves as a wrapper or an action. The host's own list
# (watch, setsid, ionice, flock, find) is not read, so a few of the same kind are added.
WRAPPERS = frozenset(("find", "watch", "setsid", "ionice", "flock", "nice", "nohup", "timeout",
                      "xargs", "env", "time", "stdbuf", "sudo", "doas"))
MCP_PREFIX = re.compile(r"mcp__[^*]+?__")
# Check 5: text that ties a rule to one job. A `t` counts only after a character that is no letter or digit.
ONE_JOB = re.compile(r"#\d+|(?<![A-Za-z0-9])t\d+-|builder-state[/\\]")
# --commands: words that need no rule inside the working folders, and the `find` actions that do
READ_ONLY = frozenset(("ls", "cat", "echo", "pwd", "head", "tail", "grep", "find", "wc", "which",
                       "diff", "stat", "du", "cd"))
FIND_ACTIONS = frozenset(("-exec", "-execdir", "-ok", "-okdir", "-delete", "-fprint", "-fprint0",
                          "-fprintf", "-fls"))
ANSWERS = ("REFUSED", "UNSURE", "NO RULE", "RULE", "READ-ONLY")  # worst first
VARIABLE_FIRST = re.compile(r"[A-Za-z_][A-Za-z0-9_]*=")
LIMIT = ("REFUSED is certain; RULE and READ-ONLY are not a promise, "
         "because the host has forms it does not document.")


def clean(text):
    """Escape control and line characters, so a rule can't forge an output line."""
    out = []
    for ch in str(text):
        if ch == "\\":
            out.append("\\\\")
        elif ch.isprintable():
            out.append(ch)
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\t":
            out.append("\\t")
        elif ch == "\r":
            out.append("\\r")
        elif ord(ch) <= 0xFF:
            out.append("\\x%02x" % ord(ch))
        else:
            out.append("\\u%04x" % ord(ch))
    return "".join(out)


class Rule:
    """`Tool` or `Tool(spec)`. spec is None for the bare tool."""

    def __init__(self, raw):
        self.raw = raw
        m = re.fullmatch(r"([^()]*)(?:\((.*)\))?", raw, re.S)
        if not m:
            self.tool, self.spec = None, None
            self.key = ("raw", raw)
            self.unjudged = True
            return
        self.tool, spec = m.group(1), m.group(2)
        if self.tool in SHELLS and spec is not None:
            if spec == "*":
                spec = None
            elif spec.endswith(":*"):
                spec = spec[:-2] + " *"
            if spec is not None and self.tool == "PowerShell":
                spec = spec.lower()
        self.spec = spec
        self.key = (self.tool, spec)
        # `\*`, and the NUL that stands for a star in the cover test, are never judged
        self.unjudged = spec is not None and ("\\*" in spec or PLACEHOLDER in spec)


def glob_match(pattern, text):
    """Whole-text match where `*` is any run of characters. No regex, so a
    rule with many stars can't make it run long (at worst len(p) * len(t))."""
    p = t = 0
    star = mark = -1
    while t < len(text):
        if p < len(pattern) and pattern[p] == "*":
            star, mark = p, t
            p += 1
        elif p < len(pattern) and pattern[p] == text[t]:
            p += 1
            t += 1
        elif star >= 0:
            mark += 1
            t = mark
            p = star + 1
        else:
            return False
    while p < len(pattern) and pattern[p] == "*":
        p += 1
    return p == len(pattern)


def shell_match(spec, text):
    """The host's match of a Bash or PowerShell rule: one final ` *` also matches the bare command."""
    if spec.count("*") == 1 and spec.endswith(" *") and text == spec[:-2]:
        return True
    return glob_match(spec, text)


def covers(wide, narrow):
    """True only when every command the narrow rule matches, the wide rule matches."""
    if wide.unjudged or narrow.unjudged or wide.tool is None or wide.tool != narrow.tool:
        return False
    if wide.spec is None:
        return True
    if narrow.spec is None:
        return False
    if wide.tool in SHELLS:
        texts = [narrow.spec.replace("*", PLACEHOLDER)]
        if narrow.spec.count("*") == 1 and narrow.spec.endswith(" *"):
            texts.append(narrow.spec[:-2])
        return all(shell_match(wide.spec, t) for t in texts)
    if wide.spec == narrow.spec:
        return True
    if wide.spec.endswith("/**"):
        prefix = wide.spec[:-2]
        return ("*" not in prefix and "*" not in narrow.spec
                and narrow.spec.startswith(prefix)
                and narrow.spec[len(prefix):]  # `src/` is not judged against `src/**`
                and not narrow.spec[len(prefix):].startswith("/")  # `/**` is not `//x`
                and ".." not in re.split(r"[\\/]", narrow.spec))
    return False


class Finding:
    def __init__(self, sev, file, lst, check, rule, cover="-"):
        self.sev, self.file, self.lst, self.check, self.rule, self.cover = sev, file, lst, check, rule, cover

    def line(self):
        return "\t".join(clean(x) for x in (
            self.sev, self.file, self.lst, "check %d" % self.check, self.rule, self.cover))


def lint_lists(file, lists, prefix, out):
    """Checks 1, 2 and 3 on one set of lists ({'allow': [...], ...})."""
    kept = {}
    for name in LISTS:
        seen, rules = {}, []
        for raw in lists.get(name, []):
            rule = Rule(raw)
            if rule.key in seen:
                out.append(Finding("FAULT", file, prefix + name, 1, raw, "%s: %s" % (name, seen[rule.key])))
            else:
                seen[rule.key] = raw
                rules.append(rule)
        kept[name] = rules

    for name in LISTS:
        rules = kept[name]
        for j, rule in enumerate(rules):
            if name in ("allow", "deny"):
                shadow = find_shadow(name, rules, j, kept)
                if shadow:
                    sev = "FAULT" if name == "allow" else "NOTE"
                    out.append(Finding(sev, file, prefix + name, 2, rule.raw, "%s: %s" % shadow))
            dead = dead_form(name, rules, rule)
            if dead:
                out.append(Finding(dead[0], file, prefix + name, 3, rule.raw, dead[1]))
            if (name == "allow" and rule.tool in SHELLS and rule.spec is not None
                    and rule.spec.startswith("*")):
                out.append(Finding("NOTE", file, prefix + name, 4, rule.raw))
            if not prefix and ONE_JOB.search(rule.raw):
                out.append(Finding("NOTE", file, name, 5, rule.raw))


def risky(rule):
    """A Bash or PowerShell rule the host does not match as plain text.

    The host splits a compound command at its operators and an allow must match
    each part; it judges a redirection apart; and a wildcard allow never approves
    an exec wrapper or a `find` that runs or deletes. So a wide allow does not
    cover such a rule by its text, and the script reports no shadow.
    """
    if has_operator(rule):
        return True
    if rule.tool not in SHELLS or rule.spec is None:
        return False
    word = re.match(r"[\w.-]+", rule.spec)
    return bool(word) and word.group(0).lower() in WRAPPERS


def has_operator(rule):
    """A Bash or PowerShell rule that holds a shell operator, a redirection or a substitution."""
    return (rule.tool in SHELLS and rule.spec is not None
            and any(mark in rule.spec for mark in SHELL_MARKS))


def find_shadow(name, rules, j, kept):
    rule = rules[j]
    if name == "allow" and has_operator(rule):
        return None  # F7 of PR #475: the host matches such an allow by part, so no text match is a shadow
    for i, other in enumerate(rules):
        if i == j or not covers(other, rule):
            continue
        if name == "allow" and (risky(rule) or risky(other)):
            continue  # an allow is judged against an allow by plain text only
        if i > j and covers(rule, other):
            continue  # they cover each other: the later one is reported
        return name, other.raw
    if name == "allow":
        for other_name in ("deny", "ask"):
            for other in kept[other_name]:
                if covers(other, rule):
                    return other_name, other.raw
    return None


def dead_form(name, rules, rule):
    twin_tool = DEAD_FORMS.get(rule.tool)
    if twin_tool and rule.spec is not None and rule.spec != "*":
        for other in rules:
            if other.tool == twin_tool and other.spec == rule.spec:
                return "NOTE", "%s: %s" % (name, other.raw)
        return "FAULT", "-"
    if (name == "allow" and rule.tool and "*" in rule.tool
            and not MCP_PREFIX.match(rule.tool)):
        return "FAULT", "-"
    return None


class Failure(Exception):
    pass


def check_rules(file, data, where, names=LISTS):
    if not isinstance(data, dict):
        raise Failure("%s: %s is not an object" % (clean(file), where))
    lists = {}
    for name in names:
        value = data.get(name, [])
        if not isinstance(value, list) or not all(isinstance(x, str) for x in value):
            raise Failure("%s: %s %s is not a list of strings" % (clean(file), where, name))
        lists[name] = value
    return lists


def load(path):
    try:
        with open(path, "rb") as fh:
            text = fh.read().decode("utf-8-sig")
        return json.loads(text)
    except OSError as exc:
        raise Failure("%s: cannot read the file (%s)" % (clean(path), exc.strerror or "error"))
    except UnicodeDecodeError:
        raise Failure("%s: the file is not UTF-8 text" % clean(path))
    except ValueError as exc:
        raise Failure("%s: not valid JSON (%s)" % (clean(path), clean(exc)))
    except RecursionError:
        raise Failure("%s: the JSON is nested too deeply" % clean(path))


def load_settings(path):
    data = load(path)
    if not isinstance(data, dict):
        raise Failure("%s: the top level is not an object" % clean(path))
    perms = data.get("permissions", {})
    return check_rules(path, perms, "permissions")


def load_profiles(path):
    data = load(path)
    profiles = data.get("profiles") if isinstance(data, dict) else None
    if not isinstance(profiles, dict):
        raise Failure("%s: no profiles object" % clean(path))
    result = {}
    for name, profile in profiles.items():
        if name.startswith("//"):
            continue
        # dispatch.ps1 reads only a profile's allow and deny, and an empty baseSettings as none
        lists = check_rules(path, profile, "profile %s" % clean(name), ("allow", "deny"))
        result[name] = (lists, profile.get("baseSettings") or None)
    return result


def split_command(line):
    """Split a command line into parts at `&&`, `||`, `;`, `|`, `|&`, `&` and a newline outside quotes.

    Returns [(part, redirects, substitutes)]. An operator inside quotes, after a backslash, inside
    `$( )` or backticks, or the `&` of `2>&1` and `&>`, does not split. A `>` or `<` outside quotes
    is a redirection; `$(` or a backtick outside single quotes is a substitution.
    """
    parts, cur = [], []
    redirects = substitutes = False
    quote, depth, tick = None, 0, False
    i, n = 0, len(line)

    def flush():
        nonlocal cur, redirects, substitutes
        text = "".join(cur).strip()
        if text:
            parts.append((text, redirects, substitutes))
        cur, redirects, substitutes = [], False, False

    while i < n:
        ch = line[i]
        if quote == "'":
            cur.append(ch)
            if ch == "'":
                quote = None
            i += 1
        elif ch == "\\" and i + 1 < n:
            cur.append(line[i:i + 2])
            i += 2
        elif quote == "$'":  # ANSI-C quoting: a backslash escapes the quote (handled above)
            cur.append(ch)
            if ch == "'":
                quote = None
            i += 1
        elif quote == '"':
            cur.append(ch)
            if ch == '"':
                quote = None
            elif ch == "`" or line.startswith(("$(", "${"), i):
                substitutes = True  # a `"` inside "${...}" ends the string here and not in Bash
            i += 1
        elif line.startswith("$'", i):
            quote = "$'"
            cur.append("$'")
            i += 2
        elif ch == "'" or ch == '"':
            quote = ch
            cur.append(ch)
            i += 1
        elif line.startswith("$$", i):  # the process id: its second `$` does not open `$'`
            cur.append("$$")
            i += 2
        elif line.startswith("$(", i):
            substitutes = True
            depth += 1
            cur.append("$(")
            i += 2
        elif ch == "`":
            substitutes = True
            tick = not tick
            cur.append(ch)
            i += 1
        elif depth or tick:
            if ch == ")" and depth:
                depth -= 1
            cur.append(ch)
            i += 1
        elif ch in "<>":
            redirects = True
            cur.append(ch)
            i += 1
        elif ch == "&" and ((i and line[i - 1] in "<>") or line.startswith("&>", i)):
            redirects = True
            cur.append(ch)
            i += 1
        elif line.startswith(("&&", "||", "|&"), i):
            flush()
            i += 2
        elif ch in ";|&\n":
            flush()
            i += 1
        else:
            cur.append(ch)
            i += 1
    if quote:  # a quote never closed swallows the rest of the line: the parse is not to be trusted
        substitutes = True
    flush()
    return parts


def rule_matches(rule, text):
    """True when an allow rule for Bash matches the text. A rule the script can't judge (`\\*`) matches nothing."""
    if rule.tool != "Bash" or rule.unjudged:
        return False
    return rule.spec is None or shell_match(rule.spec, text)


def deny_hit(rules, text):
    """(answer, covering) when a deny or an ask rule reaches the text, else None.

    A deny or an ask may carry a glob in the tool's name (`*`, `Ba*`): the host skips only an allow of
    that form. A rule with `\\*` reads it as a literal star, and its host reading is not documented, so
    its match is UNSURE and never REFUSED. A REFUSED later in the lists beats an earlier UNSURE.
    """
    unsure = None
    for name in ("deny", "ask"):
        for rule in rules[name]:
            if rule.tool is None or not glob_match(rule.tool, "Bash"):
                continue
            spec = rule.spec
            if spec is not None:
                if PLACEHOLDER in spec:
                    continue
                if spec == "*":
                    spec = None
                elif spec.endswith(":*"):
                    spec = spec[:-2] + " *"
            if spec is None:
                return "REFUSED", "%s: %s" % (name, rule.raw)
            if "\\*" in spec:
                if unsure is None and shell_match(spec.replace("\\*", PLACEHOLDER),
                                                  text.replace("*", PLACEHOLDER)):
                    unsure = ("UNSURE", "%s: %s" % (name, rule.raw))
            elif shell_match(spec, text):
                return "REFUSED", "%s: %s" % (name, rule.raw)
    return unsure


def judge_part(part, redirects, substitutes, rules):
    """(answer, covering) of one part; `rules` is {'allow': [Rule], 'deny': [...], 'ask': [...]}."""
    hit = deny_hit(rules, part)
    if hit:
        return hit
    words = part.split()
    first = words[0] if words else ""
    if (redirects or substitutes or VARIABLE_FIRST.match(first)
            or (first in WRAPPERS and first != "find")
            or (first == "find" and FIND_ACTIONS.intersection(words))):
        return "UNSURE", "-"
    for rule in rules["allow"]:
        # an allow that holds an operator never matches one part: the host matches such a rule by part
        if rule_matches(rule, part) and not has_operator(rule):
            return "RULE", "allow: %s" % rule.raw
    if first in READ_ONLY:
        return "READ-ONLY", "-"
    return "NO RULE", "-"


def judge_command(line, rules):
    """(answer, part, covering) of a command: that of its worst part, the first one on a tie."""
    parts = split_command(line)
    judged = [(judge_part(text, redirects, substitutes, rules), text) for text, redirects, substitutes in parts]
    hit = deny_hit(rules, line)  # the whole line, after the parts: a part's own answer wins a tie
    if hit:
        judged.append((hit, line))
    if not judged:
        return "NO RULE", line, "-"
    (answer, covering), text = min(judged, key=lambda j: ANSWERS.index(j[0][0]))
    return answer, text, covering


def read_commands(path):
    try:
        with open(path, "rb") as fh:
            text = fh.read().decode("utf-8-sig")
    except OSError as exc:
        raise Failure("%s: cannot read the file (%s)" % (clean(path), exc.strerror or "error"))
    except UnicodeDecodeError:
        raise Failure("%s: the file is not UTF-8 text" % clean(path))
    lines = [ln.strip() for ln in text.split("\n")]
    return [ln for ln in lines if ln and not ln.startswith("#")]


def ask_commands(args):
    """The `--commands` run. Returns the exit code."""
    errors, rules = [], {name: [] for name in LISTS}
    for path in args.files:
        try:
            lists = load_settings(path)
        except Failure as exc:
            errors.append(str(exc))
            continue
        for name in LISTS:
            rules[name].extend(Rule(raw) for raw in lists[name])
    try:
        commands = read_commands(args.commands)
    except Failure as exc:
        errors.append(str(exc))
        commands = []
    if errors:  # a file that could not be read may hold the deny, so no command is judged
        for error in errors:
            print("settings_lint: " + error, file=sys.stderr)
        return 2
    code = 0
    for line in commands:
        answer, part, covering = judge_command(line, rules)
        print("\t".join(clean(x) for x in (answer, line, part, covering)))
        if answer not in ("RULE", "READ-ONLY"):
            code = 1
    print("settings_lint: " + LIMIT, file=sys.stderr)
    return code


def parse_args(argv):
    parser = argparse.ArgumentParser(prog="settings_lint.py", description="Lint Claude Code permission rules.")
    parser.add_argument("files", nargs="*", help="settings files")
    parser.add_argument("--commands", help="a file of Bash commands, one a line: say what the rules do with each")
    parser.add_argument("--profiles", help="a builder profiles file")
    parser.add_argument("--base", help="the builders' settings file, the base of a profile with no baseSettings")
    parser.add_argument("--base-for", action="append", default=[], metavar="NAME=FILE",
                        help="the base file of a profile that names baseSettings")
    args = parser.parse_args(argv)
    if args.commands is not None:
        if not args.files:
            parser.error("--commands needs a settings file")
        if args.profiles or args.base or args.base_for:
            parser.error("--commands does not take --profiles, --base or --base-for")
    if not args.files and not args.profiles:
        parser.error("give a settings file, or --profiles with --base")
    if args.profiles and not args.base:
        parser.error("--profiles needs --base")
    if args.base and not args.profiles:
        parser.error("--base needs --profiles")
    if args.base_for and not args.profiles:
        parser.error("--base-for needs --profiles")
    base_for = {}
    for item in args.base_for:
        name, sep, path = item.partition("=")
        if not sep or not name or not path:
            parser.error("--base-for wants NAME=FILE")
        base_for[name] = path
    return args, base_for


def main(argv=None):
    args, base_for = parse_args(sys.argv[1:] if argv is None else argv)
    for stream in (sys.stdout, sys.stderr):  # a rule the console codec can't hold is escaped, not a crash
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")
    if args.commands is not None:
        return ask_commands(args)
    findings, errors = [], []

    for path in args.files:
        try:
            lint_lists(path, load_settings(path), "", findings)
        except Failure as exc:
            errors.append(str(exc))

    if args.profiles:
        try:
            profiles = load_profiles(args.profiles)
        except Failure as exc:
            errors.append(str(exc))
            profiles = {}
        bases = {}
        for key, path in [(None, args.base)] + sorted(base_for.items()):
            try:
                bases[key] = load_settings(path)
            except Failure as exc:
                errors.append(str(exc))
        for name in sorted(base_for):
            if profiles and name not in profiles:
                errors.append("--base-for %s=...: %s is not a profile of %s"
                              % (clean(name), clean(name), clean(args.profiles)))
        for name, (lists, base_name) in profiles.items():
            file = args.profiles
            lint_lists(file, lists, name + ".", findings)
            if base_name is not None and name not in base_for:
                errors.append("%s: profile %s names baseSettings: give --base-for %s=FILE"
                              % (clean(file), clean(name), clean(name)))
                continue
            if base_name is None and name in base_for:
                errors.append("%s: --base-for %s=...: %s does not name baseSettings"
                              % (clean(file), clean(name), clean(name)))
                continue
            base = bases.get(name if base_name is not None else None)
            if base is None:
                continue
            for lst in ("allow", "deny"):
                held = {}
                for raw in base[lst]:
                    held.setdefault(Rule(raw).key, raw)
                for raw in lists[lst]:
                    key = Rule(raw).key
                    if key in held:
                        findings.append(Finding("FAULT", file, "%s.%s" % (name, lst), 7, raw,
                                                "%s: %s" % (lst, held[key])))

    for finding in findings:
        print(finding.line())
    for error in errors:
        print("settings_lint: " + error, file=sys.stderr)
    if errors:
        return 2
    return 1 if any(f.sev == "FAULT" for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
