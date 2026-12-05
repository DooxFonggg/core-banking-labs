# Bài 05 — API Gateway và Integration Layer

> **Bạn sẽ hiểu:** việc gì thuộc gateway, việc gì thuộc integration layer, và vì sao kênh không được gọi thẳng core.
> **Cần trước:** [Bài 04](/02-giao-dich-su-kien/lesson-04-chuyen-tien-idempotency) · **Thời gian:** 60 phút · **Trạng thái:** 🧭 tự dựng

## Vì sao

Bài 04 cho bạn một endpoint chuyển tiền đúng. Giờ có ba kênh: mobile, web, đối tác. Nếu mỗi kênh gọi thẳng endpoint đó, bạn phải nhân bản việc xác thực, giới hạn tần suất và cấu hình TLS ở ba nơi. Kênh thứ tư xuất hiện thì sửa bốn nơi. Tệ hơn: mỗi kênh phải biết hình dạng API của core, nên khi Fineract đổi, cả ba kênh cùng vỡ.

Tách hai tầng, mỗi tầng một loại việc.

**Gateway** là cửa ngõ kỹ thuật, không biết nghiệp vụ. Nó chấm dứt TLS, xác thực token OAuth2/JWT, giới hạn tần suất, định tuyến theo path. Nó không cần biết "chuyển tiền" là gì.

**Integration layer** là nơi dịch nghĩa. Nó nhận DTO của kênh, map sang payload của core, sinh correlation ID để lần theo một request xuyên các service, giữ idempotency key, và che khác biệt giữa các phiên bản API của core. Kênh chỉ thấy một API ổn định.

Ranh giới này quyết định chỗ sửa khi có sự cố. 401 hàng loạt là việc của gateway. Số tiền lệch là việc của integration layer. Không có ranh giới thì mọi sự cố đều thành "hệ thống lỗi" và không ai sửa được.

## Hình dung

| Việc | Gateway | Integration layer |
| :--- | :---: | :---: |
| TLS termination | ✅ | |
| Xác thực OAuth2 / JWT | ✅ | |
| Rate limit theo client | ✅ | |
| Định tuyến `/api/transfers` | ✅ | |
| Map DTO kênh → core | | ✅ |
| Sinh correlation ID | | ✅ |
| Giữ idempotency key | | ✅ |
| Che khác biệt API core | | ✅ |

## Làm

Dựng `apps/gateway/` bằng APISIX hoặc Kong — chọn một. Thư mục trống, bạn viết cấu hình từ đầu. Mục tiêu: route `/api/transfers` tới integration service ở Bài 04, chặn request không có JWT.

APISIX nạp cấu hình dạng file ở chế độ standalone:

```yaml
routes:
  - uri: /api/transfers
    methods: [POST]
    upstream:
      type: roundrobin
      nodes:
        "integration-service:8080": 1
    plugins:
      jwt-auth: {}
      limit-req:
        rate: 20
        burst: 10
        key: remote_addr
        rejected_code: 429
```

Kiểm ba trường hợp:

```bash
curl -i -X POST localhost:9080/api/transfers -d '{}'
curl -i -X POST localhost:9080/api/transfers \
  -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"from":"A","to":"B","amount":100000}'
for i in $(seq 1 50); do
  curl -s -o /dev/null -w '%{http_code}\n' \
    -H "Authorization: Bearer $TOKEN" localhost:9080/api/transfers
done | sort | uniq -c
```

## Phải thấy

Kỳ vọng: request không token nhận 401 **tại gateway**, không chạm integration service — log service không có dòng nào cho request đó. Request có token tới service, và service thấy correlation ID trong header. Chuỗi 50 request in ra phần lớn `200` kèm vài dòng `429`.

Nếu 401 vẫn xuất hiện trong log service, JWT plugin chưa bật hoặc route trỏ sai upstream. Nếu không có 429, `limit-req` đặt sai chỗ — nó là plugin của route, không phải rule toàn cục.

## Hiện trạng repo

`apps/gateway/` và `apps/integration-service/` chỉ có `.gitkeep`. Repo chưa có code mẫu; đây là bài tập. Gateway là container bạn tự thêm vào compose của mình — đừng sửa `core/fineract/docker-compose.yml`, file đó thuộc Phần 1.

## Tự kiểm

1. Vì sao rate limit đặt ở gateway mà không ở integration layer?
2. Correlation ID giải quyết việc gì mà log rời rạc không giải quyết?
3. Core đổi endpoint, kênh mobile có phải sửa không? Vì sao?
