# 04 — Nhóm, trung tâm, thu tiền (40 operation)

Mô hình "group lending" (cho vay theo nhóm) là lý do tồn tại của chương này: một nhóm tiết kiệm 20 người họp hàng tuần, một cán bộ tín dụng đến thu tiền một lần, rồi phân bổ về từng người.

## Mục lục

- [1. Cây phân cấp](#1-cây-phân-cấp)
- [2. `GET /v1/groups`](#2-get-v1groups)
- [3. `POST /v1/groups`](#3-post-v1groups)
- [4. `GET /v1/groups/{groupId}`](#4-get-v1groupsgroupid)
- [5. `POST /v1/groups/{groupId}?command=activate`](#5-post-v1groupsgroupidcommandactivate)
- [6. `GET /v1/grouplevels`](#6-get-v1grouplevels)
- [7. Centers](#7-centers)
- [8. Lịch họp và cuộc họp](#8-lịch-họp-và-cuộc-họp)
- [9. Collection sheet — bảng thu tiền](#9-collection-sheet-bảng-thu-tiền)
- [10. Phần còn lại](#10-phần-còn-lại)
- [11. UI: bấm ở đâu](#11-ui-bấm-ở-đâu)
- [12. Bảng API ↔ UI ↔ DB](#12-bảng-api-ui-db)

## 1. Cây phân cấp

```mermaid
flowchart TD
    O["Office"] --> C["Center<br/>(nhóm cấp cao)"]
    C --> G["Group"]
    G --> M["Member (client)"]
    G --> MEET["Meeting / Calendar"]
    MEET --> CS["Collection Sheet<br/>(bảng thu tiền)"]
```

`m_group` giữ **cả** center và group trong cùng một bảng, phân biệt bằng `level_id`:

| `level_id` | Loại | Bảng |
| :-: | :--- | :--- |
| 1 | Center | `m_group` (`level_id = 1`) |
| 2+ | Group | `m_group` (`level_id > 1`) |

Đó là lý do hai API `/groups` và `/centers` có response gần giống nhau: chúng là hai view của cùng một bảng.

## 2. `GET /v1/groups`

```bash
API=https://localhost:8444/fineract-provider/api/v1
TENANT='Fineract-Platform-TenantId: default'
curl -k -s -u mifos:password -H "$TENANT" "$API/groups"
```

**Response thật.** ```json
[
  {
    "id": 1,
    "accountNo": "000000001",
    "name": "Lab Docs Group",
    "status": {
      "id": 100,
      "code": "clientStatusType.pending",
      "value": "Pending"
    },
    "active": false,
    "officeId": 1,
    "officeName": "Head Office",
    "hierarchy": ".1.",
    "groupLevel": "2",
    "timeline": {
      "submittedOnDate": [
        2026,
        12,
        2
      ],
      "submittedByUsername": "mifos",
      "submittedByFirstname": "App",
      "submittedByLastname": "Administrator"
    },
    "childGroup": false
  },
  {
    "id": 5,
    "accountNo": "000000005",
    "name": "Lab Docs Group 6277",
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
    "officeId": 1,
    "officeName": "Head Office",
    "hierarchy": ".5.",
    "groupLevel": "2",
    "timeline": {
      "submittedOnDate": [
        2026,
        12,
        1
      ],
      "submittedByUsername": "mifos",
      "submittedByFirstname": "App",
      "submittedByLastname": "Administrator",
      "activatedOnDate": [
        2026,
        12,
        2
      ],
*Còn 7 dòng — đọc đầy đủ ở `docs/api/raw/04/01-groups-list.json`.*
```

## 3. `POST /v1/groups`

```bash
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"name":"Lab Docs Group","officeId":1,"active":false,
       "activationDate":"01 December 2026","dateFormat":"dd MMMM yyyy","locale":"en"}' \
  "$API/groups"
```

| Field | Bắt buộc | Ghi chú |
| :--- | :-: | :--- |
| `name` | ✓ | unique trong office |
| `officeId` | ✓ | |
| `active` | | `false` → `Pending` |
| `activationDate` | khi `active=true` | |
| `staffId` | | cán bộ phụ trách |

**Response thật.** ```json
{
  "resourceId": 5,
  "officeId": 1,
  "groupId": 5
}
```

**Ghi gì.** `m_group` 1 dòng với `level_id` suy ra từ cấu hình `grouplevels`.

## 4. `GET /v1/groups/{groupId}`

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/groups/1"
```

**Response thật.** ```json
{
  "id": 5,
  "accountNo": "000000005",
  "name": "Lab Docs Group 6277",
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
  "officeId": 1,
  "officeName": "Head Office",
  "hierarchy": ".5.",
  "groupLevel": "2",
  "timeline": {
    "submittedOnDate": [
      2026,
      12,
      1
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
  "childGroup": false
}
```

## 5. `POST /v1/groups/{groupId}?command=activate`

```bash
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"activationDate":"01 December 2026","dateFormat":"dd MMMM yyyy","locale":"en"}' \
  "$API/groups/1?command=activate"
```

**Response thật.** ```json
{
  "resourceId": 5,
  "officeId": 1,
  "groupId": 5
}
```

Command khác trên cùng path: `associateClients` (thêm thành viên), `disassociateClients`, `unassignStaff`, `close`, `saveCollectionSheet`.

## 6. `GET /v1/grouplevels`

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/grouplevels"
```

**Response thật.** ```json
[
  {
    "levelId": 1,
    "levelName": "Center",
    "childLevelId": 2,
    "childLevelName": "Group",
    "superParent": true,
    "recursable": true,
    "canHaveClients": false
  },
  {
    "levelId": 2,
    "levelName": "Group",
    "parentLevelId": 1,
    "parentLevelName": "Center",
    "superParent": false,
    "recursable": false,
    "canHaveClients": true
  }
]
```

Seed mặc định có 3 level: `Center` (1), `Group` (2), `Sub-Group` (3).

## 7. Centers

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/centers"
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"name":"Lab Docs Center","officeId":1,"active":false,
       "activationDate":"01 December 2026","dateFormat":"dd MMMM yyyy","locale":"en"}' \
  "$API/centers"
```

**Response thật (danh sách).** ```json
[
  {
    "id": 2,
    "accountNo": "000000002",
    "name": "Lab Docs Center",
    "officeId": 1,
    "officeName": "Head Office",
    "hierarchy": ".2.",
    "status": {
      "id": 100,
      "code": "groupingStatusType.pending",
      "value": "Pending"
    },
    "active": false,
    "timeline": {
      "submittedOnDate": [
        2026,
        12,
        2
      ],
      "submittedByUsername": "mifos",
      "submittedByFirstname": "App",
      "submittedByLastname": "Administrator"
    }
  },
  {
    "id": 6,
    "accountNo": "000000006",
    "name": "Lab Docs Center 6277",
    "officeId": 1,
    "officeName": "Head Office",
    "hierarchy": ".6.",
    "status": {
      "id": 100,
      "code": "groupingStatusType.pending",
      "value": "Pending"
    },
    "active": false,
    "timeline": {
      "submittedOnDate": [
        2026,
        12,
        1
      ],
      "submittedByUsername": "mifos",
      "submittedByFirstname": "App",
      "submittedByLastname": "Administrator"
    }
  }
]
```

**Response thật (tạo).** ```json
{
  "resourceId": 6,
  "officeId": 1,
  "groupId": 6
}
```

`GET /centers/{centerId}/accounts` trả toàn bộ tài khoản của mọi thành viên — dùng cho màn hình thu tiền.

## 8. Lịch họp và cuộc họp

`m_calendar` là *định nghĩa* lịch (họp thứ mấy, mấy tuần một lần), `m_meeting` là từng buổi cụ thể.

| Endpoint | Việc |
| :--- | :--- |
| `GET /{entityType}/{entityId}/calendars` | danh sách lịch của group/center |
| `POST /{entityType}/{entityId}/calendars` | tạo lịch (`frequency`, `interval`, `repeating`, `startDate`) |
| `GET /{entityType}/{entityId}/meetings` | các buổi đã sinh |
| `POST /{entityType}/{entityId}/meetings` | tạo buổi thủ công |
| `POST /{entityType}/{entityId}/meetings/{meetingId}` | `?command=saveOrUpdateAttendance` |

`{entityType}` nhận `groups` hoặc `centers`.

## 9. Collection sheet — bảng thu tiền

**Nghiệp vụ.** Một cán bộ đến điểm họp, thu tiền tiết kiệm và tiền vay của 20 người trong một lượt, rồi nhập **một** bảng. Đây là nghiệp vụ đặc trưng của tài chính vi mô — nhập từng giao dịch riêng sẽ không khớp với thực tế ngoài hiện trường.

```bash
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"officeId":1,"transactionDate":"01 December 2026","dateFormat":"dd MMMM yyyy","locale":"en"}' \
  "$API/collectionsheet?command=generateCollectionSheet"
```

**Response thật.** ```json
{
  "dueDate": "2026-12-01",
  "clients": [
    {
      "clientId": 1,
      "clientName": "Lab Customer A 05612",
      "savings": [
        {
          "depositAccountType": "Saving Deposit"
        }
      ]
    },
    {
      "clientId": 3,
      "clientName": "Lab Customer A 05648",
      "savings": [
        {
          "depositAccountType": "Saving Deposit"
        }
      ]
    }
  ],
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
  ]
}
```

Hai command trên cùng path:

| Command | Việc |
| :--- | :--- |
| `generateCollectionSheet` | sinh bảng rỗng cho ngày + office |
| `saveCollectionSheet` | ghi toàn bộ giao dịch trong một transaction |

`saveCollectionSheet` là endpoint all-or-nothing: một dòng sai thì cả bảng không ghi.

## 10. Phần còn lại

| Nhóm | Operation |
| :--- | :--- |
| Group CRUD | `GET/POST/PUT/DELETE /groups/{id}`, `GET /groups/{id}/accounts` |
| GLIM/GSIM | `GET /groups/{id}/glimaccounts`, `GET /groups/{id}/gsimaccounts` |
| Staff | `POST /groups/{id}/command/unassign_staff` |
| Center CRUD | `GET/POST/PUT/DELETE /centers/{id}`, `GET /centers/{id}/accounts` |
| Calendar | 6 operation (`GET/POST/PUT/DELETE`) |
| Meeting | 7 operation, gồm template và `saveOrUpdateAttendance` |
| v2 | `GET /v2/groups`, `GET /v2/centers` (phân trang kiểu mới) |
| Bulk | `groups`, `centers` × `downloadtemplate`/`uploadtemplate` |

## 11. UI: bấm ở đâu

| Việc | Đường click | Route |
| :--- | :--- | :--- |
| Nhóm | menu **Nhóm** | `#/groups` |
| Trung tâm | menu **Trung tâm** | `#/centers` |
| Bảng thu tiền | menu **Thu tiền** → **Bảng thu thập cá nhân** | `#/collections/individual-collection-sheet` |

<img src="images/ui/04-groups-list.webp" width="820" alt="Danh sách nhóm">

<img src="images/ui/04-centers-list.webp" width="820" alt="Danh sách trung tâm">

## 12. Bảng API ↔ UI ↔ DB

| API | UI | DB |
| :--- | :--- | :--- |
| `GET/POST /groups` | `#/groups` | `m_group` (`level_id > 1`) |
| `GET/POST /centers` | `#/centers` | `m_group` (`level_id = 1`) |
| `GET /grouplevels` | dropdown tạo nhóm | `m_group_level` |
| `POST /groups/{id}?command=associateClients` | tab **Members** | `m_group_client` |
| `GET/POST /{entityType}/{id}/calendars` | tab **Calendar** | `m_calendar` |
| `GET/POST /{entityType}/{id}/meetings` | tab **Meetings** | `m_meeting` |
| `POST /collectionsheet` | `#/collections/individual-collection-sheet` | ghi nhiều bảng cùng lúc |
