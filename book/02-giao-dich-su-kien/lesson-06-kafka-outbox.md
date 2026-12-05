# Bài 06 — Kafka và Outbox pattern

> **Bạn sẽ hiểu:** vì sao "commit DB rồi publish Kafka" làm mất event, và outbox sửa nó thế nào.
> **Cần trước:** [Bài 05](/02-giao-dich-su-kien/lesson-05-gateway-integration) · **Thời gian:** 75 phút · **Trạng thái:** 🧭 tự dựng

## Vì sao

Sau khi chuyển tiền commit, hệ thống phải báo cho người khác: fraud chấm điểm, notification gửi tin, DWH ghi sổ. Cách ngây thơ là gọi Kafka ngay sau khi commit — hai bước, hai hệ thống, không có transaction chung. Process chết giữa hai bước thì giao dịch đã nằm trong sổ cái mà event không bao giờ tới Kafka. Fraud không thấy, DWH thiếu một dòng. Không retry nào cứu được: app không còn biết mình bỏ sót gì.

Đảo thứ tự — publish trước, commit sau — tệ hơn: event báo "đã chuyển 100k" trong khi transaction rollback. Consumer hành động trên một giao dịch không tồn tại.

**Outbox** buộc hai việc vào một transaction. Bảng `outbox` nằm trong cùng database với nghiệp vụ, nên `INSERT` event và ghi bản ghi nghiệp vụ commit hoặc rollback cùng nhau. Một worker riêng đọc bảng đó, đẩy lên Kafka, rồi đánh dấu đã gửi. App chết ngay sau commit cũng không sao: event đã nằm trong DB, worker khởi động lại sẽ gửi tiếp.

Trong lab, "nghiệp vụ" là bản ghi chuyển tiền của integration service, nên outbox nằm trong DB riêng của nó. Fineract là hệ thống ngoài, không ghi chung transaction — với nó bạn dựa vào idempotency key ở Bài 04.

Cái giá phải trả: **ít nhất một lần gửi**. Worker có thể gửi xong rồi chết trước khi kịp đánh dấu, lần sau gửi lại. Đó là lý do Bài 07 tồn tại.

## Hình dung

```text
1. BEGIN
     INSERT transfer record + journal entry   ← nghiệp vụ
     INSERT INTO outbox (event)               ← cùng transaction
   COMMIT

2. Relay worker: SELECT * FROM outbox WHERE published_at IS NULL
3.   → produce lên Kafka topic "transfer.posted"
4.   → UPDATE outbox SET published_at = now()
```

## Làm

Tạo bảng trong DB riêng của integration service — thêm Postgres của bạn, không đụng schema `fineract_default`:

```sql
CREATE TABLE outbox (
  id           bigserial PRIMARY KEY,
  event_id     uuid NOT NULL UNIQUE,
  event_type   text NOT NULL,
  payload      jsonb NOT NULL,
  created_at   timestamptz NOT NULL DEFAULT now(),
  published_at timestamptz
);
CREATE INDEX ON outbox (id) WHERE published_at IS NULL;
```

Relay worker chạy vòng lặp: đọc batch chưa gửi, produce, đánh dấu. Kafka đặt trong `platform/kafka/` — thư mục trống, bạn tự viết compose; một broker KRaft là đủ.

Bài kiểm quan trọng nhất là kill app ngay sau commit:

```bash
pkill -9 -f integration-service   # ngay khi log hiện "committed"
# khởi động lại, đợi relay chạy
docker exec -it kafka kafka-console-consumer.sh \
  --bootstrap-server localhost:9092 --topic transfer.posted \
  --from-beginning --max-messages 1
```

## Phải thấy

Kỳ vọng: consumer in ra đúng event của giao dịch vừa commit, dù app đã bị `kill -9` ngay sau commit. `SELECT count(*) FROM outbox WHERE published_at IS NOT NULL` bằng số event đã tới Kafka.

Nếu event không tới, kiểm theo thứ tự: bảng outbox có dòng không (không có nghĩa là insert nằm ngoài transaction), worker có chạy không, topic có tồn tại không. ⚠️ Đừng "sửa" bằng cách publish ngay trong request handler — bạn vừa quay lại đúng chỗ hỏng ban đầu.

## Hiện trạng repo

`platform/kafka/` và `apps/integration-service/` chỉ có `.gitkeep`. Repo chưa có code; bài này là bài tập dựng outbox và relay từ đầu.

## Tự kiểm

1. Vì sao không thể commit rồi publish mà vẫn đảm bảo không mất event?
2. Outbox ghi ở đâu để event sống sót khi process chết?
3. Vì sao outbox dẫn tới gửi ít nhất một lần?
