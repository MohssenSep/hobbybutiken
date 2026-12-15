const API = "/api";
const state = { token: localStorage.getItem("hobby_token"), user: null, products: [], basket: new Map(), authMode: "login" };

const $ = (selector) => document.querySelector(selector);

async function api(path, options = {}) {
  const headers = { "Content-Type": "application/json", ...(options.headers || {}) };
  if (state.token) headers.Authorization = `Bearer ${state.token}`;
  const response = await fetch(API + path, { ...options, headers });
  if (response.status === 204) return null;
  const body = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(body.detail || "Något gick fel");
  return body;
}

function showView(name) {
  document.querySelectorAll(".view").forEach((view) => view.hidden = true);
  $(`#${name}-view`).hidden = false;
  if (name === "orders") loadOrders();
  if (name === "admin") loadAdmin();
  if (name === "shop") loadProducts();
}

function toast(message) {
  const element = $("#toast");
  element.textContent = message;
  element.hidden = false;
  setTimeout(() => element.hidden = true, 2600);
}

function formatPrice(value) {
  return new Intl.NumberFormat("sv-SE", { style: "currency", currency: "SEK" }).format(value);
}

async function loadProducts() {
  try {
    state.products = await api("/products");
    $("#product-count").textContent = `${state.products.length} produkter`;
    $("#product-grid").innerHTML = state.products.map((product, index) => `
      <article class="product-card">
        <div class="product-art" aria-hidden="true">${["✿","◈","⌁"][index % 3]}</div>
        <div class="product-body">
          <h3>${escapeHtml(product.name)}</h3>
          <p>${escapeHtml(product.description)}</p>
          <div class="product-footer">
            <span class="price">${formatPrice(product.price)}</span>
            <button class="add-button" data-add="${product.id}" ${state.basket.has(product.id) ? "data-in-basket" : ""}>${state.basket.has(product.id) ? "Lägg till igen" : "Lägg i korg"}</button>
          </div>
        </div>
      </article>`).join("");
  } catch (error) {
    toast(error.message);
  }
}

function escapeHtml(value) {
  const element = document.createElement("span");
  element.textContent = value;
  return element.innerHTML;
}

function updateBasket() {
  let count = 0;
  let total = 0;
  const rows = [];
  for (const [id, quantity] of state.basket) {
    const product = state.products.find((item) => item.id === id);
    if (!product) continue;
    count += quantity;
    total += Number(product.price) * quantity;
    rows.push(`<div class="basket-item"><span>${escapeHtml(product.name)} × ${quantity}</span><strong>${formatPrice(Number(product.price) * quantity)}</strong></div>`);
  }
  $("#basket-summary").textContent = `${count} ${count === 1 ? "vara" : "varor"} i varukorgen`;
  $("#basket-items").innerHTML = rows.join("") || "<p>Din varukorg är tom.</p>";
  if (rows.length) $("#basket-items").insertAdjacentHTML("beforeend", `<p><strong>Totalt: ${formatPrice(total)}</strong></p>`);
  $("#basket").hidden = count === 0;
}

async function refreshUser() {
  if (!state.token) {
    state.user = null;
  } else {
    try { state.user = await api("/me"); }
    catch { state.token = null; localStorage.removeItem("hobby_token"); state.user = null; }
  }
  const loggedIn = Boolean(state.user);
  $("#auth-button").hidden = loggedIn;
  $("#logout-button").hidden = !loggedIn;
  $("#orders-nav").hidden = !loggedIn;
  $("#admin-nav").hidden = !loggedIn || state.user?.role !== "admin";
  if (loggedIn) $("#basket").hidden = state.basket.size === 0;
}

async function loadOrders() {
  try {
    const orders = await api("/orders");
    $("#orders-title").textContent = state.user?.role === "admin" ? "Alla beställningar" : "Mina beställningar";
    $("#order-list").innerHTML = orders.length ? orders.map((order) => `
      <article class="order-card">
        <h3>Beställning #${order.id} · ${order.status === "received" ? "Mottagen" : order.status}</h3>
        ${state.user?.role === "admin" ? `<p>Kund-ID: ${order.owner_id}</p>` : ""}
        <p>${new Date(order.created_at).toLocaleString("sv-SE")}</p>
        <ul>${order.items.map((item) => `<li>${escapeHtml(item.product_name)} × ${item.quantity} – ${formatPrice(item.unit_price * item.quantity)}</li>`).join("")}</ul>
      </article>`).join("") : "<p>Inga beställningar ännu.</p>";
  } catch (error) { toast(error.message); }
}

