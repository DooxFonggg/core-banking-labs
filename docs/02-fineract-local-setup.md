# 02 — Khởi chạy Apache Fineract + PostgreSQL Local (M01)

> Lesson 03 · Hands-on Lab. Chạy Core Banking thật trên máy local bằng Docker Compose.

## 1. Kiến trúc lab

```text
[curl / script / Postman]
          │  HTTPS :8444 (self-signed, dùng -k)
          ▼
   [Apache Fineract]  ──JDBC :5432──▶  [PostgreSQL 15]
   container: banking-fineract         container: banking-postgres
                                        ├── fineract_tenants  (platform metadata)
                                        └── fineract_default  (business schema)
```

Hai database là điểm hay bị bỏ qua: `fineract_tenants` giữ metadata nền tảng (tenant, user, permission); `fineract_default` giữ schema nghiệp vụ của tenant `default` (client, account, ledger). Thiếu DB thứ hai thì Fineract khởi động được nhưng mọi API nghiệp vụ trả 500.

## 2. Hai database: `fineract_tenants` vs `fineract_default`

`01-init.sh` chỉ tạo **2 database rỗng**. Toàn bộ bảng do Fineract tự dựng bằng Liquibase ở lần boot đầu tiên.

| | `fineract_tenants` | `fineract_default` |
| :--- | :--- | :--- |
| Vai trò | metadata **nền tảng** | dữ liệu **nghiệp vụ** của tenant `default` |
| Số bảng | 6 | 284 (+851 index) |
| Bảng chính | `tenants`, `tenant_server_connections`, `timezones`, `m_tenant_oidc_config`, `databasechangelog` | `m_client`, `m_appuser`, `m_loan`, `m_savings_account`, `acc_gl_journal_entry`, `acc_gl_account` |
| Đọc bởi | `FINERACT_HIKARI_JDBC_URL` | `FINERACT_DEFAULT_TENANTDB_*` |
| Đổi tên được không | có, nhưng phải sửa cả 2 phía | có, nhưng phải `make core-reset` |
| Liquibase changelog | 22 | 2171 |

### 2.1 `fineract_tenants` — chỉ 6 bảng, nhưng là "sổ hộ khẩu" của hệ thống

Đây là chỗ hay bị nhầm: database này **nhỏ**, không phải lớn. Đo trên stack đang chạy:

| Bảng | Số dòng | Nội dung |
| :--- | ---: | :--- |
| `tenants` | 1 | danh sách tenant: `identifier` (`default`), tên, timezone, `oltp_id`, `report_id` |
| `tenant_server_connections` | 1 | thông tin kết nối tới DB nghiệp vụ của từng tenant: host, port, DB name, user, password, pool size |
| `timezones` | 415 | bảng tra cứu múi giờ theo country code — thứ duy nhất làm DB trông "to" (8 MB) |
| `m_tenant_oidc_config` | 0 | cấu hình OIDC/SSO riêng cho từng tenant (rỗng khi chưa bật SSO) |
| `databasechangelog` | 22 | Liquibase đã chạy 22 changelog của **tenant store** |
| `databasechangeloglock` | 1 | khoá chống 2 instance migrate cùng lúc |

Ràng buộc khoá ngoại cho thấy mô hình thật:

```text
tenants.oltp_id    ──FK──▶ tenant_server_connections.id   (DB nghiệp vụ)
tenants.report_id  ──FK──▶ tenant_server_connections.id   (DB báo cáo, optional)
tenants.identifier UNIQUE                                  (chính là header TenantId)
```

Tức là **mỗi tenant có thể trỏ tới 2 DB khác nhau**: một cho OLTP (ghi giao dịch), một cho reporting (read-only, thường là replica). Đó là lý do bảng tên là `tenant_server_connections` (số nhiều) chứ không phải `tenant_db`.

Dữ liệu thật:

```text
tenants:                   id=1  identifier=default  name=Default Demo Tenant  timezone=Asia/Kolkata
tenant_server_connections: id=1  schema_server=postgres  schema_name=fineract_default
                                 schema_server_port=5432  schema_username=postgres
                                 auto_update=1  pool_max_active=40
```

`auto_update=1` chính là công tắc "tự chạy Liquibase cho tenant DB lúc boot". Vì vậy `01-init.sh` **không** cần tạo bảng — chỉ cần tạo DB rỗng đúng owner.

### 2.2 `fineract_default` — 284 bảng, toàn bộ nghiệp vụ

