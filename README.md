<div align="center">

# 🏦 Core Banking DevOps Lab

**Kiến trúc Core Banking chuẩn ngân hàng & Thực hành DevOps / Platform Engineering**

[![Core Banking](https://img.shields.io/badge/Core-Apache%20Fineract-0052CC?style=for-the-badge&logo=apache&logoColor=white)](https://fineract.apache.org/)
[![Database](https://img.shields.io/badge/Database-PostgreSQL-336791?style=for-the-badge&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Streaming](https://img.shields.io/badge/Streaming-Apache%20Kafka-231F20?style=for-the-badge&logo=apachekafka&logoColor=white)](https://kafka.apache.org/)
[![GitOps](https://img.shields.io/badge/GitOps-ArgoCD%20%2B%20Helm-EF7B4D?style=for-the-badge&logo=argo&logoColor=white)](https://argoproj.github.io/cd/)
[![IaC](https://img.shields.io/badge/IaC-Terraform%20%2B%20Ansible-7B42BC?style=for-the-badge&logo=terraform&logoColor=white)](https://www.terraform.io/)

[📖 Đọc sách bài học](https://dooxfonggg.github.io/core-banking-labs/) • [Kiến trúc](#-kiến-trúc-mục-tiêu) • [Cấu trúc Repo](#-cấu-trúc-thư-mục) • [Tiến độ Lab](#-tiến-độ-thực-hành) • [Tài liệu](#-tài-liệu)

</div>

---

> **Mới bắt đầu?** Đọc [sách bài học tiếng Việt](https://dooxfonggg.github.io/core-banking-labs/) — 20 bài ngắn, đi từ nghiệp vụ ngân hàng đến hạ tầng chạy thật. Nguồn sách ở [`book/`](./book/).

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
│   └── fineract/
│       ├── docker-compose.yml   # Postgres 15 + Fineract (port parameterized)
│       └── init/01-init.sh      # Tạo role + fineract_tenants + fineract_default
├── deploy/
│   ├── argocd/                  # GitOps manifests cho ArgoCD
│   └── helm/                    # Helm charts triển khai services
├── docs/
│   ├── adr/                     # Architecture Decision Records
│   ├── 01-business-domain.md    # Kiến trúc phân tầng & miền nghiệp vụ Core Banking
│   └── 02-fineract-local-setup.md  # Khởi chạy Fineract + PostgreSQL local
├── infra/
│   ├── ansible/                 # Tự động hóa cấu hình hệ thống
│   ├── scripts/                 # lib.sh, jsonutil.py, core-up/test/flow/journal (xem README.md riêng)
│   └── terraform/               # Infrastructure as Code (IaC)
├── platform/
│   ├── ingress/                 # Ingress Controller & TLS
│   ├── kafka/                   # Event Streaming Broker
│   ├── logging/                 # Centralized Logging
│   ├── monitoring/              # Metrics & Alerting
│   └── postgresql/              # Core Database
├── tests/
│   ├── functional/              # Kiểm thử chức năng
│   ├── integration/             # Kiểm thử tích hợp
│   ├── performance/             # Kiểm thử hiệu năng
│   └── resilience/              # Kiểm thử chịu lỗi (Chaos / Failover)
├── .env.example                 # Template cấu hình lab (copy → .env)
├── .gitattributes               # Ép LF cho *.sh / *.yml / Makefile (CRLF làm hỏng bash)
└── Makefile                     # make core-up / core-down / core-test / core-flow
```

---

## 📈 Tiến độ thực hành

| Bài học | Chủ đề | Trạng thái | Tài liệu |
| :---: | :--- | :---: | :--- |
| **Lesson 01** | Kiến trúc Core Banking vs CRUD Backend | ✅ Hoàn thành | [01-business-domain.md](docs/01-business-domain.md) |
| **Lesson 02** | Account, Double-entry Ledger, GL & EOD/COB | ✅ Hoàn thành | [01-business-domain.md](docs/01-business-domain.md) |
| **Lesson 03** | Khởi chạy Fineract + PostgreSQL Local | ✅ Hoàn thành | [02-fineract-local-setup.md](docs/02-fineract-local-setup.md) |

---

## 🚀 Quick start

```bash
cp .env.example .env     # đổi FINERACT_HTTPS_PORT nếu 8443 đã bị chiếm
make core-up             # dựng Postgres + Fineract + UI, chờ health
make core-test           # health gate: GET /offices → 200
make core-flow           # GL → Client → Savings → Loan → kiểm tra bút toán cân đối
make core-journal        # in bảng Debit/Credit
make core-down           # dừng, giữ data volume
```

UI tiếng Việt chạy cùng stack tại **http://localhost:4200** (`mifos` / `password`). Lần đầu mở, accept cert tự ký ở `https://localhost:8444/fineract-provider/actuator/health`, nếu không browser chặn request API. Chi tiết: [docs/03-web-app-vi.md](docs/03-web-app-vi.md).

Không có `make` thì gọi trực tiếp `bash infra/scripts/core-up.sh` (v.v.) — Makefile chỉ là wrapper. Gọi `docker compose` tay thì phải kèm `--env-file .env`, nếu không port rơi về mặc định `8443` và dễ đụng stack khác.

**Yêu cầu:** Docker + Compose v2, `python3`, `curl`.

> ⏱️ **Lần chạy đầu mất 10–25 phút**: Liquibase apply ~2200 changelog vào `fineract_default`. Trên Windows (fsync qua WSL2) đây là điểm chậm nhất. Theo dõi tiến độ:
> ```bash
> docker exec banking-postgres psql -U postgres -d fineract_default -tAc "select count(*) from databasechangelog"
> ```
> Volume đã có dữ liệu thì các lần sau khởi động ~60s.

---

## 📚 Tài liệu

- [01 — Kiến trúc Core Banking & Miền nghiệp vụ](docs/01-business-domain.md): Phân biệt Core Banking với CRUD Backend, sơ đồ phân tầng `Channel → Gateway → Integration → Core → Downstream`, chuỗi nghiệp vụ `Client → Product → Account → Transaction → Ledger → GL`, phân biệt Ledger vs Balance, kế toán kép Debit/Credit (nộp tiền, giải ngân, thu lãi theo accrual) kèm kiểm tra cân đối, quy trình EOD/COB, Settlement vs Reconciliation, bảng 10 khái niệm cốt lõi và phần tự kiểm tra.
- [02 — Khởi chạy Apache Fineract + PostgreSQL Local](docs/02-fineract-local-setup.md): Lab 2 container (Postgres 15 + Fineract), Chart of Accounts tạo qua API, luồng nghiệp vụ đầy đủ `GL → Client → Savings → Loan → Journal` với assert số dư và `sum(debit) == sum(credit)`, bảng bút toán Fineract tự sinh, và 10 bẫy thật đã gặp (accountingRule, GL type, `actualDisbursementDate`, tenant header…).
- [03 — Giao diện tiếng Việt (Mifos X Web App)](docs/03-web-app-vi.md): UI Angular nối thẳng Fineract local, bản dịch máy 3.553 chuỗi, cách chạy container và giới hạn đã biết.
