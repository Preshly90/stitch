# Stitch — Tasks

Spec-driven implementation plan. The skeleton (this repo state) covers
tasks 1–8; the rest is the road to a submittable Kiroween entry.

## Skeleton — done

- [x] 1. Repo + project layout: `app.py`, `audit.py`, `exploit.py`,
       `fix.py`, `keccak.py`, `contracts/`, `static/`, `.kiro/`
- [x] 2. Sample contracts: `Vault.sol` (reentrancy) + `AttackVault.sol`,
       `OriginAuth.sol` (tx.origin) + `AttackOrigin.sol`
- [x] 3. Pure-Python Keccak-256 with test vectors
       (empty-string hash, transfer/withdraw/deposit selectors)
- [x] 4. Auditor: 6 rules with line evidence; verified on both samples
       (Vault → reentrancy line 20; OriginAuth → tx.origin line 22);
       no false positives on either sample
- [x] 5. Exploit runner over JSON-RPC: compile via sforge, deploy, fund,
       attack, read balances; gas-estimate buffer for sanvil
- [x] 6. Auto-fix: reentrancy (CEI + nonReentrant) and tx.origin
       (msg.sender) patches + unified diff + guidance for the other 4
       classes; patched contracts re-audit clean
- [x] 7. Web app (stdlib http.server) + SPA: 4-step flow
       specimen → audit → exploit → fix → re-run
- [x] 8. End-to-end verification on this machine (all 4 scenarios):
       vault drains 6 → 0 ETH / attacker 0 → 7 ETH;
       fixed vault blocks (6 → 6 ETH, attack reverts);
       origin pot drains 5 → 0 ETH / attacker 0 → 5 ETH;
       fixed origin blocks (5 → 5 ETH, trick reverts)

## Before submission — still to do

- [ ] 9. Public deployment: host the app where judges can click it.
      The host must run sanvil + sforge, or the exploit step must move
      to an in-browser flow. Record the URL in the Devpost submission.
- [ ] 10. Demo video (<3 min, public YouTube): follow `demo-script.md`
       (audit → exploit → fix → re-run) and show the real balances.
- [ ] 11. Kiro write-up for Devpost: which Kiro apps were used, specs vs
       vibe coding, steering docs, hooks, MCP — see
       `.kiro/steering/product.md` for the honest account of what Kiro
       did and did not do here.
- [ ] 12. More samples (pick 1–2): unchecked-call vault, unprotected
       selfdestruct, delegatecall proxy. Each needs its own attacker and
       a verified drain/block pair like the first two.
- [ ] 13. More patch templates for the classes that currently only get
       guidance (unchecked-call is the easiest: wrap with require(ok)).
- [ ] 14. Hardening pass: audit the auditor — fuzz it with safe contracts
       (OpenZeppelin-style) and confirm zero false positives; document
       any it cannot handle.
- [ ] 15. Devpost submission: public GitHub repo link (with `/.kiro` at
       root and a visible MIT licence), live app URL, video, description,
       category Frankenstein, bonus categories if eligible.
