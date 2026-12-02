# 03 — Giao diện tiếng Việt cho Fineract (Mifos X Web App)

UI chạy ở `http://localhost:4200`, gọi thẳng Fineract local (`https://localhost:8444`). Bản dịch là **máy dịch nguyên văn**, không glossary — đủ để nhìn quen hệ thống, không dùng để đào tạo nhân viên.

## Thành phần

| Thứ | Ở đâu |
| :--- | :--- |
| Repo UI | `D:/learn very/core-banking-roadmap/web-app` (clone `openMF/web-app`, nhánh `main`, ngoài repo lab) |
| Image local | `banking-web-app:vi` (15,5 MB, nginx + Angular build) |
| Image Docker Hub | `dohoangphong/mifosx-web-app-vi:1.14` / `:latest` (16,1 MB, bản dịch đã bake sẵn) |
| Bản dịch | `web-app/src/assets/translations/vi-VN.json` + `vi-VI.json` (script sinh cả hai), mount read-only vào container |
| Script dịch | `infra/scripts/translate_web_app.py` (cache `.translate-cache.json`, chạy lại thì bỏ qua chuỗi đã dịch) |
| Smoke check | `infra/scripts/smoke_web_app_ui.py` |

## Chạy

UI là service thứ ba trong `core/fineract/docker-compose.yml`, dựng cùng stack:

```bash
make core-up          # postgres + fineract + web-app
make core-down        # dừng, giữ volume banking_postgres_data
```

| Service | Container | Cổng |
| :--- | :--- | :--- |
| `postgres` | `banking-postgres` | 5432 |
| `fineract` | `banking-fineract` | 8444 |
| `web-app` | `banking-web-app` | 4200 |

Bật/tắt riêng UI: `docker compose -f core/fineract/docker-compose.yml --env-file .env up -d web-app`.

Chạy tay không qua compose (dùng bản mount để sửa bản dịch không cần build lại):

```bash
docker run -d --name banking-web-app -p 4200:80 \
  -v "D:/learn very/core-banking-roadmap/web-app/src/assets/translations:/usr/share/nginx/html/assets/translations:ro" \
  -e FINERACT_API_URL=https://localhost:8444 \
  -e FINERACT_API_PROVIDER=/fineract-provider/api \
  -e FINERACT_API_VERSION=/v1 \
  -e FINERACT_PLATFORM_TENANT_IDENTIFIER=default \
  -e MIFOS_SUPPORTED_LANGUAGES=vi-VI,en-US \
  -e MIFOS_DEFAULT_LANGUAGE=vi-VI \
  banking-web-app:vi
```

Mở `http://localhost:4200`, đăng nhập `mifos` / `password`. Hướng dẫn từng bước kèm ảnh chụp: [docs/README.md](README.md). Lần đầu phải mở `https://localhost:8444/fineract-provider/actuator/health` và accept cert tự ký, nếu không browser chặn mọi request API.

## Vì sao có cả `vi-VI.json`

`settings.service.ts` tạo tên file từ 2 ký tự đầu của ngôn ngữ: `vi-VN` → code `vi` → `vi-VI.json`. Thiếu file này UI im lặng fallback `en-US`, không báo lỗi. Vì vậy giữ cả hai tên.

## Sửa bản dịch

```bash
python3 infra/scripts/translate_web_app.py \
  web-app/src/assets/translations/en-US.json \
  web-app/src/assets/translations/vi-VN.json
```

Chạy lại an toàn: chuỗi đã có trong cache không bị dịch lại. Script giữ placeholder `{{...}}`, tự fallback về tiếng Anh khi máy dịch trả chuỗi rỗng, và exit `1` nếu key lệch hoặc placeholder hỏng. File đang mount nên sửa xong chỉ cần reload trang (không build lại image).

## Đã kiểm chứng

| Màn hình | Kết quả |
| :--- | :--- |
| Login, menu, breadcrumb | tiếng Việt |
| Clients | danh sách 40+ khách hàng thật |
| Savings account 13 | `Số dư hiện tại $800.00` |
| Loan 9 | trang khoản vay đầy đủ |
| Chart of accounts | 5 tài khoản GL, loại hiển thị `TÀI SẢN`, `TRÁCH NHIỆM PHÁP LÝ`, `THU NHẬP`, `CHI PHÍ` |

## Hạn chế đã biết

- **`/accounting/journal-entries` lỗi** với Fineract `1.17.0-SNAPSHOT`: console log `ERROR [object Object]`, trang quay về `/accounting`. Các màn hình khác không bị. Nhiều khả năng do web-app `main` (stable) lệch API với backend `develop`.
- Dịch sai nghĩa ở nhiều nhãn (`Cheque Number` → "Kiểm tra số", `Disabled` → "Tàn tật", `Liability` → "Trách nhiệm pháp lý").
- Dữ liệu API vẫn tiếng Anh: trạng thái `Active`, tên sản phẩm, mã GL.

## Lỗi đã biết: trang Journal Entries trắng

Image `1.14` không đăng ký locale `vi` trong `web-app.component.ts`, nên `new DatePipe('vi')` ném `NG02100` và route `#/accounting/journal-entries` render rỗng. Image `1.15` đã đăng ký `registerLocaleData(localeVI)` — chi tiết cơ chế và ảnh trước/sau ở [api/08-accounting.md](api/08-accounting.md) §6.
