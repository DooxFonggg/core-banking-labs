# Bài 03 — Chạy Fineract, Postgres và UI tiếng Việt

> **Bạn sẽ hiểu:** stack local gồm những gì, và cách chứng minh nó thật sự chạy đúng nghiệp vụ.
> **Cần trước:** [Bài 02](/01-nghiep-vu-loi/lesson-02-ledger-gl-eod) · **Thời gian:** 60–90 phút (lần đầu chờ Liquibase) · **Trạng thái:** ✅ chạy được ngay

## Vì sao

Đọc về sổ cái kép thì dễ; tin vào nó thì cần thấy bút toán thật. Bài này dựng ba container: Postgres, Fineract, và web UI tiếng Việt — rồi chạy một luồng nghiệp vụ đầy đủ và kiểm tổng Nợ bằng tổng Có.

Cần Docker đang chạy. Windows: dùng WSL2 Ubuntu, đừng dùng Git Bash.

## Hình dung

```text
host :4200  web-app (Angular, tiếng Việt)
                │  gọi HTTPS từ trình duyệt
                ▼
host :8443  fineract ──► postgres :5432
                            ├─ fineract_tenants   (metadata: tenant, user)
                            └─ fineract_default   (nghiệp vụ: client, sổ cái)
```

## Làm

**1. Tạo `.env` từ template, rồi bật stack.**

```bash
cp .env.example .env
make core-up        # ~10–20 phút lần đầu: Fineract chạy Liquibase
```

**2. Kiểm API sống và bắt buộc đăng nhập.**

```bash
make core-test
```

**3. Chạy luồng nghiệp vụ: GL → khách → tiết kiệm → vay → trả nợ.**

```bash
make core-flow
```

**4. Xem sổ cái và kiểm Nợ = Có.**

```bash
make core-journal
```

**5. Mở UI:** <http://localhost:4200> — tenant `default`, user `mifos`, mật khẩu `password`.

## Phải thấy

- `core-test`: hai dòng `PASS` — không credential thì HTTP 401, có credential thì 200 kèm danh sách office.
- `core-flow`: chạy hết các bước `[01]`…`[11]` không dừng giữa chừng.
- `core-journal`: bảng bút toán và dòng khẳng định tổng Nợ bằng tổng Có.
- UI mở được, đăng nhập được, thấy khách hàng vừa tạo.

Lỗi hay gặp: cổng `8443` hoặc `5432` đã bị chiếm → `core-up.sh` báo rõ và chỉ bạn sửa biến nào trong `.env`. Đổi cổng trái dấu `:` rồi chạy lại.

## Hiện trạng repo

Có sẵn: `core/fineract/docker-compose.yml`, `infra/scripts/*.sh`, `Makefile`, `.env.example`.

⚠️ Output trong `docs/` được chụp với cổng `8444` (máy tác giả). `.env.example` dùng `8443`. Logic không đổi — chỉ thay số cổng.

## Tự kiểm

1. Vì sao Fineract cần hai database?
2. `core-test` chứng minh được điều gì mà `curl` trần không chứng minh?
3. Nếu `core-flow` dừng ở bước tạo khoản vay, bạn đọc log ở đâu?
