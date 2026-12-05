# Bài 01 — Core Banking khác CRUD ở đâu

> **Bạn sẽ hiểu:** vì sao `UPDATE balance` là lỗi nghề nghiệp, và năm yêu cầu nào đẩy ra kiến trúc phân tầng.
> **Cần trước:** không · **Thời gian:** 30 phút · **Trạng thái:** ✅ chạy được ngay

## Vì sao

Một app CRUD trừ tiền bằng một câu:

```sql
UPDATE accounts SET balance = balance - 100 WHERE id = 7;
```

Ngân hàng không làm vậy. Số dư chỉ là kết quả; cái được lưu là **bút toán bất biến**. Tự hỏi: ba tháng sau khách khiếu nại "tôi mất 100k", bạn chứng minh bằng gì? Với `UPDATE`, câu trả lời là "không có gì". Với bút toán, bạn có thời điểm, người tạo, và cặp Nợ/Có khớp nhau.

Năm yêu cầu sinh ra kiến trúc:

1. **Không ghi đè số dư** — mọi biến động là một bản ghi mới.
2. **Kế toán kép** — mỗi giao dịch có Nợ và Có, tổng bằng 0.
3. **Kênh không gọi thẳng core** — core nằm sau gateway và integration layer.
4. **Có ngày nghiệp vụ** — đóng sổ cuối ngày (EOD) tính lãi, thu phí, đối soát.
5. **Idempotent** — mạng timeout không có nghĩa là tiền chưa chuyển.

## Hình dung

```text
Mobile / Web / ATM
        │
        ▼
  API Gateway          xác thực, rate limit
        │
        ▼
 Integration Layer     idempotency, correlation ID, mapping
        │
        ▼
  Core Banking         Fineract: khách, tài khoản, sổ cái
        │
        ├──► PostgreSQL   bút toán bất biến
        └──► Kafka ──► Fraud · DWH · Notification
```

## Làm

Chưa cần chạy gì. Đọc hai chỗ trong repo, mỗi chỗ một phút:

```bash
# 1. Stack local gồm những service nào
grep -E "^  [a-z-]+:" core/fineract/docker-compose.yml

# 2. Một luồng nghiệp vụ thật gồm những bước nào
grep -n 'step "' infra/scripts/core-flow.sh
```

## Phải thấy

Lệnh 1 in ra `postgres`, `fineract`, `web-app` — đúng ba mảnh của một core banking tối thiểu.
Lệnh 2 in ra khoảng 11 bước, mở đầu bằng tạo GL account và kết thúc bằng kiểm bút toán cân.

Nếu thấy tên service khác, repo đã đổi — đọc lại file trước khi tin bài này.

## Hiện trạng repo

Có sẵn: `core/fineract/docker-compose.yml`, `infra/scripts/core-flow.sh`.
Bài này không cần code. Bài 03 sẽ chạy chúng.

## Tự kiểm

1. Vì sao không được `UPDATE` cột số dư?
2. Kênh giao dịch gọi thẳng Fineract thì hỏng ở đâu?
3. Một giao dịch nạp 100.000đ sinh ra mấy bút toán, tổng bằng bao nhiêu?
