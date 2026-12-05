# Bài 02 — Sổ cái kép, GL và EOD

> **Bạn sẽ hiểu:** balance và ledger khác nhau ở đâu, một giao dịch sinh ra bút toán thế nào, và EOD làm gì.
> **Cần trước:** [Bài 01](/01-nghiep-vu-loi/lesson-01-core-banking-vs-crud) · **Thời gian:** 35 phút · **Trạng thái:** ✅ chạy được ngay

## Vì sao

Bạn sẽ gặp hai thứ trông giống nhau: **balance** (số dư hiển thị) và **ledger** (sổ cái). Người mới hay sửa balance khi lệch, và đó là lỗi không thể sửa. Balance là kết quả tính lại được từ ledger; ledger là sự thật. Lệch thì phải tìm bút toán thiếu, không được nhích số dư.

Trong Fineract, chuỗi thực thể là:

`Client → Product → Account → Transaction → Journal Entry`

Product quyết định lãi suất, phí, và **map sang GL account**. Account là thể hiện của Product cho một Client. Transaction là ý định của người dùng. Journal Entry là bút toán kế toán thật.

**Kế toán kép**: nạp 100.000đ vào tài khoản tiết kiệm sinh hai dòng — Nợ (Debit) quỹ tiền mặt 100.000, Có (Credit) tài khoản khách 100.000. Tổng Nợ trừ tổng Có luôn bằng 0. Đây là thứ duy nhất chứng minh hệ thống không tự sinh tiền.

**EOD/COB** (End of Day / Close of Business): cuối ngày nghiệp vụ, hệ thống chạy batch — tính lãi, thu phí, chốt số dư, đối soát, rồi tăng ngày nghiệp vụ. EOD chỉ được chạy **một lần mỗi ngày**; chạy hai lần là tính lãi hai lần.

## Hình dung

| Khái niệm | Là gì | Sai thì hỏng ở đâu |
| :--- | :--- | :--- |
| Balance | Số dư hiển thị, tính lại được | Sửa tay → mất dấu vết kiểm toán |
| Ledger | Danh sách bút toán bất biến | Ghi đè → không đối soát được |
| GL account | Tài khoản kế toán tổng hợp | Map sai → báo cáo tài chính sai |
| EOD | Batch cuối ngày | Chạy 2 lần → tính lãi 2 lần |

## Làm

Đọc luồng thật trong repo, không cần chạy:

```bash
# Các bước tạo GL account và kiểm bút toán
sed -n '30,45p' infra/scripts/core-flow.sh

# Đoạn kiểm Nợ = Có
grep -n -A6 "sum Dr\|balance" infra/scripts/core-journal.sh | head -30
```

## Phải thấy

`core-flow.sh` tạo 5 GL account với mã `1001` (tiền mặt), `1101` (dư nợ cho vay), `2001` (tiền gửi khách), `4001` (thu nhập lãi), `5001` (chi phí lãi). Đây là chart of accounts tối thiểu.

`core-journal.sh` in bút toán rồi khẳng định tổng Nợ bằng tổng Có. Nếu lệch, script thoát lỗi — đó là điểm mấu chốt: hệ thống tự chứng minh mình cân.

## Hiện trạng repo

Có sẵn: `infra/scripts/core-flow.sh`, `core-journal.sh`.
Bản sâu hơn về nghiệp vụ: [docs/01-business-domain.md](https://github.com/DooxFonggg/core-banking-labs/blob/main/docs/01-business-domain.md).

## Tự kiểm

1. Vì sao balance không phải nguồn sự thật?
2. Nạp 100.000đ sinh ra cặp bút toán nào?
3. EOD chạy hai lần trong một ngày thì hỏng cái gì?
