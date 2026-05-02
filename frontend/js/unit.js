let units = [];
let selectedUnitId = null;
let heartbeatTimer = null;

async function loadUnits() {
  units = await api("/units");
  const select = document.querySelector("#unitSelect");
  select.innerHTML = units
    .map((unit) => `<option value="${unit.id}">${unit.name} (${unit.city})</option>`)
    .join("");
  selectedUnitId = Number(select.value);
}

async function sendHeartbeat() {
  selectedUnitId = Number(document.querySelector("#unitSelect").value);
  const unit = await api("/units/heartbeat", {
    method: "POST",
    body: JSON.stringify({ unit_id: selectedUnitId, status: "online" }),
  });
  document.querySelector("#heartbeatText").textContent = `${unit.name} is online. Last heartbeat sent now.`;
}

async function loadAssignments() {
  selectedUnitId = Number(document.querySelector("#unitSelect").value);
  const assignments = await api(`/assignments?unit_id=${selectedUnitId}`);
  const container = document.querySelector("#assignments");

  if (assignments.length === 0) {
    container.innerHTML = `<article class="card"><p class="muted">No assignments for this unit.</p></article>`;
    return;
  }

  container.innerHTML = assignments
    .map(
      (assignment) => `
        <article class="card">
          <h3>Assignment #${assignment.id}</h3>
          <p>Order #${assignment.order_id}</p>
          <p>${statusPill(assignment.status)}</p>
          <div class="row">
            <button class="success" onclick="acceptAssignment(${assignment.id})">Accept</button>
            <button class="danger" onclick="rejectAssignment(${assignment.id})">Reject</button>
          </div>
          <label>Status update</label>
          <select id="status-${assignment.order_id}">
            <option value="in_production">In production</option>
            <option value="quality_check">Quality check</option>
            <option value="packed">Packed</option>
            <option value="shipped">Shipped</option>
            <option value="delivered">Delivered</option>
          </select>
          <input id="note-${assignment.order_id}" placeholder="Optional note">
          <button class="secondary" onclick="updateOrderStatus(${assignment.order_id})">Send Update</button>
        </article>
      `,
    )
    .join("");
}

async function acceptAssignment(id) {
  await api(`/assignments/${id}/accept`, { method: "POST" });
  await loadAssignments();
}

async function rejectAssignment(id) {
  await api(`/assignments/${id}/reject`, { method: "POST" });
  await loadAssignments();
}

async function updateOrderStatus(orderId) {
  const status = document.querySelector(`#status-${orderId}`).value;
  const note = document.querySelector(`#note-${orderId}`).value;
  await api(`/orders/${orderId}/status-updates`, {
    method: "POST",
    body: JSON.stringify({ unit_id: selectedUnitId, status, note }),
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
