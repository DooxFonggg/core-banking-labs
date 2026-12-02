# 02 — Khởi chạy Apache Fineract + PostgreSQL Local

> Hands-on lab: chạy Core Banking thật bằng Docker Compose, tạo dữ liệu qua API, rồi **kiểm chứng bằng giao diện**.
>
> Ảnh cuối bài chụp từ chính stack này sau khi `core-flow.sh` chạy xong. Đăng nhập từng bước: [docs/README.md](README.md).

## 1. Lab gồm những gì

```text
[browser :4200] ──HTTPS :8444──▶ [Apache Fineract] ──JDBC :5432──▶ [PostgreSQL 15]
[curl / script]                    banking-fineract                 banking-postgres
                                                                    ├─ fineract_tenants  (metadata)
                                                                    └─ fineract_default  (nghiệp vụ)
```

| Service | Container | Cổng host | Vai trò |
| :--- | :--- | :--- | :--- |
| `postgres` | `banking-postgres` | 5432 | 2 database: metadata + nghiệp vụ |
| `fineract` | `banking-fineract` | 8444 | Core Banking, REST API |
| `web-app` | `banking-web-app` | 4200 | UI (Mifos X Web App, bản dịch tiếng Việt) |

Browser gọi **thẳng** Fineract, không qua proxy — nên phải accept cert tự ký ở cổng 8444 trước lần đầu.

Kiểm tra cả 3 service:

```bash
docker compose -f core/fineract/docker-compose.yml --env-file .env ps
```

Kỳ vọng: cả 3 `Up ... (healthy)`.

## 2. Hai database: `fineract_tenants` vs `fineract_default`

`init/01-init.sh` chỉ tạo **2 database rỗng**; toàn bộ 284+ bảng do Fineract tự dựng bằng Liquibase lần boot đầu.

| | `fineract_tenants` | `fineract_default` |
| :--- | :--- | :--- |
| Vai trò | metadata **nền tảng** | dữ liệu **nghiệp vụ** của tenant `default` |
| Số bảng | 6 | 284 (+851 index) |
| Bảng chính | `tenants`, `tenant_server_connections`, `timezones`, `m_tenant_oidc_config` | `m_client`, `m_appuser`, `m_loan`, `m_savings_account`, `acc_gl_journal_entry`, `acc_gl_account` |
| Đọc bởi | `FINERACT_HIKARI_JDBC_URL` | `FINERACT_DEFAULT_TENANTDB_*` |
| Liquibase changelog | 22 | 2171 |

### 2.1 `fineract_tenants` — 6 bảng, "sổ hộ khẩu" của hệ thống

Database này **nhỏ**, đây là chỗ hay bị nhầm. Đo trên stack đang chạy:

| Bảng | Số dòng | Nội dung |
| :--- | ---: | :--- |
| `tenants` | 1 | tenant: `identifier` (`default`), tên, timezone, `oltp_id`, `report_id` |
| `tenant_server_connections` | 1 | kết nối tới DB nghiệp vụ: host, port, DB name, user, pool size |
| `timezones` | 415 | tra cứu múi giờ — thứ duy nhất làm DB trông "to" (8 MB) |
| `m_tenant_oidc_config` | 0 | cấu hình OIDC/SSO riêng tenant (rỗng khi chưa bật SSO) |
| `databasechangelog` | 22 | Liquibase của **tenant store** |
| `databasechangeloglock` | 1 | khoá chống 2 instance migrate cùng lúc |

Mô hình thật lộ ra qua khoá ngoại:

```text
tenants.oltp_id    ──FK──▶ tenant_server_connections.id   (DB nghiệp vụ)
tenants.report_id  ──FK──▶ tenant_server_connections.id   (DB báo cáo, optional)
tenants.identifier UNIQUE                                  (chính là header TenantId)
```

**Mỗi tenant có thể trỏ tới 2 DB**: một cho OLTP (ghi giao dịch), một cho reporting (read-only, thường là replica). Đó là lý do bảng tên `tenant_server_connections` (số nhiều).

