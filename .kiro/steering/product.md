# Steering — Product

## What Stitch is

A Frankenstein security lab for people learning smart-contract security.
You paste a contract, watch an auditor flag the flaw, watch a live attack
drain it on a local chain, then watch an auto-fix block the same attack.
The whole point is the before/after: security you can see, not a report
you have to trust.

## Who it is for

- Beginners learning why reentrancy and tx.origin are dangerous.
- Hackathon judges who want a demo that actually runs, not slides.
- Builders who want a fast "does this pattern look wrong?" check before a
  real audit.

## Product rules (non-negotiable)

1. **Local chain only.** Nothing in Stitch ever touches mainnet or real
   funds. The demo chain is a throwaway sanvil instance with faucet ETH.
2. **No fake results.** If a step cannot run live (no sanvil, no sforge,
   compile error), the UI says so. Never invent balances or findings.
3. **Honest auditor.** The auditor checks exactly 6 named pattern classes.
   The UI lists them. A clean result means "none of the 6 patterns found",
   never "this contract is safe".
4. **Honest fixer.** Two classes get real patches. The other four get a
   written guidance note. Never present guidance as a patch.
5. **Teach, don't scare.** Every finding explains the flaw in one line
   and the fix in one line. The demo script is a 3-minute story:
   break it, then heal it.

## Tone

Plain, direct, a little macabre (it's Frankenstein). No hype, no
"military-grade", no promises the code cannot keep.
