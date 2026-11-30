# Stitch — demo video script (~3 minutes)

Kiroween 2026, Frankenstein category. One continuous screen recording of
the app running locally. No slides. Every number on screen is real, from
the local chain.

## 0:00–0:20 — The idea (20s)

> "Stitch is a Frankenstein security lab. It bolts three things that don't
> belong together into one app: an auditor, a live exploit runner, and an
> auto-fix generator. You paste a contract, watch it break, then watch it
> heal — on a real local chain, with real balances."

Show the landing page and the honesty banner.

## 0:20–0:55 — Audit (35s)

- Click the **Vault — Reentrancy** sample. The contract loads.
- Click **Audit**.
- Point at the finding: "Reentrancy, High, line 20 — the external call
  happens before the state update on line 22. A malicious receiver can
  re-enter withdraw() before its balance is zeroed."
- Say: "The auditor checks six pattern classes and shows its work. A clean
  result would mean none of the six were found — not that the contract is
  safe."

## 0:55–1:40 — Exploit (45s)

- Click **Run exploit**.
- Narrate while it runs: "Three victims deposit 2 ETH each. The attacker
  seeds 1 ETH and re-enters withdraw()."
- Show the result: **vault 6.00 → 0.00 ETH, attacker 0.00 → 7.00 ETH.
  DRAINED.** Point at the attack transaction hash.
- Say: "That's not a simulation. The contract was deployed to a local
  chain and actually drained."

## 1:40–2:25 — Fix (45s)

- Click **Generate fix**.
- Show the diff: balance zeroed BEFORE the call, plus the nonReentrant
  guard. "Checks-effects-interactions, plus a guard."
- Click **Deploy fixed contract & re-run exploit**.
- Show the result: **vault 6.00 → 6.00 ETH, attacker 0.00 ETH. BLOCKED —
  the attack reverts.** "Same attack, same chain, funds stay put."

## 2:25–2:55 — Second specimen + close (30s)

- Switch to the **OriginAuth — tx.origin** sample. One line: "Same story,
  different flaw — the owner gets tricked into calling the attacker's
  contract and the 5 ETH pot pays the attacker. Fixed version: blocked."
- Close: "Stitch — paste a contract, watch it break, watch it heal.
  Local chain only, no real funds. Built with Kiro."

## Recording notes

- Record at 1080p, app full-screen, terminal visible only if needed.
- Keep the mouse slow; let each result sit on screen for 2–3 seconds.
- If any step fails live, re-record that segment — never fake a result.
- Total target: under 3:00. Cut the intro first if over.
