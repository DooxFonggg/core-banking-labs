# Phụ lục C — Bảng GL mapping

Tra cứu nhanh: **giao dịch nào sinh bút toán Dr/Cr nào**. Nguồn: `acc_product_mapping` của product đang dùng, đọc từ stack sau khi chạy `core-flow.sh`.

## 1. Nguyên tắc

Fineract không lưu "bút toán mẫu". Nó đọc mapping của product **tại thời điểm giao dịch**:

```text
transaction type  →  financial_account_type  →  acc_product_mapping  →  gl_account_id
```

Vì vậy: đổi mapping hôm nay **không** làm đổi bút toán của giao dịch hôm qua.

## 2. `financial_account_type` — các khe mapping

### Savings product (`m_savingsproduct`)

| Field body | `financial_account_type` | Loại GL bắt buộc |
| :--- | :-: | :--- |
| `savingsReferenceAccountId` | 1 | ASSET |
| `savingsControlAccountId` | 2 | LIABILITY |
| `incomeFromFeeAccountId` | 3 | INCOME |
| `incomeFromPenaltyAccountId` | 4 | INCOME |
| `incomeFromInterestId` | 5 | INCOME |
| `interestOnSavingsAccountId` | 6 | EXPENSE |
| `writeOffAccountId` | 7 | EXPENSE |
| `overdraftPortfolioControlId` | 8 | ASSET |
| `transfersInSuspenseAccountId` | 9 | LIABILITY |

### Loan product (`m_loanproduct`)

| Field body | `financial_account_type` | Loại GL |
| :--- | :-: | :--- |
| `fundSourceAccountId` | 1 | ASSET |
| `loanPortfolioAccountId` | 2 | ASSET |
| `transfersInSuspenseAccountId` | 3 | LIABILITY |
| `incomeFromFeeAccountId` | 4 | INCOME |
| `incomeFromPenaltyAccountId` | 5 | INCOME |
| `incomeFromRecoveryAccountId` | 6 | INCOME |
| `writeOffAccountId` | 7 | EXPENSE |
| `interestOnLoanAccountId` | 8 | INCOME |
| `overpaymentLiabilityAccountId` | 10 | LIABILITY |

## 3. Bút toán của từng giao dịch

Với product của `core-flow.sh`:

| GL | Tên | type |
| :--- | :--- | :-: |
| 1001 | Cash at Vault | 1 ASSET |
| 1101 | Loan Portfolio | 1 ASSET |
| 2001 | Customer Savings Control | 2 LIABILITY |
| 4001 | Interest Income | 4 INCOME |
| 5001 | Interest Expense | 5 EXPENSE |

### 3.1 Savings

| Giao dịch | Command | Dr | Cr |
| :--- | :--- | :--- | :--- |
| Nạp tiền | `deposit` | `1001 Cash at Vault` | `2001 Customer Savings Control` |
| Rút tiền | `withdrawal` | `2001 Customer Savings Control` | `1001 Cash at Vault` |
| Phí | `payCharge` | `2001 Customer Savings Control` | `4001 Interest Income` |
| Post lãi (job) | `Post Interest` | `5001 Interest Expense` | `2001 Customer Savings Control` |
| Xoá nợ | — | `5001 Interest Expense` | `2001 Customer Savings Control` |
| Chuyển khoản — vế nguồn | `accounttransfers` | `2001 Customer Savings Control` | `2001` của chi nhánh đích |
| Chuyển khoản — vế đích | `accounttransfers` | `2001` của chi nhánh nguồn | `2001` của chi nhánh đích |

### 3.2 Loan

| Giao dịch | Command | Dr | Cr |
| :--- | :--- | :--- | :--- |
| Giải ngân | `disburse` | `1101 Loan Portfolio` | `1001 Cash at Vault` |
| Trả nợ — gốc | `repayment` | `1001 Cash at Vault` | `1101 Loan Portfolio` |
| Trả nợ — lãi | `repayment` | `1001 Cash at Vault` | `4001 Interest Income` |
| Trả nợ — phí | `repayment` | `1001 Cash at Vault` | `4001 Interest Income` |
| Xoá nợ | `writeoff` | `5001 Interest Expense` | `1101 Loan Portfolio` |
| Tất toán | `foreclosure` | như `repayment` | |
| Hoàn tiền dư | `refundByCash` | `1101 Loan Portfolio` | `1001 Cash at Vault` |
| Charge-off | `charge-off` | `5001 Interest Expense` | `1101 Loan Portfolio` |

