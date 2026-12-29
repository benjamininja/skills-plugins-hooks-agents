# Blast-radius-tiered model-invocation for a subset of router skills

- Status: accepted; revised 2026-11-14 (Revision 1 below corrects the
  rule: it rates impact and trigger breadth); Revision 2, 2026-11-23,
  corrects the state of #50; Revision 3, 2026-12-27, gives the new name
  of `writing-great-skills`; Revision 4, 2026-12-28, holds the current
  rule: a skill is manual only for a named real harm
- Date: 2026-07-17
- Scope: `skills/grill-me/SKILL.md`, `skills/grill-with-docs/SKILL.md`,
  `skills/teach/SKILL.md`, `skills/writing-great-skills/SKILL.md`,
  `skills/ask-matt/SKILL.md`, `vendor-skills.json`

## Context

[ADR-0005](0005-skill-routing-and-drift-detection.md) considered and
rejected blanket auto-invocation for Pocock's flow-entry/router skills,
reasoning that they're deliberately `disable-model-invocation: true` because
the model shouldn't silently decide to kick off a multi-session flow on its
own. It built a `SessionStart` routing-index nudge
(`hooks/skill-catalog-health/`) instead: the model can surface "this looks
like `/wayfinder` territory," but the human still decides.

Revisiting this: ADR-0005's reasoning treats "router skill" as one bucket,
but the actual risk a wrongly-triggered skill carries isn't uniform across
that bucket. What matters is what happens on a false-positive trigger:

- A **nudge that's ignored** degrades to status quo — the user has to
  remember and type the command themselves, exactly as if the hook didn't
  exist. Cheap failure.
- An **auto-invoked skill that writes to shared, external state** (creates
  issues on a tracker, runs an installer, writes files across a repo
  unprompted) is a real action taken on a guess. Expensive, sometimes
  irreversible failure.
- An **auto-invoked skill whose worst case is a conversation, or a local
  git-tracked file write** sits in between: visible in `git diff`, trivially
  reversible, no one but the current user is affected either way.

That last category was hiding inside ADR-0005's single "router skills"
bucket. Auditing all 13 then-manual skills by what they actually do if
triggered wrong:

- `ask-matt` — pure routing, asks a question, no side effects.
- `grill-me` / `grill-with-docs` — interview-driven; `grill-with-docs`
  writes ADRs/glossary entries, but locally, git-tracked, reversible.
- `teach` — writes to a local teaching-workspace directory (lessons,
  learning records), same local/reversible shape.
- `writing-great-skills` — pure reference, no side effects.
- `triage` and `wayfinder` were initially proposed for this tier too, but
  re-reading their bodies showed both write to the **external issue
  tracker** (triage moves issues through tracker state; wayfinder creates a
  `wayfinder:map` issue plus child ticket issues) — that's shared, external
  state, not a local diff. Both stay in the high-consequence bucket.
- `handoff`, `setup-project-memory`, `setup-matt-pocock-skills`, `to-spec`,
  `to-tickets`, `implement`, `improve-codebase-architecture` were not
  re-examined in detail here — they were already understood to run
  installers, write across a repo, or touch external trackers, matching
  ADR-0005's original reasoning without needing a recheck.

## Decision

Flip `disable-model-invocation` off (remove the line) for exactly five
skills — `grill-me`, `grill-with-docs`, `teach`, `writing-great-skills`,
`ask-matt` — whose worst-case wrong-trigger outcome is a conversation or a
local, git-tracked file write.

Leave every other previously-manual skill untouched, including `triage` and
`wayfinder`, which were considered and rejected for this tier specifically
because they write to the external issue tracker.

**Mechanism**: record each edit in `vendor-skills.json`'s existing
`known_local_edits[]` array (already used by `ask-matt` for an unrelated
edit) rather than the heavier `vendor-cache/` fork pattern from ADR-0001.
This is a single-field diff per skill, not a substantial rewrite — the fork
pattern exists for the latter (see `two-axis-code-review`, ADR-0001's only
current fork). `known_local_edits` already does the right thing for this
shape of change: `tools/update_vendor_skills.py`'s drift check classifies an
edited file as *known* drift (not *new* drift) as long as its blessed
`local_sha` still matches; when a future `--apply` re-vendors the skill and
overwrites the file, the tool's existing "reapply ritual" reminder is what
resurfaces the need to redo the one-line removal and re-`--bless`.

No change to `hooks/skill-catalog-health/` — its routing index is generated
at runtime from each skill's frontmatter, so it reflects the new
model-invocable status automatically.

## Alternatives rejected

