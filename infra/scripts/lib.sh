#!/usr/bin/env bash
# Shared helpers for the Fineract local lab.
# Sourced by the other scripts; not meant to be executed directly.
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
COMPOSE_FILE="$ROOT_DIR/core/fineract/docker-compose.yml"
ENV_FILE="$ROOT_DIR/.env"

if [[ -f "$ENV_FILE" ]]; then
  set -a
  # shellcheck disable=SC1090
  source "$ENV_FILE"
  set +a
fi

FINERACT_HTTPS_PORT="${FINERACT_HTTPS_PORT:-8443}"
FINERACT_TENANT_ID="${FINERACT_TENANT_ID:-default}"
FINERACT_API_USER="${FINERACT_API_USER:-mifos}"
FINERACT_API_PASSWORD="${FINERACT_API_PASSWORD:-password}"

API_BASE="https://localhost:${FINERACT_HTTPS_PORT}/fineract-provider/api/v1"
# Actuator lives one level above /api/v1; do not rely on curl normalising `..`.
API_ROOT="https://localhost:${FINERACT_HTTPS_PORT}/fineract-provider"

compose() {
  if [[ -f "$ENV_FILE" ]]; then
    docker compose -f "$COMPOSE_FILE" --env-file "$ENV_FILE" "$@"
  else
    docker compose -f "$COMPOSE_FILE" "$@"
  fi
}

# api METHOD PATH [JSON_BODY]
api() {
  local method="$1" path="$2" body="${3:-}"
  local args=(-k -sS -u "$FINERACT_API_USER:$FINERACT_API_PASSWORD"
    -H "Fineract-Platform-TenantId: $FINERACT_TENANT_ID"
    -H "Content-Type: application/json"
    -X "$method" "$API_BASE$path")
  if [[ -n "$body" ]]; then
    args+=(-d "$body")
  fi
  curl "${args[@]}"
}

# api_status METHOD PATH -> prints HTTP status code only
api_status() {
  local method="$1" path="$2"
  curl -k -s -o /dev/null -w '%{http_code}' -u "$FINERACT_API_USER:$FINERACT_API_PASSWORD" \
    -H "Fineract-Platform-TenantId: $FINERACT_TENANT_ID" \
    -X "$method" "$API_BASE$path"
}

wait_for_health() {
  local timeout="${1:-1800}" elapsed=0
  printf 'Waiting for Fineract (timeout %ss; first run applies ~600 Liquibase changelogs)' "$timeout"
  while (( elapsed < timeout )); do
    local status
    status=$(curl -k -s -o /dev/null -w '%{http_code}' --max-time 5 \
      "$API_ROOT/actuator/health" 2>/dev/null || true)
    if [[ "$status" == "200" ]]; then
      echo " -> UP (${elapsed}s)"
      return 0
    fi
    printf '.'
    sleep 10
    elapsed=$((elapsed + 10))
    (( elapsed % 120 == 0 )) && printf ' [%ss]' "$elapsed"
  done
  echo " -> TIMEOUT"
  return 1
}

require_ok() {
  local label="$1" response="$2"
  if ! grep -q '"resourceId"\|^\[\|^\{' <<<"$response"; then
    echo "FAIL: $label -> $response" >&2
    return 1
  fi
  echo "  ok: $label"
}

JSONUTIL="$ROOT_DIR/infra/scripts/jsonutil.py"
if ! command -v python3 > /dev/null 2>&1; then
  echo "python3 is required by the lab scripts (JSON parsing)" >&2
  exit 1
fi

# Top-level field extraction; fails loudly when the API did not return the id.
jget() {
  local json="$1" key="$2"
  local value
  if ! value=$(printf '%s' "$json" | python3 "$JSONUTIL" get "$key"); then
    echo "FAIL: missing '$key' in: $json" >&2
    return 1
  fi
  printf '%s' "$value"
}

# Dotted-path field extraction, e.g. jpath "$loan" summary.principalOutstanding
jpath() {
  local json="$1" path="$2"
  local value
  if ! value=$(printf '%s' "$json" | python3 "$JSONUTIL" path "$path"); then
    echo "FAIL: missing '$path' in: ${json:0:300}" >&2
    return 1
  fi
  printf '%s' "$value"
}

# Array length, transparently unwrapping Fineract's {"pageItems": [...]}.
jlen() {
  printf '%s' "$1" | python3 "$JSONUTIL" len
}

DATE_FORMAT="dd MMMM yyyy"
LOCALE="en"
today() { date -u +'%d %B %Y'; }
