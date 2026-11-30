#!/usr/bin/env python3
"""Stitch web app — Python standard library only (http.server).

Serves the single-page lab UI and three JSON APIs:
  GET  /api/samples        list the built-in vulnerable samples
  GET  /api/health         sanvil reachability
  POST /api/audit          {source} -> findings
  POST /api/exploit        {sample: "vault"|"origin"} -> live local-chain run
  POST /api/fix            {source} -> patched source + diff + guidance

The live exploit runs against a LOCAL sanvil chain (chain 31337) started
on demand. No mainnet, no real funds, no external services. If sanvil or
sforge is missing, the exploit endpoints return an honest error instead of
fake numbers.

Run:  PORT=8000 python3 app.py
"""

import json
import os
import sys

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

from audit import audit, summarize, RULES  # noqa: E402
from fix import fix_report  # noqa: E402
import exploit as exploit_mod  # noqa: E402

PORT = int(os.environ.get("PORT", "8000"))

SAMPLES = [
    {
        "id": "vault",
        "name": "Vault — Reentrancy",
        "file": "contracts/Vault.sol",
        "blurb": "deposit/withdraw vault. withdraw() calls out before "
                 "zeroing the balance. Three victims fund 6 ETH; the "
                 "attacker seeds 1 ETH and drains all 7.",
    },
    {
        "id": "origin",
        "name": "OriginAuth — tx.origin",
        "file": "contracts/OriginAuth.sol",
        "blurb": "withdrawAll() checks tx.origin instead of msg.sender. "
                 "The owner is tricked into calling the attacker's "
                 "contract; the 5 ETH pot pays the attacker.",
    },
]


def _load_sample(sample_id):
    for s in SAMPLES:
        if s["id"] == sample_id:
            with open(os.path.join(ROOT, s["file"])) as fh:
                return s, fh.read()
    return None, None


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):  # keep the console clean
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))

    # -- helpers ------------------------------------------------------
    def _json(self, obj, status=200):
        body = json.dumps(obj).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self):
        length = int(self.headers.get("Content-Length") or 0)
        if not length:
            return {}
        return json.loads(self.rfile.read(length).decode())

    def _static(self, path):
        # only serve files under static/ (plus index.html at /)
        if path == "/":
            path = "/index.html"
        safe = os.path.normpath(path).lstrip("/")
        if not safe.startswith("static/") and safe != "index.html":
            self.send_error(404)
            return
        full = os.path.join(ROOT, safe) if safe.startswith("static/") \
            else os.path.join(ROOT, "static", "index.html")
        if not os.path.isfile(full):
            self.send_error(404)
            return
        ctype = "text/html"
        if full.endswith(".css"):
            ctype = "text/css"
        elif full.endswith(".js"):
            ctype = "application/javascript"
        with open(full, "rb") as fh:
            body = fh.read()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    # -- routing ------------------------------------------------------
    def do_GET(self):
        if self.path == "/api/health":
            self._json({"sanvil_up": exploit_mod.Rpc().health(),
                        "url": exploit_mod.SANVIL_URL})
        elif self.path == "/api/samples":
            out = []
            for s in SAMPLES:
                _, src = _load_sample(s["id"])
                out.append({"id": s["id"], "name": s["name"],
                            "blurb": s["blurb"], "source": src})
            self._json({"samples": out})
        elif self.path == "/api/rules":
            self._json({"rules": RULES})
        else:
            self._static(self.path.split("?")[0])

    def do_POST(self):
        try:
            data = self._read_json()
        except Exception:
            self._json({"error": "invalid JSON body"}, status=400)
            return
        if self.path == "/api/audit":
            source = data.get("source", "")
            if not source.strip():
                self._json({"error": "empty contract source"}, status=400)
                return
            findings = audit(source)
            self._json({"findings": findings, "counts": summarize(findings)})
        elif self.path == "/api/exploit":
            sample = data.get("sample")
            fixed = bool(data.get("fixed"))
            if sample == "vault":
                fn = exploit_mod.run_vault
            elif sample == "origin":
                fn = exploit_mod.run_origin
            else:
                self._json({"error": "unknown sample %r" % sample}, status=400)
                return
            try:
                self._json(fn(fixed=fixed))
            except Exception as exc:  # honest error, never fake numbers
                self._json({"error": "exploit run failed: %s" % exc,
                            "hint": "Live exploits need sanvil + sforge on "
                                    "this host. See README."}, status=500)
        elif self.path == "/api/fix":
            source = data.get("source", "")
            if not source.strip():
                self._json({"error": "empty contract source"}, status=400)
                return
            self._json(fix_report(source))
        else:
            self.send_error(404)


if __name__ == "__main__":
    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    print("Stitch lab on http://127.0.0.1:%d (local chain only)" % PORT)
    print("Samples: %s" % ", ".join(s["id"] for s in SAMPLES))
    server.serve_forever()
