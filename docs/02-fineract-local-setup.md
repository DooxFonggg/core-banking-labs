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

## 2. Cấu trúc file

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

## 3. Chạy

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

## 4. Vì sao port được parameterize

`8443` và `5432` gần như luôn bị chiếm trên máy dev. Compose đọc `FINERACT_HTTPS_PORT` / `POSTGRES_HOST_PORT` từ `.env`, nên không phải sửa file tracked:

```bash
FINERACT_HTTPS_PORT=8444
POSTGRES_HOST_PORT=5432
```

`lib.sh` đọc cùng `.env` để `API_BASE` luôn khớp port đã map.

## 5. Luồng nghiệp vụ `core-flow.sh`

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

## 6. Bút toán Fineract tự sinh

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

## 7. Bẫy đã gặp thật (và cách sửa)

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
| `/offices` không có header tenant → HTTP **400** (không phải 401) | Thiếu `Fineract-Platform-TenantId` bị chặn ở tầng tenant resolver | Muốn test auth thì phải gửi header tenant, khi đó mới trả 401 |

## 8. Checklist hoàn thành

Đã chạy thật trên máy Windows + Docker Desktop:

- [x] `core-up` dựng stack, chờ health (`health=200`, 2171 changelog đã apply).
- [x] `core-test` → auth 401 khi không có credential, `GET /offices` HTTP 200.
- [x] `core-flow` PASS: 2 client, savings balance `800`, loan `5000` giải ngân + trả `500`, principal còn `4596.06`.
- [x] `core-journal` → `Balanced: ok`, tổng Debit == tổng Credit (`7900` ở lần chạy sạch).
- [x] `core-up` chạy lại khi stack đang chạy → `already up`, không tạo trùng.
- [ ] `make core-up` / `make core-down` — Makefile chỉ là wrapper mỏng gọi đúng các script trên; máy sandbox không có `make` nên chưa chạy qua `make`.
