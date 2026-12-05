# Thiết kế — Sách web bài học (Core Banking DevOps Lab)

Ngày: 2026-12-05 · Trạng thái: chờ duyệt

## 1. Ý định

Biến `core-banking-devops-lab` từ một repo chỉ có README dài thành một **sách web tiếng Việt** host free trên GitHub Pages, để **người mới tự học** đọc từ đầu đến cuối là hiểu project này là gì, vì sao làm vậy, và tự dựng lại được.

Hình mẫu: <https://rust-tieng-viet.github.io> — sidebar mục lục, tìm kiếm, chuyển bài trước/sau, dark mode, nút "sửa trang này trên GitHub".

## 2. Vì sao bây giờ

- Repo public, đã có 20 bài nháp trong `course/` (ngoài repo, chưa commit) — nội dung đúng hướng nhưng chưa ai đọc được.
- `docs/` hiện tại nặng chữ (21 KB/trang) và viết cho người đã biết nghề, không phải người mới.
- README dài 9,6 KB chỉ để giới thiệu kiến trúc — không có đường đi từng bước.

## 3. Mục tiêu

1. Người mới, **chưa có lab chạy**, đọc 20 bài theo thứ tự thì hiểu được kiến trúc và tự dựng lại được.
2. Mỗi bài **ngắn**: 250–450 từ, tối đa 1 sơ đồ hoặc 1 bảng, mỗi bước 1 khối lệnh.
3. Mỗi bài nói rõ **phần này đã có code trong repo hay chưa** — không hứa điều repo chưa làm.
4. Site deploy tự động, miễn phí, không cần server.

## 4. Không-mục-tiêu

- Không viết lại `docs/api/` (971 operation Fineract) — sách chỉ trỏ tới khi cần tra.
- Không phải khóa học video, không có bài tập chấm điểm, không tài khoản người dùng.
- Không dịch tài liệu tiếng Anh; viết lại theo góc "người mới hay vấp chỗ nào".
- Không sửa code trong `apps/`, `deploy/`, `platform/` — sách chỉ đọc repo.

## 5. Chống-mục-tiêu (làm ra là thất bại dù vẫn chạy)

- Một trang dài 1.500 từ khiến người mới bỏ giữa chừng.
- Bài hướng dẫn chạy lệnh mà repo không có file đó, người đọc bấm vào link 404.
- Lặp lại nguyên văn `course/*.md` (bản nháp có phần "câu hỏi phỏng vấn", "checklist" — nặng và lệch đối tượng).

## 6. Ràng buộc thực tế (đã kiểm tra repo)

| Sự thật | Hệ quả cho sách |
| :--- | :--- |
| Chỉ Module 01 có code thật: `core/fineract/docker-compose.yml`, `infra/scripts/*.sh` | Bài 01–03 chạy được ngay; phải ghi rõ "đã chạy thật" |
| `apps/*`, `deploy/*`, `platform/*` chỉ có `.gitkeep` | Bài 04–20 là **bài tập tự dựng**: sách cho thiết kế + nơi đặt file, không giả vờ có code |
| `docs/api/` có 12 chương API thật | Sách trỏ tới, không chép lại |
| Repo là GitHub Pages *project site* | `base: '/core-banking-labs/'` |
| Máy này có Node 24, **không** có Rust/`gh` | Chọn công cụ build bằng Node; bật Pages là thao tác tay của chủ repo |

## 7. Phương án đã cân nhắc

| | mdBook (site mẫu dùng) | **VitePress (chọn)** | HTML viết tay |
| :--- | :--- | :--- | :--- |
| Viết bài | Markdown + `SUMMARY.md` | Markdown + 1 config | Markdown + sinh nav |
| Search tiếng Việt | Yếu (tokenizer ASCII) | Tốt (minisearch, Unicode) | Không có |
| Build tại máy | Không (thiếu Rust) → chỉ biết sau khi CI chạy | Có → build + xem trước được | Có |
| Phụ thuộc | 1 binary | `node_modules` | Không |

Chọn **VitePress** vì xem trước được trước khi push, search tiếng Việt tốt hơn, và sidebar/prev-next/theme có sẵn. mdBook là phương án B nếu sau này muốn bỏ `node_modules`.

## 8. Cấu trúc file

