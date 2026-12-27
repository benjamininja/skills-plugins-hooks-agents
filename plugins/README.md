# plugins/

Reserved for Claude Code plugins (bundles of skills, hooks, and/or MCP
config shipped together) that belong to this central repo.

## fabric-collection (manifest-only)

`fabric-collection/*.plugin.json` are the upstream `.github/plugin/plugin.json`
manifests from [microsoft/skills-for-fabric](https://github.com/microsoft/skills-for-fabric)
for `fabric-authoring`, `fabric-operations`, and `fabric-skills` — three of its
four published bundles. These are **manifest-only**: the manifests are stored
so we know what upstream offers and can pull the real content on demand, but
the ~30 skill folders they reference (Spark, KQL/Eventhouse, Eventstreams,
Warehouse, Activator, migration tooling) are **not physically vendored** here,
because none of it is used by any project in this repo today.

The fourth bundle, `powerbi-authoring`, is **no longer fully vendored**. Its
four report skills were removed on 2026-12-26 (#54): nothing used them, and
upstream replaced them with one skill, `powerbi-report-cli`, which is not
vendored here. One skill, `semantic-model-authoring`, stays in `skills/`,
with shared reference docs in `skills/_powerbi-authoring-common/`
(`COMMON-CLI.md`, `COMMON-CORE.md`, `ITEM-DEFINITIONS-CORE.md`) — not itself
a skill (no `SKILL.md`, never loaded/linked on its own), nested inside
`skills/` rather than at repo root so relative links from the skills above
stay short — because Power BI/semantic
models is a real, active workload (see `fantasy-football-python`'s Power BI
semantic model work). Its own manifest isn't duplicated here; the skill and
the shared docs it keeps are in `vendor-skills.json`.

Skipped from the vendor: upstream's `check-updates` skill (a self-update
checker for skills-for-fabric's own releases) — redundant with this repo's
own `vendor-skills.json` / `update-vendor-skills.ipynb` mechanism.

**Do not install these manifests as plugins as they stand.**
`fabric-skills.plugin.json` declares remote MCP servers in `mcpServers`
(FabricIQ and Power BI authoring with every tool allowed, plus a SQL endpoint
exposing `execute_query`). Stored here they are inert — nothing loads a
`*.plugin.json` from this folder — but installed as a real plugin they would
give a session write access to Fabric items and arbitrary SQL. Review the
`mcpServers` block first.

If a Fabric workload beyond Power BI becomes relevant, use the matching
`*.plugin.json`'s `skills` list to know exactly what to pull from upstream
(same repo, same pinned approach as everything else in `vendor-skills.json`).

## session-dispatch-managers-build-review

A plugin of this repository, not a vendored one: a script that starts a
builder session at the tier planning set, two skills with the rules of
planner, builder manager and builder, and blank templates for a new
project. See its `README.md` and ADR-0013. Its skills live inside the
plugin, so `CATALOG.md` and `vendor-skills.json` do not list them.

## owner-queue

A plugin of this repository: a Claude Code mod that shows, in a pane, the
decisions and by-hand actions waiting on the owner, read from a project's
`NEEDS-OWNER.md`. See its `README.md`. `CATALOG.md` lists it under
"Plugins (authored here)", built from its `plugin.json`.

## Population status

Empty otherwise as of the `skills` → `skills-plugins-hooks` restructure.
Further population is scoped to a later phase of the saturation effort —
see the repo root README's Roadmap section.
