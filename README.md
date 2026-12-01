<div align="center">

# 🏦 Core Banking DevOps Lab

**Kiến trúc Core Banking chuẩn ngân hàng & Thực hành DevOps / Platform Engineering**

[![Core Banking](https://img.shields.io/badge/Core-Apache%20Fineract-0052CC?style=for-the-badge&logo=apache&logoColor=white)](https://fineract.apache.org/)
[![Database](https://img.shields.io/badge/Database-PostgreSQL-336791?style=for-the-badge&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Streaming](https://img.shields.io/badge/Streaming-Apache%20Kafka-231F20?style=for-the-badge&logo=apachekafka&logoColor=white)](https://kafka.apache.org/)
[![GitOps](https://img.shields.io/badge/GitOps-ArgoCD%20%2B%20Helm-EF7B4D?style=for-the-badge&logo=argo&logoColor=white)](https://argoproj.github.io/cd/)
[![IaC](https://img.shields.io/badge/IaC-Terraform%20%2B%20Ansible-7B42BC?style=for-the-badge&logo=terraform&logoColor=white)](https://www.terraform.io/)

[Kiến trúc](#-kiến-trúc-mục-tiêu) • [Cấu trúc Repo](#-cấu-trúc-thư-mục) • [Tiến độ Lab](#-tiến-độ-thực-hành) • [Tài liệu](#-tài-liệu)

</div>

---

> **Mục tiêu:** Xây dựng mô hình phòng lab mô phỏng kiến trúc phân tầng thực tế của ngân hàng số — tách biệt hoàn toàn **Digital Channels** khỏi **Core Banking**, đảm bảo **Immutable Ledger**, **Double-entry Accounting**, **Idempotency** và tự động hóa hạ tầng theo chuẩn **GitOps**.

---

## 🏛️ Kiến trúc mục tiêu

```mermaid
flowchart TB
    subgraph Channels["🌐 Digital Channels"]
        C1["📱 Mobile App"]
        C2["💻 Web Banking"]
        C3["🏧 ATM / POS"]
    end

    subgraph Edge["🛡️ Edge & Integration"]
        GW["API Gateway / BFF<br/>TLS • OAuth2/JWT • Rate Limit"]
        INT["Integration Layer<br/>Mapping • Correlation ID • Idempotency"]
    end

    subgraph Core["🏦 Core Banking (Single Source of Truth)"]
        FIN["Apache Fineract<br/>Customer • Account • Ledger • GL"]
        PG[("PostgreSQL<br/>Immutable Ledger")]
    end

    subgraph Async["⚡ Async Downstream (Kafka)"]
        K[["Apache Kafka"]]
        F["🕵️ Fraud Service"]
        N["🔔 Notification Service"]
        D["📊 Data Warehouse"]
    end

    C1 & C2 & C3 --> GW --> INT
    INT -->|"Sync REST / Command"| FIN --> PG
    INT -->|"Domain Events"| K
    K --> F & N & D
```

### 🧩 Nguyên tắc thiết kế cốt lõi

| Nguyên tắc | Ý nghĩa trong ngân hàng |
| :--- | :--- |
| **No In-place Update** | Không ghi đè trực tiếp cột `balance`; mọi biến động tạo bút toán bất biến (Audit Trail). |
| **Double-entry Accounting** | Mọi giao dịch đều có **Debit (Nợ)** và **Credit (Có)** cân bằng tổng bằng `0`. |
| **Core Isolation** | Kênh số không gọi thẳng Core Banking; mọi lưu lượng đi qua **API Gateway** và **Integration Layer**. |
| **Business Date & EOD/COB** | Vận hành theo ngày nghiệp vụ ngân hàng, hỗ trợ đóng sổ cuối ngày (tính lãi, thu phí, đối soát). |
| **Idempotency & Reliability** | Chống trùng lặp giao dịch khi retry mạng chập chờn và đảm bảo không mất dữ liệu. |

---

## 🛠️ Tech Stack theo tầng

| Tầng | Thành phần | Vai trò |
| :--- | :--- | :--- |
| **Edge & Apps** | `gateway`, `integration-service` | Bảo mật biên, chuẩn hóa API, gắn `Correlation ID`, xử lý `Idempotency` |
| **Async Services** | `fraud-service`, `notification-service` | Xử lý sự kiện bất đồng bộ, cảnh báo gian lận & thông báo giao dịch |
| **Core Banking** | `Apache Fineract` + `PostgreSQL` | Nguồn chân lý duy nhất cho khách hàng, tài khoản, sổ cái & GL |
| **Platform** | `Ingress`, `Kafka`, `Monitoring`, `Logging` | Hạ tầng nền tảng, event streaming và khả năng quan sát (Observability) |
| **Infra & Deploy** | `Terraform`, `Ansible`, `Helm`, `ArgoCD` | Hạ tầng dưới dạng mã (IaC) và triển khai liên tục theo GitOps |

---

## 📁 Cấu trúc thư mục

```text
core-banking-devops-lab/
├── apps/
│   ├── gateway/                 # API Gateway / BFF
│   ├── integration-service/     # Lớp đệm chuẩn hóa, Idempotency & Orchestration
│   ├── fraud-service/           # Dịch vụ chống gian lận (Kafka consumer)
│   └── notification-service/    # Dịch vụ gửi thông báo (Kafka consumer)
├── core/
│   └── fineract/                # Cấu hình & triển khai Apache Fineract
├── deploy/
│   ├── argocd/                  # GitOps manifests cho ArgoCD
│   └── helm/                    # Helm charts triển khai services
├── docs/
│   ├── adr/                     # Architecture Decision Records
│   └── 01-business-domain.md    # Kiến trúc phân tầng & miền nghiệp vụ Core Banking
├── infra/
│   ├── ansible/                 # Tự động hóa cấu hình hệ thống
│   ├── scripts/                 # Scripts hỗ trợ vận hành
│   └── terraform/               # Infrastructure as Code (IaC)
├── platform/
│   ├── ingress/                 # Ingress Controller & TLS
│   ├── kafka/                   # Event Streaming Broker
│   ├── logging/                 # Centralized Logging
│   ├── monitoring/              # Metrics & Alerting
│   └── postgresql/              # Core Database
└── tests/
    ├── functional/              # Kiểm thử chức năng
    ├── integration/             # Kiểm thử tích hợp
    ├── performance/             # Kiểm thử hiệu năng
    └── resilience/              # Kiểm thử chịu lỗi (Chaos / Failover)
```

---

## 📈 Tiến độ thực hành

| Bài học | Chủ đề | Trạng thái | Tài liệu |
| :---: | :--- | :---: | :--- |
| **Lesson 01** | Kiến trúc Core Banking vs CRUD Backend | ✅ Hoàn thành | [01-business-domain.md](docs/01-business-domain.md) |
| **Lesson 02** | Account, Double-entry Ledger, GL & EOD/COB | ✅ Hoàn thành | [01-business-domain.md](docs/01-business-domain.md) |

---

## 📚 Tài liệu

- [01 — Kiến trúc Core Banking & Miền nghiệp vụ](docs/01-business-domain.md): Phân biệt Core Banking với CRUD Backend, sơ đồ phân tầng `Channel → Gateway → Integration → Core → Downstream`, chuỗi nghiệp vụ `Client → Product → Account → Transaction → Ledger → GL`, phân biệt Ledger vs Balance, bút toán Double-entry (giải ngân & thu lãi), quy trình EOD/COB, Settlement vs Reconciliation và bảng 10 khái niệm cốt lõi.
