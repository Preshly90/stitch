#!/usr/bin/env python3
"""Stitch auto-fix — template-based patches for the vulnerability classes
the auditor detects.

What it can patch (source-to-source, no hand-waving):
  * reentrancy  -> checks-effects-interactions (state update moved before
                 the external call) + a simple nonReentrant guard.
  * tx-origin   -> tx.origin replaced with msg.sender in auth checks.

What it cannot patch: selfdestruct, delegatecall, unchecked calls and
unprotected admin functions get a written guidance note instead of a fake
patch. If no known pattern matches, the source is returned unchanged and
the report says so.
"""

import difflib
import re

from audit import audit

_GUARD = """
    bool private _locked;

    modifier nonReentrant() {
        require(!_locked, "reentrant call");
        _locked = true;
        _;
        _locked = false;
    }"""

_FIXED_WITHDRAW = """    function withdraw() external nonReentrant {
        uint256 amount = balances[msg.sender];
        require(amount > 0, "no balance");
        // FIX: checks-effects-interactions — update state BEFORE the call.
        balances[msg.sender] = 0;
        (bool ok, ) = msg.sender.call{value: amount}("");
        require(ok, "call failed");
    }"""

_PATCHED_VAULT_DOC = """/// @title VaultFixed — PATCHED reentrancy demo (Stitch auto-fix)
/// @notice Patched by Stitch: withdraw() now zeroes the balance BEFORE the
/// external call (checks-effects-interactions) and is guarded by
/// nonReentrant. Local test chain only.
contract VaultFixed {"""

_PATCHED_ORIGIN_DOC = """/// @title OriginAuthFixed — PATCHED tx.origin demo (Stitch auto-fix)
/// @notice Patched by Stitch: withdrawAll() now checks msg.sender instead
/// of the transaction origin, so only the direct caller is trusted. Local
/// test chain only.
contract OriginAuthFixed {"""


def _patch_reentrancy(source):
    """Apply CEI + guard to a Vault-style withdraw(). Returns (source, ok)."""
    if "function withdraw() external {" not in source:
        return source, False
    out = source
    # rename the contract so fixed/vulnerable can coexist
    out = out.replace("contract Vault {", "contract VaultFixed {", 1)
    # replace the whole NatSpec header with the patched one
    out = re.sub(r"/// @title Vault.*?contract VaultFixed \{",
                 _PATCHED_VAULT_DOC, out, count=1, flags=re.DOTALL)
    # add the guard after the balances mapping
    out = out.replace(
        "mapping(address => uint256) public balances;",
        "mapping(address => uint256) public balances;\n" + _GUARD, 1)
    # replace the whole withdraw function with the fixed version
    out = re.sub(
        r"    function withdraw\(\) external \{\n.*?\n    \}",
        _FIXED_WITHDRAW, out, count=1, flags=re.DOTALL)
    ok = "VaultFixed" in out and "nonReentrant" in out
    return out, ok


def _patch_tx_origin(source):
    """Replace tx.origin auth with msg.sender. Returns (source, ok)."""
    if "tx.origin" not in source:
        return source, False
    out = source
    out = out.replace("contract OriginAuth {",
                      "contract OriginAuthFixed {", 1)
    out = re.sub(r"/// @title OriginAuth.*?contract OriginAuthFixed \{",
                 _PATCHED_ORIGIN_DOC, out, count=1, flags=re.DOTALL)
    out = out.replace("require(tx.origin == owner, \"not owner\");",
                      "require(msg.sender == owner, \"not owner\");")
    out = out.replace("payable(tx.origin).transfer(",
                      "payable(msg.sender).transfer(")
    ok = ("msg.sender == owner" in out
          and "require(tx.origin" not in out)
    return out, ok


GUIDANCE = {
    "selfdestruct": "Add access control (e.g. onlyOwner) to the function "
                    "containing selfdestruct(), or remove selfdestruct "
                    "entirely.",
    "delegatecall": "Only delegatecall to a hardcoded, audited "
                    "implementation address. Never let user input choose "
                    "the target; consider a proxy with an immutable "
                    "implementation instead.",
    "unchecked-call": "Check the return value of every low-level call: "
                      "(bool ok, ) = target.call{value: x}(\"\"); "
                      "require(ok, \"call failed\");",
    "unprotected-admin": "Add an onlyOwner modifier (or an equivalent "
                         "msg.sender check) to the administrative function.",
}


def patched_source(source):
    """Return the patched source for the detected classes (best effort)."""
    findings = audit(source)
    types = {f["type"] for f in findings}
    out = source
    if "reentrancy" in types:
        out, _ = _patch_reentrancy(out)
    if "tx-origin" in types:
        out, _ = _patch_tx_origin(out)
    return out


def fix_report(source):
    """Full fix report: patched source, unified diff, what was applied and
    what still needs a human."""
    findings = audit(source)
    types = {f["type"] for f in findings}
    patched = patched_source(source)
    applied = []
    if "reentrancy" in types and "VaultFixed" in patched:
        applied.append("reentrancy")
    if "tx-origin" in types and "require(msg.sender == owner" in patched:
        applied.append("tx-origin")
    unpatched = []
    for t in sorted(types):
        if t not in applied:
            unpatched.append({
                "type": t,
                "guidance": GUIDANCE.get(
                    t, "Manual review needed for this finding."),
            })
    diff = "\n".join(difflib.unified_diff(
        source.splitlines(), patched.splitlines(),
        fromfile="vulnerable.sol", tofile="patched.sol", lineterm=""))
    return {
        "applied": applied,
        "patched": patched,
        "diff": diff,
        "unpatched": unpatched,
        "changed": patched != source,
    }


if __name__ == "__main__":
    import json
    import sys
    path = sys.argv[1]
    with open(path) as fh:
        src = fh.read()
    rep = fix_report(src)
    print(json.dumps({k: v for k, v in rep.items() if k != "patched"},
                     indent=2))
    print("---- patched source ----")
    print(rep["patched"])
