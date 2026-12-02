# 08 — Kế toán (49 operation)

Đây là chương giải thích **vì sao số dư đúng**. Mọi chương trước đều kết thúc ở đây: một giao dịch nghiệp vụ trở thành hai dòng trong `acc_gl_journal_entry`.

## Mục lục

- [1. Luồng từ giao dịch đến sổ cái](#1-luồng-từ-giao-dịch-đến-sổ-cái)
- [2. Bảng](#2-bảng)
- [3. `GET /v1/glaccounts` — Chart of Accounts](#3-get-v1glaccounts-chart-of-accounts)
- [4. `GET /v1/glaccounts/{glAccountId}`](#4-get-v1glaccountsglaccountid)
- [5. `POST /v1/glaccounts` — tạo tài khoản](#5-post-v1glaccounts-tạo-tài-khoản)
- [6. `GET /v1/journalentries` — đọc sổ cái](#6-get-v1journalentries-đọc-sổ-cái)
- [7. `GET /v1/journalentries?transactionId=…` — truy vết một giao dịch](#7-get-v1journalentriestransactionid-truy-vết-một-giao-dịch)
- [8. `POST /v1/journalentries` — bút toán nhập tay](#8-post-v1journalentries-bút-toán-nhập-tay)
- [9. Đảo bút toán](#9-đảo-bút-toán)
- [10. Accounting rules — bút toán theo sự kiện](#10-accounting-rules-bút-toán-theo-sự-kiện)
- [11. Mapping hoạt động tài chính → GL](#11-mapping-hoạt-động-tài-chính-gl)
- [12. Chốt sổ](#12-chốt-sổ)
- [13. Dự phòng rủi ro tín dụng](#13-dự-phòng-rủi-ro-tín-dụng)
- [14. Dồn tích theo kỳ](#14-dồn-tích-theo-kỳ)
- [15. Đối chiếu cân đối](#15-đối-chiếu-cân-đối)
- [16. UI: bấm ở đâu](#16-ui-bấm-ở-đâu)
- [17. Bảng API ↔ UI ↔ DB](#17-bảng-api-ui-db)

## 1. Luồng từ giao dịch đến sổ cái

```mermaid
flowchart LR
    A["POST /savingsaccounts/13/transactions<br/>?command=deposit"] --> B["m_savings_account_transaction"]
    B --> C["đọc acc_product_mapping<br/>của product"]
    C --> D["acc_gl_journal_entry<br/>Dr 1001 1000.00"]
    C --> E["acc_gl_journal_entry<br/>Cr 2001 1000.00"]
    D --> F["báo cáo tài chính"]
    E --> F
```

Fineract **không** lưu số dư tài khoản GL như một cột. Số dư là `SUM(debit) - SUM(credit)` trên `acc_gl_journal_entry`, có thể tính lại bất cứ lúc nào. Đó là lý do `core-journal.sh` assert được `Σ Dr == Σ Cr`.

## 2. Bảng

| Bảng | Vai trò |
| :--- | :--- |
| `acc_gl_account` | tài khoản kế toán: `gl_code`, `name`, `classification_enum`, `usage_enum` |
| `acc_gl_journal_entry` | **sổ cái**: mỗi dòng là một vế Dr hoặc Cr |
| `acc_product_mapping` | product ↔ GL account theo `financial_account_type` |
| `acc_accounting_rule` | bút toán tự động khi có sự kiện (nợ xấu…) |
| `acc_gl_closure` | chốt sổ theo kỳ |
| `acc_provisioning_*` | dự phòng rủi ro tín dụng |

## 3. `GET /v1/glaccounts` — Chart of Accounts

```bash
API=https://localhost:8444/fineract-provider/api/v1
TENANT='Fineract-Platform-TenantId: default'
curl -k -s -u mifos:password -H "$TENANT" "$API/glaccounts"
```

**Response thật.** ```json
[
  {
    "id": 1,
    "name": "1001 Cash at Vault",
    "glCode": "1001",
    "disabled": false,
    "manualEntriesAllowed": true,
    "type": {
      "id": 1,
      "code": "accountType.asset",
      "value": "ASSET"
    },
    "usage": {
      "id": 1,
      "code": "accountUsage.detail",
      "value": "DETAIL"
    },
    "description": "",
    "nameDecorated": "1001 Cash at Vault"
  },
  {
    "id": 3,
    "name": "1101 Loan Portfolio",
    "glCode": "1101",
    "disabled": false,
    "manualEntriesAllowed": true,
    "type": {
      "id": 1,
      "code": "accountType.asset",
      "value": "ASSET"
    },
    "usage": {
      "id": 1,
      "code": "accountUsage.detail",
      "value": "DETAIL"
    },
    "description": "",
    "nameDecorated": "1101 Loan Portfolio"
  },
  {
    "id": 4,
    "name": "2001 Customer Savings Control",
    "glCode": "2001",
    "disabled": false,
    "manualEntriesAllowed": true,
    "type": {
      "id": 2,
      "code": "accountType.liability",
      "value": "LIABILITY"
    },
    "usage": {
      "id": 1,
      "code": "accountUsage.detail",
      "value": "DETAIL"
    },
    "description": "",
    "nameDecorated": "2001 Customer Savings Control"
  },
  {
    "id": 5,
*Còn 37 dòng — đọc đầy đủ ở `docs/api/raw/08/01-glaccounts-list.json`.*
```

| `type` | Nghĩa | Tăng khi |
| :-: | :--- | :--- |
| 1 | ASSET | Dr |
| 2 | LIABILITY | Cr |
| 3 | EQUITY | Cr |
| 4 | INCOME | Cr |
| 5 | EXPENSE | Dr |

`usage`: `1` = DETAIL (ghi trực tiếp được), `2` = HEADER (chỉ để nhóm).

## 4. `GET /v1/glaccounts/{glAccountId}`

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/glaccounts/1"
```

**Response thật.** ```json
{
  "id": 1,
  "name": "1001 Cash at Vault",
  "glCode": "1001",
  "disabled": false,
  "manualEntriesAllowed": true,
  "type": {
    "id": 1,
    "code": "accountType.asset",
    "value": "ASSET"
  },
  "usage": {
    "id": 1,
    "code": "accountUsage.detail",
    "value": "DETAIL"
  },
  "description": "",
  "nameDecorated": "1001 Cash at Vault"
}
```

## 5. `POST /v1/glaccounts` — tạo tài khoản

```bash
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"name":"1001 Cash at Vault","glCode":"1001","type":1,
       "usage":1,"manualEntriesAllowed":true}' \
  "$API/glaccounts"
```

| Field | Bắt buộc | Ghi chú |
| :--- | :-: | :--- |
| `name` | ✓ | |
| `glCode` | ✓ | unique; lab dùng chính số làm code |
| `type` | ✓ | 1–5 như trên |
| `usage` | ✓ | `1` DETAIL, `2` HEADER |
| `parentId` | | khi tạo HEADER |
| `manualEntriesAllowed` | | `true` = được post tay qua `/journalentries` |

`core-flow.sh` tạo 5 tài khoản, idempotent theo `glCode`:

| `glCode` | Tên | type |
| :--- | :--- | :-: |
| 1001 | Cash at Vault | 1 ASSET |
| 1101 | Loan Portfolio | 1 ASSET |
| 2001 | Customer Savings Control | 2 LIABILITY |
| 4001 | Interest Income | 4 INCOME |
| 5001 | Interest Expense | 5 EXPENSE |

## 6. `GET /v1/journalentries` — đọc sổ cái

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/journalentries?limit=5"
```

**Response thật.** ```json
{
  "totalFilteredRecords": 20,
  "pageItems": [
    {
      "id": 1,
      "officeId": 1,
      "officeName": "Head Office",
      "glAccountName": "2001 Customer Savings Control",
      "glAccountId": 4,
      "glAccountCode": "2001",
      "glAccountType": {
        "id": 2,
        "code": "accountType.liability",
        "value": "LIABILITY"
      },
      "transactionDate": [
        2026,
        12,
        2
      ],
      "entryType": {
        "id": 1,
        "code": "journalEntryType.credit",
        "value": "CREDIT"
      },
      "amount": 1000.0,
      "currency": {
        "code": "USD",
        "name": "US Dollar",
        "decimalPlaces": 2,
        "displaySymbol": "$",
        "nameCode": "currency.USD",
        "displayLabel": "US Dollar ($)"
      },
      "transactionId": "S1",
      "manualEntry": false,
      "entityType": {
        "id": 2,
        "code": "productType.saving",
        "value": "SAVING"
      },
      "entityId": 1,
      "createdByUserId": 1,
      "createdDate": "2026-12-02T15:30:34.444951+05:30",
      "createdByUserName": "mifos",
      "reversed": false,
      "submittedOnDate": [
        2026,
        12,
        2
      ]
    },
    {
      "id": 2,
      "officeId": 1,
      "officeName": "Head Office",
      "glAccountName": "1001 Cash at Vault",
      "glAccountId": 1,
      "glAccountCode": "1001",
      "glAccountType": {
*Còn 190 dòng — đọc đầy đủ ở `docs/api/raw/08/04-journal-list.json`.*
```

| Tham số | Nghĩa |
| :--- | :--- |
| `officeId` | lọc theo chi nhánh |
| `glAccountId` | lọc theo tài khoản |
| `fromDate`, `toDate` | **bắt buộc kèm** `dateFormat` + `locale` |
| `transactionId` | `S15`, `L7` — mã giao dịch nguồn |
| `manualEntriesOnly` | chỉ bút toán nhập tay |
| `transactionDetails=true` | trả kèm chi tiết |

### Bẫy `locale` — lỗi thật đã gặp

Web-app gửi `locale` = mã ngôn ngữ đang chọn. Fineract chỉ nhận **mã trần**:

```bash
curl -k -s -u mifos:password -H "$TENANT" \
  "$API/journalentries?fromDate=01%20November%202026&toDate=02%20December%202026&dateFormat=dd%20MMMM%20yyyy&locale=en-US"
```

**Response thật.** ```json
{
  "developerMessage": "The request was invalid. This typically will happen due to validation errors which are provided.",
  "httpStatusCode": "400",
  "defaultUserMessage": "Validation errors exist.",
  "userMessageGlobalisationCode": "validation.msg.validation.errors.exist",
  "errors": [
    {
      "developerMessage": "The parameter `locale` has an invalid language value en-US .",
      "defaultUserMessage": "locale",
      "userMessageGlobalisationCode": "validation.msg.invalid.locale.format",
      "parameterName": "en-US",
      "args": []
    }
  ]
}
```

Đổi `locale=en-US` thành `locale=en` là chạy. Đây chính là lỗi làm màn hình **Journal Entries** trắng trang trên bản web-app cũ (xem [03-web-app-vi.md](../03-web-app-vi.md)).

## 7. `GET /v1/journalentries?transactionId=…` — truy vết một giao dịch

```bash
curl -k -s -u mifos:password -H "$TENANT" \
  "$API/journalentries?transactionId=S15&transactionDetails=true"
```

**Response thật.** ```json
{
  "totalFilteredRecords": 2,
  "pageItems": [
    {
      "id": 12,
      "officeId": 1,
      "officeName": "Head Office",
      "glAccountName": "2001 Customer Savings Control",
      "glAccountId": 4,
      "glAccountCode": "2001",
      "glAccountType": {
        "id": 2,
        "code": "accountType.liability",
        "value": "LIABILITY"
      },
      "transactionDate": [
        2026,
        12,
        2
      ],
      "entryType": {
        "id": 2,
        "code": "journalEntrytType.debit",
        "value": "DEBIT"
      },
      "amount": 200.0,
      "currency": {
        "code": "USD",
        "name": "US Dollar",
        "decimalPlaces": 2,
        "displaySymbol": "$",
        "nameCode": "currency.USD",
        "displayLabel": "US Dollar ($)"
      },
      "transactionId": "S4",
      "manualEntry": false,
      "entityType": {
        "id": 2,
        "code": "productType.saving",
        "value": "SAVING"
      },
      "entityId": 2,
      "createdByUserId": 1,
      "createdDate": "2026-12-02T15:30:59.073438+05:30",
      "createdByUserName": "mifos",
      "reversed": false,
      "transactionDetails": {
        "transactionId": 4,
        "paymentDetails": {
          "id": 12,
          "paymentType": {
            "id": 1,
            "name": "Money Transfer"
          },
          "accountNumber": "",
          "checkNumber": "",
          "routingCode": "",
          "receiptNumber": "",
          "bankNumber": ""
        },
*Còn 83 dòng — đọc đầy đủ ở `docs/api/raw/08/05-journal-by-transaction.json`.*
```

Đây là endpoint web-app gọi khi bấm icon sổ cái ở tab **Transactions** của tài khoản tiết kiệm (`#/journal-entry/view/S15`).

## 8. `POST /v1/journalentries` — bút toán nhập tay

**Nghiệp vụ.** Điều chỉnh không gắn với giao dịch khách hàng: chênh lệch quỹ, phân bổ chi phí, sửa sai.

```bash
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"officeId":1,"transactionDate":"01 December 2026",
       "dateFormat":"dd MMMM yyyy","locale":"en",
       "comments":"Manual adjustment","referenceNumber":"DOCS-1",
       "currencyCode":"USD","debitAccountId":1,"creditAccountId":4,"amount":10}' \
  "$API/journalentries"
```

| Field | Bắt buộc | Ghi chú |
| :--- | :-: | :--- |
| `officeId` | ✓ | |
| `transactionDate` | ✓ | kèm `dateFormat`/`locale` |
| `debitAccountId`, `creditAccountId` | ✓ | hai GL **khác nhau**, cả hai phải `manualEntriesAllowed` |
| `amount` | ✓ | |
| `currencyCode` | ✓ | |
| `comments`, `referenceNumber` | | |

**Response thật.** ```json
{
  "officeId": 1,
  "transactionId": "a35d308d04e3"
}
```

**Ghi gì.** 2 dòng `acc_gl_journal_entry` cùng `transaction_id`. Không sinh bảng nghiệp vụ nào.

## 9. Đảo bút toán

```bash
curl -k -s -u mifos:password -H "$TENANT" -X POST \
  "$API/journalentries/S15?command=reverse"
```

Không xoá dòng cũ — sinh cặp Dr/Cr ngược lại. Đây là lý do không bao giờ được `DELETE` journal entry.

## 10. Accounting rules — bút toán theo sự kiện

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/accountingrules"
```

**Response thật.** ```json
[]
```

Rule gắn một `officeId` + `accountToCredit`/`accountToDebit` với một sự kiện (`financialActivityId`), ví dụ "khi khoản vay bị xoá nợ, ghi vào chi phí xoá nợ".

## 11. Mapping hoạt động tài chính → GL

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/financialactivityaccounts"
```

**Response thật.** ```json
[]
```

Đây là mapping **cấp tổ chức** (khác mapping cấp product): dùng cho các hoạt động không thuộc product nào, ví dụ lãi tiền gửi của khách hàng tổ chức.

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/financialactivityaccounts/template"
```

**Response thật.** ```json
{
  "glAccountOptions": {
    "liabilityAccountOptions": [
      {
        "id": 4,
        "name": "2001 Customer Savings Control",
        "glCode": "2001",
        "disabled": false,
        "manualEntriesAllowed": true,
        "type": {
          "id": 2,
          "code": "accountType.liability",
          "value": "LIABILITY"
        },
        "usage": {
          "id": 1,
          "code": "accountUsage.detail",
          "value": "DETAIL"
        },
        "description": "",
        "nameDecorated": "2001 Customer Savings Control"
      }
    ],
    "expenseAccountOptions": [
      {
        "id": 6,
        "name": "5001 Interest Expense",
        "glCode": "5001",
        "disabled": false,
        "manualEntriesAllowed": true,
        "type": {
          "id": 5,
          "code": "accountType.expense",
          "value": "EXPENSE"
        },
        "usage": {
          "id": 1,
          "code": "accountUsage.detail",
          "value": "DETAIL"
        },
        "description": "",
        "nameDecorated": "5001 Interest Expense"
      }
    ],
    "assetAccountOptions": [
      {
        "id": 1,
        "name": "1001 Cash at Vault",
        "glCode": "1001",
        "disabled": false,
        "manualEntriesAllowed": true,
        "type": {
          "id": 1,
          "code": "accountType.asset",
          "value": "ASSET"
        },
        "usage": {
          "id": 1,
          "code": "accountUsage.detail",
          "value": "DETAIL"
*Còn 84 dòng — đọc đầy đủ ở `docs/api/raw/08/08-financial-activity-template.json`.*
```

## 12. Chốt sổ

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/glclosures"
```

**Response thật.** ```json
[]
```

`POST /glclosures` chốt một kỳ: từ ngày chốt trở về trước, không được post bút toán mới. Đây là cơ chế bảo vệ số liệu đã báo cáo.

## 13. Dự phòng rủi ro tín dụng

| Endpoint | Việc |
| :--- | :--- |
| `GET/POST/PUT/DELETE /provisioningcategory` | nhóm nợ (Substandard, Doubtful, Loss…) |
| `GET/POST/PUT/DELETE /provisioningcriteria` | tiêu chí: quá hạn bao nhiêu ngày → nhóm nào → tỷ lệ bao nhiêu |
| `GET/POST /provisioningentries` | bút toán dự phòng sinh ra |
| `GET /journalentries/provisioning` | journal của dự phòng |

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/provisioningcriteria"
```

**Response thật.** ```json
[]
```

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/provisioningentries"
```

**Response thật.** ```json
{
  "pageItems": [],
  "totalFilteredRecords": 0
}
```

## 14. Dồn tích theo kỳ

```bash
curl -k -s -u mifos:password -H "$TENANT" -X POST \
  -H "Content-Type: application/json" -d '{"tillDate":"01 December 2026","dateFormat":"dd MMMM yyyy","locale":"en"}' \
  "$API/runaccruals"
```

Chỉ có nghĩa khi product dùng `accountingRule=3` (periodic accrual). Với `accountingRule=2` (cash), gọi endpoint này trả về không có gì để dồn.

## 15. Đối chiếu cân đối

```bash
bash infra/scripts/core-journal.sh
```

Kết quả một lần chạy sạch:

```text
DATE        GL    ACCOUNT                      TYPE     AMOUNT
2026-12-01  2001  Customer Savings Control     CREDIT     1000.00
2026-12-01  1001  Cash at Vault                DEBIT      1000.00
2026-12-01  2001  Customer Savings Control     DEBIT       200.00
2026-12-01  1001  Cash at Vault                CREDIT      200.00
2026-12-01  1101  Loan Portfolio               DEBIT      5000.00
2026-12-01  1001  Cash at Vault                CREDIT     5000.00
2026-12-01  1101  Loan Portfolio               CREDIT      403.94
2026-12-01  4001  Interest Income              CREDIT       96.06
2026-12-01  1001  Cash at Vault                DEBIT       500.00
Total DEBIT : 7900.0
Total CREDIT: 7900.0
Balanced    : ok
```

Script assert `Σ Dr == Σ Cr` và `exit 1` nếu lệch — một cổng kiểm thật, không phải lời hứa.

## 16. UI: bấm ở đâu

| Việc | Đường click | Route |
| :--- | :--- | :--- |
| Chart of Accounts | menu **Kế toán** → **Biểu đồ tài khoản** | `#/accounting/chart-of-accounts` |
| Sổ cái | **Kế toán** → **Tìm kiếm các mục tạp chí** | `#/accounting/journal-entries` |
| Bút toán tay | **Kế toán** → **Tạo mục nhật ký** | `#/accounting/journal-entries/create` |
| Quy tắc kế toán | **Kế toán** → **Nguyên tắc kế toán** | `#/accounting/accounting-rules` |
| Chốt sổ | **Kế toán** → **Kết thúc bài viết** | `#/accounting/closing-entries` |
| Dự phòng | **Kế toán** → **Mục cung cấp** | `#/accounting/provisioning-entries` |

<img src="images/ui/08-chart-of-accounts.webp" width="820" alt="Biểu đồ tài khoản">

<img src="images/ui/08-journal-entries.webp" width="820" alt="Sổ cái bút toán">

<img src="images/ui/08-journal-create.webp" width="820" alt="Form tạo bút toán tay">

<img src="images/ui/08-accounting-rules.webp" width="820" alt="Quy tắc kế toán">

<img src="images/ui/08-closures.webp" width="820" alt="Chốt sổ">

<img src="images/ui/08-provisioning.webp" width="820" alt="Dự phòng">

> Màn hình **Tìm kiếm các mục tạp chí** gọi `GET /journalentries` với bộ lọc mặc định `fromDate` = một tháng trước, `toDate` = hôm nay. Ảnh trên chụp từ image `1.15`, bản đã đăng ký `localeVI` trong `web-app.component.ts`. Bản `1.14` ném `NG02100` ngay trong constructor vì `new DatePipe('vi')` chưa có locale → trang trắng, không có request nào. Chi tiết cơ chế ở mục 6.

## 17. Bảng API ↔ UI ↔ DB

| API | UI | DB |
| :--- | :--- | :--- |
| `GET/POST /glaccounts` | `#/accounting/chart-of-accounts` | `acc_gl_account` |
| `GET /journalentries` | `#/accounting/journal-entries` | `acc_gl_journal_entry` |
| `GET /journalentries?transactionId=` | `#/journal-entry/view/{S15\|L7}` | `acc_gl_journal_entry` |
| `POST /journalentries` | `#/accounting/journal-entries/create` | `acc_gl_journal_entry` |
| `GET/POST /accountingrules` | `#/accounting/accounting-rules` | `acc_accounting_rule` |
| `GET/POST /financialactivityaccounts` | `#/accounting/financial-activity-mappings` | `acc_financial_mapping` |
| `POST /glclosures` | `#/accounting/closing-entries` | `acc_gl_closure` |
| `GET/POST /provisioningentries` | `#/accounting/provisioning-entries` | `acc_provisioning_entry` |
