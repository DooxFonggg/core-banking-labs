# Sự thật về repo — mọi bài phải tôn trọng

Đọc file này trước khi viết. Không suy diễn thêm.

## Cái gì đã có code thật

| Đường dẫn | Nó là gì |
| :--- | :--- |
| `core/fineract/docker-compose.yml` | Stack local: postgres 15 + fineract + web-app (UI tiếng Việt) |
| `core/fineract/init/01-init.sh` | Tạo role + DB tenant cho Fineract |
| `infra/scripts/lib.sh` | Nạp `.env`, hàm `api`, `jget`, `today` |
| `infra/scripts/core-up.sh` | Bật stack, chờ health |
| `infra/scripts/core-test.sh` | Kiểm API sống + bắt buộc auth |
| `infra/scripts/core-flow.sh` | GL → Client → Savings → Loan → trả nợ, assert bút toán cân |
| `infra/scripts/core-journal.sh` | In sổ cái, kiểm Nợ = Có |
| `infra/scripts/core-down.sh` | Tắt stack, `-v` xoá volume |
| `infra/scripts/jsonutil.py` | Đọc JSON thay `jq` |
| `Makefile` | `make core-up/down/reset/logs/test/flow/journal` |
| `.env.example` | Toàn bộ cấu hình; copy thành `.env` |
| `docs/01-business-domain.md` … `docs/03-web-app-vi.md` | Tài liệu dài, bản sâu |
| `docs/api/00-…` → `11-capstone.md` + `appendix-a/b/c` | 12 chương API Fineract thật |

## Cái gì CHỈ có `.gitkeep` (bài tập, chưa có code)

`apps/gateway`, `apps/integration-service`, `apps/fraud-service`, `apps/notification-service`,
`deploy/helm`, `deploy/argocd`, `platform/postgresql`, `platform/kafka`, `platform/logging`,
`platform/monitoring`, `platform/ingress`, `infra/terraform`, `infra/ansible`,
`tests/unit`, `tests/integration`, `tests/functional`, `tests/performance`, `tests/resilience`.

Bài nào nói tới các thư mục này **phải** ghi `🧭 tự dựng` và nói rõ "repo chưa có code, đây là bài tập".

## Số liệu đúng

- Fineract HTTPS: `8443` (theo `.env.example`). Ghi chú một lần ở Bài 03: output trong `docs/` chụp với `8444`, chỉ khác số cổng.
- UI: `http://localhost:4200`, tenant `default`, user `mifos` / `password`.
- Postgres host: `5432`, DB `fineract_tenants` (metadata) + `fineract_default` (nghiệp vụ).
- Lần đầu chạy Fineract: 10–20 phút (Liquibase). `FINERACT_STARTUP_TIMEOUT=1800`.
- RAM tối thiểu 8 GB, khuyến nghị 16 GB.
- Repo: `github.com/DooxFonggg/core-banking-labs`, site `https://dooxfonggg.github.io/core-banking-labs/`.

## Link ra ngoài `book/`

Dùng URL GitHub tuyệt đối, không dùng đường dẫn tương đối:

```text
https://github.com/DooxFonggg/core-banking-labs/blob/main/<path>
```

Ví dụ: `https://github.com/DooxFonggg/core-banking-labs/blob/main/infra/scripts/README.md`

## Giọng văn

- Xưng "bạn". Câu ngắn. Không "chúng ta sẽ cùng nhau tìm hiểu".
- Không emoji, trừ 3 nhãn `✅` `🧭` `⚠️`.
- Nói thẳng cái đau: "nếu làm X thì Y sai, vì Z".
- Không bịa output. Kết quả bài 🧭 ghi là "kỳ vọng", không phải "đã thấy".
