# Bản đồ repo

> **Bạn sẽ hiểu:** thư mục nào có code thật, thư mục nào là bài tập, và vì sao nửa repo còn trống.
> **Cần trước:** không · **Thời gian:** 10 phút

## Vì sao

Người mới mở repo, thấy `apps/`, `deploy/`, `platform/` toàn file `.gitkeep`, tưởng repo hỏng hoặc clone thiếu. Không phải. Repo này cố ý chỉ có **Module 01 là chạy được**; phần còn lại là khung để bạn tự dựng theo bài học. Hiểu điều đó trước thì không hoang mang.

## Hình dung

| Thư mục | Nó là gì | Trạng thái |
| :--- | :--- | :--- |
| `core/fineract/` | Docker Compose: Postgres + Fineract + UI | ✅ có code |
| `infra/scripts/` | 5 script bash gọi API Fineract | ✅ có code |
| `docs/` | Tài liệu dài + 12 chương API | ✅ có nội dung |
| `apps/gateway/` | API Gateway của bạn | 🧭 trống |
| `apps/integration-service/` | Integration Layer | 🧭 trống |
| `apps/fraud-service/` | Consumer Kafka: chấm điểm gian lận | 🧭 trống |
| `apps/notification-service/` | Consumer Kafka: gửi thông báo | 🧭 trống |
| `deploy/helm/` | Helm chart | 🧭 trống |
| `deploy/argocd/` | ApplicationSet, môi trường | 🧭 trống |
| `platform/` | Manifest hạ tầng: postgres, kafka, monitoring | 🧭 trống |
| `tests/` | Unit, integration, performance, resilience | 🧭 trống |

## Làm

Tự xác nhận bằng ba lệnh:

```bash
# 1. File thật (không phải .gitkeep)
git ls-files | grep -v '.gitkeep' | head -20

# 2. Đếm .gitkeep — mỗi cái là một bài tập
git ls-files | grep -c '.gitkeep'

# 3. Lịch sử commit
git log --oneline -5
```

## Phải thấy

Lệnh 2 in ra khoảng 18. Mỗi `.gitkeep` là một thư mục chờ bạn viết code. Lệnh 1 cho thấy toàn bộ code thật nằm ở `core/` và `infra/scripts/`.

## Hiện trạng repo

Bài này chỉ đọc. Không sửa gì.

## Tự kiểm

1. Vì sao `apps/fraud-service/` trống?
2. Code thật nằm ở hai thư mục nào?
3. `.gitkeep` dùng để làm gì?
