# 01 — Kiến trúc Core Banking & Miền nghiệp vụ (Business Domain)

## 1. Core Banking vs CRUD Backend

Một ứng dụng CRUD thông thường cập nhật trực tiếp trạng thái (ví dụ `UPDATE users SET balance = balance - 100`). Trong ngân hàng, mô hình này không đáp ứng được vì 5 lý do cốt lõi:

1. **Sổ cái bất biến (No In-place Update / Immutable Ledger):** Mọi biến động số dư phải tạo ra bút toán mới, không ghi đè dữ liệu cũ để đảm bảo Audit Trail.
2. **Kế toán kép (Double-entry Accounting):** Mỗi giao dịch luôn có bút toán **Nợ (Debit)** và **Có (Credit)** cân bằng (tổng bằng 0).
3. **Cách ly hệ thống lõi (Network & Security Isolation):** Kênh số (Mobile/Web/ATM) có tải đọc lớn và tiếp xúc trực tiếp với Internet, không được phép gọi thẳng vào Core Banking.
4. **Chu trình ngày nghiệp vụ (Business Date & EOD/COB):** Hệ thống vận hành theo ngày làm việc ngân hàng và có quy trình đóng sổ cuối ngày (tính lãi, thu phí, đối soát, chuyển ngày).
5. **Tính nhất quán & Chịu lỗi (Idempotency & Reliability):** Giao dịch không được trùng lặp khi retry (`Idempotency`) và không được mất dữ liệu khi sự cố.

---

## 2. Sơ đồ phân tầng kiến trúc (`Channel → Gateway → Integration → Core → Downstream`)

```mermaid
flowchart LR
    C["Digital Channels<br/>(Mobile / Web / ATM)"] --> G["API Gateway / BFF<br/>(TLS, Auth, Rate Limit, Routing)"]
    G --> I["Integration Layer<br/>(Mapping, Correlation ID, Idempotency, Orchestration)"]
    I -->|"Sync REST / Command"| CB["Core Banking<br/>(Apache Fineract)"]
    CB --> DB[("PostgreSQL<br/>(Single Source of Truth)")]
    I -->|"Async Events (Kafka)"| D1["Fraud Service"]
    I -->|"Async Events (Kafka)"| D2["Notification Service"]
    I -->|"Async Events (Kafka)"| D3["Data Warehouse (DWH)"]
```

### Vai trò từng tầng
* **Digital Channels (Mobile / Web / ATM):** Giao diện tương tác với khách hàng, không chứa logic kế toán.
* **API Gateway / BFF:** Cửa ngõ bảo mật (TLS, OAuth2/JWT, Rate Limiting, Routing).
* **Integration Layer:** Lớp đệm giữa kênh số và Core; chuẩn hóa dữ liệu, gắn `Correlation ID`, xử lý `Idempotency`, điều phối luồng và che giấu cấu trúc nội bộ của Core.
* **Core Banking (Apache Fineract + PostgreSQL):** Nguồn chân lý duy nhất (Single Source of Truth) về khách hàng, sản phẩm tài chính, tài khoản, giao dịch và sổ cái kế toán.
* **Async Downstream (Fraud, Notification, DWH):** Nhận sự kiện bất đồng bộ qua Kafka để xử lý cảnh báo gian lận, gửi thông báo và phân tích dữ liệu mà không làm chậm luồng giao dịch chính.

---

## 3. Sơ đồ nghiệp vụ (`Customer → Account → Transaction → Ledger → GL`)

```mermaid
flowchart LR
    CU["Customer<br/>(Khách hàng / CIF)"] -->|"Sở hữu (1-N)"| AC["Account<br/>(Tài khoản thanh toán / tiết kiệm / vay)"]
    AC -->|"Phát sinh (1-N)"| TX["Transaction<br/>(Giao dịch: Nạp / Rút / Chuyển khoản)"]
    TX -->|"Sinh ra bút toán kép (1-N)"| LE["Ledger Entries<br/>(Bút toán Nợ / Có bất biến)"]
    LE -->|"Tổng hợp hạch toán"| GL["General Ledger (GL)<br/>(Sổ cái tổng hợp tài chính)"]
```

### Ý nghĩa từng thành phần nghiệp vụ
* **Customer:** Hồ sơ khách hàng (định danh KYC/CIF) — chủ thể sở hữu tài khoản.
* **Account:** Tài khoản gắn với một sản phẩm tài chính cụ thể (tiền gửi, tiết kiệm, tín dụng), lưu trạng thái và tham chiếu số dư.
* **Transaction:** Sự kiện tài chính phát sinh trên tài khoản (Deposit, Withdrawal, Transfer).
* **Ledger (Journal / Ledger Entries):** Các dòng bút toán **Debit / Credit** bất biến được sinh ra từ mỗi `Transaction`, đảm bảo tính cân đối và khả năng kiểm toán.
* **General Ledger (GL):** Sổ cái tổng hợp phản ánh bức tranh tài chính toàn ngân hàng theo hệ thống tài khoản kế toán (Chart of Accounts) phục vụ báo cáo tài chính và đóng sổ EOD/COB.
