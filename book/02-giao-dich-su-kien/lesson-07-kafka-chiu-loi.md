# Bài 07 — Kafka chịu lỗi: retry, DLQ

> **Bạn sẽ hiểu:** vì sao consumer phải idempotent, và cách retry có giới hạn thay vì kẹt cả partition.
> **Cần trước:** [Bài 06](/02-giao-dich-su-kien/lesson-06-kafka-outbox) · **Thời gian:** 60 phút · **Trạng thái:** 🧭 tự dựng

## Vì sao

Bài 06 kết thúc ở chỗ khó chịu: outbox gửi **ít nhất một lần**. Worker gửi event, chết trước khi kịp đánh dấu, lần sau gửi lại. Consumer nhận cùng một event hai lần. Với Kafka chuyện này còn thường hơn: consumer commit offset sau khi xử lý, chết giữa hai việc đó thì lần restart đọc lại từ offset cũ và xử lý lại cả batch.

Vậy consumer **phải** idempotent. Không phải "nên", mà là điều kiện để chạy được. Cách rẻ nhất: mỗi event có `event_id`; consumer ghi `event_id` vào bảng `processed_events` trong cùng transaction với việc xử lý. Gặp event đã có trong bảng thì bỏ qua. Xử lý hai lần trở thành vô hại.

Vế thứ hai: lỗi tạm thời và lỗi vĩnh viễn khác nhau. DB timeout là tạm thời — thử lại sau vài giây sẽ được. Payload sai schema là vĩnh viễn — thử một triệu lần vẫn sai. Nếu consumer thử lại mãi một event hỏng, nó không commit offset, và partition đó **kẹt**: mọi event phía sau không được xử lý dù chúng hoàn toàn bình thường.

Nên: retry có backoff cho lỗi tạm thời, và sau N lần thì đẩy event sang **DLQ** rồi commit offset để đi tiếp. DLQ là topic riêng, giữ payload gốc kèm lý do lỗi. Người vận hành đọc DLQ, sửa, phát lại. Một event hỏng không bao giờ chặn được partition.

## Hình dung

```text
event ──► consumer ──► xử lý OK ──► commit offset
                        │
                        └─ lỗi
                            ├─ tạm thời: 1s → 2s → 4s (tối đa 3 lần)
                            └─ quá 3 lần: produce "transfer.posted.DLQ"
                                          + commit offset → đi tiếp
```

## Làm

Thêm bảng dedupe vào DB của consumer. Chọn `apps/fraud-service/` hoặc `apps/notification-service/` — cả hai đều trống:

```sql
CREATE TABLE processed_events (
  event_id     uuid PRIMARY KEY,
  processed_at timestamptz NOT NULL DEFAULT now()
);
```

Vòng xử lý, gói trong một transaction:

```text
BEGIN
  INSERT INTO processed_events (event_id) VALUES ($1)
    ON CONFLICT DO NOTHING;      -- 0 dòng = đã xử lý, commit và bỏ qua
  ... xử lý nghiệp vụ ...
COMMIT
```

Bài kiểm: cho consumer chết giữa batch. Cấu hình commit offset mỗi 5 event, batch có 20 event.

```bash
pkill -9 -f fraud-service     # chết sau event thứ 7
# khởi động lại, đợi consumer đuổi kịp
```

## Phải thấy

Kỳ vọng: sau restart, `SELECT count(*) FROM processed_events` bằng đúng số event trong topic, không lớn hơn. Bảng nghiệp vụ của consumer không có dòng trùng, và không event nào mất — event 6–7 được xử lý lại và chỉ ghi một lần.

Với DLQ: bơm một event sai schema, thấy nó xuất hiện ở `transfer.posted.DLQ` sau 3 lần thử, trong khi consumer vẫn xử lý event kế tiếp. ⚠️ Nếu partition kẹt, consumer đang retry vô hạn — đó là lỗi phổ biến nhất của bài này.

## Hiện trạng repo

`apps/fraud-service/`, `apps/notification-service/` và `platform/kafka/` chỉ có `.gitkeep`. Repo chưa có code; bạn tự dựng consumer, topic và DLQ.

## Tự kiểm

1. Vì sao "ít nhất một lần" buộc consumer phải idempotent?
2. Phân biệt lỗi tạm thời và lỗi vĩnh viễn — một ví dụ mỗi loại.
3. Vì sao retry vô hạn làm hỏng cả partition, không chỉ một event?