Dữ liệu thật:

```text
tenants:                   id=1  identifier=default  name=Default Demo Tenant  timezone=Asia/Kolkata
tenant_server_connections: id=1  schema_server=postgres  schema_name=fineract_default
                                 schema_server_port=5432  schema_username=postgres
                                 auto_update=1  pool_max_active=40
```

`auto_update=1` là công tắc "tự chạy Liquibase cho tenant DB lúc boot" — nên `01-init.sh` không cần tạo bảng, chỉ cần tạo DB rỗng đúng owner.

### 2.2 `fineract_default` — 284 bảng nghiệp vụ

Fineract là monolith nghiệp vụ, tất cả nằm trong **một** schema `public`:

| Prefix | Số bảng | Nhóm |
| :--- | ---: | :--- |
| `m_` | 232 | master data: `m_client`, `m_loan`, `m_savings_account`, `m_appuser` |
| `acc_` | 8 | kế toán: `acc_gl_account`, `acc_gl_journal_entry`, `acc_gl_closure` |
| `batch_` | 7 | Spring Batch (EOD/COB) |
| `c_` | 5 | cấu hình runtime |
| `oauth_` | 3 | OAuth2 token/client |
| `ppi_` / `scheduled_` / `stretchy_` | 3 mỗi loại | PPI scoring, SMS/email, reporting |
| `twofactor_` / `sms_` / `x_` | 2 mỗi loại | 2FA, SMS, bảng mở rộng |
| `r_` | 1 | `r_enum_value` — toàn bộ enum |
| khác | 11 | `job`, `job_run_history`, `interop_identifier`… |

**284 bảng này nhân với số tenant.** Tenant thứ hai = thêm 284 bảng trong một database riêng, không đụng `fineract_tenants`.

### 2.3 Vì sao tách 2 database

| | Gộp 1 DB | Tách 2 DB (hiện tại) |
| :--- | :--- | :--- |
| Thêm tenant | thêm cột `tenant_id` vào 284 bảng + sửa mọi query | `CREATE DATABASE` + 1 dòng cấu hình |
| Cô lập dữ liệu | rủi ro lộ chéo tenant do quên `WHERE` | ranh giới vật lý ở tầng database |
| Nâng cấp | migrate 1 lần cho tất cả | migrate từng tenant, rollout dần |
| Backup | một khối | riêng từng tenant |
| Chi phí | rẻ | mỗi tenant thêm ~27 MB + pool riêng |

### 2.4 Định tuyến tenant

```mermaid
flowchart LR
    A["request<br/>Fineract-Platform-TenantId: default"] --> B["tenants<br/>identifier = default"]
    B --> C["tenant_server_connections<br/>schema_name=fineract_default"]
    C --> D["JDBC → fineract_default<br/>auto_update=1 → Liquibase"]
    D --> E["API nghiệp vụ"]
```

`default` chỉ là tenant **đầu tiên**, không phải tenant duy nhất. Thêm tenant thứ hai → thêm database thứ ba (`fineract_acme`) + 1 dòng `tenants` + 1 dòng `tenant_server_connections`.

### 2.5 Nhìn nhầm database — kiểm tra bằng số liệu

Triệu chứng: mở DBeaver/pgAdmin vào `fineract_tenants` và thấy "rất nhiều bảng" — thực ra GUI đang trỏ nhầm sang `fineract_default`.

```sql
SELECT current_database();

SELECT count(*) FROM information_schema.tables WHERE table_schema = 'public';

SELECT datname, pg_size_pretty(pg_database_size(datname))
FROM pg_database ORDER BY datname;
```

```text
fineract_tenants |     6
fineract_default |   284

fineract_default | 27 MB
fineract_tenants | 8087 kB
postgres         | 7575 kB   ← DB maintenance, 0 bảng người dùng
```

Thấy `284` là đang ở DB nghiệp vụ — đúng thiết kế, không phải lỗi.

