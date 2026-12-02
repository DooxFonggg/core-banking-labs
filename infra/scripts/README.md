# infra/scripts — các script chạy thử Fineract

> Cần hiểu nghiệp vụ lõi và ý nghĩa từng API (kèm JSON thật): [`core/fineract/README.md`](../../core/fineract/README.md).

## Cách các file liên kết

```text
.env
 └─► lib.sh
      ├─► core-up.sh ──► core-test.sh ──► core-flow.sh ──► core-journal.sh
      ├─► core-down.sh
      └─► jsonutil.py
```

`.env` giữ cấu hình → `lib.sh` nạp nó và cung cấp hàm dùng chung → 5 script chạy theo thứ tự → gọi API Fineract.

## Bảng tra nhanh

| File | Một dòng | Chi tiết ở mục |
| :--- | :--- | :--- |
| `lib.sh` | Đồ nghề dùng chung: đọc `.env`, hàm gọi API, hàm đọc JSON. Không tự chạy | `lib.sh` — đồ nghề dùng chung |
| `jsonutil.py` | Công cụ đọc JSON, thay cho `jq`. Không tự chạy | `jsonutil.py` — công cụ đọc JSON |
| `core-up.sh` | Bật Docker (Postgres + Fineract), chờ đến khi sẵn sàng | `core-up.sh` — bật stack |
| `core-test.sh` | Kiểm tra API đã sống và có bắt buộc đăng nhập không | `core-test.sh` — kiểm tra API sống |
| `core-flow.sh` | Tạo dữ liệu mẫu: khách hàng → tài khoản → khoản vay → bút toán | `core-flow.sh` — chạy nghiệp vụ đầy đủ |
| `core-journal.sh` | In sổ cái, kiểm tra Nợ = Có | `core-journal.sh` — xem sổ cái |
| `core-down.sh` | Tắt Docker. Thêm `-v` thì xoá sạch dữ liệu | `core-down.sh` — tắt stack |

> Mỗi mục bên dưới đều có phần **Kiểm tra tay** — lệnh gốc để bạn tự chạy và xác nhận script đang làm đúng. Tất cả lệnh đã chạy thật trên stack, output ghi kèm là output thật.

---

## Test tay từ đầu (5 phút)

### Bước 0 — mở terminal đúng chỗ

```bash
cd "D:/learn very/core-banking-roadmap/core-banking-devops-lab"
```

Không cần `cd` vào `infra/scripts`. Tất cả lệnh dưới đây chạy từ thư mục gốc repo.

### Bước 0b — bash hay PowerShell?

Các khối lệnh trong tài liệu này viết cho **bash** (Git Bash, WSL, Linux/macOS). Trên **PowerShell 5.1** (mặc định của Windows) chúng sẽ lỗi vì `curl` là alias của `Invoke-WebRequest`:

| Bạn gõ | PowerShell hiểu | Sửa thành |
| :--- | :--- | :--- |
| `curl` | alias `Invoke-WebRequest` | `curl.exe` (Windows 10 1803+ có sẵn) |
| `-o /dev/null` | đường dẫn không tồn tại trên Windows | `-o NUL` |
| `\` cuối dòng | không phải nối dòng, `\` thành tham số | bỏ `\`, viết 1 dòng |
| `echo "exit=$?"` | `$?` là `True`/`False` | `echo "exit=$LASTEXITCODE"` |

`-k`, `-s`, `-u user:pass`, `-H '...'`, `-w '%{http_code}\n'` giữ nguyên. Hoặc mở **Git Bash** / `wsl` rồi dán nguyên xi lệnh bash.

### Bước 1 — `/actuator/health` là gì và test thế nào

Đây là endpoint **miễn đăng nhập** để hỏi "Fineract còn sống không". Gõ:

```bash
curl -k -s https://localhost:8444/fineract-provider/actuator/health
```

Kết quả thật:

```json
{"groups":["liveness","readiness"],"status":"UP"}
```

Đọc từng phần của lệnh:

| Phần | Nghĩa | Bỏ đi thì sao |
| :--- | :--- | :--- |
| `curl` | công cụ gửi HTTP request | — |
| `-k` | bỏ qua kiểm tra cert (cert của Fineract là tự ký) | `curl: (60) SSL certificate problem` — **không kết nối được** |
| `-s` | im lặng, không in thanh tiến trình | vẫn chạy, chỉ rối màn hình hơn |
| `https://` | **phải** là https | dùng `http://` → `Bad Request: This combination of host and port requires TLS` |
| `localhost:8444` | port bạn map trong `.env` | sai port → `Failed to connect` |
| `/fineract-provider/actuator/health` | đường dẫn tới health | sai path → `404` |

