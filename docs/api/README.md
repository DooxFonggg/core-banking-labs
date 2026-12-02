# docs/api — Hướng dẫn toàn bộ API Fineract

Bộ tài liệu này phủ **971 operation** mà Fineract đang phục vụ trên stack lab, viết theo thứ tự từ dễ đến khó. Mỗi mục trả lời ba câu hỏi cùng lúc:

1. **Backend:** gọi endpoint này thế nào, cần điều kiện gì, nó ghi gì vào database.
2. **Frontend:** bấm vào đâu trên web-app để sinh ra đúng request đó.
3. **Nghiệp vụ:** vì sao bước này tồn tại trong một ngân hàng.

## Đọc theo thứ tự

| # | Chương | Operation | Bạn học được |
| :-: | :--- | ---: | :--- |
| 00 | [Quy ước chung](00-conventions.md) | — | auth, tenant, ngày tháng, phân trang, envelope lỗi |
| 01 | [Xác thực & danh tính](01-auth-identity.md) | 29 | user, role, permission, 2FA |
| 02 | [Tổ chức & master data](02-organization.md) | 92 | cây chi nhánh, tiền tệ, mã, ngày làm việc, scheduler |
| 03 | [Khách hàng](03-clients.md) | 78 | vòng đời client, KYC, địa chỉ, tài liệu |
| 04 | [Nhóm & trung tâm](04-groups-centers.md) | 40 | nhóm tiết kiệm, lịch họp, bảng thu tiền |
| 05 | [Sản phẩm](05-products.md) | 72 | sản phẩm vay/tiết kiệm, phí, thuế, mapping GL |
| 06 | [Tiết kiệm & tiền gửi](06-savings-deposits.md) | 104 | mở → nạp → rút → đóng, chuyển khoản, lệnh định kỳ |
| 07 | [Tín dụng](07-loans.md) | 161 | lịch trả nợ, giải ngân, trả nợ, tái cơ cấu |
| 08 | [Kế toán](08-accounting.md) | 49 | sổ cái, journal, accounting rule, provisioning |
| 09 | [Vận hành](09-operations.md) | 163 | quỹ, báo cáo, batch, hook, COB, maker-checker |
| 10 | [Module mở rộng](10-advanced.md) | 183 | working capital, credit bureau, interop, OIDC |
| 11 | [Capstone](11-capstone.md) | — | một ngày của ngân hàng, xuyên suốt 10 chương |
| A | [Index toàn bộ endpoint](appendix-a-endpoint-index.md) | 971 | tra nhanh: method, path, tag, chương, tầng |
| B | [Bản đồ UI ↔ API](appendix-b-ui-api-map.md) | — | route Angular nào gọi API nào |
| C | [Bảng GL mapping](appendix-c-gl-mapping.md) | — | giao dịch nào sinh bút toán Dr/Cr nào |

Tài liệu nền: [01 — nghiệp vụ](../01-business-domain.md), [02 — dựng stack](../02-fineract-local-setup.md), [03 — UI tiếng Việt](../03-web-app-vi.md).

## Mức độ phủ: tầng

Không phải 971 operation đều đáng viết dài. Mỗi dòng trong [phụ lục A](appendix-a-endpoint-index.md) có cột `Tầng`:

| Tầng | Số op | Nghĩa |
| :--- | ---: | :--- |
| `T1` | 115 | mục đầy đủ 6 khối: nghiệp vụ, curl, request, response thật, DB, UI |
| `T2` | 579 | mục gọn 3 khối: mục đích, curl, response |
| `T2-template` | 74 | `GET …/template` — schema để dựng form; mô tả theo nhóm |
| `T3-mirror` | 144 | bản sao theo `externalId` của một op khác; cùng semantics |
| `T3-bulk` | 36 | `uploadtemplate` / `downloadtemplate` — Excel |
| `T3-internal` | 23 | `/v1/internal/*` — máy móc nội bộ |

49 operation cần provider ngoài (SMS, hook, interop, OIDC) không chạy được trên lab; phụ lục A đánh dấu cột `Lab` là `cần cấu hình` và mục của chúng ghi lại lỗi thật kèm điều kiện thiếu. Con số này đọc từ `gen_index.py --json`, không viết tay.

## Chạy lại tài liệu

Mọi response trong đây là output thật của stack đang chạy. Tái lập:

```bash
bash infra/scripts/core-down.sh -v      # volume rỗng
bash infra/scripts/core-up.sh           # Liquibase dựng 284 bảng, 10–25 phút
bash infra/scripts/core-flow.sh         # seed dữ liệu nghiệp vụ

bash docs/api/tools/fetch_spec.sh       # tải fineract.json từ stack
python3 docs/api/tools/gen_index.py      # dựng lại phụ lục A
python3 docs/api/tools/capture.py 08     # ghi response thật của chương 08
python3 docs/api/tools/shots.py 08       # chụp ảnh UI của chương 08
python3 docs/api/tools/check_docs.py     # link/ảnh chết
```

| Script | Việc |
| :--- | :--- |
| `tools/fetch_spec.sh` | tải `fineract.json` vào `raw/` (ảnh Swagger do `shots.py 00` chụp) |
| `tools/gen_index.py` | sinh [phụ lục A](appendix-a-endpoint-index.md); `--check` là cổng kiểm |
| `tools/capture.py` | chạy `scenarios/<chương>.json`, ghi `raw/<chương>/*.json` |
| `tools/shots.py` | lái Chrome qua CDP, ghi `images/ui/*.webp` |
| `tools/fill.py` | dán response đã chụp vào chương; `--refresh` đồng bộ lại khối response |
| `tools/check_docs.py` | fail nếu có link hoặc `<img>` trỏ tới file không tồn tại |
| `tools/tiers.json` | nguồn sự thật: tag nào thuộc chương nào, op nào là `T1` |

**Cổng kiểm:** `gen_index.py --check` phải in `971/971 indexed, 0 duplicate, 0 unassigned`. Nếu không, spec của stack đã đổi và tài liệu lệch — đọc chương mới trước khi dùng.

## Phiên bản đo

| | Giá trị |
| :--- | :--- |
| Fineract | `1.17.0-SNAPSHOT`, image `apache/fineract:develop` @ `sha256:3c7d945e…` |
| Spec | `/fineract-provider/fineract.json`, OpenAPI 3.0.3, 605 path, 154 tag |
| Web-app | `dohoangphong/mifosx-web-app-vi:1.15` @ `sha256:960702...`, Angular 16 |
| Tenant | `default` |
