# Bài 09 — Resources, probe, HPA, PDB

> **Bạn sẽ hiểu:** vì sao pod Fineract restart vòng lặp khi mới lên, và khi nào **không** nên bật HPA.
> **Cần trước:** [Bài 08](/03-kubernetes/lesson-08-len-k3s) · **Thời gian:** 45 phút · **Trạng thái:** 🧭 tự dựng

## Vì sao

Lần đầu khởi động, Fineract chạy Liquibase 10–20 phút và chưa mở cổng. Nếu livenessProbe chỉ chờ 30 giây, kubelet kết luận pod hỏng, giết nó, dựng cái mới — Liquibase chạy lại từ đầu. Bạn có một vòng lặp không bao giờ kết thúc, và log trông như app lỗi.

`startupProbe` là công tắc: chưa pass thì liveness và readiness không được chạy. Cho nó `failureThreshold: 60` với `periodSeconds: 30` — 30 phút, lớn hơn 20 phút Liquibase. `.env.example` có `FINERACT_STARTUP_TIMEOUT=1800`: cùng con số, cùng lý do.

`requests` là số scheduler dùng để chọn node. Đặt thấp, scheduler nhồi bốn pod Fineract lên node 8 GB, node hết RAM, mọi pod chết theo. `limits.memory` thấp hơn heap Java là bẫy riêng: JVM đọc RAM của node, không đọc limit. `-Xmx1g` với limit `1Gi` thì heap cộng metaspace cộng thread stack vượt 1Gi → `OOMKilled` dù chưa tải nặng. Để limit ≥ heap + 25%.

HPA theo CPU là bẫy với core banking. EOD là singleton: thêm pod chỉ thêm kẻ tranh lock. Batch đẩy CPU lên đúng lúc bạn cần **ít** pod hơn, không phải nhiều hơn. Và pool connection Postgres là cố định — thêm pod là thêm connection, chạm `max_connections`. Chỉ bật HPA cho tầng không giữ lock và scale ngang thật: gateway, notification.

PDB `minAvailable: 1` để drain node không giết hết pod. Trên một node thì PDB không cứu được gì — không còn node để chuyển sang. Lúc đó phải chấp nhận downtime có kế hoạch, hoặc thêm node.

## Hình dung

| Probe | Trả lời câu hỏi | Đặt sai thì |
| :--- | :--- | :--- |
| startupProbe | Đã khởi động xong chưa? | Không có → liveness giết pod giữa Liquibase |
| readinessProbe | Đã nhận traffic được chưa? | Sớm quá → 503 trong khi pod còn migrate |
| livenessProbe | Còn sống không? | Giết pod chỉ vì app chậm |

## Làm

Sửa container `fineract` trong manifest của bạn:

```yaml
    startupProbe:
      tcpSocket: {port: 8443}
      periodSeconds: 30
      failureThreshold: 60        # 30 phút > 20 phút Liquibase
    livenessProbe:
      tcpSocket: {port: 8443}
      periodSeconds: 20
    readinessProbe:
      tcpSocket: {port: 8443}
      periodSeconds: 10
    resources:
      requests: {cpu: 500m, memory: 2Gi}
      limits: {cpu: "2", memory: 3Gi}   # heap -Xmx2g + 25%
```

Apply, rồi làm phép so sánh: đổi `failureThreshold` xuống `2`, apply lại, xem `RESTARTS` tăng. Đổi về `60`, xoá pod, xem nó đi lên một lần.

PDB cho Fineract — drain node không giết hết pod:

```yaml
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata: {name: fineract, namespace: banking}
spec:
  minAvailable: 1
  selector: {matchLabels: {app: fineract}}
```

## Phải thấy

Kỳ vọng của bài tập:

- `kubectl get pod -n banking -w` — `0/1 Running` giữ 10–20 phút, rồi `1/1 Running`, không có dòng restart.
- `kubectl describe pod` — `Restart Count: 0`.
- Log có Liquibase chạy hết, sau đó dòng app started.
- Với `failureThreshold: 2`, `RESTARTS` tăng và log Liquibase quay lại từ đầu.

Nếu pod `OOMKilled`: `kubectl describe pod` ghi `Reason: OOMKilled`, và `Last State` cho thấy exit code 137.

## Hiện trạng repo

Có sẵn: `.env.example` với `FINERACT_STARTUP_TIMEOUT=1800` — con số thật cho đúng vấn đề này, và `core/fineract/docker-compose.yml` để đọc cổng, biến môi trường.

Chưa có: manifest nào. `deploy/helm` chỉ có `.gitkeep`. Bạn tự viết, kết quả ở trên là kỳ vọng.

## Tự kiểm

1. readinessProbe fail thì pod có bị restart không? livenessProbe fail thì sao?
2. Vì sao limit `1Gi` với `-Xmx1g` lại bị OOMKilled?
3. Vì sao HPA theo CPU làm EOD tệ hơn?
