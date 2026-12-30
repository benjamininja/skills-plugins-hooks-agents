# Unified bidirectional distribution architecture (skills, plugins, hooks, agents)

- Status: revised (2026-12-30) — Revision 6 below is current; the original text, "Revision", "Revision 2", "Revision 3", "Revision 4" and "Revision 5" are kept as history
- Date: 2026-07-18
- Scope: repo-wide; introduces `distribution-registry.json`,
  `tools/manage_distribution.py`, and a junction-based install path for
  agents and hooks (generalizing ADR-0003's skill mechanism)

## Context

This repo distributes skills to `~/.claude/skills/` and downstream repos
via directory junctions (ADR-0003). Plugins, hooks, and agents have no
distribution mechanism at all — `root-memory-propagation-auditor`
(ADR-0010), built this session, is only invokable from a session rooted
in this exact repo, with no way to reach it from
`Python-PowerBI-DynastyFantasyFootball` or any other downstream repo.

Separately, nothing detects the reverse: a downstream repo building its
own new artifact, or a downstream copy diverging from what central last
shipped, has no path back to this repo's attention. `vendor-skills.json`
and `tools/update_vendor_skills.py` already solve a structurally similar
problem — but for the opposite direction (external upstream → this repo).
That shape (a registry file + `--check`/`--bless`/`--apply` verbs) is
reused here, not the direction.

Resolved via a `/grill-with-docs` session (`grilling` + `domain-modeling`)
on 2026-07-18. See `GLOSSARY.md` (named `CONTEXT.md` until 2026-10-12) for the terms coined during that session
(artifact, central/downstream repo, junction-linked artifact, broken
junction, downstream-built artifact, blessed divergence, project-scoped
plugin).

## Decision

**Scope**: all four artifact types (skills, plugins, hooks, agents),
bidirectional (distribution + check-in). Plugins are in scope despite
`plugins/` being nearly empty today (manifest-only cataloging per
ADR-0002) — a concrete near-term case exists:
`frontend-design@claude-plugins-official` enabled in both this repo and
`Python-PowerBI-DynastyFantasyFootball`.

**One unified registry, `distribution-registry.json`** (repo root, sibling
to `vendor-skills.json` — not merged with it, since it tracks the opposite
direction). Top-level keys per artifact type; each holds a list of
`{artifact name, downstream repos linked into, link path, status}`.

**One CLI tool, `tools/manage_distribution.py`**, verb set
`--check`/`--bless`/`--apply` (mirrors `update_vendor_skills.py`):
- `--apply` installs or repairs the artifact in a downstream repo —
  junction for skills/agents/hooks, `.claude/settings.json` entry merge
  for plugins.
- `--check` scans registered downstream repos for two kinds of drift:
  distribution drift (a downstream repo missing an artifact or entry it
  should have) and upstream check-in candidates (see below). On-demand
  only — no background subagent or auto-triggering hook for this first
  version, matching how `update_vendor_skills.py` is invoked today.
- `--bless` marks a downstream divergence as intentional, so `--check`
  stops flagging it. Mirrors `known_local_edits[]`.

**Mechanism per type**:
- **Skills**: unchanged — ADR-0003's junction, now also reachable from
  the unified tool.
- **Agents**: junction each `.md` file individually into the downstream
  repo's (or `~/.claude/`'s) `.claude/agents/`, live-updating like skills.
- **Hooks**: junction the script file itself (replacing the current
  copy-and-manually-re-copy pattern); the `settings.json` hook
  registration (matcher + command path) still requires an explicit merge
  step, since a JSON object entry can't be symlinked.
- **Plugins**: project-scoped. `--apply` merges `enabledPlugins`/
  `extraKnownMarketplaces` entries into the downstream repo's own
  `.claude/settings.json`, tracked per-repo in the registry. Rejected a
  global-only `~/.claude/settings.json` entry: it can't express "this
  plugin belongs in these 2 repos, not the other N," which the
  `frontend-design` test case requires.

