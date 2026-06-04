"""
Locust benchmark – Monolith (localhost:8000)

Scenarios (weighted tasks):
  1. browse_products   – GET /api/products/           (read-heavy, no auth)
  2. view_product      – GET /api/products/{id}/      (single product detail)
  3. view_cart         – GET /api/cart/               (authenticated read)
  4. add_to_cart       – POST /api/cart/items/        (write)
  5. full_checkout     – add to cart → create order → pay  (complex transaction)

Run:
    locust -f locustfile.py --host http://localhost:8000
    Then open http://localhost:8089 in your browser.
"""

import random
from locust import HttpUser, task, between, events

CREDENTIALS = [
    {"email": f"user{i:03d}@example.com", "password": "Test1234!"}
    for i in range(1, 101)
]

# Product IDs seeded in the DB (1-100).
PRODUCT_IDS = list(range(1, 101))


class MonolithUser(HttpUser):
    """Simulates a realistic e-commerce customer on the monolith."""

    wait_time = between(1, 3)  # seconds between tasks

    def on_start(self):
        """Login once when the virtual user starts."""
        creds = random.choice(CREDENTIALS)
        with self.client.post(
            "/api/auth/login/",
            json={"email": creds["email"], "password": creds["password"]},
            catch_response=True,
            name="/api/auth/login/",
        ) as resp:
            if resp.status_code == 200:
                token = resp.json().get("access")
                self.headers = {"Authorization": f"Bearer {token}"}
                self.email = creds["email"]
            else:
                resp.failure(f"Login failed: {resp.status_code} {resp.text}")
                self.headers = {}
                self.email = ""

    # ── Tasks ────────────────────────────────────────────────────────────────

    @task(4)
    def browse_products(self):
        """List all products – most common action."""
        self.client.get(
            "/api/products/",
            headers=self.headers,
            name="/api/products/ [list]",
        )

    @task(3)
    def view_product(self):
        """View a single product detail page."""
        pid = random.choice(PRODUCT_IDS)
        self.client.get(
            f"/api/products/{pid}/",
            headers=self.headers,
            name="/api/products/{id}/ [detail]",
        )

    @task(2)
    def view_cart(self):
        """View the current user's cart."""
        self.client.get(
            "/api/cart/",
            headers=self.headers,
            name="/api/cart/ [get]",
        )

    @task(2)
    def add_to_cart(self):
        """Add a random product to the cart."""
        pid = random.choice(PRODUCT_IDS)
        self.client.post(
            "/api/cart/items/",
            json={"product": pid, "quantity": 1},
            headers=self.headers,
            name="/api/cart/items/ [add]",
        )

    @task(1)
    def full_checkout(self):
        """
        Full checkout flow:
          1. Add product to cart
          2. Create order  (reads cart, reserves inventory, clears cart)
          3. Process payment
        """
        pid = random.choice(PRODUCT_IDS)

        # Step 1 – ensure cart has an item
        self.client.post(
            "/api/cart/items/",
            json={"product": pid, "quantity": 1},
            headers=self.headers,
            name="/api/cart/items/ [checkout-add]",
        )

        # Step 2 – create order
        with self.client.post(
            "/api/orders/create/",
            json={"shipping_address": "123 Test Street, Locust City"},
            headers=self.headers,
            catch_response=True,
            name="/api/orders/create/ [checkout]",
        ) as order_resp:
            if order_resp.status_code not in (200, 201):
                order_resp.failure(
                    f"Order creation failed: {order_resp.status_code} {order_resp.text[:200]}"
                )
                return
            order_id = order_resp.json().get("id")

        if not order_id:
            return

        # Step 3 – process payment
        self.client.post(
            "/api/payments/",
            json={
                "order_id": order_id,
                "payment_method": "credit_card",
                "amount": 1.00,
            },
            headers=self.headers,
            name="/api/payments/ [checkout]",
        )
