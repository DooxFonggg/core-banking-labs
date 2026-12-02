# Tài liệu toàn bộ API Fineract — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Viết bộ tài liệu `docs/api/` phủ đủ 971 operation của Fineract, mỗi luồng có `curl`, response thật, ảnh UI và bảng API ↔ UI ↔ DB.

**Architecture:** Ba script làm việc thay tay: `gen_index.py` sinh phụ lục A từ `fineract.json` (đảm bảo đủ 971), `capture.py` chạy kịch bản và ghi response thật, `shots.py` lái Chrome qua CDP để chụp ảnh. Mỗi chương là một file Markdown độc lập, dán output của hai script trên.

**Tech Stack:** Python 3 (stdlib: `urllib`, `json`, `subprocess`), Chrome headless qua CDP (WebSocket thuần), Bash, Markdown, webp.

**Spec:** `docs/superpowers/specs/2026-12-02-fineract-api-docs-design.md`

## Global Constraints

- API: `https://localhost:8444/fineract-provider/api/v1`, Basic `mifos:password`, header `Fineract-Platform-TenantId: default`.
- UI: `http://localhost:4200`, tiếng Việt, `mifos` / `password`. Cert tự ký → mọi lời gọi phải bỏ qua verify.
- Ngày: `dateFormat=dd MMMM yyyy`; `locale` chỉ nhận mã trần (`en`, `vi`, `fr`) — `en-US`/`vi-VI` trả 400.
- Mọi `curl` trong tài liệu dùng `-k` và đúng `API_BASE` ở trên; không dùng `localhost:8443`.
- Ảnh: `.webp`, rộng 820, `docs/api/images/{swagger,ui}/<slug>.webp`.
- Tài liệu tiếng Việt; giữ nguyên tên field/API/DB tiếng Anh.
- Tổng operation phải đúng **971**; chương: 01=29, 02=92, 03=78, 04=40, 05=72, 06=104, 07=161, 08=49, 09=163, 10=183.
- Không sửa Fineract, không đụng `apps/`.
- Mọi lệnh chạy từ `D:/learn very/core-banking-roadmap/core-banking-devops-lab`.

## Review Focus

- `capture.py` chạy endpoint ghi hai lần → 400/403; kịch bản phải đánh dấu `once` và `capture.py` phải bỏ qua bước đã có file raw, không chạy lại.
- Chương 09 đổi global config / business date / scheduler → chạy **sau** 01–08; nếu chạy trước, các chương khác sẽ hỏng kết quả.
- Trang `#/accounting/journal-entries` ném `NG02100` nếu locale `vi` chưa đăng ký → ảnh chương 08 sẽ là trang trắng; Task 2 phải xong trước mọi ảnh.
- Fineract `develop` là tag động: nếu `docker compose pull` chạy giữa chừng, spec và response lệch nhau; mọi task đọc `docs/api/raw/fineract.json` đã commit, không đọc lại từ mạng.
- `gen_index.py` phải gán chương cho **cả** 50 op untagged; nếu để rơi, `--check` báo `0 unassigned` sai hoặc crash.

---

### Task 1: Reset dataset và seed sạch

**Files:**
- Không tạo file. Chỉ chạy lệnh và ghi lại ID seed vào `docs/api/raw/seed.json`.

**Interfaces:**
- Produces: `docs/api/raw/seed.json` — `{"clientA": 41, "clientB": 42, "savings": 14, "loan": 8, "glAccounts": {...}}`, dùng làm input cho mọi kịch bản capture ở task sau.

- [ ] **Step 1: Xoá volume và dựng lại**

```bash
bash infra/scripts/core-down.sh -v
bash infra/scripts/core-up.sh
```

Expected: log kết thúc bằng 3 service `healthy`; lần đầu mất 10–25 phút vì Liquibase.

- [ ] **Step 2: Seed bằng luồng chuẩn**

```bash
bash infra/scripts/core-flow.sh
```

Expected: in ra `principalOutstanding=…`, `verdict: ok`.

- [ ] **Step 3: Ghi lại ID seed**

```bash
curl -k -s -u mifos:password -H "Fineract-Platform-TenantId: default" \
  "https://localhost:8444/fineract-provider/api/v1/clients?limit=5" \
  | python3 -c "import json,sys; d=json.load(sys.stdin); print(json.dumps([{'id':c['id'],'name':c['displayName']} for c in d['pageItems']], ensure_ascii=False))"
```

Ghi output vào `docs/api/raw/seed.json` với các key `clientA`, `clientB`. Lấy thêm `savingsaccounts?limit=1` và `loans?limit=1` cho `savings`/`loan`.

- [ ] **Step 4: Commit**

```bash
git add docs/api/raw/seed.json
git commit -m "docs(api): record seed ids from a clean dataset"
```

---

### Task 2: Vá locale web-app, build và push image 1.15

**Files:**
- Modify: `D:/learn very/core-banking-roadmap/web-app/src/app/web-app.component.ts` (thêm 2 dòng)
- Modify: `.env:46`, `.env.example:46` → `1.15`
- Modify: `core/fineract/docker-compose.yml` nếu image tag hard-code (kiểm tra trước)

**Interfaces:**
- Produces: image `dohoangphong/mifosx-web-app-vi:1.15` có mặt trên registry; `http://localhost:4200/#/accounting/journal-entries` render bảng thay vì trang trắng.