**Upstream check-in detects two distinct cases**, both surfaced by
`--check`:
1. **Downstream-built artifact** — a skill/plugin/hook/agent that exists
   in a downstream repo but isn't in the registry at all (no junction was
   ever established).
2. **Broken junction** — a registry-tracked link whose downstream path is
   no longer actually a junction (replaced by a standalone copy,
   accidentally or deliberately), so it's stopped receiving central's
   live edits.

Neither case auto-resolves. `--check` reports; the user decides whether
to `--apply` (pull the downstream artifact into central, or re-link a
broken junction) or `--bless` (leave it diverged on purpose).

**`root-memory-propagation` (ADR-0010) stays separate**, not absorbed
into this registry — it tracks prose/memory content drift via text-diff-
and-judge, a different domain from link/copy-and-new-artifact-detection.
The two systems may share the *concept* of a downstream-repo list without
sharing a schema.

## Alternatives rejected

- **Scope skills+hooks+agents only, defer plugins** — rejected during
  grilling; the user explicitly wants plugin distribution in scope now,
  citing both the `fabric-collection` plugins and a concrete near-term
  need (`frontend-design@claude-plugins-official` in two repos).
- **Four separate per-type registries** — rejected in favor of one file
  with per-type top-level keys; keeps "one unified registry" literal
  rather than four registries that happen to share a verb set.
- **Fold `known-downstream-repos.json` (ADR-0010) into this registry** —
  rejected; different schema needs (text-diff vs. link/copy tracking)
  would force one system's model onto the other for no real gain today.
- **Background subagent or auto-triggering hook for check-in detection**
  — rejected for this first version; adds judgment-agent and
  hook-distribution overhead before the underlying CLI mechanics even
  exist. Revisit once `manage_distribution.py --check` has real mileage,
  the same maturation path `update_vendor_skills.py` already took before
  anything was layered on top of it.
- **Global-only plugin enablement** (`~/.claude/settings.json` only) —
  rejected; can't express per-repo plugin membership, which the
  `frontend-design` test case requires.

## Consequences

- Hooks' distribution model changes (copy → junction for the script
  file); existing installed copies (e.g.
  `~/.claude/hooks/root-memory-propagation/nudge.sh`,
  `~/.claude/hooks/git-guardrails/`) will need migrating to junctions
  when `manage_distribution.py --apply` is built and run — not done by
  this ADR, which is design-only.
- Agents gain their first distribution path at all; until
  `manage_distribution.py` exists, `root-memory-propagation-auditor` and
  the other three agents remain invokable only from a session rooted in
  this repo.
- `distribution-registry.json` starts empty (or seeded with the
  `frontend-design` test case) — this ADR does not populate it.
- Implementation (the tool, the registry file, the junction migration) is
  follow-up work, not part of this ADR.

## Revision (2026-10-12)

The original design above had zero implementation. A survey of the real
state showed the actual gaps are narrower than the design assumed, so the
scope is cut:

- **Scope cut to agents + hooks**, closed with ADR-0003's existing
  junction mechanism. No new tool.
- **Registry, `tools/manage_distribution.py`, and upstream check-in are
  deferred** until drift is actually observed. Today there are two
  downstream repos; skills are already junctioned to `~/.claude/skills`.
  The "Decision" and "Alternatives rejected" sections above describe the
  deferred design, not current work.
- **Correction**: directory junctions cannot link single files, so
  "junction each agent `.md` individually" and "junction the script file
  itself" (hooks) were wrong. Agents use ONE directory junction,
  `~/.claude/agents` -> `<repo>\.claude\agents`; each hook uses a
  directory junction, `~/.claude/hooks/<name>` -> `<repo>\hooks\<name>`.
  `settings.json` hook commands already use `$HOME/.claude/hooks/<name>/...`,
  so no settings edit is needed.
- **Native plugin marketplace evaluated, not adopted.** Open items that
  would need resolving first: skill namespacing (`/plugin:skill`),
  cloud sessions not loading local plugin settings, and Windows hook
  behavior inside plugins.
