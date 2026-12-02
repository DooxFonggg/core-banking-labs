# 03 — Khách hàng (78 operation)

Client là gốc của mọi quan hệ nghiệp vụ: không có client thì không có tài khoản, không có khoản vay. Chương này đi hết vòng đời đó.

## Mục lục

- [1. Vòng đời](#1-vòng-đời)
- [2. Bảng](#2-bảng)
- [3. `GET /v1/clients` — danh sách có phân trang](#3-get-v1clients-danh-sách-có-phân-trang)
- [4. `POST /v1/clients` — tạo hồ sơ](#4-post-v1clients-tạo-hồ-sơ)
- [5. `GET /v1/clients/{clientId}` — chi tiết](#5-get-v1clientsclientid-chi-tiết)
- [6. `PUT /v1/clients/{clientId}` — sửa hồ sơ](#6-put-v1clientsclientid-sửa-hồ-sơ)
- [7. `POST /v1/clients/{clientId}?command=activate`](#7-post-v1clientsclientidcommandactivate)
- [8. `GET /v1/clients/{clientId}/accounts`](#8-get-v1clientsclientidaccounts)
- [9. `GET /v1/clients/template` — schema form](#9-get-v1clientstemplate-schema-form)
- [10. KYC: identifier](#10-kyc-identifier)
- [11. Địa chỉ](#11-địa-chỉ)
- [12. Ghi chú, gia đình, tài liệu](#12-ghi-chú-gia-đình-tài-liệu)
- [13. Tìm kiếm](#13-tìm-kiếm)
- [14. Vì sao `DELETE` trả 403](#14-vì-sao-delete-trả-403)
- [15. Phần còn lại](#15-phần-còn-lại)
- [16. UI: bấm ở đâu](#16-ui-bấm-ở-đâu)
- [17. Bảng API ↔ UI ↔ DB](#17-bảng-api-ui-db)

## 1. Vòng đời

```mermaid
stateDiagram-v2
    [*] --> Pending: POST /clients (active=false)
    Pending --> Active: ?command=activate
    Pending --> Rejected: ?command=reject
    Pending --> Withdrawn: ?command=withdrawByClient
    Active --> Closed: ?command=close
    Pending --> [*]: DELETE /clients/{id}
    Active --> [*]: ✗ DELETE trả 403
```

Điểm cốt lõi: **chỉ client còn `Pending` mới xoá được**. Client đã `Active` phải `close`, và dòng trong `m_client` ở lại vĩnh viễn — đó là yêu cầu kiểm toán, không phải giới hạn kỹ thuật.

## 2. Bảng

| Bảng | Vai trò |
| :--- | :--- |
| `m_client` | dòng chính: `office_id`, `status_enum`, `activation_date`, `external_id` |
| `m_client_non_person` | thông tin pháp nhân khi `legalFormId != 1` |
| `m_client_address` | địa chỉ (n-n với `m_address_type`) |
| `m_client_identifier` | giấy tờ tuỳ thân (CCCD, passport) |
| `m_family_member` | người thân |
| `m_note` | ghi chú, dùng chung nhiều entity |
| `m_document` | file đính kèm |
| `m_client_transaction` | giao dịch cấp client (phí, điều chỉnh) |

## 3. `GET /v1/clients` — danh sách có phân trang

```bash
API=https://localhost:8444/fineract-provider/api/v1
TENANT='Fineract-Platform-TenantId: default'
curl -k -s -u mifos:password -H "$TENANT" "$API/clients?offset=0&limit=5&orderBy=id&sortOrder=DESC"
```

**Response thật.** ```json
{
  "pageItems": [
    {
      "id": 1,
      "accountNo": "000000001",
      "status": {
        "id": 300,
        "code": "clientStatusType.active",
        "value": "Active"
      },
      "subStatus": {
        "active": false,
        "mandatory": false
      },
      "active": true,
      "activationDate": [
        2026,
        12,
        2
      ],
      "firstname": "Lab",
      "lastname": "Customer A 05612",
      "displayName": "Lab Customer A 05612",
      "gender": {},
      "clientType": {},
      "clientClassification": {},
      "isStaff": false,
      "officeId": 1,
      "officeName": "Head Office",
      "timeline": {
        "submittedOnDate": [
          2026,
          12,
          2
        ],
        "submittedByUsername": "mifos",
        "submittedByFirstname": "App",
        "submittedByLastname": "Administrator",
        "activatedOnDate": [
          2026,
          12,
          2
        ],
        "activatedByUsername": "mifos",
        "activatedByFirstname": "App",
        "activatedByLastname": "Administrator"
      },
      "legalForm": {
        "id": 1,
        "code": "legalFormType.person",
        "value": "Person"
      },
      "clientNonPersonDetails": {
        "constitution": {},
        "mainBusinessLine": {}
      }
    },
    {
      "id": 2,
      "accountNo": "000000002",
*Còn 221 dòng — đọc đầy đủ ở `docs/api/raw/03/01-clients-list.json`.*
```

| Field | Nghĩa |
| :--- | :--- |
| `totalFilteredRecords` | tổng sau lọc |
| `pageItems[].accountNo` | số khách hàng, sinh từ `accountnumberformats` |
| `pageItems[].status.value` | `Pending` / `Active` / `Closed` / `Rejected` |
| `pageItems[].officeName` | chi nhánh quản lý |

## 4. `POST /v1/clients` — tạo hồ sơ

**Nghiệp vụ.** Đây là bước KYC: định danh một con người (hoặc pháp nhân) trước khi cho họ dùng sản phẩm.

```bash
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"officeId":1,"legalFormId":1,"firstname":"Lab","lastname":"Docs Customer",
       "active":false,"dateFormat":"dd MMMM yyyy","locale":"en"}' \
  "$API/clients"
```

| Field | Kiểu | Bắt buộc | Ghi chú |
| :--- | :--- | :-: | :--- |
| `officeId` | number | ✓ | chi nhánh quản lý |
| `legalFormId` | number | ✓ | `1` = Person, `2` = Entity |
| `firstname`, `lastname` | string | ✓ (Person) | `fullname` nếu là Entity |
| `active` | boolean | | `false` → `Pending`; `true` cần `activationDate` |
| `activationDate` | date | khi `active=true` | |
| `externalId` | string | | khoá từ hệ thống ngoài, unique |
| `mobileNo`, `emailAddress` | string | | |

**Response thật.** ```json
{
  "officeId": 1,
  "clientId": 7,
  "resourceId": 7
}
```

**Ghi gì.** `m_client` 1 dòng (`status_enum = 100` Pending), `m_client_non_person` nếu `legalFormId=2`.

## 5. `GET /v1/clients/{clientId}` — chi tiết

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/clients/39"
```

**Response thật.** ```json
{
  "id": 7,
  "accountNo": "000000007",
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
  "lastname": "Docs Customer",
  "displayName": "Lab Docs Customer",
  "isStaff": false,
  "officeId": 1,
  "officeName": "Head Office",
  "timeline": {
    "submittedOnDate": [
      2026,
      12,
      1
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
  "savingsProductName": "7",
  "legalForm": {
    "id": 1,
    "code": "legalFormType.person",
    "value": "Person"
  },
  "clientCollateralManagements": [],
  "groups": []
}
```

Response chứa `familyMembers`, `identifiers`, `address`, `clientNonPersonDetails` nếu đã có — web-app dùng chính response này để render tab **General**.

## 6. `PUT /v1/clients/{clientId}` — sửa hồ sơ

```bash
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -X PUT -d '{"mobileNo":"+84900000001","dateFormat":"dd MMMM yyyy","locale":"en"}' \
  "$API/clients/41"
```

**Response thật.** ```json
{
  "developerMessage": "The request caused a data integrity issue to be fired by the database.",
  "httpStatusCode": "403",
  "defaultUserMessage": "Client with mobileNo `+84900000001` already exists",
  "userMessageGlobalisationCode": "error.msg.client.duplicate.mobileNo",
  "errors": [
    {
      "developerMessage": "The request caused a data integrity issue to be fired by the database.",
      "defaultUserMessage": "Client with mobileNo `+84900000001` already exists",
      "userMessageGlobalisationCode": "error.msg.client.duplicate.mobileNo",
      "parameterName": "mobileNo",
      "args": [
        {
          "value": "+84900000001"
        }
      ]
    }
  ]
}
```

## 7. `POST /v1/clients/{clientId}?command=activate`

**Nghiệp vụ.** Chuyển `Pending → Active`. Chỉ client `Active` mới mở được tài khoản.

```bash
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"activationDate":"01 December 2026","dateFormat":"dd MMMM yyyy","locale":"en"}' \
  "$API/clients/41?command=activate"
```

**Response thật.** ```json
{
  "officeId": 1,
  "clientId": 7,
  "resourceId": 7
}
```

Các command khác trên cùng path: `close`, `reject`, `withdrawByClient`, `proposeTransfer`, `acceptTransfer`, `rejectTransfer`.

## 8. `GET /v1/clients/{clientId}/accounts`

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/clients/39/accounts"
```

**Response thật.** ```json
{
  "groupLoanIndividualMonitoringAccounts": [],
  "guarantorAccounts": [],
  "workingCapitalLoanAccounts": []
}
```

Trả 4 mảng: `loanAccounts`, `savingsAccounts`, `shareAccounts`, `recurringDepositAccounts` — đúng những tab web-app hiện dưới mục **Tài khoản**.

## 9. `GET /v1/clients/template` — schema form

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/clients/template"
```

**Response thật.** ```json
{
  "activationDate": [
    2026,
    12,
    2
  ],
  "isStaff": false,
  "officeId": 1,
  "officeOptions": [
    {
      "id": 1,
      "name": "Head Office",
      "nameDecorated": "Head Office"
    },
    {
      "id": 2,
      "name": "Lab Branch Docs 5956",
      "nameDecorated": "....Lab Branch Docs 5956"
    }
  ],
  "staffOptions": [
    {
      "id": 1,
      "firstname": "Lab",
      "lastname": "Officer",
      "displayName": "Officer, Lab",
      "officeId": 1,
      "officeName": "Head Office",
      "isLoanOfficer": true,
      "isActive": true,
      "joiningDate": "2026-12-01",
      "dateFormat": "dd MMMM yyyy"
    }
  ],
  "savingProductOptions": [
    {
      "id": 1,
      "name": "Lab Savings 05612",
      "withdrawalFeeForTransfers": false,
      "allowOverdraft": false,
      "periodicAccrualAccounting": false,
      "accrualBasedAccountingEnabled": false,
      "upfrontAccrualAccounting": false,
      "cashBasedAccountingEnabled": false
    },
    {
      "id": 2,
      "name": "Lab Savings 05648",
      "withdrawalFeeForTransfers": false,
      "allowOverdraft": false,
      "periodicAccrualAccounting": false,
      "accrualBasedAccountingEnabled": false,
      "upfrontAccrualAccounting": false,
      "cashBasedAccountingEnabled": false
    }
  ],
  "genderOptions": [],
  "clientTypeOptions": [],
  "clientClassificationOptions": [],
  "clientNonPersonConstitutionOptions": [],
*Còn 24 dòng — đọc đầy đủ ở `docs/api/raw/03/04-client-template.json`.*
```

Đây là cách Fineract để UI tự dựng form: template trả `officeOptions`, `staffOptions`, `genderOptions`… Web-app dùng đúng endpoint này ở `#/clients/create`.

## 10. KYC: identifier

```bash
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"documentTypeId":1,"documentKey":"079123456789","status":"Active",
       "description":"CCCD","dateFormat":"dd MMMM yyyy","locale":"en"}' \
  "$API/clients/41/identifiers"
```

**Response thật.** ```json
{
  "developerMessage": "Request was understood but caused a domain rule violation.",
  "httpStatusCode": "403",
  "defaultUserMessage": "Errors contain reason for domain rule violation.",
  "userMessageGlobalisationCode": "validation.msg.domain.rule.violation",
  "errors": [
    {
      "developerMessage": "Client Lab Docs Customerunder Head Office Branch already has a Passport with unique key 079123456789",
      "defaultUserMessage": "Client Lab Docs Customerunder Head Office Branch already has a Passport with unique key 079123456789",
      "userMessageGlobalisationCode": "error.msg.clientIdentifier.identityKey.duplicate",
      "parameterName": "id",
      "args": [
        {
          "value": "Lab Docs Customer"
        },
        {
          "value": "Head Office"
        },
        {
          "value": "Passport"
        },
        {
          "value": "079123456789"
        }
      ]
    }
  ]
}
```

`documentTypeId` trỏ tới `m_code_value` của code `ClientIdentifier`. Tab **Identities** trong UI chính là endpoint này.

## 11. Địa chỉ

```bash
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"addressTypeId":1,"street":"12 Nguyen Hue","townVillage":"District 1",
       "city":"Ho Chi Minh","countryId":1,"isActive":true}' \
  "$API/client/41/addresses"
```

**Response thật.** ```json
{
  "developerMessage": "The request was invalid. This typically will happen due to validation errors which are provided.",
  "httpStatusCode": "400",
  "defaultUserMessage": "Validation errors exist.",
  "userMessageGlobalisationCode": "validation.msg.validation.errors.exist",
  "errors": [
    {
      "developerMessage": "The parameter 'addressTypeId' is mandatory",
      "defaultUserMessage": "The parameter 'addressTypeId' is mandatory",
      "userMessageGlobalisationCode": "org.apache.fineract.portfolio.address.create.assertion.address-type-id-required",
      "parameterName": "addressTypeId",
      "args": []
    }
  ]
}
```

> Path là `/client/...` (số ít), không phải `/clients/...`. Đây là chỗ dễ gõ sai nhất của chương này.

## 12. Ghi chú, gia đình, tài liệu

```bash
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"note":"Created while writing the API guide"}' \
  "$API/clients/41/notes"
```

**Response thật.** ```json
{
  "entityId": 3,
  "officeId": 1,
  "resourceId": 3
}
```

| Nhóm | Endpoint | Bảng |
| :--- | :--- | :--- |
| Ghi chú | `/v1/{resourceType}/{resourceId}/notes` | `m_note` |
| Gia đình | `/v1/clients/{id}/familymembers` | `m_family_member` |
| Tài liệu | `/v1/{entityType}/{entityId}/documents` | `m_document` |
| Tài sản bảo đảm | `/v1/clients/{id}/collaterals` | `m_client_collateral` |
| Phí cấp client | `/v1/clients/{id}/charges` | `m_client_charge` |

`{resourceType}` nhận `clients`, `loans`, `savings`, `groups`… nên cùng một endpoint phục vụ nhiều entity.

## 13. Tìm kiếm

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/search?query=Lab&resource=clients"
```

**Response thật.** ```json
[
  {
    "entityId": 7,
    "entityAccountNo": "000000007",
    "entityName": "Lab Docs Customer",
    "entityType": "CLIENT",
    "parentId": 1,
    "parentName": "Head Office",
    "entityStatus": {
      "id": 300,
      "code": "clientStatusType.active",
      "value": "Active"
    },
    "subEntityType": "depositAccountType.invalid"
  },
  {
    "entityId": 6,
    "entityAccountNo": "000000006",
    "entityName": "Lab Docs Customer",
    "entityType": "CLIENT",
    "parentId": 1,
    "parentName": "Head Office",
    "entityMobileNo": "+84900000001",
    "entityStatus": {
      "id": 300,
      "code": "clientStatusType.active",
      "value": "Active"
    },
    "subEntityType": "depositAccountType.invalid"
  },
  {
    "entityId": 4,
    "entityAccountNo": "000000004",
    "entityName": "Lab Customer B 05648",
    "entityType": "CLIENT",
    "parentId": 1,
    "parentName": "Head Office",
    "entityStatus": {
      "id": 300,
      "code": "clientStatusType.active",
      "value": "Active"
    },
    "subEntityType": "depositAccountType.invalid"
  },
  {
    "entityId": 3,
    "entityAccountNo": "000000003",
    "entityName": "Lab Customer A 05648",
    "entityType": "CLIENT",
    "parentId": 1,
    "parentName": "Head Office",
    "entityStatus": {
      "id": 300,
      "code": "clientStatusType.active",
      "value": "Active"
    },
    "subEntityType": "depositAccountType.invalid"
  },
  {
    "entityId": 2,
*Còn 27 dòng — đọc đầy đủ ở `docs/api/raw/03/06-search.json`.*
```

| Endpoint | Dùng khi |
| :--- | :--- |
| `GET /search` | tìm nhanh theo tên/số tài khoản |
| `POST /search/advance` | tìm theo nhiều điều kiện, body là filter |
| `POST /v2/clients/search` | bản v2, trả `content[]` thay vì mảng phẳng |

## 14. Vì sao `DELETE` trả 403

```bash
curl -k -s -u mifos:password -H "$TENANT" -X DELETE "$API/clients/41"
```

**Response thật.** ```json
{
  "developerMessage": "Request was understood but caused a domain rule violation.",
  "httpStatusCode": "403",
  "defaultUserMessage": "Errors contain reason for domain rule violation.",
  "userMessageGlobalisationCode": "validation.msg.domain.rule.violation",
  "errors": [
    {
      "developerMessage": "Client with identifier 7 cannot be deleted as it is not in Pending state.",
      "defaultUserMessage": "Client with identifier 7 cannot be deleted as it is not in Pending state.",
      "userMessageGlobalisationCode": "error.msg.clients.cannot.be.deleted",
      "parameterName": "id",
      "args": [
        {
          "value": 7
        }
      ]
    }
  ]
}
```

Đây là hành vi đúng: Fineract chỉ cho xoá bản ghi chưa phát sinh giao dịch và còn `Pending`. Hệ quả với lab: **muốn dataset sạch phải `core-reset`**, không dọn bằng API được.

## 15. Phần còn lại

| Nhóm | Operation |
| :--- | :--- |
| Client transaction | `GET /clients/{id}/transactions`, `POST …/transactions/{transactionId}` (reverse) |
| Client charges | `GET/POST /clients/{id}/charges`, `POST …/{chargeId}` (waive/pay) |
| Family | `GET/POST/PUT/DELETE /clients/{id}/familymembers…` |
| Identifiers | `GET/POST/PUT/DELETE /clients/{id}/identifiers…` |
| Address | `GET/POST/PUT /client/{id}/addresses`, `GET /client/addresses/template` |
| Documents | `GET/POST/PUT/DELETE /{entityType}/{entityId}/documents…`, `GET …/attachment` |
| Notes | `GET/POST/PUT/DELETE /{resourceType}/{resourceId}/notes…` |
| Collateral | `GET/POST/PUT/DELETE /clients/{id}/collaterals…`, `GET /collateral-management` |
| Obligee | `GET /clients/{id}/obligeedetails` |
| Transfer | `GET /clients/{id}/transferproposaldate` |
| Bulk | `GET /clients/downloadtemplate`, `POST /clients/uploadtemplate` |
| Mirror `external-id` | 7 operation, cùng semantics với bản theo `id` |

## 16. UI: bấm ở đâu

| Việc | Đường click | Route |
| :--- | :--- | :--- |
| Danh sách | menu **Khách hàng** | `#/clients` |
| Tạo | danh sách → **Tạo khách hàng** | `#/clients/create` |
| Hồ sơ | bấm tên khách | `#/clients/{id}/general` |
| Giấy tờ | tab **Identities** | `#/clients/{id}/identities` |
| Địa chỉ | tab **Address** | `#/clients/{id}/address` |
| Ghi chú | tab **Notes** | `#/clients/{id}/notes` |
| Tìm kiếm | ô tìm ở thanh trên | `#/search` |

<img src="images/ui/03-clients-list.webp" width="820" alt="Danh sách khách hàng">

<img src="images/ui/03-client-create.webp" width="820" alt="Form tạo khách hàng">

## 17. Bảng API ↔ UI ↔ DB

| API | UI | DB |
| :--- | :--- | :--- |
| `GET /clients` | `#/clients` | `m_client` |
| `POST /clients` | `#/clients/create` | `m_client`, `m_client_non_person` |
| `GET /clients/{id}` | `#/clients/{id}/general` | `m_client` + các bảng con |
| `POST /clients/{id}?command=activate` | nút **Activate** | `m_client.status_enum`, `activation_date` |
| `GET /clients/{id}/accounts` | tab **Accounts** | `m_loan`, `m_savings_account`, `m_share_account` |
| `POST /clients/{id}/identifiers` | tab **Identities** | `m_client_identifier` |
| `POST /client/{id}/addresses` | tab **Address** | `m_client_address` |
| `GET /search` | ô tìm kiếm | `m_client` (LIKE) |
