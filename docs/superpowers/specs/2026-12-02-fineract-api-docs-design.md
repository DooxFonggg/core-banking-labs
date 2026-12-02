# Tài liệu hướng dẫn toàn bộ API Fineract — Design

> Hướng A (chuẩn hoá) đã được chọn trong hội thoại 2026-12-02. Số liệu dưới đây đo trên stack đang chạy và **tái lập được** bằng `docs/api/tools/gen_index.py`.

## 1. Vì sao

Người đọc hiện có 3 tài liệu (`01-business-domain`, `02-fineract-local-setup`, `03-web-app-vi`) phủ đúng 12 API của `core-flow.sh` — khoảng **1,2%** bề mặt API. Họ muốn, trong **một** bộ tài liệu:

1. hiểu **luồng backend**: API nào gọi sau API nào, đòi điều kiện gì;
2. hiểu **frontend**: bấm vào đâu trên UI thì sinh ra request đó;
3. hiểu **nghiệp vụ banking**: vì sao bước này tồn tại, nó ghi gì vào sổ cái.

Đầu ra là tài liệu đọc tuần tự được từ dễ đến khó, không phải danh mục endpoint tra cứu khô.

## 2. Mục tiêu

- Phủ **đủ 971 operation** của stack đang chạy (`/fineract-provider/fineract.json`, OpenAPI 3.0.3, 605 path, **154** tag) — mỗi operation xuất hiện **đúng một lần** trong phụ lục A, có method, path, tag, mục đích, chương, tầng.
- 657 endpoint thuộc 10 chương nghiệp vụ được viết thành mục riêng (180 mục đầy đủ, phần còn lại gọn).
- Mỗi mục có **response thật** chụp từ stack, không tự bịa.
- Mỗi luồng có **ảnh UI** chỉ đúng chỗ click, và **đường dẫn API ↔ route Angular**.
- `docs/README.md` viết lại thành mục lục đầy đủ.

## 3. Không làm (non-goals)

- Không viết client SDK, không sinh code, không sửa Fineract.
- Không tài liệu hoá chi tiết 144 endpoint mirror `external-id`, 36 endpoint bulk Excel, 104 endpoint Working Capital — liệt kê + mô tả một dòng.
- Không dịch Swagger UI sang tiếng Việt.
- Không dựng stack mới; dùng `banking-fineract` / `banking-web-app` đang chạy.
- Không đụng `apps/` (gateway, fraud, notification, integration).

## 4. Anti-goals (làm xong vẫn tính là thất bại nếu)

- Response trong tài liệu không phải output thật của lần chạy được ghi lại trên stack này.
- Endpoint có trong Swagger mà không có trong phụ lục A.
- Ảnh chụp màn hình không khớp bước mô tả (ảnh trang khác, hoặc ảnh cũ trước khi có dữ liệu).
- Một mục API không nói được "ai gọi nó" (UI, script, hay chỉ dùng khi tích hợp).

## 5. Ràng buộc thật của stack

| Hạng mục | Giá trị |
| :--- | :--- |
| API base | `https://localhost:8444/fineract-provider/api/v1` |
| Auth | Basic `mifos:password` |
| Tenant header | `Fineract-Platform-TenantId: default` |
| UI | `http://localhost:4200`, tiếng Việt (`vi-VI`), `mifos` / `password` |
| Ngày | `dateFormat=dd MMMM yyyy`, `locale=en` — Fineract **từ chối** `locale=en-US` / `vi-VI` (400); chỉ nhận mã trần `en`, `vi`, `fr`… |
| Bút toán | chỉ sinh khi product `accountingRule=2/3/4` và mapping GL đủ |
| Swagger | `/fineract-provider/swagger-ui/index.html`, spec ở `/fineract-provider/fineract.json` |
| Fineract image | `apache/fineract:develop`, digest `sha256:3c7d945e…` — **tag động**, sẽ trôi |

Đo được, dùng làm dữ liệu thiết kế:

