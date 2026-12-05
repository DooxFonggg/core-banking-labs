# Sách bài học (VitePress) — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Dựng sách web tiếng Việt trong `core-banking-devops-lab/book/`, deploy tự động lên GitHub Pages.

**Architecture:** VitePress (static site từ Markdown), sidebar tay trong `.vitepress/config.mts`, search local. Nội dung chia 7 phần + phụ lục, mỗi bài theo khuôn 6 mục cố định.

**Tech Stack:** VitePress 2.x, Node 24, GitHub Actions (`actions/deploy-pages`).

**Spec:** `docs/superpowers/specs/2026-12-05-lessons-book-design.md`

## Global Constraints

- Mỗi bài: 250–450 từ **phần văn xuôi** (không tính khối code, bảng, tiêu đề).
- Khuôn bắt buộc, đúng thứ tự: `# Bài NN — …` → 4 dòng metadata → `## Vì sao` → `## Hình dung` → `## Làm` → `## Phải thấy` → `## Hiện trạng repo` → `## Tự kiểm`.
- Tối đa **một** sơ đồ ASCII **hoặc** một bảng mỗi bài.
- Khối lệnh ≤ 12 dòng; YAML minh hoạ ≤ 20 dòng.
- Cổng mặc định trong mọi khối lệnh: **8443** (khớp `.env.example`). Nhắc một lần ở Bài 03: tài liệu cũ trong `docs/` chụp với 8444.
- Nhãn trạng thái: `✅ chạy được ngay` chỉ cho bài 01–03; `🧭 tự dựng` cho bài 04–20.
- Không hứa file không tồn tại. Đường dẫn chỉ tới: `core/fineract/docker-compose.yml`, `infra/scripts/*.sh`, `docs/api/*`, `Makefile`, `.env.example`.
- Giọng: xưng "bạn", câu ngắn, không emoji trang trí, không marketing.

## Review Focus

1. Người đọc chưa từng dựng lab — khối lệnh phải chạy được từ thư mục gốc repo, không giả định `cd` nào chưa nói.
2. Bài 🧭 ghi "Phải thấy" như **kỳ vọng của bài tập**, không được viết như đã quan sát — nếu không sẽ là bịa.
3. Link nội bộ giữa bài (`.md` tương đối) và link ra `docs/` phải không 404 sau khi build.
4. Đường dẫn file trong repo phải đúng chính tả; người mới sẽ bấm vào.
5. Sidebar phải khớp tên file thật — sai một entry là build fail hoặc nav chết.

---

### Task 1: Scaffold VitePress

**Files:**
- Create: `book/package.json`, `book/.vitepress/config.mts`, `book/index.md`

**Interfaces:**
- Produces: script `npm run build` / `npm run preview` trong `book/`; `base: '/core-banking-labs/'`.

- [ ] **Step 1:** `book/package.json` với `devDependencies.vitepress`, scripts `dev`/`build`/`preview`.
- [ ] **Step 2:** `.vitepress/config.mts` — `title: 'Core Banking DevOps'`, `lang: 'vi-VN'`, `base: '/core-banking-labs/'`, `themeConfig.sidebar` 7 nhóm, `search.provider: 'local'` với `translations` tiếng Việt, `editLink.pattern: 'https://github.com/DooxFonggg/core-banking-labs/edit/main/book/:path'`.
- [ ] **Step 3:** `index.md` — 3 dòng giới thiệu, bảng lộ trình, nút vào Bài 01.
- [ ] **Step 4:** `npm run build` → PASS.

### Task 2: Bài mẫu (gold standard) + bài 01–03

**Files:**
- Create: `book/01-nghiep-vu-loi/lesson-01-*.md` … `lesson-03-*.md`
- Create: `book/00-bat-dau/*.md` (3 chương)

- [ ] **Step 1:** Viết Bài 01 đầy đủ theo khuôn — đây là mẫu cho các agent sau.
- [ ] **Step 2:** Bài 02, 03 (03 dùng lệnh `make core-up|core-test|core-flow|core-journal`).
- [ ] **Step 3:** Phần 0: dành cho ai, bản đồ repo, chuẩn bị máy.
- [ ] **Step 4:** `npm run build` → PASS, đọc lại từng bài đối chiếu khuôn.

### Task 3–7: Nội dung các module còn lại (song song)

- [ ] Task 3: Bài 04–07 (Phần 2 — giao dịch, Kafka)
- [ ] Task 4: Bài 08–10 (Phần 3 — Kubernetes)
- [ ] Task 5: Bài 11–14 (Phần 4 — GitOps, bảo mật)
- [ ] Task 6: Bài 15–17 (Phần 5 — observability, DR)
- [ ] Task 7: Bài 18–20 (Phần 6 — vận hành) + Phụ lục A/B/C

Mỗi task: đọc Bài 01 làm mẫu + `book/FACTS.md`, viết đúng khuôn, không sửa file ngoài thư mục phần của mình.

### Task 8: Deploy

**Files:**
- Create: `.github/workflows/deploy-book.yml`

- [ ] **Step 1:** Workflow: trigger `push` trên `book/**` + `workflow_dispatch`; job build (node 24, `npm ci` với cache, `npm run build`, `upload-pages-artifact`), job deploy (`deploy-pages`).
- [ ] **Step 2:** `npm run build && npm run preview` — mở browser kiểm 3 trang, xác nhận `base` đúng.
- [ ] **Step 3:** Commit. Chủ repo bật Settings → Pages → Source: GitHub Actions rồi push (agent không có credential).

### Task 9: Đưa sách thành cửa vào repo

- [ ] **Step 1:** Thêm link site vào `README.md` gốc (mục đầu) và `docs/README.md`.
- [ ] **Step 2:** Xoá `course/` (bản nháp ngoài repo) sau khi đã port — tránh hai bản lệch.
