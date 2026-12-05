# Bài 14 — Security hardening

> **Bạn sẽ hiểu:** sáu lớp phòng thủ tối thiểu của một core banking trên Kubernetes, và cách chứng minh từng lớp có tác dụng.
> **Cần trước:** [Bài 13](/04-gitops-bao-mat/lesson-13-argocd) · **Thời gian:** 50 phút · **Trạng thái:** 🧭 tự dựng

## Vì sao

Không có một nút "bảo mật". Có sáu lớp, mỗi lớp chặn một kiểu thất bại khác nhau. Bỏ một lớp không làm hệ thống sập ngay — nó chỉ làm một sự cố trở nên không cứu được.

Điểm chung: mỗi lớp phải **kiểm được bằng một lệnh**. "Chúng tôi có TLS" không phải bằng chứng; `openssl s_client` trả về certificate hợp lệ mới là. Không kiểm được thì bạn không biết lớp đó còn đó hay không — và sau ba tháng refactor, thường là không còn.

## Hình dung

| Lớp | Vì sao | Kiểm bằng gì |
| :--- | :--- | :--- |
| TLS mọi nơi, kể cả trong cluster | ai chiếm được một pod sẽ sniff được traffic nội bộ | `openssl s_client -connect postgres:5432` thấy cert, không thấy plaintext |
| Secret ngoài image và git | image ai cũng pull được, git ai cũng clone được | `git grep -i password` không ra gì; secret chỉ có trong cluster sau khi controller giải mã |
| Container non-root + readOnlyRootFilesystem | chạy root thì một lỗi RCE thành root trong container | `kubectl exec deploy/gateway -- id` trả `uid=10001`; `touch /tmp/x` bị từ chối |
| NetworkPolicy default-deny | mặc định K8s cho mọi pod nói chuyện với mọi pod | `kubectl exec` sang pod khác timeout |
| RBAC least privilege | pod bị chiếm thì quyền của service account là quyền kẻ tấn công có | `kubectl auth can-i --list --as=system:serviceaccount:banking-dev:gateway` chỉ vài dòng |
| Audit log | không có log thì không biết ai đã làm gì, lúc nào | log ghi `user`, `verb`, `resource` cho mỗi request |

Sáu lớp này không thay thế nhau. TLS không cứu bạn khi secret nằm trong image; NetworkPolicy không cứu bạn khi container chạy root. Kẻ tấn công chỉ cần một lớp hỏng.

## Làm

**1. Bật default-deny cho namespace `banking-dev`:**

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata: {name: default-deny, namespace: banking-dev}
spec:
  podSelector: {}
  policyTypes: [Ingress, Egress]
```

**2. Chứng minh nó có tác dụng:**

```bash
kubectl -n banking-dev exec deploy/gateway -- curl -m 3 http://fraud-service
```

DNS cũng chết theo: egress bị chặn thì pod không resolve được tên, và mọi thứ đổ cùng lúc. Mở cổng 53 cho `kube-dns` trước — đó là hạ tầng, không phải luồng nghiệp vụ.

**3. Mở đúng một luồng** — gateway gọi postgres, không mở gì khác:

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata: {name: allow-gateway-to-db, namespace: banking-dev}
spec:
  podSelector: {matchLabels: {app: postgres}}
  ingress:
    - from: [{podSelector: {matchLabels: {app: gateway}}}]
      ports: [{port: 5432}]
```

## Phải thấy

Kỳ vọng của bài tập:

- Trước khi bật: `curl` giữa hai pod trả lời ngay.
- Sau default-deny: `curl` **timeout**, không phải `connection refused`. Timeout nghĩa là gói bị drop — policy đang chặn thật.
- Sau khi mở luồng: gateway → postgres:5432 thông; gateway → fraud vẫn timeout. Đúng một luồng, không hơn.
- DNS: nếu quên mở cổng 53, lỗi là `could not resolve host`, không phải timeout. Phân biệt được hai lỗi này là phân biệt được "chặn đúng" và "chặn quá tay".

## Hiện trạng repo

`platform/` và `deploy/` chỉ có `.gitkeep`. Manifest trên là bài tập — đặt trong `deploy/` và để Argo CD của Bài 13 sync, đừng `kubectl apply` tay.

## Tự kiểm

1. Vì sao default-deny làm hỏng DNS, và lỗi trông khác timeout thế nào?
2. `readOnlyRootFilesystem` làm ứng dụng ghi log ra file hỏng — sửa ở đâu, và vì sao không được tắt cờ đó?
3. Vì sao secret trong git vẫn là lỗi dù repo private?