```text
core-banking-devops-lab/
├─ book/                          # nội dung sách = nguồn duy nhất
│  ├─ package.json                # vitepress (devDependency)
│  ├─ .vitepress/
│  │  ├─ config.mts               # sidebar, search local, base, nav
│  │  └─ theme/                   # tuỳ biến nhỏ (font, badge trạng thái)
│  ├─ index.md                    # trang chủ: sách dành cho ai, đọc từ đâu
│  ├─ 00-bat-dau/                 # 3 chương mở đầu
│  ├─ 01-nghiep-vu-loi/           # bài 01–03
│  ├─ 02-giao-dich-su-kien/       # bài 04–07
│  ├─ 03-kubernetes/              # bài 08–10
│  ├─ 04-gitops-bao-mat/          # bài 11–14
│  ├─ 05-observability-dr/        # bài 15–17
│  ├─ 06-van-hanh-nang-cao/       # bài 18–20
│  └─ phu-luc/                    # thuật ngữ, tra cứu API
└─ .github/workflows/deploy-book.yml
```

`course/` (ngoài repo) là bản nháp nguồn; port xong thì xoá để không có hai bản lệch nhau.

## 9. Khuôn mỗi bài (bắt buộc, để bài ngắn)

```markdown
# Bài 07 — Kafka chịu lỗi: retry, DLQ

> **Bạn sẽ hiểu:** vì sao consumer chết không được làm mất giao dịch.
> **Cần trước:** Bài 06 · **Thời gian:** 30 phút · **Trạng thái:** 🧭 tự dựng

## Vì sao
2–3 câu, nêu đúng cái đau. Không lịch sử, không định nghĩa vòng vo.

## Hình dung
1 sơ đồ ASCII hoặc 1 bảng ≤ 6 dòng. Không cả hai.

## Làm
2–4 bước. Mỗi bước: 1 câu nói làm gì + 1 khối lệnh ≤ 12 dòng.

## Phải thấy
1–3 dòng kết quả kỳ vọng, hoặc "nếu thấy X thì đúng, thấy Y thì sai ở đâu".

## Hiện trạng repo
Có sẵn: đường dẫn file thật. Còn thiếu: đúng cái gì bạn phải tự viết.

## Tự kiểm
3 câu hỏi 1 dòng, trả lời được là hiểu bài.
```

Nhãn trạng thái: **✅ chạy được ngay** (có code + đã kiểm chứng) · **🧭 tự dựng** (repo chỉ có chỗ trống).

Ngân sách: 250–450 từ/bài. Không mục "câu hỏi phỏng vấn", không "checklist" dài — gộp vào "Tự kiểm".

## 10. Mục lục và nội dung từng bài

### Phần 0 — Bắt đầu

| Bài | Nội dung ngắn |
| :--- | :--- |
| 0.1 Sách này dành cho ai | Bạn cần biết gì trước (terminal, Docker cơ bản); sách **không** dạy lập trình. Cách đọc: tuần tự, mỗi bài chạy được mới đi tiếp. |
| 0.2 Bản đồ repo | Bảng: thư mục → nó là gì → đã có code chưa. Giải thích vì sao nửa repo còn trống: đó là bài tập, không phải lỗi. |
| 0.3 Chuẩn bị máy | Docker Desktop/WSL2, `make`, `curl`, 8 GB RAM. Kiểm tra bằng 3 lệnh, thấy version là đủ. |

### Phần 1 — Module 01: Nghiệp vụ lõi

| Bài | Nội dung ngắn |
| :--- | :--- |
| **01** Core Banking khác CRUD ở đâu | So sánh `UPDATE balance` vs bút toán bất biến. 5 lý do CRUD thất bại: không ghi đè số dư, kế toán kép, không lộ core ra Internet, ngày nghiệp vụ/EOD, idempotency. Sơ đồ phân tầng Channel → Gateway → Integration → Core → Kafka → Downstream. |
| **02** Sổ cái kép, GL và EOD | Chuỗi `Client → Product → Account → Transaction → Journal`. Balance là kết quả, Ledger là sự thật. Một giao dịch nạp 100k sinh đúng 2 bút toán Dr/Cr. EOD/COB là gì và vì sao không được chạy 2 lần. |
| **03** Chạy Fineract + Postgres + UI tiếng Việt | `docker compose up` → chờ Liquibase → `core-test.sh` → `core-flow.sh` tạo khách → tài khoản → vay → trả → `core-journal.sh` kiểm Nợ = Có. Mở UI ở `:4200`. ✅ |

### Phần 2 — Module 02: Giao dịch và sự kiện

