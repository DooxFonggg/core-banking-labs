#!/usr/bin/env bash
# Full business flow against a live Fineract instance.
#
#   GL accounts -> Client -> Savings Product -> Savings Account -> Deposit/Withdrawal
#               -> Loan Product -> Loan -> Approve -> Disburse -> Repayment
#               -> verify the GL journal entries balance (sum Dr == sum Cr)
#
# Every step asserts on an observable API response, so a broken chain fails loudly.
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

STEP=0
step() { STEP=$((STEP + 1)); printf '\n[%02d] %s\n' "$STEP" "$1"; }
die()  { echo "ERROR: $*" >&2; exit 1; }

TODAY=$(today)
SUFFIX=$(date +%s | tail -c 6)
# Fineract short names are max 4 chars and must be unique per entity type.
CODE=$(printf '%04X' $((RANDOM % 65536)))

# GL account type ids: 1=ASSET 2=LIABILITY 3=EQUITY 4=INCOME 5=EXPENSE
# Reuses an existing account with the same glCode so reruns stay clean.
gl_account() {
  local name="$1" code="$2" type="$3" existing resp
  existing=$(api GET /glaccounts | python3 "$JSONUTIL" find glCode "$code" 2>/dev/null || true)
  if [[ -n "$existing" ]]; then
    printf '%s' "$existing"
    return 0
  fi
  resp=$(api POST /glaccounts "$(cat <<JSON
{"name":"$name","glCode":"$code","type":$type,"usage":1,"manualEntriesAllowed":true}
JSON
)")
  jget "$resp" resourceId
}

echo "======================================================================"
echo " Fineract business flow — tenant=$FINERACT_TENANT_ID date=$TODAY"
echo "======================================================================"

# ---------------------------------------------------------------- preflight
step "preflight: API reachable and authenticated"
[[ "$(api_status GET /offices)" == "200" ]] || die "GET /offices failed — stack not ready?"
echo "  ok: HTTP 200"

# --------------------------------------------------------- chart of accounts
step "create GL accounts (Chart of Accounts)"
GL_CASH=$(gl_account "1001 Cash at Vault" "1001" 1)
GL_LOAN=$(gl_account "1101 Loan Portfolio" "1101" 1)
GL_SAVINGS=$(gl_account "2001 Customer Savings Control" "2001" 2)
GL_INTEREST_INC=$(gl_account "4001 Interest Income" "4001" 4)
GL_INTEREST_EXP=$(gl_account "5001 Interest Expense" "5001" 5)
echo "  cash=$GL_CASH loan=$GL_LOAN savings=$GL_SAVINGS income=$GL_INTEREST_INC expense=$GL_INTEREST_EXP"

# ------------------------------------------------------------------- clients
step "create client 'Lab Customer A'"
resp=$(api POST /clients "$(cat <<JSON
{"officeId":1,"legalFormId":1,"firstname":"Lab","lastname":"Customer A $SUFFIX",
 "active":true,"activationDate":"$TODAY","dateFormat":"$DATE_FORMAT","locale":"$LOCALE"}
JSON
)")
client_a=$(jget "$resp" resourceId)
echo "  clientId=$client_a"

step "create client 'Lab Customer B'"
resp=$(api POST /clients "$(cat <<JSON
{"officeId":1,"legalFormId":1,"firstname":"Lab","lastname":"Customer B $SUFFIX",
 "active":true,"activationDate":"$TODAY","dateFormat":"$DATE_FORMAT","locale":"$LOCALE"}
JSON
)")
client_b=$(jget "$resp" resourceId)
echo "  clientId=$client_b"

