"""
Locust benchmark – Microservices (localhost:80 via Nginx)

Identical scenarios to the monolith benchmark so results are comparable:
  1. browse_products   – GET /api/products/products/      → product_service
  2. view_product      – GET /api/products/products/{id}/ → product_service
  3. view_cart         – GET /api/cart/                   → cart_service
  4. add_to_cart       – POST /api/cart/items/            → cart_service
  5. full_checkout     – cart_service → order_service → payment_service

Run:
    locust -f locustfile.py --host http://localhost:80
    Then open http://localhost:8090 in your browser.
"""

import random
from locust import HttpUser, task, between

CREDENTIALS = [
    {"email": f"user{i:03d}@example.com", "password": "Test1234!"}
    for i in range(1, 101)
]

# Product IDs seeded in product_service DB (1-100).
PRODUCT_IDS = list(range(1, 101))


class MicroservicesUser(HttpUser):
    """Simulates a realistic e-commerce customer hitting the microservices stack."""

    wait_time = between(1, 3)  # seconds between tasks

    def on_start(self):
        """Login once via user_service (routed through Nginx → /api/auth/)."""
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
        """List all products from product_service."""
        self.client.get(
            "/api/products/",
            headers=self.headers,
            name="/api/products/ [list]",
        )

    @task(3)
    def view_product(self):
        """View a single product detail from product_service."""
        pid = random.choice(PRODUCT_IDS)
        self.client.get(
            f"/api/products/{pid}/",
            headers=self.headers,
            name="/api/products/{id}/ [detail]",
        )

    @task(2)
    def view_cart(self):
        """View cart from cart_service."""
        self.client.get(
            "/api/cart/",
            headers=self.headers,
            name="/api/cart/ [get]",
        )

    @task(2)
    def add_to_cart(self):
        """Add a product to cart via cart_service (calls product_service internally)."""
        pid = random.choice(PRODUCT_IDS)
        self.client.post(
            "/api/cart/items/",
            json={"product_id": pid, "quantity": 1},
            headers=self.headers,
            name="/api/cart/items/ [add]",
        )

    @task(1)
    def full_checkout(self):
        """
        Full checkout flow across 3 microservices:
          1. cart_service  – add item
          2. order_service – create order
             (internally calls: cart_service, inventory_service, notification_service)
          3. payment_service – process payment
             (internally calls: order_service, inventory_service, notification_service)

        This is the KEY scenario that highlights inter-service HTTP overhead
        vs the monolith's single-process transaction.
        """
        pid = random.choice(PRODUCT_IDS)

        # Step 1 – add item to cart (cart_service)
        self.client.post(
            "/api/cart/items/",
            json={"product_id": pid, "quantity": 1},
            headers=self.headers,
            name="/api/cart/items/ [checkout-add]",
        )

        # Step 2 – create order (order_service → 3 internal HTTP calls)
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

        # Step 3 – process payment (payment_service → 3 internal HTTP calls)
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
