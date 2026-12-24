import { authFetch } from './auth.js';

const API = window.location.origin;
const select = document.getElementById("report-scan");
const button = document.getElementById("report-btn");
const output = document.getElementById("report-output");

async function loadScans() {
  const res = await authFetch(`${API}/scan-history?limit=50`);
  if (!res.ok) return;
  const { scans } = await res.json();
  const chosen = select.value;
  select.replaceChildren(...scans.map((s) => new Option(
    `#${s.scan_id} ${s.wallet_address.slice(0, 10)}… ${s.risk_level}`, s.scan_id)));
  if (scans.some((s) => String(s.scan_id) === chosen)) select.value = chosen;
  button.disabled = scans.length === 0;
}

select.addEventListener("focus", loadScans);
// Refresh the list whenever the history table changes (new or flagged scan).
new MutationObserver(loadScans).observe(document.getElementById("history-body"), { childList: true });

button.addEventListener("click", async () => {
  button.disabled = true;
  output.textContent = "Writing report…";
  try {
    const res = await authFetch(`${API}/scan/${select.value}/explain`, { method: "POST" });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Request failed");
    const sources = data.sources.map((s) => `[${s.number}] ${s.title}`).join("\n");
    output.textContent = `${data.report}\n\nNotes consulted:\n${sources}`;
  } catch (err) {
    output.textContent = err.message;
  } finally {
    button.disabled = false;
  }
});

loadScans();