- [ ] **Step 1: Viết test thất bại (bằng tay, có ghi lại)**

Mở `http://localhost:4200/#/accounting/journal-entries` trên image 1.14 hiện tại, mở DevTools Console.

Expected: `ERROR Error: Uncaught (in promise): Error: NG02100` và vùng nội dung trắng.

- [ ] **Step 2: Vá**

```ts
import localeVI from '@angular/common/locales/vi';
// …cạnh các registerLocaleData khác
registerLocaleData(localeVI);
```

- [ ] **Step 3: Build image**

```bash
cd "D:/learn very/core-banking-roadmap/web-app"
docker build -f Dockerfile.vi -t dohoangphong/mifosx-web-app-vi:1.15 .
```

Expected: build xong, `docker images` có tag `1.15`.

- [ ] **Step 4: Trỏ compose sang 1.15 và dựng lại**

```bash
cd "D:/learn very/core-banking-roadmap/core-banking-devops-lab"
sed -i 's/mifosx-web-app-vi:1.14/mifosx-web-app-vi:1.15/' .env .env.example
docker compose -f core/fineract/docker-compose.yml --env-file .env up -d web-app
```

- [ ] **Step 5: Xác nhận trang không còn trắng**

Mở lại `#/accounting/journal-entries`. Expected: bảng hiện `1 – 49 of 49` (hoặc số dòng của dataset mới), không còn `NG02100` trong Console.

- [ ] **Step 6: Push**

```bash
docker login          # người dùng tự chạy, nhập tài khoản dohoangphong
docker push dohoangphong/mifosx-web-app-vi:1.15
```

Expected: `digest: sha256:…` in ra.

- [ ] **Step 7: Commit**

```bash
git add .env.example core/fineract/docker-compose.yml
git commit -m "chore(compose): web-app 1.15 with vi locale registered"
```

---

### Task 3: Harness — spec, tiers, index, link checker

**Files:**
- Create: `docs/api/tools/fetch_spec.sh`
- Create: `docs/api/tools/tiers.json`
- Create: `docs/api/tools/gen_index.py`
- Create: `docs/api/tools/check_docs.py`
- Create: `docs/api/raw/fineract.json` (tải về)
- Create: `docs/api/appendix-a-endpoint-index.md` (sinh ra)

**Interfaces:**
- Produces: `tiers.json` shape:
  ```json
  {"chapters": {"01": {"file": "01-auth-identity.md", "title": "…", "tags": ["…"], "t1": ["POST /v1/authentication"]}},
   "overrides": {"Loan Charges": "07"}, "priority": ["external-id", "bulk", "internal", "template"]}
  ```
- Produces: `gen_index.py --check` exit 0 in `971/971 indexed, 0 duplicate, 0 unassigned`.
- Produces: `check_docs.py` exit 0 khi mọi link tương đối và mọi `<img src>` trong `docs/api/*.md` trỏ tới file tồn tại.

- [ ] **Step 1: Viết test cho gen_index**

```python
# docs/api/tools/test_gen_index.py
import json, subprocess, sys, pathlib
ROOT = pathlib.Path(__file__).parent
def test_index_is_complete():
    out = subprocess.run([sys.executable, str(ROOT / "gen_index.py"), "--check"],
                         capture_output=True, text=True)
    assert out.returncode == 0, out.stdout + out.stderr
    assert "971/971" in out.stdout
```

- [ ] **Step 2: Chạy test để thấy nó fail**

Run: `python3 -m pytest docs/api/tools/test_gen_index.py -q`
Expected: FAIL `FileNotFoundError: gen_index.py`.

- [ ] **Step 3: Tải spec**

```bash
mkdir -p docs/api/{tools,raw,images/swagger,images/ui}
curl -k -s "https://localhost:8444/fineract-provider/fineract.json" -o docs/api/raw/fineract.json
python3 -c "import json;d=json.load(open('docs/api/raw/fineract.json'));print(len(d['paths']))"
```

Expected: `605`.

- [ ] **Step 4: Viết `tiers.json`**

Sinh từ bảng tag→chương của spec §8.1, cộng `overrides` cho `Loan Charges→07`, `Savings Charges→06`, `Guarantors→07`, và danh sách `t1` mỗi chương (liệt kê ở các task chương bên dưới). Script gán chương: `external-id` → chương của tag gốc; `Working Capital*` → `10`; untagged → `09`; còn lại theo tag.

- [ ] **Step 5: Viết `gen_index.py`**

Đọc `raw/fineract.json` + `tiers.json`, sinh bảng Markdown cột `#`, `Method`, `Path`, `Tag`, `Summary`, `Chương`, `Tầng`, `Lab`. `--check` in `<n>/971 indexed, <d> duplicate, <u> unassigned` và exit 1 nếu `n != 971` hoặc `d`/`u` khác 0. `Lab` = `ok` | `cần cấu hình` | `không chạy`, đọc từ `tiers.json.lab`.

- [ ] **Step 6: Chạy test để thấy nó pass**

Run: `python3 -m pytest docs/api/tools/test_gen_index.py -q`
Expected: PASS, và `python3 docs/api/tools/gen_index.py --check` in `971/971 indexed, 0 duplicate, 0 unassigned`.

- [ ] **Step 7: Viết `check_docs.py`**

