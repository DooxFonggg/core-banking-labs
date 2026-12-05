# Phụ lục B — Tra cứu API Fineract

12 chương phủ 971 operation của Fineract 1.17. Mỗi chương là một file trong `docs/api/`. Đọc chương 00 một lần, các chương còn lại tra khi cần.

| Chương | Phủ gì | Khi nào cần đọc |
| :--- | :--- | :--- |
| [00 — Quy ước chung](https://github.com/DooxFonggg/core-banking-labs/blob/main/docs/api/00-conventions.md) | Base URL, xác thực, hai tham số ngày, phân trang, envelope lỗi, máy trạng thái | Trước mọi chương khác; quay lại khi gặp lỗi 400 khó hiểu |
| [01 — Xác thực & danh tính](https://github.com/DooxFonggg/core-banking-labs/blob/main/docs/api/01-auth-identity.md) | Đăng nhập, user, role, permission, tenant (29 operation) | Khi API trả 401/403, hoặc cần tạo user cho CI |
| [02 — Tổ chức & master data](https://github.com/DooxFonggg/core-banking-labs/blob/main/docs/api/02-organization.md) | Offices, currencies, codes, payment types, staff, holidays (92) | Trước khi tạo client — thiếu master data thì mọi bước sau fail |
| [03 — Khách hàng](https://github.com/DooxFonggg/core-banking-labs/blob/main/docs/api/03-clients.md) | Vòng đời client, KYC, định danh, phân trang (78) | Khi tạo/sửa hồ sơ, hoặc cần tra `clientId` |
| [04 — Nhóm, trung tâm, thu tiền](https://github.com/DooxFonggg/core-banking-labs/blob/main/docs/api/04-groups-centers.md) | Group lending, center, collection sheet (40) | Khi làm nghiệp vụ cho vay theo nhóm |
| [05 — Sản phẩm](https://github.com/DooxFonggg/core-banking-labs/blob/main/docs/api/05-products.md) | Loan/savings product, `accountingRule`, mapping GL (72) | Khi thêm sản phẩm hoặc đổi lãi suất, phí |
| [06 — Tiết kiệm & tiền gửi](https://github.com/DooxFonggg/core-banking-labs/blob/main/docs/api/06-savings-deposits.md) | Mở tài khoản, nạp/rút, số dư suy ra từ sổ cái (104) | Khi làm luồng tiền gửi; đây là nơi tiền thật di chuyển |
| [07 — Tín dụng](https://github.com/DooxFonggg/core-banking-labs/blob/main/docs/api/07-loans.md) | Vòng đời khoản vay, approve/disburse, lịch trả nợ, trả trước (161) | Khi làm tín dụng — chương dài nhất, chia vòng đời và nâng cao |
| [08 — Kế toán](https://github.com/DooxFonggg/core-banking-labs/blob/main/docs/api/08-accounting.md) | `glaccounts`, `journalentries`, vì sao số dư đúng (49) | Khi cần chứng minh bút toán cân, hoặc debug lệch |
| [09 — Vận hành & tích hợp](https://github.com/DooxFonggg/core-banking-labs/blob/main/docs/api/09-operations.md) | Teller, báo cáo, batch, hook, COB, maker-checker (163) | Khi vận hành: chạy EOD, cấu hình hook, cấp quỹ |
| [10 — Module mở rộng](https://github.com/DooxFonggg/core-banking-labs/blob/main/docs/api/10-advanced.md) | Working Capital, Credit Bureau, Inter Operation, OIDC (183) | Khi tích hợp hệ ngoài; phần lớn không có màn hình |
| [11 — Capstone](https://github.com/DooxFonggg/core-banking-labs/blob/main/docs/api/11-capstone.md) | Một ngày của chi nhánh, chạy xuyên 10 chương trước | Đọc sau cùng, để thấy các mảnh khớp nhau |
| [Phụ lục A — Index endpoint](https://github.com/DooxFonggg/core-banking-labs/blob/main/docs/api/appendix-a-endpoint-index.md) | 971 operation trên 605 path, sinh tự động | Khi biết tên endpoint nhưng không biết nó ở chương nào |
| [Phụ lục B — Bản đồ UI ↔ API](https://github.com/DooxFonggg/core-banking-labs/blob/main/docs/api/appendix-b-ui-api-map.md) | 380 route ↔ endpoint, suy theo từng lời gọi | Khi sửa web-app, hoặc cần biết màn hình gọi API nào |
| [Phụ lục C — Bảng GL mapping](https://github.com/DooxFonggg/core-banking-labs/blob/main/docs/api/appendix-c-gl-mapping.md) | Giao dịch nào sinh bút toán Dr/Cr nào | Khi đối soát, hoặc thêm product cần mapping mới |

Mục lục gốc: [docs/api/README.md](https://github.com/DooxFonggg/core-banking-labs/blob/main/docs/api/README.md).
