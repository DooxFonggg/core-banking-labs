# Phụ lục A — Thuật ngữ

Tra nhanh khi đang đọc. Mỗi dòng đủ để hiểu câu trước mắt, không đủ để thi.

| Thuật ngữ | Nghĩa |
| :--- | :--- |
| **EOD** | End of Day — batch cuối ngày nghiệp vụ: tính lãi, thu phí, chốt sổ, tăng ngày. Chạy đúng một lần mỗi ngày. |
| **COB** | Close of Business — tên Fineract dùng cho cùng batch EOD; khác nhãn, không khác việc. |
| **GL** | General Ledger — sổ cái tổng hợp. Chart of accounts là danh mục tài khoản của nó. |
| **Ledger** | Sổ cái: danh sách bút toán bất biến. Số dư chỉ là kết quả tính lại từ đây. |
| **Double-entry** | Kế toán kép: mỗi giao dịch sinh cặp Nợ/Có, tổng hai vế luôn bằng 0. |
| **Idempotency** | Gửi lại cùng yêu cầu không tạo thêm hiệu ứng. Khoá do client sinh, server ghi nhớ. |
| **Outbox** | Bảng ghi sự kiện trong cùng transaction DB; worker đọc bảng đẩy ra Kafka. Không mất, không trùng. |
| **DLQ** | Dead Letter Queue — hàng đợi chứa message xử lý mãi không xong, để người xem thay vì retry vô hạn. |
| **RPO** | Recovery Point Objective — sự cố thì mất tối đa bao nhiêu dữ liệu, tính bằng thời gian. |
| **RTO** | Recovery Time Objective — hệ thống phải sống lại trong bao lâu. |
| **HPA** | Horizontal Pod Autoscaler — tự tăng/giảm số pod theo CPU, RAM hoặc metric tuỳ biến. |
| **PDB** | Pod Disruption Budget — chặn drain làm chết quá N pod cùng lúc. |
| **PVC** | PersistentVolumeClaim — yêu cầu dung lượng lưu trữ; pod đọc ghi qua nó. |
| **StatefulSet** | Workload cho pod cần danh tính và đĩa ổn định: Postgres, Kafka, ZooKeeper. |
| **Readiness** | Probe quyết định pod đã nhận traffic được chưa; fail thì bị gỡ khỏi Service, không bị restart. |
| **Liveness** | Probe quyết định pod còn sống; fail thì bị restart. |
| **Cutover** | Chuyển từ hệ cũ sang hệ mới, mỗi bước có đường lùi. |
| **Reconciliation** | Đối soát — so hai nguồn sự thật để tìm lệch. Chỉ đọc, không sửa. |
| **TPS** | Transactions Per Second — số giao dịch mỗi giây. Luôn nói kèm p99 và error rate. |
| **Correlation ID** | Mã theo một request xuyên gateway → app → DB → Kafka, để ghép log thành một câu chuyện. |

Thuật ngữ nghiệp vụ sâu hơn: [docs/01-business-domain.md](https://github.com/DooxFonggg/core-banking-labs/blob/main/docs/01-business-domain.md).
