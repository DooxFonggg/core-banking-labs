# Bài 04 — Chuyển tiền: atomicity và idempotency

> **Bạn sẽ hiểu:** vì sao trừ A và cộng B phải nằm trong một transaction, và vì sao timeout không phải là thất bại.
> **Cần trước:** [Bài 03](/01-nghiep-vu-loi/lesson-03-chay-fineract) · **Thời gian:** 60 phút · **Trạng thái:** 🧭 tự dựng

## Vì sao

Chuyển 100.000đ từ A sang B là hai bút toán: Nợ A, Có B. Nếu bạn viết hai lời gọi riêng — trừ A xong mới cộng B — thì giữa hai lời gọi có một khoảng thời gian. Process chết, mạng đứt, DB restart: tiền đã ra khỏi A mà chưa vào B. Không ai mất, không ai được, nhưng tổng tiền trong hệ thống giảm 100.000đ. Đảo thứ tự thì hệ thống tự sinh tiền.

Retry không sửa được hai lỗi đó: sau khi process chết, không ai biết nó bỏ dở ở đâu. Chỉ có một cách: hai bút toán phải nằm trong **cùng một DB transaction**. Commit thì cả hai cùng vào, rollback thì cả hai cùng biến mất.

Vế thứ hai khó hơn: **timeout không có nghĩa là thất bại**. Client chờ 30 giây không thấy phản hồi: có thể server chưa nhận, có thể đã commit xong và chỉ mất phản hồi. Client không phân biệt được. Gửi lại thì có nguy cơ chuyển hai lần; bỏ qua thì có nguy cơ mất một giao dịch khách đã yêu cầu.

Cách chặn: client sinh **Idempotency-Key** cho mỗi ý định chuyển tiền và gửi kèm header. Server lưu key cùng kết quả. Gửi lại cùng key thì trả lại kết quả cũ, không chạy lại nghiệp vụ. Key khác nghĩa là ý định mới.

## Hình dung

```text
SAI — hai transaction
  BEGIN; trừ A 100k; COMMIT;     ← process chết ở đây
  BEGIN; cộng B 100k; COMMIT;    ← không bao giờ chạy
  → 100k bốc hơi khỏi hệ thống

ĐÚNG — một transaction
  BEGIN; trừ A 100k; cộng B 100k; COMMIT;
  → hoặc cả hai, hoặc không gì cả
```

## Làm

Viết `POST /api/transfers` trong `apps/integration-service/` — thư mục trống, bạn dựng từ đầu:

```text
1. Thiếu header Idempotency-Key          → 400
2. SELECT theo key
     done    → trả response đã lưu, không gọi core
     started → tra core theo reference, chưa có thì 409
3. INSERT (key, status=started, reference=<uuid>)
     trùng key → quay lại bước 2
4. Gọi Fineract: một lệnh chuyển khoản, một cặp bút toán
5. UPDATE status=done, response=<json>
```

Bước 4 là chỗ atomicity nằm: Fineract ghi Nợ A và Có B trong một transaction của nó. Bước 3 và 5 không thể chung transaction với Fineract — đó là lý do cần `reference` và nhánh `started`.

Gọi hai lần với cùng key:

```bash
KEY=$(uuidgen)
curl -s -X POST localhost:8080/api/transfers \
  -H "Idempotency-Key: $KEY" -H 'Content-Type: application/json' \
  -d '{"from":"A","to":"B","amount":100000}'
curl -s -X POST localhost:8080/api/transfers \
  -H "Idempotency-Key: $KEY" -H 'Content-Type: application/json' \
  -d '{"from":"A","to":"B","amount":100000}'
```

Rồi đếm bút toán: `make core-journal`.

## Phải thấy

Kỳ vọng: hai response giống nhau từng byte, cùng `transferId`; lần thứ hai không sinh thêm bút toán. `make core-journal` chỉ có **một** cặp Nợ/Có 100.000đ. Bỏ header ở lần gọi thứ ba thì nhận 400 và không có bút toán mới.

Nếu thấy hai cặp bút toán, chỗ hỏng thường là bước 2 chạy sau khi đã gọi core. ⚠️ Hai request cùng key chạy song song: cả hai cùng thấy "chưa có key". Cần unique index trên cột key và bắt lỗi trùng để trả kết quả của bên thắng.

## Hiện trạng repo

`apps/integration-service/` chỉ có `.gitkeep`. Repo chưa có code — đây là bài tập. Fineract chạy được từ Bài 03, dùng làm backend cho endpoint này.

## Tự kiểm

1. Vì sao trừ A và cộng B không được tách thành hai transaction?
2. Timeout ở client chứng minh được gì, không chứng minh được gì?
3. Hai request cùng key chạy song song — cái gì bảo vệ bạn?