Fineract là monolith nghiệp vụ, tất cả nằm trong **một** schema `public`. Phân bố thật:

| Prefix | Số bảng | Nhóm |
| :--- | ---: | :--- |
| `m_` | 232 | master data: `m_client`, `m_loan`, `m_savings_account`, `m_appuser`, `m_product_loan`… |
| `acc_` | 8 | kế toán: `acc_gl_account`, `acc_gl_journal_entry`, `acc_gl_closure`, `acc_accounting_rule` |
| `batch_` | 7 | Spring Batch (job EOD/COB) |
| `c_` | 5 | cấu hình runtime: `c_configuration`, `c_cache`, `c_external_service` |
| `oauth_` | 3 | OAuth2 token/client |
| `ppi_` / `scheduled_` / `stretchy_` | 3 mỗi loại | PPI scoring, SMS/email theo lịch, reporting (Stretchy) |
| `twofactor_` / `sms_` / `x_` | 2 mỗi loại | 2FA, SMS, bảng mở rộng |
| `r_` | 1 | `r_enum_value` — toàn bộ enum của hệ thống |
| khác | 11 | `job`, `job_run_history`, `interop_identifier`, `glim_accounts`, `rpt_sequence`… |
| `databasechangelog` | 2 | 2171 changelog nghiệp vụ |

Hệ quả quan trọng: **284 bảng này nhân với số tenant**. Tenant thứ hai = thêm 284 bảng nữa trong một database riêng, không đụng gì tới `fineract_tenants`.

### 2.3 Vì sao phải tách 2 database

| | Gộp 1 DB | Tách 2 DB (hiện tại) |
| :--- | :--- | :--- |
| Thêm tenant | phải thêm cột `tenant_id` vào 284 bảng + sửa mọi query | chỉ `CREATE DATABASE` + 1 dòng trong `tenant_server_connections` |
| Cô lập dữ liệu | rủi ro lộ dữ liệu chéo tenant do quên `WHERE` | ranh giới vật lý ở tầng database |
| Nâng cấp | migrate 1 lần cho tất cả | migrate từng tenant, có thể rollout dần |
| Backup | một khối | backup/restore riêng từng tenant |
| Chi phí | rẻ | mỗi tenant tốn thêm ~27 MB + connection pool riêng |

### 2.4 Cơ chế định tuyến tenant

```mermaid
flowchart LR
    A["request<br/>Fineract-Platform-TenantId: default"] --> B["tenants<br/>identifier = default"]
    B --> C["tenant_server_connections<br/>schema_server=postgres<br/>schema_name=fineract_default"]
    C --> D["JDBC → fineract_default<br/>auto_update=1 → Liquibase"]
    D --> E["API nghiệp vụ<br/>client / savings / loan"]
```

Dữ liệu thật trong stack đang chạy:

```text
tenants:                  id=1  identifier=default  name=Default Demo Tenant  timezone=Asia/Kolkata
tenant_server_connections: id=1  schema_server=postgres  schema_name=fineract_default
                                schema_server_port=5432  schema_username=postgres  auto_update=1
```

Nghĩa là: **`default` chỉ là tenant đầu tiên**, không phải tenant duy nhất. Thêm tenant thứ hai → tạo thêm database thứ ba (ví dụ `fineract_acme`) + một dòng trong `tenant_server_connections` + một dòng trong `tenants`.

### 2.5 Nhìn nhầm database — cách kiểm tra

Triệu chứng: mở DBeaver/pgAdmin vào `fineract_tenants` và thấy "rất nhiều bảng". Thực tế GUI đang trỏ nhầm sang `fineract_default`. Kiểm tra bằng số liệu, đừng tin sidebar:

```sql
-- Luôn hỏi trước: tôi đang ở DB nào?
SELECT current_database();

-- Đếm bảng thật của DB hiện tại
SELECT count(*) FROM information_schema.tables
WHERE table_schema = 'public';

-- So sánh 2 DB mà không cần đổi kết nối
SELECT datname, pg_size_pretty(pg_database_size(datname))
FROM pg_database ORDER BY datname;
```

Kết quả mong đợi:

```text
current_database | count
-----------------+-------
fineract_tenants |     6
fineract_default |   284

datname          | size
-----------------+-------
fineract_default | 27 MB
fineract_tenants | 8087 kB
postgres         | 7575 kB      ← DB maintenance, 0 bảng người dùng
```