Walk `docs/api/*.md` + `docs/README.md`: mọi link `[…](path)` tương đối và mọi `<img src>` phải resolve tới file tồn tại; in danh sách file thiếu và exit 1 nếu có.

- [ ] **Step 8: Chạy `check_docs.py`**

Run: `python3 docs/api/tools/check_docs.py`
Expected: exit 0 (chưa có file chương nào → chỉ kiểm `docs/README.md` hiện tại, phải pass).

- [ ] **Step 9: Commit**

```bash
git add docs/api/tools docs/api/raw/fineract.json docs/api/appendix-a-endpoint-index.md
git commit -m "docs(api): index 971 operations from the live spec"
```

---

### Task 4: Harness — capture, screenshots, chương 00

**Files:**
- Create: `docs/api/tools/capture.py`
- Create: `docs/api/tools/shots.py`
- Create: `docs/api/tools/scenarios/00.json`, `docs/api/tools/scenarios/00.shots.json`
- Create: `docs/api/00-conventions.md`
- Create: `docs/api/images/swagger/00-swagger-overview.webp`

**Interfaces:**
- Produces: `capture.py <chapter> [--verify]` — đọc `scenarios/<chapter>.json` (`[{"name","method","path","body","once":bool,"expect":200}]`), ghi `raw/<chapter>/<NN>-<name>.json` chứa `{"status":…,"body":…}`, in khối Markdown. `--verify` chỉ chạy entry `"verify": true` (endpoint đọc) và assert status + key.
- Produces: `shots.py <chapter>` — đọc `scenarios/<chapter>.shots.json` (`[{"out","url","click","waitFor","viewport"}]`), dùng CDP, ghi `images/ui/<out>.webp`.

- [ ] **Step 1: Viết test cho capture**

```python
# docs/api/tools/test_capture.py
import json, pathlib, subprocess, sys
def test_verify_readonly_endpoints():
    out = subprocess.run([sys.executable, "docs/api/tools/capture.py", "00", "--verify"],
                         capture_output=True, text=True)
    assert out.returncode == 0, out.stdout + out.stderr
def test_raw_files_written():
    files = list(pathlib.Path("docs/api/raw/00").glob("*.json"))
    assert len(files) >= 3
    assert json.loads(files[0].read_text())["status"] in (200, 400, 403, 404)
```

- [ ] **Step 2: Chạy test để thấy nó fail**

Run: `python3 -m pytest docs/api/tools/test_capture.py -q`
Expected: FAIL vì chưa có `capture.py`.

- [ ] **Step 3: Viết `capture.py`**

Dùng `urllib` + `ssl` bỏ verify (giống `smoke_web_app_ui.py`). Bỏ qua entry đã có file raw nếu `once: true`. In khối:

````markdown
```json
{…body, indent 2…}
```
````

- [ ] **Step 3b: Test `once` không chạy hai lần**

```python
# docs/api/tools/test_capture_once.py
import pathlib, subprocess, sys, time
def test_once_entries_are_not_rerun():
    path = pathlib.Path("docs/api/raw/00/01-userdetails.json")
    before = path.stat().st_mtime_ns
    time.sleep(1.1)
    subprocess.run([sys.executable, "docs/api/tools/capture.py", "00"], check=True)
    assert path.stat().st_mtime_ns == before, "once entry was executed twice"
```

Run: `python3 -m pytest docs/api/tools/test_capture_once.py -q` → PASS sau khi `capture.py 00` đã chạy ở Step 7.

- [ ] **Step 4: Viết `shots.py`**

Khởi động `chrome --headless=new --remote-debugging-port=<free> --ignore-certificate-errors --user-data-dir=<temp>`, nói chuyện CDP qua `websocket` thuần bằng `socket`+`base64` (không cần lib), thực hiện: login (`POST /authentication` qua trang), `Page.navigate`, chờ selector, click theo text, `Page.captureScreenshot`, lưu PNG rồi convert sang webp bằng `cwebp` nếu có, nếu không giữ PNG và ghi rõ trong README.

- [ ] **Step 5: Viết `scenarios/00.json`**

Entries: `GET /v1/authentication` (đã dùng POST), `GET /v1/userdetails`, `GET /v1/offices`, và một request sai để chụp envelope lỗi (`GET /v1/clients` không header tenant → 400).

- [ ] **Step 6: Viết `00-conventions.md`**

Mục: base URL, auth, tenant header, phân trang (`offset`/`limit`/`totalFilteredRecords`), ngày tháng (`dateFormat`/`locale`, bảng lỗi 400 khi dùng mã có vùng), envelope lỗi, bảng status code, legend tầng T1/T2/T3, cách đọc mỗi mục API, digest Fineract đã đo.

- [ ] **Step 7: Chạy và xác nhận**

```bash
python3 docs/api/tools/capture.py 00
python3 docs/api/tools/shots.py 00
python3 -m pytest docs/api/tools/test_capture.py -q
python3 docs/api/tools/check_docs.py
```

Expected: mọi lệnh exit 0; `docs/api/raw/00/` có ≥3 file; `images/swagger/00-swagger-overview.webp` tồn tại.

- [ ] **Step 8: Commit**

```bash
git add docs/api/tools docs/api/00-conventions.md docs/api/raw/00 docs/api/images
git commit -m "docs(api): capture and screenshot harness + conventions chapter"
```

---

