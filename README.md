# Core Banking DevOps Lab

Repository thực hành thiết kế, triển khai và vận hành hệ thống **Core Banking** theo kiến trúc chuẩn ngân hàng, kết hợp với quy trình **DevOps / Platform Engineering**.

## Kiến trúc tổng quan

```text
Mobile / Web / ATM  (Digital Channels)
        │
        ▼
API Gateway / BFF   (TLS, Auth, Rate Limit, Routing)
        │
        ▼
Integration Layer   (Mapping, Correlation ID, Idempotency, Orchestration)
        │
        ├──────────────────────────┐
        ▼                          ▼
  Core Banking               Async Events (Kafka)
(Apache Fineract)                  │
        │                 ┌────────┼────────┐
        ▼                 ▼        ▼        ▼
   PostgreSQL           Fraud    DWH   Notification
```

## Cấu trúc thư mục

```text
core-banking-devops-lab/
├── apps/
│   ├── gateway/               # API Gateway / BFF
│   ├── integration-service/   # Lớp đệm chuẩn hóa, Idempotency, Orchestration
│   ├── fraud-service/         # Dịch vụ phát hiện gian lận (Async consumer)
│   └── notification-service/  # Dịch vụ gửi thông báo (Async consumer)
├── core/
│   └── fineract/              # Cấu hình & triển khai Apache Fineract
├── deploy/
│   ├── argocd/                # GitOps manifests cho ArgoCD
│   └── helm/                  # Helm charts triển khai ứng dụng
├── docs/
│   ├── adr/                   # Architecture Decision Records
│   └── 01-business-domain.md  # Tài liệu phân tích kiến trúc & miền nghiệp vụ
├── infra/
│   ├── ansible/               # Cấu hình máy chủ & tự động hóa
│   ├── scripts/               # Scripts hỗ trợ vận hành
│   └── terraform/             # Infrastructure as Code (IaC)
├── platform/
│   ├── ingress/               # Ingress controller & TLS
│   ├── kafka/                 # Message broker cho Async Downstream
│   ├── logging/               # Thu thập & tập trung log
│   ├── monitoring/            # Giám sát metrics & cảnh báo
│   └── postgresql/            # Cơ sở dữ liệu lõi
└── tests/
    ├── functional/            # Kiểm thử chức năng
    ├── integration/           # Kiểm thử tích hợp
    ├── performance/           # Kiểm thử hiệu năng
    └── resilience/            # Kiểm thử khả năng chịu lỗi
```

## Tiến độ bài học

- **Lesson 01 — Kiến trúc Core Banking vs CRUD Backend:** Khởi tạo cấu trúc repository và hoàn thiện tài liệu [docs/01-business-domain.md](docs/01-business-domain.md).