# ---------------------------------------------------------- savings product
step "create savings product 'Lab Savings' (accountingRule=2, cash based)"
resp=$(api POST /savingsproducts "$(cat <<JSON
{"name":"Lab Savings $SUFFIX","shortName":"SV${CODE:0:2}","description":"Lesson 03 lab",
 "currencyCode":"USD","digitsAfterDecimal":2,"inMultiplesOf":0,
 "nominalAnnualInterestRate":5.0,"interestCompoundingPeriodType":1,
 "interestPostingPeriodType":4,"interestCalculationType":1,
 "interestCalculationDaysInYearType":365,
 "minRequiredOpeningBalance":0,"withdrawalFeeForTransfers":false,
 "allowOverdraft":false,"enforceMinRequiredBalance":false,
 "accountingRule":2,
 "savingsReferenceAccountId":$GL_CASH,
 "savingsControlAccountId":$GL_SAVINGS,
 "interestOnSavingsAccountId":$GL_INTEREST_EXP,
 "incomeFromFeeAccountId":$GL_INTEREST_INC,
 "writeOffAccountId":$GL_INTEREST_EXP,
 "incomeFromPenaltyAccountId":$GL_INTEREST_INC,
 "incomeFromInterestId":$GL_INTEREST_INC,
 "overdraftPortfolioControlId":$GL_LOAN,
 "transfersInSuspenseAccountId":$GL_SAVINGS,
 "paymentChannelToFundSourceMappings":[{"paymentTypeId":1,"fundSourceAccountId":$GL_CASH}],
 "locale":"$LOCALE"}
JSON
)")
savings_product=$(jget "$resp" resourceId)
echo "  savingsProductId=$savings_product"

step "create & activate savings account for client A"
resp=$(api POST /savingsaccounts "$(cat <<JSON
{"clientId":$client_a,"productId":$savings_product,"locale":"$LOCALE",
 "dateFormat":"$DATE_FORMAT","submittedOnDate":"$TODAY"}
JSON
)")
savings_account=$(jget "$resp" resourceId)
api POST "/savingsaccounts/$savings_account?command=approve" "$(cat <<JSON
{"approvedOnDate":"$TODAY","dateFormat":"$DATE_FORMAT","locale":"$LOCALE"}
JSON
)" > /dev/null
api POST "/savingsaccounts/$savings_account?command=activate" "$(cat <<JSON
{"activatedOnDate":"$TODAY","dateFormat":"$DATE_FORMAT","locale":"$LOCALE"}
JSON
)" > /dev/null
echo "  savingsAccountId=$savings_account (approved + activated)"

# --------------------------------------------------------- deposit/withdraw
step "deposit 1,000 into savings account"
resp=$(api POST "/savingsaccounts/$savings_account/transactions?command=deposit" "$(cat <<JSON
{"transactionDate":"$TODAY","transactionAmount":1000.00,
 "paymentTypeId":1,"locale":"$LOCALE","dateFormat":"$DATE_FORMAT"}
JSON
)")
echo "  deposit transactionId=$(jget "$resp" resourceId)"

step "withdraw 200 from savings account"
resp=$(api POST "/savingsaccounts/$savings_account/transactions?command=withdrawal" "$(cat <<JSON
{"transactionDate":"$TODAY","transactionAmount":200.00,
 "paymentTypeId":1,"locale":"$LOCALE","dateFormat":"$DATE_FORMAT"}
JSON
)")
echo "  withdrawal transactionId=$(jget "$resp" resourceId)"

step "verify savings balance == 800"
acct=$(api GET "/savingsaccounts/$savings_account")
balance=$(jpath "$acct" summary.accountBalance)
echo "  accountBalance=$balance"
awk -v b="$balance" 'BEGIN { exit !(b == 800) }' \
  || die "expected savings balance 800, got $balance"

# ------------------------------------------------------------- loan product
step "create loan product 'Lab Loan 12%/yr' (accountingRule=2, cash based)"
resp=$(api POST /loanproducts "$(cat <<JSON
{"name":"Lab Loan $SUFFIX","shortName":"LN${CODE:0:2}","description":"Lesson 03 lab",
 "currencyCode":"USD","digitsAfterDecimal":2,"inMultiplesOf":0,
 "principal":5000,"minPrincipal":100,"numberOfRepayments":12,"repaymentEvery":1,
 "repaymentFrequencyType":2,"interestRatePerPeriod":1,"interestRateFrequencyType":2,
 "interestType":0,"interestCalculationPeriodType":1,"amortizationType":1,
 "transactionProcessingStrategyCode":"mifos-standard-strategy",
 "daysInYearType":365,"daysInMonthType":30,
 "isInterestRecalculationEnabled":false,
 "accountingRule":2,
 "fundSourceAccountId":$GL_CASH,
 "loanPortfolioAccountId":$GL_LOAN,
 "interestOnLoanAccountId":$GL_INTEREST_INC,
 "incomeFromFeeAccountId":$GL_INTEREST_INC,
 "incomeFromPenaltyAccountId":$GL_INTEREST_INC,
 "incomeFromRecoveryAccountId":$GL_INTEREST_INC,
 "writeOffAccountId":$GL_INTEREST_EXP,
 "overpaymentLiabilityAccountId":$GL_SAVINGS,
 "transfersInSuspenseAccountId":$GL_CASH,
 "locale":"$LOCALE"}
JSON
)")
loan_product=$(jget "$resp" resourceId)
echo "  loanProductId=$loan_product"