- **Consequences**: the hook-copy migration noted under Consequences is
  performed by the gap-closure PR for this revision (the four installed
  hook copies were byte-identical to the repo and are now junctions).
- **Known risk — junction target is the main checkout**: superseded by
  Revision 2 below.

## Revision 2 (2026-10-12) — links point at a live clone pinned to `main`

**What went wrong.** Every `~/.claude` link (skills since ADR-0003, agents
and hooks since the revision above) pointed into the checkout that is also
edited by hand. Whatever sat in that working tree was live in every session
at once, reviewed or not. On 2026-08-02 a mass `--apply` re-vendor was run
there and left uncommitted. It overwrote ten skills' recorded
`known_local_edits`, and the reapply never happened, so for ten weeks the
live `grill-me`, `grill-with-docs`, `teach` and `writing-great-skills`
carried `disable-model-invocation: true` again (against ADR-0006), the live
`implement` pointed at `/code-review` instead of `/two-axis-code-review`,
and `frontend-design` had no `LICENSE.txt`. Nothing flagged it.

**Decision.** Links point at a second, independent clone that only ever
holds merged `main` and is never edited by hand:
`C:\Users\benha\claude-live\skills-plugins-hooks-agents` (outside OneDrive, so files are
never evicted or locked). `tools/relink_live.ps1` creates and re-points all
links; the live clone is updated with `git pull --ff-only` after each
merge. Live behaviour now changes only when a PR merges.

**Cost accepted.** Editing a skill no longer takes effect instantly; it
takes a merge and a pull. A forgotten pull leaves live behaviour one merge
behind, which is visible (`git -C <live clone> status -sb`) and safe, unlike
unreviewed content going live.

**Correction to the first revision.** It named extending
`skill-catalog-health` as the mitigation for a dangling junction. That
cannot work: the hook is linked from the same checkout as the hooks it
would watch, so if that checkout moves, the checker goes with it. The
claim that a missing `PreToolUse` script fails open silently was also never
tested. What remains true: a moved or renamed live clone breaks every link
until `relink_live.ps1` is re-run. A dedicated clone that nobody renames or
branch-switches makes that far less likely than it was.

**Why the agents never ran** (context for the wiring fixes shipped with this
revision): two of the four had invalid YAML frontmatter and could not load
anywhere; the vendor tool told the user to reapply edits "by hand" and
never named `vendor-sync-reapply`; nothing told a session when to run
`skill-safety-auditor`; `root-memory-propagation-auditor` read uncommitted
diffs only and was reachable only from this repo. The fixes: real `model:`
aliases, the tool's notice names both agents, `CLAUDE.md` states when each
runs, and the auditor accepts a commit range. `plan-gate-sync-auditor` is
retired (ADR-0008).

## Revision 3 (2026-11-11) — `~/.claude` links stay on the main checkout; closeout pulls hold both checkouts at one commit