## 3. Cấu trúc file

| File | Vai trò |
| :--- | :--- |
| `core/fineract/docker-compose.yml` | 3 service + healthcheck + volume, port tham số hoá |
| `core/fineract/init/01-init.sh` | chạy 1 lần khi volume rỗng: tạo role + 2 database |
| `.env.example` | template cấu hình (copy thành `.env`) |
| `infra/scripts/lib.sh` | helpers: `api`, `api_status`, `jget`, `jpath`, `jlen` |
| `infra/scripts/jsonutil.py` | parse JSON bằng python3 (không cần `jq`) |
| `infra/scripts/core-up.sh` | dựng stack + chờ health |
| `infra/scripts/core-test.sh` | health gate: auth bắt buộc + `GET /offices` 200 |
| `infra/scripts/core-flow.sh` | toàn bộ luồng nghiệp vụ + assert |
| `infra/scripts/core-journal.sh` | in bảng Debit/Credit, kiểm tra cân đối |
| `infra/scripts/smoke_web_app_ui.py` | kiểm tra UI đã nối đúng Fineract |
| `Makefile` | wrapper mỏng — logic nằm trong script |

## 4. Chạy

```bash
cp .env.example .env          # đổi port nếu 8443/5432 đã bị chiếm
make core-up                  # lần đầu 10–25 phút (Liquibase), lần sau ~60s
make core-test                # health gate
make core-flow                # luồng nghiệp vụ đầy đủ
make core-journal             # xem bút toán
make core-down                # dừng, GIỮ data volume
make core-reset               # dừng và XOÁ data volume
```

Không có `make` thì gọi script trực tiếp — Makefile chỉ là wrapper:

```bash
bash infra/scripts/core-up.sh
bash infra/scripts/core-test.sh
bash infra/scripts/core-flow.sh
```

**Yêu cầu:** Docker + Compose v2, `python3`, `curl`.

Gọi `docker compose` tay thì phải kèm `--env-file .env`, nếu không port rơi về mặc định `8443` và dễ đụng stack khác.

## 5. Vì sao port được parameterize

`8443`/`5432` gần như luôn bị chiếm trên máy dev. Compose đọc từ `.env`, không phải sửa file tracked:

```bash
FINERACT_HTTPS_PORT=8444
POSTGRES_HOST_PORT=5432
WEB_APP_HOST_PORT=4200
```

`lib.sh` đọc cùng `.env` để `API_BASE` luôn khớp port đã map.

## 6. `core-flow.sh` làm gì

| Bước | API | Assert |
| :-: | :--- | :--- |
| 1 | `GET /offices` | HTTP 200 |
| 2 | `POST /glaccounts` ×5 | Chart of Accounts (`1001`, `1101`, `2001`, `4001`, `5001`), idempotent theo `glCode` |
| 3 | `POST /clients` ×2 | trả `resourceId` |
| 4 | `POST /savingsproducts` | `accountingRule=2` + GL mapping |
| 5 | `POST /savingsaccounts` → `?command=approve` → `?command=activate` | đủ 3 bước mới giao dịch được |
| 6 | `?command=deposit` 1.000 | — |
| 7 | `?command=withdrawal` 200 | `summary.accountBalance == 800` |
| 8 | `POST /loanproducts` | `accountingRule=2` + GL mapping |
| 9 | `POST /loans` → approve → disburse 5.000 | dùng `actualDisbursementDate` |
| 10 | `?command=repayment` 500 | `0 < principalOutstanding < 5000`, `principalPaid > 0` |
| 11 | `GET /journalentries` | có cả `DEBIT` và `CREDIT` |
| 12 | — | `sum(debit) == sum(credit)` và `> 0` |

Kết quả một lần chạy sạch:

```text
[13] verify loan summary after the 500 repayment
  principalOutstanding=4596.06
  principalPaid=403.94  interestPaid=96.06
[15] assert double entry: sum(debit) == sum(credit)
  total debit =7900.0
  total credit=7900.0
  verdict: ok
```

