#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

api_up() {
  [[ "$(curl -k -s -o /dev/null -w '%{http_code}' --max-time 5 \
        "$API_ROOT/actuator/health" 2>/dev/null || true)" == "200" ]]
}

port_in_use() { (exec 3<>"/dev/tcp/127.0.0.1/$1") 2>/dev/null; }

# Already running: nothing to do. Checking the API (rather than container
# names) keeps this correct when several Docker contexts are configured.
if api_up; then
  echo "==> stack already up: https://localhost:${FINERACT_HTTPS_PORT}"
  exit 0
fi

# A host port already taken is the most common first-run failure. Fail with
# actionable guidance instead of a raw Docker networking error.
check_port() {
  local port="$1" name="$2" var="$3"
  if port_in_use "$port"; then
    cat >&2 <<EOF
ERROR: host port $port ($name) is already in use by another process,
       and Fineract is not answering on $FINERACT_HTTPS_PORT.

Change it in .env (gitignored):
    $var=<free port>

Then rerun: bash infra/scripts/core-up.sh
EOF
    exit 1
  fi
}

check_port "$POSTGRES_HOST_PORT" "PostgreSQL" "POSTGRES_HOST_PORT"
check_port "$FINERACT_HTTPS_PORT" "Fineract HTTPS" "FINERACT_HTTPS_PORT"

echo "==> starting local stack ($COMPOSE_FILE)"
compose up -d

echo "==> waiting for Postgres healthcheck"
state="missing"
for _ in $(seq 1 60); do
  state=$(docker inspect --format '{{.State.Health.Status}}' banking-postgres 2>/dev/null || echo "missing")
  [[ "$state" == "healthy" ]] && break
  sleep 2
done
echo "    postgres: $state"
[[ "$state" == "healthy" ]] || { echo "ERROR: postgres did not become healthy" >&2; exit 1; }

echo "==> waiting for Fineract (first run applies ~2200 Liquibase changelogs, 10-25 min on Windows)"
wait_for_health "${FINERACT_STARTUP_TIMEOUT:-1800}"

echo "==> stack is up: https://localhost:${FINERACT_HTTPS_PORT}"
