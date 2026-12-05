# Bài 19 — Cutover zero-downtime

> **Bạn sẽ hiểu:** tám bước thay hệ cũ bằng hệ mới mà khách không thấy gián đoạn, và điều kiện dừng đo được ở từng bước.
> **Cần trước:** [Bài 18](/06-van-hanh-nang-cao/lesson-18-doi-soat) · **Thời gian:** 60 phút · **Trạng thái:** 🧭 tự dựng

## Vì sao

Cutover không phải "tắt cái cũ, bật cái mới". Nó là chuỗi thay đổi cho phép dừng ở bất kỳ điểm nào mà tiền vẫn đúng. Ngân hàng không có cửa sổ downtime: ATM, app, cổng liên ngân hàng chạy 24/7.

Nguyên tắc duy nhất: **mỗi bước có đường lùi, và điều kiện dừng phải đo được**. "Cảm thấy ổn" không phải điều kiện; "đối soát lệch bằng 0 trong hai chu kỳ liên tiếp" mới là.

Ba cách làm hỏng cutover. Ghi hai nơi mà chỉ đọc một nơi — dữ liệu phân kỳ âm thầm. Chuyển ghi trước khi chuyển đọc — client cũ đọc hệ mới, thấy rỗng. Tắt hệ cũ trước khi hết hạn rollback — hết đường về.

Thứ tự đúng là **đọc trước, ghi sau**. Đọc chuyển sang hệ mới thì sai hiện ra ngay và lùi được trong một giây. Ghi chuyển sau cùng, khi đã có hai nguồn ghi song song và đối soát xác nhận chúng khớp nhau.

## Hình dung

| # | Bước | Điều kiện qua bước |
| :-: | :--- | :--- |
| 1 | Chuẩn bị: schema, dữ liệu, quyền, hạ TTL DNS | rollback đã diễn tập ít nhất một lần |
| 2 | Shadow traffic: chép request sang hệ mới, bỏ kết quả | hệ mới trả 2xx ≥ 99,9%, không 5xx |
| 3 | Dual-write: ghi cả hai, cùng idempotency key | lệch ghi bằng 0 trong 1 giờ |
| 4 | Đối soát hai chiều | lệch bằng 0 ở cả tổng và từng bút toán |
| 5 | Chuyển đọc: canary 5% → 50% → 100% | p99 không xấu hơn 20%, không 5xx |
| 6 | Chuyển ghi | lỗi ghi < 0,1%, đối soát vẫn 0 |
| 7 | Giữ đường rollback: hệ cũ read-only, TTL ≥ 7 ngày | hết hạn quan sát mà không sự cố |
| 8 | Tắt hệ cũ, thu hồi quyền, xoá DNS | — |

## Làm

Mô phỏng dual-write giữa hai instance Fineract local. Compose file ghim `container_name` và tên volume, nên không thể chỉ đổi project — cần file override đổi cả hai:

```bash
# .env.b: cổng khác, để không đụng instance A
sed -e 's/^FINERACT_HTTPS_PORT=.*/FINERACT_HTTPS_PORT=8543/' \
    -e 's/^POSTGRES_HOST_PORT=.*/POSTGRES_HOST_PORT=5433/' \
    -e 's/^WEB_APP_HOST_PORT=.*/WEB_APP_HOST_PORT=4201/' .env > .env.b
# docker-compose.b.yml: đổi tên container + volume
cat > docker-compose.b.yml <<'YAML'
services:
  postgres: { container_name: banking-postgres-b }
  fineract: { container_name: banking-fineract-b }
  web-app:  { container_name: banking-web-app-b }
volumes:
  postgres_data: { name: banking_postgres_data_b }
YAML
docker compose -p fineract-b --env-file .env.b \
  -f core/fineract/docker-compose.yml -f docker-compose.b.yml up -d
```

Ghi cùng một giao dịch vào cả hai, cùng `Idempotency-Key` (`1` là id tài khoản tiết kiệm bạn tạo ở Bài 03):

```bash
dual() { for p in 8443 8543; do curl -k -sS -u mifos:password \
  -H "Fineract-Platform-TenantId: default" -H "Idempotency-Key: $1" \
  -X POST "https://localhost:$p/fineract-provider/api/v1/savingsaccounts/1/transactions?command=deposit" \
  -d '{"transactionAmount":100,"locale":"en","dateFormat":"dd MMMM yyyy","transactionDate":"01 December 2026"}'; done; }
dual cutover-001
```

Chứng minh rollback: chạy `dual` vài lần với key khác nhau, so `GET /savingsaccounts/1` của A và B — số dư phải bằng nhau, vì mỗi bút toán đã ghi vào cả hai. Rồi trỏ cờ đọc/ghi về A (cờ này do bạn tự đặt trong gateway của bài tập) và kiểm lại: A vẫn đủ dữ liệu. Đó chính là nội dung của "rollback được" — hệ cũ chưa từng mất gì.

## Phải thấy

Kỳ vọng khi exercise chạy đúng:

- Gọi `dual` lần hai với key cũ không sinh bút toán mới — idempotency chặn ở từng instance.
- Sau N giao dịch, số dư A bằng số dư B.
- Đối soát in `lệch tổng: 0` giữa hai bên.
- Bạn dừng được ở bước 6, quay về bước 5, và không mất dòng nào.

## Hiện trạng repo

🧭 `deploy/helm` và `apps/gateway` chỉ có `.gitkeep`. Chưa có cơ chế chuyển đọc/ghi, chưa có script cutover — bạn tự dựng.
Có sẵn: `core/fineract/docker-compose.yml`, `.env.example`, `infra/scripts/lib.sh`.

## Tự kiểm

1. Vì sao chuyển đọc trước chuyển ghi?
2. Dual-write ba ngày, đối soát luôn 0 — còn rủi ro gì trước khi tắt hệ cũ?
3. Điều kiện dừng ở bước 4 khác bước 3 ở đâu?
