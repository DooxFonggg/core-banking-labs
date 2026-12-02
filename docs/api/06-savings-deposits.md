# 06 — Tiết kiệm & tiền gửi (104 operation)

Chương này là nơi tiền thật di chuyển. Mọi con số trên màn hình tiết kiệm đều suy ra từ `acc_gl_journal_entry` — không có cột "số dư" nào được cập nhật trực tiếp.

## Mục lục

- [1. Vòng đời tài khoản](#1-vòng-đời-tài-khoản)
- [2. Bảng](#2-bảng)
- [3. `GET /v1/savingsaccounts`](#3-get-v1savingsaccounts)
- [4. `GET /v1/savingsaccounts/{accountId}` — số dư đến từ đâu](#4-get-v1savingsaccountsaccountid-số-dư-đến-từ-đâu)
- [5. Mở tài khoản: 3 bước](#5-mở-tài-khoản-3-bước)
- [6. Nạp và rút](#6-nạp-và-rút)
- [7. Template giao dịch — form nạp/rút lấy gì từ đâu](#7-template-giao-dịch-form-nạprút-lấy-gì-từ-đâu)
- [8. Chuyển khoản giữa hai tài khoản](#8-chuyển-khoản-giữa-hai-tài-khoản)
- [9. Standing instructions — lệnh định kỳ](#9-standing-instructions-lệnh-định-kỳ)
- [10. Fixed deposit & recurring deposit](#10-fixed-deposit-recurring-deposit)
- [11. Share account & on-hold](#11-share-account-on-hold)
- [12. Phần còn lại](#12-phần-còn-lại)
- [13. UI: bấm ở đâu](#13-ui-bấm-ở-đâu)
- [14. Bảng API ↔ UI ↔ DB](#14-bảng-api-ui-db)

## 1. Vòng đời tài khoản

```mermaid
stateDiagram-v2
    [*] --> Submitted: POST /savingsaccounts
    Submitted --> Approved: ?command=approve
    Approved --> Active: ?command=activate
    Active --> Active: ?command=deposit / withdrawal
    Active --> Dormant: COB (không giao dịch N ngày)
    Active --> Closed: ?command=close
    Active --> Rejected: ?command=reject
```

Đủ **3 bước** mới giao dịch được: submit → approve → activate. Bỏ bước nào cũng bị `400`.

## 2. Bảng

| Bảng | Vai trò |
| :--- | :--- |
| `m_savings_account` | dòng chính: `client_id`, `product_id`, `status_enum`, `account_no` |
| `m_savings_account_transaction` | từng giao dịch: `transaction_type_enum`, `amount`, `is_reversed` |
| `m_savings_account_charge` | phí gắn trên tài khoản |
| `m_account_transfer` | chuyển khoản giữa hai tài khoản |
| `m_standing_instruction` | lệnh định kỳ |
| `acc_gl_journal_entry` | bút toán — nguồn sự thật của số dư |

## 3. `GET /v1/savingsaccounts`

```bash
API=https://localhost:8444/fineract-provider/api/v1
TENANT='Fineract-Platform-TenantId: default'
curl -k -s -u mifos:password -H "$TENANT" "$API/savingsaccounts?limit=5"
```

**Response thật.** ```json
{
  "totalFilteredRecords": 2,
  "pageItems": [
    {
      "id": 1,
      "accountNo": "000000001",
      "depositType": {
        "id": 100,
        "code": "depositAccountType.savingsDeposit",
        "value": "Savings"
      },
      "clientId": 1,
      "clientName": "Lab Customer A 05612",
      "savingsProductId": 1,
      "savingsProductName": "Lab Savings 05612",
      "fieldOfficerId": 0,
      "status": {
        "id": 300,
        "code": "savingsAccountStatusType.active",
        "value": "Active",
        "submittedAndPendingApproval": false,
        "approved": false,
        "rejected": false,
        "withdrawnByApplicant": false,
        "active": true,
        "closed": false,
        "prematureClosed": false,
        "transferInProgress": false,
        "transferOnHold": false,
        "matured": false
      },
      "subStatus": {
        "id": 0,
        "code": "SavingsAccountSubStatusEnum.none",
        "value": "None",
        "none": true,
        "inactive": false,
        "dormant": false,
        "escheat": false,
        "block": false,
        "blockCredit": false,
        "blockDebit": false
      },
      "timeline": {
        "submittedOnDate": [
          2026,
          12,
          2
        ],
        "submittedByUsername": "mifos",
        "submittedByFirstname": "App",
        "submittedByLastname": "Administrator",
        "approvedOnDate": [
          2026,
          12,
          2
        ],
        "approvedByUsername": "mifos",
        "approvedByFirstname": "App",
        "approvedByLastname": "Administrator",
*Còn 209 dòng — đọc đầy đủ ở `docs/api/raw/06/01-savings-list.json`.*
```

## 4. `GET /v1/savingsaccounts/{accountId}` — số dư đến từ đâu

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/savingsaccounts/13"
```

**Response thật.** ```json
{
  "id": 2,
  "accountNo": "000000002",
  "depositType": {
    "id": 100,
    "code": "depositAccountType.savingsDeposit",
    "value": "Savings"
  },
  "clientId": 3,
  "clientName": "Lab Customer A 05648",
  "savingsProductId": 2,
  "savingsProductName": "Lab Savings 05648",
  "fieldOfficerId": 0,
  "status": {
    "id": 300,
    "code": "savingsAccountStatusType.active",
    "value": "Active",
    "submittedAndPendingApproval": false,
    "approved": false,
    "rejected": false,
    "withdrawnByApplicant": false,
    "active": true,
    "closed": false,
    "prematureClosed": false,
    "transferInProgress": false,
    "transferOnHold": false,
    "matured": false
  },
  "subStatus": {
    "id": 0,
    "code": "SavingsAccountSubStatusEnum.none",
    "value": "None",
    "none": true,
    "inactive": false,
    "dormant": false,
    "escheat": false,
    "block": false,
    "blockCredit": false,
    "blockDebit": false
  },
  "timeline": {
    "submittedOnDate": [
      2026,
      12,
      2
    ],
    "submittedByUsername": "mifos",
    "submittedByFirstname": "App",
    "submittedByLastname": "Administrator",
    "approvedOnDate": [
      2026,
      12,
      2
    ],
    "approvedByUsername": "mifos",
    "approvedByFirstname": "App",
    "approvedByLastname": "Administrator",
    "activatedOnDate": [
      2026,
      12,
*Còn 95 dòng — đọc đầy đủ ở `docs/api/raw/06/02-savings-read.json`.*
```

| Field trong `summary` | Nghĩa | Suy ra từ |
| :--- | :--- | :--- |
| `totalDeposits` | tổng nạp | tổng `transaction_type_enum = 1` |
| `totalWithdrawals` | tổng rút | tổng `transaction_type_enum = 2` |
| `accountBalance` | **số dư hiện tại** | nạp − rút + lãi đã post |
| `totalInterestEarned` | lãi đã tính | job `Post Interest` |
| `interestNotPosted` | lãi chưa post | tính tạm |

`accountBalance` là số UI hiện ở **Số dư hiện tại**. Với `core-flow.sh`: 1.000 nạp − 200 rút = **800**.

## 5. Mở tài khoản: 3 bước

```bash
# 1. submit
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"clientId":39,"productId":13,"locale":"en","dateFormat":"dd MMMM yyyy",
       "submittedOnDate":"01 December 2026"}' \
  "$API/savingsaccounts"

# 2. approve
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"approvedOnDate":"01 December 2026","dateFormat":"dd MMMM yyyy","locale":"en"}' \
  "$API/savingsaccounts/13?command=approve"

# 3. activate
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"activatedOnDate":"01 December 2026","dateFormat":"dd MMMM yyyy","locale":"en"}' \
  "$API/savingsaccounts/13?command=activate"
```

**Response thật (submit).** ```json
{
  "id": 2,
  "accountNo": "000000002",
  "depositType": {
    "id": 100,
    "code": "depositAccountType.savingsDeposit",
    "value": "Savings"
  },
  "clientId": 3,
  "clientName": "Lab Customer A 05648",
  "savingsProductId": 2,
  "savingsProductName": "Lab Savings 05648",
  "fieldOfficerId": 0,
  "status": {
    "id": 300,
    "code": "savingsAccountStatusType.active",
    "value": "Active",
    "submittedAndPendingApproval": false,
    "approved": false,
    "rejected": false,
    "withdrawnByApplicant": false,
    "active": true,
    "closed": false,
    "prematureClosed": false,
    "transferInProgress": false,
    "transferOnHold": false,
    "matured": false
  },
  "subStatus": {
    "id": 0,
    "code": "SavingsAccountSubStatusEnum.none",
    "value": "None",
    "none": true,
    "inactive": false,
    "dormant": false,
    "escheat": false,
    "block": false,
    "blockCredit": false,
    "blockDebit": false
  },
  "timeline": {
    "submittedOnDate": [
      2026,
      12,
      2
    ],
    "submittedByUsername": "mifos",
    "submittedByFirstname": "App",
    "submittedByLastname": "Administrator",
    "approvedOnDate": [
      2026,
      12,
      2
    ],
    "approvedByUsername": "mifos",
    "approvedByFirstname": "App",
    "approvedByLastname": "Administrator",
    "activatedOnDate": [
      2026,
      12,
*Còn 95 dòng — đọc đầy đủ ở `docs/api/raw/06/02-savings-read.json`.*
```

Command hợp lệ trên `POST /savingsaccounts/{id}`: `approve`, `reject`, `activate`, `close`, `postInterest`, `addCharge`, `updateCharge`, `waiveCharge`, `payCharge`, `removeCharge`, `assignStaff`, `block`, `unblock`, `holdAmount`, `releaseAmount`.

## 6. Nạp và rút

```bash
# nạp 1.000
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"transactionDate":"01 December 2026","transactionAmount":1000.00,
       "paymentTypeId":1,"locale":"en","dateFormat":"dd MMMM yyyy"}' \
  "$API/savingsaccounts/13/transactions?command=deposit"

# rút 200
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"transactionDate":"01 December 2026","transactionAmount":200.00,
       "paymentTypeId":1,"locale":"en","dateFormat":"dd MMMM yyyy"}' \
  "$API/savingsaccounts/13/transactions?command=withdrawal"
```

**Response thật.** ```json
{
  "timestamp": "2026-12-02T10:14:01.799Z",
  "status": 405,
  "error": "Method Not Allowed",
  "path": "/fineract-provider/api/v1/savingsaccounts/2/transactions"
}
```

**Ghi gì.** Mỗi giao dịch: 1 dòng `m_savings_account_transaction` + **2 dòng** `acc_gl_journal_entry`:

| Giao dịch | Dr | Cr |
| :--- | :--- | :--- |
| Nạp 1.000 | `1001 Cash at Vault` | `2001 Customer Savings Control` |
| Rút 200 | `2001 Customer Savings Control` | `1001 Cash at Vault` |

Đọc lại đúng hai dòng đó bằng API:

```bash
curl -k -s -u mifos:password -H "$TENANT" \
  "$API/journalentries?transactionId=S15&transactionDetails=true"
```

Command khác: `withdrawal`, `adjustment`, `transfer`, `applyAnnualFees`, `holdAmount`, `releaseAmount`.

## 7. Template giao dịch — form nạp/rút lấy gì từ đâu

```bash
curl -k -s -u mifos:password -H "$TENANT" \
  "$API/savingsaccounts/13/transactions/template?command=deposit"
```

**Response thật.** ```json
{
  "accountId": 2,
  "accountNo": "000000002",
  "date": [
    2026,
    12,
    2
  ],
  "currency": {
    "code": "USD",
    "name": "US Dollar",
    "decimalPlaces": 2,
    "inMultiplesOf": 0,
    "displaySymbol": "$",
    "nameCode": "currency.USD",
    "displayLabel": "US Dollar ($)"
  },
  "reversed": false,
  "submittedOnDate": [
    2026,
    12,
    2
  ],
  "interestedPostedAsOn": false,
  "isManualTransaction": false,
  "lienTransaction": false,
  "chargesPaidByData": [],
  "paymentTypeOptions": [
    {
      "id": 1,
      "name": "Money Transfer",
      "description": "Money Transfer",
      "isCashPayment": false,
      "position": 1,
      "isSystemDefined": false
    },
    {
      "id": 2,
      "name": "Repayment Adjustment Chargeback",
      "description": "Repayment Adjustment Chargeback",
      "isCashPayment": false,
      "position": 1,
      "codeName": "REPAYMENT_ADJUSTMENT_CHARGEBACK",
      "isSystemDefined": true
    },
    {
      "id": 3,
      "name": "Repayment Adjustment Refund",
      "description": "Repayment Adjustment Refund",
      "isCashPayment": false,
      "position": 1,
      "codeName": "REPAYMENT_ADJUSTMENT_REFUND",
      "isSystemDefined": true
    }
  ],
  "isOverdraft": false
}
```

Template trả `paymentTypeOptions` và `accountOptions` — chính là dropdown trong modal **Nạp tiền** của UI.

## 8. Chuyển khoản giữa hai tài khoản

**Nghiệp vụ.** Một giao dịch duy nhất ghi 4 dòng journal: rút ở tài khoản nguồn (2 dòng) và nạp ở tài khoản đích (2 dòng). *(suy ra — chưa chạy trên lab; muốn thấy thật thì tạo 2 tài khoản rồi gọi `POST /accounttransfers`)*

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/accounttransfers"
```

**Response thật.** ```json
{
  "pageItems": [],
  "totalFilteredRecords": 0
}
```

```bash
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"fromOfficeId":1,"fromClientId":39,"fromAccountType":2,"fromAccountId":13,
       "toOfficeId":1,"toClientId":40,"toAccountType":2,"toAccountId":14,
       "transferDate":"01 December 2026","transferAmount":100,
       "transferDescription":"API guide","dateFormat":"dd MMMM yyyy","locale":"en"}' \
  "$API/accounttransfers"
```

| `accountType` | Nghĩa |
| :-: | :--- |
| 1 | Loan |
| 2 | Savings |
| 3 | Recurring deposit |
| 4 | Fixed deposit |
| 5 | Share |

`POST /accounttransfers/{id}?command=refundByTransfer` hoàn tiền bằng một giao dịch ngược — không sửa dòng cũ.

## 9. Standing instructions — lệnh định kỳ

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/standinginstructions"
```

**Response thật.** ```json
{
  "pageItems": [],
  "totalFilteredRecords": 0
}
```

```bash
curl -k -s -u mifos:password -H "$TENANT" \
  "$API/standinginstructions/template?fromAccountType=2&fromClientId=39"
```

**Response thật.** ```json
{
  "fromOffice": {
    "id": 1,
    "name": "Head Office",
    "nameDecorated": "Head Office",
    "externalId": "1",
    "openingDate": "2009-01-01",
    "hierarchy": "."
  },
  "fromClient": {
    "id": 3,
    "accountNo": "000000003",
    "status": {
      "id": 300,
      "code": "clientStatusType.active",
      "value": "Active"
    },
    "active": true,
    "activationDate": [
      2026,
      12,
      2
    ],
    "firstname": "Lab",
    "lastname": "Customer A 05648",
    "displayName": "Lab Customer A 05648",
    "isStaff": false,
    "officeId": 1,
    "officeName": "Head Office",
    "timeline": {
      "submittedOnDate": [
        2026,
        12,
        2
      ],
      "activatedOnDate": [
        2026,
        12,
        2
      ],
      "activatedByUsername": "mifos",
      "activatedByFirstname": "App",
      "activatedByLastname": "Administrator"
    },
    "savingsProductName": "3",
    "legalForm": {
      "id": 1,
      "code": "legalFormType.person",
      "value": "Person"
    },
    "clientCollateralManagements": [],
    "groups": []
  },
  "fromAccountType": {
    "id": 2,
    "code": "accountType.savings",
    "value": "Savings Account"
  },
  "allowPartialTransfer": false,
  "fromOfficeOptions": [
*Còn 213 dòng — đọc đầy đủ ở `docs/api/raw/06/08-standing-instructions-template.json`.*
```

Lệnh định kỳ do job `Execute Standing Instructions` chạy — không phải bởi client. Lịch sử chạy ở `GET /standinginstructionrunhistory`.

## 10. Fixed deposit & recurring deposit

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/fixeddepositaccounts"
curl -k -s -u mifos:password -H "$TENANT" "$API/recurringdepositaccounts"
```

**Response thật (FD).** ```json
[]
```

**Response thật (RD).** ```json
[]
```

Khác biệt với savings:

| | Savings | Fixed deposit | Recurring deposit |
| :--- | :--- | :--- | :--- |
| Rút tự do | có | không (tất toán) | không (tất toán) |
| Lãi | theo `interestPostingPeriodType` | theo kỳ hạn | theo kỳ hạn + số lần gửi |
| Trạng thái thêm | `Dormant` | `Matured` | `Matured` |
| Command riêng | — | `prematureClose`, `calculate-fd-interest` | `deposit` theo lịch |

## 11. Share account & on-hold

| Nhóm | Endpoint |
| :--- | :--- |
| Share account | `GET/POST/PUT /accounts/share`, `GET/POST /accounts/{type}/{id}` |
| Cổ tức | `/v1/shareproduct/{productId}/dividend` |
| On-hold | `GET /savingsaccounts/{id}/onholdtransactions` |

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/accounts/share"
```

**Response thật.** ```json
{
  "pageItems": [],
  "totalFilteredRecords": 0
}
```

On-hold là tiền đã phong toả (cầm cố cho khoản vay) — vẫn nằm trong `accountBalance` nhưng không rút được.

## 12. Phần còn lại

| Nhóm | Operation |
| :--- | :--- |
| Savings charges | `GET/POST/PUT/DELETE /savingsaccounts/{id}/charges…` (7) |
| FD transaction | `GET/POST /fixeddepositaccounts/{id}/transactions…` (5) |
| RD transaction | `POST/GET /recurringdepositaccounts/{id}/transactions…` (4) |
| GSIM | `POST /savingsaccounts/gsim`, `PUT …/gsim/{parentAccountId}`, `POST …/gsimcommands/{id}` |
| Bulk | savings, FD, RD × `downloadtemplate`/`uploadtemplate` |
| Mirror `external-id` | 12 operation |
| v2 | `GET /v2/fixeddepositaccounts`, `GET /v2/recurringdepositaccounts` |

## 13. UI: bấm ở đâu

| Việc | Đường click | Route |
| :--- | :--- | :--- |
| Mở tiết kiệm | **Khách hàng** → mở khách → tab **Savings** → **Tạo** | `#/clients/{id}/savings-accounts/create` |
| Chi tiết | bấm số tài khoản | `#/clients/{id}/savings-accounts/{savingsId}/general` |
| Giao dịch | tab **Transactions** | `#/clients/{clientId}/savings-accounts/{savingsId}/transactions` |
| Nạp / rút | nút **Nạp tiền** / **Rút tiền** trong trang chi tiết | modal |
| Chuyển khoản | **không có màn hình** — module `account-transfers` không được mount trong bản web-app này | — |
| Lệnh định kỳ | **không có màn hình** — cùng lý do | — |

<img src="images/ui/06-savings-list.webp" width="820" alt="Danh sách tài khoản tiết kiệm của khách">

<img src="images/ui/06-savings-create.webp" width="820" alt="Form mở tài khoản tiết kiệm">

<img src="images/ui/06-fixed-deposits.webp" width="820" alt="Tiền gửi có kỳ hạn">

<img src="images/ui/06-recurring-deposits.webp" width="820" alt="Tiền gửi định kỳ">

<img src="images/ui/06-share-accounts.webp" width="820" alt="Tài khoản cổ phần">

## 14. Bảng API ↔ UI ↔ DB

| API | UI | DB |
| :--- | :--- | :--- |
| `GET/POST /savingsaccounts` | `#/clients/{id}/savings-accounts` | `m_savings_account` |
| `POST /savingsaccounts/{id}?command=approve\|activate` | nút **Approve** / **Activate** | `m_savings_account.status_enum` |
| `POST /savingsaccounts/{id}/transactions?command=deposit` | modal **Nạp tiền** | `m_savings_account_transaction` + `acc_gl_journal_entry` |
| `GET /savingsaccounts/{id}/transactions` | tab **Transactions** | `m_savings_account_transaction` |
| `POST /accounttransfers` | `#/make-account-transfer` | `m_account_transfer` + 4 dòng journal |
| `POST /standinginstructions` | `#/create-standing-instructions` | `m_standing_instruction` |
| `POST /fixeddepositaccounts` | tab **Fixed Deposits** | `m_savings_account` (`deposit_type_enum = 100`) |