Nếu thấy `284` thì đang ở DB nghiệp vụ — đúng như thiết kế, không phải lỗi.

## 3. Cấu trúc file

| File | Vai trò |
| :--- | :--- |
| `core/fineract/docker-compose.yml` | 2 service + healthcheck + volume, port tham số hoá |
| `core/fineract/init/01-init.sh` | Chạy 1 lần khi volume rỗng: tạo role `postgres`, 2 database |
| `.env.example` | Template cấu hình (copy thành `.env`) |
| `infra/scripts/lib.sh` | Helpers: `api`, `api_status`, `jget`, `jpath`, `jlen`, `wait_for_health` |
| `infra/scripts/jsonutil.py` | Parse JSON bằng python3 (không cần `jq`) |
| `infra/scripts/core-up.sh` | Dựng stack + chờ health |
| `infra/scripts/core-test.sh` | Health gate: auth bắt buộc + `GET /offices` trả 200 |
| `infra/scripts/core-flow.sh` | Toàn bộ luồng nghiệp vụ + assert số dư và bút toán |
| `infra/scripts/core-journal.sh` | In bảng Debit/Credit và kiểm tra cân đối |
| `Makefile` | Wrapper mỏng — logic nằm hết trong script |

## 4. Chạy

```bash
cp .env.example .env          # đổi port nếu 8443/5432 đã bị chiếm
make core-up                  # lần đầu 10–25 phút (Liquibase), lần sau ~60s
make core-test                # health gate
make core-flow                # luồng nghiệp vụ đầy đủ
make core-journal             # xem bút toán
make core-down                # dừng, giữ data
make core-reset               # dừng và XOÁ data volume
```

Không có `make` thì gọi script trực tiếp — Makefile chỉ là wrapper:

```bash
bash infra/scripts/core-up.sh
bash infra/scripts/core-test.sh
bash infra/scripts/core-flow.sh
```

**Yêu cầu:** Docker + Docker Compose v2, `python3`, `curl`.

## 5. Vì sao port được parameterize

`8443` và `5432` gần như luôn bị chiếm trên máy dev. Compose đọc `FINERACT_HTTPS_PORT` / `POSTGRES_HOST_PORT` từ `.env`, nên không phải sửa file tracked:

```bash
FINERACT_HTTPS_PORT=8444
POSTGRES_HOST_PORT=5432
```

`lib.sh` đọc cùng `.env` để `API_BASE` luôn khớp port đã map.

## 6. Luồng nghiệp vụ `core-flow.sh`

| Bước | API | Assert |
| :-: | :--- | :--- |
| 1 | `GET /offices` | HTTP 200 |
| 2 | `POST /glaccounts` ×5 | tạo Chart of Accounts (`1001`, `1101`, `2001`, `4001`, `5001`); idempotent theo `glCode` |
| 3 | `POST /clients` ×2 | trả `resourceId` |
| 4 | `POST /savingsproducts` | `accountingRule=2` (cash) + GL mapping |
| 5 | `POST /savingsaccounts` → `?command=approve` → `?command=activate` | đủ 3 bước mới giao dịch được |
| 6 | `?command=deposit` 1,000 | — |
| 7 | `?command=withdrawal` 200 | `summary.accountBalance == 800` |
| 8 | `POST /loanproducts` | `accountingRule=2` + GL mapping |
| 9 | `POST /loans` → approve → disburse 5,000 | dùng `actualDisbursementDate` |
| 10 | `?command=repayment` 500 | `0 < principalOutstanding < 5000`, `principalPaid > 0` |
| 11 | `GET /journalentries` | có cả dòng `DEBIT` và `CREDIT` |
| 12 | — | `sum(debit) == sum(credit)` và `> 0` |

Kết quả tham chiếu của một lần chạy sạch:

```text
[13] verify loan summary after the 500 repayment
  principalOutstanding=4596.06
  principalPaid=403.94  interestPaid=96.06
[15] assert double entry: sum(debit) == sum(credit)
  total debit =7900.0
  total credit=7900.0
  verdict: ok
```

`principalOutstanding` là `4596.06` chứ không phải `4500`: khoản trả 500 được phân bổ **lãi trước, gốc sau** (96.06 lãi + 403.94 gốc). Đây là hành vi đúng của `mifos-standard-strategy`, không phải lỗi.

## 7. Bút toán Fineract tự sinh

`make core-journal` in ra đúng lý thuyết Lesson 02:

