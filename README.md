# 🧵 Stitch — paste a contract, watch it break, watch it heal

**Kiroween 2026 · Frankenstein category.** A Frankenstein security lab:
an auditor, a live exploit runner and an auto-fix generator stitched into
one working app.

**Demo flow:** paste a Solidity contract (or pick a sample) → **Audit**
flags the flaw with line references → **Run exploit** deploys it to a
local test chain and drains it, showing real before/after balances →
**Generate fix** produces a patched contract → redeploy it, re-run the
same attack, and watch it fail.

## What the auditor honestly checks

A pattern-based static analyser (`audit.py`) for 6 vulnerability classes:

| # | Class | Severity |
|---|---|---|
| 1 | Reentrancy — external call before state update | High |
| 2 | tx.origin authentication | High |
| 3 | Unprotected selfdestruct | High |
| 4 | delegatecall to a non-constant address | High |
| 5 | Unchecked low-level call return value | Medium |
| 6 | Unprotected admin function | Medium |

A clean result means **"none of the 6 patterns found"** — not "this
contract is safe". This is a teaching/demo tool, not a substitute for a
real audit.

## What the auto-fix patches

- **Reentrancy** → checks-effects-interactions (state update moved before
  the external call) + a `nonReentrant` guard.
- **tx.origin** → `msg.sender` in auth checks.

The other four classes get a written guidance note, not a fake patch.

## Verified live results (local sanvil, chain 31337, test ETH only)

| Scenario | Before | After | Result |
|---|---|---|---|
| Vault (reentrancy) exploited | vault 6.00 ETH | vault 0.00 ETH, attacker 7.00 ETH | 💥 DRAINED |
| Vault fixed, same attack | vault 6.00 ETH | vault 6.00 ETH, attacker 0.00 ETH | 🛡️ BLOCKED (attack reverts) |
| OriginAuth (tx.origin) exploited | pot 5.00 ETH | pot 0.00 ETH, attacker 5.00 ETH | 💥 DRAINED |
| OriginAuth fixed, same attack | pot 5.00 ETH | pot 5.00 ETH, attacker 0.00 ETH | 🛡️ BLOCKED (trick reverts) |

Patched contracts re-audit clean (0 findings).

## Run it locally

```bash
python3 app.py            # serves http://127.0.0.1:8000
PORT=8080 python3 app.py  # or another port
```

Python 3.10+ standard library only — no pip installs, no build step.

**Live exploits need the local toolchain on the host:**

- `sanvil` (local EVM node) — auto-started on port 8545 if not running.
- `sforge` + a `solc` binary — contracts are compiled on demand.
  If your machine has `sforge` but no `solc`, run
  `bash scripts/setup-solc.sh` to download a stock solc 0.8.20 and expose
  it as `ssolc` (sforge looks for that name). On a machine with `solc`
  on PATH, the script is not needed.

If sanvil/sforge are missing, the exploit buttons return an honest error
instead of fake numbers. The auditor and the fixer work anywhere.

**CLI (no web server needed):**

```bash
python3 audit.py contracts/Vault.sol
python3 exploit.py vault            # drain it
python3 exploit.py vault --fixed    # prove the fix holds
python3 exploit.py origin [--fixed]
python3 fix.py contracts/Vault.sol  # patched source + diff
```

## Project layout

```
app.py                  web app (stdlib http.server) + JSON APIs
audit.py                pattern-based Solidity auditor (6 rules)
exploit.py              sanvil JSON-RPC driver: deploy, fund, attack
fix.py                  template patches + unified diff + guidance
keccak.py               pure-Python Keccak-256 (for function selectors)
contracts/              Vault (+AttackVault), OriginAuth (+AttackOrigin)
static/                 the single-page lab UI (plain HTML/CSS/JS)
.kiro/                  specs, steering docs, agent hooks (Kiroween req.)
demo-script.md          timed ~3-minute walkthrough for the demo video
```

## Spec-driven development

The build follows the specs in `.kiro/specs/stitch/` (requirements,
design, tasks) and the rules in `.kiro/steering/`. Open this repo in
Kiro and drive further work from those specs — see `tasks.md` for what
is still open before submission (public deployment, demo video, Kiro
write-up, more samples).

## Safety

- Local chain only. Never mainnet, never real funds.
- The sample contracts are **deliberately vulnerable**. Never deploy
  them to any real chain.
- No secrets in this repo. No paid services.

## Licence

MIT — see `LICENSE`.
