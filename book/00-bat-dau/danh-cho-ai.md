# Sách này dành cho ai

> **Bạn sẽ hiểu:** sách này phù hợp với bạn không, và nên đọc theo cách nào.
> **Cần trước:** không · **Thời gian:** 5 phút

## Vì sao

Repo này có Fineract, Docker Compose, Kafka, Kubernetes, Helm, Argo CD, và một đống thư mục trống. Mở README ra thấy kiến trúc đẹp nhưng không biết bắt đầu từ đâu. Sách này là đường đi: 20 bài, mỗi bài một câu hỏi.

Sách viết cho người **tự học một mình**, chưa từng dựng hệ thống ngân hàng, và muốn hiểu project này chứ không chỉ chạy được nó.

## Hình dung

| Bạn là | Sách này |
| :--- | :--- |
| Sinh viên năm 3–4, biết Linux cơ bản | Vừa |
| Dev 1–2 năm, muốn chuyển sang fintech/platform | Rất phù hợp |
| DevOps đã quen K8s, cần hiểu nghiệp vụ ngân hàng | Đọc Phần 1, 2, 6 |
| Chưa từng dùng terminal | Chưa phù hợp — học terminal trước |

## Làm

Ba việc, mỗi việc một phút:

```bash
# 1. Bạn có Docker chưa?
docker --version

# 2. Bạn có bash + make chưa?
make --version

# 3. Máy còn bao nhiêu RAM? (cần tối thiểu 8 GB)
free -h 2>/dev/null || wmic OS get FreePhysicalMemory
```

## Phải thấy

Ba lệnh đều in ra phiên bản. Nếu `docker` báo không tìm thấy, đọc [Chuẩn bị máy](/00-bat-dau/chuan-bi-may) rồi quay lại.

## Hiện trạng repo

Không cần gì từ repo. Đây là bài đọc.

## Tự kiểm

1. Sách này **không** dạy gì? (gợi ý: một ngôn ngữ lập trình)
2. Bạn đang ở mức nào trong bảng trên?
3. Vì sao phải đọc tuần tự thay vì nhảy vào Kubernetes?
