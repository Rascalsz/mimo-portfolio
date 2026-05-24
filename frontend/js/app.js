const API_BASE = window.location.hostname === "localhost"
  ? "http://localhost:8000/api"
  : "/api";

const $ = (sel) => document.querySelector(sel);
const $$ = (sel) => document.querySelectorAll(sel);

let riskProfile = "balanced";

// ── Risk profile toggles ───────────────────────────────────────────────
$$(".toggle").forEach((btn) => {
  btn.addEventListener("click", () => {
    $$(".toggle").forEach((b) => b.classList.remove("active"));
    btn.classList.add("active");
    riskProfile = btn.dataset.value;
  });
});

// ── Wallet analysis ────────────────────────────────────────────────────
$("#btn-analyze").addEventListener("click", async () => {
  const wallet = $("#wallet-input").value.trim();
  if (!wallet || wallet.length < 10) {
    $("#wallet-status").textContent = "⚠️ Enter a valid wallet address";
    $("#wallet-status").style.color = "#f85149";
    return;
  }
  $("#wallet-status").textContent = "⏳ Fetching portfolio…";
  $("#wallet-status").style.color = "#58a6ff";
  try {
    const res = await fetch(`${API_BASE}/portfolio/${wallet}`);
    if (!res.ok) throw new Error(await res.text());
    const data = await res.json();
    renderAllocation(data);
    $("#wallet-status").textContent = `✅ Portfolio loaded — $${formatNum(data.total_value_usd)}`;
    $("#wallet-status").style.color = "#3fb950";
  } catch (e) {
    $("#wallet-status").textContent = `❌ ${e.message}`;
    $("#wallet-status").style.color = "#f85149";
  }
});

// ── Yields ─────────────────────────────────────────────────────────────
$("#btn-yields").addEventListener("click", async () => {
  $("#yields-list").innerHTML = loader();
  try {
    const res = await fetch(`${API_BASE}/yields`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ risk_profile: riskProfile }),
    });
    if (!res.ok) throw new Error(await res.text());
    const data = await res.json();
    renderYields(data);
  } catch (e) {
    $("#yields-list").innerHTML = `<p class="status" style="color:#f85149">❌ ${e.message}</p>`;
  }
});

// ── Rebalance ──────────────────────────────────────────────────────────
$("#btn-rebalance").addEventListener("click", async () => {
  const wallet = $("#wallet-input").value.trim();
  if (!wallet) { alert("Enter a wallet first"); return; }
  $("#rebalance-plan").innerHTML = loader();
  try {
    const res = await fetch(`${API_BASE}/rebalance`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ wallet_address: wallet, risk_profile: riskProfile }),
    });
    if (!res.ok) throw new Error(await res.text());
    const data = await res.json();
    renderRebalance(data);
  } catch (e) {
    $("#rebalance-plan").innerHTML = `<p class="status" style="color:#f85149">❌ ${e.message}</p>`;
  }
});

// ── Performance ────────────────────────────────────────────────────────
$("#btn-performance").addEventListener("click", async () => {
  const wallet = $("#wallet-input").value.trim();
  if (!wallet) { alert("Enter a wallet first"); return; }
  $("#performance-report").innerHTML = loader();
  try {
    const res = await fetch(`${API_BASE}/performance`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ wallet_address: wallet }),
    });
    if (!res.ok) throw new Error(await res.text());
    const data = await res.json();
    renderPerformance(data);
  } catch (e) {
    $("#performance-report").innerHTML = `<p class="status" style="color:#f85149">❌ ${e.message}</p>`;
  }
});

// ── Token Stats ────────────────────────────────────────────────────────
$("#btn-stats").addEventListener("click", async () => {
  try {
    const res = await fetch(`${API_BASE}/stats`);
    if (!res.ok) throw new Error(await res.text());
    const data = await res.json();
    renderStats(data);
  } catch (e) {
    $("#token-stats").innerHTML = `<p class="status" style="color:#f85149">❌ ${e.message}</p>`;
  }
});

// ── Renderers ──────────────────────────────────────────────────────────
const COLORS = ["#58a6ff", "#3fb950", "#d29922", "#f0883e", "#f85149", "#bc8cff", "#39d2c0", "#ff7eb6"];

