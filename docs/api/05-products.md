# 05 — Sản phẩm (72 operation)

Product là **khuôn** cho tài khoản. Một product khai: loại tiền, lãi suất, cách tính lãi, và **quan trọng nhất với chương 08** — mapping sang tài khoản GL nào.

## Mục lục

- [1. Vì sao product quyết định kế toán](#1-vì-sao-product-quyết-định-kế-toán)
- [2. `accountingRule` — quyết định có bút toán hay không](#2-accountingrule-quyết-định-có-bút-toán-hay-không)
- [3. `GET /v1/loanproducts`](#3-get-v1loanproducts)
- [4. `GET /v1/savingsproducts`](#4-get-v1savingsproducts)
- [5. Template — schema để dựng form](#5-template-schema-để-dựng-form)
- [6. Tạo savings product — đủ mapping GL](#6-tạo-savings-product-đủ-mapping-gl)
- [7. Tạo loan product](#7-tạo-loan-product)
- [8. Charges — phí](#8-charges-phí)
- [9. Thuế, product mix, lãi thả nổi](#9-thuế-product-mix-lãi-thả-nổi)
- [10. Tiền gửi có kỳ hạn](#10-tiền-gửi-có-kỳ-hạn)
- [11. Endpoint `products/{type}` — chưa dùng được trên lab này](#11-endpoint-productstype-chưa-dùng-được-trên-lab-này)
- [12. UI: bấm ở đâu](#12-ui-bấm-ở-đâu)
- [13. Bảng API ↔ UI ↔ DB](#13-bảng-api-ui-db)

## 1. Vì sao product quyết định kế toán

```mermaid
flowchart LR
    P["Savings Product<br/>accountingRule=2"] --> M["acc_product_mapping<br/>(product_id, financial_account_type, gl_account_id)"]
    M --> T["transaction"]
    T --> J["acc_gl_journal_entry<br/>2 dòng Dr/Cr"]
```

Fineract **không** có bảng "bút toán mẫu". Nó suy ra bút toán từ mapping GL của product tại thời điểm giao dịch. Đổi mapping hôm nay **không** làm đổi bút toán của giao dịch hôm qua — lịch sử đã ghi.

## 2. `accountingRule` — quyết định có bút toán hay không

| Giá trị | Tên | Bút toán |
| :-: | :--- | :--- |
| 1 | NONE | **không** sinh bút toán — journal rỗng |
| 2 | Cash based | sinh khi có tiền mặt chuyển động |
| 3 | Accrual (periodic) | sinh thêm bút toán dồn tích cuối kỳ |
| 4 | Accrual (upfront) | dồn tích ngay khi giải ngân |

Đây là nguyên nhân số một của "journal rỗng dù giao dịch thành công" (xem bảng bẫy ở [02-fineract-local-setup.md](../02-fineract-local-setup.md) §9).

## 3. `GET /v1/loanproducts`

```bash
API=https://localhost:8444/fineract-provider/api/v1
TENANT='Fineract-Platform-TenantId: default'
curl -k -s -u mifos:password -H "$TENANT" "$API/loanproducts"
```

**Response thật.** ```json
[
  {
    "id": 1,
    "name": "Lab Loan 05612",
    "shortName": "LN41",
    "description": "Lesson 03 lab",
    "includeInBorrowerCycle": false,
    "useBorrowerCycle": false,
    "status": "loanProduct.active",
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
    "minPrincipal": 100.0,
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
    "isLinkedToFloatingInterestRates": false,
    "isFloatingInterestRateCalculationAllowed": false,
    "allowVariableInstallments": false,
    "minimumGap": 0,
    "maximumGap": 0,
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
    "transactionProcessingStrategyName": "Penalties, Fees, Interest, Principal order",
    "daysInMonthType": {
      "id": 30,
      "code": "DaysInMonthType.days360",
*Còn 770 dòng — đọc đầy đủ ở `docs/api/raw/05/03-loan-products-list.json`.*
```

## 4. `GET /v1/savingsproducts`

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/savingsproducts"
```

**Response thật.** ```json
[
  {
    "id": 2,
    "name": "Lab Savings 05648",
    "shortName": "SV7E",
    "description": "Lesson 03 lab",
    "currency": {
      "code": "USD",
      "name": "US Dollar",
      "decimalPlaces": 2,
      "inMultiplesOf": 0,
      "displaySymbol": "$",
      "nameCode": "currency.USD",
      "displayLabel": "US Dollar ($)"
    },
    "nominalAnnualInterestRate": 5.0,
    "interestCompoundingPeriodType": {
      "id": 1,
      "code": "savings.interest.period.savingsCompoundingInterestPeriodType.daily",
      "value": "Daily"
    },
    "interestPostingPeriodType": {
      "id": 4,
      "code": "savings.interest.posting.period.savingsPostingInterestPeriodType.monthly",
      "value": "Monthly"
    },
    "interestCalculationType": {
      "id": 1,
      "code": "savingsInterestCalculationType.dailybalance",
      "value": "Daily Balance"
    },
    "interestCalculationDaysInYearType": {
      "id": 365,
      "code": "savingsInterestCalculationDaysInYearType.days365",
      "value": "365 Days"
    },
    "withdrawalFeeForTransfers": false,
    "allowOverdraft": false,
    "overdraftLimit": 0.0,
    "minRequiredBalance": 0.0,
    "enforceMinRequiredBalance": false,
    "maxAllowedLienLimit": 0.0,
    "lienAllowed": false,
    "nominalAnnualInterestRateOverdraft": 0.0,
    "minOverdraftForInterestCalculation": 0.0,
    "withHoldTax": false,
    "accountingRule": {
      "id": 2,
      "code": "accountingRuleType.cash",
      "value": "CASH BASED"
    },
    "isDormancyTrackingActive": false
  },
  {
    "id": 1,
    "name": "Lab Savings 05612",
    "shortName": "SV41",
    "description": "Lesson 03 lab",
    "currency": {
      "code": "USD",
*Còn 46 dòng — đọc đầy đủ ở `docs/api/raw/05/04-savings-products-list.json`.*
```

## 5. Template — schema để dựng form

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/savingsproducts/template"
```

**Response thật.** ```json
{
  "currency": {
    "code": "USD",
    "name": "US Dollar",
    "decimalPlaces": 2,
    "displaySymbol": "$",
    "nameCode": "currency.USD",
    "displayLabel": "US Dollar ($)"
  },
  "interestCompoundingPeriodType": {
    "id": 1,
    "code": "savings.interest.period.savingsCompoundingInterestPeriodType.daily",
    "value": "Daily"
  },
  "interestPostingPeriodType": {
    "id": 4,
    "code": "savings.interest.posting.period.savingsPostingInterestPeriodType.monthly",
    "value": "Monthly"
  },
  "interestCalculationType": {
    "id": 1,
    "code": "savingsInterestCalculationType.dailybalance",
    "value": "Daily Balance"
  },
  "interestCalculationDaysInYearType": {
    "id": 365,
    "code": "savingsInterestCalculationDaysInYearType.days365",
    "value": "365 Days"
  },
  "withdrawalFeeForTransfers": false,
  "allowOverdraft": false,
  "enforceMinRequiredBalance": false,
  "lienAllowed": false,
  "withHoldTax": false,
  "accountMappingForPayment": "Asset",
  "accountingRule": {
    "id": 1,
    "code": "accountingRuleType.none",
    "value": "NONE"
  },
  "currencyOptions": [
    {
      "code": "USD",
      "name": "US Dollar",
      "decimalPlaces": 2,
      "displaySymbol": "$",
      "nameCode": "currency.USD",
      "displayLabel": "US Dollar ($)"
    }
  ],
  "interestCompoundingPeriodTypeOptions": [
    {
      "id": 1,
      "code": "savings.interest.period.savingsCompoundingInterestPeriodType.daily",
      "value": "Daily"
    },
    {
      "id": 4,
      "code": "savings.interest.period.savingsCompoundingInterestPeriodType.monthly",
      "value": "Monthly"
*Còn 280 dòng — đọc đầy đủ ở `docs/api/raw/05/05-savings-product-template.json`.*
```

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/loanproducts/template"
```

**Response thật.** ```json
{
  "includeInBorrowerCycle": false,
  "useBorrowerCycle": false,
  "currency": {
    "code": "",
    "name": "",
    "decimalPlaces": 0,
    "inMultiplesOf": 0,
    "displaySymbol": "",
    "nameCode": "",
    "displayLabel": " []"
  },
  "repaymentFrequencyType": {
    "id": 2,
    "code": "repaymentFrequency.periodFrequencyType.months",
    "value": "Months"
  },
  "interestRateFrequencyType": {
    "id": 2,
    "code": "interestRateFrequency.periodFrequencyType.months",
    "value": "Per month"
  },
  "isLinkedToFloatingInterestRates": false,
  "isFloatingInterestRateCalculationAllowed": false,
  "allowVariableInstallments": false,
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
  "daysInMonthType": {
    "id": 1,
    "code": "DaysInMonthType.actual",
    "value": "Actual"
  },
  "daysInYearType": {
    "id": 1,
    "code": "DaysInYearType.actual",
    "value": "Actual"
  },
  "isInterestRecalculationEnabled": false,
  "interestRecalculationData": {
    "interestRecalculationCompoundingType": {
      "id": 0,
      "code": "interestRecalculationCompoundingMethod.none",
      "value": "None"
    },
    "rescheduleStrategyType": {
      "id": 3,
      "code": "loanRescheduleStrategyMethod.reduce.emi.amount",
*Còn 889 dòng — đọc đầy đủ ở `docs/api/raw/05/06-loan-product-template.json`.*
```

Template là nguồn của mọi dropdown trong form tạo product: `currencyOptions`, `accountingRuleOptions`, `amortizationTypeOptions`, `interestTypeOptions`, `repaymentFrequencyTypeOptions`, và `accountingMappingOptions` (danh sách GL account được phép map theo từng loại).

## 6. Tạo savings product — đủ mapping GL

```bash
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"name":"Lab Savings Docs","shortName":"SVD1","description":"API guide",
       "currencyCode":"USD","digitsAfterDecimal":2,"inMultiplesOf":0,
       "nominalAnnualInterestRate":5.0,"interestCompoundingPeriodType":1,
       "interestPostingPeriodType":4,"interestCalculationType":1,
       "interestCalculationDaysInYearType":365,
       "allowOverdraft":false,"accountingRule":2,
       "savingsReferenceAccountId":1,"savingsControlAccountId":3,
       "interestOnSavingsAccountId":5,"incomeFromFeeAccountId":4,
       "writeOffAccountId":5,"incomeFromPenaltyAccountId":4,
       "incomeFromInterestId":4,"overdraftPortfolioControlId":2,
       "transfersInSuspenseAccountId":3,
       "paymentChannelToFundSourceMappings":[{"paymentTypeId":1,"fundSourceAccountId":1}],
       "locale":"en"}' \
  "$API/savingsproducts"
```

| Field | Kiểu | Ghi chú |
| :--- | :--- | :--- |
| `shortName` | string | **≤ 4 ký tự**, unique toàn hệ thống |
| `currencyCode` | string | phải đang bật ở `currencies` |
| `accountingRule` | number | `2` để có bút toán |
| `savingsReferenceAccountId` | number | GL **ASSET** — nơi tiền thực nằm |
| `savingsControlAccountId` | number | GL **LIABILITY** — nghĩa vụ với khách |
| `transfersInSuspenseAccountId` | number | GL **LIABILITY** |
| `paymentChannelToFundSourceMappings` | array | `paymentTypeId` → GL ASSET |

> Bẫy đã gặp: `savingsReferenceAccountId ... expected account type was one among ASSET`. Nhầm loại GL giữa `reference` (ASSET) và `control` (LIABILITY) là lỗi phổ biến nhất khi tạo product.

## 7. Tạo loan product

```bash
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"name":"Lab Loan Docs","shortName":"LND1","currencyCode":"USD",
       "digitsAfterDecimal":2,"inMultiplesOf":0,
       "principal":5000,"minPrincipal":100,"numberOfRepayments":12,"repaymentEvery":1,
       "repaymentFrequencyType":2,"interestRatePerPeriod":1,"interestRateFrequencyType":2,
       "interestType":0,"interestCalculationPeriodType":1,"amortizationType":1,
       "transactionProcessingStrategyCode":"mifos-standard-strategy",
       "daysInYearType":365,"daysInMonthType":30,"isInterestRecalculationEnabled":false,
       "accountingRule":2,
       "fundSourceAccountId":1,"loanPortfolioAccountId":2,
       "interestOnLoanAccountId":4,"incomeFromFeeAccountId":4,
       "incomeFromPenaltyAccountId":4,"incomeFromRecoveryAccountId":4,
       "writeOffAccountId":5,"overpaymentLiabilityAccountId":3,
       "transfersInSuspenseAccountId":1,"locale":"en"}' \
  "$API/loanproducts"
```

| Field | Nghĩa |
| :--- | :--- |
| `interestType` | `0` = flat, `1` = declining balance |
| `amortizationType` | `1` = equal installments (annuity) |
| `repaymentFrequencyType` | `2` = tháng, `0` = ngày, `1` = tuần |
| `transactionProcessingStrategyCode` | `mifos-standard-strategy` = **lãi trước, gốc sau** |
| `daysInYearType` / `daysInMonthType` | cách quy đổi lãi theo ngày |

`mifos-standard-strategy` là lý do một khoản trả 500 trên dư nợ 5.000 làm gốc giảm **403,94** chứ không phải 500 — 96,06 đi vào lãi trước.

## 8. Charges — phí

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/charges"
```

**Response thật.** ```json
[
  {
    "id": 1,
    "name": "Lab Docs Service Fee 6285",
    "active": false,
    "penalty": false,
    "freeWithdrawal": false,
    "isPaymentType": false,
    "freeWithdrawalChargeFrequency": 0,
    "restartFrequency": 0,
    "restartFrequencyEnum": 0,
    "currency": {
      "code": "USD",
      "name": "US Dollar",
      "decimalPlaces": 2,
      "displaySymbol": "$",
      "nameCode": "currency.USD",
      "displayLabel": "US Dollar ($)"
    },
    "amount": 5.0,
    "chargeTimeType": {
      "id": 2,
      "code": "chargeTimeType.specifiedDueDate",
      "value": "Specified due date"
    },
    "chargeAppliesTo": {
      "id": 1,
      "code": "chargeAppliesTo.loan",
      "value": "Loan"
    },
    "chargeCalculationType": {
      "id": 1,
      "code": "chargeCalculationType.flat",
      "value": "Flat"
    },
    "chargePaymentMode": {
      "id": 0,
      "code": "chargepaymentmode.regular",
      "value": "Regular"
    },
    "amortizationPeriodType": {
      "id": "NONE",
      "code": "chargeAmortizationPeriodType.none",
      "value": "None"
    },
    "overdueInstallmentCharge": false
  }
]
```

```bash
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"name":"Lab Docs Service Fee","chargeAppliesTo":1,"chargeTimeType":2,
       "chargeCalculationType":1,"currencyCode":"USD","amount":5,
       "isActive":true,"penalty":false,"locale":"en"}' \
  "$API/charges"
```

**Response thật.** ```json
{
  "resourceId": 1
}
```

| Field | Nghĩa |
| :--- | :--- |
| `chargeAppliesTo` | `1` = loan, `2` = savings, `3` = client, `4` = share |
| `chargeTimeType` | `1` = disbursement, `2` = specified due date, `3` = savings activation… |
| `chargeCalculationType` | `1` = flat, `2` = % of amount, `3` = % of interest |
| `penalty` | `true` → vào GL penalty, ảnh hưởng xếp hạng nợ |

## 9. Thuế, product mix, lãi thả nổi

| Nhóm | Endpoint | Dùng khi |
| :--- | :--- | :--- |
| Tax component | `GET/POST/PUT /taxes/component` | thành phần thuế (VAT trên phí) |
| Tax group | `GET/POST/PUT /taxes/group` | gộp nhiều component |
| Product mix | `GET/POST/PUT/DELETE /loanproducts/{id}/productmix` | chặn/cho phép vay chéo sản phẩm |
| Floating rate | `GET/POST/PUT /floatingrates` | lãi suất tham chiếu thay đổi theo thời gian |
| Interest chart | `GET/POST/PUT/DELETE /interestratecharts` | bảng lãi theo bậc (dùng cho tiền gửi) |
| Chart slab | `…/interestratecharts/{id}/chartslabs` | từng bậc của bảng |
| Rate | `GET/POST/PUT /rates` | tỷ giá |

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/taxes/component"
curl -k -s -u mifos:password -H "$TENANT" "$API/floatingrates"
curl -k -s -u mifos:password -H "$TENANT" "$API/interestratecharts"
```

**Response thật (thuế).** ```json
[]
```

**Response thật (lãi thả nổi).** ```json
[]
```

**Response thật (bảng lãi).** ```json
{
  "timestamp": "2026-12-02T10:14:01.253Z",
  "status": 500,
  "error": "Internal Server Error",
  "path": "/fineract-provider/api/v1/interestratecharts"
}
```

## 10. Tiền gửi có kỳ hạn

| Product | Endpoint | Khác biệt |
| :--- | :--- | :--- |
| Fixed deposit | `/v1/fixeddepositproducts` | kỳ hạn cố định, tất toán một lần |
| Recurring deposit | `/v1/recurringdepositproducts` | gửi đều đặn, có `mandatoryRecommendedDepositAmount` |

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/fixeddepositproducts"
curl -k -s -u mifos:password -H "$TENANT" "$API/recurringdepositproducts"
```

**Response thật (FD).** ```json
[]
```

**Response thật (RD).** ```json
[]
```

## 11. Endpoint `products/{type}` — chưa dùng được trên lab này

Spec khai một lớp generic cho mọi loại product. Trên bản này, các giá trị `type` mà spec mô tả đều `404`, còn `loan` chạm được handler và lỗi:

| `GET /v1/products/{type}` | HTTP |
| :--- | :-: |
| `loans`, `savings`, `shares`, `fixeddeposits`, `recurringdeposits` | `404` |
| `loan` | `500` |

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/products/loan"
```

**Response thật.** ```json
{
  "timestamp": "2026-12-02T13:04:23.101Z",
  "status": 500,
  "error": "Internal Server Error",
  "path": "/fineract-provider/api/v1/products/loan"
}
```

**Điều này không ảnh hưởng UI.** Web-app gọi endpoint đặc thù, không gọi lớp generic:

```ts
// products/products.service.ts
getLoanProducts() { return this.http.get('/loanproducts'); }
```

Vì vậy tài liệu này dùng `/loanproducts`, `/savingsproducts`, `/fixeddepositproducts`, `/recurringdepositproducts` (mục 3–10) — đó là những gì chạy được, và cũng là những gì giao diện gọi.

## 12. UI: bấm ở đâu

| Việc | Đường click | Route |
| :--- | :--- | :--- |
| Sản phẩm vay | menu **Sản phẩm** → **Sản phẩm cho vay** | `#/products/loan-products` |
| Tạo sản phẩm vay | danh sách → **Tạo sản phẩm cho vay** | `#/products/loan-products/create` |
| Sản phẩm tiết kiệm | **Sản phẩm** → **Sản phẩm tiết kiệm** | `#/products/saving-products` |
| Phí | **Sản phẩm** → **Phí** | `#/products/charges` |
| Thuế | **Sản phẩm** → **Cấu hình thuế** | `#/products/tax-configurations/tax-components` |

<img src="images/ui/05-loan-products.webp" width="820" alt="Danh sách sản phẩm cho vay">

<img src="images/ui/05-loan-product-create.webp" width="820" alt="Form tạo sản phẩm cho vay">

<img src="images/ui/05-savings-products.webp" width="820" alt="Danh sách sản phẩm tiết kiệm">

<img src="images/ui/05-savings-product-create.webp" width="820" alt="Form tạo sản phẩm tiết kiệm">

<img src="images/ui/05-charges.webp" width="820" alt="Danh sách phí">

<img src="images/ui/05-tax-components.webp" width="820" alt="Thành phần thuế">

> Trong form tạo product, phần **Accounting** chính là `acc_product_mapping`. Bật `accountingRule = 2` rồi chọn đủ 6–10 tài khoản GL là điều kiện để chương 06/07 sinh được bút toán.

## 13. Bảng API ↔ UI ↔ DB

| API | UI | DB |
| :--- | :--- | :--- |
| `GET/POST /loanproducts` | `#/products/loan-products` | `m_loanproduct`, `acc_product_mapping` |
| `GET/POST /savingsproducts` | `#/products/saving-products` | `m_savingsproduct`, `acc_product_mapping` |
| `GET/POST /fixeddepositproducts` | `#/products/fixed-deposit-products` | `m_depositproduct` |
| `GET/POST /recurringdepositproducts` | `#/products/recurring-deposit-products` | `m_depositproduct` |
| `GET/POST /charges` | `#/products/charges` | `m_charge` |
| `GET/POST /taxes/component` | `#/products/tax-configurations/tax-components` | `m_tax_component` |
| `GET/POST /taxes/group` | `#/products/tax-configurations/tax-groups` | `m_tax_group` |
| `GET/POST /interestratecharts` | form tiết kiệm có bậc lãi | `m_interest_rate_chart`, `m_chart_slabs` |