### Task 5: Chương 01 — xác thực & danh tính (29 op)

**Files:**
- Create: `docs/api/01-auth-identity.md`
- Create: `docs/api/tools/scenarios/01.json`, `01.shots.json`
- Create: `docs/api/images/ui/01-*.webp` ×4

**Interfaces:**
- Consumes: `capture.py`, `shots.py`, `check_docs.py` từ Task 4.
- Produces: file chương có `### METHOD /path` cho đúng 29 op.

**T1 (6 khối đầy đủ):** `POST /v1/authentication`, `GET /v1/userdetails`, `GET /v1/users`, `POST /v1/users`, `GET /v1/roles`, `PUT /v1/roles/{roleId}/permissions`.
**T2:** 23 op còn lại (users CRUD, `pwd`, roles CRUD, permissions, twofactor ×4, passwordpreferences ×3, `password/forgot`).
**T3:** `GET /v1/users/template`, `uploadtemplate`, `downloadtemplate` (3 op) gộp một mục "bulk Excel người dùng".

- [ ] **Step 1: Viết `scenarios/01.json`**

Entry T1 + T2 với `once: true` cho POST/PUT/DELETE, `verify: true` cho GET. Body mẫu dùng mật khẩu `Password@123` và role `Lab Teller`.

- [ ] **Step 2: Chạy capture**

Run: `python3 docs/api/tools/capture.py 01`
Expected: `raw/01/` có 1 file mỗi entry; không entry nào trả 500.

- [ ] **Step 3: Viết `01.shots.json` và chụp**

Entries: `system/users-list` (`#/system/users`), `system/users-create` (`#/system/users/create`), `system/roles` (`#/system/roles-and-permissions`), `login-basic-auth`. Run: `python3 docs/api/tools/shots.py 01`.

- [ ] **Step 4: Viết `01-auth-identity.md`**

Mở đầu: sơ đồ mermaid `authentication → userdetails → phân quyền`; bảng "API ↔ UI ↔ DB" (`m_appuser`, `m_role`, `m_role_permission`, `m_permission`). Mỗi op T1 đúng 6 khối theo mẫu spec §9; T2 3 khối; T3 một bảng.

- [ ] **Step 5: Kiểm tra**

```bash
python3 docs/api/tools/capture.py 01 --verify
python3 docs/api/tools/check_docs.py
grep -c '^### ' docs/api/01-auth-identity.md
```

Expected: exit 0; `check_docs` không báo thiếu ảnh; số heading `###` ≥ 29.

- [ ] **Step 6: Commit**

```bash
git add docs/api/01-auth-identity.md docs/api/tools/scenarios/01*.json docs/api/raw/01 docs/api/images/ui/01-*.webp
git commit -m "docs(api): chapter 01 auth and identity"
```

---

### Task 6: Chương 02 — tổ chức & master data (92 op)

**Files:** `docs/api/02-organization.md`, `scenarios/02*.json`, `images/ui/02-*.webp` ×6.

**T1:** `GET /v1/offices`, `POST /v1/offices`, `GET /v1/offices/{officeId}`, `GET /v1/currencies`, `PUT /v1/currencies`, `GET /v1/codes`, `POST /v1/codes`, `GET /v1/paymenttypes`, `POST /v1/staff`, `GET /v1/holidays`, `POST /v1/holidays`, `GET /v1/configurations`, `PUT /v1/configurations/name/{configName}`, `GET /v1/businessdate`, `POST /v1/businessdate`, `GET /v1/jobs`.
**T2:** phần còn lại (account number format, entity mapping, funds, cache, instance-mode, working days, scheduler, jobs runhistory, inline job).
**T3:** `offices/external-id` ×2, `template/upload` ×4.

- [ ] **Step 1:** viết `scenarios/02.json` (T1 + T2).
- [ ] **Step 2:** `python3 docs/api/tools/capture.py 02` → exit 0.
- [ ] **Step 3:** `02.shots.json` + `shots.py 02`: `organization/offices` (`#/organization/offices`), `organization/offices-create`, `organization/currencies`, `system/codes` (`#/system/codes`), `system/global-config` (`#/system/global-configurations`), `system/scheduler` (`#/system/scheduler-jobs`).
- [ ] **Step 4:** viết chương: mermaid cây office + luồng "master data trước, giao dịch sau"; bảng "API ↔ UI ↔ DB" (`m_office`, `m_code`, `m_code_value`, `m_payment_type`, `m_staff`, `m_holiday`, `c_configuration`, `job`).
- [ ] **Step 5:** `capture.py 02 --verify` + `check_docs.py` + `grep -c '^### '` ≥ 92.
- [ ] **Step 6:** commit.

---

### Task 7: Chương 03 — khách hàng (78 op)

**Files:** `docs/api/03-clients.md`, `scenarios/03*.json`, `images/ui/03-*.webp` ×7.

**T1:** `GET /v1/clients`, `POST /v1/clients`, `GET /v1/clients/{clientId}`, `PUT /v1/clients/{clientId}`, `DELETE /v1/clients/{clientId}`, `POST /v1/clients/{clientId}` (command activate/close), `GET /v1/clients/{clientId}/accounts`, `GET /v1/clients/template`, `POST /v1/clients/{clientId}/identifiers`, `POST /v1/client/{clientid}/addresses`, `GET /v1/search`.
**T2:** client transactions, charges, family members, documents, notes, collateral, addresses còn lại.
**T3:** `clients/external-id` ×7, bulk ×3, `POST /v2/clients/search`.

