# CLAUDE.md

Project: central repository for Claude Code skills, plugins, and hooks —
`benjamininja/skills-plugins-hooks-agents`. Every skill lives at a flat, loadable
path (`skills/<name>/SKILL.md`); some are authored here, most are vendored
from upstream projects and credited in `README.md`. This is the source of
truth other repos symlink/junction from — see `README.md`'s Installation
section.

> **Always read overarching developer preferences from
> `C:\Users\benha\.claude\memory\preferences.md` before generating code.**

## Memory layout

- **`.claude/memory/` (this repo, project-specific)**:
  - [MEMORY.md](.claude/memory/MEMORY.md) — index of project state
  - [program-status.md](.claude/memory/program-status.md) — the 3-goal
    restructure/saturation program: what's shipped, what's next
  - [PROJECT-RULES.md](.claude/memory/PROJECT-RULES.md) — this
    repository's rules for role sessions and builders: what Green means,
    its "Never" lines, closeout pulls. Every role session reads its own
    parts of it; the file's head names them.
  - [PLANNER.md](.claude/memory/PLANNER.md) — the planner's state file:
    where the work stands. [PLAN.md](PLAN.md) only points to it.
- **`C:\Users\benha\.claude\memory\` (global, cross-project)**:
  - `preferences.md` — working style, cross-project git/workflow rules
  - `MEMORY.md` — index across all of Ben's projects

[GLOSSARY.md](GLOSSARY.md) holds the distribution vocabulary (artifact,
central/downstream repo, junction-linked artifact); the README's
Conventions, Repository Structure, and Sources & Credits sections remain
the glossary for the skills catalog itself.

## Project-wide rules

- **Provenance tracking**: `vendor-skills.json` is the source of truth for
  every vendored skill's upstream repo/branch/commit/source path —
  `skills[]` for faithful vendors, `forks[]` for skills that deliberately
  diverged (see [ADR-0001](docs/adr/0001-vendor-cache-fork-pattern.md)),
  `plugin_manifests_only[]` for cataloged-but-not-vendored bundles (see
  [ADR-0002](docs/adr/0002-plugin-manifests-only.md)). `manifest.json`
  tracks *membership* (what's in this repo) separately from provenance.
- **One skill per folder** under `skills/`, named for the skill, with a
  `SKILL.md` at its root carrying `name` + `description` frontmatter (with a
  trigger hint in the description).
- **Installation is per-skill links, not a single library symlink** —
  Claude Code discovers skills one level deep only. See
  [ADR-0003](docs/adr/0003-junction-vs-symlink-fallback.md) for the
  symlink/junction distinction and why junctions are the practical default
  on this machine.
- **CI runs on every PR** (`.github/workflows/test.yml`, since 2026-10-12):
  pytest over the whole `tests/` folder on Ubuntu, the same suite on
  Windows in six shards behind one check, `pytest (windows)` (skipped
  only for a PR of `.md` files outside `tests/`), plus a check that
  `CATALOG.md` is current. All three are required; the table of checks
  is in `PROJECT-RULES.md`. `vendor-check.yml`
  looks at upstream weekly and opens an issue; it never applies an update.
  See [ADR-0004](docs/adr/0004-ci-over-local-pr-hook.md): CI is the correct
  enforcement layer for "tests must pass before merge," a local hook is a
  legitimate complement to it but not a substitute. This repo also runs one
  local `pre-commit` hook, `check-in-hygiene` (from `project-memory-template`,
  scoped to `.claude/memory/`/`CLAUDE.md`/`docs/adr/` hygiene) — a
  different concern ADR-0004 doesn't cover.
- **The environment** is `.venv` in the main checkout, which the owner makes,
  with `pytest`, `pyyaml` and `pre-commit`. The commands, `pre_commit install`
  included, are in
  [docs/setup/machine-layout.md](docs/setup/machine-layout.md), step 6.

## Agents — when to run

The agents in `.claude/agents/` are linked into `~/.claude/agents`, so they
are available from any repo. There are nine. Six are session roles, or
subagents a role starts by name, and nobody runs them by hand:

- **`tools-central-builder-manager`** — the main-agent role of this
  repository's builder manager. For a session rooted here and nowhere
  else.
- **`stage-builder`** — the main-agent role of a builder session the
  manager dispatches.
- **`pr-code-reviewer`** — the read-only reviewer the manager starts at
  re-proof.
- **`supabase-consultant`** — the owner's Supabase consultant. A session
  the owner starts, never a subagent. It looks and changes nothing.
- **`personal-assistant`** — the owner's assistant across all projects. A
  session the owner starts, never a subagent. It reads every project and
  writes its own state and, on the owner's button, a board.
- **`supabase-router`** — the on-call subagent a planner or a manager
  starts to learn where a Supabase need goes
  ([ADR-0019](docs/adr/0019-on-call-subagents-for-niche-roles.md)).

Three are run by hand, and only help if they are run:

- **`vendor-sync-reapply`** — right after `python tools/update_vendor_skills.py
  --apply <name> --at <sha>` prints a "Reapply ritual" notice. Never commit a re-vendor
  with the ritual outstanding: the overwritten `known_local_edits` are lost
  otherwise.
- **`skill-safety-auditor`** — before committing any change to
  `disable-model-invocation`, any new vendored skill, or
  `vendor-skills.json`'s safety-relevant fields. It has no shell: pass the
  change as file paths (a diff file, or the old and new skill folders).
  Show its table to the user.
- **`root-memory-propagation-auditor`** — after root memory
  (`~/.claude/memory/*.md`, `~/.claude/CLAUDE.md`) changes; give it the
  commit or merge range if the change is already committed.

## Git

Feature branch → `main` via PR. Never commit or push directly to `main`,
even solo, even for "just documentation" (violated once, 2026-07-11 — see
root `preferences.md`'s Git & Version Control section for the incident and
why it matters). Commit only when asked.

Before opening a PR, run `/security-review` on the diff. It only reviews
the repo the current session is rooted in — for cross-repo work, run it
from a session actually rooted in the target repo, not from here. Before
trusting a "no findings" result, confirm the reported diff actually
reflects the intended changes (a clean result for the wrong repo looks
identical to a clean result for the right one).