```text
DATE         GL       ACCOUNT                          TYPE            AMOUNT
2026-12-01   2001     2001 Customer Savings Control    CREDIT          1000.0   ← nạp tiền
2026-12-01   1001     1001 Cash at Vault               DEBIT           1000.0
2026-12-01   2001     2001 Customer Savings Control    DEBIT            200.0   ← rút tiền
2026-12-01   1001     1001 Cash at Vault               CREDIT           200.0
2026-12-01   1101     1101 Loan Portfolio              DEBIT           5000.0   ← giải ngân
2026-12-01   1001     1001 Cash at Vault               CREDIT          5000.0
2026-12-01   1101     1101 Loan Portfolio              CREDIT           403.94   ← trả nợ: gốc
2026-12-01   4001     4001 Interest Income             CREDIT            96.06   ← trả nợ: lãi
2026-12-01   1001     1001 Cash at Vault               DEBIT            500.0
```

Đối chiếu với Lesson 02: `Dr 1001 / Cr 2001` khi nạp tiền, `Dr 1101 / Cr 1001` khi giải ngân — Core tự sinh, kênh không ghi bút toán nào.

## 8. Bẫy đã gặp thật (và cách sửa)

| Triệu chứng | Nguyên nhân | Xử lý |
| :--- | :--- | :--- |
| Postgres unhealthy, log `database "fineract_tenants" does not exist` | Healthcheck `pg_isready -d <tenant db>`, nhưng DB đó chỉ được tạo **sau** initdb | Healthcheck phải trỏ DB maintenance (`postgres`) |
| Fineract chết với lỗi JDBC | Tenant DB URL dùng `localhost` | Trong container phải dùng tên service `postgres` |
| Lần đầu mất 10–25 phút, log đứng ở `Upgrade for tenant default has started` | Liquibase apply ~2200 changelog; Windows fsync qua WSL2 rất chậm | Bình thường. Theo dõi: `select count(*) from databasechangelog` tăng dần |
| `journalentries` rỗng dù đã giao dịch | `accountingRule: 1` = **NONE**, không phải cash | Phải là `2` (cash), `3` (accrual periodic), `4` (accrual upfront) |
| `POST /savingsproducts` báo `fundSourceAccountId is not supported` | Field đó không tồn tại ở savings product | Dùng `paymentChannelToFundSourceMappings: [{paymentTypeId, fundSourceAccountId}]` |
| `savingsReferenceAccountId ... expected account type was one among ASSET` | Nhầm loại GL account | `savingsReference` = ASSET, `savingsControl` = LIABILITY, `transfersInSuspense` = LIABILITY |
| `disbursementDate is not supported` | Field đổi tên ở bản mới | Dùng `actualDisbursementDate` |
| `Savings product with short name ... already exists` | `shortName` tối đa 4 ký tự và phải unique toàn hệ thống | Sinh mã ngẫu nhiên 2 ký tự mỗi lần chạy |
| `make core-test` → HTTP 000 | Fineract chưa xong Liquibase, hoặc port `.env` không khớp | `make core-logs`, kiểm tra `FINERACT_HTTPS_PORT` |
| Mở `fineract_tenants` thấy "rất nhiều bảng" | GUI đang xem nhầm `fineract_default` | `SELECT current_database();` — tenants = 6 bảng, default = 284 (xem §2.5) |
| `/offices` không có header tenant → HTTP **400** (không phải 401) | Thiếu `Fineract-Platform-TenantId` bị chặn ở tầng tenant resolver | Muốn test auth thì phải gửi header tenant, khi đó mới trả 401 |

## 9. Checklist hoàn thành

Đã chạy thật trên máy Windows + Docker Desktop:

- [x] `core-up` dựng stack, chờ health (`health=200`, 2171 changelog đã apply).
- [x] `core-test` → auth 401 khi không có credential, `GET /offices` HTTP 200.
- [x] `core-flow` PASS: 2 client, savings balance `800`, loan `5000` giải ngân + trả `500`, principal còn `4596.06`.
- [x] `core-journal` → `Balanced: ok`, tổng Debit == tổng Credit (`7900` ở lần chạy sạch).
- [x] `core-up` chạy lại khi stack đang chạy → `already up`, không tạo trùng.
- [ ] `make core-up` / `make core-down` — Makefile chỉ là wrapper mỏng gọi đúng các script trên; máy sandbox không có `make` nên chưa chạy qua `make`.