- [ ] **Step 1:** `scenarios/03.json` — dùng `clientA`/`clientB` từ `raw/seed.json`, tạo thêm một client mới `Lab Docs Customer` để chụp vòng đời.
- [ ] **Step 2:** `capture.py 03` → exit 0.
- [ ] **Step 3:** `03.shots.json`: `clients/list` (`#/clients`), `clients/create` (`#/clients/create`), `clients/general` (`#/clients/{id}/general`), `clients/identities`, `clients/address`, `clients/notes`, `clients/search` (`#/search`).
- [ ] **Step 4:** viết chương: mermaid vòng đời `Pending → Active → Closed`; bảng trạng thái `m_client`; bảng "API ↔ UI ↔ DB".
- [ ] **Step 5:** verify + check_docs + `grep -c '^### '` ≥ 78.
- [ ] **Step 6:** commit.

---

### Task 8: Chương 04 — nhóm, trung tâm, thu tiền (40 op)

**Files:** `docs/api/04-groups-centers.md`, `scenarios/04*.json`, `images/ui/04-*.webp` ×4.

**T1:** `GET /v1/groups`, `POST /v1/groups`, `GET /v1/groups/{groupId}`, `POST /v1/groups/{groupId}` (activate/associate), `GET /v1/centers`, `POST /v1/centers`, `GET /v1/grouplevels`, `POST /v1/{entityType}/{entityId}/meetings`, `POST /v1/collectionsheet`.
**T2:** còn lại (groups CRUD, accounts, glim/gsim, calendar ×6, meetings ×7, centers CRUD).
**T3:** `v2/groups`, `v2/centers`, bulk ×6.

- [ ] **Step 1:** `scenarios/04.json`.
- [ ] **Step 2:** `capture.py 04`.
- [ ] **Step 3:** `04.shots.json`: `groups/list` (`#/groups`), `groups/create`, `centers/list` (`#/centers`), `collections/individual` (`#/collections/individual-collection-sheet`).
- [ ] **Step 4:** viết chương: mermaid `office → center → group → client`; bảng "API ↔ UI ↔ DB" (`m_group`, `m_center`, `m_meeting`, `m_calendar`).
- [ ] **Step 5:** verify + check_docs + heading ≥ 40.
- [ ] **Step 6:** commit.

---

### Task 9: Chương 05 — sản phẩm (72 op)

**Files:** `docs/api/05-products.md`, `scenarios/05*.json`, `images/ui/05-*.webp` ×7.

**T1:** `GET /v1/charges`, `POST /v1/charges`, `GET /v1/loanproducts`, `POST /v1/loanproducts`, `GET /v1/savingsproducts`, `POST /v1/savingsproducts`, `GET /v1/fixeddepositproducts`, `POST /v1/recurringdepositproducts`, `GET /v1/products/{type}/template`, `GET /v1/taxes/component`, `POST /v1/taxes/group`, `POST /v1/loanproducts/{productId}/productmix`, `GET /v1/floatingrates`, `POST /v1/interestratecharts`.
**T2:** còn lại (product CRUD, rate, interest slabs, `products/{type}` generic).
**T3:** `loanproducts/external-id` ×2, bulk ×6, form templates ×7.

- [ ] **Step 1:** `scenarios/05.json` — body product phải có `accountingRule: 2` và đủ `*AccountId` (xem `core-flow.sh` bước 4/8) để chương 06–08 sinh được bút toán.
- [ ] **Step 2:** `capture.py 05`.
- [ ] **Step 3:** `05.shots.json`: `products/loan-list`, `products/loan-create`, `products/savings-list`, `products/savings-create`, `products/charges`, `products/tax`, `accounting/chart-of-accounts`.
- [ ] **Step 4:** viết chương: mermaid `charge → product → account`; bảng `accountingRule` 1/2/3/4 ↔ sinh bút toán; bảng "API ↔ UI ↔ DB" (`m_loanproduct`, `m_savingsproduct`, `m_charge`, `acc_product_mapping`).
- [ ] **Step 5:** verify + check_docs + heading ≥ 72.
- [ ] **Step 6:** commit.

---

### Task 10: Chương 06 — tiết kiệm & tiền gửi (104 op)

**Files:** `docs/api/06-savings-deposits.md`, `scenarios/06*.json`, `images/ui/06-*.webp` ×9.

**T1:** `GET /v1/savingsaccounts`, `POST /v1/savingsaccounts`, `GET /v1/savingsaccounts/{accountId}`, `POST /v1/savingsaccounts/{accountId}?command=approve|activate|deposit|withdrawal|close`, `GET /v1/savingsaccounts/{savingsId}/transactions`, `POST /v1/savingsaccounts/{savingsId}/transactions`, `POST /v1/accounttransfers`, `POST /v1/standinginstructions`, `GET /v1/standinginstructionrunhistory`, `POST /v1/fixeddepositaccounts`, `POST /v1/recurringdepositaccounts`, `POST /v1/accounts/{type}` (share).
**T2:** còn lại (savings charges, FD/RD transaction, on-hold, gsim, refundByTransfer).
**T3:** `external-id` ×12, bulk ×10, `v2` ×3.

