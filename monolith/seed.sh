#!/usr/bin/env bash
# Seed the monolith database.
# Must be run from the monolith/ directory with the stack already up.
#
# Usage:
#   ./seed.sh           # seed (skip existing records)
#   ./seed.sh --clear   # wipe then re-seed

set -euo pipefail

CONTAINER="monolith-web-1"   # adjust if your compose project name differs

echo "==> Seeding monolith (container: $CONTAINER)…"
docker compose exec web python manage.py seed_data "$@"
echo "==> Done."
