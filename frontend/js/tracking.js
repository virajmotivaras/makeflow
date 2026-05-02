async function trackOrder() {
  const orderId = document.querySelector("#orderId").value;
  if (!orderId) return;

  const container = document.querySelector("#trackingResult");
  container.textContent = "Loading...";

  try {
    const data = await api(`/orders/${orderId}`);
    const updates = data.updates.length
      ? data.updates
          .map((update) => `<li>${statusPill(update.status)} ${update.note || ""}</li>`)
          .join("")
      : "<li>No production updates yet.</li>";

    container.innerHTML = `
      <h2>Order #${data.order.id}</h2>
      <p>${statusPill(data.order.status)}</p>
      <p><strong>Customer:</strong> ${data.order.customer_name}</p>
      <p><strong>Delivery:</strong> ${data.order.delivery_address}, ${data.order.delivery_city}</p>
      <p><strong>Assigned unit:</strong> ${data.assignment ? `#${data.assignment.unit_id}` : "Not assigned yet"}</p>
      <h3>Updates</h3>
      <ul>${updates}</ul>
    `;
  } catch (error) {
    container.textContent = error.message;
  }
}

document.querySelector("#trackButton").addEventListener("click", trackOrder);

const params = new URLSearchParams(window.location.search);
if (params.get("order_id")) {
  document.querySelector("#orderId").value = params.get("order_id");
  trackOrder();
}
