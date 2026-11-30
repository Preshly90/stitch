#!/usr/bin/env python3
"""Stitch auditor — a REAL pattern-based Solidity static analyser.

Honest scope: this is a teaching/demo analyser, not a full audit. It checks
six vulnerability classes with line-level evidence:

  1. reentrancy        — external call before a state update in one function
  2. tx-origin         — tx.origin used for authentication
  3. selfdestruct      — selfdestruct without access control
  4. delegatecall      — delegatecall to a non-constant address
  5. unchecked-call    — low-level .call() whose return value is ignored
  6. unprotected-admin — admin-sounding function with no access control

It never claims to prove a contract safe. A clean result means "none of the
six patterns were found", nothing more.
"""

import re

RULES = {
    "reentrancy": {
        "title": "Reentrancy",
        "severity": "High",
        "about": "External call happens before a state update in the same "
                 "function, so a malicious receiver can re-enter and repeat "
                 "the call before its balance is zeroed.",
    },
    "tx-origin": {
        "title": "tx.origin authentication",
        "severity": "High",
        "about": "tx.origin is the original external account, not the direct "
                 "caller. Any contract the owner is tricked into calling can "
                 "pass an tx.origin check. Use msg.sender.",
    },
    "selfdestruct": {
        "title": "Unprotected selfdestruct",
        "severity": "High",
        "about": "selfdestruct() destroys the contract and sends its balance "
                 "to an address. Without access control anyone can kill it.",
    },
    "delegatecall": {
        "title": "delegatecall to non-constant address",
        "severity": "High",
        "about": "delegatecall runs foreign code in this contract's storage "
                 "context. If the target address is user-controlled, the "
                 "contract can be fully taken over.",
    },
    "unchecked-call": {
        "title": "Unchecked low-level call",
        "severity": "Medium",
        "about": "A low-level .call() return value is ignored. If the call "
                 "fails, execution continues as if it succeeded and funds "
                 "or state can be left inconsistent.",
    },
    "unprotected-admin": {
        "title": "Unprotected admin function",
        "severity": "Medium",
        "about": "A function that looks administrative (owner change, mint, "
                 "pause, upgrade, rescue) has no access control, so anyone "
                 "can call it.",
    },
}

# Admin-sounding function names (plain withdraw is a user function, not admin).
ADMIN_NAMES = re.compile(
    r"\b(setOwner|transferOwnership|renounceOwnership|mint|pause|unpause|"
    r"kill|destroy|upgrade|upgradeTo|setFee|setImplementation|rescue|sweep|"
    r"emergencyWithdraw|setAdmin|grantRole|revokeRole)\b"
)
EXTERNAL_CALL = re.compile(r"\.(call|delegatecall|transfer|send)\s*(\{|\(|$)")
STATE_WRITE = re.compile(
    r"^\s*(?:[A-Za-z_][\w\.\[\]]*\s*(?:\+=|-=|=)\s*[^=]|delete\s+\w|"
    r"\w+\s*\+\+|\w+\s*--)"
)


def _strip_comments(source):
    """Return (code_lines, kept) with full-line and trailing // comments
    removed. Block comments are blanked line-by-line (good enough for a
    demo analyser; string literals are left intact)."""
    lines = []
    in_block = False
    for raw in source.splitlines():
        line = raw
        if in_block:
            end = line.find("*/")
            if end == -1:
                lines.append("")
                continue
            line = line[end + 2:]
            in_block = False
        while True:
            start = line.find("/*")
            if start == -1:
                break
            end = line.find("*/", start + 2)
            if end == -1:
                line = line[:start]
                in_block = True
                break
            line = line[:start] + line[end + 2:]
        # strip trailing // (naive: also strips // inside strings, acceptable)
        idx = line.find("//")
        if idx != -1:
            line = line[:idx]
        lines.append(line)
    return lines


def _functions(lines):
    """Yield (name, start_line_idx, end_line_idx, body_lines) per function."""
    funcs = []
    i = 0
    while i < len(lines):
        m = re.search(r"\bfunction\s+([A-Za-z_]\w*)\s*\(", lines[i])
        if not m:
            i += 1
            continue
        name = m.group(1)
        # find opening brace
        j = i
        depth = 0
        start = None
        while j < len(lines):
            depth += lines[j].count("{") - lines[j].count("}")
            if depth > 0 and start is None:
                start = j
            if start is not None and depth == 0:
                break
            j += 1
        funcs.append((name, i, j, lines[i:j + 1]))
        i = j + 1
    return funcs