- [ ] **Step 1:** `scenarios/06.json` — dựng đúng chuỗi `submit → approve → activate → deposit 1000 → withdraw 200`, assert `accountBalance == 800` trong bước kiểm.
- [ ] **Step 2:** `capture.py 06`.
- [ ] **Step 3:** `06.shots.json`: `savings/list` (`#/clients/{id}/savings-accounts`), `savings/detail`, `savings/transactions`, `savings/deposit-form`, `savings/withdraw-form`, `transfers/make` (`#/account-transfers/make-account-transfer`), `standing/list`, `fd/list`, `rd/list`.
- [ ] **Step 4:** viết chương: mermaid máy trạng thái `Submitted → Approved → Active → Closed`; bảng "số dư lấy từ đâu" (`acc_gl_journal_entry`); bảng "API ↔ UI ↔ DB" (`m_savings_account`, `m_savings_account_transaction`, `m_account_transfer`).
- [ ] **Step 5:** verify + check_docs + heading ≥ 104.
- [ ] **Step 6:** commit.

---

### Task 11: Chương 07a — khoản vay: vòng đời (80 op)

**Files:** `docs/api/07-loans.md` (phần 1), `scenarios/07a.json`, `images/ui/07-*.webp` ×6.

**T1:** `GET /v1/loans`, `POST /v1/loans`, `GET /v1/loans/{loanId}`, `POST /v1/loans/{loanId}?command=approve`, `?command=disburse`, `?command=repayment`, `?command=writeoff`, `GET /v1/loans/{loanId}/transactions`, `POST /v1/loans/{loanId}/transactions`, `GET /v1/loans/template`, `POST /v1/payoff-schedule-preview`, `POST /v1/rescheduleloans`.
**T2:** loan charges, approved-amount, available-disbursement, delinquency tags/actions, originators, disbursement details, capitalized income, interest pause, buy-down, post-dated checks.

- [ ] **Step 1:** `scenarios/07a.json` — chuỗi `submit → approve → disburse 5000 → repayment 500`, assert `0 < principalOutstanding < 5000`.
- [ ] **Step 2:** `capture.py 07a`.
- [ ] **Step 3:** `07.shots.json` phần 1: `loans/list`, `loans/create`, `loans/detail`, `loans/schedule` (tab Repayment Schedule), `loans/transactions`, `loans/repayment-form`.
- [ ] **Step 4:** viết nửa đầu chương: mermaid máy trạng thái khoản vay + giải thích phân bổ lãi trước/gốc sau (`mifos-standard-strategy`); bảng "API ↔ UI ↔ DB" (`m_loan`, `m_loan_transaction`, `m_loan_repayment_schedule`).
- [ ] **Step 5:** verify + check_docs + heading ≥ 80.
- [ ] **Step 6:** commit.

---

### Task 12: Chương 07b — khoản vay: nâng cao (81 op)

**Files:** `docs/api/07-loans.md` (phần 2, nối vào file), `scenarios/07b.json`, `images/ui/07-*.webp` ×4.

**T1:** `POST /v1/loans/{loanId}/charges`, `POST /v1/loans/{loanId}/guarantors`, `POST /v1/loans/{loanId}/collaterals`, `POST /v1/loans/{loanId}/interest-pauses`, `GET /v1/loans/{loanId}/capitalized-incomes`, `POST /v1/loans/loanreassignment`, `GET /v1/loans/locked`, `POST /v1/loans/catch-up`, `GET /v1/loans/at-date/{loanId}`.
**T2:** originators, buy-down, post-dated checks, `glimAccount`, `rescheduleloans/{id}`.
**T3:** `external-id` ×30, bulk ×4.

- [ ] **Step 1:** `scenarios/07b.json`.
- [ ] **Step 2:** `capture.py 07b`.
- [ ] **Step 3:** `07b.shots.json`: `loans/charges-tab`, `loans/guarantors-tab`, `loans/collateral-tab`, `loans/interest-pause-tab`.
- [ ] **Step 4:** viết phần 2: mermaid quan hệ `loan → charges/guarantors/collateral`; bảng "API ↔ DB".
- [ ] **Step 5:** verify + check_docs + tổng heading chương 07 ≥ 161.
- [ ] **Step 6:** commit.

---

### Task 13: Chương 08 — kế toán (49 op)

**Files:** `docs/api/08-accounting.md`, `scenarios/08*.json`, `images/ui/08-*.webp` ×6.

**T1:** `GET /v1/glaccounts`, `POST /v1/glaccounts`, `GET /v1/glaccounts/{glAccountId}`, `GET /v1/journalentries`, `POST /v1/journalentries`, `GET /v1/journalentries/{journalEntryId}`, `POST /v1/journalentries/{transactionId}` (reverse), `GET /v1/accountingrules`, `POST /v1/accountingrules`, `GET /v1/financialactivityaccounts`, `POST /v1/glclosures`, `POST /v1/runaccruals`, `GET /v1/provisioningcriteria`, `POST /v1/provisioningentries`.
**T2:** còn lại (provisioning category/entries, openingbalance, provisioning journal).
**T3:** bulk ×3, form templates ×4.