### Bước 2 — đọc kết quả, không chỉ nhìn chữ

Thêm `-w` để chỉ lấy **mã HTTP** (bỏ qua body):

```bash
curl -k -s -o /dev/null -w '%{http_code}\n' \
  https://localhost:8444/fineract-provider/actuator/health
```

```text
200
```

Giải thích: `-s` = im lặng (không in progress bar), `-o /dev/null` = vứt body đi, `-w '%{http_code}\n'` = in mã HTTP rồi xuống dòng. PowerShell không có `/dev/null` — dùng `-o NUL` (xem Bước 0b).

### Bước 3 — phân biệt 3 kiểu "hỏng"

Đây là chỗ hay nhầm nhất. `000` **không phải** mã HTTP — nó nghĩa là "curl không nhận được trả lời nào".

**Test A — quên `-k`:**

```bash
curl -s -o /dev/null -w '%{http_code}\n' \
  https://localhost:8444/fineract-provider/actuator/health
echo "exit=$?"
```

```text
000
exit=60
```

`exit=60` = lỗi cert. **Không phải** Fineract chết — chỉ là curl từ chối cert tự ký.

**Test B — sai port:**

```bash
curl -k -s -o /dev/null -w '%{http_code}\n' --max-time 5 \
  https://localhost:9999/fineract-provider/actuator/health
echo "exit=$?"
```

```text
000
exit=7
```

`exit=7` = không kết nối được. Nguyên nhân: container chưa chạy, hoặc port trong `.env` khác 8444.

**Test C — dùng `http://` thay vì `https://`:**

```bash
curl -k -s --max-time 5 http://localhost:8444/fineract-provider/actuator/health
```

```text
Bad Request
This combination of host and port requires TLS.
```

Bảng tra nhanh:

| Bạn thấy | Nghĩa | Việc cần làm |
| :--- | :--- | :--- |
| `200` | Fineract sống | tiếp tục bước 4 |
| `000` + `exit=7` | không kết nối được | `docker ps` xem container có chạy; kiểm tra port trong `.env` |
| `000` + `exit=60` | lỗi cert | thêm `-k` vào curl |
| `400` + "requires TLS" | dùng `http://` | đổi thành `https://` |
| `404` | sai đường dẫn | phải là `/fineract-provider/actuator/health` |
| `503` | Fineract đang khởi động | đợi thêm, xem `docker logs banking-fineract` |

### Bước 4 — test endpoint cần đăng nhập

`/actuator/health` là ngoại lệ (không cần auth). Endpoint nghiệp vụ thì cần **2 thứ**: Basic Auth và header tenant.

**Gửi thiếu đăng nhập** → phải là `401`:

```bash
curl -k -s -o /dev/null -w '%{http_code}\n' \
  -H "Fineract-Platform-TenantId: default" \
  https://localhost:8444/fineract-provider/api/v1/offices
```

```text
401
```

**Gửi đủ đăng nhập** → phải là `200`:

```bash
curl -k -s -u mifos:password \
  -H "Fineract-Platform-TenantId: default" \
  https://localhost:8444/fineract-provider/api/v1/offices
```

```json
[{"id":1,"name":"Head Office","nameDecorated":"Head Office","externalId":"1","openingDate":[2009,1,1],"hierarchy":"."}]
```

Ba thành phần, thiếu cái nào cũng hỏng:

