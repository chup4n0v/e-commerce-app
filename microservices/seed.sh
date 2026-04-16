#!/usr/bin/env bash
# Seed all microservices databases.
# Must be run from the microservices/ directory with the stack already up.
#
# Usage:
#   ./seed.sh           # seed (skip existing records)
#   ./seed.sh --clear   # wipe then re-seed
#
# Order matters: products before inventory, users before carts/orders/payments/notifications.

set -euo pipefail

ARGS="${@}"

run_seed() {
  local service="$1"
  echo ""
  echo "──────────────────────────────────────────"
  echo "  Seeding $service…"
  echo "──────────────────────────────────────────"
  docker compose exec "$service" python manage.py seed_data $ARGS
}

# 1. Independent services first
run_seed user_service
run_seed product_service

# 2. Depends on products
run_seed inventory_service

# 3. Depends on users + products
run_seed cart_service

# 4. Depends on users + products
run_seed order_service

# 5. Depends on orders
run_seed payment_service

# 6. Depends on users
run_seed notification_service

echo ""
echo "==> All microservices seeded successfully."