`principalOutstanding` là `4596.06` chứ không phải `4500`: khoản 500 phân bổ **lãi trước, gốc sau** (96.06 + 403.94). Đây là hành vi đúng của `mifos-standard-strategy`.

## 7. Kiểm chứng bằng giao diện

API trả JSON; UI là lớp thứ hai để xác nhận dữ liệu đã vào đúng chỗ. Đăng nhập `http://localhost:4200` (`mifos` / `password`) — các bước chi tiết ở [docs/README.md](README.md).

> Chương này chỉ kiểm 4 màn hình. Hướng dẫn đầy đủ **971 endpoint** kèm ảnh từng bước nằm trong [api/](api/README.md): khách hàng ở [api/03](api/03-clients.md), tiết kiệm ở [api/06](api/06-savings-deposits.md), khoản vay ở [api/07](api/07-loans.md).

### 7.1 Khách hàng — `POST /clients` đã tạo gì

<img src="images/ui/03-clients.webp" width="820" alt="Danh sách khách hàng sau core-flow">

Mỗi dòng là một `m_client`: số tài khoản `000000039`, tên `Lab Customer A 13910`, `Active`, `Head Office`. Hậu tố `13910` do script sinh từ timestamp — chạy lại `core-flow` sẽ có thêm cặp khách mới.

### 7.2 Tiết kiệm — assert `accountBalance == 800`

<img src="images/ui/04-savings.webp" width="820" alt="Tài khoản tiết kiệm với số dư 800">

Đối chiếu 3 con số:

| Trên màn hình | Từ đâu |
| :--- | :--- |
| `Lab Savings 13910` | `POST /savingsproducts` (bước 4) |
| `000000013` | `POST /savingsaccounts` (bước 5) |
| `Số dư hiện tại $800.00` | 1.000 nạp − 200 rút, **tổng hợp từ ledger** |

### 7.3 Khoản vay — 5.000 giải ngân, 500 đã trả

<img src="images/ui/06-loan.webp" width="820" alt="Khoản vay với dư nợ còn lại">

`Số dư hiện tại $4,830.93` = `principalOutstanding` **4.596,06** + `interestOutstanding` **234,87**. Đừng nhầm với `principalOutstanding` (chỉ gốc) — hai con số đo hai thứ khác nhau.

### 7.4 Chart of Accounts — 5 tài khoản GL

<img src="images/ui/05-chart-of-accounts.webp" width="820" alt="Chart of Accounts">

Đúng 5 dòng của bước 2, kèm loại: `TÀI SẢN`, `TRÁCH NHIỆM PHÁP LÝ` (Liability), `THU NHẬP` (Income), `CHI PHÍ` (Expense). `DETAIL` = tài khoản ghi trực tiếp (khác `HEADER` chỉ để tổng hợp).

> Nhãn tiếng Việt là bản dịch máy. `TRÁCH NHIỆM PHÁP LÝ` là dịch sai của **Liability** — đúng phải là "Nợ phải trả". Xem [03-web-app-vi.md](03-web-app-vi.md).

## 8. Bút toán Fineract tự sinh

