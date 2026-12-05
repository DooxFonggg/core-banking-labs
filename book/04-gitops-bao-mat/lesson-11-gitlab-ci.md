# Bài 11 — GitLab CI: test, scan, build

> **Bạn sẽ hiểu:** vì sao pipeline chia năm chặng theo thứ tự đó, và vì sao tag `latest` là lỗi kiểm toán.
> **Cần trước:** [Bài 10](/03-kubernetes/lesson-10-topology-doc-ghi-batch) · **Thời gian:** 40 phút · **Trạng thái:** 🧭 tự dựng

## Vì sao

Pipeline ngân hàng không phải "build rồi deploy". Nó là năm chặng có thứ tự, mỗi chặng một cửa chặn.

Thứ tự không tuỳ tiện. Test chạy trước vì rẻ nhất. SAST chạy trước build vì build một image chứa lỗ hổng rồi mới phát hiện là đã sinh ra artifact bẩn. Scan chạy sau build vì có thứ chỉ thấy khi đã đóng gói: base image cũ, thư viện hệ điều hành dính CVE. Push cuối cùng: registry là nơi artifact trở nên thật.

Điểm audit hỏi trước tiên: **cấm tag `latest`**. `latest` là con trỏ động — hôm nay trỏ commit A, mai trỏ commit B, và không cách nào trả lời "bản chạy production tuần trước là bản nào". Image phải gắn commit SHA: `registry/banking/gateway:a3f9c21`. Tag đó bất biến, truy ngược được về commit, người merge, pipeline đã sinh ra nó. Rollback là deploy lại một SHA cũ, không phải build lại từ `main`.

## Hình dung

```text
commit ──► test ──► SAST ──► build ──► scan ──► push
             │        │         │        │        │
             │        └── fail ──┴────────┴────────┴──► dừng, không có image
             └── fail ────────────────────────────────► dừng
```

Mỗi mũi tên là một dòng `needs:`. Job sau không chạy khi job trước fail — nó bị *skip*, không phải fail: không có gì để build.

## Làm

**1. Tạo `.gitlab-ci.yml` ở gốc repo.**

```yaml
stages: [test, sast, build, scan, push]

test: {stage: test, script: ["make core-test"]}
sast: {stage: sast, script: ["semgrep --config auto --error ."]}

build:
  stage: build
  needs: ["test", "sast"]
  script: ["docker build -t $CI_REGISTRY_IMAGE:$CI_COMMIT_SHORT_SHA ."]

scan:
  stage: scan
  needs: ["build"]
  script: ["trivy image --exit-code 1 --severity HIGH,CRITICAL $CI_REGISTRY_IMAGE:$CI_COMMIT_SHORT_SHA"]

push:
  stage: push
  needs: ["scan"]
  script: ["docker push $CI_REGISTRY_IMAGE:$CI_COMMIT_SHORT_SHA"]
```

**2. Push một nhánh.** Mở Pipelines, xem năm job chạy đúng thứ tự.

**3. Cố tình làm SAST fail.** Thêm một chuỗi giống mật khẩu vào file bất kỳ, commit, push.

**4. Đối chiếu registry.** So tag trong registry với `git rev-parse --short HEAD`.

## Phải thấy

Kỳ vọng của bài tập, không phải output đã chạy:

- Đúng năm job, thứ tự `test → sast → build → scan → push`.
- Khi `sast` đỏ, `build` chuyển xám **skipped**, registry không có tag mới. Đó là bằng chứng cửa chặn hoạt động.
- Khi mọi thứ xanh, registry có tag bằng bảy ký tự SHA, không có `latest`.
- Bấm vào tag trong UI, GitLab hiện đúng commit đã sinh ra nó.

Build vẫn chạy dù SAST fail? Thiếu `needs:` — GitLab chạy song song theo stage.

## Hiện trạng repo

Chưa có `.gitlab-ci.yml`; `deploy/helm/` và `deploy/argocd/` chỉ có `.gitkeep`. Bài này bạn tự tạo file.

`make core-test` là thật, dùng được trong job `test` nếu runner có Docker. Không có stack thì thay bằng test trong `tests/unit`.

## Tự kiểm

1. Vì sao scan image đặt sau build mà không đặt trước?
2. `latest` hỏng chính xác ở đâu khi bạn phải rollback lúc 2 giờ sáng?
3. SAST fail khiến build bị "skipped" chứ không "failed" — vì sao đó là hành vi đúng?