- [ ] **Step 1:** `scenarios/08.json` — kèm query journal có `fromDate`/`toDate` đúng `dateFormat=dd MMMM yyyy` và `locale=en`; chụp cả trường hợp `locale=en-US` trả 400.
- [ ] **Step 2:** `capture.py 08`.
- [ ] **Step 3:** `08.shots.json`: `accounting/chart-of-accounts`, `accounting/journal-entries` (bảng 49 dòng), `accounting/journal-create`, `accounting/accounting-rules`, `accounting/closures`, `accounting/provisioning`.
- [ ] **Step 4:** viết chương: mermaid luồng `transaction → journalentry → GL`; bảng "activity → GL account → Dr/Cr" cho 5 kịch bản của `core-flow`; bảng "API ↔ UI ↔ DB" (`acc_gl_account`, `acc_gl_journal_entry`, `acc_product_mapping`, `acc_accounting_rule`).
- [ ] **Step 5:** verify + check_docs + heading ≥ 49.
- [ ] **Step 6:** commit.

---

### Task 14: Chương 09a — vận hành: teller, báo cáo, batch, data table (90 op)

**Files:** `docs/api/09-operations.md` (phần 1), `scenarios/09a.json`, `images/ui/09-*.webp` ×4.

**T1:** `POST /v1/tellers`, `POST /v1/tellers/{tellerId}/cashiers`, `POST /v1/tellers/{tellerId}/cashiers/{cashierId}/allocate`, `GET /v1/reports`, `POST /v1/runreports/{reportName}`, `POST /v1/batch`, `GET /v1/datatables`, `POST /v1/datatables/{datatable}`, `POST /v1/datatables/{datatable}/{apptableId}`, `GET /v1/audits`, `POST /v1/imports` (bulk import), `GET /v1/jobs` (đã ở ch.02, ở đây là COB).
**T2:** teller CRUD, report mailing jobs, datatable register/deregister, adhoc query, survey, entity data table.

- [ ] **Step 1:** `scenarios/09a.json`.
- [ ] **Step 2:** `capture.py 09a`.
- [ ] **Step 3:** `09.shots.json` phần 1: `tellers/list` (`#/organization/tellers`), `reports/list` (`#/reports`), `system/data-tables`, `system/audit` (`#/system/audit-trails`).
- [ ] **Step 4:** viết phần 1: mermaid `teller → cashier → allocate`; bảng "API ↔ UI ↔ DB" (`m_teller`, `m_cashier`, `m_report`, `x_table`).
- [ ] **Step 5:** verify + check_docs + heading ≥ 90.
- [ ] **Step 6:** commit.

---

### Task 15: Chương 09b — vận hành: tích hợp, COB, maker-checker (73 op)

**Files:** `docs/api/09-operations.md` (phần 2), `scenarios/09b.json`, `images/ui/09-*.webp` ×2.

**T1:** `GET /v1/hooks`, `POST /v1/hooks`, `GET /v1/notifications`, `GET /v1/sms`, `POST /v1/smscampaigns`, `GET /v1/email`, `PUT /v1/email/configuration`, `GET /v1/makercheckers`, `POST /v1/makercheckers/{auditId}`, `POST /v1/scheduler` (pause/resume), `GET /v1/jobs/{jobId}/runhistory`.
**T2:** còn lại (hooks CRUD, external services, external event config, surveys, SPM lookup).
**T3:** untagged email/smscampaigns, `application.wadl`, `templates` tag.

- [ ] **Step 1:** `scenarios/09b.json` — entry nào cần provider ngoài thì đánh `"lab": "cần cấu hình"` và chấp nhận response lỗi thật.

- [ ] **Step 1b: Xác nhận thứ tự chạy**

Chương 09b đổi global config / business date / scheduler. Kiểm tra trước khi chạy:

```bash
ls docs/api/raw/ | grep -E '^0[1-8]$' | wc -l
```

Expected: `8`. Nếu chưa đủ 8 thư mục, dừng — chạy 09b bây giờ sẽ làm hỏng kết quả capture của các chương trước.

- [ ] **Step 2:** `capture.py 09b`.
- [ ] **Step 3:** `09b.shots.json`: `system/maker-checker` (`#/system/roles-and-permissions` → tab Maker Checker), `system/scheduler` (COB jobs).
- [ ] **Step 4:** viết phần 2: mermaid maker-checker `maker tạo → checker duyệt`; bảng "API ↔ UI ↔ DB" (`m_hook`, `m_notification`, `m_sms_campaign`, `m_maker_checker`); bảng "endpoint cần cấu hình gì để chạy".
- [ ] **Step 5:** verify + check_docs + tổng heading chương 09 ≥ 163.
- [ ] **Step 6:** commit.

---

### Task 16: Chương 10a — Working Capital Loans (104 op)

**Files:** `docs/api/10-advanced.md` (phần 1), `scenarios/10a.json`, `images/swagger/10-working-capital.webp`.

**T1 (theo tag, không theo từng op):** `Working Capital Loan Products`, `Working Capital Loans`, `Working Capital Loan Transactions`, `Working Capital Loan Charges`, `Working Capital Breach`, `Working Capital Near Breach`, `Working Capital Loan Delinquency Actions`, `Working Capital Loan COB Catch Up`.
Mỗi tag một mục: mục đích, `curl` đại diện, response thật, bảng field chính, ghi chú "không có UI trong web-app".