`make core-journal` in ra đúng lý thuyết của [01-business-domain.md](01-business-domain.md#57-bút-toán-thật-do-fineract-sinh):

```text
DATE        GL    ACCOUNT                      TYPE     AMOUNT
2026-12-01  2001  Customer Savings Control     CREDIT     1000.00   ← nạp 1.000
2026-12-01  1001  Cash at Vault                DEBIT      1000.00
2026-12-01  2001  Customer Savings Control     DEBIT       200.00   ← rút 200
2026-12-01  1001  Cash at Vault                CREDIT      200.00
2026-12-01  1101  Loan Portfolio               DEBIT      5000.00   ← giải ngân
2026-12-01  1001  Cash at Vault                CREDIT     5000.00
2026-12-01  1101  Loan Portfolio               CREDIT      403.94   ← trả nợ: gốc
2026-12-01  4001  Interest Income              CREDIT       96.06   ← trả nợ: lãi
2026-12-01  1001  Cash at Vault                DEBIT       500.00
```

Kênh không ghi bút toán nào — Fineract sinh từ mapping GL của product (`accountingRule=2`).

Bảng Dr/Cr đầy đủ cho mọi loại giao dịch (không chỉ 5 dòng của lab): [api/appendix-c-gl-mapping.md](api/appendix-c-gl-mapping.md). Cơ chế kế toán: [api/08-accounting.md](api/08-accounting.md).

## 9. Bẫy đã gặp thật

| Triệu chứng | Nguyên nhân | Xử lý |
| :--- | :--- | :--- |
| Postgres unhealthy, log `database "fineract_tenants" does not exist` | healthcheck `pg_isready -d <tenant db>`, nhưng DB đó tạo **sau** initdb | healthcheck phải trỏ DB maintenance (`postgres`) |
| Fineract chết với lỗi JDBC | tenant DB URL dùng `localhost` | trong container phải dùng tên service `postgres` |
| Lần đầu 10–25 phút, log đứng ở `Upgrade for tenant default has started` | ~2200 Liquibase changelog; Windows fsync qua WSL2 chậm | bình thường; theo dõi `select count(*) from databasechangelog` |
| `journalentries` rỗng dù đã giao dịch | `accountingRule: 1` = **NONE** | phải `2` (cash), `3`/`4` (accrual) |
| `POST /savingsproducts` báo `fundSourceAccountId is not supported` | field không tồn tại ở savings product | dùng `paymentChannelToFundSourceMappings: [{paymentTypeId, fundSourceAccountId}]` |
| `savingsReferenceAccountId ... expected account type was one among ASSET` | nhầm loại GL | `savingsReference` = ASSET, `savingsControl` = LIABILITY, `transfersInSuspense` = LIABILITY |
| `disbursementDate is not supported` | field đổi tên | dùng `actualDisbursementDate` |
| `Savings product with short name ... already exists` | `shortName` ≤ 4 ký tự, unique toàn hệ thống | sinh mã ngẫu nhiên mỗi lần chạy |
| `core-test` → HTTP `000` | Fineract chưa xong Liquibase, hoặc port `.env` không khớp | `make core-logs`, kiểm tra `FINERACT_HTTPS_PORT` |
| Mở `fineract_tenants` thấy "rất nhiều bảng" | GUI đang xem `fineract_default` | `SELECT current_database();` — 6 vs 284 (xem §2.5) |
| `/offices` thiếu tenant header → **400** (không phải 401) | bị chặn ở tenant resolver | muốn test auth phải gửi tenant header, khi đó mới 401 |
| UI trắng, Console `ERR_CERT_AUTHORITY_INVALID` | chưa accept cert tự ký | mở `https://localhost:8444/fineract-provider/actuator/health` một lần |
| UI hiện tiếng Anh | thiếu `vi-VI.json` trong image | `python3 infra/scripts/smoke_web_app_ui.py` |

## 10. Checklist hoàn thành

Đã chạy thật trên Windows + Docker Desktop:

- [x] `core-up` dựng 3 service, chờ health (`health=200`, 2171 changelog).
- [x] `core-test` → 401 khi không có credential, `GET /offices` 200.
- [x] `core-flow` PASS: 2 client, savings `800`, loan giải ngân 5.000 + trả 500, gốc còn `4596.06`.
- [x] `core-journal` → `Balanced: ok`, tổng Debit == Credit (`7900`).
- [x] UI đăng nhập được, thấy đúng client / savings / loan / GL như trên ảnh.
- [x] `core-down` giữ volume; `up` lại thấy nguyên dữ liệu (40 client, 9 loan).
- [ ] `make` trên máy sandbox — Makefile chỉ là wrapper; môi trường này chạy script trực tiếp.
