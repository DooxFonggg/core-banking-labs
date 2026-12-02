# docs — tài liệu của lab

Bắt đầu từ đây. Trang này là mục lục, kèm phần kiểm tra giao diện bằng ảnh chụp.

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
| UI hiện tiếng Anh | thiếu `vi-VI.json` | chạy `python3 infra/scripts/smoke_web_app_ui.py` |
| `502`/`404` khi mở 4200 | container UI chưa healthy | `docker logs banking-web-app` |

Kiểm tra tự động toàn bộ luồng trên:

```bash
python3 infra/scripts/smoke_web_app_ui.py
```
