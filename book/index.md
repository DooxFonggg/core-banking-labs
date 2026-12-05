---
layout: home

hero:
  name: Core Banking DevOps
  text: Từ nghiệp vụ ngân hàng đến platform chạy thật
  tagline: 20 bài ngắn. Mỗi bài một câu hỏi, một sơ đồ, một việc để làm.
  actions:
    - theme: brand
      text: Bắt đầu bài 01
      link: /01-nghiep-vu-loi/lesson-01-core-banking-vs-crud
    - theme: alt
      text: Đọc trước đã
      link: /00-bat-dau/danh-cho-ai
---

## Sách này giải quyết việc gì

Bạn thấy một repo có Fineract, Docker Compose, Kafka, Kubernetes, Helm, Argo CD — nhưng không biết bắt đầu từ đâu, và không hiểu vì sao ngân hàng lại cần lắm thứ đến vậy.

Sách đi từ câu hỏi nghiệp vụ ("vì sao không `UPDATE balance`?") đến hạ tầng ("vì sao EOD phải chạy đúng một lần?"). Mỗi bài trả lời một câu, kèm một việc bạn làm được ngay.

## Lộ trình

| Phần | Bài | Bạn học được | Trạng thái |
| :--- | :--- | :--- | :--- |
| 0 | — | Sách dành cho ai, repo có gì, máy cần gì | — |
| [1](/01-nghiep-vu-loi/lesson-01-core-banking-vs-crud) | 01–03 | Nghiệp vụ lõi, sổ cái kép, chạy Fineract | ✅ chạy được |
| [2](/02-giao-dich-su-kien/lesson-04-chuyen-tien-idempotency) | 04–07 | Giao dịch, idempotency, gateway, Kafka | 🧭 tự dựng |
| [3](/03-kubernetes/lesson-08-len-k3s) | 08–10 | k3s, resource, probe, topology production | 🧭 tự dựng |
| [4](/04-gitops-bao-mat/lesson-11-gitlab-ci) | 11–14 | CI/CD, Helm, Argo CD, bảo mật | 🧭 tự dựng |
| [5](/05-observability-dr/lesson-15-metrics-logs) | 15–17 | Metrics, tracing, disaster recovery | 🧭 tự dựng |
| [6](/06-van-hanh-nang-cao/lesson-18-doi-soat) | 18–20 | Đối soát, cutover, benchmark TPS | 🧭 tự dựng |

**✅ chạy được ngay** — repo đã có code, bạn chạy là thấy kết quả.
**🧭 tự dựng** — repo chỉ có thư mục trống. Bài cho thiết kế, nơi đặt file và cách kiểm; bạn viết code.

## Đọc thế nào

1. Theo thứ tự. Bài 01–04 là nền; nhảy vào Kubernetes trước sẽ học vẹt.
2. Mỗi bài chạy xong phần **Phải thấy** rồi mới đi tiếp.
3. Bài 🧭 không có sẵn code — đừng chờ, tự viết rồi đối chiếu **Phải thấy**.

## Tài liệu sâu hơn

- [docs/](https://github.com/DooxFonggg/core-banking-labs/blob/main/docs/README.md) — bản dài về nghiệp vụ, setup, UI tiếng Việt.
- [docs/api/](https://github.com/DooxFonggg/core-banking-labs/blob/main/docs/api/README.md) — 12 chương phủ 971 operation của Fineract.
- [infra/scripts/](https://github.com/DooxFonggg/core-banking-labs/blob/main/infra/scripts/README.md) — từng script chạy cái gì.
