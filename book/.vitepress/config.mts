import { defineConfig } from 'vitepress'

const REPO = 'https://github.com/DooxFonggg/core-banking-labs'

export default defineConfig({
  lang: 'vi-VN',
  title: 'Core Banking DevOps',
  description:
    'Sách tiếng Việt: hiểu nghiệp vụ core banking và tự dựng một platform DevOps kiểu production quanh Apache Fineract.',
  base: '/core-banking-labs/',

  // Internal notes live beside the content; they are not book pages.
  srcExclude: ['**/README.md', '**/FACTS.md'],

  cleanUrls: true,
  lastUpdated: true,

  markdown: {
    languageAlias: { logql: 'text', promql: 'text', logfmt: 'text' }
  },

  ignoreDeadLinks: [/^https?:\/\/localhost/],

  themeConfig: {
    nav: [
      { text: 'Bắt đầu', link: '/00-bat-dau/danh-cho-ai' },
      { text: 'Lộ trình', link: '/#lộ-trình' },
      { text: 'Tra cứu API', link: '/phu-luc/b-tra-cuu-api' }
    ],

    sidebar: [
      {
        text: 'Phần 0 — Bắt đầu',
        items: [
          { text: 'Sách này dành cho ai', link: '/00-bat-dau/danh-cho-ai' },
          { text: 'Bản đồ repo', link: '/00-bat-dau/ban-do-repo' },
          { text: 'Chuẩn bị máy', link: '/00-bat-dau/chuan-bi-may' }
        ]
      },
      {
        text: 'Phần 1 — Nghiệp vụ lõi',
        items: [
          { text: '01. Core Banking khác CRUD ở đâu', link: '/01-nghiep-vu-loi/lesson-01-core-banking-vs-crud' },
          { text: '02. Sổ cái kép, GL và EOD', link: '/01-nghiep-vu-loi/lesson-02-ledger-gl-eod' },
          { text: '03. Chạy Fineract + Postgres + UI', link: '/01-nghiep-vu-loi/lesson-03-chay-fineract' }
        ]
      },
      {
        text: 'Phần 2 — Giao dịch và sự kiện',
        items: [
          { text: '04. Chuyển tiền: atomicity, idempotency', link: '/02-giao-dich-su-kien/lesson-04-chuyen-tien-idempotency' },
          { text: '05. API Gateway và Integration Layer', link: '/02-giao-dich-su-kien/lesson-05-gateway-integration' },
          { text: '06. Kafka và Outbox pattern', link: '/02-giao-dich-su-kien/lesson-06-kafka-outbox' },
          { text: '07. Kafka chịu lỗi: retry, DLQ', link: '/02-giao-dich-su-kien/lesson-07-kafka-chiu-loi' }
        ]
      },
      {
        text: 'Phần 3 — Kubernetes',
        items: [
          { text: '08. Đưa stack lên k3s', link: '/03-kubernetes/lesson-08-len-k3s' },
          { text: '09. Resources, probe, HPA, PDB', link: '/03-kubernetes/lesson-09-resource-probe-hpa' },
          { text: '10. Tách đọc, ghi và batch EOD', link: '/03-kubernetes/lesson-10-topology-doc-ghi-batch' }
        ]
      },
      {
        text: 'Phần 4 — GitOps và bảo mật',
        items: [
          { text: '11. GitLab CI: test, scan, build', link: '/04-gitops-bao-mat/lesson-11-gitlab-ci' },
          { text: '12. Helm: một chart, ba môi trường', link: '/04-gitops-bao-mat/lesson-12-helm' },
          { text: '13. Argo CD và GitOps', link: '/04-gitops-bao-mat/lesson-13-argocd' },
          { text: '14. Security hardening', link: '/04-gitops-bao-mat/lesson-14-security-hardening' }
        ]
      },
      {
        text: 'Phần 5 — Observability và DR',
        items: [
          { text: '15. Metrics và logs', link: '/05-observability-dr/lesson-15-metrics-logs' },
          { text: '16. Tracing với OpenTelemetry', link: '/05-observability-dr/lesson-16-tracing' },
          { text: '17. Disaster recovery và runbook', link: '/05-observability-dr/lesson-17-dr-runbook' }
        ]
      },
      {
        text: 'Phần 6 — Vận hành nâng cao',
        items: [
          { text: '18. Đối soát và xử lý lệch', link: '/06-van-hanh-nang-cao/lesson-18-doi-soat' },
          { text: '19. Cutover zero-downtime', link: '/06-van-hanh-nang-cao/lesson-19-cutover' },
          { text: '20. Benchmark TPS và demo', link: '/06-van-hanh-nang-cao/lesson-20-benchmark' }
        ]
      },
      {
        text: 'Phụ lục',
        items: [
          { text: 'A. Thuật ngữ', link: '/phu-luc/a-thuat-ngu' },
          { text: 'B. Tra cứu API Fineract', link: '/phu-luc/b-tra-cuu-api' },
          { text: 'C. Lệnh hay dùng', link: '/phu-luc/c-lenh-hay-dung' }
        ]
      }
    ],

    outline: { level: [2, 3], label: 'Trong bài này' },

    docFooter: { prev: 'Bài trước', next: 'Bài sau' },

    editLink: {
      pattern: `${REPO}/edit/main/book/:path`,
      text: 'Sửa trang này trên GitHub'
    },

    lastUpdated: {
      text: 'Cập nhật',
      formatOptions: { dateStyle: 'short' }
    },

    search: {
      provider: 'local',
      options: {
        translations: {
          button: {
            buttonText: 'Tìm trong sách',
            buttonAriaLabel: 'Tìm trong sách'
          },
          modal: {
            noResultsText: 'Không tìm thấy',
            resetButtonTitle: 'Xoá',
            footer: {
              selectText: 'chọn',
              navigateText: 'di chuyển',
              closeText: 'đóng'
            }
          }
        }
      }
    },

    socialLinks: [{ icon: 'github', link: REPO }],

    footer: {
      message: 'Dùng cho mục đích học tập — không phải hệ thống production.',
      copyright: 'Core Banking DevOps Lab'
    }
  }
})
