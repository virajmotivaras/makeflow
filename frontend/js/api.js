const API_BASE = "http://localhost:18010";

async function api(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
    ...options,
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: "Request failed" }));
    throw new Error(error.detail || "Request failed");
  }

  return response.json();
}

function statusPill(status) {
  return `<span class="pill ${String(status).replaceAll("_", "-")}">${status}</span>`;
}

function money(value) {
  return `₹${Number(value).toLocaleString("en-IN")}`;
}
