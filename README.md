# skills-plugins-hooks-agents

The central repository for [Claude Code](https://claude.ai/code) skills, plugins, and hooks — modular instruction sets, bundled plugin packages, and event-triggered automations. Every skill lives at a flat, loadable path (`skills/<name>/SKILL.md`) so the whole collection can be dropped straight into a Claude Code skills directory.

Some skills are authored here; others are vendored from upstream projects and credited below. Attribution lives in this README and in each skill's `SKILL.md` — not in the folder names.

---

## Repository Structure

```
.
├── manifest.json                               # top-level inventory: skills / plugins / hooks membership + stage/domain tags
├── CATALOG.md                                  # GENERATED one-page recap of everything here — rebuild via tools/build_catalog.py
├── vendor-skills.json                          # manifest: pins each vendored skill's upstream commit + forks
├── vendor-cache/                               # pristine, never-loaded mirrors of forked skills (diff target)
│   └── code-review/                            # upstream mirror of engineering/code-review
├── tools/
│   ├── update_vendor_skills.py                 # checks upstream for updates + local drift, --apply re-vendors & re-pins
│   └── build_catalog.py                        # regenerates CATALOG.md + drift-checks manifest vs skills/ and tags
├── skills/                                     # every folder here gets symlinked/loaded as one library
│   ├── caveman/                                # token-compression communication (prose)
│   ├── ponytail/                                # YAGNI/minimal-diff discipline for code generation (pairs with caveman)
│   ├── ponytail-debt/                           # harvest `ponytail:` shortcut comments into a ledger
│   ├── read-the-damn-docs/                      # web-search official docs before coding against external APIs
│   ├── stay-within-limits/                      # pace long/parallel work inside 5-hour and weekly usage limits
│   ├── fantasy-football-python/                # dynasty fantasy football ETL
│   │   └── references/data-model.md
│   ├── frontend-design/                        # production-grade frontend UI (+ LICENSE.txt)
│   ├── journey/                                # design a user-facing flow end to end (ghaida/intent)
│   ├── fortify/                                # the states outside the happy path (ghaida/intent)
│   ├── evaluate/                               # severity-ranked UX evaluation (ghaida/intent)
│   ├── articulate/                             # the words in a product (ghaida/intent)
│   ├── investigate/                            # plan and synthesize user research (ghaida/intent)
│   ├── azure-resource-manager-playwright-dotnet/   # Azure Playwright Testing ARM SDK (.NET)
│   ├── everything-claude-code/                 # Claude Code conventions reference
│   ├── grill-me/                               # stress-test a plan via interview (no codebase)
│   ├── grilling/                               # sequential interview discipline (grill-with-docs dependency)
│   ├── domain-modeling/                        # GLOSSARY.md/ADR discipline (grill-with-docs dependency)
│   ├── grill-with-docs/                        # thin pointer: runs /grilling using /domain-modeling
│   ├── handoff/                                # compact a session into a handoff doc
│   ├── ask-matt/                               # router over the idea→ship engineering flow below
│   ├── codebase-design/                        # deep-module vocabulary (module/interface/depth/seam)
│   ├── diagnosing-bugs/                        # diagnosis loop for hard bugs/perf regressions
│   ├── implement/                              # build a spec/ticket via /tdd, closes with /two-axis-code-review
│   ├── improve-codebase-architecture/          # scan for deepening opportunities, visual HTML report
│   ├── prototype/                              # throwaway code to answer a design question
│   ├── resolving-merge-conflicts/              # resolve an in-progress git merge/rebase conflict
│   ├── setup-matt-pocock-skills/               # bootstrap: issue tracker, triage labels, doc layout
│   ├── setup-project-memory/                   # full bootstrap: memory tier + setup-matt-pocock-skills + pre-commit/check-in-hygiene
│   ├── subagent-audit/                         # structural audit: where a repo should delegate to subagents (vs hooks/skills)
│   ├── tdd/                                    # red-green-refactor discipline, seam-based testing
│   ├── to-spec/                                # synthesize the conversation into a spec/PRD
│   ├── to-tickets/                             # break a spec into tracer-bullet tickets with blocking edges
│   ├── triage/                                 # state machine for incoming issues/external PRs
│   ├── two-axis-code-review/                   # FORK of code-review: Standards+Spec review (see below)
│   ├── wayfinder/                              # chart huge, foggy efforts as a shared ticket map
│   ├── teach/                                  # multi-session teaching workspace for any topic
│   ├── writing-great-skills/                   # reference for authoring skills well
│   ├── microsoft-docs/                         # query official Microsoft Learn docs (MCP + CLI fallback)
│   ├── semantic-model-authoring/                # DAX/TMDL/PBIP semantic model authoring
│   ├── powerbi-report-authoring/               # PBIR/PBIP report file mechanics
│   ├── powerbi-report-design/                  # report archetypes, layout, theming, accessibility
│   ├── powerbi-report-management/              # Fabric report item CRUD via REST API
│   ├── powerbi-report-planning/                # requirements, page plan, approval gate
│   └── _powerbi-authoring-common/              # NOT a skill (no SKILL.md) — shared reference docs
│       ├── COMMON-CLI.md                       #   for the powerbi-authoring family above
│       ├── COMMON-CORE.md
│       └── ITEM-DEFINITIONS-CORE.md
├── plugins/
│   └── fabric-collection/                      # manifest-only: fabric-authoring/operations/skills (see plugins/README.md)
└── hooks/                                      # standalone event-triggered hooks — git-guardrails + skill-catalog-health + root-memory-propagation, all installed and active; builder-stop-check, registered by hand in builders' settings (see hooks/README.md)
```

`manifest.json` tracks *membership* (what's in this repo, by category). `vendor-skills.json` tracks *provenance* (upstream repo/commit for vendored skills, plus a `forks[]` list for skills that diverged from a faithful vendor copy) — the two are separate and both authoritative for their own concern.

### Forked skills

A **fork** happens when we need a skill to diverge from its upstream vendor copy — usually a rename to avoid a naming collision — while still being able to diff against upstream later. The pattern: keep a pristine, untouched mirror in `vendor-cache/<name>/` (git-tracked, pinned in `vendor-skills.json` like any normal vendor, but **never symlinked** since `skills/` is loaded wholesale), and put the actual usable, edited version in `skills/<fork-name>/`. `vendor-skills.json`'s `forks[]` array links the two. First (and so far only) case: `two-axis-code-review`, forked from `mattpocock/skills`' `engineering/code-review` to avoid colliding with this repo's existing general-purpose `code-review` skill.

---

## Installation

Claude Code discovers skills **one level deep only** — `~/.claude/skills/<name>/SKILL.md` (personal) or `<repo>/.claude/skills/<name>/SKILL.md` (project-local). It does **not** scan nested subdirectories, so a single symlink pointing `~/.claude/skills/library` at this repo's `skills/` folder will not work — skills would sit two levels deep (`library/<name>/SKILL.md`) and never be found.

The folders every machine uses, and the order of a cold setup, are in [docs/setup/machine-layout.md](docs/setup/machine-layout.md).

Link each skill individually instead, as a **directory junction** (no admin or Developer Mode needed, unlike `-ItemType SymbolicLink`; see [ADR-0003](docs/adr/0003-junction-vs-symlink-fallback.md)). Agents and hooks are linked the same way.

**Whatever the links point at is what every session runs, immediately.** Pointing them at a checkout with unfinished work once left a half-finished re-vendor live for ten weeks (see [ADR-0011](docs/adr/0011-unified-distribution-architecture.md), Revision 2). There are two setups that keep unfinished work from going live; [ADR-0011 Revision 3](docs/adr/0011-unified-distribution-architecture.md) records which one this machine uses and why.

- **This machine: links on the main checkout, held by closeout pulls.** The skill, agent and hook links point into the main checkout (`C:\source\Github\skills-plugins-hooks-agents`). Agents never switch branches or commit there, and after each merge the closeout pulls (#112) bring it and the live clone (`C:\Users\benha\claude-live\skills-plugins-hooks-agents`, where plugins load from) to the same merged commit. A hand edit in the main checkout goes live at once.
- **A machine without closeout pulls: links from a live clone.** Keep a second clone that only ever holds merged `main` and is never edited by hand, and point the links at it. Keep it outside OneDrive so files are never evicted or locked mid-read.

```powershell
# a machine without closeout pulls: make the live clone
git clone https://github.com/benjamininja/skills-plugins-hooks-agents.git C:\Users\benha\claude-live\skills-plugins-hooks-agents

# dry run: prints every link it would create or re-point, changes nothing
.\tools\relink_live.ps1 -Source <checkout the links point at>

# act; -Prune also removes links to skills/hooks that no longer exist on main
.\tools\relink_live.ps1 -Source <checkout the links point at> -Apply -Prune
```

`-Source` is the main checkout on this machine, or the live clone on a machine without closeout pulls.

`tools/relink_live.ps1` links `~/.claude/skills/<name>` (one per folder under `skills/`), `~/.claude/agents` (one junction to `.claude/agents`) and `~/.claude/hooks/<name>` (one per folder under `hooks/`). It never deletes a real directory, and it removes links without recursing into their targets.

**After every merge to `main`**, update the checkout the links point at, then re-run the script only if a skill or hook was added or removed. On this machine the closeout pulls do this for both checkouts; elsewhere:

```powershell
git -C C:\Users\benha\claude-live\skills-plugins-hooks-agents pull --ff-only
```

**Junction caveat**: junctions pin an absolute local path baked in at creation time. If the checkout the links point at is moved or renamed, every junction breaks silently (skills stop resolving, hook commands are not found) — re-run the script with the new path. Each `skills/<name>/SKILL.md` is also self-contained and loadable on its own if you only want one.

### Cross-tool discovery (VS Code Agents window / GitHub Copilot)

The same `~/.claude/skills/` symlinks above also feed VS Code's native
Agents-window Skills panel — per its
[Agent Skills docs](https://code.visualstudio.com/docs/agent-customization/agent-skills),
it discovers project skills from `.github/skills/`, `.claude/skills/`, and
`.agents/skills/`, and personal skills from `~/.copilot/skills/`,
`~/.claude/skills/`, and `~/.agents/skills/` — built on the
[agentskills.io](https://agentskills.io) open standard, which GitHub Copilot
also reads. No separate distribution step needed for that surface.

For a **project-scoped subset** (a repo that should only see some skills,
not the whole library) — not a pattern used yet, but natively
supported whenever it's needed: symlink individual skill folders into that
repo's `.claude/skills/<name>/` the same way, instead of (or in addition to)
the personal `~/.claude/skills/`.

---

## Skills

> For a single-page, always-current recap of everything in this repo
> (skills with stage/domain tags, plugins, hooks, sources), see
> [CATALOG.md](CATALOG.md) — generated from `SKILL.md` frontmatter,
> `vendor-skills.json`, and `manifest.json` by `tools/build_catalog.py`,
> which also fails on membership/tag drift. The tables below remain the
> narrative view.

### Authored / maintained here

| Skill | Description | Trigger |
|-------|-------------|---------|
| **caveman** | Token-compression communication. Strips filler, preamble, hedging, and pleasantries; technical content passes through untouched. Two modes: **lite** (default, full grammar) and **ultra** (telegraphic fragments). *Modified from [juliusbrussee/caveman](https://github.com/juliusbrussee/caveman).* | `/caveman`, `/caveman ultra`, `/caveman lite` |
| **fantasy-football-python** | Python Data Engineer / Fantasy Sports Architect for a 28-team, dual-conference dynasty league. Rookie draft pipelines, combine data, salary cap ($500M / 3-yr contracts), Fantrax scraping, star-schema Parquet, Jupyter conventions. | Auto-activates on dynasty league ETL, nflverse/nflreadpy, Fantrax ADP, or the star-schema tables |
| **setup-project-memory** | Full project bootstrap in one pass: memory-tier scaffold (from `project-memory-template`), `setup-matt-pocock-skills` config, and `check-in-hygiene` pre-commit wiring. See [ADR-0005](docs/adr/0005-skill-routing-and-drift-detection.md). | `/setup-project-memory` (explicit invocation only) |
| **subagent-audit** | Structural audit of a repo for high-ROI subagent opportunities across six categories (context firewall, adversarial auditor, schema transformer, MCP wrapper, background specialist, parallel dispatch) — with a hard hook-vs-skill-vs-subagent boundary and a 3–5 candidate cap. Outputs ready-to-drop-in `.claude/agents/*.md` drafts and persists reasoning to the target repo's memory scaffold. *Adapted from a community audit-prompt design.* | "audit for subagents", "where should we use subagents", `/subagent-audit` |

### Vendored from upstream

**Code-generation discipline** (pairs with `caveman`, doesn't compete with it — caveman governs prose, ponytail governs what gets built):

| Skill | Description | Source |
|-------|-------------|--------|
| **ponytail** | YAGNI ladder for any coding task: does this need to exist → reuse what's here → stdlib → native → existing dependency → one line → minimum code. Auto-active every response, default intensity `full`. | [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail) |
| **ponytail-debt** | Harvests `ponytail:` shortcut-comment markers (deliberate simplifications with a named ceiling/upgrade path) into one tracked ledger. | [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail) |

**Agent discipline** (cross-cutting; both model-invocable):

| Skill | Description | Source |
|-------|-------------|--------|
| **read-the-damn-docs** | Before coding against a third-party API, SDK, framework or CLI: find and read the current official docs, then name the sources used. | [BuilderIO/skills](https://github.com/BuilderIO/skills) |
| **stay-within-limits** | Runs long or parallel work in waves, checks 5-hour and weekly usage between waves, pauses near the cap. Local edit: `ccusage` pinned to a fixed version. | [BuilderIO/skills](https://github.com/BuilderIO/skills) |

**Idea → ship engineering flow** (see `ask-matt` for the full map):

| Skill | Description | Source |
|-------|-------------|--------|
| **grill-with-docs** | Thin orchestrator: runs a `/grilling` session using the `/domain-modeling` skill. Start here when you have a codebase. | [mattpocock/skills](https://github.com/mattpocock/skills) |
| **grill-me** | Same relentless interview, but stateless — for when you have no codebase. | [mattpocock/skills](https://github.com/mattpocock/skills) |
| **grilling** | Sequential, one-question-at-a-time interview discipline: withhold execution until shared understanding is reached. | [mattpocock/skills](https://github.com/mattpocock/skills) |
| **domain-modeling** | Active discipline for building/sharpening a project's domain model: challenge terminology, stress-test with scenarios, maintain `GLOSSARY.md` and ADRs inline. | [mattpocock/skills](https://github.com/mattpocock/skills) |
| **to-spec** | Synthesize the current conversation into a spec/PRD, publish to the issue tracker. | [mattpocock/skills](https://github.com/mattpocock/skills) |
| **to-tickets** | Break a spec/plan into tracer-bullet tickets, each declaring its blocking edges. | [mattpocock/skills](https://github.com/mattpocock/skills) |
| **implement** | Build a ticket via `/tdd` at pre-agreed seams, close out with `/two-axis-code-review`. | [mattpocock/skills](https://github.com/mattpocock/skills) |
| **tdd** | Red-green-refactor discipline: what a good test is, seams, anti-patterns. | [mattpocock/skills](https://github.com/mattpocock/skills) |
| **two-axis-code-review** *(forked)* | Standards + Spec review of a diff against a fixed point, in parallel sub-agents. Forked from upstream `code-review` — renamed to avoid colliding with this repo's general-purpose `code-review` skill. | [mattpocock/skills](https://github.com/mattpocock/skills) |
| **triage** | Move incoming issues/external PRs through a state machine: categorize, verify, grill if needed, write agent-ready briefs. | [mattpocock/skills](https://github.com/mattpocock/skills) |
| **diagnosing-bugs** | Diagnosis loop for hard bugs/perf regressions — tight feedback loop, then fix with a regression test. | [mattpocock/skills](https://github.com/mattpocock/skills) |
| **wayfinder** | Chart a huge, foggy effort as a shared map of investigation tickets, resolved one at a time. | [mattpocock/skills](https://github.com/mattpocock/skills) |
| **improve-codebase-architecture** | Scan for deepening opportunities, present as a visual HTML report, grill through the chosen one. | [mattpocock/skills](https://github.com/mattpocock/skills) |
| **codebase-design** | Deep-module vocabulary (module, interface, depth, seam, adapter, leverage, locality). | [mattpocock/skills](https://github.com/mattpocock/skills) |
| **prototype** | Small, throwaway program that answers one design question. | [mattpocock/skills](https://github.com/mattpocock/skills) |
| **resolving-merge-conflicts** | Resolve an in-progress git merge/rebase conflict. | [mattpocock/skills](https://github.com/mattpocock/skills) |
| **ask-matt** | Router: which skill or flow fits your situation, given everything above. | [mattpocock/skills](https://github.com/mattpocock/skills) |
| **setup-matt-pocock-skills** | Bootstrap: configures the issue tracker (GitHub/GitLab/local-markdown), triage labels, and domain doc layout the flow above assumes. Run once first. | [mattpocock/skills](https://github.com/mattpocock/skills) |
| **handoff** | Compact the current conversation into a handoff document for another agent to pick up. | [mattpocock/skills](https://github.com/mattpocock/skills) |
| **teach** | Multi-session teaching workspace for any topic — not engineering-specific. | [mattpocock/skills](https://github.com/mattpocock/skills) |
| **writing-great-skills** | Reference for writing and editing skills well. | [mattpocock/skills](https://github.com/mattpocock/skills) |

**Power BI / Microsoft Fabric** (from `powerbi-authoring`, one of four `skills-for-fabric` bundles — see `plugins/README.md` for why only this one is fully vendored):

| Skill | Description | Source |
|-------|-------------|--------|
| **semantic-model-authoring** | DAX/TMDL/PBIP semantic model authoring — modeling guidelines, naming conventions, DAX perf patterns, Direct Lake. | [microsoft/skills-for-fabric](https://github.com/microsoft/skills-for-fabric) |
| **powerbi-report-planning** | Requirements, page plan, approval gate — first step of the report flow. | [microsoft/skills-for-fabric](https://github.com/microsoft/skills-for-fabric) |
| **powerbi-report-design** | Archetype routing, layout, theme, accessibility. | [microsoft/skills-for-fabric](https://github.com/microsoft/skills-for-fabric) |
| **powerbi-report-authoring** | PBIR/PBIP file mechanics, Desktop reload/screenshot. | [microsoft/skills-for-fabric](https://github.com/microsoft/skills-for-fabric) |
| **powerbi-report-management** | Fabric report item CRUD via REST API. | [microsoft/skills-for-fabric](https://github.com/microsoft/skills-for-fabric) |
| **microsoft-docs** | Query official Microsoft Learn documentation (Azure, .NET, Fabric, Power Platform, etc.) via MCP, with a CLI fallback. | [microsoft/skills](https://github.com/microsoft/skills) |

**Other:**

| Skill | Description | Source |
|-------|-------------|--------|
| **frontend-design** | Create distinctive, production-grade frontend interfaces that avoid generic "AI slop" aesthetics. | [anthropics/claude-code](https://github.com/anthropics/claude-code) |
| **azure-resource-manager-playwright-dotnet** | Azure Resource Manager SDK for Microsoft Playwright Testing in .NET — management-plane ops (workspaces, quotas, name availability). | [microsoft/skills](https://github.com/microsoft/skills) |
| **everything-claude-code** | Development conventions and patterns reference generated from the everything-claude-code project. | [affaan-m/ECC](https://github.com/affaan-m/ECC) |

**App design** (from the `intent` plugin, [ghaida/intent](https://github.com/ghaida/intent) v1.7.6, license CC0 1.0 — five of its 18 skills, for app work in Dugout Standard and dynasty first; each copy carries a local note, see `known_local_edits` in `vendor-skills.json`):

| Skill | Description | Source |
|-------|-------------|--------|
| **journey** | Design a user-facing flow end to end: screens, branches, states, recovery. The source of a story. | [ghaida/intent](https://github.com/ghaida/intent) |
| **fortify** | List every state outside the happy path (errors, empty, loading, first use, offline, timeouts), as rows that become acceptance criteria. | [ghaida/intent](https://github.com/ghaida/intent) |
| **evaluate** | Walk a built screen or flow as one role and rank the issues by severity, each with its fix. | [ghaida/intent](https://github.com/ghaida/intent) |
| **articulate** | The words in a product: labels, errors, empty states, voice and tone, plus plain-writing rules. | [ghaida/intent](https://github.com/ghaida/intent) |
| **investigate** | Plan and synthesize user research: interview guides, test plans, surveys, findings. | [ghaida/intent](https://github.com/ghaida/intent) |

**Deliberately not vendored:**
- The other 13 skills of `intent` (`intent`, `blueprint`, `include`, `localize`, `measure`, `organize`, `philosopher`, `present`, `specify`, `storytelling`, `strategize`, `transpose`, `wireframe`), its six agents and its scripts — most overlap `wayfinder`, `grilling`, `prototype` and `frontend-design`, or serve stakeholder decks and markets this repo does not work in. The reading of all 18 is [on #388](https://github.com/benjamininja/skills-plugins-hooks-agents/issues/388#issuecomment-7997192433); the blind trial of `investigate`, `organize` and `blueprint` is [here](https://github.com/benjamininja/skills-plugins-hooks-agents/issues/388#issuecomment-7998016615).
- Pocock's `research` skill (thin background-agent-reads-primary-sources tool) — the existing `deep-research` skill already covers this with more rigor (multi-source fan-out, adversarial claim verification).
- `skills-for-fabric`'s `check-updates` skill — redundant with this repo's own `vendor-skills.json` / `tools/update_vendor_skills.py` mechanism.
- `skills-for-fabric`'s `fabric-authoring`, `fabric-operations`, and `fabric-skills` bundles beyond their manifests — ~30 skills for Fabric workloads (Spark, Warehouse, KQL/Eventhouse, Eventstreams, Activator, migrations) unused by any project in this repo. See `plugins/README.md`.
- `ponytail-review`/`ponytail-audit` (diff/repo-wide over-engineering scans) — overlap the existing `code-review` (reuse/simplification cleanups, `--fix`) and `simplify` skills. `ponytail-gain`/`ponytail-help` — low-value scoreboard/reference card.

---

## Routing: which skill, when

Cross-cut of the Skills catalog above by **process stage** (Pocock's
idea→ship flow: Plan → Crystallize → Execute) and **domain**, so a session
knows what to reach for without re-deriving it. `ask-matt` is the router if
none of this is obvious in the moment — it's built for exactly that.

**Plan** — before code exists, resolving what to build:

| Skill | Reach for it when |
|-------|-------------------|
| **ask-matt** | Unsure which skill fits — start here |
| **grill-with-docs** / **grill-me** | Stress-test a plan by interview (with codebase / without) |
| **grilling** | The interview discipline itself (used by `grill-with-docs`) |
| **to-spec** | Synthesize the conversation into a spec/PRD |
| **to-tickets** | Break a spec into tracer-bullet tickets |
| **wayfinder** | The effort is huge and foggy — chart it as investigation tickets |
| **triage** | An incoming issue/external PR needs categorizing |
| **prototype** | Need throwaway code to answer one design question |
| **improve-codebase-architecture** | Scan for deepening opportunities before committing to a design |
| **subagent-audit** | Deciding where a repo should delegate to subagents vs hooks/skills/main agent |
| **setup-matt-pocock-skills** | One-time bootstrap — run before using the flow at all |
| **setup-project-memory** | One-time bootstrap — memory scaffold + skills config + pre-commit, in one pass |

**Crystallize** — pinning down the model, during/after Plan:

| Skill | Reach for it when |
|-------|-------------------|
| **domain-modeling** | Terminology needs sharpening, or an ADR/`GLOSSARY.md` needs updating |
| **codebase-design** | Talking about module depth, seams, or interfaces |
| **writing-great-skills** | Authoring or editing a `SKILL.md` |
| **teach** | Building a multi-session teaching workspace on any topic |
| **handoff** | Compacting the session into a doc for another agent to pick up |

**Execute** — building/fixing:

| Skill | Reach for it when |
|-------|-------------------|
| **implement** | Building a ticket — drives `/tdd`, closes with `/two-axis-code-review` |
| **tdd** | Writing tests — red-green-refactor, seam discipline |
| **diagnosing-bugs** | Something's broken/throwing/slow and the cause isn't obvious |
| **resolving-merge-conflicts** | An in-progress git merge/rebase has conflicts |
| **two-axis-code-review** | Closing out a ticket-tracked change — Standards + Spec review |
| **ponytail** | Every code-writing turn — YAGNI ladder, auto-active by design |
| **ponytail-debt** | Periodically / end of session — harvest `ponytail:` shortcut markers |

**Domain: Power BI / Microsoft Fabric** — its own internal
Plan→Design→Author→Manage pipeline, not the general one above:

| Skill | Domain stage |
|-------|--------------|
| **powerbi-report-planning** | Plan — requirements, page plan, approval gate |
| **powerbi-report-design** | Design — archetype, layout, theme, accessibility |
| **powerbi-report-authoring** | Author — PBIR/PBIP file mechanics |
| **powerbi-report-management** | Manage — Fabric REST API item CRUD |
| **semantic-model-authoring** | Author (model layer) — DAX/TMDL, Direct Lake |
| **microsoft-docs** | Any stage — "how does X work" research, not Power BI-specific |
| **azure-resource-manager-playwright-dotnet** | Execute-equivalent — Azure Playwright Testing management-plane ops |

**Domain: this user's repos**

| Skill | Domain |
|-------|--------|
| **fantasy-football-python** | `Python-PowerBI-DynastyFantasyFootball` ETL/data-model work |
| **frontend-design** | Any frontend/UI build |
| **journey** | Planning an app flow: screen by screen, with branches and recovery, before stories or tickets |
| **fortify** | A flow or screen needs its error, empty, loading and first-use states listed |
| **evaluate** | A built screen needs a severity-ranked review as one role |
| **articulate** | Labels, errors, empty states or any user-facing words need writing or review |
| **investigate** | User research needs planning, or findings need synthesis (a persona page is not a participant) |

**Cross-cutting / always-on** — not stage-bound:

| Skill | Why it's cross-cutting |
|-------|------------------------|
| **caveman** | Standing communication-style preference, not tied to any stage |
| **everything-claude-code** | Reference doc for Claude Code conventions, consulted as needed |

---

## Sources & Credits

Vendored skills are static copies of a single skill folder from each upstream repo. The authoritative pins live in [`vendor-skills.json`](vendor-skills.json); the table below mirrors it for readability. To check for and apply updates, run [`tools/update_vendor_skills.py`](tools/update_vendor_skills.py) (see **Maintaining vendored skills** below).

| Skill | Upstream repo | Pinned ref | Source path within repo |
|-------|---------------|-----------|-------------------------|
| frontend-design | `anthropics/claude-code` | `295dee8` (v2.1.158) | `plugins/frontend-design/skills/frontend-design/` |
| azure-resource-manager-playwright-dotnet | `microsoft/skills` | `684313b` | `.github/plugins/azure-sdk-dotnet/skills/azure-resource-manager-playwright-dotnet/` |
| everything-claude-code | `affaan-m/ECC` | `64cd1ba` | `.claude/skills/everything-claude-code/` |
| grill-me | `mattpocock/skills` | `e3b90b5` | `skills/productivity/grill-me/` |
| grilling | `mattpocock/skills` | `391a270` | `skills/productivity/grilling/` |
| domain-modeling | `mattpocock/skills` | `391a270` | `skills/engineering/domain-modeling/` |
| grill-with-docs | `mattpocock/skills` | `391a270` | `skills/engineering/grill-with-docs/` |
| handoff | `mattpocock/skills` | `e3b90b5` | `skills/productivity/handoff/` |
| ask-matt | `mattpocock/skills` | `391a270` | `skills/engineering/ask-matt/` |
| codebase-design | `mattpocock/skills` | `391a270` | `skills/engineering/codebase-design/` |
| diagnosing-bugs | `mattpocock/skills` | `391a270` | `skills/engineering/diagnosing-bugs/` |
| implement | `mattpocock/skills` | `391a270` | `skills/engineering/implement/` |
| improve-codebase-architecture | `mattpocock/skills` | `391a270` | `skills/engineering/improve-codebase-architecture/` |
| prototype | `mattpocock/skills` | `391a270` | `skills/engineering/prototype/` |
| resolving-merge-conflicts | `mattpocock/skills` | `391a270` | `skills/engineering/resolving-merge-conflicts/` |
| setup-matt-pocock-skills | `mattpocock/skills` | `391a270` | `skills/engineering/setup-matt-pocock-skills/` |
| tdd | `mattpocock/skills` | `391a270` | `skills/engineering/tdd/` |
| to-spec | `mattpocock/skills` | `391a270` | `skills/engineering/to-spec/` |
| to-tickets | `mattpocock/skills` | `391a270` | `skills/engineering/to-tickets/` |
| triage | `mattpocock/skills` | `391a270` | `skills/engineering/triage/` |
| wayfinder | `mattpocock/skills` | `391a270` | `skills/engineering/wayfinder/` |
| teach | `mattpocock/skills` | `391a270` | `skills/productivity/teach/` |
| writing-great-skills | `mattpocock/skills` | `391a270` | `skills/productivity/writing-great-skills/` |
| code-review *(pristine mirror — see `forks[]`)* | `mattpocock/skills` | `391a270` | `skills/engineering/code-review/` → `vendor-cache/code-review/` |
| microsoft-docs | `microsoft/skills` | `c33193b` | `.github/skills/microsoft-docs/` |
| semantic-model-authoring | `microsoft/skills-for-fabric` | `b961296` | `plugins/powerbi-authoring/skills/semantic-model-authoring/` |
| powerbi-report-authoring | `microsoft/skills-for-fabric` | `b961296` | `plugins/powerbi-authoring/skills/powerbi-report-authoring/` |
| powerbi-report-design | `microsoft/skills-for-fabric` | `b961296` | `plugins/powerbi-authoring/skills/powerbi-report-design/` |
| powerbi-report-management | `microsoft/skills-for-fabric` | `b961296` | `plugins/powerbi-authoring/skills/powerbi-report-management/` |
| powerbi-report-planning | `microsoft/skills-for-fabric` | `b961296` | `plugins/powerbi-authoring/skills/powerbi-report-planning/` |
| powerbi-authoring-common *(→ `skills/_powerbi-authoring-common/`)* | `microsoft/skills-for-fabric` | `b961296` | `plugins/powerbi-authoring/common/` |
| ponytail | `DietrichGebert/ponytail` | `14a0d79` | `.openclaw/skills/ponytail/` |
| ponytail-debt | `DietrichGebert/ponytail` | `14a0d79` | `.openclaw/skills/ponytail-debt/` |
| read-the-damn-docs | `BuilderIO/skills` | `ee24fb4` | `skills/read-the-damn-docs/` |
| stay-within-limits | `BuilderIO/skills` | `bc3816f` | `skills/stay-within-limits/` |
| journey | `ghaida/intent` (CC0 1.0) | `1c89261` (v1.7.6) | `skills/journey/` |
| fortify | `ghaida/intent` (CC0 1.0) | `1c89261` (v1.7.6) | `skills/fortify/` |
| evaluate | `ghaida/intent` (CC0 1.0) | `1c89261` (v1.7.6) | `skills/evaluate/` |
| articulate | `ghaida/intent` (CC0 1.0) | `1c89261` (v1.7.6) | `skills/articulate/` |
| investigate | `ghaida/intent` (CC0 1.0) | `1c89261` (v1.7.6) | `skills/investigate/` |

Manifest-only entries (`fabric-authoring`, `fabric-operations`, `fabric-skills`) live under a separate `plugin_manifests_only[]` array in `vendor-skills.json` — see `plugins/README.md`.

### Related (not a skill)

- [mbtiusa/awesome-mbti](https://github.com/mbtiusa/awesome-mbti) — a curated list of MBTI resources, tools, and research.

---

## Maintaining vendored skills

[`tools/update_vendor_skills.py`](tools/update_vendor_skills.py) (successor to the retired `update-vendor-skills.ipynb`) reads [`vendor-skills.json`](vendor-skills.json) and reports, per section:

1. **Check** (`python tools/update_vendor_skills.py`) —
   - `skills[]`: pinned vs latest upstream commit on each source path, with `compare` links, **plus local-drift detection**: local files are hash-compared against the pinned upstream tree (git blob SHAs via one trees-API call per unique repo+commit — no downloads), catching silent forks. Drift is *reported, never auto-resolved*, in **two buckets**: **known** (annotated in that entry's `known_local_edits: [{file, reason, local_sha}]` and matching its blessed `local_sha` — quiet one-liner) and **NEW** (loud: unannotated drift, or an annotated file whose content moved past its blessing). For NEW drift: revert, annotate + `--bless`, or promote to `forks[]` per [ADR-0001](docs/adr/0001-vendor-cache-fork-pattern.md). Annotations whose file is no longer drifted are flagged stale. `--no-drift` skips the scan.
   - This is the **three-state ontology** (grilled 2026-07-12): *faithful vendor* (any drift is NEW) / *vendored-with-known-edits* (upstream still source of truth, listed deviations must survive updates) / *fork* (never auto-applied, hand-merge via `vendor-cache/`).
   - `plugin_manifests_only[]`: staleness check on each cataloged plugin manifest.
   - `forks[]`: flags when a fork's pristine `vendor-cache/` mirror has advanced past `forked_at_commit` (hand-merge due).
2. **Update** (`--apply <name>`) — re-downloads that skill's folder from the latest upstream commit, replaces the local copy, and re-pins `vendor-skills.json`. Warns first which known edits it will overwrite (with reasons) and flags NEW drift loudly; refuses fork names (update the mirror instead, then hand-merge). Afterwards it prints the **reapply ritual**: `git diff HEAD -- <path>` shows your edits as the removed lines (git HEAD *is* the backup — no patch machinery); reapply by hand, then `--bless <name>`.
3. **Bless** (`--bless <name>`) — recomputes `local_sha` for that skill's `known_local_edits` (CRLF-normalized, so hashes survive checkout line-ending rewrites). Run once when annotating, and as the last step of every reapply.
4. Review the resulting `git diff` before committing — upstream skills can change structure or licensing.

> Authenticated GitHub requests (5,000/hr vs 60/hr) are picked up automatically from `GITHUB_TOKEN` or a logged-in `gh` CLI.

To add a new vendored skill, copy its folder into `skills/` and add a matching entry to `vendor-skills.json`.

---

## Conventions

- One skill per folder under `skills/`, named for the skill, each with a `SKILL.md` at its root.
- `SKILL.md` frontmatter carries `name` and `description` (and a trigger hint in the description).
- Authored skills and vendored copies live side by side; provenance is tracked in **Sources & Credits**, not in the directory layout.
- Issues are grouped by milestone and labelled by one standard, the same in every project: [docs/work-standard.md](docs/work-standard.md).

---

## Roadmap

`hooks/` is scaffolded but intentionally empty; `plugins/` now holds manifest-only Fabric bundles. Status:

- ~~**Vendor drift fix**: `grill-with-docs` had diverged from upstream.~~ **Done** — both dependencies (`grilling`, `domain-modeling`) vendored, `grill-with-docs` realigned to upstream's thin pointer.
- ~~**Saturate `mattpocock/skills`**: evaluate the full `productivity`/`engineering` catalog.~~ **Done** — adopted the full idea→ship engineering flow (see Skills table above) using its local-markdown tracker mode. Skipped `research` (redundant with `deep-research`). Forked `code-review` → `two-axis-code-review` (naming collision with the existing general-purpose `code-review` skill) using the `vendor-cache/` pristine-mirror pattern documented above.
- ~~**mattpocock/skills hooks check**~~ **Done** — no `hooks/` directory exists upstream; nothing left behind.
- ~~**microsoft-docs skill**~~ **Done** — vendored for Microsoft research/planning scoping.
- ~~**continual-learning hook review**~~ **Done, ported, then retired 2026-10-12** (see [ADR-0012](docs/adr/0012-retire-continual-learning.md)) — original evaluation: a real SQLite-backed learning-capture pattern, but built for GitHub Copilot CLI's hook format, not Claude Code's. Flagged as Goal 3 input (port, don't copy).
- ~~**skills-for-fabric plugins**~~ **Done** — `powerbi-authoring` fully vendored (5 skills + `common/`, real Power BI/Fabric usage in this user's projects); `fabric-authoring`/`fabric-operations`/`fabric-skills` kept manifest-only (~30 unused-workload skills, heavily overlapping each other) — see `plugins/README.md`.
- ~~**ponytail evaluation**~~ **Done, and corrected a prior claim** — earlier research called ponytail "a direct competitor to caveman"; reading the actual upstream skill disproved that. Ponytail governs code generation (YAGNI ladder), caveman governs prose — they're designed to pair, not compete (ponytail's own SKILL.md says so). Vendored `ponytail` + `ponytail-debt`; skipped `ponytail-review`/`ponytail-audit` (redundant with `code-review`/`simplify`) and `ponytail-gain`/`ponytail-help` (low value). The `plugin.json`/`marketplace.json` reference-pattern goal is superseded by `skills-for-fabric`'s more mature real-world example, already captured above.

**Goal 2 (saturate skills-plugins-hooks) is complete.** Remaining work moves to Goal 3:

- ~~**`update-vendor-skills.ipynb` rework**~~ **Done** (2026-07-12) — replaced by `tools/update_vendor_skills.py`: local-drift detection (blob-SHA compare against the pinned upstream tree), `forks[]` awareness (hand-merge-due flagging, `--apply` refuses fork names), and `plugin_manifests_only[]` staleness checks. First real run surfaced that all 34 vendored paths have upstream updates available and 6 skills carry *deliberate but unrecorded* local edits (fork-rename pointers, `common/` path rewrites, an added LICENSE) — recording policy for known-intentional drift is an open design question.
- **`project-memory-template`**: synthesize a reusable project memory-architecture template from `Python-PowerBI-DynastyFantasyFootball`, informed by the engineering flow now vendored above and the `continual-learning` hook pattern.
- **Regression-testing standard** (raised 2026-07-11, no Pocock skill covers this directly): `Python-PowerBI-DynastyFantasyFootball` has no regression-testing discipline today. Building blocks exist — `tdd` (test discipline), `diagnosing-bugs` (regression-test-on-every-fix), `powerbi-report-authoring/references/screenshot-review.md` (seed for dashboard visual-regression) — but need synthesis into a Python-flavored standard (pytest + `pre-commit` + `check_sources.py`, which that repo's own `PLAN.md` already lists as a deferred pre-commit item) as part of `project-memory-template`, then retrofitted into the Dynasty repo. Especially load-bearing once dashboarding work starts there.
- ~~**Git guardrail — never push directly to `main`**~~ **Done** (raised 2026-07-11, shipped 2026-07-12): `git-guardrails` — adapted from `mattpocock/skills/misc/git-guardrails-claude-code`, branch-aware (blocks only `main`/`master` targets, allows feature branches) — is built, merged, and active on this machine via `~/.claude/settings.json`'s global `PreToolUse` hooks. See `hooks/README.md` for the full writeup and the layered-defense caveat (a Claude Code hook alone doesn't stop a direct terminal push or a different machine).
- **Enforcement**: hooks/subagents that scan repo structure on check-in for compliance with the agreed template, and flag any skill/plugin/hook checked in from a non-central source.
- **Live-vs-central drift detection** (raised 2026-07-11): the distribution verification pass found `~/.claude/skills/` holding real (non-symlinked) copies of `caveman`, `grill-me`, `grill-with-docs`, `fantasy-football-python` that had silently diverged from this repo's copies in both directions (`fantasy-football-python`'s live copy was more current than central; `grill-with-docs`'s live copy was stale). A future hook/subagent should diff live `~/.claude/skills/<name>/` against `skills-plugins-hooks/skills/<name>/` on some cadence (check-in, or a scheduled check) and flag divergence before it's silently overwritten in either direction.
- **Skill distribution beyond manual symlink** (raised 2026-07-11, during `project-memory-template` planning; narrowed 2026-07-11 after confirming `.claude/skills/` is natively shared across Claude Code CLI, the VS Code extension, and VS Code's own Agents-window Skills panel — see Installation above): the remaining gap is just **new-machine bootstrap** — the symlink loop still has to be run manually once per machine. A setup script (or a `setup-project-memory`-style skill) that runs it as part of onboarding a new dev environment is future work.
- ~~**Skill-stage/domain routing map**~~ **Done** (raised and closed 2026-07-11) — see the **Routing: which skill, when** section above: all 34 skills cross-cut by process stage (Plan/Crystallize/Execute) and domain (Power BI's own Plan→Design→Author→Manage pipeline, this user's repos, cross-cutting/always-on). `project-memory-template`'s `CLAUDE.md` should reference this section once that template starts seeing real use.
- **Orphan project-skill detection** (raised 2026-07-11): the reverse direction of "Enforcement" above — a hook/subagent that scans a *consuming* project's own `.claude/skills/` (or `.github/skills/`, `.agents/skills/`) for skills that exist there but aren't in this central catalog. Flags candidates for promotion (a genuinely reusable skill someone built one-off in a project repo) vs. skills that are legitimately project-scoped and should stay local (e.g. `discord-bot-github-fetch`, which is intentionally Dynasty-repo-only). The check's manifest of "what's known-local-and-intentional" would live per-project, not globally, since scoping is a per-repo decision.
