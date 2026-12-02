# core/fineract — nghiệp vụ lõi và API

Tài liệu ngắn: đọc 5 phút để hiểu Fineract làm gì, gọi API nào cho việc gì. Mọi con số / JSON dưới đây là **output thật** từ lần chạy `infra/scripts/core-flow.sh` trên stack local.

Hướng dẫn vận hành (bật/tắt stack, script) nằm ở [`infra/scripts/README.md`](../../infra/scripts/README.md).

> **Đọc thấy khó?** Tài liệu giả định bạn biết 3 thứ: kế toán kép (Nợ/Có), REST/JSON, và thuật ngữ ngân hàng tiếng Anh. Thứ tự học tối thiểu:
> [Nợ/Có & 5 loại tài khoản](https://www.accountingcoach.com/debits-and-credits/explanation) →
> [double-entry](https://en.wikipedia.org/wiki/Double-entry_bookkeeping) →
> [HTTP status](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status) → mục 2 dưới đây.

## 0. Nguồn

| Thành phần | Nguồn |
| :--- | :--- |
| Repo lab này | [DooxFonggg/core-banking-labs](https://github.com/DooxFonggg/core-banking-labs) — nhánh `main` |
| Phần mềm core | [Apache Fineract](https://github.com/apache/fineract) — image `apache/fineract:develop` |
| Tài liệu Fineract | [System docs](https://fineract.apache.org/docs/stable/) · [API reference](https://fineract.apache.org/docs/legacy/) |
| Hướng dẫn trong repo | [`infra/scripts/README.md`](../../infra/scripts/README.md) · [`docs/02-fineract-local-setup.md`](../../docs/02-fineract-local-setup.md) |

## 1. Kết nối

| Thứ | Giá trị |
| :--- | :--- |
| Base URL | `https://localhost:8444/fineract-provider/api/v1` |
| Health (không cần auth) | `https://localhost:8444/fineract-provider/actuator/health` |
| Auth | Basic `mifos:password` (từ `.env`) |
| Tenant | header `Fineract-Platform-TenantId: default` |
| TLS | cert tự ký → luôn thêm `-k` |

Mọi request nghiệp vụ cần **đủ 2 thứ**: Basic auth + tenant header. Các lệnh dưới đây chạy từ thư mục gốc repo (`core-banking-devops-lab`).

```bash
export API=https://localhost:8444/fineract-provider/api/v1
export TENANT="Fineract-Platform-TenantId: default"

curl -k -s -u mifos:password -H "$TENANT" "$API/offices"
# [{"id":1,"name":"Head Office","externalId":"1","openingDate":[2009,1,1],"hierarchy":"."}]
```

| Thiếu gì | Kết quả | Tầng chặn |
| :--- | :--- | :--- |
| Tenant header | `400` | tenant resolver, **trước** auth |
| Basic auth | `401` | security filter |
| Sai path | `404` | Spring MVC |
| Sai method (vd. `GET .../transactions`) | `405` | Spring MVC |

## 2. Mô hình nghiệp vụ

```mermaid
flowchart LR
  O[Office / chi nhánh] --> C[Client / khách hàng]
  SP[Savings product<br/>khuôn tiết kiệm] -.-> SA[Savings account]
  LP[Loan product<br/>khuôn vay] -.-> L[Loan / khoản vay]
  C --> SA
  C --> L
  SA --> T1[Deposit / Withdrawal]
  L --> T2[Disburse / Repayment]
  T1 --> J[GL journal<br/>mỗi bút toán Dr = Cr]
  T2 --> J
  J --> R[Báo cáo / sổ cái]
```

**Product là khuôn, Account là thực thể.** Product giữ lãi suất, kỳ hạn, mapping sổ cái; Account là một hợp đồng cụ thể của một khách hàng, sinh transaction và bút toán.

| Khái niệm Fineract | Nghĩa | Ví dụ trong lab |
| :--- | :--- | :--- |
| `office` | chi nhánh | `1` = Head Office |
| `client` | khách hàng (cá nhân/tổ chức) | `40` — "Lab Customer B 13910" |
| `glaccount` | tài khoản kế toán | `1001` Cash, `1101` Loan Portfolio, `2001` Savings Control |
| `savingsproduct` | khuôn tiết kiệm + mapping GL | `16` — Lab Savings, 5%/năm |
| `savingsaccount` | tài khoản tiết kiệm của 1 client | `13` — số dư `800` |
| `loanproduct` | khuôn vay + mapping GL | `1` — Lab Loan, 12%/năm, 12 kỳ |
| `loan` | khoản vay của 1 client | `9` — 5.000, còn nợ `4.596,06` |
| `journalentry` | 1 dòng sổ cái (Dr hoặc Cr) | `S25`, `S26`, `L19`, `L21` |
| `paymenttype` | kênh thanh toán | `1` Money Transfer |

## 3. API theo nhóm

Mọi path dưới đây nối sau `$API`. POST trả `{"resourceId": <id>, "officeId": 1, "clientId": ...}`.

| Việc | Request | Ghi chú |
| :--- | :--- | :--- |
| Danh sách chi nhánh | `GET /offices` | dùng để preflight |
| Tạo tài khoản kế toán | `POST /glaccounts` | `type`: 1 ASSET, 2 LIABILITY, 3 EQUITY, 4 INCOME, 5 EXPENSE |
| Xem sổ cái | `GET /glaccounts` | trả mảng phẳng |
| Tạo khách hàng | `POST /clients` | `officeId`, `firstname`, `lastname`, `active`, `activationDate` |
| Liệt kê khách hàng | `GET /clients?limit=2` | trả `pageItems` |
| Tạo sản phẩm tiết kiệm | `POST /savingsproducts` | cần `accountingRule: 2` + mapping GL |
| Mở tài khoản tiết kiệm | `POST /savingsaccounts` | `clientId`, `productId`, `submittedOnDate` |
| Duyệt / kích hoạt | `POST /savingsaccounts/{id}?command=approve` / `?command=activate` | mỗi bước 1 request |
| Nộp / rút | `POST /savingsaccounts/{id}/transactions?command=deposit` / `?command=withdrawal` | **chỉ POST**, GET → `405` |
| Xem số dư | `GET /savingsaccounts/{id}` | `summary.accountBalance` |
| Tạo sản phẩm vay | `POST /loanproducts` | `accountingRule: 2`, `repaymentFrequencyType: 2` (tháng) |
| Tạo khoản vay | `POST /loans` | hồ sơ ở trạng thái submitted |
| Duyệt / giải ngân | `POST /loans/{id}?command=approve` / `?command=disburse` | |
| Trả nợ | `POST /loans/{id}/transactions?command=repayment` | |
| Xem dư nợ | `GET /loans/{id}` | `summary.principalOutstanding` |
| Sổ cái bút toán | `GET /journalentries?limit=500` | trả `pageItems` + `totalFilteredRecords` |
| Kênh thanh toán | `GET /paymenttypes` | `1` = Money Transfer |

### Quy ước bắt buộc

- **Ngày**: gửi `"dateFormat": "dd MMMM yyyy"` và `"locale": "en"` cùng mọi field ngày (`"02 December 2026"`). Thiếu → `400`.
- **`command=`**: Fineract dùng query param làm hành động trên cùng resource (`approve`, `activate`, `deposit`, `disburse`, `repayment`).
- **`shortName`** của product ≤ 4 ký tự, **không trùng** với product cùng loại → `400`.
- **Phân trang**: các endpoint danh sách trả `{"pageItems": [...], "totalFilteredRecords": n}`, không phải mảng trần. Riêng `/offices`, `/glaccounts`, `/paymenttypes` trả mảng trần.
- **`accountingRule: 2`** (cash based) + mapping GL đầy đủ thì mới sinh bút toán; thiếu mapping → journal rỗng dù giao dịch thành công.

## 4. Vòng đời trạng thái

```text
Savings: submitted ──approve──► approved ──activate──► Active   (mới nộp/rút được)
Loan   : submitted ──approve──► Approved ──disburse──► Active   (mới trả được)
```

`GET` account trả `status.value` (`Active`) và `status.active: true`. Loan chưa giải ngân có `waitingForDisbursal: true`.

## 5. Ví dụ thật — tiết kiệm

Nộp 1.000 rồi rút 200 trên tài khoản `13`:

```bash
curl -k -s -u mifos:password -H "$TENANT" -H 'Content-Type: application/json' \
  -X POST "$API/savingsaccounts/13/transactions?command=deposit" \
  -d '{"transactionDate":"02 December 2026","transactionAmount":1000.00,"paymentTypeId":1,"dateFormat":"dd MMMM yyyy","locale":"en"}'

curl -k -s -u mifos:password -H "$TENANT" "$API/savingsaccounts/13" \
  | python3 infra/scripts/jsonutil.py path summary.accountBalance
# 800.0
```

`summary` thật của tài khoản 13:

```json
{"totalDeposits":1000.0,"totalWithdrawals":200.0,"totalInterestEarned":0.11,
 "accountBalance":800.0,"interestNotPosted":0.11}
```

## 6. Ví dụ thật — vay 5.000, trả 500

```bash
curl -k -s -u mifos:password -H "$TENANT" -H 'Content-Type: application/json' \
  -X POST "$API/loans/9/transactions?command=repayment" \
  -d '{"transactionDate":"02 December 2026","transactionAmount":500.00,"paymentTypeId":1,"dateFormat":"dd MMMM yyyy","locale":"en"}'

curl -k -s -u mifos:password -H "$TENANT" "$API/loans/9" \
  | python3 infra/scripts/jsonutil.py path summary.principalOutstanding
# 4596.06
```

| Chỉ số | Giá trị | Nghĩa |
| :--- | ---: | :--- |
| `principalDisbursed` | 5.000,00 | đã giải ngân |
| `principalPaid` | 403,94 | gốc đã thu |
| `interestPaid` | 96,06 | lãi đã thu |
| `principalOutstanding` | 4.596,06 | còn nợ |

Trả 500 nhưng gốc chỉ giảm 403,94: **lãi được thu trước, phần còn lại mới trừ gốc** (thứ tự chuẩn của `mifos-standard-strategy`).

## 7. Bút toán kép — đọc được ngay

### 7.1 GL là gì, 5 loại tài khoản

GL (General Ledger) = sổ cái tổng hợp. Mỗi bút toán chạm **2 tài khoản**, một Nợ một Có, nên tổng luôn cân.

| Type id | Loại | Tăng bên | Ví dụ |
| :--- | :--- | :--- | :--- |
| `1` | ASSET — tài sản | Nợ (Dr) | tiền mặt, khoản cho vay |
| `2` | LIABILITY — nợ phải trả | Có (Cr) | tiền khách gửi |
| `3` | EQUITY — vốn chủ | Có (Cr) | vốn điều lệ |
| `4` | INCOME — thu nhập | Có (Cr) | lãi thu từ khoản vay |
| `5` | EXPENSE — chi phí | Nợ (Dr) | lãi trả khách |

Mã số `1001…` chỉ là quy ước đặt tên: `1xxx` tài sản, `2xxx` nợ, `4xxx` thu nhập, `5xxx` chi phí. Fineract không bắt buộc.

### 7.2 Năm tài khoản của lab

| Mã | Tên | Loại | Vì sao | Phát sinh khi |
| :--- | :--- | :--- | :--- | :--- |
| `1001` | Cash at Vault | ASSET | tiền mặt trong két là của ngân hàng | nộp/rút tiền mặt, giải ngân, thu nợ |
| `1101` | Loan Portfolio | ASSET | đã đưa tiền cho khách ⇒ khách nợ mình | giải ngân (+), thu gốc (−) |
| `2001` | Customer Savings Control | LIABILITY | khách gửi tiền ⇒ mình nợ khách | nộp (+), rút (−) |
| `4001` | Interest Income | INCOME | lãi khách trả là doanh thu | thu nợ phần lãi |
| `5001` | Interest Expense | EXPENSE | lãi trả khách là chi phí | kỳ post lãi tiết kiệm (chưa phát sinh trong lab) |

`usage` của cả 5 là `DETAIL` (ghi trực tiếp); `HEADER` chỉ để tổng hợp, không post bút toán vào được.

### 7.3 Bút toán thật

Mỗi giao dịch sinh ≥ 2 dòng `journalentry`, tổng Dr = tổng Cr. Đây là 4 cặp thật:

| Nghiệp vụ | transactionId | Nợ (DEBIT) | Có (CREDIT) |
| :--- | :--- | :--- | :--- |
| Nộp tiết kiệm 1.000 | `S25` | `1001` Cash 1.000 | `2001` Savings Control 1.000 |
| Rút tiết kiệm 200 | `S26` | `2001` Savings Control 200 | `1001` Cash 200 |
| Giải ngân 5.000 | `L19` | `1101` Loan Portfolio 5.000 | `1001` Cash 5.000 |
| Thu nợ 500 | `L21` | `1001` Cash 500 | `4001` Interest Income 96,06 + `1101` Loan Portfolio 403,94 |

Đọc trực tiếp:

```bash
curl -k -s -u mifos:password -H "$TENANT" "$API/journalentries?limit=500" \
  | python3 infra/scripts/jsonutil.py journal
```

`core-journal.sh` làm đúng việc này và assert `Σ Dr == Σ Cr`; lệch là exit `1`.

## 8. Lỗi hay gặp

| Triệu chứng | Nguyên nhân | Cách sửa |
| :--- | :--- | :--- |
| `400` "Date format" | thiếu `dateFormat` / `locale` | gửi kèm cả hai |
| `401` | thiếu `-u` hoặc sai mật khẩu | `-u mifos:password` |
| `400` ngay cả khi đã đăng nhập | thiếu tenant header | thêm `Fineract-Platform-TenantId` |
| `400` "shortName" | trùng hoặc > 4 ký tự | đổi `shortName` |
| Journal rỗng | product không có mapping GL | `accountingRule: 2` + `*AccountId` đủ |
| `405` | gọi `GET` vào `/transactions` | chỉ `POST` |
| `000` | curl không kết nối / cert | thêm `-k`, kiểm tra container + port `.env` |

## 9. Tự kiểm

```bash
bash infra/scripts/core-flow.sh      # tạo dữ liệu thật end-to-end, assert từng bước
bash infra/scripts/core-journal.sh   # in sổ cái, assert Dr = Cr
```

Chạy lại `core-flow.sh` sẽ tạo thêm client/product mới (hậu tố timestamp) — dữ liệu cộng dồn, không ghi đè.