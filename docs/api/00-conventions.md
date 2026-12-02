# 00 — Quy ước chung

Mọi chương sau dùng đúng những quy ước ở đây. Đọc một lần, rồi không phải quay lại.

## Mục lục

- [1. Base URL và xác thực](#1-base-url-và-xác-thực)
- [2. Ngày tháng: hai tham số luôn đi cùng nhau](#2-ngày-tháng-hai-tham-số-luôn-đi-cùng-nhau)
- [3. Phân trang](#3-phân-trang)
- [4. Envelope lỗi](#4-envelope-lỗi)
- [5. Trạng thái là một máy, không phải một cờ](#5-trạng-thái-là-một-máy-không-phải-một-cờ)
- [6. Ba thứ mọi lệnh ghi cần](#6-ba-thứ-mọi-lệnh-ghi-cần)
- [7. Cách đọc một mục API trong tài liệu này](#7-cách-đọc-một-mục-api-trong-tài-liệu-này)
- [8. Swagger UI](#8-swagger-ui)
- [9. Phiên bản đo](#9-phiên-bản-đo)

## 1. Base URL và xác thực

```text
https://localhost:8444/fineract-provider/api/v1
```

| Thành phần | Giá trị | Ghi chú |
| :--- | :--- | :--- |
| Scheme | `https` | cert tự ký → `curl -k` bắt buộc |
| Host:port | `localhost:8444` | đổi trong `.env` (`FINERACT_HTTPS_PORT`) |
| Context | `/fineract-provider` | tên WAR, không phải thư mục |
| API version | `/api/v1` | |
| Auth | HTTP Basic `mifos:password` | user do Liquibase seed sẵn |
| Tenant | header `Fineract-Platform-TenantId: default` | **bắt buộc trên mọi request** |

```bash
API=https://localhost:8444/fineract-provider/api/v1
TENANT='Fineract-Platform-TenantId: default'
curl -k -s -u mifos:password -H "$TENANT" "$API/offices"
```

### Vì sao thiếu tenant header là 400, không phải 401

Request đi qua `TenantAwareFilter` **trước** lớp xác thực. Không có tenant thì filter không biết nối database nào, nên nó từ chối ngay — mã lỗi là `400`.

```bash
curl -k -s -u mifos:password "$API/clients"
```

**Response thật.** ```json
{
  "timestamp": "2026-12-02T13:52:17.566Z",
  "status": 400,
  "error": "Bad Request",
  "path": "/fineract-provider/api/v1/clients"
}
```

Bản này trả envelope **mặc định của Spring**, không phải envelope Fineract: không có `developerMessage`, không câu nào nhắc tới tenant. Đó là điểm quan trọng — bạn không đọc được nguyên nhân từ body, chỉ đọc được `400` và phải biết rằng mọi `400` **trước** khi có tenant đều là lỗi header.

> Đây cũng là lý do một "health check" chỉ gọi `/actuator/health` không chứng minh được API dùng được: actuator nằm ngoài tenant resolver. `core-test.sh` gọi `GET /offices` **kèm** tenant header đúng vì vậy.

### Vì sao 401 chỉ xuất hiện sau khi đã có tenant

Sai mật khẩu + đúng tenant → `401`. Đúng mật khẩu + thiếu tenant → `400`. Thứ tự này giải thích phần lớn các báo lỗi "không đăng nhập được" trong lab.

## 2. Ngày tháng: hai tham số luôn đi cùng nhau

Fineract không tự đoán định dạng ngày. Mọi field ngày phải kèm cặp:

| Tham số | Giá trị dùng trong lab |
| :--- | :--- |
| `dateFormat` | `dd MMMM yyyy` |
| `locale` | `en` |

```json
{"activationDate": "01 December 2026", "dateFormat": "dd MMMM yyyy", "locale": "en"}
```

### `locale` chỉ nhận mã ngôn ngữ trần

Đo trên stack này, cùng một ngày `02 November 2026`:

| `locale` | HTTP | |
| :--- | :-: | :--- |
| `en` | 200 | dùng cái này |
| `en-US` | 400 | có mã vùng → từ chối |
| `en-GB` | 400 | |
| `vi` + `02 tháng 11 2026` | 200 | tiếng Việt cũng được, phải đúng tên tháng của Java |
| `vi` + `02 Tháng Mười Một 2026` | 400 | sai hoa/thường |

Lỗi trả về nói rõ nó đang so với định dạng nào:

```json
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

> Web-app gửi `locale` = mã ngôn ngữ đang chọn. Chọn "English" → `en` → chạy. Chọn "Tiếng Việt" → `vi` → chạy nếu ngày đúng tên tháng tiếng Việt. Nhưng nếu bản build đăng ký locale dạng `vi-VI`, request sẽ là `locale=vi-VI` và **mọi** màn hình có bộ lọc ngày trả `400`. Đây là lỗi thật đã gặp ở chương 08.

## 3. Phân trang

Hai kiểu trả về, tuỳ endpoint:

| Kiểu | Endpoint | Response |
| :--- | :--- | :--- |
| Có phân trang | `/clients`, `/loans`, `/journalentries`, `/audits` | `{"totalFilteredRecords": n, "pageItems": [...]}` |
| Trả mảng | `/offices`, `/glaccounts`, `/paymenttypes`, `/jobs` | `[ {...}, {...} ]` |

Tham số: `offset` (bắt đầu từ 0), `limit`, `orderBy`, `sortOrder` (`ASC`/`DESC`).

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/clients?offset=0&limit=5&orderBy=id&sortOrder=DESC"
```

`totalFilteredRecords` là tổng **sau khi lọc**, không phải tổng toàn hệ thống — đừng dùng nó để đếm bảng khi đã có filter.

## 4. Envelope lỗi

Mọi lỗi 4xx/5xx đều cùng hình dạng:

```json
{
  "developerMessage": "…cho lập trình viên…",
  "httpStatusCode": "400",
  "defaultUserMessage": "…cho người dùng…",
  "userMessageGlobalisationCode": "validation.msg.…",
  "errors": [
    {"developerMessage": "…", "parameterName": "…", "userMessageGlobalisationCode": "…"}
  ]
}
```

`errors[]` là nơi đọc khi cần biết **field nào** sai. `defaultUserMessage` là câu để hiện lên UI.

| Mã | Nghĩa trong Fineract | Ví dụ thật |
| :-: | :--- | :--- |
| 200 | thành công, có body | `GET /clients/39` |
| 200 + `{"resourceId": 42}` | tạo/xoá thành công | `POST /clients` |
| 204 | thành công, không body | `DELETE /clients/41` khi client còn Pending |
| 400 | validate sai, thiếu tenant, ngày sai định dạng | `locale=en-US` |
| 401 | sai Basic auth | mật khẩu sai |
| 403 | đủ quyền nhưng sai trạng thái | xoá client đã Active |
| 404 | không có resource | `GET /loans/9999` |
| 500 | lỗi server | product thiếu mapping GL |

## 5. Trạng thái là một máy, không phải một cờ

Hầu hết entity (client, savings, loan, group) đi theo cùng một chuỗi:

```mermaid
stateDiagram-v2
    [*] --> Pending: POST /clients
    Pending --> Active: ?command=activate
    Pending --> Rejected: ?command=reject
    Pending --> Withdrawn: ?command=withdrawByClient
    Active --> Closed: ?command=close
    Closed --> [*]
```

Hệ quả thực dụng: **entity chỉ xoá được khi còn `Pending`**. Client đã `Active` trả `403` khi `DELETE` — đó là lý do phải `core-reset` để có dataset sạch, không thể dọn bằng API.

## 6. Ba thứ mọi lệnh ghi cần

1. `Content-Type: application/json`
2. `dateFormat` + `locale` nếu body có ngày
3. Trạng thái tiền đề đúng (product phải tồn tại trước account, account phải `Active` trước khi giao dịch)

## 7. Cách đọc một mục API trong tài liệu này

| Khối | Trả lời |
| :--- | :--- |
| **Nghiệp vụ** | vì sao bước này tồn tại trong ngân hàng |
| **Điều kiện** | phải có gì trước đó (chương nào) |
| **curl** | lệnh chạy được, dán vào terminal là ra kết quả |
| **Request** | bảng field: tên, kiểu, bắt buộc, ghi chú |
| **Response thật** | output của lần chạy trên stack này |
| **Ghi gì** | bảng/field trong `fineract_default` bị thay đổi |
| **UI** | đường click + ảnh |

Tầng `T2` chỉ có 3 khối đầu. Tầng `T3` là một dòng trong bảng — xem [phụ lục A](appendix-a-endpoint-index.md).

### Dấu "(suy ra)"

Một số bảng bút toán ghi **"(suy ra)"** ở cạnh: đó là cặp Dr/Cr rút ra từ `acc_product_mapping` của product, **chưa** chạy trên lab (ví dụ chuyển khoản, xoá nợ, bàn giao quỹ teller). Những dòng **không** có dấu này đều đã được chụp từ stack — chạy `docs/api/tools/capture.py <chương>` là ra lại đúng những con số đó.

## 8. Swagger UI

Mọi operation trong tài liệu này cũng có trong Swagger của chính stack:

**https://localhost:8444/fineract-provider/swagger-ui/index.html**

<img src="images/ui/00-swagger-ui.webp" width="820" alt="Swagger UI của Fineract">

Trước khi dùng, bấm **Authorize** và nhập `mifos` / `password`. Swagger UI **không** gửi tenant header, nên gọi được `/actuator/health` mà vẫn `400` ở `/clients` là chuyện bình thường — đó là lý do mọi `curl` trong tài liệu này đều có `-H "$TENANT"`.

Spec gốc (dùng để sinh [phụ lục A](appendix-a-endpoint-index.md)):

```bash
curl -k -s "https://localhost:8444/fineract-provider/fineract.json" -o docs/api/raw/fineract.json
```

| | Giá trị |
| :--- | :--- |
| OpenAPI | 3.0.3 |
| Path | 605 |
| Operation | 971 |
| Tag | 154 |
| Operation có `summary` | 843 |
| Operation có `example` | **0** |

Con số cuối là lý do bộ tài liệu này tồn tại: spec không có ví dụ nào, nên response trong đây đều được chụp từ lần chạy thật (`tools/capture.py`).

## 9. Phiên bản đo

| | Giá trị |
| :--- | :--- |
| Fineract | `1.17.0-SNAPSHOT` |
| Image | `apache/fineract:develop` @ `sha256:3c7d945e…` |
| PostgreSQL | 15, database `fineract_default` (284 bảng) + `fineract_tenants` (6 bảng) |
| Web-app | `dohoangphong/mifosx-web-app-vi:1.15` |

`develop` là tag động: nếu `docker compose pull` chạy, spec và response trong tài liệu có thể lệch. `tools/gen_index.py --check` sẽ báo ngay khi số operation khác 971.