| Bài | Nội dung ngắn |
| :--- | :--- |
| **04** Chuyển tiền: atomicity và idempotency | Trừ A cộng B phải cùng một transaction. Mạng timeout ≠ giao dịch thất bại → cần `Idempotency-Key`. Bài tập: gửi cùng key 2 lần, thấy chỉ 1 bút toán. 🧭 |
| **05** API Gateway và Integration Layer | Vì sao kênh không gọi thẳng Fineract: auth, rate limit, che khác biệt API core, correlation ID. Bảng: việc nào ở gateway, việc nào ở integration. 🧭 |
| **06** Kafka và Outbox | Core ghi DB rồi mới phát event → mất event nếu crash giữa hai bước. Outbox = ghi event cùng transaction, worker đọc bảng outbox đẩy lên Kafka. Sơ đồ 4 bước. 🧭 |
| **07** Kafka chịu lỗi: retry, DLQ | Consumer phải idempotent vì Kafka giao ít nhất một lần. Retry có backoff, thử mãi thì vào DLQ. Bài tập: làm consumer crash giữa batch, xem không mất event. 🧭 |

### Phần 3 — Module 03: Kubernetes

| Bài | Nội dung ngắn |
| :--- | :--- |
| **08** Đưa stack lên k3s | Cài k3s, tạo namespace `banking`. Bảng: cái nào `Deployment`, cái nào `StatefulSet` (postgres/kafka cần danh tính + ổ bền). Manifest đầu tiên chạy được. 🧭 |
| **09** Resources, probe, HPA, PDB | Fineract chết vì probe sai: readiness quá sớm khi Liquibase còn chạy. `requests/limits` để scheduler không nhồi quá. Khi nào **không** nên bật HPA (core banking có batch, scale theo CPU là bẫy). 🧭 |
| **10** Topology production: đọc/ghi/batch | Tách write path, read replica, batch worker EOD. Vì sao EOD phải là singleton (Job/CronJob + lock), nếu 2 pod cùng chạy thì tính lãi 2 lần. 🧭 |

### Phần 4 — Module 04: GitOps và bảo mật

| Bài | Nội dung ngắn |
| :--- | :--- |
| **11** GitLab CI | Pipeline 5 stage: test → SAST → build image → scan → push registry. Vì sao ngân hàng không cho `latest`. File `.gitlab-ci.yml` mẫu ngắn. 🧭 |
| **12** Helm chart | `values.yaml` là chỗ duy nhất khác nhau giữa dev/staging/prod. Cấu trúc chart tối thiểu cho 1 service, rồi template hoá cho 6 service. 🧭 |
| **13** Argo CD GitOps | Git là nguồn sự thật; cluster tự kéo về. ApplicationSet sinh app cho từng môi trường. Rollback = `git revert`. 🧭 |
| **14** Security hardening | 6 lớp: TLS, secret ngoài image, non-root + read-only FS, NetworkPolicy, RBAC tối thiểu, audit log. Mỗi lớp 1 dòng "vì sao" + 1 dòng "kiểm bằng gì". 🧭 |

### Phần 5 — Module 05: Observability và DR

| Bài | Nội dung ngắn |
| :--- | :--- |
| **15** Metrics và logs | Hai nhóm metrics bắt buộc: nghiệp vụ (giao dịch/phút, số dư lệch) và hạ tầng (latency, error rate). p99 chứ không avg. Log phải có correlation ID. 🧭 |
| **16** Tracing với OpenTelemetry | Một giao dịch đi qua 4 service; trace cho biết nghẽn ở đâu. Span, trace ID, lan truyền context qua HTTP và Kafka. 🧭 |
| **17** DR và runbook | RPO/RTO là gì. 5 kịch bản: DB chết, Kafka mất, pod crash loop, mất 1 node, mất region. Mỗi kịch bản: dấu hiệu → lệnh → xác nhận hồi phục. 🧭 |

### Phần 6 — Module 06: Vận hành nâng cao

| Bài | Nội dung ngắn |
| :--- | :--- |
| **18** Đối soát (reconciliation) | Vì sao vẫn lệch dù có transaction: retry, batch lỗi, chuyển tiền liên ngân hàng về muộn. So khớp theo tổng và theo từng bút toán; mismatch thì treo, không tự sửa. 🧭 |
| **19** Cutover zero-downtime | 8 bước: chuẩn bị → shadow traffic → dual-write → kiểm tra → chuyển đọc → chuyển ghi → giữ rollback → tắt cũ. Điều kiện dừng ở mỗi bước. 🧭 |
| **20** Benchmark TPS và demo | k6 100 → 500 → 1000 TPS. Đọc p95/p99, tìm nghẽn theo chuỗi Gateway → App → DB lock → Kafka. Bẫy hot account: p99 nổ dù CPU 30%. Cách kể project trong 3 phút. 🧭 |