| Thành phần | Thiếu thì sao |
| :--- | :--- |
| `-u mifos:password` | `401` |
| `-H "Fineract-Platform-TenantId: default"` | `400` — chặn ở tầng tenant resolver, **trước** cả bước auth |
| `-k` | không kết nối được (exit 60) |

### Bước 5 — xem dữ liệu, không chỉ xem mã

Dùng `jsonutil.py` để lấy đúng con số cần kiểm:

```bash
curl -k -s -u mifos:password -H "Fineract-Platform-TenantId: default" \
  https://localhost:8444/fineract-provider/api/v1/offices \
  | python3 infra/scripts/jsonutil.py len
```

```text
1
```

Nghĩa là có 1 chi nhánh. Đổi `/offices` thành endpoint khác:

```bash
# Số khách hàng
curl -k -s -u mifos:password -H "Fineract-Platform-TenantId: default" \
  https://localhost:8444/fineract-provider/api/v1/clients \
  | python3 infra/scripts/jsonutil.py len

# Số bút toán
curl -k -s -u mifos:password -H "Fineract-Platform-TenantId: default" \
  "https://localhost:8444/fineract-provider/api/v1/journalentries?limit=500" \
  | python3 infra/scripts/jsonutil.py len
```

### Mẹo: đừng gõ lại 3 tham số mỗi lần

Đặt biến cho gọn trong terminal:

```bash
API="-k -s -u mifos:password -H Fineract-Platform-TenantId:default"
BASE="https://localhost:8444/fineract-provider/api/v1"

curl $API "$BASE/offices"
curl $API "$BASE/clients" | python3 infra/scripts/jsonutil.py len
curl $API "$BASE/journalentries?limit=500" | python3 infra/scripts/jsonutil.py journal-check
```

Đây chính là những gì `lib.sh` làm sẵn — nhưng gõ tay thì bạn thấy rõ từng mảnh.

---

## `lib.sh` — đồ nghề dùng chung

**Không tự chạy.** 5 script kia `source` nó ở dòng 3–10, nghĩa là "chép toàn bộ nội dung vào đây". Nhờ vậy mỗi script có sẵn biến và hàm mà không phải viết lại.

```bash
bash lib.sh    # không in gì — đúng như thiết kế
```

Nó chứa 4 nhóm:

| Nhóm | Nội dung | Ai dùng |
| :--- | :--- | :--- |
| **Đọc `.env`** | Nạp `FINERACT_HTTPS_PORT`, `FINERACT_TENANT_ID`, user/password | tất cả |
| **Biến đường dẫn** | `API_BASE` = `https://localhost:8444/fineract-provider/api/v1`, `COMPOSE_FILE` | tất cả |
| **Hàm gọi API** | `api()` gửi request có đăng nhập; `api_status()` chỉ lấy mã HTTP | core-test, core-flow, core-journal |
| **Hàm đọc JSON** | `jget()` lấy field, `jpath()` lấy field lồng nhau, `jlen()` đếm phần tử | core-test, core-flow, core-journal |

Thêm 3 tiện ích: `compose()` (chạy docker compose kèm `--env-file`), `wait_for_health()` (chờ Fineract trả `200`), `today()` (ngày dạng `01 December 2026` — đúng định dạng Fineract yêu cầu).

**`api()` tự thêm 3 thứ mà Fineract bắt buộc:**

| Thêm gì | Vì sao |
| :--- | :--- |
| `-k` | Cert tự ký, không có `-k` curl từ chối kết nối |
| `-u mifos:password` | Basic Auth, thiếu → 401 |
| Header `Fineract-Platform-TenantId` | Thiếu → **400** (chặn trước cả bước auth) |

### Kiểm tra tay

Tạo file tạm, `source lib.sh` rồi in biến ra:

```bash
cd infra/scripts
cat > _probe.sh <<'EOF'
source ./lib.sh
echo "ROOT_DIR=$ROOT_DIR"
echo "API_BASE=$API_BASE"
echo "TENANT=$FINERACT_TENANT_ID"
echo "USER=$FINERACT_API_USER"
EOF
bash _probe.sh
rm -f _probe.sh
```

