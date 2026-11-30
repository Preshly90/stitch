# Stitch — Requirements

Kiroween 2026, Frankenstein category. Stitch stitches three incompatible
things into one working product: a static auditor, a live exploit runner,
and an auto-fix generator.

## User stories

### 1. Paste a contract and get a real audit
- As a user, I can paste Solidity source (or pick a built-in sample) and
  click **Audit**.
- The app returns findings with type, severity, line number, the offending
  code line and a one-line explanation.
- The auditor checks at least these 6 classes:
  1. Reentrancy (external call before state update)
  2. tx.origin authentication
  3. Unprotected selfdestruct
  4. delegatecall to a user-controlled address
  5. Unchecked low-level call return value
  6. Unprotected owner-only (admin) functions
- The UI states honestly what the auditor checks. A clean result must say
  "none of the 6 patterns found", never "this contract is safe".

### 2. Run the exploit live on a local chain
- As a user, I can click **Run exploit** on a sample contract.
- The app deploys the contract to a LOCAL test chain (sanvil, chain 31337),
  funds it with test ETH, runs the attacker, and shows real balances
  before/after plus the transaction hashes.
- Vault sample: 3 victims deposit 2 ETH each (6 ETH). Attacker seeds 1 ETH
  and re-enters withdraw(). Expected: vault 6 → 0 ETH, attacker 0 → 7 ETH.
- OriginAuth sample: owner funds a 5 ETH pot. The owner is tricked into
  calling the attacker's contract. Expected: pot 5 → 0 ETH, attacker 0 → 5 ETH.
- If the local chain/toolchain is unavailable, the UI shows an honest error,
  never fake numbers.

### 3. Generate a fix and prove it holds
- As a user, I can click **Generate fix** after an audit.
- The app returns a patched contract plus a unified diff, and says which
  classes were patched (reentrancy → checks-effects-interactions +
  nonReentrant guard; tx.origin → msg.sender).
- Classes with no automatic patch get a written guidance note, not a fake patch.
- Clicking **Deploy fixed & re-run exploit** redeploys the patched contract
  and runs the SAME attack. Expected: the attack reverts and funds stay put
  (vault 6 → 6 ETH; pot 5 → 5 ETH).
- Re-auditing a patched contract returns zero findings.

## Non-functional requirements
- Python standard library only for the web app (http.server). No pip installs.
- Plain HTML/CSS/JS frontend, no build step.
- Local chain only. Never mainnet, never real funds, no paid services,
  no secrets in the repo.
- Repo root MUST contain `.kiro/` (Kiroween rules) and `.gitignore` must
  NOT ignore it.
- Public GitHub repo, MIT licence, open-source licence visible on the repo.

## Out of scope for the skeleton
- Public deployment URL for judges (needs a host that runs sanvil+sforge).
- Demo video (<3 min, YouTube).
- Kiro write-up for the Devpost submission.
- More sample contracts / more audit rules / more patch templates.