**Where each kind of link points now** (read 2026-11-11, #134):

- **Skills, agents and hooks**: the `~/.claude` links point into the
  **main checkout**,
  `C:\Users\benha\OneDrive\Documents\GitHub\skills-plugins-hooks-agents`.
  `~/.claude/agents`, `~/.claude/skills/grilling` and
  `~/.claude/hooks/git-guardrails` are junctions into it, not into the live
  clone.
- **Plugins**: load from the **live clone**,
  `C:\Users\benha\claude-live\skills-plugins-hooks-agents`, named in
  `CLAUDE_CODE_PLUGIN_DIRS` in the owner's settings.

**Decision.** The ADR is revised to match; the links are not re-pointed.
The owner chose this on 2026-11-11, word for word: *#5, yes, approved.* The
planner recommended it: with both checkouts held at one commit, re-pointing
the links buys nothing.

**Why Revision 2's risk is closed by other means.** Revision 2's goal was
that nothing unfinished goes live. It is now met without a separate link
target:

- **Closeout pulls** (#112, PR #114): after each merge the manager pulls
  both checkouts with `git pull --ff-only`, so both sit at the same merged
  commit. If an incoming file is dirty in the main checkout, the manager
  parks and pulls neither.
- **The main-checkout Never lines** in `.claude/memory/PROJECT-RULES.md`:
  no agent switches branches, commits in, or pulls the main checkout
  outside closeout, and a builder never touches it. Agents work in their
  own worktrees.
- **A commit-only `main`**: `main` changes only through a merged PR,
  protected by the repository ruleset and CI. What the closeout pull
  brings in has been reviewed.

**What is still at risk.**

- **An owner hand edit in the main checkout goes live** at once, in every
  session, reviewed or not. Revision 2's separate clone guarded against
  exactly this; Revision 3 accepts it, and the closeout pull's dirty-file
  check stops a pull from mixing with such an edit but does not stop the
  edit going live.
- **A OneDrive lock can stop a pull halfway** in the main checkout, which
  sits inside OneDrive. The checkout is then left part-updated. The
  manager parks the output; the repair is the owner's.

**When to reconsider.** Re-open this choice, and re-point the skill, agent
and hook links at the live clone with `tools/relink_live.ps1`, if:

- a **second machine** uses these tools, so the closeout pulls on one
  machine no longer hold every checkout at one commit; or
- an owner **hand edit goes live unreviewed**, the failure Revision 2
  recorded.

## Revision 4 (2026-11-19), paths after the move

The main checkout is now at `C:\source\Github\skills-plugins-hooks-agents`
(#235), outside OneDrive. The skill, agent and hook links point there. The
live clone, `C:\Users\benha\claude-live\skills-plugins-hooks-agents`, is
unchanged, and plugins still load from it.

The design of Revision 3 is unchanged: the links stay on the main checkout,
and closeout pulls hold both checkouts at one commit. Only the path moved.

The OneDrive lock risk that Revision 3 lists no longer applies to the main
checkout, since it no longer sits inside OneDrive. A file lock can still
stop a pull halfway, so the closeout pull's rule is unchanged: the manager
parks the output, and the repair is the owner's.

## Revision 5 (2026-12-29): a marketplace file for the owner's Claude account

Ticket: #625

**Why.** The links of Revisions 3 and 4 reach Claude Code on one machine. The
owner also uses some of these skills in claude.ai and Cowork, where he had
uploaded copies by hand. Nothing renewed them, and three of the four differed
from the catalog.

**Decision** (the owner, by button: "Ben's own catalog"). The file
`.claude-plugin/marketplace.json` offers single skills of this catalog, and the
owner's Claude account follows this repository through it. `ponytail` is the
first, as a trial. An entry points at one skill folder and brings a skill text
only: no hook, no agent, no server.

**What stays.** The first revision looked at a marketplace as the way to install
on this machine and did not adopt it. That holds: here the links stay, and
plugins load from the live clone.

**Cost accepted.** An entry follows `main`: what is merged reaches the account
with no step between, so a change under `skills/` keeps the owner's merge word. A
session on this machine lists such a skill twice, since the account's plugins
reach Claude Code too.

**When to reconsider.** The trial fails, or the account can follow single skills
without a plugin around them.

## Revision 6 (2026-12-30): five more skills in the marketplace file

Ticket: #625

**Why.** The trial of Revision 5 worked: the owner's account shows `ponytail`
with the catalog's text, and the hand upload is gone. The switch that syncs by
itself was off until he turned it on.

**Decision** (the owner). `microsoft-docs`, `grill-me` and `grill-with-docs`
follow the catalog too. `grilling` and `domain-modeling` come with them, because
the two `grill` skills only call those.

**What stays.** Everything else of Revision 5: one entry, one skill folder, a
skill text only, and `main` is what the account gets.

**Not known yet.** Whether claude.ai follows a skill that only calls another
one, and how soon a change on `main` reaches the account. If the call fails
there, `grilling` is started by its own name.