Kỳ vọng (output thật):

```text
ROOT_DIR=/mnt/d/learn very/core-banking-roadmap/core-banking-devops-lab
API_BASE=https://localhost:8444/fineract-provider/api/v1
TENANT=default
USER=mifos
```

Nếu `API_BASE` trống → `.env` không được đọc, hoặc bạn đang chạy bằng `sh` thay vì `bash`.

---

## `jsonutil.py` — công cụ đọc JSON

**Không tự chạy.** Được gọi qua pipe khi script cần lấy một con số ra khỏi JSON.

```bash
# API trả về {"resourceId": 42, "clientId": 7}
echo '{"resourceId": 42}' | python3 jsonutil.py get resourceId
# → 42
```

Viết bằng Python vì Windows/WSL có sẵn `python3` nhưng thường **không có `jq`**.

7 lệnh con:

| Lệnh | Input | Ra | Dùng ở đâu |
| :--- | :--- | :--- | :--- |
| `get KEY` | object | giá trị field | `jget()` — lấy `resourceId` sau khi tạo |
| `path a.b` | object | giá trị lồng nhau | `jpath()` — lấy `summary.principalOutstanding` |
| `len` | mảng | số phần tử | `jlen()` — đếm số office / số bút toán |
| `find KEY VALUE` | mảng | id phần tử khớp | `core-flow` — tìm GL account đã tồn tại |
| `offices` | mảng | mỗi dòng `id<TAB>name` | `core-test` — in danh sách chi nhánh |
| `journal` | mảng | bảng Debit/Credit căn cột | `core-journal` |
| `journal-check` | mảng | `debit credit ok/fail` | kiểm tra Nợ = Có |

Một điểm khéo: Fineract trả 2 dạng — mảng trần `[{…}]` hoặc có vỏ `{"pageItems":[{…}]}`. Hàm `_array()` tự nhận cả hai, nên script không cần biết endpoint nào trả dạng gì.

### Kiểm tra tay

Chạy từng lệnh với JSON giả, không cần Docker:

```bash
cd infra/scripts

# get — lấy field top-level
echo '{"resourceId": 42, "clientId": 7}' | python3 jsonutil.py get resourceId
# → 42

# path — lấy field lồng nhau
echo '{"summary":{"principalOutstanding":4596.06}}' | python3 jsonutil.py path summary.principalOutstanding
# → 4596.06

# len — đếm mảng trần
echo '[{"id":1},{"id":2}]' | python3 jsonutil.py len
# → 2

# len — đếm mảng có vỏ pageItems (Fineract hay trả dạng này)
echo '{"pageItems":[{"id":1},{"id":2},{"id":3}]}' | python3 jsonutil.py len
# → 3

# find — tìm id theo glCode
echo '[{"id":1,"glCode":"1001"},{"id":2,"glCode":"2001"}]' | python3 jsonutil.py find glCode 2001
# → 2

# offices — in id<TAB>name
echo '[{"id":1,"name":"Head Office"}]' | python3 jsonutil.py offices
# → 1	Head Office
```

Kiểm tra `journal-check` với 1 cặp cân và 1 cặp lệch:

```bash
# Cân → in "ok", exit 0
echo '[{"amount":100,"entryType":{"value":"DEBIT"}},{"amount":100,"entryType":{"value":"CREDIT"}}]' \
  | python3 jsonutil.py journal-check
# → 100 100 ok

# Lệch → in "fail", exit 1
echo '[{"amount":100,"entryType":{"value":"DEBIT"}},{"amount":99,"entryType":{"value":"CREDIT"}}]' \
  | python3 jsonutil.py journal-check
echo "exit=$?"
# → 100 99 fail
# → exit=1
```

---

## `core-up.sh` — bật stack

**Chạy đầu tiên.** Bật Postgres + Fineract và chờ đến khi dùng được.

5 bước:

