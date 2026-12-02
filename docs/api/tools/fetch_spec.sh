#!/usr/bin/env bash
# Download the OpenAPI spec Fineract serves, plus a Swagger UI screenshot.
# Idempotent: safe to re-run when the stack is healthy.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
source "$ROOT/infra/scripts/lib.sh"

OUT="$ROOT/docs/api/raw"
mkdir -p "$OUT" "$ROOT/docs/api/images/swagger"

spec="$API_ROOT/fineract.json"
printf 'fetching %s\n' "$spec"
curl -k -sS --fail "$spec" -o "$OUT/fineract.json"
python3 - "$OUT/fineract.json" <<'PY'
import json, sys
spec = json.load(open(sys.argv[1], encoding="utf-8"))
ops = sum(1 for v in spec["paths"].values() for m in v if m in ("get", "post", "put", "delete", "patch"))
print(f"  {len(spec['paths'])} paths, {ops} operations, OpenAPI {spec.get('openapi')}")
PY

echo "wrote $OUT/fineract.json"
