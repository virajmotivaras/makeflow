let units = [];
let selectedUnitId = null;
let heartbeatTimer = null;

function selectedUnit() {
  selectedUnitId = Number(document.querySelector("#unitSelect").value);
  return units.find((unit) => unit.id === selectedUnitId);
}

async function productionApi(path, options = {}) {
  const unit = selectedUnit();
  if (!unit || !unit.production_public_url) {
    throw new Error("Selected unit does not have a production service URL");
  }

  const response = await fetch(`${unit.production_public_url}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
    ...options,
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: "Production request failed" }));
    throw new Error(error.detail || "Production request failed");
  }

  return response.json();
}

async function loadUnits() {
  units = await api("/units");
  const select = document.querySelector("#unitSelect");
  select.innerHTML = units
    .map((unit) => `<option value="${unit.id}">${unit.name} (${unit.city})</option>`)
    .join("");
  selectedUnitId = Number(select.value);
}

async function sendHeartbeat() {
  const unit = selectedUnit();
  await productionApi("/heartbeat", { method: "POST" });
  document.querySelector("#heartbeatText").textContent = `${unit.name} production service is online. Last heartbeat sent now.`;
}

async function loadAssignments() {
  const jobs = await productionApi("/jobs");
  const container = document.querySelector("#assignments");

  if (jobs.length === 0) {
    container.innerHTML = `<article class="card"><p class="muted">No production jobs for this unit.</p></article>`;
    return;
  }

  container.innerHTML = jobs
    .map(
      (job) => `
        <article class="card">
          <h3>${job.product_name}</h3>
          <p>Order #${job.order_id} • Assignment #${job.assignment_id}</p>
          <p>${job.customer_name} • ${job.delivery_city}</p>
          <p>Size ${job.size} • Qty ${job.quantity}</p>
          <p>${statusPill(job.status)}</p>
          <div class="row">
            <button class="success" onclick="acceptJob(${job.order_id})">Accept</button>
            <button class="danger" onclick="rejectJob(${job.order_id})">Reject</button>
          </div>
          <label>Status update</label>
          <select id="status-${job.order_id}">
            <option value="in_production">In production</option>
            <option value="quality_check">Quality check</option>
            <option value="packed">Packed</option>
            <option value="shipped">Shipped</option>
            <option value="delivered">Delivered</option>
          </select>
          <input id="note-${job.order_id}" placeholder="Optional note">
          <button class="secondary" onclick="updateOrderStatus(${job.order_id})">Send Update</button>
        </article>
      `,
    )
    .join("");
}

async function acceptJob(orderId) {
  await productionApi(`/jobs/${orderId}/accept`, { method: "POST" });
  await loadAssignments();
}

async function rejectJob(orderId) {
  await productionApi(`/jobs/${orderId}/reject`, { method: "POST" });
  await loadAssignments();
}

async function updateOrderStatus(orderId) {
  const status = document.querySelector(`#status-${orderId}`).value;
  const note = document.querySelector(`#note-${orderId}`).value;
  await productionApi(`/jobs/${orderId}/status-updates`, {
    method: "POST",
    body: JSON.stringify({ status, note }),
  });
  await loadAssignments();
}

document.querySelector("#unitSelect").addEventListener("change", loadAssignments);
document.querySelector("#heartbeatButton").addEventListener("click", async () => {
  await sendHeartbeat();
  await loadAssignments();
  clearInterval(heartbeatTimer);
  heartbeatTimer = setInterval(sendHeartbeat, 30000);
});
document.querySelector("#refreshButton").addEventListener("click", loadAssignments);

loadUnits()
  .then(loadAssignments)
  .catch((error) => {
    document.querySelector("#assignments").innerHTML = `<article class="card">${error.message}</article>`;
  });