1. **Đã chạy rồi?** Gọi thử `/actuator/health`; nếu `200` thì in `stack already up` và thoát ngay, không dựng lại.
2. **Port có bị chiếm?** Thử mở `127.0.0.1:5432` và `:8444`. Bị chiếm thì in hướng dẫn sửa `.env` rồi thoát — thay vì để Docker báo lỗi khó hiểu.
3. **`docker compose up -d`** — dựng 2 container.
4. **Chờ Postgres healthy** — hỏi `docker inspect` mỗi 2 giây, tối đa 120 giây.
5. **Chờ Fineract** — gọi `/actuator/health` mỗi 10 giây, tối đa 1800 giây (30 phút).

Bước 5 dài vì lần đầu Fineract phải chạy ~2200 migration (Liquibase) để dựng 284 bảng. Trên Windows mất 10–25 phút.

Kết thúc: `==> stack is up: https://localhost:8444`

### Kiểm tra tay

**Bước 3 — 2 container có chạy không:**

```bash
docker ps --filter name=banking --format '{{.Names}}\t{{.Status}}'
```

```text
banking-fineract	Up 1 hours (healthy)
banking-postgres	Up 1 hours (healthy)
```

**Bước 4 — Postgres healthy:**

```bash
docker inspect --format '{{.State.Health.Status}}' banking-postgres
# → healthy
```

**Bước 5 — Fineract trả lời:**

```bash
curl -k -s -o /dev/null -w '%{http_code}\n' https://localhost:8444/fineract-provider/actuator/health
# → 200
```

**Xem nó đang kẹt ở đâu** (khi chờ mãi không lên):

```bash
# Liquibase đã apply bao nhiêu bảng ghi — con số này phải tăng dần
docker exec banking-postgres psql -U root -d fineract_default -tAc "select count(*) from databasechangelog"
# → 2171 khi xong

# 284 bảng nghiệp vụ
docker exec banking-postgres psql -U root -d fineract_default -tAc "select count(*) from pg_tables where schemaname='public'"
# → 284

# tenant đã đăng ký chưa
docker exec banking-postgres psql -U root -d fineract_tenants -tAc "select identifier from tenants"
# → default
```

**Port có bị chiếm không** (bước 2 kiểm tra bằng cách này):

```bash
docker ps --format '{{.Ports}}' | grep -E '8444|5432'
```

---

## `core-down.sh` — tắt stack

3 dòng, chỉ gọi `docker compose down`.

```bash
bash core-down.sh      # tắt, GIỮ dữ liệu
bash core-down.sh -v   # tắt, XOÁ luôn volume data
```

`-v` là tham số của `docker compose down`, script chuyển tiếp nguyên vẹn. Sau `-v`, lần `core-up` kế tiếp chạy lại `01-init.sh` từ đầu (~10–25 phút).

### Kiểm tra tay

**Không có `-v` — container mất, data còn:**

```bash
bash infra/scripts/core-down.sh
docker ps -a --filter name=banking --format '{{.Names}}'   # → rỗng
docker volume ls --filter name=banking_postgres_data --format '{{.Name}}'
# → banking_postgres_data        (volume VẪN CÒN)
```

**Có `-v` — data mất luôn:**

```bash
bash infra/scripts/core-down.sh -v
docker volume ls --filter name=banking_postgres_data --format '{{.Name}}'
# → (rỗng)                      (volume ĐÃ BỊ XOÁ)
```

Đây là khác biệt duy nhất giữa 2 kiểu tắt: `-v` xoá volume, không `-v` thì giữ.

---

## `core-test.sh` — kiểm tra API sống

**Chạy sau `core-up`, trước `core-flow`.** Kiểm 2 điều:

| Kiểm | Gửi gì | Kỳ vọng | Ý nghĩa |
| :--- | :--- | :--- | :--- |
| 1 | Header tenant, **không** có đăng nhập | `401` | Auth thực sự được bắt buộc, API không mở toang |
| 2 | Header tenant **+** đăng nhập | `200` và ≥1 office | API hoạt động, tenant resolve đúng |

