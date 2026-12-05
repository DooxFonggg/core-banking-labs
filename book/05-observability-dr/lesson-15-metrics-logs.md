# Bài 15 — Metrics và logs

> **Bạn sẽ hiểu:** hai nhóm metrics bắt buộc, vì sao đọc p99 thay vì trung bình, và correlation ID nối log với trace ra sao.
> **Cần trước:** [Bài 14](/04-gitops-bao-mat/lesson-14-security-hardening) · **Thời gian:** 60 phút · **Trạng thái:** 🧭 tự dựng

## Vì sao

Metrics trả lời "hệ thống còn khỏe không". Logs trả lời "giao dịch này đã đi qua đâu". Bạn cần cả hai, và cần chúng nói cùng một ngôn ngữ.

Metrics bắt buộc có hai nhóm. Nhóm nghiệp vụ: giao dịch/phút, số giao dịch lỗi, số dư lệch. Đây là thứ bị hỏi lúc 9 giờ sáng. Nhóm hạ tầng: latency p95/p99, error rate, CPU/IOPS. Nhóm này báo trước sự cố nghiệp vụ vài phút — đúng khoảng thời gian bạn cần để kịp thở. Chỉ có một nhóm là đủ để mù.

Đừng dùng trung bình. Ví dụ: 100 request, 99 cái 20ms, một cái treo 30 giây. Trung bình khoảng 320ms, trông hoàn toàn ổn. p99 là 30 giây, đúng cái khách gọi lên hỏi. Trung bình che request treo vì nó chia đều cơn đau cho cả trăm request. p99 không chia đều — nó chỉ vào thằng tệ nhất trong 1% và nói thẳng.

Log thiếu correlation ID thì lúc sự cố bạn có hàng nghìn dòng mỗi phút ở bốn service và không có khoá nào nối chúng. Correlation ID sinh ở gateway, đẩy vào header, ghi vào mọi dòng log, và mang theo sang Kafka header. Một chuỗi, tra được từ đầu đến cuối.

## Hình dung

```text
gateway ──corr-id──► integration ──corr-id──► fraud
   │                      │                      │
   │ /metrics             │ log + corr-id        │ log + corr-id
   ▼                      ▼                      ▼
Prometheus ◄── scrape ── app            Loki ◄── promtail
   │                                             │
   └───────────► Grafana ◄───────────────────────┘
```

## Làm

Repo chưa có code, bạn dựng theo thứ tự sau.

**1. Mở endpoint metrics.** Service Spring Boot cần `management.endpoints.web.exposure.include=prometheus,health`. Đừng mở hết endpoint ra Internet.

**2. Cho Prometheus scrape.** Cấu hình tối thiểu:

```yaml
scrape_configs:
  - job_name: integration-service
    metrics_path: /actuator/prometheus
    static_configs:
      - targets: ['integration-service:8080']
```

**3. Dựng bốn panel Grafana**, đúng bốn, không hơn: giao dịch/phút, tỉ lệ lỗi, p95 và p99 trên cùng một panel, CPU/IOPS của Postgres.

```text
sum(rate(banking_transactions_total[1m])) * 60
sum(rate(banking_transactions_total{result="error"}[5m]))
histogram_quantile(0.99, sum by (le) (rate(http_server_requests_seconds_bucket[5m])))
```

**4. Loki theo correlation ID.** Chạy một giao dịch, lấy corr-id từ response header, rồi:

```text
{app="integration-service"} |= "corr-8f3a2b"
```

## Phải thấy

Kỳ vọng của bài tập, không phải output đã chạy:

- Prometheus `Status → Targets` thấy job `integration-service` ở trạng thái `UP`.
- Bốn panel có dữ liệu; p99 cao hơn p95 rõ rệt khi bạn bơm tải.
- Query Loki trả về dòng log của ít nhất hai service với cùng corr-id.

Nếu panel p99 phẳng lì, kiểm lại query — có thể bạn đang vẽ `avg`.

## Hiện trạng repo

`platform/monitoring/` và `platform/logging/` chỉ có `.gitkeep`. Không có Prometheus, Grafana, Loki, và không service nào phát metrics. Cấu hình trong bài là gợi ý để bạn viết, không phải file có sẵn.

## Tự kiểm

1. Vì sao báo p99 cho sếp thay vì p50?
2. Hai nhóm metrics trả lời hai câu hỏi khác nhau nào?
3. Log có corr-id nhưng trace không có thì bạn mất gì?