- 971 operation; 843 có `summary`; **0** có `example` → mọi response phải tự chụp.
- `POST /clients` chỉ khai `responses: {200}`, không có schema lỗi → envelope lỗi phải mô tả từ lần chạy thật.
- Entity đã tạo **không xoá được** (`DELETE /clients/41` → 403 "not in Pending state") → dataset chỉ sạch nếu bắt đầu từ volume rỗng.
- `web-app` image `dohoangphong/mifosx-web-app-vi:1.14` được build từ cây nguồn local `D:/learn very/core-banking-roadmap/web-app` (không có RepoDigests), cây đó đang dirty.

## 6. Phương án đã cân nhắc

| | A. Chuẩn hoá (đã chọn) | B. Mỗi endpoint một mục |
| :--- | :--- | :--- |
| Phủ | 657 mục (180 đầy đủ) + 314 mục gộp/liệt kê | 971 mục đầy đủ |
| Độ dài | ~7.000–9.000 dòng | ~30.000+ dòng |
| Điểm mạnh | đọc hiểu được; mirror `external-id` không lặp vô nghĩa | đầy đủ từng chữ |
| Điểm yếu | người đọc phải nhảy sang phụ lục A khi cần mirror | 314/971 mục gần như trùng nhau; không ai đọc |

Chọn **A**. Mục tiêu là *hiểu luồng*, không phải *tra từng path*. Mirror `external-id` có cùng semantics với bản theo id — viết lại lần hai là nhân bản văn bản, không thêm hiểu biết.

## 7. Phân tầng (một tầng duy nhất cho mỗi op)

| Tầng | Số op | Cách viết |
| :--- | ---: | :--- |
| T1 — lifecycle cốt lõi | ~180 | 6 khối đầy đủ (§9) |
| T2 — phần còn lại của lõi | ~477 | 3 khối gọn: mục đích, `curl`, response 1 dòng |
| T2-template — `GET …/template` | 71 | một khối "schema của form" mỗi chương: field nào UI dùng để dựng form |
| T3-mirror — `…/external-id/…` | 144 | một dòng trong chương + bảng nhóm |
| T3-bulk — `uploadtemplate`/`downloadtemplate` | 36 | một mục "bulk Excel" mỗi chương |
| T3-internal — `/v1/internal/*` + untagged | 63 | chương 09/10, mỗi nhóm một mục |
| T3-WC — tag `Working Capital …` | 104 | gộp trong chương 10, mỗi tag một mục |

Tổng: `180 + 477 + 71 + 144 + 36 + 63 + 104 = 1075` > 971 vì T1/T2 là ước lượng chia từ nhóm **657** op còn lại sau khi trừ mirror/bulk/internal: `657 + 71 + 144 + 36 + 63 = 971` ✓. Con số chính xác của T1 chốt trong `tiers.json`, không chốt trong văn xuôi.

Thứ tự ưu tiên khi một op rơi vào nhiều nhóm: `external-id` → `bulk` → `internal` → `template` → T1/T2. Vì vậy 43 op vừa Working Capital vừa mirror được tính **một** lần (T3-mirror), và 9 op `/template` có mirror cũng chỉ tính một lần.

## 8. Bản đồ chương

Đếm thật, tổng = **971**:

| # | File | Ops | Nội dung | Ảnh |
| :-: | :--- | ---: | :--- | ---: |
| 00 | `00-conventions.md` | — | auth, tenant header, phân trang, `dateFormat`/`locale`, envelope lỗi, status code, cách đọc | 1 |
| 01 | `01-auth-identity.md` | 29 | `POST /authentication`, `/userdetails`, users, roles, permissions, 2FA, mật khẩu | 4 |
| 02 | `02-organization.md` | 92 | offices (cây chi nhánh), staff, holidays, working days, currency, codes, payment types, global config, business date, scheduler, cache | 6 |
| 03 | `03-clients.md` | 78 | vòng đời client, KYC, address, family, notes, documents, collateral, search | 7 |
| 04 | `04-groups-centers.md` | 40 | groups, centers, meetings, calendar, collection sheet | 4 |
| 05 | `05-products.md` | 72 | loan/savings/FD/RD product, charge definition, tax, product mix, floating rate, interest chart | 7 |
| 06 | `06-savings-deposits.md` | 104 | submit→approve→activate→deposit→withdraw→close, savings charges, FD/RD, share, transfer, standing instruction | 9 |
| 07 | `07-loans.md` | 161 | schedule, approve, disburse, repayment, loan charges, guarantor, collateral, reschedule, write-off, payoff | 10 |
| 08 | `08-accounting.md` | 49 | GL, journal, accounting rule, provisioning, closure, accrual | 6 |
| 09 | `09-operations.md` | 163 | teller, reports, batch, hooks, data table, notification, SMS/email, audit, COB, maker-checker, survey | 6 |
| 10 | `10-advanced.md` | 183 | working capital loan (104), external asset owner, credit bureau, delinquency, interop, OIDC, score card | 3 |
| 11 | `11-capstone.md` | — | một ngày của ngân hàng: chạy xuyên 10 chương, đối chiếu sổ cái cuối ngày | 3 |
| A | `appendix-a-endpoint-index.md` | 971 | index sinh tự động: `#`, method, path, tag, summary, chương, tầng, chạy được trên lab | 0 |
| B | `appendix-b-ui-api-map.md` | — | 380 route Angular → component → chuỗi API | 0 |
| C | `appendix-c-gl-mapping.md` | — | activity → GL account → bút toán Dr/Cr | 0 |

