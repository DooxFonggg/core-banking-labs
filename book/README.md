# Sách bài học — Core Banking DevOps

Sách web tiếng Việt cho repo này, dựng bằng [VitePress](https://vitepress.dev).
Đọc online: <https://dooxfonggg.github.io/core-banking-labs/>

## Chạy tại máy

```bash
cd book
npm ci
npm run dev        # http://localhost:5173/core-banking-labs/
```

Build thử trước khi push:

```bash
npm run build && npm run preview
```

## Thêm hoặc sửa một bài

1. Tạo file Markdown trong thư mục phần tương ứng, ví dụ `02-giao-dich-su-kien/lesson-08-….md`.
2. Thêm một dòng vào `sidebar` trong `.vitepress/config.mts`.
3. Theo đúng khuôn 6 mục — xem `01-nghiep-vu-loi/lesson-01-core-banking-vs-crud.md` làm mẫu.
4. Đọc `FACTS.md` trước khi viết: nó ghi cái gì có code thật, cái gì chỉ là `.gitkeep`.

Nhãn trạng thái: `✅ chạy được ngay` chỉ dành cho bài 01–03. Mọi bài khác là `🧭 tự dựng`.

## Deploy

Push lên `main` mà có thay đổi trong `book/**` là workflow `.github/workflows/deploy-book.yml` tự build và deploy.

Lần đầu, chủ repo phải bật một lần: **Settings → Pages → Source: GitHub Actions**.

Nếu chưa bật, lần chạy đầu sẽ đỏ ở bước deploy — bật xong chạy lại workflow là được.
