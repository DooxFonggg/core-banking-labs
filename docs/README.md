# docs — tài liệu của lab

Bắt đầu từ đây. Hai phần: **nền tảng** (3 tài liệu) và **hướng dẫn toàn bộ API Fineract** (12 chương + 3 phụ lục).

> **Người mới:** đọc [sách bài học tiếng Việt](https://dooxfonggg.github.io/core-banking-labs/) trước — 20 bài ngắn có thứ tự. Trang này là bản sâu để tra cứu sau.

## Đọc gì trước

| # | Tài liệu | Nội dung | Khi nào đọc |
| :--- | :--- | :--- | :--- |
| 01 | [01-business-domain.md](01-business-domain.md) | Core Banking vs CRUD, phân tầng, kế toán kép, EOD/COB — kèm ảnh từ hệ thống thật | Đầu tiên — hiểu *vì sao* |
| 02 | [02-fineract-local-setup.md](02-fineract-local-setup.md) | Dựng Fineract + Postgres + UI, luồng GL → Client → Savings → Loan → Journal, kiểm chứng bằng màn hình | Khi bắt đầu chạy |
| 03 | [03-web-app-vi.md](03-web-app-vi.md) | UI tiếng Việt: image, compose, script dịch, hạn chế | Khi muốn nhìn bằng giao diện |
| — | [adr/](adr) | Architecture Decision Records | Khi cần biết một quyết định đã chốt |
| — | [superpowers/plans/](superpowers/plans) | Kế hoạch triển khai đã thực thi | Khi muốn dựng lại từ đầu |

Tham chiếu nghiệp vụ + API (JSON thật, bảng bút toán): [`core/fineract/README.md`](../core/fineract/README.md).
Hướng dẫn script vận hành: [`infra/scripts/README.md`](../infra/scripts/README.md).

---

## Hướng dẫn toàn bộ API — [api/](api/README.md)

Phủ **971 operation** của Fineract, đọc được từ đầu đến cuối. Mỗi chương: sơ đồ luồng, `curl` chạy được, response thật chụp từ stack, bảng "API ↔ UI ↔ DB", ảnh màn hình ở đúng chỗ click.

| # | Chương | Operation | Bạn học được |
| :-: | :--- | ---: | :--- |
| 00 | [Quy ước chung](api/00-conventions.md) | — | auth, tenant header, ngày tháng, phân trang, envelope lỗi |
| 01 | [Xác thực & danh tính](api/01-auth-identity.md) | 29 | user, role, permission, 2FA |
| 02 | [Tổ chức & master data](api/02-organization.md) | 92 | cây chi nhánh, tiền tệ, mã, ngày làm việc, scheduler |
| 03 | [Khách hàng](api/03-clients.md) | 78 | vòng đời client, KYC, địa chỉ, tài liệu |
| 04 | [Nhóm & trung tâm](api/04-groups-centers.md) | 40 | nhóm tiết kiệm, lịch họp, bảng thu tiền |
| 05 | [Sản phẩm](api/05-products.md) | 72 | sản phẩm vay/tiết kiệm, phí, thuế, mapping GL |
| 06 | [Tiết kiệm & tiền gửi](api/06-savings-deposits.md) | 104 | mở → nạp → rút → đóng, FD/RD, share |
| 07 | [Tín dụng](api/07-loans.md) | 161 | lịch trả nợ, giải ngân, trả nợ, tái cơ cấu |
| 08 | [Kế toán](api/08-accounting.md) | 49 | sổ cái, journal, accounting rule, provisioning |
| 09 | [Vận hành](api/09-operations.md) | 163 | quỹ, báo cáo, batch, hook, COB, maker-checker |
| 10 | [Module mở rộng](api/10-advanced.md) | 183 | working capital, credit bureau, interop, OIDC |
| 11 | [Capstone](api/11-capstone.md) | — | một ngày của ngân hàng, xuyên suốt 10 chương |
| A | [Index toàn bộ endpoint](api/appendix-a-endpoint-index.md) | 971 | tra nhanh: method, path, tag, chương, tầng |
| B | [Bản đồ UI ↔ API](api/appendix-b-ui-api-map.md) | — | route Angular nào gọi API nào |
| C | [Bảng GL mapping](api/appendix-c-gl-mapping.md) | — | giao dịch nào sinh bút toán Dr/Cr nào |

### Tra nhanh

| Câu hỏi | Đọc |
| :--- | :--- |
| Mở tài khoản tiết kiệm cần những API nào, theo thứ tự nào? | [06 §5](api/06-savings-deposits.md) |
| Vì sao dư nợ còn 4.596,06 chứ không phải 4.500? | [07 §7](api/07-loans.md) |
| Bút toán Dr/Cr của từng giao dịch | [phụ lục C](api/appendix-c-gl-mapping.md) |
| Endpoint X thuộc chương nào? | [phụ lục A](api/appendix-a-endpoint-index.md) |
| Màn hình Y gọi API nào? | [phụ lục B](api/appendix-b-ui-api-map.md) |
| Thêm một tenant mới | [02 §2.4](02-fineract-local-setup.md) |
| UI trắng / lỗi cert | [02 §9](02-fineract-local-setup.md) |

### Kiểm tra tài liệu còn đúng

```bash
python3 docs/api/tools/gen_index.py --check   # 971/971 indexed, 0 duplicate, 0 unassigned
python3 docs/api/tools/check_docs.py          # không link/ảnh chết
python3 docs/api/tools/capture.py 08 --verify # các endpoint đọc vẫn trả 200
```

`gen_index.py --check` đọc spec của stack đang chạy. Nếu số operation khác `971`, image Fineract đã đổi và tài liệu cần cập nhật — đọc [00 §9](api/00-conventions.md) trước.

---

## Đăng nhập và kiểm tra giao diện (theo bước)

Giao diện chạy ở **http://localhost:4200**, tách khỏi API Fineract ở cổng 8444 (cổng đó không có UI).
Tài khoản: **`mifos`** / **`password`**. Các lệnh dưới chạy từ thư mục gốc repo (`core-banking-devops-lab`).

### Bước 0 — Cả 3 service phải healthy

```bash
docker compose -f core/fineract/docker-compose.yml --env-file .env ps
```

Kỳ vọng: `banking-postgres`, `banking-fineract`, `banking-web-app` đều `Up ... (healthy)`.

### Bước 1 — Chấp nhận cert tự ký của Fineract

Mở trước một lần: **https://localhost:8444/fineract-provider/actuator/health**

Bấm *Advanced → Proceed to localhost (unsafe)*. Phải thấy `{"status":"UP"}`.

> Browser gọi thẳng Fineract, không qua proxy. Bỏ qua bước này thì UI vẫn hiện nhưng **mọi request API bị chặn** — trang trắng, không có dữ liệu.

### Bước 2 — Mở UI và đăng nhập

**http://localhost:4200**

| Trường | Giá trị |
| :--- | :--- |
| Tên người dùng | `mifos` |
| Mật khẩu | `password` |

<img src="images/ui/01-login.webp" width="820" alt="Trang đăng nhập tiếng Việt">

### Bước 3 — Vào trang tổng quan

Đăng nhập xong phải thấy menu bên trái, lời chào **“Chào mừng, mifos!”**, và footer `Fineract 1.17.0 - SNAPSHOT` + `Mifos X bởi Mifos`.

<img src="images/ui/02-home.webp" width="820" alt="Trang tổng quan sau khi đăng nhập">

### Bước 4 — Kiểm tra dữ liệu thật: Khách hàng

Menu **Khách hàng** → phải thấy danh sách client do `core-flow.sh` tạo (`Lab Customer A/B`, trạng thái `Active`).

<img src="images/ui/03-clients.webp" width="820" alt="Danh sách khách hàng">

### Bước 5 — Kiểm tra số dư: tài khoản tiết kiệm

Mở **Lab Customer A → Tiết kiệm → Lab Savings**, kiểm tra **Số dư hiện tại `$800.00`** (kết quả của nạp 1.000 và rút 200 trong `core-flow.sh`).

<img src="images/ui/04-savings.webp" width="820" alt="Chi tiết tài khoản tiết kiệm">

### Nếu không đăng nhập được

| Hiện tượng | Nguyên nhân | Cách sửa |
| :--- | :--- | :--- |
| Trang login trắng, Console báo `ERR_CERT_AUTHORITY_INVALID` | chưa accept cert | làm Bước 1 |
| Console báo lỗi CORS | gọi sai origin/port | kiểm tra `FINERACT_API_URL` trong `docker compose config` |
| `401` khi bấm Đăng nhập | sai mật khẩu, hoặc Fineract vừa reset volume | chạy `make core-flow` rồi thử lại `mifos` / `password` |
| UI hiện tiếng Anh | thiếu `vi-VI.json` trong image | `python3 infra/scripts/smoke_web_app_ui.py` |
| `502`/`404` khi mở 4200 | container UI chưa healthy | `docker logs banking-web-app` |
| Trang **Journal Entries** trắng, Console `NG02100` | image `1.14` thiếu `registerLocaleData(localeVI)` | dùng image `1.15` — xem [api/08 §6](api/08-accounting.md) |

Kiểm tra tự động toàn bộ luồng trên:

```bash
python3 infra/scripts/smoke_web_app_ui.py
```