step "create, approve, disburse loan of 5,000 for client B"
resp=$(api POST /loans "$(cat <<JSON
{"clientId":$client_b,"productId":$loan_product,"principal":5000.00,
 "loanTermFrequency":12,"loanTermFrequencyType":2,"numberOfRepayments":12,
 "repaymentEvery":1,"repaymentFrequencyType":2,"interestRatePerPeriod":1,
 "amortizationType":1,"interestType":0,"interestCalculationPeriodType":1,
 "transactionProcessingStrategyCode":"mifos-standard-strategy",
 "expectedDisbursementDate":"$TODAY","submittedOnDate":"$TODAY",
 "loanType":"individual","locale":"$LOCALE","dateFormat":"$DATE_FORMAT"}
JSON
)")
loan_id=$(jget "$resp" resourceId)
echo "  loanId=$loan_id"

api POST "/loans/$loan_id?command=approve" "$(cat <<JSON
{"approvedOnDate":"$TODAY","approvedLoanAmount":5000.00,
 "dateFormat":"$DATE_FORMAT","locale":"$LOCALE"}
JSON
)" > /dev/null
echo "  approve ok"

api POST "/loans/$loan_id?command=disburse" "$(cat <<JSON
{"actualDisbursementDate":"$TODAY","transactionAmount":5000.00,
 "paymentTypeId":1,"dateFormat":"$DATE_FORMAT","locale":"$LOCALE"}
JSON
)" > /dev/null
echo "  disburse ok"

step "repay 500 of loan"
resp=$(api POST "/loans/$loan_id/transactions?command=repayment" "$(cat <<JSON
{"transactionDate":"$TODAY","transactionAmount":500.00,
 "paymentTypeId":1,"dateFormat":"$DATE_FORMAT","locale":"$LOCALE"}
JSON
)")
echo "  repayment transactionId=$(jget "$resp" resourceId)"

step "verify loan summary after the 500 repayment"
loan=$(api GET "/loans/$loan_id")
outstanding=$(jpath "$loan" summary.principalOutstanding)
principal_paid=$(jpath "$loan" summary.principalPaid)
interest_paid=$(jpath "$loan" summary.interestPaid)
echo "  principalOutstanding=$outstanding"
echo "  principalPaid=$principal_paid  interestPaid=$interest_paid"
# The payment covers accrued interest first, so principal drops by less than 500.
awk -v o="$outstanding" 'BEGIN { exit !(o > 0 && o < 5000) }' \
  || die "expected 0 < principalOutstanding < 5000, got $outstanding"
awk -v p="$principal_paid" 'BEGIN { exit !(p > 0) }' \
  || die "expected principalPaid > 0, got $principal_paid"

# -------------------------------------------------------------- journal / GL
step "read GL journal entries"
journal=$(api GET "/journalentries?limit=500")
entries=$(jlen "$journal")
echo "  journal entries returned: $entries"
(( entries > 0 )) || die "no journal entries: accounting not posting (check accountingRule=2 and GL mappings)"

step "assert double entry: sum(debit) == sum(credit)"
check=$(printf '%s' "$journal" | python3 "$JSONUTIL" journal-check) \
  || die "journal unbalanced or missing DEBIT/CREDIT rows: $check"
read -r debit credit verdict <<< "$check"
echo "  total debit =$debit"
echo "  total credit=$credit"
echo "  verdict: $verdict"

echo
echo "======================================================================"
echo " PASS"
echo "   clients        : $client_a / $client_b"
echo "   savings account: $savings_account  (balance 800)"
echo "   loan           : $loan_id  (principal outstanding $outstanding)"
echo "   journal        : $entries entries, Dr=$debit Cr=$credit"
echo "======================================================================"