def _has_access_control(body):
    text = "\n".join(body)
    if "onlyOwner" in text or "onlyAdmin" in text or "onlyRole" in text:
        return True
    if re.search(r"require\s*\(\s*msg\.sender\s*==", text):
        return True
    if re.search(r"if\s*\(\s*msg\.sender\s*!=", text):
        return True
    return False


def audit(source):
    """Audit Solidity source. Returns a list of finding dicts."""
    lines = _strip_comments(source)
    raw_lines = source.splitlines()
    findings = []

    def add(rule, line_idx, detail):
        findings.append({
            "type": rule,
            "title": RULES[rule]["title"],
            "severity": RULES[rule]["severity"],
            "line": line_idx + 1,
            "code": raw_lines[line_idx].strip() if line_idx < len(raw_lines) else "",
            "detail": detail,
            "about": RULES[rule]["about"],
        })

    # --- tx.origin (whole file) ---
    for idx, line in enumerate(lines):
        if "tx.origin" in line:
            add("tx-origin", idx,
                "tx.origin is used here for authentication. Replace with "
                "msg.sender so only the direct caller is trusted.")

    # --- per-function rules ---
    for name, start, end, body in _functions(lines):
        # selfdestruct
        for k, line in enumerate(body):
            if "selfdestruct" in line and not _has_access_control(body):
                add("selfdestruct", start + k,
                    "selfdestruct() in a function with no access control. "
                    "Anyone can destroy this contract.")
        # delegatecall to non-constant address
        for k, line in enumerate(body):
            m = re.search(r"([\w\.\[\]]+)\.delegatecall\s*\(", line)
            if m:
                target = m.group(1)
                if not re.match(r"^(0x[0-9a-fA-F]{40}|address\(0x)", target):
                    add("delegatecall", start + k,
                        "delegatecall to '%s', which is not a hardcoded "
                        "address. If the caller controls it, the contract "
                        "can be taken over." % target)
        # unchecked low-level call
        for k, line in enumerate(body):
            if re.search(r"\.call\s*(\{|\(|\s*\()", line):
                stripped = line.strip()
                # assigned / required / returned counts as checked
                if ("=" in stripped.split(".call")[0] or
                        stripped.startswith("require(") or
                        stripped.startswith("return") or
                        re.search(r"require\s*\(.*\.call", stripped)):
                    continue
                # (bool ok, ) = x.call — the assignment is before .call
                if re.search(r"\(bool[^)]*\)\s*=\s*[^;]*\.call", stripped):
                    continue
                if re.search(r"=\s*[^;]*\.call", stripped):
                    continue
                add("unchecked-call", start + k,
                    "Low-level .call() return value is not checked. A "
                    "failed call would be silently ignored.")
        # reentrancy: external call, then a state write later in same fn
        call_idx = None
        for k, line in enumerate(body):
            if re.search(r"\.(call|transfer|send)\s*(\{|\(|$)", line):
                call_idx = k
                break
        if call_idx is not None:
            for k in range(call_idx + 1, len(body)):
                if STATE_WRITE.match(body[k]):
                    add("reentrancy", start + call_idx,
                        "External call at this line happens before the state "
                        "update on line %d. A malicious receiver can "
                        "re-enter %s() before its balance is updated."
                        % (start + k + 1, name))
                    break
        # unprotected admin function
        if ADMIN_NAMES.search(name) and not _has_access_control(body):
            add("unprotected-admin", start,
                "Function %s() looks administrative but has no access "
                "control (no onlyOwner, no msg.sender check)." % name)

    findings.sort(key=lambda f: (f["line"], f["type"]))
    return findings


def summarize(findings):
    counts = {"High": 0, "Medium": 0, "Low": 0}
    for f in findings:
        counts[f["severity"]] = counts.get(f["severity"], 0) + 1
    return counts


if __name__ == "__main__":
    import json
    import sys
    path = sys.argv[1]
    with open(path) as fh:
        src = fh.read()
    found = audit(src)
    print(json.dumps({"findings": found, "counts": summarize(found)}, indent=2))
