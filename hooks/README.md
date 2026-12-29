# hooks/

Reserved for standalone Claude Code hooks (event-triggered shell commands
configured via `settings.json`) that belong to this central repo.

## `git-guardrails` — adapted and active

[`git-guardrails/`](git-guardrails/) adapts
[mattpocock/skills/misc/git-guardrails-claude-code](https://github.com/mattpocock/skills/tree/main/skills/misc/git-guardrails-claude-code)
(already Claude-Code-native — no format porting needed). When this repository
read upstream in July 2026, `mattpocock/skills` had no `hooks/` directory, so
nothing else was left behind there. A `PreToolUse` hook intercepting the Bash and PowerShell tools and the desktop app's terminal tool:
`git push` is now **branch-aware** — blocked only when the target is
`main`/`master`, feature-branch pushes are allowed (upstream blanket-blocks
all push); `reset --hard`/`clean -f(d)`/`checkout .`/`restore .`
stay blanket-blocked, unchanged; a force branch delete (`branch -D`) passes
only when the branch's pull request has merged. No `jq` dependency (bash's own matching, and `sed` for a long input). See its
own README for the full adaptation rationale, the layered-defense caveat
(only intercepts Claude Code's own Bash-, PowerShell- and terminal-tool git calls, not a push
typed by hand in a terminal or another machine), and install steps.

## `skill-catalog-health` — installed and active

[`skill-catalog-health/`](skill-catalog-health/) is a `SessionStart` hook
with one job: flag any `~/.claude/skills/*` junction/symlink broken by a
renamed or moved source-repo folder — the exact failure mode that
silently stranded every skill in this catalog for several weeks before
this hook existed. See [ADR-0005](../docs/adr/0005-skill-routing-and-drift-detection.md)
and its own README for the full reasoning and install steps.

## `root-memory-propagation` — installed and active

[`root-memory-propagation/`](root-memory-propagation/) is a `PostToolUse`
hook + companion subagent. Root memory (`~/.claude/memory/*.md`,
`~/.claude/CLAUDE.md`) is auto-loaded into every session, but downstream
repos have been found hand-duplicating it anyway — a plan naming specific
files to fix can still miss copies it never enumerated (the exact
near-miss recorded in [ADR-0010](../docs/adr/0010-root-memory-propagation-audit.md)).
The hook (`nudge.sh`) deterministically detects "a root memory file just
changed" and points at the `root-memory-propagation-auditor` subagent,
which diffs root memory, greps a registry of known downstream repos for
the old text, and judges genuine stale duplicates apart from coincidental
matches. See its own README for install steps and the registry format.

## `builder-stop-check` — built, installed by hand per project

[`builder-stop-check/`](builder-stop-check/) is a `Stop` hook for builder
sessions only (#363). It refuses a builder's stop once when the branch has
a commit that is not pushed, or no PR, with a fixed first line that
transcripts can be counted by; the second stop always passes, and any read
that fails lets the stop through. It is registered in each project's
builders' settings file, never in `~/.claude/settings.json`. See its own
README for the rules and the exact entry the owner adds.

## Installing the hooks

Two things make a hook work, and each hook's own README holds the exact
steps:

1. **The link.** `tools/relink_live.ps1` links every folder under `hooks/`
   into `~/.claude/hooks/<name>`, so a pull updates the hook. It is one
   step of the cold setup, for all four at once (see the repo README's
   Installation section and
   [docs/setup/machine-layout.md](../docs/setup/machine-layout.md)). A hook
   folder is never copied into `~/.claude/hooks`: a copy is not updated by
   a pull.
2. **The settings entry.** For `git-guardrails`, `skill-catalog-health`
   and `root-memory-propagation` it is the folder's `settings-snippet.json`,
   merged into `~/.claude/settings.json`. A settings file restored from the
   owner's private configuration repository already holds all three, so
   check for the entry before adding it, and add nothing twice.
   `builder-stop-check` is registered in each project's builders' settings
   file instead (an untracked owner file), by its README.

Until the link exists, the settings entry of `git-guardrails` refuses every
shell command of a Claude Code session: link first, or work in a terminal
outside Claude Code.

## Population status

`git-guardrails`, `skill-catalog-health` and `root-memory-propagation` are
installed and active on this machine, wired
into `~/.claude/settings.json` and linked from this repo's main checkout
by `tools/relink_live.ps1` (see the repo README's Installation section and
[ADR-0011](../docs/adr/0011-unified-distribution-architecture.md),
Revision 3).

`continual-learning` was retired on 2026-10-12 — see
[ADR-0012](../docs/adr/0012-retire-continual-learning.md).