### 8.1 Tag → chương (nguồn sự thật cho `tiers.json`)

Toàn bộ **154** tag được gán đúng một chương; tag không nằm trong danh sách dưới đây mặc định về chương 10.

| Chương | Tag |
| :-: | :--- |
| 01 | Authentication HTTP Basic, Fetch authenticated user details, Users, Roles, Permissions, Password preferences, Password Management, Two Factor |
| 02 | Offices, Staff, Holidays, Working days, Currency, Global Configuration, Codes, Code Values, Payment Type, Funds, Account number format, Business Date Management, Scheduler, SCHEDULER JOB, Cache, Instance Mode, Entity Field Configuration, Fineract Entity, Business Step Configuration, Inline Job |
| 03 | Client, Clients Address, Client Charges, Client Collateral Management, Client Family Member, Client Identifier, Client Transaction, Documents, Notes, Search API, ClientSearchV2, Collateral Management |
| 04 | Groups, Centers, GroupsV2, CentersV2, Groups Level, Meetings, Calendar, Collection Sheet |
| 05 | Loan Products, Loan Products Details, Products, Savings Product, Fixed Deposit Product, Recurring Deposit Product, Charges, Product Mix, Tax Components, Tax Group, Floating Rates, Interest Rate Chart, Interest Rate Slab (A.K.A interest bands), Rate |
| 06 | Savings Account, Savings Account Transactions, Savings Charges, Fixed Deposit Account, Fixed Deposit Account Transactions, Recurring Deposit Account, Recurring Deposit Account Transactions, Share Account, Account Transfers, Standing Instructions, Standing Instructions History, Deposit Account On Hold Fund Transactions, FixedDepositAccountsV2, RecurringDepositAccountsV2, Self Dividend |
| 07 | Loans, Loan Transactions, Loan Charges, Guarantors, Reschedule Loans, Loan Rescheduling, Progressive Loan, Bulk Loans, Loan Account Lock, Loan Disbursement Details, Payoff Schedule Preview, LoansPointInTime, Loan Collateral, Loan Collateral Management, Loan Capitalized Income, Loan Interest Pause, Loan Buy Down Fees, Loan Originators, repayment with post dated checks, Loan COB Catch Up |
| 08 | General Ledger Account, Journal Entries, Accounting Rules, Accounting Closure, Provisioning Criteria, Provisioning Entries, Provisioning Category, Mapping Financial Activities to Accounts, Periodic Accrual Accounting |
| 09 | Teller Cash Management, Reports, Run Reports, Report Mailing Jobs, List Report Mailing Job History, Audits, AuditsV2, Batch API, Bulk Import, Hooks, External event configuration, External Services, Notification, SMS, Data Tables, Entity Data Table, Survey, Spm-Surveys, SPM API - LookUp Table, Maker Checker (or 4-eye) functionality, AdhocQuery Api, templates, Internal COB |
| 10 | mọi tag `Working Capital*`, External Asset Owners, External Asset Owner Loan Product Attributes, Credit Bureau Configuration, Credit Bureau Integration, Delinquency Range and Buckets Management, Tenant OIDC Configuration, Inter Operation, Likelihood, Poverty Line, Score Card |