function renderAllocation(data) {
  const chart = $("#allocation-chart");
  const table = $("#allocation-table");
  chart.innerHTML = "";
  table.innerHTML = "";

  data.allocations.forEach((a, i) => {
    const bar = document.createElement("div");
    bar.className = "chart-bar";
    bar.style.height = `${Math.max(a.percentage, 4)}%`;
    bar.style.background = COLORS[i % COLORS.length];
    bar.innerHTML = `<span>${a.chain}</span>`;
    chart.appendChild(bar);
  });

  let html = '<div class="stat-grid">';
  data.allocations.forEach((a, i) => {
    html += `<div class="stat-box">
      <div class="label" style="color:${COLORS[i % COLORS.length]}">${a.chain}</div>
      <div class="value">${a.percentage}%</div>
      <div class="label">APY ~${a.apy}%</div>
    </div>`;
  });
  html += `<div class="stat-box"><div class="label">Risk Score</div><div class="value">${data.risk_score}</div></div>`;
  html += `<div class="stat-box"><div class="label">Diversification</div><div class="value">${data.diversification_score}</div></div>`;
  html += "</div>";
  table.innerHTML = html;
}

function renderYields(items) {
  if (!items.length) { $("#yields-list").innerHTML = "<p>No yields found.</p>"; return; }
  let html = "";
  items.forEach((y) => {
    const rc = y.risk_score < 0.3 ? "risk-low" : y.risk_score < 0.55 ? "risk-med" : "risk-high";
    html += `<div class="item">
      <span><span class="chain">${y.chain}</span> · ${y.protocol} — ${y.pool}</span>
      <span class="apy">${y.apy}% APY</span>
      <span class="${rc}">risk ${y.risk_score}</span>
      <span>TVL $${formatNum(y.tvl)}</span>
    </div>`;
  });
  $("#yields-list").innerHTML = html;
}

function renderRebalance(data) {
  let html = `<div class="stat-grid">
    <div class="stat-box"><div class="label">Est. Gas</div><div class="value">$${data.estimated_gas_usd}</div></div>
    <div class="stat-box"><div class="label">Expected Improvement</div><div class="value">${data.expected_improvement_pct}%</div></div>
    <div class="stat-box"><div class="label">Agents Used</div><div class="value">${data.agents_used}</div></div>
    <div class="stat-box"><div class="label">Tokens Consumed</div><div class="value">${formatNum(data.tokens_consumed)}</div></div>
  </div>`;
  if (data.trades && data.trades.length) {
    html += "<h3 style='margin:12px 0 8px;color:#8b949e'>Trade Sequence</h3>";
    data.trades.forEach((t) => {
      html += `<div class="item">
        <span>${t.from_chain} → ${t.to_chain} · ${t.asset}</span>
        <span>$${formatNum(t.amount_usd)}</span>
        <span>via ${t.route} · gas $${t.gas_usd}</span>
      </div>`;
    });
  }
  $("#rebalance-plan").innerHTML = html;
}

function renderPerformance(data) {
  let html = `<div class="stat-grid">
    <div class="stat-box"><div class="label">Total Return</div><div class="value" style="color:${data.total_return_pct >= 0 ? '#3fb950' : '#f85149'}">${data.total_return_pct}%</div></div>
    <div class="stat-box"><div class="label">Sharpe Ratio</div><div class="value">${data.sharpe_ratio}</div></div>
    <div class="stat-box"><div class="label">Max Drawdown</div><div class="value" style="color:#f85149">${data.max_drawdown_pct}%</div></div>
    <div class="stat-box"><div class="label">Best Chain</div><div class="value">${data.best_chain}</div></div>
    <div class="stat-box"><div class="label">Worst Chain</div><div class="value">${data.worst_chain}</div></div>
  </div>`;
  if (data.summary) {
    html += `<p style="margin-top:12px;font-size:0.88rem;color:#8b949e">${esc(data.summary)}</p>`;
  }
  $("#performance-report").innerHTML = html;
}

function renderStats(data) {
  let html = '<div class="stat-grid">';
  html += `<div class="stat-box"><div class="label">Today Total</div><div class="value">${formatNum(data.today_total)}</div></div>`;
  html += `<div class="stat-box"><div class="label">Daily Limit</div><div class="value">${formatNum(data.daily_limit)}</div></div>`;
  html += `<div class="stat-box"><div class="label">Remaining</div><div class="value">${formatNum(data.remaining)}</div></div>`;
  html += `<div class="stat-box"><div class="label">Utilization</div><div class="value">${data.utilization_pct}%</div></div>`;
  html += `<div class="stat-box"><div class="label">Requests</div><div class="value">${data.total_requests}</div></div>`;
  html += "</div>";
  $("#token-stats").innerHTML = html;
}

// ── Helpers ────────────────────────────────────────────────────────────
function formatNum(n) {
  return Number(n).toLocaleString("en-US", { maximumFractionDigits: 2 });
}

function loader() {
  return '<p class="status">⏳ Running multi-agent pipeline…</p>';
}

function esc(s) {
  const d = document.createElement("div");
  d.textContent = s;
  return d.innerHTML;
}
