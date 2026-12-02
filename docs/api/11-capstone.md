# 11 — Capstone: một ngày của ngân hàng

Chương này không dạy API mới. Nó chạy xuyên 10 chương trước theo đúng thứ tự một chi nhánh làm việc trong ngày, và chỉ ra chỗ nào ghi vào sổ cái.

## Mục lục

- [1. Timeline](#1-timeline)
- [2. Id trong chương này](#2-id-trong-chương-này)
- [3. 08:00 — mở sổ](#3-0800-mở-sổ)
- [4. 08:15 — KYC khách mới](#4-0815-kyc-khách-mới)
- [5. 09:00 — mở tiết kiệm](#5-0900-mở-tiết-kiệm)
- [6. 09:30 — nạp 1.000](#6-0930-nạp-1000)
- [7. 10:00 — duyệt vay 5.000](#7-1000-duyệt-vay-5000)
- [8. 10:30 — giải ngân](#8-1030-giải-ngân)
- [9. 14:00 — khách trả 500](#9-1400-khách-trả-500)
- [10. 16:00 — kiểm quỹ teller](#10-1600-kiểm-quỹ-teller)
- [11. 17:00 — COB (close of business)](#11-1700-cob-close-of-business)
- [12. 17:30 — đối chiếu](#12-1730-đối-chiếu)
- [13. Bảng tổng hợp cuối ngày](#13-bảng-tổng-hợp-cuối-ngày)
- [14. Số dư từng GL sau ngày hôm đó](#14-số-dư-từng-gl-sau-ngày-hôm-đó)
- [15. Chạy lại chương này bằng script](#15-chạy-lại-chương-này-bằng-script)
- [16. Đọc tiếp](#16-đọc-tiếp)

## 1. Timeline

```mermaid
flowchart TD
    A["08:00 mở sổ"] --> B["08:15 KYC khách mới"]
    B --> C["09:00 mở tiết kiệm"]
    C --> D["09:30 nạp 1.000"]
    D --> E["10:00 duyệt vay 5.000"]
    E --> F["10:30 giải ngân"]
    F --> G["14:00 khách trả 500"]
    G --> H["16:00 kiểm quỹ teller"]
    H --> I["17:00 COB"]
    I --> J["17:30 đối chiếu Dr = Cr"]
```

Mỗi bước dưới đây ghi rõ: **API → UI → sổ cái**.

## 2. Id trong chương này

Các `curl` dưới đây dùng biến, không dùng số viết cứng — id đổi sau mỗi `core-reset`:

```bash
CLIENT_A=3    # khách mở tiết kiệm   (seed.json: clientA)
CLIENT_B=4    # khách vay            (seed.json: clientB)
SAVINGS=2     # tài khoản tiết kiệm  (seed.json: savings)
LOAN=2        # khoản vay            (seed.json: loan)
PRODUCT_SAVINGS=1
PRODUCT_LOAN=1
```

Đó là id của lần chạy đã sinh ra số liệu ở §14, ghi trong [`raw/seed.json`](raw/seed.json). Lấy bộ id của bạn:

```bash
python3 docs/api/tools/write_seed.py
```

> Chạy lại §5–§9 trên một stack đang chạy sẽ `400` vì tài khoản đã `Active` / khoản vay đã giải ngân — những command đó là **thứ đã tạo ra** trạng thái hiện tại, không phải thao tác lặp lại được. Muốn đi lại từ đầu: `core-reset` → `core-flow` → đọc `seed.json` mới.

## 3. 08:00 — mở sổ

**Business date.** Ngân hàng không dùng ngày máy chủ.

```bash
API=https://localhost:8444/fineract-provider/api/v1
TENANT='Fineract-Platform-TenantId: default'
curl -k -s -u mifos:password -H "$TENANT" "$API/businessdate"
```

UI: thanh trên (nếu `enable-business-date = true`).

Sổ cái: không ghi gì. Đây là bước điều kiện.

## 4. 08:15 — KYC khách mới

```bash
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"officeId":1,"legalFormId":1,"firstname":"Capstone","lastname":"Customer",
       "active":true,"activationDate":"01 December 2026",
       "dateFormat":"dd MMMM yyyy","locale":"en"}' \
  "$API/clients"
```

UI: **Khách hàng → Tạo khách hàng** (`#/clients/create`).

| Ghi vào | Nội dung |
| :--- | :--- |
| `m_client` | 1 dòng, `status_enum = 300` (Active) |
| `m_audit` | 1 dòng, `created_by = mifos` |
| Sổ cái | **không** — KYC không phải giao dịch tiền |

## 5. 09:00 — mở tiết kiệm

```bash
# submit
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"clientId":$CLIENT_A,"productId":$PRODUCT_SAVINGS,"locale":"en","dateFormat":"dd MMMM yyyy",
       "submittedOnDate":"01 December 2026"}' "$API/savingsaccounts"
# approve
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"approvedOnDate":"01 December 2026","dateFormat":"dd MMMM yyyy","locale":"en"}' \
  "$API/savingsaccounts/$SAVINGS?command=approve"
# activate
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"activatedOnDate":"01 December 2026","dateFormat":"dd MMMM yyyy","locale":"en"}' \
  "$API/savingsaccounts/$SAVINGS?command=activate"
```

UI: khách hàng → tab **Savings** → **Create**.

Sổ cái: **không**. Mở tài khoản chưa có tiền.

## 6. 09:30 — nạp 1.000

```bash
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"transactionDate":"01 December 2026","transactionAmount":1000.00,
       "paymentTypeId":1,"locale":"en","dateFormat":"dd MMMM yyyy"}' \
  "$API/savingsaccounts/$SAVINGS/transactions?command=deposit"
```

UI: trang tài khoản → **Nạp tiền**.

| Sổ cái | Dr | Cr |
| :--- | :--- | :--- |
| dòng 1 | `1001 Cash at Vault` 1.000 | |
| dòng 2 | | `2001 Customer Savings Control` 1.000 |

**Lần đầu tiên trong ngày có bút toán.** Từ đây, mọi giao dịch đều sinh đúng một cặp.

## 7. 10:00 — duyệt vay 5.000

```bash
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"clientId":4,"productId":2,"principal":5000.00,
       "loanTermFrequency":12,"loanTermFrequencyType":2,"numberOfRepayments":12,
       "repaymentEvery":1,"repaymentFrequencyType":2,"interestRatePerPeriod":1,
       "amortizationType":1,"interestType":0,"interestCalculationPeriodType":1,
       "transactionProcessingStrategyCode":"mifos-standard-strategy",
       "expectedDisbursementDate":"01 December 2026","submittedOnDate":"01 December 2026",
       "loanType":"individual","locale":"en","dateFormat":"dd MMMM yyyy"}' \
  "$API/loans"

curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"approvedOnDate":"01 December 2026","approvedLoanAmount":5000.00,
       "dateFormat":"dd MMMM yyyy","locale":"en"}' \
  "$API/loans/$LOAN?command=approve"
```

UI: **Khoản vay → Tạo khoản vay**, rồi nút **Approve**.

| Ghi vào | Nội dung |
| :--- | :--- |
| `m_loan` | 1 dòng, `status_enum = 200` (Approved) |
| `m_loan_repayment_schedule` | **12 dòng** — sinh ngay khi tạo, không chờ giải ngân |
| Sổ cái | **không** — duyệt chưa phải giải ngân |

Điểm nghiệp vụ: lịch trả nợ có trước khi có tiền. Đó là cách ngân hàng cam kết trước với khách.

## 8. 10:30 — giải ngân

```bash
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"actualDisbursementDate":"01 December 2026","transactionAmount":5000.00,
       "paymentTypeId":1,"dateFormat":"dd MMMM yyyy","locale":"en"}' \
  "$API/loans/$LOAN?command=disburse"
```

UI: nút **Disburse** trên trang khoản vay.

| Sổ cái | Dr | Cr |
| :--- | :--- | :--- |
| dòng 1 | `1101 Loan Portfolio` 5.000 | |
| dòng 2 | | `1001 Cash at Vault` 5.000 |

Đọc hiểu: **tài sản** của ngân hàng tăng (khoản phải thu), **tiền mặt** giảm. Tổng tài sản không đổi — chỉ đổi hình thái.

<img src="images/ui/11-savings-detail.webp" width="820" alt="Tài khoản tiết kiệm cuối ngày: số dư 800">

<img src="images/ui/11-loan-detail.webp" width="820" alt="Khoản vay cuối ngày: dư nợ còn lại">

<img src="images/ui/11-loan-transactions.webp" width="820" alt="Lịch sử giao dịch của khoản vay">

## 9. 14:00 — khách trả 500

```bash
curl -k -s -u mifos:password -H "$TENANT" -H "Content-Type: application/json" \
  -d '{"transactionDate":"01 December 2026","transactionAmount":500.00,
       "paymentTypeId":1,"dateFormat":"dd MMMM yyyy","locale":"en"}' \
  "$API/loans/$LOAN/transactions?command=repayment"
```

UI: tab **Transactions** → **Make Repayment**.

| Sổ cái | Dr | Cr |
| :--- | :--- | :--- |
| dòng 1 | `1001 Cash at Vault` 500 | |
| dòng 2 | | `1101 Loan Portfolio` 403,94 |
| dòng 3 | | `4001 Interest Income` 96,06 |

**Ba dòng, không phải hai.** Đây là chỗ phân bổ `mifos-standard-strategy` lộ ra: lãi trước, gốc sau.

```text
principalOutstanding: 5000 - 403.94 = 4596.06
interestOutstanding:  234.87
totalOutstanding:     4830.93
```

## 10. 16:00 — kiểm quỹ teller

```bash
curl -k -s -u mifos:password -H "$TENANT" \
  "$API/tellers/1/cashiers/1/summaryandtransactions?currencyCode=USD"
```

UI: **Tổ chức → Quỹ** (`#/organization/tellers`).

> **Bước này chưa chạy được trên lab.** Chưa có teller nào được tạo, nên `tellers/1/...` trả `404`. Muốn thấy thật: `POST /tellers` → `POST /tellers/{id}/cashiers` → `POST …/allocate` rồi mới đọc được `summaryandtransactions`. Xem [09 §2](09-operations.md).

`settle` cuối ngày ghi bút toán đưa tiền từ quỹ về kho *(suy ra)*. Không làm bước này thì quỹ teller giữ số dư vĩnh viễn — một trong những lỗi vận hành phổ biến nhất khi mới dùng Fineract.

## 11. 17:00 — COB (close of business)

```bash
# chạy các job chính
# shortName là khoá ổn định; jobId đổi sau mỗi core-reset
curl -k -s -u mifos:password -H "$TENANT" -X POST -H "Content-Type: application/json" \
  -d '{}' "$API/jobs/short-name/SA_PINT?command=executeJob"   # Post Interest
curl -k -s -u mifos:password -H "$TENANT" -X POST -H "Content-Type: application/json" \
  -d '{}' "$API/jobs/short-name/LA_UNPA?command=executeJob"   # Update NPA
```

UI: **Quản trị viên → Công việc theo lịch**.

| Job | Ghi gì |
| :--- | :--- |
| `Post Interest` | bút toán lãi tiết kiệm: Dr `5001 Interest Expense` / Cr `2001 Control` |
| `Update NPA` | đổi `m_loan.is_npa`, gắn nhãn quá hạn |
| `Add Periodic Accrual` | bút toán dồn tích (chỉ khi `accountingRule = 3`) |

## 12. 17:30 — đối chiếu

```bash
bash infra/scripts/core-journal.sh
```

```text
Total DEBIT : 13410.0
Total CREDIT: 13410.0
Balanced    : ok
```

Con số này là **toàn bộ database** (hai luồng seed + 1 bút toán tay 10 USD), không phải riêng ngày trong chương. Chạy trên một volume vừa `core-reset` + `core-flow` một lần thì ra `6700.0` — đó là con số §14 dùng.

Cùng phép tính bằng SQL:

```sql
-- type_enum: 1 = CREDIT, 2 = DEBIT
SELECT SUM(CASE WHEN type_enum = 2 THEN amount ELSE 0 END) AS debit,
       SUM(CASE WHEN type_enum = 1 THEN amount ELSE 0 END) AS credit
FROM acc_gl_journal_entry
WHERE reversed = false;
```

Hai con số phải bằng nhau **luôn luôn**, không chỉ cuối ngày. Nếu lệch, có một dòng được ghi thiếu — và `core-journal.sh` sẽ `exit 1`.

## 13. Bảng tổng hợp cuối ngày

| Giờ | Bước | API chính | Sổ cái |
| :-: | :--- | :--- | :--- |
| 08:00 | mở sổ | `GET /businessdate` | — |
| 08:15 | KYC | `POST /clients` | — |
| 09:00 | mở tiết kiệm | `POST /savingsaccounts` + 2 command | — |
| 09:30 | nạp 1.000 | `POST …/transactions?command=deposit` | 2 dòng |
| 10:00 | duyệt vay | `POST /loans` + `?command=approve` | — |
| 10:30 | giải ngân | `?command=disburse` | 2 dòng |
| 14:00 | trả 500 | `?command=repayment` | 3 dòng |
| 16:00 | kiểm quỹ | `GET …/summaryandtransactions` | 2 dòng khi `settle` *(suy ra)* |
| 17:00 | COB | `POST /jobs/short-name/{shortName}?command=executeJob` | 2 dòng/job *(suy ra)* |
| 17:30 | đối chiếu | `GET /journalentries` | Dr = Cr |

## 14. Số dư từng GL sau ngày hôm đó

Số liệu của **một** luồng (§4–§12). Database seed chạy `core-flow.sh` hai lần, nên tổng thật trong bảng lớn hơn — xem ghi chú dưới bảng.

| GL | Tên | Dr | Cr | Số dư | Loại |
| :--- | :--- | ---: | ---: | ---: | :--- |
| 1001 | Cash at Vault | 1.500 | 5.200 | **−3.700** | ASSET |
| 1101 | Loan Portfolio | 5.000 | 403,94 | **4.596,06** | ASSET |
| 2001 | Customer Savings Control | 200 | 1.000 | **800** | LIABILITY |
| 4001 | Interest Income | 0 | 96,06 | **96,06** | INCOME |
| 5001 | Interest Expense | 0 | 0 | 0 | EXPENSE |

Kiểm tra bằng phương trình kế toán: `ASSET = LIABILITY + INCOME`

```text
ASSET : −3.700 + 4.596,06 = 896,06
Nợ+Thu:     800 +   96,06 = 896,06   ✓
```

Bảng cân đối **khớp**, kể cả khi tiền mặt âm. Đó là điều đáng học: hai vế cân vì mỗi giao dịch đã ghi đúng một cặp Dr/Cr, không phải vì tiền mặt dương. Tiền mặt âm ở đây nghĩa là khoản vay đã giải ngân bằng tiền chưa được nạp vào hệ thống — trong một ngân hàng thật, số dư đó sẽ được bù bởi tài khoản **EQUITY** (vốn điều lệ) qua một bút toán `Dr 1001 / Cr 3001` lúc mở sổ.

Đối chiếu trên database thật (hai luồng + 1 bút toán tay 10 USD):

```sql
SELECT a.gl_code, a.name,
       SUM(CASE WHEN e.type_enum = 2 THEN e.amount ELSE 0 END) AS debit,
       SUM(CASE WHEN e.type_enum = 1 THEN e.amount ELSE 0 END) AS credit
FROM acc_gl_account a
JOIN acc_gl_journal_entry e ON e.account_id = a.id AND e.reversed = false
GROUP BY 1, 2 ORDER BY 1;
```

```text
gl_code | name                          | debit     | credit
1001    | 1001 Cash at Vault            |   3010.00 |  10400.00
1101    | 1101 Loan Portfolio           |  10000.00 |    807.88
2001    | 2001 Customer Savings Control |    400.00 |   2000.00
4001    | 4001 Interest Income          |      0.00 |    202.12
```

`type_enum` trong Fineract là **1 = CREDIT, 2 = DEBIT** (ngược với thứ tự thường gặp) — đây là chỗ dễ viết sai công thức nhất.

## 15. Chạy lại chương này bằng script

```bash
bash infra/scripts/core-flow.sh      # seed: client, savings 800, loan 4.596,06 còn lại
bash infra/scripts/core-journal.sh   # in sổ cái, assert Σ Dr == Σ Cr
```

Hai script này là phiên bản chạy được của §3–§11: chúng dùng đúng thứ tự API, đúng body, và dừng ngay khi một assert sai. Dùng chúng khi muốn kiểm tra stack còn đúng thay vì gõ lại từng `curl`.

## 16. Đọc tiếp

| Muốn | Đọc |
| :--- | :--- |
| Hiểu vì sao bút toán sinh ra như vậy | [01-business-domain.md](../01-business-domain.md) §5.7 |
| Dựng lại toàn bộ stack | [02-fineract-local-setup.md](../02-fineract-local-setup.md) |
| Tra một endpoint bất kỳ | [phụ lục A](appendix-a-endpoint-index.md) |
| Biết màn hình nào gọi API nào | [phụ lục B](appendix-b-ui-api-map.md) |
| Bảng GL mapping đầy đủ | [phụ lục C](appendix-c-gl-mapping.md) |
