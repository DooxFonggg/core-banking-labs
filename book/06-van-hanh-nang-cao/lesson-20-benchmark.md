# Bài 20 — Benchmark TPS và demo

> **Bạn sẽ hiểu:** đọc p95/p99 thay vì nhìn CPU, lần theo nghẽn Gateway → App → DB row lock → Kafka, và bẫy hot account.
> **Cần trước:** [Bài 19](/06-van-hanh-nang-cao/lesson-19-cutover) · **Thời gian:** 60 phút · **Trạng thái:** 🧭 tự dựng

## Vì sao

"Chịu được 1.000 TPS" vô nghĩa nếu không nói kèm p99, error rate, và tài khoản nào bị đánh.

Trung bình đánh lừa bạn. 1.000 request, 990 cái xong trong 20ms, 10 cái treo 5 giây — trung bình vẫn đẹp, nhưng 1% khách đó đang chờ timeout. p99 bắt được chúng: đọc **p95/p99 và error rate trước, CPU sau**.

Nghẽn không nằm ở chỗ bạn đoán: Gateway (rate limit, TLS) → App (thread pool, connection pool) → DB (row lock, index) → Kafka (producer buffer, acks). Mắt nào bão hoà trước mới là nghẽn.

## Hình dung

| Mức tải | Đọc gì | Chỉ số xấu thì nghi ở đâu |
| :-: | :--- | :--- |
| 100 TPS | p95, p99, error rate | chưa nghẽn — đây là mốc nền |
| 500 TPS | p99, độ trễ ghi DB, CPU app | connection pool, thread pool |
| 1.000 TPS | p99, lock wait, lag Kafka | row lock hoặc producer buffer |

Bẫy hot account: 1.000 request dồn vào **một** tài khoản. Fineract khoá dòng tài khoản khi ghi bút toán, request xếp hàng sau khoá; p99 nổ trong khi CPU chỉ ~30%. Đó là giới hạn đồng thời trên một dòng, không phải tính toán — sửa bằng cách rải tài khoản, không thêm replica.

## Làm

Đặt `tests/performance/transfer.js`:

```js
import http from 'k6/http'
export const options = {
  scenarios: { t: { executor: 'constant-arrival-rate', rate: __ENV.TPS, timeUnit: '1s',
                    duration: '2m', preAllocatedVUs: 200, maxVUs: 800 } },
  thresholds: { http_req_failed: ['rate<0.01'], http_req_duration: ['p(99)<500'] },
}
export default function () {
  http.post(`${__ENV.BASE}/savingsaccounts/${__ENV.ACC}/transactions?command=deposit`,
    '{"transactionAmount":1}', { headers: { 'Content-Type': 'application/json',
      'Idempotency-Key': `${__VU}-${__ITER}` } })
}
```

Chạy ba mức, chỉ đổi `TPS` và `ACC`:

```bash
TPS=100 k6 run -e BASE=https://localhost:8443/fineract-provider/api/v1 -e ACC=1 tests/performance/transfer.js
```

Chạy lại với `TPS=500`, rồi `TPS=1000`; lặp cả ba mức với `ACC` là dải 1..50. Chênh lệch p99 giữa hai lần ở cùng TPS chính là giá của row lock — bằng chứng mạnh nhất bạn có.

### Kể project trong 3 phút

Cuối bài là demo, không phải code. Bốn phần, mỗi phần một câu chốt.

1. **Vấn đề** (20 giây): core banking không được `UPDATE` số dư; cần platform chứng minh tiền đúng.
2. **Kiến trúc** (60 giây): Fineract + Postgres, gateway/integration, Kafka outbox, Kubernetes, Helm/Argo CD. Vẽ một sơ đồ, đừng đọc danh sách.
3. **Bằng chứng** (70 giây): sổ cái cân, đối soát lệch 0, cutover rollback được, p99 ở 500 TPS. Con số nào cũng nói kèm điều kiện đo.
4. **Điều học được** (30 giây): một cái sai bạn đã sửa — hot account, hay EOD chạy hai lần — và vì sao lúc đó bạn không thấy.

## Phải thấy

Kỳ vọng:

- Tóm tắt k6 có `p(95)`, `p(99)`, `http_req_failed`; vi phạm threshold thì k6 thoát mã 1.
- Ở 100 TPS, error rate gần 0. Tăng dần tới khi error rate vượt 1% hoặc p99 vượt 500ms — đó là trần thật của lab.
- Lần hot account: p99 tăng vọt, CPU app gần như không đổi.

Đừng chép số đo của người khác. Máy bạn, số bạn.

## Hiện trạng repo

🧭 `tests/performance/` chỉ có `.gitkeep`. Chưa có k6, chưa có dashboard — cài k6 trên máy bạn.
Có sẵn: stack ở `core/fineract/docker-compose.yml`, bật bằng `make core-up`.

## Tự kiểm

1. Vì sao không báo cáo latency trung bình?
2. CPU 30% mà p99 nổ: ba nguyên nhân khả dĩ và cách phân biệt?
3. Trong 3 phút, bạn chứng minh "hệ thống đúng" bằng gì?
