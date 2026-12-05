# Bài 16 — Tracing với OpenTelemetry

> **Bạn sẽ hiểu:** trace là gì, span và trace ID khác nhau ở đâu, và context lan qua HTTP header lẫn Kafka message header thế nào.
> **Cần trước:** [Bài 15](/05-observability-dr/lesson-15-metrics-logs) · **Thời gian:** 75 phút · **Trạng thái:** 🧭 tự dựng

## Vì sao

Một giao dịch chuyển tiền đi qua bốn service: gateway, integration, fraud, notification. Khi nó chậm 8 giây, metrics chỉ nói "p99 tăng". Logs nói từng service đã làm gì, nhưng bạn phải tự ghép lại theo thời gian. Tracing nói thẳng: service nào giữ 7,4 giây trong 8 giây đó.

Trace là một cây span. Trace ID là chuỗi chung cho cả cây. Span là một đơn vị công việc có thời điểm bắt đầu, kết thúc và span cha. Span chậm nhất là span bạn mở đầu tiên — nó chỉ đúng service nghẽn, không cần đoán.

Muốn có cây thì context phải lan. Qua HTTP dùng header `traceparent` (chuẩn W3C); qua Kafka thì nhét vào message header, không phải payload — payload là hợp đồng với bên nhận, đừng đổi nó vì lý do quan sát.

Chỗ hay hỏng: HTTP tự lan nếu bạn dùng instrumentation chuẩn, Kafka thì **không**. Consumer tạo span mới rời rạc, trace đứt đúng ranh giới khó nhất, và bạn mất khả năng trả lời "event này sinh ra từ giao dịch nào".

## Hình dung

```text
trace 4bf92f1c…                                     tổng 8,0s
├─ gateway                ██ 0,2s
├─ integration            ████████████████████ 7,4s  ← nghẽn ở đây
│  └─ fineract (HTTP)     █ 0,3s
└─ notification (Kafka)   ██ 0,1s
```

## Làm

**1. Bật OTel trong integration-service.** Thêm SDK + exporter OTLP, trỏ `OTEL_EXPORTER_OTLP_ENDPOINT` vào Jaeger/Tempo. Lab sample 100%; production 5–10%, đừng thu cả núi.

**2. Producer inject context vào header Kafka:**

```java
var propagator = GlobalOpenTelemetry.getPropagators().getTextMapPropagator();
var headers = new RecordHeaders();
propagator.inject(Context.current(), headers,
    (h, k, v) -> h.add(k, v.getBytes(UTF_8)));
producer.send(new ProducerRecord<>(topic, null, key, value, headers));
```

**3. Consumer extract rồi tạo span con:**

```java
var parent = propagator.extract(Context.current(), record.headers(), getter);
Span span = tracer.spanBuilder("consume").setParent(parent).startSpan();
```

**4. Bơm một giao dịch, mở Jaeger, tìm theo trace ID** in ra ở response header.

## Phải thấy

Kỳ vọng của bài tập, không phải output đã chạy:

- Một trace với ít nhất 3 span, tất cả cùng trace ID.
- Span chậm nhất chiếm phần lớn tổng thời gian, và service của span đó đúng là service nghẽn thật.
- Span consume của notification có parent là span produce, không phải root mới.

Thấy hai trace rời nhau nghĩa là consumer chưa extract header.

## Hiện trạng repo

`apps/integration-service` và `apps/notification-service` chỉ có `.gitkeep`; không có dependency OTel, không có collector, không có backend trace. Toàn bộ bài này là bài tập tự dựng.

## Tự kiểm

1. Trace ID và span ID khác nhau ở đâu?
2. Vì sao `traceparent` đi trong header chứ không trong body?
3. Trace đứt ở Kafka thì bạn mất khả năng trả lời câu hỏi nào?
