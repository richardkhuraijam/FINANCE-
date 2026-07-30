/**
 * Frontend bootstrap — health check smoke test for Phase 1–2 scaffold.
 */

async function checkHealth() {
  const valueEl = document.getElementById("health-value");
  if (!valueEl) return;

  try {
    const response = await fetch("/api/v1/health");
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const data = await response.json();
    valueEl.textContent = `${data.status} · v${data.version}`;
    valueEl.classList.add("status-card__value--ok");
  } catch (err) {
    valueEl.textContent = "Unavailable";
    valueEl.classList.add("status-card__value--error");
    console.error("Health check failed:", err);
  }
}

document.addEventListener("DOMContentLoaded", checkHealth);