In ra:

```text
PASS  auth enforced on /offices (HTTP 401 without credentials)
PASS  GET /offices -> HTTP 200, 1 office(s)
      1	Head Office
```

Exit `0` nếu cả 2 PASS, `1` nếu có cái nào fail.

### Kiểm tra tay

Chạy đúng 2 request mà script gửi:

```bash
# Kiểm 1: có tenant header, KHÔNG có đăng nhập → phải là 401
curl -k -s -o /dev/null -w '%{http_code}\n' \
  -H "Fineract-Platform-TenantId: default" \
  https://localhost:8444/fineract-provider/api/v1/offices
# → 401

# Kiểm 2: có tenant header VÀ đăng nhập → phải là 200
curl -k -s -o /dev/null -w '%{http_code}\n' \
  -u mifos:password \
  -H "Fineract-Platform-TenantId: default" \
  https://localhost:8444/fineract-provider/api/v1/offices
# → 200

# Xem nội dung trả về
curl -k -s -u mifos:password -H "Fineract-Platform-TenantId: default" \
  https://localhost:8444/fineract-provider/api/v1/offices
# → [{"id":1,"name":"Head Office","nameDecorated":"Head Office","externalId":"1",...}]
```

Bản **PowerShell 5.1** của đúng 4 lệnh trên (mỗi lệnh 1 dòng, `NUL` thay `/dev/null`):

```powershell
# Kiểm 1: có tenant header, KHÔNG đăng nhập → 401
curl.exe -k -s -o NUL -w '%{http_code}\n' -H 'Fineract-Platform-TenantId: default' https://localhost:8444/fineract-provider/api/v1/offices

# Kiểm 2: có tenant header VÀ đăng nhập → 200
curl.exe -k -s -o NUL -w '%{http_code}\n' -u mifos:password -H 'Fineract-Platform-TenantId: default' https://localhost:8444/fineract-provider/api/v1/offices

# Xem nội dung trả về
curl.exe -k -s -u mifos:password -H 'Fineract-Platform-TenantId: default' https://localhost:8444/fineract-provider/api/v1/offices

# Bỏ header tenant → 400
curl.exe -k -s -o NUL -w '%{http_code}\n' -u mifos:password https://localhost:8444/fineract-provider/api/v1/offices
```

Output thật trên PowerShell 5.1: `401`, `200`, mảng JSON 1 office, `400`.

**Thử bỏ header tenant** — sẽ ra `400` chứ không phải `401`:

```bash
curl -k -s -o /dev/null -w '%{http_code}\n' \
  -u mifos:password https://localhost:8444/fineract-provider/api/v1/offices
# → 400   (bị chặn ở tầng tenant resolver, trước cả bước auth)
```

Đây là lý do `api()` trong `lib.sh` luôn gắn header tenant — thiếu nó thì không phân biệt được "sai mật khẩu" với "sai tenant".

---

## `core-flow.sh` — chạy nghiệp vụ đầy đủ

**Script lớn nhất (240 dòng, 15 bước).** Mỗi bước gửi API rồi **kiểm tra kết quả thật** — sai là dừng ngay.

| Bước | Làm gì | Kiểm tra gì |
| :-: | :--- | :--- |
| 1 | Gọi `/offices` | `200`, nếu không thì báo "stack chưa sẵn sàng" |
| 2 | Tạo 5 tài khoản kế toán: `1001` tiền mặt, `1101` dư nợ, `2001` tiền gửi KH, `4001` thu nhập lãi, `5001` chi phí lãi | Đã có thì **dùng lại** theo `glCode` |
| 3–4 | Tạo 2 khách hàng A và B | Có `resourceId` trả về |
| 5 | Tạo sản phẩm tiết kiệm, `accountingRule=2` (tiền mặt) + gắn 9 tài khoản GL | Có `resourceId` |
| 6 | Mở tài khoản tiết kiệm cho A — **3 lệnh liên tiếp**: tạo → `approve` → `activate` | Thiếu bước nào cũng không giao dịch được |
| 7 | Nạp 1.000 | Có `resourceId` |
| 8 | Rút 200 | Có `resourceId` |
| 9 | Đọc lại tài khoản | `accountBalance == 800` |
| 10 | Tạo sản phẩm vay 12%/năm, `accountingRule=2` | Có `resourceId` |
| 11 | Vay 5.000 cho B — tạo → `approve` → `disburse` | Có `resourceId` |
| 12 | Trả 500 | Có `resourceId` |
| 13 | Đọc lại khoản vay | `0 < principalOutstanding < 5000` và `principalPaid > 0` |
| 14 | Đọc `/journalentries` | Số bút toán > 0 (nếu 0 = accounting chưa post) |
| 15 | Kiểm sổ cái | `sum(Dr) == sum(Cr)` và cả hai > 0 |