async function loadAdmin() {
  try {
    const products = await api("/admin/products");
    state.adminProducts = products;
    $("#admin-products").innerHTML = products.map((product) => `
    <div class="table-row">
      <strong>${escapeHtml(product.name)}</strong>
      <span>${formatPrice(product.price)}</span>
      <span>${product.active ? "Aktiv" : "Inaktiv"}</span>
      <span><button data-edit="${product.id}">Ändra</button> <button data-delete="${product.id}">Ta bort</button></span>
    </div>`).join("");
  } catch (error) { toast(error.message); }
}

document.addEventListener("click", (event) => {
  const target = event.target;
  if (target.matches("[data-view]")) showView(target.dataset.view);
  if (target.matches("[data-add]")) {
    const id = Number(target.dataset.add);
    state.basket.set(id, (state.basket.get(id) || 0) + 1);
    updateBasket();
  }
  if (target.matches("[data-delete]")) deleteProduct(Number(target.dataset.delete));
  if (target.matches("[data-edit]")) editProduct(Number(target.dataset.edit));
});

$("#basket-summary").addEventListener("click", () => {
  if (state.basket.size) $("#basket").hidden = false;
});
$("#basket-close").addEventListener("click", () => $("#basket").hidden = true);

$("#auth-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  $("#auth-message").textContent = "";
  const email = $("#auth-email").value;
  const password = $("#auth-password").value;
  try {
    if (state.authMode === "register") {
      await api("/auth/register", { method: "POST", body: JSON.stringify({ email, password }) });
      toast("Kontot skapades");
    }
    const result = await api("/auth/login", { method: "POST", body: JSON.stringify({ email, password }) });
    state.token = result.access_token;
    localStorage.setItem("hobby_token", state.token);
    await refreshUser();
    toast("Du är inloggad");
    showView("shop");
  } catch (error) {
    $("#auth-message").textContent = error.message;
  }
});

$("#login-tab").addEventListener("click", () => setAuthMode("login"));
$("#register-tab").addEventListener("click", () => setAuthMode("register"));

function setAuthMode(mode) {
  state.authMode = mode;
  $("#login-tab").classList.toggle("active", mode === "login");
  $("#register-tab").classList.toggle("active", mode === "register");
  $("#auth-title").textContent = mode === "login" ? "Logga in" : "Skapa konto";
  $("#auth-submit").textContent = mode === "login" ? "Logga in" : "Skapa konto";
  $("#auth-password").autocomplete = mode === "login" ? "current-password" : "new-password";
}

$("#logout-button").addEventListener("click", async () => {
  state.token = null;
  state.user = null;
  localStorage.removeItem("hobby_token");
  await refreshUser();
  showView("shop");
});

$("#checkout-button").addEventListener("click", async () => {
  if (!state.token) {
    showView("auth");
    toast("Logga in för att lägga beställningen");
    return;
  }
  const items = [...state.basket].map(([product_id, quantity]) => ({ product_id, quantity }));
  try {
    await api("/orders", { method: "POST", body: JSON.stringify({ items }) });
    state.basket.clear();
    updateBasket();
    toast("Tack! Din beställning är mottagen.");
    showView("orders");
  } catch (error) { toast(error.message); }
});

$("#product-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const id = $("#product-id").value;
  const payload = {
    name: $("#product-name").value,
    description: $("#product-description").value,
    price: $("#product-price").value,
    active: $("#product-active").checked,
  };
  try {
    await api(id ? `/products/${id}` : "/products", {
      method: id ? "PATCH" : "POST",
      body: JSON.stringify(payload),
    });
    resetProductForm();
    toast(id ? "Produkten uppdaterades" : "Produkten skapades");
    loadAdmin();
  } catch (error) { toast(error.message); }
});

$("#product-cancel").addEventListener("click", resetProductForm);

async function deleteProduct(id) {
  if (!confirm("Ta bort denna produkt?")) return;
  try {
    await api(`/products/${id}`, { method: "DELETE" });
    toast("Produkten togs bort");
    resetProductForm();
    loadAdmin();
  } catch (error) { toast(error.message); }
}

function editProduct(id) {
  const product = state.adminProducts?.find((item) => item.id === id);
  if (!product) return;
  $("#product-id").value = product.id;
  $("#product-name").value = product.name;
  $("#product-description").value = product.description;
  $("#product-price").value = product.price;
  $("#product-active").checked = product.active;
  $("#product-submit").textContent = "Spara ändringar";
  $("#product-cancel").hidden = false;
  $("#product-form").scrollIntoView({ behavior: "smooth" });
}

function resetProductForm() {
  $("#product-form").reset();
  $("#product-id").value = "";
  $("#product-active").checked = true;
  $("#product-submit").textContent = "Skapa produkt";
  $("#product-cancel").hidden = true;
}

refreshUser().then(loadProducts);
