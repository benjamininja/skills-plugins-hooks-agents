# A ticket and a brief

A planner reads this file before it writes or changes a ticket or a brief
or sets a tier, and a manager before a dispatch. The tiers, who sets one
and what a ticket with none may do are in `SKILL.md`, "Tiers". A gap
ticket's parts are there too, under "The planner".

## What a brief names

A brief names its tier, its done condition and its proof command. A low
brief also names the files. A medium brief names the question, where to
start and the shape of the answer. Each proof command is one a builder may
run under the builders' settings file, or the brief says the manager runs
it at re-proof. A brief names its `Profile:`, or `none`, and for `probe`
it also names its hosts, as the template does. A brief names its `venv:`
line (`light`, `full` or `no`). A brief whose work changes the project's
list of packages (`requirements.txt` or the file the project rules file
names for it) always says `venv: full`: a light environment reads the main
checkout's packages, so it can't prove a change to them. A brief has its
`Heavy:` line, which `SKILL.md`, "A brief", explains. A brief holds no
double quote. Template: `templates/brief.md` in this plugin.

**A changed ticket ends its go.** When what the owner would see, or the
done condition, changes after the owner's go, the planner who changes it
says on the ticket that the go has ended, and the go is asked again.

What the builder can do limits what a brief may ask, so whoever writes one
knows these three:

- each command in it has a form of "Command forms a builder's mode lets
  through" in `references/builder.md`;
- a builder writes no file under `.claude/` (the same file, "A builder's
  state"), so a change there is no builder's work;
- a `Review: two` line on the ticket asks for two review passes
  (`references/code-review.md`, "Two passes").

## Hosts and profiles

- A planner who names hosts in a brief checks their `robots.txt` first
  where it can, and leaves out a host that disallows a Claude or Anthropic
  agent ("Reading the web" in `references/builder.md` names them).
- Before a `Profile: probe` or a `Profile: oneshot` line goes on a ticket,
  and before such a ticket is dispatched, read "Probe scripts" or
  "One-shot scripts" in `references/builder.md`.
