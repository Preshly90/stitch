# Steering — Tech

## Stack

- **Web app:** Python 3.10+ standard library only (`http.server`,
  `urllib`, `json`, `difflib`). No pip installs, no framework.
- **Frontend:** plain HTML/CSS/JS, no build step, no CDN dependencies.
- **Contracts:** Solidity 0.8.20, compiled with sforge (Seismic Foundry).
  If the machine has sforge but no `ssolc`, run
  `bash scripts/setup-solc.sh` to download a stock solc 0.8.20 and
  symlink it as `ssolc`.
- **Local chain:** sanvil (anvil fork), chain 31337, port 8545, unlocked
  faucet accounts. Started on demand by `exploit.py`.
- **Crypto:** pure-Python Keccak-256 in `keccak.py` (stdlib `hashlib`
  only has NIST SHA3, which gives wrong Ethereum selectors).

## Conventions

- One module per job: `audit.py` (analyse), `exploit.py` (run live),
  `fix.py` (patch), `keccak.py` (hashing), `app.py` (serve).
- Every module is runnable standalone (`python3 audit.py <file>`,
  `python3 exploit.py vault [--fixed]`, `python3 fix.py <file>`).
- JSON-RPC to sanvil goes through `exploit.Rpc` (urllib). No web3.py,
  no eth-abi — calldata is encoded by hand for the small call set we need.
- Contract files live in `contracts/` and are also the foundry project
  source (`foundry.toml` at the repo root, `out/` is build output).
- Generated/fixed contracts are compiled in temp dirs, never committed.
- Tests are the live scenarios: audit flags the flaw, exploit drains,
  fix blocks, re-audit is clean. If any of the four numbers move, the
  change is wrong until proven otherwise.

## What Kiro is used for in this repo

- Spec-driven development: the `.kiro/specs/stitch/` docs
  (requirements, design, tasks) are the plan the implementation follows.
- Steering: `.kiro/steering/` holds the product rules and tech
  conventions above, so future work stays consistent.
- Hooks: `.kiro/hooks/` runs the audit test suite whenever a contract
  file is saved (see `hooks/README.md`).
- The implementation itself was written in this repo; the Kiro write-up
  for Devpost must describe honestly which parts Kiro drove and which
  parts were written directly.