- **Flip all 13 (override ADR-0005 wholesale)** — rejected; would reopen the
  actual load-bearing part of ADR-0005's reasoning (unprompted external-state
  writes), not just the part that turned out to be overbroad.
- **Full `vendor-cache/` fork pattern per skill** — rejected as
  disproportionate for a one-line frontmatter removal; `known_local_edits`
  already exists for exactly this case and is used elsewhere in the same
  file.
- **Include `triage`/`wayfinder` in the flipped tier** — initially proposed,
  rejected on closer reading of their bodies: both write to the external
  issue tracker, matching the exact risk ADR-0005 was written to guard
  against.

## Consequences

- `grill-me`, `grill-with-docs`, `teach`, `writing-great-skills`, `ask-matt`
  can now be reached by the model without the user typing the slash command,
  closing the specific gap this ADR was written to close (planning/
  stress-testing and routing skills that should be reachable ambiently).
- `docs/adr/0005-skill-routing-and-drift-detection.md` is amended with a
  one-line status note pointing here; its body and reasoning for the
  remaining manual-only skills are otherwise unchanged and still authoritative.
- New maintenance surface: after any future `--apply` re-vendors one of
  these five skills, the removed `disable-model-invocation` line must be
  reapplied and re-`--bless`ed, same as any other `known_local_edits` entry.
  Real but pre-existing risk — see `ask-matt`'s prior entry for precedent.

## Revision 1 (2026-11-14): the rule rates impact and trigger breadth

Tickets: tools #48 (this revision and the auditor change), #50 (applies
it). Ben's rulings are on #48.

**What was wrong.** The Context above sorts a wrong trigger into
"conversation or local git-tracked write" (low) and "external shared
state" (high). Two gaps:

- "Local" ran two places together: this repo's tracked files, which this
  repo's review sees, and the folder a session happens to run in, in any
  repo, which no review here sees. `teach` writes seven files and folders
  into the second.
- It judged impact only. How often a skill fires by mistake depends on how
  broad its description is. `teach`'s ("Teach the user a new skill or
  concept") matches nearly any request to explain something.

**The rule now.** Judge a wrong trigger from the skill's whole folder, not
only `SKILL.md`:

1. **Where its writes land.** None (conversation, reading, routing): low
   impact. This repo's git-tracked files only: low (seen in `git diff`,
   undone there). The folder the skill runs from, in any repo, or anywhere
   outside this repo: medium. Shared external state (an issue tracker, an
   installer, a network write): high.
2. **How it is undone.** A write that can't be undone (overwriting or
   deleting existing files, a push) is high impact wherever it lands.
3. **How broad its trigger is.** Narrow: it fires on an explicit phrase or
   command. Broad: it matches common requests that don't mean this skill.

