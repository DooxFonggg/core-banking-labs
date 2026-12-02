# 07 — Tín dụng (161 operation)

Chương dài nhất, vì khoản vay có nhiều trạng thái và nhiều biến thể nhất. Chia hai nửa: **vòng đời** (mục 1–9) và **nghiệp vụ nâng cao** (mục 10 trở đi).

## Mục lục

- [1. Vòng đời khoản vay](#1-vòng-đời-khoản-vay)
- [2. Bảng](#2-bảng)
- [3. `GET /v1/loans`](#3-get-v1loans)
- [4. `GET /v1/loans/{loanId}` — lịch trả nợ](#4-get-v1loansloanid-lịch-trả-nợ)
- [5. Tạo khoản vay](#5-tạo-khoản-vay)
- [6. Approve và disburse](#6-approve-và-disburse)
- [7. Trả nợ](#7-trả-nợ)
- [8. Các command khác](#8-các-command-khác)
- [9. Đọc lịch trả nợ và giao dịch](#9-đọc-lịch-trả-nợ-và-giao-dịch)
- [10. Phí trên khoản vay](#10-phí-trên-khoản-vay)
- [11. Bảo lãnh và tài sản bảo đảm](#11-bảo-lãnh-và-tài-sản-bảo-đảm)
- [12. Trạng thái nợ và xếp hạng](#12-trạng-thái-nợ-và-xếp-hạng)
- [13. Tái cơ cấu](#13-tái-cơ-cấu)
- [14. Nâng cao: interest pause, capitalized income, buy-down](#14-nâng-cao-interest-pause-capitalized-income-buy-down)
- [15. Payoff — số tiền tất toán hôm nay](#15-payoff-số-tiền-tất-toán-hôm-nay)
- [16. Phần còn lại](#16-phần-còn-lại)
- [17. UI: bấm ở đâu](#17-ui-bấm-ở-đâu)
- [18. Bảng API ↔ UI ↔ DB](#18-bảng-api-ui-db)

## 1. Vòng đời khoản vay

```mermaid
stateDiagram-v2
    [*] --> Submitted: POST /loans
    Submitted --> Approved: ?command=approve
    Submitted --> Rejected: ?command=reject
    Approved --> Active: ?command=disburse
    Active --> Active: transactions?command=repayment
    Active --> Overpaid: trả dư
    Active --> Closed: trả hết
    Active --> WrittenOff: ?command=writeoff
    Approved --> Withdrawn: ?command=withdrawByClient
```

`Active` **chỉ đạt được sau `disburse`**. Approve xong mà chưa giải ngân thì chưa có bút toán nào.

## 2. Bảng

| Bảng | Vai trò |
| :--- | :--- |
| `m_loan` | dòng chính: `client_id`, `product_id`, `principal_amount`, `status_enum` |
| `m_loan_repayment_schedule` | từng kỳ: `due_date`, `principal_amount`, `interest_amount`, `completed_derived` |
| `m_loan_transaction` | giao dịch: disbursement, repayment, charge, writeoff… |
| `m_loan_charge` | phí gắn trên khoản vay |
| `m_loan_guarantor` | người bảo lãnh |
| `m_loan_collateral` | tài sản bảo đảm |
| `m_reschedule_loan` | yêu cầu tái cơ cấu |

## 3. `GET /v1/loans`

```bash
API=https://localhost:8444/fineract-provider/api/v1
TENANT='Fineract-Platform-TenantId: default'
curl -k -s -u mifos:password -H "$TENANT" "$API/loans?limit=5"
```

**Response thật.** ```json
{
  "totalFilteredRecords": 2,
  "pageItems": [
    {
      "id": 1,
      "accountNo": "000000001",
      "status": {
        "id": 300,
        "code": "loanStatusType.active",
        "value": "Active",
        "pendingApproval": false,
        "waitingForDisbursal": false,
        "active": true,
        "closedObligationsMet": false,
        "closedWrittenOff": false,
        "closedRescheduled": false,
        "closed": false,
        "overpaid": false
      },
      "clientId": 2,
      "clientAccountNo": "000000002",
      "clientName": "Lab Customer B 05612",
      "clientOfficeId": 1,
      "loanProductId": 1,
      "loanProductName": "Lab Loan 05612",
      "loanProductDescription": "Lesson 03 lab",
      "isLoanProductLinkedToFloatingRate": false,
      "loanType": {
        "id": 1,
        "code": "accountType.individual",
        "value": "Individual"
      },
      "currency": {
        "code": "USD",
        "name": "US Dollar",
        "decimalPlaces": 2,
        "inMultiplesOf": 0,
        "displaySymbol": "$",
        "nameCode": "currency.USD",
        "displayLabel": "US Dollar ($)"
      },
      "principal": 5000.0,
      "approvedPrincipal": 5000.0,
      "proposedPrincipal": 5000.0,
      "netDisbursalAmount": 5000.0,
      "termFrequency": 12,
      "termPeriodFrequencyType": {
        "id": 2,
        "code": "termFrequency.periodFrequencyType.months",
        "value": "Months"
      },
      "numberOfRepayments": 12,
      "repaymentEvery": 1,
      "repaymentFrequencyType": {
        "id": 2,
        "code": "repaymentFrequency.periodFrequencyType.months",
        "value": "Months"
      },
      "interestRatePerPeriod": 1.0,
      "interestRateFrequencyType": {
*Còn 433 dòng — đọc đầy đủ ở `docs/api/raw/07/01-loans-list.json`.*
```

## 4. `GET /v1/loans/{loanId}` — lịch trả nợ

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/loans/7"
```

**Response thật.** ```json
{
  "id": 2,
  "accountNo": "000000002",
  "status": {
    "id": 300,
    "code": "loanStatusType.active",
    "value": "Active",
    "pendingApproval": false,
    "waitingForDisbursal": false,
    "active": true,
    "closedObligationsMet": false,
    "closedWrittenOff": false,
    "closedRescheduled": false,
    "closed": false,
    "overpaid": false
  },
  "clientId": 4,
  "clientAccountNo": "000000004",
  "clientName": "Lab Customer B 05648",
  "clientOfficeId": 1,
  "loanProductId": 2,
  "loanProductName": "Lab Loan 05648",
  "loanProductDescription": "Lesson 03 lab",
  "isLoanProductLinkedToFloatingRate": false,
  "loanType": {
    "id": 1,
    "code": "accountType.individual",
    "value": "Individual"
  },
  "currency": {
    "code": "USD",
    "name": "US Dollar",
    "decimalPlaces": 2,
    "inMultiplesOf": 0,
    "displaySymbol": "$",
    "nameCode": "currency.USD",
    "displayLabel": "US Dollar ($)"
  },
  "principal": 5000.0,
  "approvedPrincipal": 5000.0,
  "proposedPrincipal": 5000.0,
  "netDisbursalAmount": 5000.0,
  "termFrequency": 12,
  "termPeriodFrequencyType": {
    "id": 2,
    "code": "termFrequency.periodFrequencyType.months",
    "value": "Months"
  },
  "numberOfRepayments": 12,
  "actualNoTerm": 12,
  "repaymentEvery": 1,
  "repaymentFrequencyType": {
    "id": 2,
    "code": "repaymentFrequency.periodFrequencyType.months",
    "value": "Months"
  },
  "interestRatePerPeriod": 1.0,
  "interestRateFrequencyType": {
    "id": 2,
    "code": "interestRateFrequency.periodFrequencyType.months",
*Còn 295 dòng — đọc đầy đủ ở `docs/api/raw/07/02-loan-read.json`.*
```

| Field | Nghĩa |
| :--- | :--- |
| `summary.principalOutstanding` | **gốc** còn lại — 4.596,06 sau khi trả 500 |
| `summary.interestOutstanding` | lãi còn lại — 234,87 |
| `summary.totalOutstanding` | tổng nợ còn lại — 4.830,93 |
| `repaymentSchedule.periods[]` | 12 kỳ, mỗi kỳ có `principalDue`, `interestDue`, `totalDue` |
| `status.value` | `Active` |

> Đừng nhầm `principalOutstanding` với số dư UI hiện. Màn hình khoản vay hiện `totalOutstanding` (gốc + lãi).

## 5. Tạo khoản vay

```bash
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"clientId":40,"productId":9,"principal":5000.00,
       "loanTermFrequency":12,"loanTermFrequencyType":2,"numberOfRepayments":12,
       "repaymentEvery":1,"repaymentFrequencyType":2,"interestRatePerPeriod":1,
       "amortizationType":1,"interestType":0,"interestCalculationPeriodType":1,
       "transactionProcessingStrategyCode":"mifos-standard-strategy",
       "expectedDisbursementDate":"01 December 2026","submittedOnDate":"01 December 2026",
       "loanType":"individual","locale":"en","dateFormat":"dd MMMM yyyy"}' \
  "$API/loans"
```

| Field | Bắt buộc | Ghi chú |
| :--- | :-: | :--- |
| `clientId` hoặc `groupId` | ✓ | một trong hai |
| `productId` | ✓ | quyết định accounting rule + mapping GL |
| `principal` | ✓ | phải trong `[minPrincipal, maxPrincipal]` của product |
| `numberOfRepayments`, `repaymentEvery`, `repaymentFrequencyType` | ✓ | lịch trả |
| `interestRatePerPeriod` | ✓ | theo `interestRateFrequencyType` của product |
| `expectedDisbursementDate` | ✓ | ngày dự kiến giải ngân |
| `transactionProcessingStrategyCode` | ✓ | `mifos-standard-strategy` |
| `loanType` | | `individual` hoặc `group` |

**Ghi gì.** `m_loan` + 12 dòng `m_loan_repayment_schedule` sinh ngay lúc tạo.

## 6. Approve và disburse

```bash
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"approvedOnDate":"01 December 2026","approvedLoanAmount":5000.00,
       "dateFormat":"dd MMMM yyyy","locale":"en"}' \
  "$API/loans/7?command=approve"

curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"actualDisbursementDate":"01 December 2026","transactionAmount":5000.00,
       "paymentTypeId":1,"dateFormat":"dd MMMM yyyy","locale":"en"}' \
  "$API/loans/7?command=disburse"
```

> Bẫy đã gặp: field là `actualDisbursementDate`, không phải `disbursementDate`. Gửi sai tên trả `400 disbursementDate is not supported`.

**Bút toán của disburse:**

| Dr | Cr |
| :--- | :--- |
| `1101 Loan Portfolio` 5.000 | `1001 Cash at Vault` 5.000 |

## 7. Trả nợ

```bash
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"transactionDate":"01 December 2026","transactionAmount":500.00,
       "paymentTypeId":1,"dateFormat":"dd MMMM yyyy","locale":"en"}' \
  "$API/loans/7/transactions?command=repayment"
```

**Response thật.** ```json
{
  "content": [
    {
      "id": 4,
      "loanId": 2,
      "externalLoanId": null,
      "officeId": 1,
      "officeName": "Head Office",
      "type": {
        "id": 1,
        "code": "loanTransactionType.disbursement",
        "value": "Disbursement",
        "disbursement": true,
        "repaymentAtDisbursement": false,
        "repayment": false,
        "merchantIssuedRefund": false,
        "payoutRefund": false,
        "goodwillCredit": false,
        "interestPaymentWaiver": false,
        "chargeRefund": false,
        "contra": false,
        "waiveInterest": false,
        "waiveCharges": false,
        "accrual": false,
        "writeOff": false,
        "recoveryRepayment": false,
        "initiateTransfer": false,
        "approveTransfer": false,
        "withdrawTransfer": false,
        "rejectTransfer": false,
        "chargePayment": false,
        "refund": false,
        "refundForActiveLoans": false,
        "creditBalanceRefund": false,
        "chargeAdjustment": false,
        "chargeback": false,
        "chargeoff": false,
        "downPayment": false,
        "reAge": false,
        "reAmortize": false,
        "accrualActivity": false,
        "interestRefund": false,
        "feeRefund": false,
        "accrualAdjustment": false,
        "capitalizedIncome": false,
        "capitalizedIncomeAmortization": false,
        "capitalizedIncomeAdjustment": false,
        "capitalizedIncomeAmortizationAdjustment": false,
        "contractTermination": false,
        "loanWithdrawal": false,
        "buyDownFee": false,
        "buyDownFeeAdjustment": false,
        "buyDownFeeAmortization": false,
        "buyDownFeeAmortizationAdjustment": false,
        "deferredCharge": false,
        "deferredChargeAmortization": false,
        "deferredChargeAmortizationAdjustment": false,
        "repaymentType": false
      },
      "date": "2026-12-02",
*Còn 212 dòng — đọc đầy đủ ở `docs/api/raw/07/03-loan-transactions.json`.*
```

**Phân bổ 500 đồng:**

```mermaid
flowchart LR
    A["500.00"] --> B["96.06 → Interest Income (4001)"]
    A --> C["403.94 → Loan Portfolio (1101)"]
    B --> D["Dr 1001 Cash at Vault 500"]
    C --> D
```

`mifos-standard-strategy` trả **lãi trước, gốc sau**. Đó là lý do `principalOutstanding` còn 4.596,06 chứ không phải 4.500.

## 8. Các command khác

| Command | Body chính | Bút toán |
| :--- | :--- | :--- |
| `repayment` | `transactionAmount`, `transactionDate` | Dr Cash / Cr Portfolio + Interest |
| `disburse` | `actualDisbursementDate`, `transactionAmount` | Dr Portfolio / Cr Cash |
| `writeoff` | `transactionDate` | Dr Write-off expense / Cr Portfolio *(suy ra)* |
| `close` (as repaid) | `transactionDate` | xoá dư nợ |
| `reject` | `rejectedOnDate` | — |
| `withdrawByClient` | `withdrawnOnDate` | — |
| `foreclosure` | `transactionDate`, `transactionAmount` | tất toán, bút toán như `repayment` *(suy ra)* |
| `charge-off` | `transactionDate` | chuyển nợ xấu, Dr Write-off / Cr Portfolio *(suy ra)* |
| `refundByCash` | `transactionAmount` | hoàn tiền khách trả dư, Dr Portfolio / Cr Cash *(suy ra)* |

## 9. Đọc lịch trả nợ và giao dịch

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/loans/7/transactions"
```

**Response thật.** ```json
{
  "content": [
    {
      "id": 4,
      "loanId": 2,
      "externalLoanId": null,
      "officeId": 1,
      "officeName": "Head Office",
      "type": {
        "id": 1,
        "code": "loanTransactionType.disbursement",
        "value": "Disbursement",
        "disbursement": true,
        "repaymentAtDisbursement": false,
        "repayment": false,
        "merchantIssuedRefund": false,
        "payoutRefund": false,
        "goodwillCredit": false,
        "interestPaymentWaiver": false,
        "chargeRefund": false,
        "contra": false,
        "waiveInterest": false,
        "waiveCharges": false,
        "accrual": false,
        "writeOff": false,
        "recoveryRepayment": false,
        "initiateTransfer": false,
        "approveTransfer": false,
        "withdrawTransfer": false,
        "rejectTransfer": false,
        "chargePayment": false,
        "refund": false,
        "refundForActiveLoans": false,
        "creditBalanceRefund": false,
        "chargeAdjustment": false,
        "chargeback": false,
        "chargeoff": false,
        "downPayment": false,
        "reAge": false,
        "reAmortize": false,
        "accrualActivity": false,
        "interestRefund": false,
        "feeRefund": false,
        "accrualAdjustment": false,
        "capitalizedIncome": false,
        "capitalizedIncomeAmortization": false,
        "capitalizedIncomeAdjustment": false,
        "capitalizedIncomeAmortizationAdjustment": false,
        "contractTermination": false,
        "loanWithdrawal": false,
        "buyDownFee": false,
        "buyDownFeeAdjustment": false,
        "buyDownFeeAmortization": false,
        "buyDownFeeAmortizationAdjustment": false,
        "deferredCharge": false,
        "deferredChargeAmortization": false,
        "deferredChargeAmortizationAdjustment": false,
        "repaymentType": false
      },
      "date": "2026-12-02",
*Còn 212 dòng — đọc đầy đủ ở `docs/api/raw/07/03-loan-transactions.json`.*
```

Template giao dịch (dropdown payment type, ngày hợp lệ):

```bash
curl -k -s -u mifos:password -H "$TENANT" \
  "$API/loans/template?clientId=40&productId=9&templateType=individual"
```

**Response thật.** ```json
{
  "clientId": 4,
  "clientAccountNo": "000000004",
  "clientName": "Lab Customer B 05648",
  "clientOfficeId": 1,
  "loanProductName": "Lab Loan 05648",
  "loanProductDescription": "Lesson 03 lab",
  "isLoanProductLinkedToFloatingRate": false,
  "currency": {
    "code": "USD",
    "name": "US Dollar",
    "decimalPlaces": 2,
    "inMultiplesOf": 0,
    "displaySymbol": "$",
    "nameCode": "currency.USD",
    "displayLabel": "US Dollar ($)"
  },
  "principal": 5000.0,
  "approvedPrincipal": 5000.0,
  "proposedPrincipal": 5000.0,
  "netDisbursalAmount": 5000.0,
  "termFrequency": 12,
  "termPeriodFrequencyType": {
    "id": 2,
    "code": "repaymentFrequency.periodFrequencyType.months",
    "value": "Months"
  },
  "numberOfRepayments": 12,
  "repaymentEvery": 1,
  "repaymentFrequencyType": {
    "id": 2,
    "code": "repaymentFrequency.periodFrequencyType.months",
    "value": "Months"
  },
  "interestRatePerPeriod": 1.0,
  "interestRateFrequencyType": {
    "id": 2,
    "code": "interestRateFrequency.periodFrequencyType.months",
    "value": "Per month"
  },
  "annualInterestRate": 12.0,
  "isFloatingInterestRate": false,
  "amortizationType": {
    "id": 1,
    "code": "amortizationType.equal.installments",
    "value": "Equal installments"
  },
  "interestType": {
    "id": 0,
    "code": "interestType.declining.balance",
    "value": "Declining Balance"
  },
  "interestCalculationPeriodType": {
    "id": 1,
    "code": "interestCalculationPeriodType.same.as.repayment.period",
    "value": "Same as repayment period"
  },
  "allowPartialPeriodInterestCalculation": false,
  "transactionProcessingStrategyCode": "mifos-standard-strategy",
  "disallowExpectedDisbursements": false,
*Còn 1387 dòng — đọc đầy đủ ở `docs/api/raw/07/04-loan-template.json`.*
```

## 10. Phí trên khoản vay

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/loans/7/charges"
```

**Response thật.** ```json
[]
```

`POST /loans/{id}/charges` thêm phí; `POST /loans/{id}/charges/{chargeId}?command=waive|pay` xử lý. Phí `penalty: true` đi vào GL penalty và ảnh hưởng xếp hạng nợ.

## 11. Bảo lãnh và tài sản bảo đảm

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/loans/7/guarantors"
curl -k -s -u mifos:password -H "$TENANT" "$API/loans/7/collaterals"
```

**Response thật (guarantor).** ```json
[]
```

**Response thật (collateral).** ```json
[]
```

| Loại bảo lãnh | Body |
| :--- | :--- |
| Client | `{"clientId":39,"guarantorTypeId":1}` |
| Staff | `{"staffId":1,"guarantorTypeId":2}` |
| External | `{"firstname":"...","lastname":"...","guarantorTypeId":3}` |
| Savings on hold | `{"savingsId":13,"guarantorTypeId":4}` — phong toả tiền |

## 12. Trạng thái nợ và xếp hạng

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/loans/7/delinquencytags"
```

**Response thật.** ```json
[]
```

| Endpoint | Nghĩa |
| :--- | :--- |
| `GET /loans/{id}/delinquencytags` | lịch sử gắn nhãn nợ quá hạn |
| `GET /loans/{id}/delinquency-actions` | hành động đã thực hiện khi quá hạn |
| `POST /loans/{id}/delinquency-actions` | thực hiện hành động (phí phạt, chuyển nợ xấu) |

Nhãn do job `Add Periodic Accrual Transactions` / COB gắn, dựa trên `delinquency/buckets` (chương 10).

## 13. Tái cơ cấu

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/rescheduleloans"
```

**Response thật.** ```json
[]
```

| Endpoint | Việc |
| :--- | :--- |
| `GET /rescheduleloans` | danh sách yêu cầu |
| `POST /rescheduleloans` | tạo yêu cầu (dời ngày, giãn kỳ, đổi lãi) |
| `POST /rescheduleloans/{id}?command=approve\|reject` | duyệt |
| `POST /loans/{id}/schedule` | xem trước lịch mới (preview) |

## 14. Nâng cao: interest pause, capitalized income, buy-down

| Nhóm | Endpoint | Nghiệp vụ |
| :--- | :--- | :--- |
| Interest pause | `GET/POST/PUT/DELETE /loans/{id}/interest-pauses` | ngưng tính lãi trong một khoảng (giãn cách COVID) |
| Capitalized income | `GET /loans/{id}/capitalized-incomes`, `/deferredincome` | phí vốn hoá vào gốc thay vì thu ngay |
| Buy-down fees | `GET /loans/{id}/buydown-fees` | bên thứ ba trả một phần lãi |
| Post-dated checks | `GET/POST/PUT/DELETE /loans/{id}/postdatedchecks` | séc ghi ngày tương lai |
| Disbursement details | `GET/PUT /loans/{id}/disbursements/…` | giải ngân nhiều lần (tranche) |
| Originators | `GET/POST/DELETE /loans/{id}/originators`, `/loan-originators` | người giới thiệu, phục vụ hoa hồng |

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/loans/7/interest-pauses"
```

**Response thật.** ```json
[]
```

## 15. Payoff — số tiền tất toán hôm nay

```bash
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"clientId":40,"loanId":7,"transactionDate":"01 December 2026",
       "dateFormat":"dd MMMM yyyy","locale":"en"}' \
  "$API/payoff-schedule-preview"
```

**Response thật.** ```json
{
  "currencyCode": "USD",
  "amount": 5000,
  "annualNominalInterestRate": 12.0,
  "interestMethod": "DECLINING_BALANCE",
  "term": "P12M",
  "frequency": "P1M",
  "startDate": "2026-12-01",
  "numberOfInstallments": 12,
  "totalPrincipal": 5000.0,
  "totalInterest": 326.33,
  "totalRepayment": 5326.33,
  "installments": [
    {
      "installmentNumber": 1,
      "fromDate": "2026-12-01",
      "dueDate": "2027-01-01",
      "principalDue": 394.54,
      "interestDue": 49.32,
      "totalDue": 443.86,
      "outstandingPrincipalBalance": 4605.46
    },
    {
      "installmentNumber": 2,
      "fromDate": "2027-01-01",
      "dueDate": "2027-02-01",
      "principalDue": 398.44,
      "interestDue": 45.42,
      "totalDue": 443.86,
      "outstandingPrincipalBalance": 4207.02
    },
    {
      "installmentNumber": 3,
      "fromDate": "2027-02-01",
      "dueDate": "2027-03-01",
      "principalDue": 402.37,
      "interestDue": 41.49,
      "totalDue": 443.86,
      "outstandingPrincipalBalance": 3804.65
    },
    {
      "installmentNumber": 4,
      "fromDate": "2027-03-01",
      "dueDate": "2027-04-01",
      "principalDue": 406.33,
      "interestDue": 37.53,
      "totalDue": 443.86,
      "outstandingPrincipalBalance": 3398.32
    },
    {
      "installmentNumber": 5,
      "fromDate": "2027-04-01",
      "dueDate": "2027-05-01",
      "principalDue": 410.34,
      "interestDue": 33.52,
      "totalDue": 443.86,
      "outstandingPrincipalBalance": 2987.98
    },
    {
      "installmentNumber": 6,
*Còn 63 dòng — đọc đầy đủ ở `docs/api/raw/07/12-payoff-preview.json`.*
```

Endpoint này **không** ghi gì — nó trả số tiền cần để đóng khoản vay hôm nay, gồm gốc còn lại + lãi đến hạn + phí + lãi phạt.

## 16. Phần còn lại

| Nhóm | Operation |
| :--- | :--- |
| Approved amount | `GET/PUT /loans/{id}/approved-amount` |
| Available disbursement | `PUT /loans/{id}/available-disbursement-amount` |
| Lock | `POST /internal/loans/{id}/place-lock/{owner}`, `GET /loans/locked` |
| COB catch-up | `POST /loans/catch-up`, `GET /loans/is-catch-up-running`, `GET /loans/oldest-cob-closed` |
| Point in time | `GET /loans/at-date/{id}`, `POST /loans/at-date/search` |
| GLIM | `GET/POST /loans/glimAccount/{glimId}` |
| Reassignment | `POST /loans/loanreassignment` |
| Bulk | `GET /loans/downloadtemplate`, `POST /loans/uploadtemplate`, repayments × 2 |
| Mirror `external-id` | 30 operation |

## 17. UI: bấm ở đâu

| Việc | Đường click | Route |
| :--- | :--- | :--- |
| Danh sách khoản vay của một khách | **Khách hàng** → mở khách → tab **Loans** | `#/clients/{clientId}/loans-accounts` |
| Tạo khoản vay | tab **Loans** → **Tạo khoản vay** | `#/clients/{clientId}/loans-accounts/create` |
| Chi tiết | bấm số khoản vay | `#/clients/{clientId}/loans-accounts/{loanId}/general` |
| Lịch trả nợ | tab **Repayment Schedule** | `#/clients/{clientId}/loans-accounts/{loanId}/repayment-schedule` |
| Giao dịch | tab **Transactions** | `#/clients/{clientId}/loans-accounts/{loanId}/transactions` |
| Trả nợ | nút **Make Repayment** | modal |
| Phí | tab **Charges** | `#/clients/{clientId}/loans-accounts/{loanId}/charges` |
| Bảo lãnh | tab **Guarantors** | `#/clients/{clientId}/loans-accounts/{loanId}/guarantors` |
| Tài sản bảo đảm | tab **Loan Collateral** | `#/clients/{clientId}/loans-accounts/{loanId}/loan-collateral` |

<img src="images/ui/07-loans-list.webp" width="820" alt="Danh sách khoản vay">

<img src="images/ui/07-loan-create.webp" width="820" alt="Form tạo khoản vay">

## 18. Bảng API ↔ UI ↔ DB

| API | UI | DB |
| :--- | :--- | :--- |
| `GET/POST /loans` | `#/clients/{clientId}/loans-accounts` | `m_loan`, `m_loan_repayment_schedule` |
| `POST /loans/{id}?command=approve` | nút **Approve** | `m_loan.status_enum` |
| `POST /loans/{id}?command=disburse` | nút **Disburse** | `m_loan_transaction` + 2 dòng journal |
| `POST /loans/{id}/transactions?command=repayment` | modal **Make Repayment** | `m_loan_transaction` + 3 dòng journal |
| `GET /loans/{id}/transactions` | tab **Transactions** | `m_loan_transaction` |
| `POST /loans/{id}/charges` | tab **Charges** | `m_loan_charge` |
| `POST /loans/{id}/guarantors` | tab **Guarantors** | `m_loan_guarantor` |
| `POST /rescheduleloans` | tab **Loan Reschedules** | `m_reschedule_loan` |
| `POST /payoff-schedule-preview` | nút **Foreclosure** | không ghi |
