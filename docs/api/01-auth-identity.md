# 01 — Xác thực & danh tính (29 operation)

Chương này trả lời: **ai đang gọi API, và người đó được phép làm gì**. Mọi chương sau giả định bạn đã qua đây.

## Mục lục

- [1. Bức tranh](#1-bức-tranh)
- [2. Bảng trong `fineract_default`](#2-bảng-trong-fineract_default)
- [3. `POST /authentication` — đổi mật khẩu lấy khoá](#3-post-authentication-đổi-mật-khẩu-lấy-khoá)
- [4. `GET /userdetails` — không mount trên bản này](#4-get-userdetails-không-mount-trên-bản-này)
- [5. `GET /users` — danh sách người dùng](#5-get-users-danh-sách-người-dùng)
- [6. `POST /users` — tạo người dùng](#6-post-users-tạo-người-dùng)
- [7. `GET /roles` — danh sách role](#7-get-roles-danh-sách-role)
- [8. `PUT /roles/{roleId}/permissions` — gán quyền](#8-put-rolesroleidpermissions-gán-quyền)
- [9. Phần còn lại của chương](#9-phần-còn-lại-của-chương)
- [10. UI: bấm ở đâu](#10-ui-bấm-ở-đâu)
- [11. Bảng API ↔ UI ↔ DB](#11-bảng-api-ui-db)

## 1. Bức tranh

```mermaid
flowchart LR
    A["POST /authentication<br/>mifos:password"] --> B["response: userId,<br/>roles, permissions"]
    B --> C{"permission nào?"}
    C -->|"READ_CLIENT"| D["/clients"]
    C -->|"READ_LOAN"| E["/loans"]
    C -->|"CREATE_JOURNALENTRY"| F["/journalentries"]
    G["m_role"] --> B
    H["m_role_permission"] --> G
    I["m_permission"] --> H
```

Ba tầng: **user** (con người) → **role** (nhóm quyền) → **permission** (quyền cụ thể, gắn với một action của một entity). Fineract không có khái niệm "scope theo chi nhánh" ở tầng quyền — giới hạn dữ liệu nằm ở `officeHierarchy`.

## 2. Bảng trong `fineract_default`

| Bảng | Vai trò |
| :--- | :--- |
| `m_appuser` | user, hash mật khẩu, `office_id`, `is_deleted`, `password_reset_required` |
| `m_appuser_role` | n-n user ↔ role |
| `m_role` | role: `name`, `description`, `is_disabled` |
| `m_permission` | toàn bộ quyền hệ thống (~700 dòng), `code` dạng `READ_CLIENT` |
| `m_role_permission` | n-n role ↔ permission |
| `m_appuser_client_mapping` | user ↔ client (khi dùng self-service) |

## 3. `POST /authentication` — đổi mật khẩu lấy khoá

**Nghiệp vụ.** Đây là bước "đăng nhập" của API. Không có session, không có cookie: response trả về một chuỗi base64 dùng làm header `Authorization` cho mọi request sau.

**Điều kiện.** User phải tồn tại và không bị disable.

```bash
API=https://localhost:8444/fineract-provider/api/v1
TENANT='Fineract-Platform-TenantId: default'

curl -k -s -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"username":"mifos","password":"password"}' \
  "$API/authentication"
```

**Response thật.** ```json
{
  "username": "mifos",
  "userId": 1,
  "base64EncodedAuthenticationKey": "bWlmb3M6cGFzc3dvcmQ=",
  "authenticated": true,
  "officeId": 1,
  "officeName": "Head Office",
  "roles": [
    {
      "id": 1,
      "name": "Super user",
      "description": "This role provides all application permissions.",
      "disabled": false
    }
  ],
  "permissions": [
    "ALL_FUNCTIONS",
    "FORCE_WITHDRAWAL_SAVINGSACCOUNT",
    "FORCE_WITHDRAWAL_SAVINGSACCOUNT_CHECKER",
    "FACTOR_PASSWORD"
  ],
  "shouldRenewPassword": false,
  "isTwoFactorAuthenticationRequired": false
}
```

Ba field đáng chú ý:

| Field | Nghĩa |
| :--- | :--- |
| `base64EncodedAuthenticationKey` | `base64("mifos:password")` — dùng làm `Authorization: Basic <key>` |
| `authenticated` | `true`/`false`; sai mật khẩu vẫn trả `200` với `false` |
| `permissions` | mảng quyền phẳng, đúng thứ web-app dùng để ẩn/hiện menu |

### Sai mật khẩu trả 401, không phải 200

```bash
curl -k -s -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"username":"mifos","password":"not-the-password"}' \
  "$API/authentication"
```

**Response thật.** ```json
{
  "developerMessage": "Invalid authentication details were passed in api request.",
  "httpStatusCode": "401",
  "defaultUserMessage": "Unauthenticated. Please login.",
  "userMessageGlobalisationCode": "error.msg.not.authenticated"
}
```

Đo trên bản này: `401`, **không** phải `200` kèm `authenticated: false`. Điều này đúng cho mọi endpoint dùng Basic auth — `core-test.sh` kiểm đúng một trong hai là đủ.

## 4. `GET /userdetails` — không mount trên bản này

Spec khai endpoint này, nhưng stack **trả `404`**:

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/userdetails"
```

**Response thật.** ```json
{
  "timestamp": "2026-12-02T10:14:24.406Z",
  "status": 404,
  "error": "Not Found",
  "path": "/fineract-provider/api/v1/userdetails"
}
```

Đo được: `404` cả khi có và không có Basic auth, nên đây không phải lỗi xác thực — route không tồn tại trong WAR này.

**Vì sao vẫn không ảnh hưởng UI.** Web-app chỉ gọi `/userdetails` ở nhánh **OAuth**:

```ts
// core/authentication/authentication.service.ts
if (environment.oauth.enabled) {
  // … POST /token
  this.http.get(`${environment.serverUrl}/userdetails`, { headers: bearer })   // ← OAuth only
} else {
  this.http.post('/authentication', { username, password })                     // ← lab dùng nhánh này
}
```

Với Basic auth, **`POST /authentication` đã trả sẵn `roles` và `permissions`** — xem §3. Web-app dựng menu từ chính response đó.

> Bài học: `permissions` không cần thêm một round-trip. Đây cũng là lý do khi bật OIDC (chương 10 §7) thì luồng login đổi hẳn: token OAuth thay Basic auth, và `/userdetails` trở thành bước bắt buộc.

## 5. `GET /users` — danh sách người dùng

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/users"
```

**Response thật.** ```json
[
  {
    "id": 3,
    "username": "interopUser",
    "officeId": 1,
    "officeName": "Head Office",
    "firstname": "Interop",
    "lastname": "User",
    "email": "email@email.com",
    "passwordNeverExpires": false,
    "selectedRoles": [
      {
        "id": 1,
        "name": "Super user",
        "description": "This role provides all application permissions.",
        "disabled": false
      }
    ]
  },
  {
    "id": 4,
    "username": "labdocs",
    "officeId": 1,
    "officeName": "Head Office",
    "firstname": "Lab",
    "lastname": "Docs",
    "email": "labdocs@example.com",
    "passwordNeverExpires": false,
    "selectedRoles": [
      {
        "id": 1,
        "name": "Super user",
        "description": "This role provides all application permissions.",
        "disabled": false
      }
    ]
  },
  {
    "id": 6,
    "username": "labdocs2",
    "officeId": 1,
    "officeName": "Head Office",
    "firstname": "Lab",
    "lastname": "Docs",
    "email": "l@example.com",
    "passwordNeverExpires": false,
    "selectedRoles": [
      {
        "id": 1,
        "name": "Super user",
        "description": "This role provides all application permissions.",
        "disabled": false
      }
    ]
  },
  {
    "id": 9,
    "username": "labdocs5919",
    "officeId": 1,
    "officeName": "Head Office",
*Còn 61 dòng — đọc đầy đủ ở `docs/api/raw/01/04-users-list.json`.*
```

## 6. `POST /users` — tạo người dùng

**Nghiệp vụ.** Mỗi giao dịch sau này được ghi kèm `created_by` = user này; đó là căn cứ của audit trail và maker-checker.

```bash
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"username":"labdocs","firstname":"Lab","lastname":"Docs","email":"labdocs@example.com",
       "officeId":1,"roles":[1],"sendPasswordToEmail":false,
       "password":"Password@123","repeatPassword":"Password@123"}' \
  "$API/users"
```

| Field | Kiểu | Bắt buộc | Ghi chú |
| :--- | :--- | :-: | :--- |
| `username` | string | ✓ | unique |
| `firstname`, `lastname` | string | ✓ | |
| `email` | string | ✓ | |
| `officeId` | number | ✓ | user thuộc chi nhánh nào |
| `roles` | number[] | ✓ | id role; `1` = Super user |
| `password`, `repeatPassword` | string | ✓ | phải khớp policy của `passwordpreferences` |
| `sendPasswordToEmail` | boolean | | `false` = không gửi mail |

**Response thật.** ```json
{
  "officeId": 1,
  "resourceId": 10
}
```

**Ghi gì.** `m_appuser` 1 dòng + `m_appuser_role` 1 dòng mỗi role.

> Lỗi hay gặp: `Password is too short` — policy mặc định đòi ≥ 12 ký tự nếu `passwordpreferences` đã được cấu hình. Trên stack mới, `Password@123` (12 ký tự) qua được.

## 7. `GET /roles` — danh sách role

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/roles"
```

**Response thật.** ```json
[
  {
    "id": 1,
    "name": "Super user",
    "description": "This role provides all application permissions.",
    "disabled": false
  },
  {
    "id": 2,
    "name": "Self Service User",
    "description": "self service user role",
    "disabled": true
  },
  {
    "id": 3,
    "name": "Lab Docs Teller",
    "description": "Role created while writing the API guide",
    "disabled": false
  },
  {
    "id": 6,
    "name": "Lab Docs Teller 5919",
    "description": "Role created while writing the API guide",
    "disabled": false
  },
  {
    "id": 7,
    "name": "Lab Docs Teller 5945",
    "description": "Role created while writing the API guide",
    "disabled": false
  }
]
```

## 8. `PUT /roles/{roleId}/permissions` — gán quyền

**Nghiệp vụ.** Đây là nơi quyết định "role này bấm được gì". `ALL_FUNCTIONS: true` biến role thành superuser.

```bash
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -X PUT -d '{"permissions":{"ALL_FUNCTIONS":true}}' \
  "$API/roles/3/permissions"
```

**Đọc quyền hiện tại trước khi ghi:**

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/roles/3/permissions"
```

**Response thật (đọc).** ```json
{
  "id": 7,
  "name": "Lab Docs Teller 5945",
  "description": "Role created while writing the API guide",
  "disabled": false,
  "permissionUsageData": [
    {
      "grouping": "LOAN_PROVISIONING",
      "code": "CREATE_PROVISIONCATEGORY",
      "entityName": "PROVISIONCATEGORY",
      "actionName": "CREATE",
      "selected": false
    },
    {
      "grouping": "LOAN_PROVISIONING",
      "code": "DELETE_PROVISIONCATEGORY",
      "entityName": "PROVISIONCATEGORY",
      "actionName": "DELETE",
      "selected": false
    },
    {
      "grouping": "LOAN_PROVISIONING",
      "code": "READ_PROVISIONCATEGORY",
      "entityName": "PROVISIONCATEGORY",
      "actionName": "READ",
      "selected": false
    },
    {
      "grouping": "LOAN_PROVISIONING",
      "code": "UPDATE_PROVISIONCATEGORY",
      "entityName": "PROVISIONCATEGORY",
      "actionName": "UPDATE",
      "selected": false
    },
    {
      "grouping": "LOAN_PROVISIONING",
      "code": "CREATE_PROVISIONCRITERIA",
      "entityName": "PROVISIONINGCRITERIA",
      "actionName": "CREATE",
      "selected": false
    },
    {
      "grouping": "LOAN_PROVISIONING",
      "code": "DELETE_PROVISIONCRITERIA",
      "entityName": "PROVISIONINGCRITERIA",
      "actionName": "DELETE",
      "selected": false
    },
    {
      "grouping": "LOAN_PROVISIONING",
      "code": "READ_PROVISIONCRITERIA",
      "entityName": "PROVISIONINGCRITERIA",
      "actionName": "READ",
      "selected": false
    },
    {
      "grouping": "LOAN_PROVISIONING",
      "code": "UPDATE_PROVISIONCRITERIA",
      "entityName": "PROVISIONINGCRITERIA",
      "actionName": "UPDATE",
*Còn 7057 dòng — đọc đầy đủ ở `docs/api/raw/01/10-role-permissions-read.json`.*
```

**Response thật (ghi).** ```json
{
  "resourceId": 7,
  "changes": {
    "permissions": {
      "ALL_FUNCTIONS": true
    }
  }
}
```

**Ghi gì.** Xoá toàn bộ dòng `m_role_permission` của role rồi chèn lại — `PUT` là *replace*, không phải *merge*. Gửi `{}` là xoá sạch quyền.

## 9. Phần còn lại của chương

### 9.1 Người dùng

| Operation | Mục đích |
| :--- | :--- |
| `GET /users/{userId}` | đọc một user |
| `PUT /users/{userId}` | sửa profile, đổi office, đổi role |
| `DELETE /users/{userId}` | xoá mềm (`is_deleted = 1`), không xoá dòng |
| `POST /users/{userId}/pwd` | đổi mật khẩu; cần `password` + `repeatPassword` |
| `GET /users/template` | schema form tạo user (chương này dùng) |
| `GET /users/downloadtemplate`, `POST /users/uploadtemplate` | tạo hàng loạt bằng Excel |

```bash
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"password":"Password@123","repeatPassword":"Password@123"}' \
  "$API/users/4/pwd"
```

### 9.2 Role

| Operation | Mục đích |
| :--- | :--- |
| `POST /roles` | tạo role mới |
| `GET /roles/{roleId}` | đọc một role |
| `PUT /roles/{roleId}` | đổi tên/mô tả |
| `DELETE /roles/{roleId}` | xoá; `403` nếu còn user dùng |
| `POST /roles/{roleId}` | `?command=enable` / `?command=disable` |

### 9.3 Permission

| Operation | Mục đích |
| :--- | :--- |
| `GET /permissions` | toàn bộ quyền, kèm `grouping` và `selected` |
| `PUT /permissions` | bật/tắt **maker-checker** cho từng quyền, không phải cấp quyền |

`PUT /permissions` body: `{"permissions":[{"code":"CREATE_CLIENT","selected":true}]}` — `selected` ở đây nghĩa là "thao tác này phải qua duyệt hai bước".

### 9.4 Mật khẩu

| Operation | Mục đích |
| :--- | :--- |
| `GET /passwordpreferences` | policy hiện tại (độ dài, ký tự đặc biệt…) |
| `PUT /passwordpreferences` | đổi policy |
| `GET /passwordpreferences/template` | danh sách policy có thể chọn |
| `POST /password/forgot` | gửi mail reset; cần cấu hình SMTP, trên lab trả lỗi cấu hình |

### 9.5 Two-factor

| Operation | Mục đích |
| :--- | :--- |
| `GET /twofactor` | trạng thái 2FA của tenant |
| `POST /twofactor` | bật/tắt (`{"otpDeliveredVia":"email"}`) |
| `POST /twofactor/validate` | kiểm OTP |
| `POST /twofactor/invalidate` | huỷ phiên OTP |

Trên lab, 2FA tắt mặc định. Bật mà không cấu hình mail/SMS thì user bị khoá ngoài — đừng bật trên tenant `default` khi chưa có provider.

## 10. UI: bấm ở đâu

| Bước | Đường click | Route |
| :--- | :--- | :--- |
| Đăng nhập | mở `http://localhost:4200` | `#/login` |
| Danh sách user | menu trái → **Quản trị viên** → **Người dùng** | `#/appusers` |
| Tạo user | trang danh sách → **Tạo người dùng** | `#/appusers/create` |
| Role & quyền | **Quản trị viên** → **Vai trò và phân quyền** | `#/system/roles-and-permissions` |

<img src="images/ui/01-login.webp" width="820" alt="Trang đăng nhập">

<img src="images/ui/01-users-list.webp" width="820" alt="Danh sách người dùng">

<img src="images/ui/01-user-create.webp" width="820" alt="Form tạo người dùng">

<img src="images/ui/01-roles-permissions.webp" width="820" alt="Vai trò và phân quyền">

> Trang login gọi `POST /authentication`; sau khi có `base64EncodedAuthenticationKey`, web-app lưu vào `sessionStorage` dưới key `mifosXCredentials` và đính kèm vào mọi request sau. Xoá key đó = đăng xuất.

## 11. Bảng API ↔ UI ↔ DB

| API | UI | DB |
| :--- | :--- | :--- |
| `POST /authentication` | `#/login` | đọc `m_appuser` |
| `POST /authentication` | `#/login` → sidebar | `m_appuser`, `m_appuser_role`, `m_role_permission` |
| `GET /users` | `#/appusers` | `m_appuser` |
| `POST /users` | `#/appusers/create` | ghi `m_appuser`, `m_appuser_role` |
| `GET /roles` | `#/system/roles-and-permissions` | `m_role` |
| `PUT /roles/{id}/permissions` | tab phân quyền của role | xoá + chèn `m_role_permission` |
| `GET /permissions` | tab phân quyền | `m_permission` |
