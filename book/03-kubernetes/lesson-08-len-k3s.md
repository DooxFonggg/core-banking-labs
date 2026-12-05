# Bài 08 — Đưa stack lên k3s

> **Bạn sẽ hiểu:** vì sao Kubernetes cần hai loại workload, và cái nào trong stack này thuộc loại nào.
> **Cần trước:** [Bài 07](/02-giao-dich-su-kien/lesson-07-kafka-chiu-loi) · **Thời gian:** 60 phút · **Trạng thái:** 🧭 tự dựng

## Vì sao

Compose chạy đúng trên máy bạn, nhưng nó không dựng lại process khi process chết, không có rolling update, không có định tuyến theo health. k3s là Kubernetes đóng gói trong một binary, chạy được trên một node 8 GB — đủ cho lab này.

Điều dễ sai: lên Kubernetes không phải là dịch compose sang YAML. Có hai loại workload, và chọn sai loại thì mất dữ liệu chứ không báo lỗi.

Deployment coi pod là thứ thay được: giết, tạo cái mới, tên và IP đổi. Nếu pod đó đang giữ dữ liệu, cái mới không thấy dữ liệu cũ. StatefulSet giữ danh tính cố định — `postgres-0`, DNS riêng, và PVC dính với danh tính đó. Pod chết, volume còn; pod dựng lại gắn đúng volume cũ.

## Hình dung

| Thành phần | Workload | Vì sao |
| :--- | :--- | :--- |
| gateway, integration, fraud, notification | Deployment | Không giữ state; chết thì thay, tên đổi không sao |
| fineract | Deployment | State nằm ở Postgres; pod là thợ, không phải kho |
| postgres | StatefulSet + PVC | Cần tên ổn định `postgres-0` và ổ đĩa sống lâu hơn pod |
| kafka | StatefulSet + PVC | Broker id và log partition phải dính với ổ đĩa |

Fineract là Deployment vì nó không giữ gì trên đĩa: tenant, khách, bút toán đều nằm trong Postgres. Restart pod Fineract không mất một bút toán nào. Postgres thì ngược lại — dữ liệu **là** ổ đĩa.

## Làm

**1. Cài k3s và kiểm node.**

```bash
curl -sfL https://get.k3s.io | sh -
sudo kubectl get nodes          # cột STATUS phải là Ready
sudo kubectl create namespace banking
sudo kubectl create secret generic pg -n banking --from-literal=password=postgres
```

**2. Viết manifest đầu tiên cho Postgres.** Đặt vào `platform/postgresql/` — thư mục này hiện chỉ có `.gitkeep`. Cần ba mảnh: headless Service, StatefulSet, volumeClaimTemplate.

```yaml
apiVersion: v1
kind: Service
metadata: {name: postgres, namespace: banking}
spec:
  clusterIP: None          # headless: DNS trỏ thẳng postgres-0
  selector: {app: postgres}
  ports: [{port: 5432}]
```

StatefulSet trỏ tới Service đó qua `serviceName`, và tự tạo PVC từ `volumeClaimTemplates`:

```yaml
apiVersion: apps/v1
kind: StatefulSet
metadata: {name: postgres, namespace: banking}
spec:
  serviceName: postgres
  replicas: 1
  selector: {matchLabels: {app: postgres}}
  template:
    metadata: {labels: {app: postgres}}
    spec:
      containers:
        - name: postgres
          image: postgres:15
          env:
            - {name: POSTGRES_DB, value: fineract_tenants}
            - {name: POSTGRES_PASSWORD, valueFrom: {secretKeyRef: {name: pg, key: password}}}
          volumeMounts: [{name: data, mountPath: /var/lib/postgresql/data}]
  volumeClaimTemplates:
    - metadata: {name: data}
      spec: {accessModes: [ReadWriteOnce], resources: {requests: {storage: 5Gi}}}
```

**3. Apply và chờ.**

```bash
sudo kubectl apply -f platform/postgresql/postgres.yaml
sudo kubectl get pod,pvc -n banking -w
```

## Phải thấy

Kỳ vọng của bài tập, không phải output đã chạy:

- `kubectl get nodes` — một node, `Ready`.
- `kubectl get pod -n banking` — `postgres-0` với `1/1 Running`.
- `kubectl get pvc -n banking` — `data-postgres-0`, trạng thái `Bound`.
- `kubectl exec -n banking postgres-0 -- psql -U postgres -c 'select 1'` trả về `1`.

Nếu pod kẹt `Pending` và PVC `Pending`: không có StorageClass. k3s có sẵn `local-path`, kiểm bằng `kubectl get storageclass`.

Nếu pod `CrashLoopBackOff`: thường do `POSTGRES_PASSWORD` thiếu — Postgres từ chối khởi động mà không có mật khẩu.

## Hiện trạng repo

Có sẵn: `core/fineract/docker-compose.yml` — nguồn đúng để đọc biến môi trường, cổng, và tên database.

Chưa có: `platform/postgresql`, `platform/kafka`, `deploy/helm` chỉ chứa `.gitkeep`. Repo không có manifest Kubernetes nào. Bài này bạn tự viết, và mọi kết quả ở trên là kỳ vọng.

## Tự kiểm

1. Vì sao Fineract là Deployment còn Postgres là StatefulSet?
2. Nếu đổi Postgres thành Deployment, chuyện gì xảy ra sau khi pod bị reschedule?
3. PVC `Bound` chứng minh được gì mà pod `Running` không chứng minh?
