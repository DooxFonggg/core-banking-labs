# Phụ lục C — Lệnh hay dùng

Ba nhóm: `make` cho stack local, `kubectl` cho cluster, `helm` cho chart. Gõ `make help` để xem danh sách target có sẵn.

## Make — stack local

Mọi target là wrapper mỏng gọi `infra/scripts/*.sh`, nên chạy được cả khi máy không có GNU make.

| Lệnh | Làm gì |
| :--- | :--- |
| `make core-up` | Bật Postgres + Fineract, chờ tới khi healthy (10–20 phút lần đầu vì Liquibase) |
| `make core-down` | Tắt stack, **giữ** volume dữ liệu |
| `make core-reset` | Tắt và **xoá** volume; lần sau initdb lại từ đầu |
| `make core-logs` | Theo dõi log Fineract (`docker compose logs -f`) |
| `make core-test` | Health gate: không credential phải 401, có credential thì `GET /offices` trả 200 |
| `make core-flow` | Chạy luồng GL → client → savings → loan → trả nợ, assert bút toán cân |
| `make core-journal` | In sổ cái dạng bảng Nợ/Có và khẳng định tổng Nợ bằng tổng Có |

## kubectl — cluster

⚠️ Cần k3s đã dựng theo [Bài 08](/03-kubernetes/lesson-08-len-k3s). Namespace dưới đây là `banking`.

| Lệnh | Làm gì |
| :--- | :--- |
| `kubectl get pods -n banking` | Xem pod, trạng thái, số lần restart |
| `kubectl logs -n banking deploy/gateway -f --tail=100` | Theo dõi log một deployment, 100 dòng gần nhất |
| `kubectl describe pod -n banking <pod>` | Xem sự kiện: image pull lỗi, probe fail, OOMKilled |
| `kubectl rollout restart deploy/gateway -n banking` | Restart lăn từng pod, không downtime |

## Helm — chart

🧭 `deploy/helm` mới chỉ có `.gitkeep`. Các lệnh dưới là đích đến của [Bài 12](/04-gitops-bao-mat/lesson-12-helm); chart do bạn viết.

| Lệnh | Làm gì |
| :--- | :--- |
| `helm template banking deploy/helm/banking -f values/prod.yaml` | Render manifest ra stdout, không cài gì — dùng để soát trước khi apply |
| `helm install banking deploy/helm/banking -n banking --create-namespace -f values/staging.yaml` | Cài lần đầu vào namespace mới |
| `helm upgrade banking deploy/helm/banking -n banking -f values/prod.yaml --atomic --timeout 10m` | Nâng cấp; `--atomic` tự rollback nếu fail trong 10 phút |
| `helm rollback banking 2 -n banking` | Quay về revision 2 — đường lùi của cutover |

Kiểm nhanh sau mỗi lệnh ghi: `kubectl get pods -n banking` phải thấy `Running` và số restart không tăng.
