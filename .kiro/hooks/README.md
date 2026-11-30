# Hooks

Kiro agent hooks for this repo (`.kiro/hooks/`).

## audit-on-save.json

Two hooks:

1. **audit-contracts-on-save** — when a Solidity file under
   `contracts/` is saved, run the Stitch auditor on it
   (`python3 audit.py <file>`). The exploit smoke checks
   (`python3 exploit.py vault && python3 exploit.py origin`) are
   included as a manual step: they need a local sanvil and take a few
   seconds, so they run on demand rather than on every save.
2. **check-kiro-dir-on-commit** — before committing, verify the `.kiro`
   directory exists at the repo root and is not ignored. Kiroween
   disqualifies entries whose repo lacks `/.kiro`, so this is a guard
   rail, not a nicety.

## Schema note

Hook configuration formats differ between Kiro releases. The JSON here
follows the documented Kiro agent-hook shape (named hooks with a file-save
/ pre-commit trigger and run-command actions). If Kiro reports a schema
mismatch when the repo is opened, adjust the field names to the version
Kiro shows and update this file — the intent (audit on save, verify
`.kiro` on commit) stays the same.
