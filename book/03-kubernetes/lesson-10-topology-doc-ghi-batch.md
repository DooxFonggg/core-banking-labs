# Bài 10 — Tách đọc, ghi và batch EOD

> **Bạn sẽ hiểu:** vì sao ba loại tải phải nằm ở ba đường khác nhau, và cách buộc EOD chỉ chạy một lần.
> **Cần trước:** [Bài 09](/03-kubernetes/lesson-09-resource-probe-hpa) · **Thời gian:** 45 phút · **Trạng thái:** 🧭 tự dựng

## Vì sao

Một Deployment cho tất cả nghe gọn, nhưng nó trộn ba loại tải: ghi giao dịch, đọc báo cáo nặng, và batch EOD. Báo cáo quét toàn bảng làm giao dịch chậm. EOD chạy hai lần thì tính lãi hai lần.

Tách thành ba đường. **Ghi**: Fineract với Postgres primary — chỉ đường này được ghi. **Đọc**: replica streaming từ primary, phục vụ báo cáo. Chấp nhận trễ, và không dùng replica để kiểm số dư trước khi ghi, vì nó có thể trả số dư cũ. **Batch**: worker riêng, singleton.

Singleton không phải là đặt `replicas: 1`. `concurrencyPolicy: Forbid` chỉ chặn trong cùng một CronJob — không chặn pod cũ còn chạy dở, không chặn người chạy job bằng tay, không chặn hai môi trường cùng trỏ một database. Lock phải nằm ở nơi mọi bên đều nhìn thấy: advisory lock của Postgres, hoặc Lease trong Kubernetes.

Hai pod cùng chạy EOD nghĩa là mỗi khoản vay được tính lãi hai lần, và sổ cái lệch. Không có cách sửa nào ngoài đảo bút toán — việc của kế toán, không phải của bạn lúc hai giờ sáng.

## Hình dung

```text
ghi:   Fineract ──► primary ──stream──► replica ──► báo cáo / DWH
                       ▲
                       └── EOD worker (CronJob, singleton), giữ lock
```

Ba đường, một nguồn sự thật. Replica chỉ đọc. EOD ghi qua primary, và chỉ một pod được giữ lock.

## Làm

Viết CronJob, cố tình cho hai pod chạy song song để thấy lock làm việc:

```yaml
apiVersion: batch/v1
kind: CronJob
metadata: {name: eod, namespace: banking}
spec:
  schedule: "0 23 * * *"
  concurrencyPolicy: Forbid
  jobTemplate:
    spec:
      parallelism: 2          # cố ý: hai pod cùng tranh lock
      completions: 2
      template:
        spec:
          restartPolicy: Never
          containers:
            - name: eod
              image: banking/eod:dev        # worker của bạn
              env: [{name: DSN, valueFrom: {secretKeyRef: {name: pg, key: dsn}}}]
              command: ["/eod/run.sh"]
```

Secret `pg` là secret của bài 08; thêm key `dsn` trỏ về primary.

```sql
-- /eod/run.sh: đúng một session, lock sống chừng nào session còn
select pg_try_advisory_lock(42) as got \gset
\if :got
  \i /eod/run.sql
\else
  \echo 'lock busy — thoát'
\endif
```

Điểm dễ sai: gọi `pg_try_advisory_lock` bằng một lệnh psql rồi thoát thì lock mất ngay khi kết nối đóng, và cả hai pod vẫn chạy EOD song song. Lock phải do chính session đang làm việc giữ.

```bash
kubectl create job -n banking eod-manual --from=cronjob/eod
kubectl logs -n banking -l job-name=eod-manual --prefix
```

## Phải thấy

Kỳ vọng của bài tập:

- Hai pod `eod-manual-xxxxx`; đúng một pod chạy hết EOD, pod kia in `lock busy — thoát`.
- `kubectl get job -n banking` — `COMPLETIONS 2/2`: cả hai kết thúc, chỉ một làm việc.
- Chạy lại job ngay sau đó vẫn chỉ một pod vào được.
- Nếu **cả hai** cùng chạy: lock bị lấy ở session khác với session làm việc, hoặc hai pod trỏ hai database khác nhau.

## Hiện trạng repo

Có sẵn: `core/fineract/docker-compose.yml` — nguồn đúng cho DSN và hai database `fineract_tenants`, `fineract_default`; `infra/scripts/core-journal.sh` cho thấy EOD phải kết thúc bằng kiểm Nợ = Có.

Chưa có: `platform/postgresql`, `platform/kafka`, `deploy/helm` chỉ có `.gitkeep`. Repo không có CronJob, không có cấu hình replica. Bài này là bài tập, kết quả trên là kỳ vọng.

## Tự kiểm

1. Vì sao không dùng replica để kiểm số dư trước khi ghi?
2. `concurrencyPolicy: Forbid` chặn được gì, và không chặn được gì?
3. Hai pod EOD cùng chạy thì hỏng cái gì, và lock sửa nó ở đâu?
