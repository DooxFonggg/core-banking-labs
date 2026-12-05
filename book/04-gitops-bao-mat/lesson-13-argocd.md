# Bài 13 — Argo CD và GitOps

> **Bạn sẽ hiểu:** vì sao cluster tự kéo cấu hình thay vì bạn đẩy, và vì sao rollback là `git revert`.
> **Cần trước:** [Bài 12](/04-gitops-bao-mat/lesson-12-helm) · **Thời gian:** 45 phút · **Trạng thái:** 🧭 tự dựng

## Vì sao

Câu audit hay gặp: "ai đổi replicas của payment service lúc 2 giờ sáng?" Với `kubectl apply` tay, câu trả lời nằm trong lịch sử shell của ai đó — nếu còn. Với GitOps, câu trả lời là một commit: có tác giả, có diff, có review.

GitOps đảo chiều dòng chảy. Không phải CI đẩy (`kubectl apply`) vào cluster; mà Argo CD trong cluster **kéo** trạng thái mong muốn từ git và liên tục so với thực tế. Git là nguồn sự thật duy nhất; cluster là bản sao, lệch thì bị kéo về.

Hệ quả một: **không ai `kubectl apply` tay**. Apply tay thì Argo thấy lệch và, với self-heal, xoá thay đổi của bạn. Không phải Argo khó tính — nó đang bảo vệ nguồn sự thật.

Hệ quả hai: **rollback là `git revert`**. Lệnh `argocd app rollback` có tồn tại, nhưng dùng nó là tạo ra cluster khác git; lần sync sau Argo kéo bản sai quay lại. Revert commit thì git và cluster cùng lùi, và lần deploy xấu vẫn nằm trong lịch sử để điều tra.

Với nhiều môi trường, đừng viết tay từng `Application`. `ApplicationSet` sinh chúng từ một template và một danh sách. Thêm môi trường = thêm một dòng.

## Hình dung

```text
  bạn                git                 cluster
   │                  │                     │
   ├─ commit ────────►│                     │
   │                  │◄──── kéo, 3 phút ───┤ Argo CD
   │                  │──── mong muốn ─────►│ apply
   │                  │◄──── thực tế ───────┤ so sánh
   │                  │                     │
   └─ git revert ────►│──── lùi ───────────►│ quay lại
```

Argo poll định kỳ, thấy lệch thì sync. Đó là lý do apply tay vô nghĩa: thay đổi của bạn sống vài phút.

## Làm

**1. Cài Argo CD** vào cluster k3s của Bài 08:

```bash
kubectl create namespace argocd
kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
```

**2. Tạo `deploy/argocd/applicationset.yaml`** — một template, ba môi trường:

```yaml
apiVersion: argoproj.io/v1alpha1
kind: ApplicationSet
metadata: {name: banking, namespace: argocd}
spec:
  generators:
    - list:
        elements:
          - {env: dev}
          - {env: staging}
          - {env: prod}
  template:
    metadata: {name: 'gateway-{{env}}'}
    spec:
      project: default
      source:
        repoURL: https://github.com/DooxFonggg/core-banking-labs
        path: deploy/helm/app
        helm: {releaseName: gateway, valueFiles: ['values-gateway-{{env}}.yaml']}
      destination: {server: https://kubernetes.default.svc, namespace: 'banking-{{env}}'}
      syncPolicy: {automated: {prune: true, selfHeal: true}, syncOptions: [CreateNamespace=true]}
```

**3. Bài tập.** Sửa `image.tag` trong `values-gateway-dev.yaml`, commit, push. Theo dõi bằng `kubectl -n argocd get applications -w`. Rồi `git revert` đúng commit đó, push, theo dõi tiếp.

## Phải thấy

Kỳ vọng của bài tập:

- `kubectl -n argocd get applications` liệt kê ba app: `gateway-dev`, `gateway-staging`, `gateway-prod`.
- Sau commit, cột SYNC STATUS đổi `OutOfSync` → `Synced`. Bấm Refresh trong UI để không phải chờ hết chu kỳ poll.
- `kubectl -n banking-dev get deploy gateway -o jsonpath='{.spec.template.spec.containers[0].image}'` trả về tag bạn vừa commit.
- Sau `git revert`, tag cũ trở lại mà bạn không chạy lệnh `kubectl` nào.

## Hiện trạng repo

`deploy/argocd/` chỉ có `.gitkeep`. ApplicationSet trên là file bạn tự tạo; `deploy/helm/app` là chart của Bài 12.

## Tự kiểm

1. Vì sao `kubectl apply` tay bị Argo xoá, và điều đó bảo vệ cái gì?
2. Rollback bằng `argocd app rollback` hỏng ở đâu sau lần sync kế tiếp?
3. Thêm môi trường `uat` cần sửa mấy file, và sửa chỗ nào?