## 9. Mẫu một mục T1 (6 khối, cố định thứ tự)

````markdown
### POST /clients

**Nghiệp vụ.** Tạo hồ sơ khách hàng. Chưa có client thì không mở được tài khoản.

**Điều kiện.** Đã có office (ch.02). `legalFormId` quyết định field bắt buộc.

```bash
curl -k -s -u mifos:password \
  -H "Fineract-Platform-TenantId: default" \
  -H "Content-Type: application/json" \
  -d '{"officeId":1,"firstname":"Lab","lastname":"Customer A","active":true,"legalFormId":1}' \
  https://localhost:8444/fineract-provider/api/v1/clients
```

**Request.** bảng field: tên, kiểu, bắt buộc, ghi chú

**Response thật.** ```json + bảng field đáng chú ý (`resourceId` là clientId)

**Ghi gì.** `m_client` 1 dòng, `m_client_non_person` (nếu `legalFormId=1`)…

**UI.** `Khách hàng → Tạo khách hàng` → `#/clients/create` → ảnh `images/ui/03-clients-create.webp`
````

T2 rút còn: mục đích 1 câu → `curl` → response 1 dòng. T3 chỉ một dòng bảng.

## 10. Chính sách ảnh

- **Swagger UI**: 1 ảnh/chương, chụp nhóm tag của chương đang mở. Không chụp 971 panel giống hệt nhau.
- **UI**: chụp sau khi dataset sạch đã seed. Mỗi luồng: trang danh sách → form đã điền → kết quả.
- **Chương 10 không có màn hình UI** (không module working-capital / credit-bureau / OIDC / interop / SPM trong `web-app/src/app`): chỉ ảnh Swagger + bảng "API ↔ DB", không có khối UI. Appendix B chỉ phủ 380 route có thật.
- Định dạng `.webp`, rộng 820, `docs/api/images/{swagger,ui}/`.
- Chụp bằng CDP (Chrome headless `--ignore-certificate-errors`), **không** dùng relay trình duyệt của người dùng.
- Mỗi ảnh có một entry trong `tools/shots.py` → chụp lại được.

## 11. Harness

| File | Việc |
| :--- | :--- |
| `docs/api/tools/gen_index.py` | đọc `raw/fineract.json` + `tiers.json` → sinh `appendix-a-endpoint-index.md`; **exit 1** nếu số dòng ≠ 971, có op trùng/thiếu, hoặc có op không gán được chương |
| `docs/api/tools/capture.py` | chạy `tools/scenarios/<chương>.json`, lưu `docs/api/raw/<chương>/<NN>-<slug>.json`, in khối Markdown để dán vào tài liệu |
| `docs/api/tools/shots.py` | CDP: login → goto route → chờ selector → click → screenshot → `.webp` |
| `docs/api/tools/fetch_spec.sh` | tải `fineract.json` + ảnh Swagger → `docs/api/raw/fineract.json`, để index tái lập được khi stack tắt |

`tiers.json` là nguồn sự thật duy nhất cho phân tầng; nó sinh ra từ §8.1 và được `gen_index.py` đối chiếu với spec.

## 12. Cấu trúc file

```text
docs/
  README.md                 ← viết lại: mục lục toàn bộ tài liệu
  api/
    README.md               ← cách đọc, thứ tự chương, legend tầng
    00-conventions.md … 11-capstone.md
    appendix-a-endpoint-index.md
    appendix-b-ui-api-map.md
    appendix-c-gl-mapping.md
    images/{swagger,ui}/
    raw/{fineract.json,<chương>/*.json}
    tools/{gen_index.py,capture.py,shots.py,fetch_spec.sh,tiers.json,scenarios/}
```

3 tài liệu cũ giữ nguyên vị trí; `docs/README.md` viết lại, và `02` thêm link chéo sang chương tương ứng.

## 13. Định nghĩa "chạy lại được"

Nhiều endpoint là thao tác một lần (`approve`, `disburse`, `close`, `delete`, maker-checker, đổi business date, pause scheduler) — lần hai trả 400/403. Vì vậy:

