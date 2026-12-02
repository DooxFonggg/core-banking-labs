# 10 — Module mở rộng (183 operation)

Phần lớn chương này **không có màn hình trong web-app**. Đó không phải thiếu sót của tài liệu: module Working Capital, Credit Bureau, Inter Operation, OIDC là API-first, dùng cho tích hợp chứ không cho nhân viên bấm.

Đếm thật: **104** operation thuộc tag `Working Capital*`, **79** operation thuộc các module còn lại.

> **Không có ảnh màn hình cho chương này.** Web-app không có module working-capital, credit-bureau,
> OIDC hay interop; mọi màn hình dưới đây chỉ dùng được bằng API. Ảnh duy nhất là Swagger UI ở chương 00.

## Mục lục

- [1. Vì sao chúng tách khỏi 9 chương đầu](#1-vì-sao-chúng-tách-khỏi-9-chương-đầu)
- [2. Working Capital Loans (104 operation)](#2-working-capital-loans-104-operation)
- [3. External Asset Owners (19 operation)](#3-external-asset-owners-19-operation)
- [4. Credit Bureau (17 operation)](#4-credit-bureau-17-operation)
- [5. Delinquency — phân loại nợ quá hạn (16 operation)](#5-delinquency-phân-loại-nợ-quá-hạn-16-operation)
- [6. Inter Operation — thanh toán liên ngân hàng (19 operation)](#6-inter-operation-thanh-toán-liên-ngân-hàng-19-operation)
- [7. OIDC — SSO cho tenant (4 operation)](#7-oidc-sso-cho-tenant-4-operation)
- [8. Score Card, Likelihood, Poverty Line (12 operation)](#8-score-card-likelihood-poverty-line-12-operation)
- [9. Đọc chương này thế nào](#9-đọc-chương-này-thế-nào)
- [10. Bảng module ↔ cần gì ↔ có UI](#10-bảng-module-cần-gì-có-ui)
- [11. Bảng API ↔ DB](#11-bảng-api-db)

## 1. Vì sao chúng tách khỏi 9 chương đầu

```mermaid
flowchart LR
    A["9 chương đầu<br/>retail banking"] --> B["dùng web-app được"]
    C["chương 10<br/>API-first"] --> D["không có UI"]
    D --> E["tích hợp: core ngoài,<br/>bureau, mobile app, ERP"]
```

Ba nhóm lý do tách:

| Nhóm | Vì sao |
| :--- | :--- |
| Working Capital Loan | mô hình cho vay vốn lưu động khác hoàn toàn (hạn mức xoay vòng, breach, near-breach) |
| Credit Bureau / Score Card | cần nhà cung cấp bên ngoài |
| Inter Operation / OIDC | cần bên thứ ba (mobile money, identity provider) |

## 2. Working Capital Loans (104 operation)

### 2.1 Khác gì khoản vay thường

| | Khoản vay (chương 07) | Working capital |
| :--- | :--- | :--- |
| Hạn mức | số tiền cố định | **hạn mức** xoay vòng, rút nhiều lần |
| Trả nợ | theo lịch cố định | theo dòng tiền thực tế |
| Rủi ro | quá hạn → nợ xấu | **breach** (vượt hạn mức) và **near breach** (sắp vượt) |
| Trạng thái | 8 | thêm `NearBreach`, `Breached`, `Suspended` |

### 2.2 Nhóm endpoint

| Tag | Số op | Việc |
| :--- | ---: | :--- |
| `Working Capital Loan Products` | 9 | sản phẩm: hạn mức, lãi, phí |
| `Working Capital Loans` | 25 | tạo, duyệt, giải ngân, đóng |
| `Working Capital Loan Transactions` | 15 | rút vốn, trả nợ |
| `Working Capital Loan Charges` | 14 | phí trên khoản vay |
| `Working Capital Loan Originators` | 10 | người giới thiệu |
| `Working Capital Breach` / `Near Breach` | 6 + 5 | quản lý vi phạm hạn mức |
| `Working Capital Loan Delinquency Actions` | 4 | hành động khi quá hạn |
| `Working Capital Loan COB Catch Up` | 3 | chạy bù COB |
| `Working Capital Loan Account Lock` | 1 | khoá tài khoản |
| `Working Capital Loan Internal COB Api` | 2 | nội bộ |

### 2.3 `GET /v1/working-capital-loan-products`

```bash
API=https://localhost:8444/fineract-provider/api/v1
TENANT='Fineract-Platform-TenantId: default'
curl -k -s -u mifos:password -H "$TENANT" "$API/working-capital-loan-products"
```

**Response thật.**

```json
[]
```

### 2.4 `GET /v1/working-capital-loans`

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/working-capital-loans"
```

**Response thật.**

```json
{
  "content": [],
  "pageable": {
    "pageNumber": 0,
    "pageSize": 50,
    "sort": {
      "empty": true,
      "unsorted": true,
      "sorted": false
    },
    "offset": 0,
    "unpaged": false,
    "paged": true
  },
  "totalPages": 0,
  "totalElements": 0,
  "last": true,
  "size": 50,
  "number": 0,
  "sort": {
    "empty": true,
    "unsorted": true,
    "sorted": false
  },
  "numberOfElements": 0,
  "first": true,
  "empty": true
}
```

> Trên một tenant mới, cả hai trả `[]`. Đó là kết quả đúng — module chạy được, chỉ chưa có dữ liệu. Không cần cấu hình gì để **đọc**; chỉ khi tạo sản phẩm mới cần đủ GL mapping như chương 05.

### 2.5 Breach — điểm khác biệt về nghiệp vụ

```mermaid
stateDiagram-v2
    [*] --> Active: disburse
    Active --> NearBreach: dư nợ vượt 80% hạn mức
    NearBreach --> Breached: vượt 100%
    Breached --> Active: trả bớt
    Breached --> Suspended: vi phạm kéo dài
```

`near breach` là ngưỡng cảnh báo sớm — ngân hàng gọi điện trước khi khách vượt hạn mức, thay vì chờ đến khi vượt rồi mới xử lý. Đây là khác biệt lớn nhất so với khoản vay retail.

## 3. External Asset Owners (19 operation)

**Nghiệp vụ.** Chuyển nhượng khoản vay sang bên thứ ba (bán nợ, chứng khoán hoá). Fineract hỗ trợ "bán một phần" khoản vay.

| Endpoint | Việc |
| :--- | :--- |
| `GET/POST /external-asset-owners` | danh sách chủ nợ mới |
| `GET/POST /loans/{id}/external-asset-owner` | bán khoản vay |
| `GET/POST /loans/{id}/external-asset-owner/transfers` | chuyển nhượng |
| `POST …/transfers/{id}?command=sell\|buyback` | bán / mua lại |
| `GET /journal-entry/view-transfer/{transferId}` | bút toán của lần chuyển nhượng |

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/external-asset-owners"
```

**Response thật.**

```json
[]
```

## 4. Credit Bureau (17 operation)

**Nghiệp vụ.** Tra cứu lịch sử tín dụng của khách ở trung tâm thông tin tín dụng (CIC ở Việt Nam, Experian, TransUnion…). Kết quả dùng để quyết định cho vay và định giá lãi suất.

| Nhóm | Endpoint |
| :--- | :--- |
| Cấu hình | `GET/POST/PUT/DELETE /CreditBureauConfiguration` |
| Tích hợp | `POST /creditBureauIntegration/creditReport`, `POST …/addCreditReport`, `POST …/saveCreditReport`, `GET …/creditReport/{id}`, `DELETE …/deleteCreditReport/{id}` |

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/CreditBureauConfiguration"
```

**Response thật.**

```json
[
  {
    "creditBureauId": 1,
    "creditBureauName": "THITSAWORKS",
    "country": "Myanmar",
    "productName": "1",
    "creditBureauSummary": "1 - THITSAWORKS - Myanmar",
    "implementationKey": 1
  }
]
```

> Khác với dự đoán thường gặp: tenant này **đã** seed sẵn một bureau (`THITSAWORKS`, Myanmar). Endpoint đọc chạy được ngay; chỉ các thao tác *gọi* bureau ra ngoài (`/creditBureauIntegration/creditReport`) mới cần URL + credential thật.

## 5. Delinquency — phân loại nợ quá hạn (16 operation)

**Nghiệp vụ.** Chia nợ quá hạn thành các "bucket" (1–30 ngày, 31–60, 61–90, 90+). Mỗi bucket có tỷ lệ dự phòng riêng (chương 08 §13).

| Endpoint | Việc |
| :--- | :--- |
| `GET/POST/PUT/DELETE /delinquency/ranges` | định nghĩa bucket |
| `GET/POST/PUT/DELETE /delinquency/buckets` | gắn bucket vào product |
| `GET /loans/{id}/delinquencytags` | nhãn hiện tại của khoản vay |

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/delinquency/ranges"
curl -k -s -u mifos:password -H "$TENANT" "$API/delinquency/buckets"
```

**Response thật (ranges).**

```json
[]
```

**Response thật (buckets).**

```json
[]
```

## 6. Inter Operation — thanh toán liên ngân hàng (19 operation)

**Nghiệp vụ.** Chuyển tiền giữa Fineract và một hệ thống khác (ví điện tử, cổng thanh toán) theo chuẩn Mojaloop.

| Endpoint | Việc |
| :--- | :--- |
| `GET/POST /v1/interoperation/accounts/{accountId}/transactions` | giao dịch liên hệ thống |
| `GET /v1/interoperation/parties/{idType}/{idValue}` | định danh đối tác |
| `POST /v1/interoperation/quotes` | báo giá trước khi chuyển |
| `POST /v1/interoperation/transfers` | thực hiện chuyển |

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/interoperation/accounts/1/transactions"
```

**Response thật.**

```json
{
  "timestamp": "2026-12-02T13:51:50.793Z",
  "status": 404,
  "error": "Not Found",
  "path": "/fineract-provider/api/v1/interoperation/transactions"
}
```

Cần một "switch" Mojaloop thật: trên lab các path này trả `404` vì không có account/party nào được đăng ký với hệ thống liên ngân hàng. Đây là nhóm `cần cấu hình` — mục đích của mục này là hình dạng API, không phải chạy được.

## 7. OIDC — SSO cho tenant (4 operation)

| Endpoint | Việc |
| :--- | :--- |
| `GET/PUT /v1/tenants/{tenantId}/oidc-config` | cấu hình OIDC của tenant |
| `POST /v1/tenants/{tenantId}/oidc-config/validate` | kiểm cấu hình |
| `DELETE /v1/tenants/{tenantId}/oidc-config` | xoá |

Bảng `m_tenant_oidc_config` nằm ở `fineract_tenants` (không phải `fineract_default`) — đây là cấu hình **nền tảng**, không phải nghiệp vụ.

## 8. Score Card, Likelihood, Poverty Line (12 operation)

Ba module đo lường xã hội, dùng trong tài chính vi mô:

| Module | Endpoint | Đo gì |
| :--- | :--- | :--- |
| Score Card | `/v1/surveys/scorecards/{surveyId}` | điểm từ bảng hỏi |
| Likelihood | `/v1/likelihood/{ppiName}` | khả năng trả nợ ước tính |
| Poverty Line | `/v1/povertyLine/{ppiName}` | xếp hạng nghèo |

Cả ba dựa trên `Survey` (chương 09) — phải có bảng hỏi trước.

## 9. Đọc chương này thế nào

| Bạn muốn | Đọc |
| :--- | :--- |
| Tích hợp mobile app vào Fineract | Inter Operation (§6) + chương 01 |
| Bán nợ cho công ty mua nợ | External Asset Owner (§3) |
| Tra CIC trước khi duyệt vay | Credit Bureau (§4) |
| Phân loại nợ quá hạn | Delinquency (§5) + chương 08 §13 |
| Cho vay vốn lưu động | Working Capital (§2) |

## 10. Bảng module ↔ cần gì ↔ có UI

| Module | Cần gì để chạy | UI |
| :--- | :--- | :-: |
| Working Capital | GL mapping như chương 05 | :x: |
| External Asset Owner | 1 dòng `external-asset-owners` | :x: |
| Credit Bureau | URL + credential bureau | :x: |
| Delinquency | chỉ cần định nghĩa range | :x: |
| Inter Operation | switch Mojaloop | :x: |
| OIDC | identity provider | :x: |
| Score Card / Survey | bảng hỏi (chương 09) | :x: |

## 11. Bảng API ↔ DB

| API | DB |
| :--- | :--- |
| `/working-capital-loans` | `m_wc_loan`, `m_wc_loan_product`, `m_wc_loan_transaction` |
| `/external-asset-owners` | `m_external_asset_owner`, `m_loan_external_asset_owner_transfer` |
| `/CreditBureauConfiguration` | `m_creditbureau_configuration` |
| `/delinquency/ranges`, `/buckets` | `m_delinquency_range`, `m_delinquency_bucket` |
| `/interoperation/*` | `m_interop_identifier`, `m_interop_transaction` |
| `/tenant/oidc-config` | `m_tenant_oidc_config` (DB `fineract_tenants`) |
| `/scores`, `/likelihood`, `/povertyline` | `m_scorecard`, `m_likelihood`, `m_poverty_line` |

> Không có ảnh UI cho chương này vì web-app không có module tương ứng. Ảnh duy nhất là Swagger UI của nhóm tag Working Capital.