**Vì sao bước 13 không kiểm con số cố định:** trả 500 nhưng gốc chỉ giảm 403.94 — vì Fineract trả **lãi trước, gốc sau** (96.06 lãi + 403.94 gốc). Đây là hành vi đúng, không phải lỗi.

**Vì sao chạy lại được nhiều lần:** tài khoản GL tìm theo `glCode` để dùng lại; tên khách hàng và sản phẩm có hậu tố ngẫu nhiên nên không trùng.

Kết thúc in bảng tóm tắt: client id, số dư, khoản vay, tổng Dr/Cr.

### Kiểm tra tay

Sau khi chạy `core-flow.sh`, xác nhận dữ liệu thật đã vào DB.

**Bước 2 — 5 tài khoản kế toán:**

```bash
curl -k -s -u mifos:password -H "Fineract-Platform-TenantId: default" \
  https://localhost:8444/fineract-provider/api/v1/glaccounts \
  | python3 infra/scripts/jsonutil.py len
# → 5
```

**Bước 3–4 — khách hàng (con số tăng mỗi lần chạy):**

```bash
curl -k -s -u mifos:password -H "Fineract-Platform-TenantId: default" \
  https://localhost:8444/fineract-provider/api/v1/clients \
  | python3 infra/scripts/jsonutil.py len
# → 40     (số lượng tích luỹ qua các lần chạy)
```

**Bước 9 — số dư tiết kiệm phải đúng 800:**

```bash
# Đổi 13 thành id tài khoản mà core-flow in ra ("savingsAccountId=...")
curl -k -s -u mifos:password -H "Fineract-Platform-TenantId: default" \
  https://localhost:8444/fineract-provider/api/v1/savingsaccounts/13 \
  | python3 infra/scripts/jsonutil.py path summary.accountBalance
# → 800.0
```

**Bước 13 — khoản vay còn nợ bao nhiêu:**

```bash
# Đổi 9 thành id khoản vay mà core-flow in ra ("loanId=...")
curl -k -s -u mifos:password -H "Fineract-Platform-TenantId: default" \
  https://localhost:8444/fineract-provider/api/v1/loans/9 \
  | python3 infra/scripts/jsonutil.py path summary.principalOutstanding
# → 4596.06
```

**Bước 14–15 — bút toán có tồn tại và có cân:**

```bash
curl -k -s -u mifos:password -H "Fineract-Platform-TenantId: default" \
  "https://localhost:8444/fineract-provider/api/v1/journalentries?limit=500" \
  | python3 infra/scripts/jsonutil.py len
# → 49

curl -k -s -u mifos:password -H "Fineract-Platform-TenantId: default" \
  "https://localhost:8444/fineract-provider/api/v1/journalentries?limit=500" \
  | python3 infra/scripts/jsonutil.py journal-check
# → 34700.0 34700.0 ok
```

**Kiểm chéo trong DB** (không qua API) — nếu API và DB lệch nhau thì có vấn đề:

```bash
docker exec banking-postgres psql -U root -d fineract_default -tAc \
  "select count(*) from acc_gl_journal_entry"
# → số dòng bút toán trong DB, phải khớp với con số API trả về
```

---

