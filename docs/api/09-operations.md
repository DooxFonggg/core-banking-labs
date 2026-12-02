# 09 — Vận hành & tích hợp (163 operation)

Những gì chạy **quanh** giao dịch: quỹ tiền mặt, báo cáo, batch, hook, COB, maker-checker. Chương này cũng là nơi tập trung các endpoint cần cấu hình ngoài — 51 operation trong toàn bộ spec không chạy được trên lab.

## Mục lục

- [1. Bức tranh](#1-bức-tranh)
- [2. Teller & cashier — quỹ tiền mặt](#2-teller-cashier-quỹ-tiền-mặt)
- [3. Báo cáo](#3-báo-cáo)
- [4. Batch API](#4-batch-api)
- [5. Data tables — field tuỳ biến](#5-data-tables-field-tuỳ-biến)
- [6. Hooks — gọi ra hệ thống ngoài](#6-hooks-gọi-ra-hệ-thống-ngoài)
- [7. Notification, SMS, email](#7-notification-sms-email)
- [8. Maker-checker — duyệt hai bước](#8-maker-checker-duyệt-hai-bước)
- [9. Scheduler và COB](#9-scheduler-và-cob)
- [10. Audit](#10-audit)
- [11. Phần còn lại](#11-phần-còn-lại)
- [12. UI: bấm ở đâu](#12-ui-bấm-ở-đâu)
- [13. Bảng API ↔ UI ↔ DB](#13-bảng-api-ui-db)

## 1. Bức tranh

```mermaid
flowchart TD
    T["teller / cashier<br/>quỹ tiền mặt"] --> CASH["giao dịch tiền mặt"]
    R["reports / runreports"] --> BI["báo cáo vận hành"]
    B["batch API"] --> MASS["thao tác hàng loạt"]
    H["hooks"] --> EXT["hệ thống ngoài"]
    S["scheduler / COB"] --> EOD["cuối ngày: lãi, dư nợ, phân loại"]
    MC["maker-checker"] --> GATE["duyệt hai bước"]
    DT["data tables"] --> EXTRA["field tuỳ biến"]
```

## 2. Teller & cashier — quỹ tiền mặt

**Nghiệp vụ.** Giao dịch tiền mặt phải khớp với tiền trong két. Teller là điểm quỹ, cashier là người trực quỹ, `allocate` là bàn giao tiền đầu ngày, `settle` là kiểm quỹ cuối ngày.

```bash
API=https://localhost:8444/fineract-provider/api/v1
TENANT='Fineract-Platform-TenantId: default'
curl -k -s -u mifos:password -H "$TENANT" "$API/tellers"
```

**Response thật.** ```json
[]
```

| Endpoint | Việc |
| :--- | :--- |
| `POST /tellers` | tạo điểm quỹ: `{"officeId":1,"name":"Lab Teller","startDate":"..."}` |
| `POST /tellers/{id}/cashiers` | gán nhân viên: `{"staffId":1,"startDate":"..."}` |
| `POST /tellers/{id}/cashiers/{cid}/allocate` | bàn giao tiền: `{"currencyCode":"USD","txnAmount":1000,"txnDate":"..."}` |
| `POST /tellers/{id}/cashiers/{cid}/settle` | kiểm quỹ cuối ngày |
| `GET /tellers/{id}/cashiers/{cid}/summaryandtransactions` | tổng hợp và chi tiết |

`allocate` và `settle` đều ghi vào `acc_gl_journal_entry` — tiền rời kho là một bút toán thật, không phải ghi chú. *(suy ra: lab chưa tạo teller nên chưa chụp được; bảng `m_teller_transaction` là nơi lưu trước khi kết chuyển.)*

## 3. Báo cáo

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/reports"
```

**Response thật.** ```json
[
  {
    "id": 1,
    "reportName": "Client Listing",
    "reportType": "Table",
    "reportCategory": "Client",
    "description": "Individual Client Report    Lists the small number of defined fields on the client table.  Would expect to copy this   report and add any 'one to one' additional data for specific tenant needs.    Can be run for any size MFI but you'd expect it only to be run within a branch for   larger ones.  Depending on how many columns are displayed, there is probably is a limit of about 20/50k clients returned for html display (export to excel doesn't   have that client browser/memory impact).",
    "coreReport": true,
    "useReport": true,
    "reportParameters": [
      {
        "id": 1,
        "parameterId": 5,
        "parameterName": "OfficeIdSelectOne"
      }
    ]
  },
  {
    "id": 2,
    "reportName": "Client Loans Listing",
    "reportType": "Table",
    "reportCategory": "Client",
    "description": "Individual Client Report    Pretty   wide report that lists the basic details of client loans.      Can be run for any size MFI but you'd expect it only to be run within a branch for larger ones.    There is probably is a limit of about 20/50k clients returned for html display (export to excel doesn't have that client browser/memory impact).",
    "coreReport": true,
    "useReport": true,
    "reportParameters": [
      {
        "id": 2,
        "parameterId": 5,
        "parameterName": "OfficeIdSelectOne"
      },
      {
        "id": 3,
        "parameterId": 6,
        "parameterName": "loanOfficerIdSelectAll"
      },
      {
        "id": 4,
        "parameterId": 10,
        "parameterName": "currencyIdSelectAll"
      },
      {
        "id": 5,
        "parameterId": 20,
        "parameterName": "fundIdSelectAll"
      },
      {
        "id": 6,
        "parameterId": 25,
        "parameterName": "loanProductIdSelectAll"
      },
      {
        "id": 7,
        "parameterId": 26,
        "parameterName": "loanPurposeIdSelectAll"
      }
    ]
  },
  {
    "id": 5,
*Còn 2293 dòng — đọc đầy đủ ở `docs/api/raw/09/02-reports-list.json`.*
```

Seed có 87 báo cáo có sẵn (`m_report`). Ba nhóm:

| `reportType` | Chạy bằng | Ghi chú |
| :--- | :--- | :--- |
| `Table` | SQL trực tiếp | nhanh, không tham số phức tạp |
| `SQL` | câu SQL đầy đủ | linh hoạt nhất |
| `Chart` | sinh biểu đồ | |

```bash
curl -k -s -u mifos:password -H "$TENANT" \
  "$API/runreports/Client%20Listing?R_officeId=1"
```

**Response thật.** ```json
{
  "columnHeaders": [
    {
      "columnName": "Office/Branch",
      "columnType": "TEXT",
      "columnDisplayType": "TEXT",
      "isColumnNullable": false,
      "isColumnPrimaryKey": false,
      "isColumnUnique": false,
      "isColumnIndexed": false,
      "columnValues": []
    },
    {
      "columnName": "Client Account No.",
      "columnType": "VARCHAR",
      "columnDisplayType": "STRING",
      "isColumnNullable": false,
      "isColumnPrimaryKey": false,
      "isColumnUnique": false,
      "isColumnIndexed": false,
      "columnValues": []
    },
    {
      "columnName": "name",
      "columnType": "VARCHAR",
      "columnDisplayType": "STRING",
      "isColumnNullable": false,
      "isColumnPrimaryKey": false,
      "isColumnUnique": false,
      "isColumnIndexed": false,
      "columnValues": []
    },
    {
      "columnName": "Status",
      "columnType": "VARCHAR",
      "columnDisplayType": "STRING",
      "isColumnNullable": false,
      "isColumnPrimaryKey": false,
      "isColumnUnique": false,
      "isColumnIndexed": false,
      "columnValues": []
    },
    {
      "columnName": "Activation",
      "columnType": "DATE",
      "columnDisplayType": "DATE",
      "isColumnNullable": false,
      "isColumnPrimaryKey": false,
      "isColumnUnique": false,
      "isColumnIndexed": false,
      "columnValues": []
    },
    {
      "columnName": "External Id",
      "columnType": "VARCHAR",
      "columnDisplayType": "STRING",
      "isColumnNullable": false,
      "isColumnPrimaryKey": false,
      "isColumnUnique": false,
      "isColumnIndexed": false,
*Còn 90 dòng — đọc đầy đủ ở `docs/api/raw/09/13-runreports-client.json`.*
```

Tham số báo cáo có tiền tố `R_` (`R_officeId`, `R_fromDate`…). `GET /runreports/availableExports/{name}` trả các định dạng xuất được (`CSV`, `PDF`, `XLS`).

## 4. Batch API

**Nghiệp vụ.** Một request chứa nhiều thao tác, chạy tuần tự, trả kết quả từng bước. Dùng khi client ở xa và mỗi round-trip đắt.

```bash
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"requests":[
        {"requestId":1,"method":"GET","relativeUrl":"clients?limit=1"},
        {"requestId":2,"method":"GET","relativeUrl":"offices"}
      ]}' \
  "$API/batches"
```

| Field | Nghĩa |
| :--- | :--- |
| `requestId` | do client đặt, dùng để ghép kết quả |
| `relativeUrl` | **không** có `/v1` — batch tự thêm |
| `reference` | tham chiếu kết quả bước trước (`$.1.body.clientId`) |
| `headers` | header riêng cho bước đó |

Chỉ có **một** batch endpoint: `POST /v1/batches`. Đây là lý do tag `Batch API` chỉ có 1 operation.

### Trạng thái trên lab này: 500

```bash
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"requests":[{"requestId":1,"method":"GET","relativeUrl":"offices"}]}' \
  "$API/batches"
```

**Response thật.** ```json
{
  "timestamp": "2026-12-02T13:03:24.260Z",
  "status": 500,
  "error": "Internal Server Error",
  "path": "/fineract-provider/api/v1/batches"
}
```

Đo trên bản này: `500 Internal Server Error`, không có body lỗi — endpoint được mount nhưng lỗi trước khi trả về. Vì vậy mục này chỉ **mô tả** batch API, không chứng minh nó chạy được trên lab. Dùng khi cần biết hình dạng request đi tới một bản Fineract có batch hoạt động.

## 5. Data tables — field tuỳ biến

**Nghiệp vụ.** Ngân hàng luôn cần thêm field mà Fineract không có (nghề nghiệp, điểm tín dụng nội bộ). Data table là cơ chế thêm cột mà không sửa schema lõi.

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/datatables"
```

**Response thật.** ```json
[]
```

| Endpoint | Việc |
| :--- | :--- |
| `POST /datatables` | đăng ký: `{"datatableName":"client_extra","apptableName":"m_client","columns":[...]}` |
| `POST /datatables/register/{datatable}/{apptable}` | đăng ký từ body |
| `POST /datatables/{datatable}/{apptableId}` | ghi dữ liệu cho một bản ghi |
| `GET /datatables/{datatable}/{apptableId}` | đọc |
| `POST /datatables/{datatable}/query` | truy vấn có điều kiện |

Bảng vật lý sinh ra có tiền tố `x_`: `x_client_extra`. Đó là lý do trong `fineract_default` có các bảng `x_*`.

## 6. Hooks — gọi ra hệ thống ngoài

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/hooks"
```

**Response thật.** ```json
[]
```

| `eventType` | Kích hoạt khi |
| :--- | :--- |
| `CREATE` | tạo entity |
| `UPDATE` | sửa |
| `DELETE` | xoá |

`payloadUrl` là nơi Fineract POST tới. **Trên lab không có endpoint nhận → hook tạo được nhưng lần kích hoạt sẽ log lỗi.** Đây là nhóm `cần cấu hình` trong phụ lục A.

## 7. Notification, SMS, email

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/notifications"
curl -k -s -u mifos:password -H "$TENANT" "$API/sms"
curl -k -s -u mifos:password -H "$TENANT" "$API/email"
```

**Response thật (notification).** ```json
{
  "totalFilteredRecords": 0,
  "pageItems": []
}
```

**Response thật (sms).** ```json
[]
```

**Response thật (email).** ```json
[]
```

Cả ba cần provider cấu hình (`/system/external-services`, `/system/sms`, `/system/email`). Trên lab, danh sách rỗng là kết quả đúng.

## 8. Maker-checker — duyệt hai bước

**Nghiệp vụ.** Nguyên tắc "bốn mắt": người tạo không được tự duyệt. Bật bằng `PUT /permissions` (chương 01) cho từng loại thao tác.

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/makercheckers"
```

**Response thật.** ```json
[]
```

```bash
# duyệt
curl -k -s -u mifos:password -H "$TENANT" -X POST \
  -H "Content-Type: application/json" -d '{"actionName":"approve"}' \
  "$API/makercheckers/1"
```

Khi bật, một `POST /clients` **không** tạo client ngay: nó tạo một dòng trong `m_maker_checker` chờ duyệt. Response trả `{"resourceId": null}` kèm thông báo — dấu hiệu dễ nhầm nhất khi bật cờ này.

## 9. Scheduler và COB

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/scheduler"
```

**Response thật.** ```json
{
  "active": true
}
```

```bash
# tạm dừng toàn bộ job
curl -k -s -u mifos:password -H "$TENANT" -X POST \
  -H "Content-Type: application/json" -d '{"command":"stop"}' "$API/scheduler"
```

| Job quan trọng | `shortName` | Việc |
| :--- | :--- | :--- |
| Post interest | `Post Interest` | tính và post lãi tiết kiệm |
| Update NPA | `Update Non Performing Assets` | chuyển khoản vay sang nợ xấu |
| Add accrual | `Add Periodic Accrual Transactions` | bút toán dồn tích |
| Execute standing instruction | `Execute Standing Instructions` | chạy lệnh định kỳ |
| Generate report mailing | `Generate Report Mailing Jobs` | gửi báo cáo định kỳ |

Chạy tay một job:

```bash
curl -k -s -u mifos:password -H "$TENANT" -X POST \
  -H "Content-Type: application/json" -d '{}' "$API/jobs/1?command=executeJob"
```

## 10. Audit

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/audits?limit=5"
```

**Response thật.** ```json
[
  {
    "id": 73,
    "actionName": "CREATE",
    "entityName": "JOURNALENTRY",
    "maker": "mifos",
    "madeOnDate": 1796206418082,
    "processingResult": "Processed",
    "officeName": "Head Office",
    "url": "/journalentries/template",
    "ip": "",
    "officeId": 1,
    "transactionId": "a35d308d04e3"
  },
  {
    "id": 72,
    "actionName": "CREATE",
    "entityName": "JOURNALENTRY",
    "maker": "mifos",
    "madeOnDate": 1796206375868,
    "processingResult": "Error",
    "url": "/journalentries/template",
    "ip": ""
  },
  {
    "id": 71,
    "actionName": "DELETE",
    "entityName": "CLIENT",
    "resourceId": 7,
    "maker": "mifos",
    "madeOnDate": 1796206075954,
    "processingResult": "Error",
    "clientName": "Lab Docs Customer",
    "clientId": 7,
    "url": "/clients/7",
    "ip": "",
    "submittedClientId": 7,
    "submittedResourceId": 7
  },
  {
    "id": 70,
    "actionName": "CREATE",
    "entityName": "CODEVALUE",
    "resourceId": 51,
    "subresourceId": 24,
    "maker": "mifos",
    "madeOnDate": 1796206074619,
    "processingResult": "Processed",
    "url": "/codes/51/codevalues/template",
    "ip": "",
    "submittedResourceId": 51
  },
  {
    "id": 69,
    "actionName": "CREATE",
    "entityName": "CODE",
    "resourceId": 51,
    "maker": "mifos",
    "madeOnDate": 1796206074206,
    "processingResult": "Processed",
*Còn 961 dòng — đọc đầy đủ ở `docs/api/raw/09/04-audits-list.json`.*
```

`m_audit` ghi mọi thao tác ghi: ai, khi nào, `processingResult`, và `commandAsJson` (body gốc). Đây là nguồn của màn hình **Audit Trails** và của maker-checker.

## 11. Phần còn lại

| Nhóm | Operation | Lab |
| :--- | :--- | :--- |
| Teller CRUD | 5 | ok |
| Cashier | 7 | ok |
| Report CRUD | 6 | ok |
| Report mailing job | 6 + history | cần SMTP |
| Entity data table check | 4 | ok |
| Survey / SPM | 12 + 3 + 3 | cần cấu hình |
| Adhoc query | 6 | ok |
| Bulk import | 3 | cần file |
| External services / events | 2 + 2 | cần cấu hình |
| Email (untagged) | 19 | cần SMTP |
| SMS campaign (untagged) | 8 | cần provider |
| `application.wadl` | 2 | ok |
| Internal COB | 3 | ok |
| `GET /v2/audits` | 1 | ok |

## 12. UI: bấm ở đâu

| Việc | Đường click | Route |
| :--- | :--- | :--- |
| Báo cáo | menu **Báo cáo** | `#/reports` |
| Data table | **Quản trị viên** → **Bảng dữ liệu** | `#/system/data-tables` |
| Hook | **Quản trị viên** → **Hooks** | `#/system/hooks` |
| Dịch vụ ngoài | **Quản trị viên** → **Dịch vụ bên ngoài** | `#/system/external-services` |
| Maker-checker | **Quản trị viên** → **Vai trò và phân quyền** → tab duyệt | `#/system/roles-and-permissions` |
| Audit | **Quản trị viên** → **Audit Trails** | `#/system/audit-trails` |

<img src="images/ui/09-reports.webp" width="820" alt="Danh sách báo cáo">

<img src="images/ui/09-data-tables.webp" width="820" alt="Bảng dữ liệu">

<img src="images/ui/09-hooks.webp" width="820" alt="Hooks">

<img src="images/ui/09-external-services.webp" width="820" alt="Dịch vụ bên ngoài">

## 13. Bảng API ↔ UI ↔ DB

| API | UI | DB |
| :--- | :--- | :--- |
| `GET/POST /tellers` | **Tổ chức** → **Quỹ** | `m_teller`, `m_cashier` |
| `POST …/allocate`, `…/settle` | màn hình quỹ | `m_teller_transaction` + journal |
| `GET /reports` | `#/reports` | `m_report` |
| `GET /runreports/{name}` | bấm chạy báo cáo | đọc trực tiếp |
| `POST /batches` | — | không ghi riêng |
| `GET/POST /datatables` | `#/system/data-tables` | `x_<name>` |
| `GET/POST /hooks` | `#/system/hooks` | `m_hook` |
| `GET /notifications` | chuông thông báo | `m_notification` |
| `GET /makercheckers` | tab duyệt | `m_maker_checker` |
| `POST /scheduler` | `#/system/manage-jobs` | `job` |
| `GET /audits` | `#/system/audit-trails` | `m_audit` |
