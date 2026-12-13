#!/usr/bin/env bash
# Build and restart the Plant Seeds Cook site on this machine, then check that it answers.
#
#   bash scripts/deploy.sh             fast-forward to origin/main first
#   bash scripts/deploy.sh --no-pull   deploy what is checked out (rollback, laptop test)

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${REPO_ROOT}"

if [ "${1:-}" != "--no-pull" ]; then
  git pull --ff-only origin main
fi
echo "Deploying $(git rev-parse --short HEAD)"

docker compose build --pull
docker compose up -d --remove-orphans --wait --wait-timeout 120

address="$(docker compose port web 5000)"
curl -fsS -o /dev/null "http://${address}/"
echo "OK: $(git rev-parse --short HEAD) is live on ${address}"
