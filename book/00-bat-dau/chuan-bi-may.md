# Chuẩn bị máy

> **Bạn sẽ hiểu:** máy bạn cần gì để chạy hết sách, và cách cài từng thứ.
> **Cần trước:** không · **Thời gian:** 20–40 phút

## Vì sao

Bài 03 sẽ bật ba container; bài 08 sẽ bật một cluster Kubernetes. Nếu máy thiếu RAM hoặc thiếu Docker, bạn sẽ gặp lỗi khó hiểu ở giữa khóa và tưởng mình làm sai. Chuẩn bị trước thì mỗi lỗi sau này là lỗi thật.

## Hình dung

| Cần | Vì sao | Bài nào dùng |
| :--- | :--- | :--- |
| Docker Engine 24+ | Chạy container | 03 trở đi |
| RAM 8 GB (khuyến nghị 16) | Fineract + Postgres + Kafka cùng lúc | 03, 08 |
| 30 GB đĩa trống | Image Fineract ~1.5 GB + volume | 03 |
| `git`, `curl`, `make`, `bash` | Script trong repo | 03 |
| `kubectl`, `helm` | Điều khiển cluster | 08, 12 |
| `k6` | Load test | 20 |

Không cần cài trước `k3s`, `helm`, `k6` — bài tương ứng sẽ hướng dẫn.

## Làm

**Windows:** cài WSL2 + Ubuntu, rồi làm mọi thứ trong terminal Ubuntu, không dùng PowerShell cho các script này.

```bash
# Trong WSL2 Ubuntu
sudo apt update && sudo apt install -y make curl git jq
docker --version && make --version && curl --version | head -1
```

Nếu chưa có Docker trong WSL2, bật Docker Desktop và trong Settings → Resources → WSL Integration chọn bản Ubuntu của bạn.

## Phải thấy

Ba lệnh cuối in ra phiên bản, không lỗi. `docker ps` chạy được mà không cần `sudo`.

Nếu `docker ps` báo "permission denied", thêm user vào group docker rồi mở lại terminal:

```bash
sudo usermod -aG docker $USER
```

## Hiện trạng repo

Không cần gì từ repo. Bài này chỉ cài công cụ.

## Tự kiểm

1. Vì sao không nên dùng PowerShell cho các script trong `infra/scripts/`?
2. Thiếu RAM thì lỗi sẽ xuất hiện ở đâu?
3. Công cụ nào **không** cần cài trước?
