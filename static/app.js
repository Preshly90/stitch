// Stitch lab frontend — plain JS, no build step.
const $ = (id) => document.getElementById(id);
const sourceEl = $("source");
let selectedSample = null;
let samples = {};

async function api(path, body) {
  const res = await fetch(path, {
    method: body ? "POST" : "GET",
    headers: { "Content-Type": "application/json" },
    body: body ? JSON.stringify(body) : undefined,
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error || ("HTTP " + res.status));
  return data;
}

function esc(s) {
  return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");
}

function balanceCard(label, before, after, unit) {
  const max = Math.max(before, after, 0.0001);
  const pct = Math.round((after / max) * 100);
  const cls = after < before ? "lost" : "";
  return `<div class="balance"><div class="lbl">${esc(label)}</div>
    <div class="num">${after.toFixed(2)} ${unit}</div>
    <div class="lbl">before: ${before.toFixed(2)} ${unit}</div>
    <div class="bar"><div class="${cls}" style="width:${pct}%"></div></div></div>`;
}

// -- samples ---------------------------------------------------------
async function loadSamples() {
  const data = await api("/api/samples");
  data.samples.forEach((s) => { samples[s.id] = s; });
  selectSample("vault");
  const health = await api("/api/health").catch(() => null);
  $("chain-status").textContent = health && health.sanvil_up
    ? "● local chain reachable (" + health.url + ")"
    : "○ local chain not running — it starts on demand when you run an exploit";
}

function selectSample(id) {
  selectedSample = id;
  document.querySelectorAll(".sample-btn").forEach((b) =>
    b.classList.toggle("active", b.dataset.sample === id));
  const s = samples[id];
  if (s) {
    sourceEl.value = s.source;
    $("sample-blurb").textContent = s.blurb;
  }
  $("findings").innerHTML = '<p class="muted">No audit run yet.</p>';
  $("exploit-result").innerHTML = "";
  $("fix-result").innerHTML = "";
  $("refix-result").innerHTML = "";
  $("refix-row").hidden = true;
}
document.querySelectorAll(".sample-btn").forEach((b) =>
  b.addEventListener("click", () => selectSample(b.dataset.sample)));

// -- audit -----------------------------------------------------------
$("btn-audit").addEventListener("click", async () => {
  const btn = $("btn-audit");
  btn.disabled = true;
  $("audit-status").textContent = "Auditing…";
  try {
    const data = await api("/api/audit", { source: sourceEl.value });
    $("audit-status").textContent =
      `${data.findings.length} finding(s) — ${data.counts.High || 0} High, ${data.counts.Medium || 0} Medium`;
    if (!data.findings.length) {
      $("findings").innerHTML =
        "<p>✅ None of the 6 checked patterns found. (That is not a proof of safety.)</p>";
      return;
    }
    $("findings").innerHTML = data.findings.map((f) => `
      <div class="finding ${esc(f.severity)}">
        <span class="sev ${esc(f.severity)}">${esc(f.severity)}</span>
        <strong>${esc(f.title)}</strong> — line ${f.line}
        <code>${esc(f.code)}</code>
        <div>${esc(f.detail)}</div>
        <div class="muted">${esc(f.about)}</div>
      </div>`).join("");
  } catch (e) {
    $("audit-status").textContent = "Audit failed: " + e.message;
  } finally { btn.disabled = false; }
});

// -- exploit ---------------------------------------------------------
function renderExploit(r, fixedRun) {
  if (r.error) return `<p>❌ ${esc(r.error)}</p><p class="muted">${esc(r.hint || "")}</p>`;
  const vaultBefore = r.vault_balance_before_eth ?? r.pot_before_eth;
  const vaultAfter = r.vault_balance_after_eth ?? r.pot_after_eth;
  const attBefore = r.attacker_balance_before_eth;
  const attAfter = r.attacker_balance_after_eth;
  const verdict = r.drained
    ? `<div class="verdict drained">💥 DRAINED — the exploit took everything.</div>`
    : `<div class="verdict blocked">🛡️ BLOCKED — the exploit failed, funds stayed put.</div>`;
  const label = r.scenario === "vault-reentrancy" ? "Vault balance" : "Pot balance";
  return verdict + `<div class="balances">
      ${balanceCard(label, vaultBefore, vaultAfter, "ETH")}
      ${balanceCard("Attacker balance", attBefore, attAfter, "ETH")}
    </div>
    <p class="txs">vault/target: ${esc(r.vault || r.target)}<br>
    attacker: ${esc(r.attacker)}<br>
    attack tx: ${esc(r.attack_tx || r.trick_tx || "—")} (status ${r.attack_status ?? r.trick_status})<br>
    chain: local sanvil, chain 31337 — test ETH only.</p>`;
}

$("btn-exploit").addEventListener("click", async () => {
  if (!selectedSample) return;
  const btn = $("btn-exploit");
  btn.disabled = true;
  $("exploit-status").textContent = "Deploying to local chain and running the attacker…";
  try {
    const r = await api("/api/exploit", { sample: selectedSample, fixed: false });
    $("exploit-result").innerHTML = renderExploit(r, false);
    $("exploit-status").textContent = r.drained
      ? "Exploit succeeded — the vault is empty."
      : "Exploit did not drain anything.";
  } catch (e) {
    $("exploit-result").innerHTML = `<p>❌ ${esc(e.message)}</p>`;
    $("exploit-status").textContent = "";
  } finally { btn.disabled = false; }
});

// -- fix -------------------------------------------------------------
$("btn-fix").addEventListener("click", async () => {
  const btn = $("btn-fix");
  btn.disabled = true;
  $("fix-status").textContent = "Patching…";
  try {
    const r = await api("/api/fix", { source: sourceEl.value });
    $("fix-status").textContent = r.changed
      ? "Patched: " + (r.applied.join(", ") || "see diff")
      : "No automatic patch applies to this contract.";
    const diffHtml = esc(r.diff).split("\n").map((l) =>
      l.startsWith("+") && !l.startsWith("+++") ? `<span class="add">${l}</span>`
      : l.startsWith("-") && !l.startsWith("---") ? `<span class="del">${l}</span>` : l
    ).join("\n");
    $("fix-result").innerHTML = `
      <p><strong>Applied patches:</strong> ${r.applied.length ? esc(r.applied.join(", ")) : "none"}</p>
      ${r.unpatched.map((u) => `<p class="muted">⚠️ ${esc(u.type)} — not auto-patched: ${esc(u.guidance)}</p>`).join("")}
      <pre class="diff">${diffHtml}</pre>`;
    $("refix-row").hidden = !r.changed;
  } catch (e) {
    $("fix-status").textContent = "Fix failed: " + e.message;
  } finally { btn.disabled = false; }
});

$("btn-refix").addEventListener("click", async () => {
  if (!selectedSample) return;
  const btn = $("btn-refix");
  btn.disabled = true;
  $("refix-status").textContent = "Deploying the fixed contract and re-running the same attack…";
  try {
    const r = await api("/api/exploit", { sample: selectedSample, fixed: true });
    $("refix-result").innerHTML = renderExploit(r, true);
    $("refix-status").textContent = r.drained
      ? "Still drains — the patch did not hold."
      : "Patch holds — same attack, funds safe.";
  } catch (e) {
    $("refix-result").innerHTML = `<p>❌ ${esc(e.message)}</p>`;
    $("refix-status").textContent = "";
  } finally { btn.disabled = false; }
});

loadSamples();
