# MANAGER: the builder manager session's state

Where the work stands, so a new session can resume from the repository
alone. Rules are in the `session-rules` skill and in
`PROJECT-RULES.md`; this file is state and holds no rule. The Current
block is rewritten whole at every save. History is git's: nothing is
stacked here (`session-rules`, `references/save.md`, "A state file holds").

## Current

### Saved

### Next

### Waiting

### In flight

Leftover worktrees (`closeout.py <main checkout> --list`, its `count of worktrees:` line, at every state-back):

### Peers

### Reads and checks due

### Decided since the last merged state PR

## Reference
