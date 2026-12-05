# Bài 17 — Disaster recovery và runbook

> **Bạn sẽ hiểu:** RPO và RTO đo cái gì, năm kịch bản hỏng cần có phản xạ sẵn, và cách diễn tập thật thay vì tin kế hoạch trên giấy.
> **Cần trước:** [Bài 16](/05-observability-dr/lesson-16-tracing) · **Thời gian:** 90 phút · **Trạng thái:** 🧭 tự dựng

## Vì sao

Hai con số định nghĩa mọi quyết định DR. **RPO** là mất tối đa bao nhiêu dữ liệu, tính bằng thời gian. **RTO** là mất tối đa bao lâu để chạy lại. Chúng kéo ngược nhau: RPO gần 0 cần đồng bộ từng bút toán, RTO ngắn cần chạy song song hai nơi. Ngân sách không vô hạn, nên bạn phải chọn và ghi ra giấy.

Với core banking, RPO gần 0 là mặc định cho bút toán. Mất một bút toán là sổ cái hết cân, và mọi báo cáo sau đó sai — không phải sai một dòng mà sai toàn bộ chuỗi. RTO thì thương lượng được: 30 phút hay 4 giờ là quyết định kinh doanh, không phải kỹ thuật.

Runbook không phải tài liệu kiến trúc. Nó là ba cột: dấu hiệu nhận ra, lệnh chạy, cách xác nhận đã hồi phục. Viết lúc 2 giờ sáng trong lúc hoảng thì vô dụng; viết trước, tập trước, và đo thời gian thật. Kế hoạch chưa diễn tập là kế hoạch chưa tồn tại.

## Hình dung

| Kịch bản | Dấu hiệu | Lệnh đầu tiên | Xác nhận |
| :--- | :--- | :--- | :--- |
| Postgres chết | API 500 hàng loạt, `pg_isready` fail | `docker compose ps postgres` | `core-test` PASS, Nợ = Có |
| Kafka mất | outbox tồn tăng, consumer lag đứng | bật broker, replay từ offset cuối | lag về 0, không mất event |
| Pod crash loop | `RESTARTS` tăng, `CrashLoopBackOff` | `kubectl logs --previous` | `Ready 1/1` ổn định 10 phút |
| Mất 1 node | pod `Pending`, node `NotReady` | cordon rồi drain node | mọi pod `Running` lại |
| Mất cả region | monitor ngoài báo down, mọi thứ im | failover sang region B, đổi DNS | một giao dịch thử thành công |

## Làm

Diễn tập Postgres chết, đúng thứ tự:

1. Viết runbook trước, ba cột, mỗi cột một câu.
2. Chụp baseline: `make core-flow` tạo dữ liệu, `make core-journal` lưu số bút toán.
3. Backup bằng `pg_dump`, kiểm file có kích thước hợp lý.
4. Giết container, bấm giờ.
5. Restore, chạy lại `core-test` và `core-journal`, dừng giờ.

```bash
COMPOSE=core/fineract/docker-compose.yml
PG=$(docker compose -f $COMPOSE ps -q postgres)
docker exec $PG pg_dump -U "$POSTGRES_USER" fineract_default > /backup/pre.sql
docker kill $PG                                  # bắt đầu bấm giờ
docker compose -f $COMPOSE up -d postgres
docker exec -i $PG psql -U "$POSTGRES_USER" fineract_default < /backup/pre.sql
make core-test && make core-journal              # dừng bấm giờ
```

⚠️ Trong lúc diễn tập, tuyệt đối không chạy `infra/scripts/core-down.sh -v`: nó xoá volume, tức là xoá đúng thứ bạn đang muốn cứu.

## Phải thấy

Kỳ vọng của bài tập, không phải output đã chạy:

- Runbook ba cột tồn tại trước khi bạn giết container.
- Một con số RTO thật, tính cả phần loay hoay tìm tên container.
- Sau restore, `core-journal` vẫn khẳng định Nợ = Có và số bút toán khớp baseline.

## Hiện trạng repo

`platform/postgresql/` chỉ có `.gitkeep`: không backup script, không PITR, không runbook. Bài này là bài tập. Repo có `core-down.sh -v` như một thảm hoạ tự nguyện để bạn thử quy trình, không phải để chạy khi còn dữ liệu.

## Tự kiểm

1. RPO gần 0 và RTO ngắn cùng lúc thì trả giá bằng gì?
2. Vì sao runbook bắt buộc có bước xác nhận?
3. Diễn tập hỏng ngay ở bước restore thì bạn vừa phát hiện điều gì?
