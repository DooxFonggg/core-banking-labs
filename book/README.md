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

Luồng: `main` → Actions build → nhánh `gh-pages` → Pages phục vụ.

```
push main (book/**)
   └─ job build-and-deploy
        ├─ npm ci && npm run build      → book/.vitepress/dist
        └─ đẩy dist lên nhánh gh-pages
              └─ Pages build lại site   → https://dooxfonggg.github.io/core-banking-labs/
```

Cấu hình Pages hiện tại: **Settings → Pages → Source: Deploy from a branch → `gh-pages` / (root)**.

`main` không chứa file build; `gh-pages` là nhánh sinh tự động, đừng sửa tay — lần deploy sau sẽ ghi đè (`clean: true`).

Base path `/core-banking-labs/` đặt trong `config.mts`. Đổi tên repo thì phải đổi cả hai chỗ: `base` và `editLink.pattern`.

`book/public/.nojekyll` được copy vào dist để Pages bỏ qua Jekyll — nếu không, mọi đường dẫn bắt đầu bằng `_` sẽ bị nuốt.

⚠️ Đừng đổi workflow sang `actions/deploy-pages` (kiểu artifact): environment `github-pages` có branch policy chỉ cho `gh-pages` deploy, nên job chạy trên `main` bị chặn trước bước đầu tiên. Muốn dùng kiểu artifact thì phải đổi Pages Source sang **GitHub Actions** trước, rồi mới sửa workflow.

Chạy tay không cần commit: tab Actions → **Deploy Book** → **Run workflow**.
