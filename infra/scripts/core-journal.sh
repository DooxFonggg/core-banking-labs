#!/usr/bin/env bash
# Print journal entries as a Debit/Credit table plus the balance check.
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

journal=$(api GET "/journalentries?limit=500")
printf '%s' "$journal" | python3 "$JSONUTIL" journal

echo
if check=$(printf '%s' "$journal" | python3 "$JSONUTIL" journal-check); then
  read -r debit credit verdict <<< "$check"
  echo "Total DEBIT : $debit"
  echo "Total CREDIT: $credit"
  echo "Balanced    : $verdict"
else
  echo "Journal is unbalanced or missing DEBIT/CREDIT rows" >&2
  exit 1
fi
