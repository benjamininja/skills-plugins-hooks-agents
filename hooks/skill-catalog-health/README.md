# skill-catalog-health

A `SessionStart` hook with one job, **drift detection** (see
[ADR-0005](../../docs/adr/0005-skill-routing-and-drift-detection.md) for the
full reasoning): it flags any `~/.claude/skills/*` junction/symlink whose
target no longer exists (broken by a renamed or moved source repo folder —
exactly what happened to every skill in this catalog for several weeks,
undetected, before this hook existed). Reports only; does not attempt to
auto-relink, since guessing the new path risks silently linking to the wrong
repo. Silent when every link is good.

The script starts no external program per link (no command substitution):
on Windows each start is slow, and the hook's limit is 5 seconds.
`tests/test_skill_catalog_health.py` guards that.

## Install (global — one machine-wide install, works in every repo)

1. Link this folder into `~/.claude/hooks/skill-catalog-health` with
   `tools/relink_live.ps1` (see the repo README's Installation section).
   Do not copy the script there: a copy is never updated by a pull, and
   once the link exists a `cp` into it writes through the link into the
   main checkout's tracked `check.sh` (`cp` refuses only when the source
   is that same file).
2. Merge `settings-snippet.json`'s `hooks.SessionStart` array into
   `~/.claude/settings.json` — **append** to the array if a `SessionStart`
   hook already exists there, don't
   replace it. Claude Code runs every entry in the array; their outputs
   concatenate into context.

No `sqlite3`/`jq` dependency — pure `bash`.

## Disable

```bash
export SKIP_SKILL_CATALOG_HEALTH=true
```

## Scope

Global (`~/.claude/skills/`) only — project-local `.claude/skills/`
installs aren't scanned in this first pass, since the failure mode this
hook exists to catch (a renamed central-repo folder breaking every
junction) is specific to the machine-wide install path.
