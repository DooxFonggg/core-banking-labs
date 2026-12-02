# 02 — Tổ chức & master data (92 operation)

Master data là thứ **phải có trước** mọi giao dịch: không có office thì không tạo được client; không có currency thì không tạo được product; không có payment type thì không nạp tiền được.

## Mục lục

- [1. Bức tranh](#1-bức-tranh)
- [2. Offices — cây chi nhánh](#2-offices-cây-chi-nhánh)
- [3. Currencies](#3-currencies)
- [4. Codes & Code values — dropdown dữ liệu](#4-codes-code-values-dropdown-dữ-liệu)
- [5. Payment types](#5-payment-types)
- [6. Staff](#6-staff)
- [7. Holidays — ngày nghỉ ảnh hưởng lịch trả nợ](#7-holidays-ngày-nghỉ-ảnh-hưởng-lịch-trả-nợ)
- [8. Global configurations](#8-global-configurations)
- [9. Business date — ngày của ngân hàng](#9-business-date-ngày-của-ngân-hàng)
- [10. Scheduler jobs](#10-scheduler-jobs)
- [11. Working days & account number format](#11-working-days-account-number-format)
- [12. Phần còn lại của chương](#12-phần-còn-lại-của-chương)
- [13. UI: bấm ở đâu](#13-ui-bấm-ở-đâu)
- [14. Bảng API ↔ UI ↔ DB](#14-bảng-api-ui-db)

## 1. Bức tranh

```mermaid
flowchart TD
    O["offices<br/>cây chi nhánh"] --> S["staff"]
    O --> C["clients (ch.03)"]
    CUR["currencies"] --> P["products (ch.05)"]
    PT["paymenttypes"] --> T["transactions (ch.06/07)"]
    CODE["codes + codevalues"] --> F["form động, dropdown"]
    GC["configurations"] --> B["hành vi toàn hệ thống"]
    BD["businessdate"] --> EOD["EOD/COB (ch.09)"]
    JOB["jobs"] --> EOD
```

## 2. Offices — cây chi nhánh

`m_office` là bảng tự tham chiếu: `parent_id`. Mọi entity khác (`m_client`, `m_loan`, `m_savings_account`, `m_appuser`) trỏ về một office. Đây là ranh giới dữ liệu duy nhất trong Fineract — không có cột `tenant_id` ở các bảng nghiệp vụ.

### `GET /v1/offices`

```bash
API=https://localhost:8444/fineract-provider/api/v1
TENANT='Fineract-Platform-TenantId: default'
curl -k -s -u mifos:password -H "$TENANT" "$API/offices"
```

**Response thật.** ```json
[
  {
    "id": 1,
    "name": "Head Office",
    "nameDecorated": "Head Office",
    "externalId": "1",
    "openingDate": [
      2009,
      1,
      1
    ],
    "hierarchy": "."
  },
  {
    "id": 2,
    "name": "Lab Branch Docs 5956",
    "nameDecorated": "....Lab Branch Docs 5956",
    "openingDate": [
      2026,
      12,
      1
    ],
    "hierarchy": ".2.",
    "parentId": 1,
    "parentName": "Head Office"
  }
]
```

`hierarchy` là chuỗi `parent.name` nối bằng dấu chấm — dùng để vẽ cây mà không cần đệ quy.

### `POST /v1/offices`

```bash
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"name":"Lab Branch Docs","parentId":1,"openingDate":"01 December 2026",
       "dateFormat":"dd MMMM yyyy","locale":"en"}' \
  "$API/offices"
```

| Field | Kiểu | Bắt buộc | Ghi chú |
| :--- | :--- | :-: | :--- |
| `name` | string | ✓ | unique |
| `parentId` | number | ✓ | `1` = Head Office; bỏ trống = tạo root |
| `openingDate` | date | ✓ | theo `dateFormat`/`locale` |
| `externalId` | string | | khoá tra cứu từ hệ thống ngoài |

**Response thật.** ```json
{
  "officeId": 2,
  "resourceId": 2
}
```

**Ghi gì.** `m_office` 1 dòng; `hierarchy` và `office_number_of_generations` được tính lại cho cả cây con.

### Đọc một office

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/offices/1"
```

**Response thật.** ```json
{
  "id": 2,
  "name": "Lab Branch Docs 5956",
  "nameDecorated": "....Lab Branch Docs 5956",
  "openingDate": [
    2026,
    12,
    1
  ],
  "hierarchy": ".2.",
  "parentId": 1,
  "parentName": "Head Office"
}
```

## 3. Currencies

Fineract seed sẵn ~160 loại tiền nhưng chỉ **bật** những cái trong `m_organisation_currency`. Bật thêm là điều kiện để tạo product bằng loại tiền đó.

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/currencies"
```

**Response thật.** ```json
{
  "selectedCurrencyOptions": [
    {
      "code": "USD",
      "name": "US Dollar",
      "decimalPlaces": 2,
      "displaySymbol": "$",
      "nameCode": "currency.USD",
      "displayLabel": "US Dollar ($)"
    }
  ],
  "currencyOptions": [
    {
      "code": "AFN",
      "name": "Afghanistan Afghani",
      "decimalPlaces": 2,
      "nameCode": "currency.AFN",
      "displayLabel": "Afghanistan Afghani [AFN]"
    },
    {
      "code": "ALL",
      "name": "Albanian Lek",
      "decimalPlaces": 2,
      "nameCode": "currency.ALL",
      "displayLabel": "Albanian Lek [ALL]"
    },
    {
      "code": "DZD",
      "name": "Algerian Dinar",
      "decimalPlaces": 2,
      "nameCode": "currency.DZD",
      "displayLabel": "Algerian Dinar [DZD]"
    },
    {
      "code": "AOA",
      "name": "Angolan Kwanza",
      "decimalPlaces": 2,
      "nameCode": "currency.AOA",
      "displayLabel": "Angolan Kwanza [AOA]"
    },
    {
      "code": "ARS",
      "name": "Argentine Peso",
      "decimalPlaces": 2,
      "displaySymbol": "$",
      "nameCode": "currency.ARS",
      "displayLabel": "Argentine Peso ($)"
    },
    {
      "code": "AMD",
      "name": "Armenian Dram",
      "decimalPlaces": 2,
      "nameCode": "currency.AMD",
      "displayLabel": "Armenian Dram [AMD]"
    },
    {
      "code": "AWG",
      "name": "Aruban Guilder",
      "decimalPlaces": 2,
      "nameCode": "currency.AWG",
*Còn 1127 dòng — đọc đầy đủ ở `docs/api/raw/02/03-currencies-read.json`.*
```

`selectedCurrencyOptions` = đang bật, `currencyOptions` = có thể bật.

```bash
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -X PUT -d '{"currencies":["USD"]}' "$API/currencies"
```

**Response thật.** ```json
{
  "currencies": [
    "USD"
  ],
  "changes": {
    "currencies": [
      "USD"
    ]
  }
}
```

> `PUT /currencies` là *replace*: gửi `["USD"]` sẽ tắt mọi loại tiền khác. Product đang dùng loại tiền bị tắt vẫn tồn tại nhưng không tạo được account mới.

## 4. Codes & Code values — dropdown dữ liệu

`m_code` là một danh mục, `m_code_value` là các lựa chọn trong danh mục đó. UI đọc chúng để dựng dropdown (ví dụ `ClientIdentifier`, `Gender`, `MaritalStatus`).

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/codes" | head -40
```

**Response thật.** ```json
[
  {
    "id": 29,
    "name": "ADDRESS_TYPE",
    "systemDefined": true
  },
  {
    "id": 51,
    "name": "AddressType",
    "systemDefined": false
  },
  {
    "id": 7,
    "name": "AssetAccountTags",
    "systemDefined": true
  },
  {
    "id": 28,
    "name": "COUNTRY",
    "systemDefined": true
  },
  {
    "id": 22,
    "name": "CenterClosureReason",
    "systemDefined": true
  },
  {
    "id": 39,
    "name": "ChargeOffReasons",
    "systemDefined": true
  },
  {
    "id": 17,
    "name": "ClientClassification",
    "systemDefined": true
  },
  {
    "id": 14,
    "name": "ClientClosureReason",
    "systemDefined": true
  },
  {
    "id": 19,
    "name": "ClientRejectReason",
    "systemDefined": true
  },
  {
    "id": 18,
    "name": "ClientSubStatus",
    "systemDefined": true
  },
  {
    "id": 16,
    "name": "ClientType",
    "systemDefined": true
  },
  {
    "id": 20,
    "name": "ClientWithdrawReason",
    "systemDefined": true
*Còn 192 dòng — đọc đầy đủ ở `docs/api/raw/02/04-codes-list.json`.*
```

```bash
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"name":"LabDocsPurpose"}' "$API/codes"
```

**Response thật.** ```json
{
  "resourceId": 50
}
```

```bash
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"name":"Working capital","position":1,"isActive":true}' \
  "$API/codes/49/codevalues"
```

**Response thật.** ```json
{
  "resourceId": 50,
  "subResourceId": 23
}
```

**Ghi gì.** `m_code` / `m_code_value`; `position` quyết định thứ tự trong dropdown.

## 5. Payment types

`m_payment_type` là danh mục cách thức nhận/chi tiền. Mọi giao dịch tiết kiệm và khoản vay tham chiếu `paymentTypeId`.

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/paymenttypes"
```

**Response thật.** ```json
[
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
]
```

Seed mặc định có 3: `Cash` (1), `Cheque`, `Transfer`. `core-flow.sh` dùng `paymentTypeId: 1`.

## 6. Staff

```bash
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"officeId":1,"firstname":"Lab","lastname":"Officer","isLoanOfficer":true,
       "joiningDate":"01 December 2026","dateFormat":"dd MMMM yyyy","locale":"en"}' \
  "$API/staff"
```

**Response thật.** ```json
{
  "officeId": 1,
  "resourceId": 1
}
```

`isLoanOfficer: true` cho phép gán staff làm loan officer của khoản vay — cần cho `POST /loans` với `loanOfficerId`.

## 7. Holidays — ngày nghỉ ảnh hưởng lịch trả nợ

```bash
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"name":"Lab Docs Holiday","fromDate":"25 December 2026","toDate":"25 December 2026",
       "reschedulingType":1,"dateFormat":"dd MMMM yyyy","locale":"en"}' \
  "$API/holidays"
```

**Response thật.** ```json
{
  "timestamp": "2026-12-02T10:06:17.842Z",
  "status": 500,
  "error": "Internal Server Error",
  "path": "/fineract-provider/api/v1/holidays"
}
```

**Nghiệp vụ.** Khi một kỳ trả nợ rơi vào ngày nghỉ, `reschedulingType` quyết định dời lên hay xuống. Đây là lý do lịch trả nợ của hai khoản vay cùng điều kiện có thể khác ngày.

## 8. Global configurations

`c_configuration` là các cờ bật/tắt hành vi toàn hệ thống (~60 dòng).

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/configurations" | head -30
```

**Response thật.** ```json
{
  "globalConfiguration": [
    {
      "name": "maker-checker",
      "enabled": false,
      "value": 0,
      "id": 1,
      "trapDoor": false
    },
    {
      "name": "amazon-s3",
      "enabled": false,
      "value": 0,
      "id": 4,
      "trapDoor": false
    },
    {
      "name": "reschedule-future-repayments",
      "enabled": true,
      "value": 0,
      "id": 5,
      "trapDoor": false
    },
    {
      "name": "reschedule-repayments-on-holidays",
      "enabled": false,
      "value": 0,
      "id": 6,
      "trapDoor": false
    },
    {
      "name": "allow-transactions-on-holiday",
      "enabled": false,
      "value": 0,
      "id": 7,
      "trapDoor": false
    },
    {
      "name": "allow-transactions-on-non-workingday",
      "enabled": false,
      "value": 0,
      "id": 8,
      "trapDoor": false
    },
    {
      "name": "constraint-approach-for-datatables",
      "enabled": false,
      "value": 0,
      "id": 9,
      "trapDoor": false
    },
    {
      "name": "penalty-wait-period",
      "enabled": true,
      "value": 2,
      "id": 10,
      "trapDoor": false
    },
    {
      "name": "force-password-reset-days",
*Còn 647 dòng — đọc đầy đủ ở `docs/api/raw/02/08-configurations-list.json`.*
```

```bash
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -X PUT -d '{"enabled":false}' "$API/configurations/name/enable-business-date"
```

**Response thật.** ```json
{
  "resourceId": 44,
  "changes": {
    "enabled": true
  }
}
```

| Cờ hay dùng | Ý nghĩa |
| :--- | :--- |
| `enable-business-date` | dùng ngày nghiệp vụ thay ngày hệ thống |
| `maker-checker` | bắt buộc duyệt hai bước |
| `allow-transactions-on-holiday` | cho giao dịch ngày nghỉ |
| `allow-transactions-on-non-working-day` | cho giao dịch ngày không làm việc |

## 9. Business date — ngày của ngân hàng

**Nghiệp vụ.** Ngân hàng không dùng ngày của máy chủ. Một batch đêm có thể đang chạy cho ngày hôm qua; mọi giao dịch phải ghi theo *business date*.

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/businessdate"
```

**Response thật.** ```json
[
  {
    "description": "Business Date",
    "type": "BUSINESS_DATE",
    "date": [
      2026,
      12,
      2
    ]
  },
  {
    "description": "Close of Business Date",
    "type": "COB_DATE",
    "date": [
      2026,
      12,
      1
    ]
  }
]
```

```bash
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"type":"BUSINESS_DATE","date":"01 December 2026","dateFormat":"dd MMMM yyyy","locale":"en"}' \
  "$API/businessdate"
```

**Response thật.** ```json
{
  "description": "Business Date",
  "type": "BUSINESS_DATE",
  "date": [
    2026,
    12,
    2
  ],
  "changes": {
    "COB_DATE": [
      2026,
      12,
      1
    ],
    "BUSINESS_DATE": [
      2026,
      12,
      2
    ]
  }
}
```

`COB_DATE` là ngày của lần chạy COB gần nhất — hai con số này lệch nhau là dấu hiệu COB chưa chạy xong.

## 10. Scheduler jobs

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/jobs"
```

**Response thật.** ```json
[
  {
    "jobId": 2,
    "displayName": "Update Loan Arrears Ageing",
    "shortName": "LA_ARAG",
    "nextRunTime": "2026-12-02T18:31:00Z",
    "cronExpression": "0 1 0 1/1 * ? *",
    "active": true,
    "currentlyRunning": false
  },
  {
    "jobId": 4,
    "displayName": "Apply Annual Fee For Savings",
    "shortName": "SA_AANF",
    "nextRunTime": "2026-12-02T16:50:00Z",
    "cronExpression": "0 20 22 1/1 * ? *",
    "active": true,
    "currentlyRunning": false
  },
  {
    "jobId": 5,
    "displayName": "Apply Holidays To Loans",
    "shortName": "LA_AHOL",
    "nextRunTime": "2026-12-03T06:30:00Z",
    "cronExpression": "0 0 12 * * ?",
    "active": true,
    "currentlyRunning": false
  },
  {
    "jobId": 6,
    "displayName": "Post Interest For Savings",
    "shortName": "SA_PINT",
    "nextRunTime": "2026-12-02T18:30:00Z",
    "cronExpression": "0 0 0 1/1 * ? *",
    "active": true,
    "currentlyRunning": false
  },
  {
    "jobId": 7,
    "displayName": "Transfer Fee For Loans From Savings",
    "shortName": "LA_TFFS",
    "nextRunTime": "2026-12-02T18:31:00Z",
    "cronExpression": "0 1 0 1/1 * ? *",
    "active": true,
    "currentlyRunning": false
  },
  {
    "jobId": 8,
    "displayName": "Pay Due Savings Charges",
    "shortName": "SA_PDCH",
    "nextRunTime": "2026-12-03T06:30:00Z",
    "cronExpression": "0 0 12 * * ?",
    "active": true,
    "currentlyRunning": false
  },
  {
    "jobId": 9,
    "displayName": "Update Accounting Running Balances",
    "shortName": "ACC_RBAL",
    "nextRunTime": "2026-12-02T18:31:00Z",
*Còn 337 dòng — đọc đầy đủ ở `docs/api/raw/02/10-jobs-list.json`.*
```

| Field | Nghĩa |
| :--- | :--- |
| `shortName` | khoá ổn định, ví dụ `Update Non Performing Assets` |
| `cronExpression` | lịch chạy; rỗng = chưa hẹn giờ |
| `active` | job có đang chạy theo lịch không |
| `currentlyRunning` | có instance đang chạy ngay lúc này |

Chi tiết COB và cách chạy tay: chương 09.

## 11. Working days & account number format

| Operation | Mục đích |
| :--- | :--- |
| `GET /workingdays` | cấu hình ngày làm việc (`m_working_days`) |
| `PUT /workingdays` | đặt lại; body là 7 object, mỗi thứ trong tuần |
| `GET /accountnumberformats` | mẫu sinh số tài khoản, ví dụ `000000013` |

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/workingdays"
```

**Response thật.** ```json
{
  "id": 1,
  "recurrence": "FREQ=WEEKLY;INTERVAL=1;BYDAY=MO,TU,WE,TH,FR,SA,SU",
  "repaymentRescheduleType": {
    "id": 2,
    "code": "RepaymentRescheduleType.move.to.next.working.day",
    "value": "move to next working day"
  },
  "extendTermForDailyRepayments": false,
  "extendTermForRepaymentsOnHolidays": false,
  "repaymentRescheduleOptions": [
    {
      "id": 1,
      "code": "RepaymentRescheduleType.same.day",
      "value": "same day"
    },
    {
      "id": 2,
      "code": "RepaymentRescheduleType.move.to.next.working.day",
      "value": "move to next working day"
    },
    {
      "id": 3,
      "code": "RepaymentRescheduleType.move.to.next.repayment.meeting.day",
      "value": "move to next repayment meeting day"
    },
    {
      "id": 4,
      "code": "RepaymentRescheduleType.move.to.previous.working.day",
      "value": "move to previous working day"
    }
  ]
}
```

`GET /accountnumberformats` quyết định vì sao số tài khoản trong lab là `000000013`: format `prefix + zero-padded id`.

## 12. Phần còn lại của chương

| Nhóm | Operation | Ghi chú |
| :--- | :--- | :--- |
| Cache | `GET /caches`, `PUT /caches` | xoá cache permission/config sau khi sửa tay DB |
| Instance mode | `PUT /instance-mode` | `READ_ONLY` khi bảo trì |
| Entity mapping | `GET/POST/PUT/DELETE /entitytoentitymapping…` | nối entity cho data table |
| Field configuration | `GET /fieldconfiguration/{entity}` | bật/tắt field bắt buộc |
| Funds | `GET/POST/PUT /funds` | nguồn vốn cho khoản vay |
| Scheduler | `GET/POST /scheduler` | pause/resume toàn bộ job |
| Business step | `GET/PUT /jobs/{jobName}/steps` | cấu hình từng bước của job |
| Inline job | `POST /jobs/{jobName}/inline` | chạy job không theo lịch |
| Bulk Excel | `offices`, `staff` × `downloadtemplate`/`uploadtemplate` | tạo hàng loạt |

## 13. UI: bấm ở đâu

| Việc | Đường click | Route |
| :--- | :--- | :--- |
| Xem cây chi nhánh | **Tổ chức** → **Văn phòng** | `#/organization/offices` |
| Tạo chi nhánh | trang danh sách → **Tạo văn phòng** | `#/organization/offices/create` |
| Bật loại tiền | **Tổ chức** → **Tiền tệ** | `#/organization/currencies` |
| Danh mục mã | **Quản trị viên** → **Mã** | `#/system/codes` |
| Cấu hình hệ thống | **Quản trị viên** → **Cấu hình chung** | `#/system/configurations` |
| Job định kỳ | **Quản trị viên** → **Công việc theo lịch** | `#/system/manage-jobs` |

<img src="images/ui/02-offices.webp" width="820" alt="Danh sách văn phòng">

<img src="images/ui/02-office-create.webp" width="820" alt="Form tạo văn phòng">

<img src="images/ui/02-currencies.webp" width="820" alt="Cấu hình tiền tệ">

<img src="images/ui/02-codes.webp" width="820" alt="Danh mục mã">

<img src="images/ui/02-global-config.webp" width="820" alt="Cấu hình chung">

<img src="images/ui/02-scheduler.webp" width="820" alt="Công việc theo lịch">

## 14. Bảng API ↔ UI ↔ DB

| API | UI | DB |
| :--- | :--- | :--- |
| `GET/POST /offices` | `#/organization/offices` | `m_office` |
| `GET/PUT /currencies` | `#/organization/currencies` | `m_organisation_currency` |
| `GET/POST /codes`, `/codevalues` | `#/system/codes` | `m_code`, `m_code_value` |
| `GET /paymenttypes` | dropdown ở mọi form giao dịch | `m_payment_type` |
| `POST /staff` | **Tổ chức** → **Nhân viên** | `m_staff` |
| `GET/POST /holidays` | **Tổ chức** → **Ngày nghỉ** | `m_holiday` |
| `GET/PUT /configurations` | `#/system/configurations` | `c_configuration` |
| `GET/POST /businessdate` | thanh công cụ (nếu bật business date) | `m_business_date` |
| `GET /jobs` | `#/system/manage-jobs` | `job`, `job_run_history` |