## `core-journal.sh` — xem sổ cái

**Chạy sau `core-flow`.** Đọc 500 bút toán gần nhất, in bảng, rồi kiểm cân đối.

```text
DATE         GL       ACCOUNT                          TYPE            AMOUNT
------------ -------- -------------------------------- ------- --------------
2026-12-01   2001     2001 Customer Savings Control    CREDIT          1000.0   ← nạp tiền
2026-12-01   1001     1001 Cash at Vault               DEBIT           1000.0
2026-12-01   2001     2001 Customer Savings Control    DEBIT            200.0   ← rút tiền
2026-12-01   1001     1001 Cash at Vault               CREDIT           200.0
2026-12-01   1101     1101 Loan Portfolio              DEBIT           5000.0   ← giải ngân
2026-12-01   1001     1001 Cash at Vault               CREDIT          5000.0

Total DEBIT : 34700.0
Total CREDIT: 34700.0
Balanced    : ok
```

Exit `1` nếu sổ không cân. Tổng tăng dần theo số lần chạy `core-flow` — bình thường, vì mỗi lần tạo thêm giao dịch.

### Kiểm tra tay

Script chỉ làm 2 việc — bạn làm y hệt bằng 2 lệnh:

```bash
# Việc 1: in bảng bút toán
curl -k -s -u mifos:password -H "Fineract-Platform-TenantId: default" \
  "https://localhost:8444/fineract-provider/api/v1/journalentries?limit=500" \
  | python3 infra/scripts/jsonutil.py journal

# Việc 2: kiểm Nợ = Có
curl -k -s -u mifos:password -H "Fineract-Platform-TenantId: default" \
  "https://localhost:8444/fineract-provider/api/v1/journalentries?limit=500" \
  | python3 infra/scripts/jsonutil.py journal-check
# → 34700.0 34700.0 ok
```

**Tự tính tổng để đối chiếu** — không tin `journal-check`, tự cộng:

```bash
curl -k -s -u mifos:password -H "Fineract-Platform-TenantId: default" \
  "https://localhost:8444/fineract-provider/api/v1/journalentries?limit=500" \
  | python3 -c "
import json,sys
rows=json.load(sys.stdin)
rows=rows if isinstance(rows,list) else rows.get('pageItems',[])
d=sum(r['amount'] for r in rows if (r.get('entryType') or {}).get('value')=='DEBIT')
c=sum(r['amount'] for r in rows if (r.get('entryType') or {}).get('value')=='CREDIT')
print(f'Dr={d}  Cr={c}  {\"CÂN\" if d==c else \"LỆCH \"+str(d-c)}')"
# → Dr=34700.0  Cr=34700.0  CÂN
```

**Kiểm chéo trong DB** — bút toán nằm ở bảng nào:

```bash
docker exec banking-postgres psql -U root -d fineract_default -c \
  "select gl_account_id, entry_type, sum(amount) from acc_gl_journal_entry group by 1,2 order by 1,2"
```

Nếu DB cân mà `journal-check` báo fail → lỗi ở script, không phải ở Fineract.

---

## Chạy theo thứ tự

```bash
cp .env.example .env
bash infra/scripts/core-up.sh      # lần đầu 10-25 phút
bash infra/scripts/core-test.sh
bash infra/scripts/core-flow.sh
bash infra/scripts/core-journal.sh
bash infra/scripts/core-down.sh    # tắt, giữ data
```

Hoặc `make core-up`, `make core-test`… (gọi lại đúng các script trên).

## Lỗi hay gặp

| Lỗi | Cách sửa |
| :--- | :--- |
| `core-up` báo port bận | Đổi `FINERACT_HTTPS_PORT` trong `.env` |
| `core-test` trả `000` | Fineract còn đang khởi động, đợi thêm |
| `core-flow` báo `Savings product ... already exists` | Chạy lại (hậu tố đổi), hoặc `core-down.sh -v` |
| `core-journal` → `Balanced: fail` | Product phải có `accountingRule: 2` |
| `python3 is required` | Cài python3 |