- [ ] **Step 1:** `scenarios/10a.json` — tạo product + loan working capital, chụp cả lỗi nếu thiếu cấu hình.
- [ ] **Step 2:** `capture.py 10a`.
- [ ] **Step 3:** `shots.py 10a` → ảnh Swagger nhóm tag Working Capital.
- [ ] **Step 4:** viết phần 1: mermaid `near breach → breach → action`; bảng "API ↔ DB" (`m_wc_loan`, `m_wc_loan_product`).
- [ ] **Step 5:** verify + check_docs + heading ≥ 8 (một mục mỗi tag).
- [ ] **Step 6:** commit.

---

### Task 17: Chương 10b — module mở rộng (79 op)

**Files:** `docs/api/10-advanced.md` (phần 2), `scenarios/10b.json`, `images/swagger/10-advanced-*.webp` ×2.

**T1 (theo tag):** `External Asset Owners`, `Credit Bureau Configuration`, `Credit Bureau Integration`, `Delinquency Range and Buckets Management`, `Inter Operation`, `Tenant OIDC Configuration`, `Score Card`, `Likelihood`, `Poverty Line`.
Mỗi tag một mục + ghi rõ `lab: cần cấu hình` khi không chạy được.

- [ ] **Step 1:** `scenarios/10b.json`.
- [ ] **Step 2:** `capture.py 10b`.
- [ ] **Step 3:** `shots.py 10b` → 2 ảnh Swagger.
- [ ] **Step 4:** viết phần 2: bảng "module ↔ cần gì để chạy ↔ có UI hay không"; bảng "API ↔ DB".
- [ ] **Step 5:** verify + check_docs + tổng heading chương 10 ≥ 17.
- [ ] **Step 6:** commit.

---

### Task 18: Chương 11 — capstone

**Files:** `docs/api/11-capstone.md`, `scenarios/11.json`, `images/ui/11-*.webp` ×3.

- [ ] **Step 1:** `scenarios/11.json` — chạy lại toàn bộ chuỗi ch.02→ch.08 với entity mới (`Capstone Customer`), ghi mọi id.
- [ ] **Step 2:** `capture.py 11`.
- [ ] **Step 3:** viết chương: timeline một ngày (mở sổ → KYC → mở tiết kiệm → nạp → vay → giải ngân → trả → đóng ngày), mỗi bước một dòng "API nào → UI ở đâu → sổ cái ghi gì".
- [ ] **Step 4:** bảng đối chiếu cuối ngày: tổng Dr = tổng Cr, số dư từng GL, khớp với `core-journal.sh`.
- [ ] **Step 5:** `check_docs.py` + commit.

---

### Task 19: Phụ lục B — bản đồ UI ↔ API

**Files:** `docs/api/appendix-b-ui-api-map.md`, `docs/api/tools/gen_ui_map.py`.

- [ ] **Step 1:** viết `gen_ui_map.py`: quét `web-app/src/app/**/*routing*.ts` lấy `path` + `component`, quét `*.service.ts` lấy `http.get/post` + endpoint, ghép theo component; xuất bảng `route | component | service method | endpoint`.
- [ ] **Step 2:** chạy, đối chiếu tay 10 dòng ngẫu nhiên với source.
- [ ] **Step 3:** viết appendix B: bảng 544 route, nhóm theo module; ghi rõ route không gọi API (trang tĩnh).
- [ ] **Step 4:** `check_docs.py` + commit.

---

### Task 20: Phụ lục C — bảng GL mapping

**Files:** `docs/api/appendix-c-gl-mapping.md`.

- [ ] **Step 1:** từ `scenarios/08.json` + `core-flow.sh`, lập bảng: giao dịch → GL debit → GL credit → câu SQL/endpoint kiểm.
- [ ] **Step 2:** thêm bảng `accountingRule` 1/2/3/4 → sinh bút toán hay không.
- [ ] **Step 3:** đối chiếu với output `bash infra/scripts/core-journal.sh` (tổng Dr = Cr).
- [ ] **Step 4:** `check_docs.py` + commit.

---

### Task 21: Viết lại `docs/README.md` và link chéo

**Files:**
- Modify: `docs/README.md` (viết lại toàn bộ)
- Modify: `docs/02-fineract-local-setup.md` (thêm link sang chương tương ứng ở §7, §8)
- Create: `docs/api/README.md`

- [ ] **Step 1:** `docs/README.md`: bảng mục lục 4 tài liệu cũ + 12 chương + 3 phụ lục, kèm "đọc gì trước" và "tra cứu nhanh" (bảng: muốn làm X → đọc chương Y).
- [ ] **Step 2:** `docs/api/README.md`: legend tầng, cách chạy lại harness, digest Fineract, quy ước ảnh.
- [ ] **Step 3:** `02-fineract-local-setup.md` §7/§8 thêm một dòng trỏ sang `api/06`, `api/07`, `api/08`.
- [ ] **Step 4:** kiểm tra toàn bộ**

```bash
python3 docs/api/tools/gen_index.py --check
python3 docs/api/tools/capture.py --verify
python3 docs/api/tools/check_docs.py
grep -c '^### ' docs/api/*.md | awk -F: '{s+=$2} END {print s}'
```

Expected: `971/971 indexed, 0 duplicate, 0 unassigned`; các script exit 0; tổng heading ≥ 657.

- [ ] **Step 5:** commit

```bash
git add docs/
git commit -m "docs: full Fineract API guide with UI walkthroughs"
```
