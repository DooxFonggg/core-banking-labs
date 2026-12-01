#!/usr/bin/env bash
# Health gate.
#   1. tenant header + no credentials  -> 401 (auth is enforced)
#   2. tenant header + credentials     -> 200 and at least one office
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

fail=0

noauth=$(curl -k -s -o /dev/null -w '%{http_code}' --max-time 10 \
  -H "Fineract-Platform-TenantId: $FINERACT_TENANT_ID" "$API_BASE/offices")
if [[ "$noauth" == "401" ]]; then
  echo "PASS  auth enforced on /offices (HTTP 401 without credentials)"
else
  echo "FAIL  expected 401 without credentials, got HTTP $noauth"
  fail=1
fi

body=$(api GET /offices)
status=$(api_status GET /offices)
if [[ "$status" != "200" ]]; then
  echo "FAIL  GET /offices with credentials -> HTTP $status: $body"
  fail=1
else
  count=$(jlen "$body")
  if (( count >= 1 )); then
    echo "PASS  GET /offices -> HTTP 200, $count office(s)"
    printf '%s' "$body" | python3 "$JSONUTIL" offices | sed 's/^/      /'
  else
    echo "FAIL  GET /offices returned 0 offices"
    fail=1
  fi
fi

exit "$fail"
