async function loadAdmin() {
  const [units, orders, assignments] = await Promise.all([
    api("/units"),
    api("/orders"),
    api("/assignments"),
  ]);

  document.querySelector("#units").innerHTML = `
    <table class="table">
      <thead><tr><th>Unit</th><th>City</th><th>Status</th><th>Load</th></tr></thead>
      <tbody>
        ${units
          .map(
            (unit) => `
              <tr>
                <td>${unit.name}</td>
                <td>${unit.city}</td>
                <td>${statusPill(unit.status)}</td>
                <td>${unit.current_load}/${unit.max_daily_capacity}</td>
              </tr>
            `,
          )
          .join("")}
      </tbody>
    </table>
  `;

  document.querySelector("#orders").innerHTML = `
    <table class="table">
      <thead><tr><th>Order</th><th>City</th><th>Status</th><th>Unit</th></tr></thead>
      <tbody>
        ${orders
          .map((order) => {
            const assignment = assignments.find((item) => item.order_id === order.id);
            return `
              <tr>
                <td>#${order.id}</td>
                <td>${order.delivery_city}</td>
                <td>${statusPill(order.status)}</td>
                <td>${assignment ? `#${assignment.unit_id}` : "None"}</td>
              </tr>
            `;
          })
          .join("")}
      </tbody>
    </table>
  `;
}

document.querySelector("#refreshButton").addEventListener("click", loadAdmin);
loadAdmin().catch((error) => {
  document.querySelector("#orders").textContent = error.message;
});