The model may start a skill when its impact is low, or medium with a
narrow trigger. Otherwise it keeps `disable-model-invocation: true`.
Adding the flag is a decision under this rule as well as removing it
(#49, #50), and goes through the same `skill-safety-auditor` gate.

**Where the rule lives.** This revision is the source.
`.claude/agents/skill-safety-auditor.md` carries a working copy and
defers to this revision where the two differ.

**The five skills under the rule** (re-audit in #48's PR):

| Skill | Impact | Trigger | Verdict |
|---|---|---|---|
| `teach` | medium: writes into the folder it runs from | broad | manual (#50) |
| `grill-with-docs` | medium: through `domain-modeling`, creates and edits `GLOSSARY.md` and `docs/adr/` in whatever repo it runs in | broad ("sharpen a plan or design") | manual (#50) |
| `grill-me` | low: conversation only | broad | model may start it |
| `writing-great-skills` | low: reference only | narrow | model may start it |
| `ask-matt` | low: routing and reading only | broad | model may start it |

The Decision above stands for `grill-me`, `writing-great-skills` and
`ask-matt`. #50 restores the flag on `teach` and `grill-with-docs` and
updates their `known_local_edits` entries. The other model-invocable
skills, `domain-modeling` first (it makes the same unconfirmed glossary
edits), are audited under this rule in #176.

## Revision 2 (2026-11-23): #50 is still open

Ticket: tools #248 (ADR hygiene). The text of Revision 1 above, "#50
restores the flag on `teach` and `grill-with-docs`", reads as done. It is
not: #50 is still open, so as of this date the flag is not yet restored on
those two skills. The rule in Revision 1 is unchanged; only the state of
its application is corrected here.

## Revision 3 (2026-12-27): `writing-great-skills` is `writing-for-agents`

Ticket: tools #51. Upstream renamed `writing-great-skills` to
`writing-for-agents`, and this repository's copy follows. The table of
Revision 1 and the text above name the old skill, and stay as history. The
new skill's trigger is wider: "Use when creating or editing skills, or
modifying AGENTS.md or CLAUDE.md". Its rating under this rule is not carried
over from the row for the old name. `skill-safety-auditor` judged it on
2026-12-27 (tools #51, issuecomment-8125100275): low impact, broad trigger,
the model may start it, a judgment call.

## Revision 4 (2026-12-28): a named real harm makes a skill manual

Tickets: tools #176 (the audit of 18 skills and the owner's answers), #50
(closed into it). The audit's table is #176 issuecomment-8165161240, the
owner's answer issuecomment-8165390390.

**What was wrong.** Revision 1 makes every skill of medium impact with a
broad trigger manual. On 2026-12-26 the owner set another measure (#50
issuecomment-8099214117): skills are used naturally in our own work, and a
skill becomes manual only when a wrong start would do real harm. Under
Revision 1, five of the 18 skills would have become manual. Over three months
sessions started two of the five 17 times and the other three not once, and no
wrong start is known.

**The rule now.** The three questions of Revision 1 stay as the way to read
a skill: where a wrong start writes, how that is undone, and how broad the
trigger is. The verdict no longer follows from the rating. The model may
start a skill unless a wrong start does a **real harm**: one of these three,
before the user could say no.

1. **A write that can't be undone:** a push, or a file deleted or replaced as
   a whole whose old text git does not hold. A new file can be undone, and so
   can an edit. An edit of lines that were never committed is the one gap,
   and it is accepted: every session that edits a file has it.
2. **A write that other people see:** an issue tracker, an outside service.
3. **An installer, or a program from the internet** that is run: a package,
   a git hook, a scheduled task. An installer stays a reason for manual, as
   in Revision 1, also when it is already on the disk.

A manual verdict names its harm, with the file and the line. A skill of
medium impact with a broad trigger and no such harm may start; the audit
names what a wrong start costs. A new skill is judged by the same measure. A
skill that is manual today, or that its upstream ships as manual, keeps its
flag until the owner decides to take it off, after an audit by this rule.

**The 18 skills of the audit** may all be started by the model, as before.
No flag changed.

| Skill | What the verdict rests on |
|---|---|
| `domain-modeling`, `grill-with-docs` | a wrong start edits `GLOSSARY.md` or adds a record under `docs/adr/`, in any repository: git holds the old text once it is committed |
| `diagnosing-bugs` | it edits source and tests, which whoever reports a bug wants anyway |
| `prototype` | its commit to a branch and its comment on a ticket come at the end, after the user has the answer |
| `articulate`, `evaluate`, `fortify`, `investigate`, `journey` | the local note at the top of each `SKILL.md`: a run nobody asked for writes nothing, and no existing file is overwritten. Without the note an earlier file on the same subject can be replaced (harm 1), and `journey` can write to Figma (harm 2): the verdict is then manual |
| `microsoft-docs` | the known limit below |
| `codebase-design`, `frontend-design`, `grilling`, `ponytail`, `read-the-damn-docs`, `subagent-audit`, `tdd`, `tools-code-review` | no harm of the three was found |

**A known limit: `microsoft-docs`.** Where the Microsoft Learn connector is
missing, the skill tells the model to run `npx @microsoft/learn-cli`, or to
install it, and does not say to ask first. That is harm 3, and the owner
accepts it: the package is Microsoft's own, it reads public documentation, the
connector is there on the owner's machine, and no session started the skill in
three months. A local edit was weighed and left out: it would have to be put
back after every update of the skill, and it would not reach a copy of the
skill in the owner's Claude account.

**What this corrects above.**

- `grill-with-docs` is not manual. The row "manual (#50)" in Revision 1 was
  never built, and it no longer holds.
- #50 closed on 2026-12-26 into #176 and restored no flag. Revision 2 says
  that it is open.
- `teach` and `ask-matt` left the catalog on 2026-12-28 (#585).
- `grill-me` and `writing-for-agents` keep their verdicts of #48 and #51.

**Not judged here:** the four skills that are manual today,
`improve-codebase-architecture`, `semantic-model-authoring`,
`setup-matt-pocock-skills` and `wayfinder`. They stay manual.

**Not tested:** whether the flag also stops one skill from calling another.
[Anthropic's documentation](https://code.claude.com/docs/en/skills) says that
Claude can't start a skill with the flag on its own. So a flag on
`domain-modeling` or `prototype` would most likely break a step of
`grill-with-docs` and `wayfinder`. Whoever restores a flag tests that first.