### Phụ lục

| Trang | Nội dung |
| :--- | :--- |
| A Thuật ngữ | ~20 thuật ngữ, mỗi cái 1 dòng: EOD, COB, GL, ledger, idempotency, RPO, RTO, PDB, HPA, outbox, DLQ. |
| B Tra cứu API | Bảng 12 chương `docs/api/` + khi nào cần đọc chương nào. |
| C Lệnh hay dùng | `core-up/test/flow/journal/down`, `kubectl` vài lệnh, `helm` vài lệnh. |

## 11. Điều hướng và trải nghiệm

- Sidebar: 7 nhóm (Phần 0–6 + Phụ lục), mỗi bài 1 dòng, tiêu đề ≤ 45 ký tự.
- Trang chủ: 3 dòng giới thiệu + bảng "đọc theo thứ tự này" + nút "Bắt đầu bài 01".
- Cuối bài: prev/next tự sinh; dòng "Sửa trang này" trỏ về `book/...` trên GitHub.
- Tìm kiếm: VitePress local search, `translations` tiếng Việt.
- Code block: copy button, tên ngôn ngữ (`bash`, `yaml`, `text`).
- Không dùng emoji trang trí trong bài; chỉ 3 nhãn trạng thái ✅ 🧭.

## 12. Deploy

`.github/workflows/deploy-book.yml`:

```yaml
on: { push: { branches: [main], paths: ['book/**'] }, workflow_dispatch: {} }
permissions: { contents: write }
jobs:
  build-and-deploy:  # node 22, npm ci (cache), npm run build,
                     # JamesIves/github-pages-deploy-action -> nhánh gh-pages
```

Cấu hình Pages của repo: **Deploy from a branch → `gh-pages` / (root)**, URL
`https://dooxfonggg.github.io/core-banking-labs/`.

Kiểu artifact (`upload-pages-artifact` + `deploy-pages`) đã thử và **không dùng được ở repo này**:
environment `github-pages` có `deployment_branch_policy.custom_branch_policies` chỉ cho `gh-pages`,
nên job deploy chạy trên `main` bị từ chối trước bước đầu tiên (`steps: []`, deployment status
`waiting` → `failure`). Muốn chuyển sang kiểu artifact thì phải đổi Pages Source sang **GitHub Actions**
trước, rồi mới sửa workflow.

Kiểm chứng đã chạy: `npm run build` (28 trang, 0 link chết), `npm run preview` + Chromium kiểm 9 trang
(hydrate, sidebar active, prev/next, search tiếng Việt "đối soát" trả 16 kết quả, dark mode, mobile
hamburger), và site live trả 200 cho trang chủ + bài 01 + phụ lục C.

## 13. Chốt sau builder check

Năm điểm reviewer nêu, đã quyết:

1. **Bài 🧭 viết gì?** Không kèm artifact chạy được, không thêm `book/examples/`. Mỗi bài 🧭 cho: thiết kế (sơ đồ/bảng), nơi đặt file, và **một** bài tập với điều kiện kiểm. "Phải thấy" viết là *kỳ vọng*, không phải output đã chạy. Khối YAML minh hoạ được nới lên 20 dòng nhưng không phải file hoàn chỉnh. Sách là briefing + bài tập, không phải tutorial copy-paste.
2. **Có sửa README không?** Có — Task 9 thêm link site vào `README.md` gốc và `docs/README.md`. `docs/01–03.md` **giữ nguyên** làm bản sâu; bài học link tới chúng, không lặp lại.
3. **Push thế nào?** Agent commit; chủ repo bật Pages rồi push. Lần chạy đầu sẽ đỏ nếu Pages chưa bật — đó là bước bắt buộc của chủ repo, ghi rõ trong README của `book/`.
4. **Đo "250–450 từ" thế nào?** Chỉ đo **văn xuôi**, không tính khối code, bảng, tiêu đề. Trần thực tế ~450 từ/bài.
5. **Cổng nào?** `8443` (khớp `.env.example`). Ghi chú một lần ở Bài 03 rằng output trong `docs/` chụp với `8444`. Không sửa `.env.example`, không chạy lại stack để xác minh — bài 01–03 dựa trên code đọc được, và lệnh đã có trong `infra/scripts/`.

## 14. Còn để builder quyết

- Font và màu: dùng mặc định VitePress, chỉ đổi font chữ tiếng Việt nếu dấu bị lệch.
- Có thêm `llms.txt`/`sitemap` hay không — không cần cho mục tiêu hiện tại.
