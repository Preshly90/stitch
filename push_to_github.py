#!/usr/bin/env python3
"""Push ~/workspace/kiroween-stitch to GitHub (Preshly90/stitch) via the
Git Data API — creates the initial commit on main in one tree.

Uses ~/workspace/custom-connectors/custom.github/bin/github_api.py, which
attaches the stored token. No token value is ever read or printed.
"""

import json
import os
import subprocess
import sys

HELPER = os.path.expanduser(
    "~/workspace/custom-connectors/custom.github/bin/github_api.py")
OWNER, REPO = "Preshly90", "stitch"
ROOT = os.path.expanduser("~/workspace/kiroween-stitch")

# Files to push, relative to ROOT (excludes .bin/, out/, cache/, __pycache__).
EXCLUDE_DIRS = {".bin", "out", "cache", "__pycache__", ".git"}


def api(method, path, data=None):
    cmd = ["python3", HELPER, method, path]
    if data is not None:
        cmd += ["--data", json.dumps(data)]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    out = proc.stdout
    if proc.returncode != 0:
        raise RuntimeError("%s %s failed:\n%s\n%s"
                           % (method, path, out, proc.stderr))
    return json.loads(out)


def collect_files():
    files = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in EXCLUDE_DIRS]
        for name in sorted(filenames):
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, ROOT)
            files.append(rel)
    return sorted(files)


def main():
    files = collect_files()
    print("Files to push (%d):" % len(files))
    for f in files:
        print("  " + f)

    blobs = []
    for rel in files:
        with open(os.path.join(ROOT, rel), "rb") as fh:
            content = fh.read().decode("utf-8")
        blob = api("POST", "/repos/%s/%s/git/blobs" % (OWNER, REPO),
                   {"content": content, "encoding": "utf-8"})
        blobs.append({"path": rel, "mode": "100644",
                      "type": "blob", "sha": blob["sha"]})
        print("blob %s %s" % (rel, blob["sha"][:10]))

    tree = api("POST", "/repos/%s/%s/git/trees" % (OWNER, REPO),
               {"tree": blobs})
    print("tree:", tree["sha"])

    commit = api("POST", "/repos/%s/%s/git/commits" % (OWNER, REPO), {
        "message": "Stitch skeleton: audit, live exploit, auto-fix (Kiroween 2026, Frankenstein)\n\n"
                   "Paste a contract, watch it break, watch it heal.\n"
                   "- Pattern-based Solidity auditor (6 rules) with line evidence\n"
                   "- Live exploit runner on local sanvil: Vault drains 6 -> 0 ETH,\n"
                   "  OriginAuth pot drains 5 -> 0 ETH; fixed versions block both\n"
                   "- Template auto-fix (CEI + nonReentrant, msg.sender) + diff\n"
                   "- Python stdlib-only web app + plain HTML/CSS/JS UI\n"
                   "- .kiro specs, steering docs and agent hooks",
        "tree": tree["sha"],
        "parents": [],
    })
    print("commit:", commit["sha"])

    ref = api("POST", "/repos/%s/%s/git/refs" % (OWNER, REPO),
              {"ref": "refs/heads/main", "sha": commit["sha"]})
    print("ref:", ref["ref"], "->", ref["object"]["sha"][:12])
    print("PUSHED: https://github.com/%s/%s" % (OWNER, REPO))


if __name__ == "__main__":
    main()