- **Capture chạy một lượt** trên dataset sạch, theo thứ tự chương. Mỗi bước ghi lại **output thật**, kể cả lỗi.
- **Tái lập** = chạy `core-reset` → `core-flow` → `capture.py` lại từ đầu, ra cùng hình dạng response (id và timestamp sẽ khác).
- **Kiểm tra tự động** (`capture.py --verify`) chỉ chạy trên các endpoint **đọc** (GET không tham số bắt buộc): assert HTTP 200 + có key kỳ vọng. Endpoint ghi không nằm trong `--verify`.
- Chương 09 được phép đổi cấu hình (global config, business date, scheduler) — vì vậy chương 09 **chạy cuối**, sau 01–08 và trước 10.

## 14. Endpoint không thể thành công trên stack này

SMS, Notification, Hooks, External Services, Credit Bureau Integration, Inter Operation, OIDC, Run Reports, COB cần provider/URL ngoài hoặc chạy dài. Quy ước:

- Vẫn có mục, nhưng khối "Response thật" là **lỗi thật** (4xx/5xx) kèm câu "cần cấu hình X để chạy".
- Phụ lục A có cột `lab` = `ok` / `cần cấu hình` / `không chạy`.
- Anti-goal §4 vì thế đọc là "output thật", không phải "output thành công".

## 15. Quyết định của tôi (không phải điều người dùng đã đồng ý)

1. **Vá `registerLocaleData(localeVI)`** trong `web-app/src/app/web-app.component.ts`. `Dates.formatDate` tạo `new DatePipe('vi')`; locale `vi` chưa đăng ký → `NG02100` → `#/accounting/journal-entries` trắng hoàn toàn, không chụp được ảnh chương 08. Vá 2 dòng, phải build lại Angular một lần.
2. **Không** sửa `locale=vi-VI` → 400: chỉ xảy ra khi người dùng tự đổi sang ngôn ngữ có mã vùng; ghi một dòng trong `00-conventions.md` và bảng bẫy.
3. Ảnh Swagger chụp theo chương, không theo endpoint.
4. Tài liệu viết tiếng Việt, giữ thuật ngữ tiếng Anh của API/DB.
5. **Pin digest Fineract trong tài liệu** (không đổi `.env`): `00-conventions.md` ghi "đo trên `apache/fineract:develop` @ `sha256:3c7d945e…`", và commit `raw/fineract.json`.
6. **Một tầng duy nhất mỗi op** theo thứ tự ưu tiên §7 — không op nào bị đếm hai lần.
7. **Dataset: reset một lần** (người dùng chọn 2026-12-02) — `make core-reset` → `make core-flow` → capture. Không chụp trên DB đang có 41 client rác + client `41 "Probe Locale"` do builder-check tạo.
8. **Image UI: build + push `dohoangphong/mifosx-web-app-vi:1.15`** (người dùng chọn 2026-12-02) — `.env` và `.env.example` trỏ `1.15`; 2 dòng vá `registerLocaleData(localeVI)` commit vào cây `web-app` để build lại được.

## 16. Tiêu chí hoàn thành

- [ ] `python3 docs/api/tools/gen_index.py --check` → `971/971 indexed, 0 duplicate, 0 unassigned`.
- [ ] `python3 docs/api/tools/capture.py --verify` → exit 0 cho mọi endpoint đọc.
- [ ] Mọi ảnh trong tài liệu tồn tại đúng đường dẫn và có entry tương ứng trong `shots.py` (không ảnh mồ côi, không link chết).
- [ ] `docs/README.md` liệt kê đủ 12 chương + 3 phụ lục + 3 tài liệu cũ.
- [ ] Mỗi chương 01–09 có: mục lục nội bộ, sơ đồ luồng (mermaid), bảng "API ↔ UI ↔ DB"; chương 10 có "API ↔ DB".

## 17. Điều còn để người lập kế hoạch quyết

- Thứ tự task: 00 → harness → A → 01…10 → 11 → B → C. Harness trước để chương nào xong là có ảnh/response ngay.
- Chia task: 1 task/chương; chương 07 (130 op) và 10 (183 op) tách 2 task.
- Ngưỡng T1 nằm trong `tiers.json`, không nằm trong văn xuôi.
