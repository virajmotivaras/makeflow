let products = [];

async function loadProducts() {
  products = await api("/products");
  const productGrid = document.querySelector("#products");
  const productSelect = document.querySelector("#productId");

  productGrid.innerHTML = products
    .map(
      (product) => `
        <article class="card">
          <h3>${product.name}</h3>
          <p class="muted">${product.fabric} • ${product.product_type}</p>
          <p><strong>${money(product.price)}</strong></p>
        </article>
      `,
    )
    .join("");

  productSelect.innerHTML = products
    .map((product) => `<option value="${product.id}">${product.name}</option>`)
    .join("");
}

document.querySelector("#orderForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  const cityOption = document.querySelector("#deliveryCity").selectedOptions[0];
  const payload = {
    customer_name: document.querySelector("#customerName").value,
    customer_phone: document.querySelector("#customerPhone").value,
    delivery_address: document.querySelector("#deliveryAddress").value,
    delivery_city: cityOption.value,
    delivery_latitude: Number(cityOption.dataset.lat),
    delivery_longitude: Number(cityOption.dataset.lng),
    product_id: Number(document.querySelector("#productId").value),
    size: document.querySelector("#size").value,
    quantity: Number(document.querySelector("#quantity").value),
  };

  const result = document.querySelector("#orderResult");
  result.textContent = "Creating order...";

  try {
    const data = await api("/orders", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    const assignmentText = data.assignment
      ? `assigned to unit #${data.assignment.unit_id}`
      : "waiting for an online capable unit";
    result.innerHTML = `Order #${data.order.id} created and ${assignmentText}. <a href="tracking.html?order_id=${data.order.id}">Track it</a>`;
  } catch (error) {
    result.textContent = error.message;
  }
});

loadProducts().catch((error) => {
  document.querySelector("#products").innerHTML = `<p>${error.message}</p>`;
});
