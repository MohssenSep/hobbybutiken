def auth_headers(client, email="admin@example.com", password="Admin123!"):
    response = client.post("/api/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def test_public_products_and_admin_product_crud(client):
    public = client.get("/api/products")
    assert public.status_code == 200
    assert public.json()
    assert all(product["active"] for product in public.json())

    admin_headers = auth_headers(client)
    created = client.post("/api/products", headers=admin_headers, json={
        "name": "Testprodukt",
        "description": "Syntetisk testbeskrivning",
        "price": "42.50",
        "active": True,
    })
    assert created.status_code == 201
    product_id = created.json()["id"]

    updated = client.patch(f"/api/products/{product_id}", headers=admin_headers, json={"active": False})
    assert updated.status_code == 200
    assert updated.json()["active"] is False
    assert client.delete(f"/api/products/{product_id}", headers=admin_headers).status_code == 204


def test_customer_cannot_use_admin_endpoints(client, register_customer):
    headers = register_customer()
    response = client.post("/api/products", headers=headers, json={
        "name": "Förbjuden",
        "description": "Kunden får inte skapa",
        "price": "10.00",
        "active": True,
    })
    assert response.status_code == 403


def test_order_validation_and_customer_ownership(client, register_customer):
    admin_headers = auth_headers(client)
    product = client.post("/api/products", headers=admin_headers, json={
        "name": "Tråd",
        "description": "Syntetisk tråd",
        "price": "25.00",
        "active": True,
    }).json()

    customer_one = register_customer("one@example.com")
    customer_two = register_customer("two@example.com")

    created = client.post("/api/orders", headers=customer_one, json={
        "items": [{"product_id": product["id"], "quantity": 2}]
    })
    assert created.status_code == 201
    order_id = created.json()["id"]
    assert created.json()["items"][0]["unit_price"] == "25.00"

    assert client.get(f"/api/orders/{order_id}", headers=customer_one).status_code == 200
    assert client.get(f"/api/orders/{order_id}", headers=customer_two).status_code == 404
    assert len(client.get("/api/orders", headers=customer_one).json()) == 1
    assert len(client.get("/api/orders", headers=customer_two).json()) == 0

    inactive = client.patch(f"/api/products/{product['id']}", headers=admin_headers, json={"active": False})
    assert inactive.status_code == 200
    rejected = client.post("/api/orders", headers=customer_one, json={
        "items": [{"product_id": product["id"], "quantity": 1}]
    })
    assert rejected.status_code == 400


def test_admin_sees_all_orders(client, register_customer):
    admin_headers = auth_headers(client)
    product = client.post("/api/products", headers=admin_headers, json={
        "name": "Pärlor",
        "description": "Syntetiska pärlor",
        "price": "10.00",
        "active": True,
    }).json()
    customer = register_customer("buyer@example.com")
    assert client.post("/api/orders", headers=customer, json={
        "items": [{"product_id": product["id"], "quantity": 1}]
    }).status_code == 201
    assert len(client.get("/api/orders", headers=admin_headers).json()) == 1


def test_deleting_ordered_product_preserves_order_history(client, register_customer):
    admin_headers = auth_headers(client)
    product = client.post("/api/products", headers=admin_headers, json={
        "name": "Beställd produkt",
        "description": "Historiken ska finnas kvar",
        "price": "25.00",
        "active": True,
    }).json()
    customer = register_customer()
    order = client.post("/api/orders", headers=customer, json={
        "items": [{"product_id": product["id"], "quantity": 1}]
    }).json()

    deleted = client.delete(f"/api/products/{product['id']}", headers=admin_headers)

    assert deleted.status_code == 204
    history = client.get(f"/api/orders/{order['id']}", headers=customer).json()
    assert history["items"][0]["product_id"] is None
    assert history["items"][0]["product_name"] == "Beställd produkt"
    assert history["items"][0]["unit_price"] == "25.00"
