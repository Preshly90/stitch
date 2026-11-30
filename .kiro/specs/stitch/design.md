# Stitch — Design

## The Frankenstein stitch

Three tools that do not belong together, bolted into one app:

| Part | Technology | Job |
|---|---|---|
| Auditor | Pure-Python pattern analyser (`audit.py`) | Flags 6 vulnerability classes with line evidence |
| Exploit runner | sanvil (local EVM) + sforge (compiler) + JSON-RPC (`exploit.py`) | Deploys + attacks live, reads real balances |
| Auto-fix | Template source transforms + `difflib` (`fix.py`) | Patches reentrancy / tx.origin, shows a diff |
| Web app | Python stdlib `http.server` (`app.py`) | Serves the SPA + JSON APIs |
| Frontend | Plain HTML/CSS/JS (`static/`) | 4-step lab flow: specimen → audit → exploit → fix |

The stitch is the point: the audit output feeds the fix, the fix output
feeds a fresh deployment, and the same attacker proves the before/after.
Nothing is simulated — every number comes from the local chain.

## Data flow

```
user pastes contract
  → POST /api/audit        audit.py      → findings [{type, severity, line, code, detail}]
  → POST /api/exploit      exploit.py    → deploy + attack on sanvil → balances before/after
  → POST /api/fix          fix.py        → patched source + unified diff + guidance
  → POST /api/exploit?fixed=true         → redeploy patched + same attack → blocked
```

## Key decisions

- **Stdlib only.** The web app uses `http.server`, `urllib` and `json` so
  it runs anywhere Python 3.10+ exists, with no install step.
- **Pure-Python Keccak-256** (`keccak.py`). `hashlib.sha3_256` is the NIST
  variant and gives wrong Ethereum selectors, so the repo carries a small
  Keccak-f[1600] implementation, verified against known test vectors.
- **sforge + stock solc.** The Seismic toolchain ships `sforge` but no
  `ssolc` binary on this machine. `scripts/setup-solc.sh` downloads a
  stock solc 0.8.20 and symlinks it as `ssolc`; sforge accepts it. This
  is a local-toolchain detail only — the repo documents it in the README.
- **Gas buffer.** sanvil's `eth_estimateGas` under-estimates contract
  creation by ~20k gas. `send_tx` adds a 30% + 50k buffer; unused gas is
  not charged, so a generous limit is safe.
- **Honesty over completeness.** The auditor says exactly which 6 classes
  it checks. The fixer patches 2 classes and writes guidance for the
  other 4. The UI shows errors, never invented balances.
- **Fixed contracts are generated, not stored.** `fix.py` produces
  `VaultFixed` / `OriginAuthFixed` on demand; `exploit.py` compiles them
  in a temp foundry project so the repo stays clean.

## API surface

| Route | Method | Body | Returns |
|---|---|---|---|
| `/` | GET | — | SPA |
| `/api/samples` | GET | — | sample list with source |
| `/api/health` | GET | — | sanvil reachability |
| `/api/rules` | GET | — | the 6 audit rules |
| `/api/audit` | POST | `{source}` | findings + counts |
| `/api/exploit` | POST | `{sample, fixed}` | balances, tx hashes, drained? |
| `/api/fix` | POST | `{source}` | patched source, diff, applied, guidance |

## Local chain setup

- sanvil: `sanvil --port 8545 --chain-id 31337` (auto-started by
  `exploit.py` if not already running).
- Accounts: sanvil's unlocked faucet accounts. Owner = accounts[0],
  victims = accounts[1..3], attacker EOA = accounts[4].
- Every run deploys fresh contracts, so runs are independent and repeatable.

## Known limits (to fix before submission)

- Live exploits need sanvil + sforge on the host. A public deployment
  needs a host that provides them (or a browser-wallet flow).
- The auditor is regex/pattern based; it can miss real bugs and can
  false-positive on unusual code. It is a demo, not an audit tool.
- Only 2 sample contracts and 2 patch templates exist so far.
