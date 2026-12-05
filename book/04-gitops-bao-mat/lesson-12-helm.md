# Bài 12 — Helm: một chart, ba môi trường

> **Bạn sẽ hiểu:** vì sao ba môi trường chỉ được khác nhau ở một file, và chart tối thiểu gồm những gì.
> **Cần trước:** [Bài 11](/04-gitops-bao-mat/lesson-11-gitlab-ci) · **Thời gian:** 45 phút · **Trạng thái:** 🧭 tự dựng

## Vì sao

Ba môi trường, ba bản YAML chép tay. Sáu tháng sau dev có probe còn prod thì không, staging thiếu `resources.limits`, và không ai biết vì sao. Đó không phải lười — đó là hệ quả tất yếu của copy-paste. Helm sửa đúng chỗ đó: template giống nhau, values khác nhau.

`values.yaml` là chỗ **duy nhất** được phép khác giữa dev, staging, prod. Nếu bạn sửa `templates/deployment.yaml` để "chỉnh cho prod", bạn đang làm sai — cái cần sửa là một khoá trong values. Chart là một hàm: `templates + values = YAML`.

Chart tối thiểu gồm `Chart.yaml` (tên, version), `values.yaml` (mặc định), và `templates/` chứa deployment, service, configmap, secret-ref. Không cần hơn để bắt đầu.

`secret-ref` không phải secret. Nó chỉ sinh ra `secretKeyRef` trỏ tới một Secret đã tồn tại trong cluster. Giá trị thật không nằm trong chart, không nằm trong git — Bài 14 nói sâu hơn.

## Hình dung

```text
deploy/helm/app/
├── Chart.yaml              tên + version
├── values.yaml             mặc định dùng chung
├── values-gateway-dev.yaml
├── values-gateway-staging.yaml
├── values-gateway-prod.yaml
├── values-fraud-dev.yaml
└── templates/
    ├── deployment.yaml     .Release.Name, .Values.image.tag
    ├── service.yaml        .Values.service.port
    ├── configmap.yaml      .Values.env
    └── secret-ref.yaml     chỉ tên Secret, không giá trị
```

Một chart, nhiều bộ values nằm ngay trong thư mục chart. Tên file = service + môi trường.

## Làm

**1. `Chart.yaml`** — ba dòng là đủ:

```yaml
apiVersion: v2
name: app
version: 0.1.0
```

**2. `templates/deployment.yaml`** — mọi thứ lấy từ values, không hard-code:

```yaml
spec:
  replicas: {{ .Values.replicaCount }}
  containers:
    - name: {{ .Release.Name }}
      image: "{{ .Values.image.repository }}:{{ .Values.image.tag }}"
```

**3. Hai bộ values cho hai service, cùng một chart:**

```yaml
# values-gateway-dev.yaml
replicaCount: 2
image: {repository: registry.local/banking/gateway, tag: a3f9c21}
env: {LOG_LEVEL: info}
```

```yaml
# values-fraud-dev.yaml
replicaCount: 1
image: {repository: registry.local/banking/fraud, tag: 77b1e0d}
env: {LOG_LEVEL: warn}
```

`values-gateway-prod.yaml` chỉ đổi `replicaCount` và `tag`; `service.yaml`, `configmap.yaml`, `secret-ref.yaml` theo cùng một mẫu — mọi giá trị lấy từ `.Values`.

**4. Render, không cần cluster:**

```bash
helm template gateway deploy/helm/app -f deploy/helm/app/values-gateway-dev.yaml
helm template fraud   deploy/helm/app -f deploy/helm/app/values-fraud-dev.yaml
```

## Phải thấy

Kỳ vọng của bài tập:

- Lệnh render in ra một `Deployment` tên `gateway`, `replicas: 2`, image gắn tag `a3f9c21`.
- Đổi sang `values-fraud-dev.yaml`, cùng chart đó in ra `fraud`, `replicas: 1`, tag `77b1e0d`.
- `helm template` không nối vào cluster. Lỗi template hiện ngay ở đây, không phải lúc deploy.
- Render bản dev và bản prod của cùng chart rồi `diff` hai output: chỉ `replicas` và `image` khác. Đó là bằng chứng values là chỗ duy nhất khác nhau.
- `helm template ... | kubectl apply --dry-run=server -f -` xác nhận YAML hợp lệ với API server.

## Hiện trạng repo

`deploy/helm/` chỉ có `.gitkeep`. Không có chart nào để chạy — bạn tạo `deploy/helm/app/` và các file values.

## Tự kiểm

1. Vì sao không được sửa `templates/deployment.yaml` khi chỉnh riêng cho prod?
2. `helm template` khác `helm install` ở đâu, và vì sao bước render phải chạy trong CI?
3. `secret-ref` khác `secret` ở chỗ nào, và giá trị thật nằm ở đâu?