### 3.3 Bút toán nhập tay

| Endpoint | Dr | Cr |
| :--- | :--- | :--- |
| `POST /journalentries` | `debitAccountId` | `creditAccountId` |
| `POST /journalentries/{transactionId}?command=reverse` | đảo của giao dịch gốc | |

## 4. Ví dụ đầy đủ từ `core-flow.sh`

| # | Giao dịch | Số tiền | Dr | Cr |
| :-: | :--- | ---: | :--- | :--- |
| 1 | nạp | 1.000 | 1001 | 2001 |
| 2 | rút | 200 | 2001 | 1001 |
| 3 | giải ngân | 5.000 | 1101 | 1001 |
| 4 | trả nợ gốc | 403,94 | 1001 | 1101 |
| 5 | trả nợ lãi | 96,06 | 1001 | 4001 |
| | **tổng** | | **6.700,00** | **6.700,00** |

Bảng trên là **một** luồng. `core-flow.sh` có thể đã chạy nhiều lần — tổng thật trong DB lớn hơn, nhưng vẫn bằng nhau ở hai vế. Output của `bash infra/scripts/core-journal.sh` khi chạy một lần:

```text
Total DEBIT : 6700.0
Total CREDIT: 6700.0
Balanced    : ok
```

(Đó là con số của **một** luồng trên volume vừa reset. Database đang dùng trong lab đã chạy seed hai lần nên `core-journal.sh` in `13410.0` — hai vế vẫn bằng nhau.)

## 5. Kiểm tra bằng API

```bash
API=https://localhost:8444/fineract-provider/api/v1
TENANT='Fineract-Platform-TenantId: default'

# toàn bộ sổ cái
curl -k -s -u mifos:password -H "$TENANT" "$API/journalentries?limit=500"

# bút toán của một giao dịch
curl -k -s -u mifos:password -H "$TENANT" \
  "$API/journalentries?transactionId=S15&transactionDetails=true"

# bút toán của một GL
curl -k -s -u mifos:password -H "$TENANT" \
  "$API/journalentries?glAccountId=1&fromDate=01%20December%202026&toDate=01%20December%202026&dateFormat=dd%20MMMM%20yyyy&locale=en"
```

## 6. Kiểm tra bằng SQL

```sql
-- cân đối toàn hệ thống; type_enum 1 = CREDIT, 2 = DEBIT
SELECT SUM(CASE WHEN type_enum = 2 THEN amount ELSE 0 END) AS total_debit,
       SUM(CASE WHEN type_enum = 1 THEN amount ELSE 0 END) AS total_credit
FROM acc_gl_journal_entry
WHERE reversed = false;

-- số dư tự nhiên: ASSET/EXPENSE = Dr - Cr, còn LIABILITY/EQUITY/INCOME = Cr - Dr
SELECT a.gl_code, a.name, a.classification_enum,
       SUM(CASE WHEN e.type_enum = 2 THEN e.amount ELSE -e.amount END) AS debit_minus_credit
FROM acc_gl_account a
JOIN acc_gl_journal_entry e ON e.account_id = a.id AND e.reversed = false
GROUP BY a.gl_code, a.name, a.classification_enum
ORDER BY a.gl_code;

-- mapping của một product
SELECT m.financial_account_type, a.gl_code, a.name
FROM acc_product_mapping m
JOIN acc_gl_account a ON a.id = m.gl_account_id
WHERE m.product_id = 1;
```

## 7. Bẫy

| Triệu chứng | Nguyên nhân | Sửa |
| :--- | :--- | :--- |
| Journal rỗng dù giao dịch thành công | product `accountingRule = 1` (NONE) | đổi sang `2` |
| `expected account type was one among ASSET` | nhầm `savingsReference` với `savingsControl` | reference = ASSET, control = LIABILITY |
| Bút toán có nhưng số dư sai | product bị đổi mapping giữa chừng | mapping có hiệu lực từ lần giao dịch kế tiếp, không hồi tố |
| `Σ Dr ≠ Σ Cr` | một dòng bị ghi thiếu do lỗi | `core-journal.sh` exit 1; tìm `transaction_id` lẻ |
| Không post được bút toán tay | GL `manualEntriesAllowed = false` hoặc kỳ đã `glclosure` | kiểm cả hai |
