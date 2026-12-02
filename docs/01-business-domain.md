# 01 — Core Banking & Nghiệp vụ nền tảng (Lesson 02)

> **Mục tiêu:** sau bài này bạn trả lời được 2 câu — (1) *vì sao* ngân hàng không làm `UPDATE balance`, (2) *đọc được* một bút toán `Dr/Cr` bất kỳ mà không cần tra cứu.

---

## 0. Bản đồ bài học

| Câu hỏi | Mục |
| :--- | :--- |
| Vì sao không dùng CRUD thường? | [1](#1-crud-backend-vs-core-banking) |
| Hệ thống gồm những tầng nào, vì sao phải tách? | [2](#2-kiến-trúc-phân-tầng) |
| Client, Product, Account… khác nhau ra sao? | [3](#3-chuỗi-nghiệp-vụ-client--product--account--transaction--ledger--gl) |
| Số dư và sổ cái, cái nào là sự thật? | [4](#4-balance-vs-ledger-cái-nào-là-sự-thật) |
| Debit/Credit nghĩa là gì, đọc bút toán thế nào? | [5](#5-kế-toán-kép-trong-10-phút) |
| Cuối ngày ngân hàng làm gì? | [6](#6-eodcob--đóng-sổ-cuối-ngày) |
| Settlement khác Reconciliation ở đâu? | [7](#7-settlement-vs-reconciliation) |
| Cần nhớ đúng 10 khái niệm | [8](#8-mười-khái-niệm-cốt-lõi) |

---

## 1. CRUD backend vs Core Banking

Ứng dụng CRUD thường cập nhật **trạng thái cuối cùng**:

```sql
UPDATE users SET balance = balance - 100 WHERE id = 1;
```

Sau câu lệnh đó, không ai biết 100 đồng đã đi đâu, vì sao, lúc nào. Ngân hàng **không được phép** làm vậy.

| Khía cạnh | CRUD backend | Core Banking |
| :--- | :--- | :--- |
| Thay đổi số dư | `UPDATE` ghi đè giá trị cũ | Ghi **bút toán mới**; số dư là kết quả tính lại |
| Sai sót | `UPDATE`/`DELETE` sửa thẳng | Ghi **bút toán đảo** (reversal) tham chiếu bút toán gốc |
| Kiểm toán | Không có lịch sử | Lịch sử **bất biến**, chỉ thêm |
| Một giao dịch | Có thể chỉ chạm 1 bảng | Luôn **2 vế cân bằng** (Debit == Credit) |
| Thời gian | `created_at` | `business_date` — ngày nghiệp vụ, không phải giờ máy |
| Truy cập | Client gọi thẳng API | Qua Gateway → Integration → Core |
| Cuối ngày | Không có | Có **EOD/COB**: tính lãi, thu phí, đối soát, chuyển ngày |

Năm lý do gốc, xếp theo mức độ "không thể thương lượng":

1. **Sổ cái bất biến (immutable ledger).** Mọi biến động sinh bút toán mới; không ghi đè. Đây là điều kiện để kiểm toán và tra soát về sau.
2. **Kế toán kép (double-entry).** Mỗi giao dịch có ít nhất một Debit và một Credit, tổng luôn cân. Một vế lệch = hệ thống đang sai, không phải "chuyện nhỏ".
3. **Cô lập hệ thống lõi.** Kênh số (Mobile/Web/ATM) chịu tải đọc lớn và tiếp xúc Internet; không được gọi thẳng vào Core.
4. **Ngày nghiệp vụ & EOD/COB.** Hệ thống chạy theo ngày làm việc ngân hàng, có đóng sổ cuối ngày — không phải 24/7 như CRUD.
5. **Idempotency & chịu lỗi.** Retry mạng không được tạo giao dịch trùng; sự cố không được làm mất dữ liệu.

---

## 2. Kiến trúc phân tầng

```mermaid
flowchart LR
    C["Digital Channels<br/>(Mobile / Web / ATM)"] --> G["API Gateway / BFF<br/>(TLS, Auth, Rate Limit, Routing)"]
    G --> I["Integration Layer<br/>(Mapping, Correlation ID, Idempotency, Orchestration)"]
    I -->|"Sync REST / Command"| CB["Core Banking<br/>(Apache Fineract)"]
    CB --> DB[("PostgreSQL<br/>(Single Source of Truth)")]
    I -->|"Async Events (Kafka)"| D1["Fraud Service"]
    I -->|"Async Events (Kafka)"| D2["Notification Service"]
    I -->|"Async Events (Kafka)"| D3["Data Warehouse (DWH)"]
```

| Tầng | Làm gì | Không được làm gì |
| :--- | :--- | :--- |
| **Digital Channels** | Hiển thị, thu thập ý định người dùng | Không chứa logic kế toán |
| **API Gateway / BFF** | TLS, OAuth2/JWT, rate limit, routing | Không biết nghiệp vụ tài chính |
| **Integration Layer** | Chuẩn hoá dữ liệu, `Correlation ID`, `Idempotency`, orchestration, che giấu cấu trúc Core | Không tự ghi sổ |
| **Core Banking** | Nguồn chân lý: client, product, account, transaction, sổ cái | Không phơi API ra Internet |
| **Async Downstream** | Fraud, Notification, DWH — nhận event qua Kafka | Không nằm trên đường tới hạn của giao dịch |

**Vì sao tách Integration thay vì để kênh gọi thẳng Core?**

- Core là hệ thống đắt và khó thay; đổi Core không được kéo theo đổi app Mobile.
- Kênh số cần dữ liệu tổng hợp từ nhiều nguồn; Core chỉ trả phần lõi.
- Idempotency và retry cần một chỗ trung tâm — nếu mỗi kênh tự làm thì mỗi kênh tự sai.

---

## 3. Chuỗi nghiệp vụ `Client → Product → Account → Transaction → Ledger → GL`

```mermaid
flowchart LR
    CL["Client<br/>(Khách hàng / KYC-CIF)"] -->|"Mở (1-N)"| AC["Account<br/>(Tài khoản cụ thể của Client)"]
    PR["Product<br/>(Tiết kiệm 5%/năm<br/>Vay tín chấp 12%/năm)"] -->|"Định nghĩa luật chơi (1-N)"| AC
    AC -->|"Phát sinh (1-N)"| TX["Transaction<br/>(Nạp / Rút / Chuyển khoản<br/>Giải ngân / Trả nợ)"]
    CH["Charges / Fee<br/>(Phí mở TK, phí chuyển khoản,<br/>phí phạt trả chậm)"] -->|"Áp lên"| TX
    TX -->|"Sinh ra bút toán kép (1-N)"| LE["Ledger Entries<br/>(Bút toán Nợ / Có bất biến)"]
    LE -->|"Tổng hợp theo mã tài khoản"| GL["General Ledger (GL)<br/>(Chart of Accounts)"]
```

| Thành phần | Vai trò | Ví dụ |
| :--- | :--- | :--- |
| **Client** | Chủ thể sở hữu tài khoản (KYC/CIF) | KH A, CIF `0001234` |
| **Product** | **Định nghĩa luật chơi**: lãi suất, phí, chu kỳ tính lãi, kỳ hạn, GL mapping | `Tiết kiệm 5%/năm`, `Vay tín chấp 12%/năm` |
| **Account** | Tài khoản cụ thể: kế thừa luật từ Product, gắn với một Client | TK tiết kiệm của KH A |
| **Transaction** | Sự kiện tài chính trên Account | Nạp / Rút / Chuyển / Giải ngân / Trả nợ |
| **Charges** | Phí áp lên Product hoặc Transaction | Phí mở TK, phí chuyển khoản, phí phạt |
| **Ledger** | Các dòng Debit/Credit bất biến sinh từ mỗi Transaction | `Dr 1001 10tr` / `Cr 2001 10tr` |
| **GL** | Sổ cái tổng hợp toàn ngân hàng theo Chart of Accounts | `1001`, `1101`, `2001`, `4001` |

### 3.1 Product khác Account ở đâu

Hình dung: **Product là bản thiết kế, Account là căn nhà đã xây.**

- Product giữ lãi suất, phí, kỳ hạn. Account **không** tự có lãi suất riêng.
- Đổi lãi suất của Product → mọi Account đang dùng Product đó bị ảnh hưởng (tuỳ chính sách versioning).
- Vì vậy **không hard-code lãi suất vào Account**. Đây là lỗi thiết kế phổ biến nhất của dân backend mới sang fintech.

Trong Fineract: `m_product_loan`, `m_savings_product` là Product; `m_loan`, `m_savings_account` là Account.

---

## 4. Balance vs Ledger: cái nào là sự thật

| | **Balance** (số dư) | **Ledger** (sổ cái chi tiết) |
| :--- | :--- | :--- |
| Bản chất | Con số tổng hợp tại một thời điểm | Lịch sử toàn bộ bút toán cộng/trừ |
| Mục đích | Hiển thị nhanh, tra cứu O(1) | Nguồn chân lý, kiểm toán, tính lại |
| Tính chất | **Suy ra được**, có thể cache/materialize | **Bất biến**, chỉ thêm (append-only) |
| Khi sai lệch | Không tự sửa được | Là nguồn duy nhất để tính lại |

$$\text{Balance} = \sum \text{Ledger Entries}$$

Balance là **hàm của** ledger, không phải dữ liệu độc lập. Giống như số dư cuối sao kê: nó là kết quả của danh sách giao dịch, không phải một sự thật riêng.

Hệ quả kỹ thuật:

- **Không bao giờ** `UPDATE account SET balance = ...` rồi coi đó là sự thật. Balance chỉ là bản tổng hợp lại được.
- Mọi biến động phải sinh ledger entry **trước**, balance cập nhật trong **cùng DB transaction** như một materialized view.
- Balance lệch → `SUM()` lại từ ledger là biết đúng/sai, không cần điều tra mò.
- Bút toán đã ghi **không sửa**; sai thì ghi **bút toán đảo** tham chiếu bút toán gốc.

---

## 5. Kế toán kép trong 10 phút

Nguyên tắc duy nhất cần nhớ: **Tổng Debit == Tổng Credit** cho mỗi giao dịch. Không tài khoản nào bị `UPDATE`.

### 5.1 Debit/Credit không phải "tăng/giảm"

Đây là hiểu nhầm số 1. Debit và Credit chỉ là **cột trái và cột phải của sổ**. Việc một cột làm số dư tăng hay giảm do **loại tài khoản** quyết định.

| Loại tài khoản | Hiểu đơn giản | Tăng bằng | Giảm bằng |
| :--- | :--- | :--- | :--- |
| **Asset** | Tài sản — đang có gì | **Debit** | Credit |
| **Expense** | Chi phí — tốn bao nhiêu | **Debit** | Credit |
| **Liability** | Nợ phải trả — đang nợ ai | **Credit** | Debit |
| **Equity** | Vốn chủ sở hữu | **Credit** | Debit |
| **Income** | Thu nhập — kiếm được bao nhiêu | **Credit** | Debit |

Cách đọc một bút toán, 3 bước:

1. Tra **Loại** của mã GL → biết bản chất kinh tế.
2. Xác định nghiệp vụ làm số dư **tăng hay giảm**.
3. Đối chiếu cột "Tăng bằng" → chọn Debit hoặc Credit.

Ví dụ với `2001` (Liability): khách gửi tiền → nghĩa vụ trả **tăng** → **Credit**. Khách rút tiền → nghĩa vụ **giảm** → **Debit**. Cùng một tài khoản, hai chiều ghi khác nhau.

Hằng đẳng thức kế toán: `Asset = Liability + Equity + (Income − Expense)`.

### 5.2 Chart of Accounts rút gọn (5 mã)

| Mã GL | Tên | Loại | Vì sao nó là loại đó |
| :--- | :--- | :--- | :--- |
| `1001` | Tiền mặt tại quỹ | Asset | Tiền thật trong két, dùng được ngay |
| `1101` | Dư nợ cho vay | Asset | Quyền đòi khách vay — ngân hàng sở hữu khoản phải thu này |
| `1201` | Lãi dự thu | Asset | Lãi đã phát sinh nhưng chưa thu tiền — vẫn là quyền đòi |
| `2001` | Tiền gửi khách hàng | Liability | Tiền khách gửi là **nghĩa vụ phải trả lại** |
| `4001` | Thu nhập lãi | Income | Doanh thu ngân hàng kiếm được |

Quy ước số hiệu: `1xxx` = Asset, `2xxx` = Liability, `3xxx` = Equity, `4xxx` = Income, `5xxx` = Expense. Nhìn đầu số là đoán được bản chất.

> **"Rút gọn" nghĩa là gì:** chỉ 5 mã mà 2 nghiệp vụ trong bài chạm tới. Ngân hàng thật có hàng trăm đến hàng nghìn GL account — tách theo sản phẩm, chi nhánh, loại tiền, trạng thái nợ (lãi trong hạn và lãi quá hạn là **hai mã khác nhau**). Fineract sinh mapping GL riêng cho từng product.

### 5.3 Ví dụ 0 — khách nộp tiền mặt `10,000,000`

| Mã GL | Debit | Credit | Loại thay đổi |
| :--- | ---: | ---: | :--- |
| `1001` Tiền mặt | 10,000,000 | | Asset **+10tr** — két có thêm tiền thật |
| `2001` Tiền gửi KH | | 10,000,000 | Liability **+10tr** — nợ khách tăng |
| | **10,000,000** | **10,000,000** | Cân ✔ |

Điều dễ hiểu sai: **tiền khách gửi không phải tiền của ngân hàng.** Đó là món nợ. Ngân hàng giữ hộ rồi đem cho vay lại — nhưng trên bảng cân đối, nó nằm ở cột nghĩa vụ.

### 5.4 Ví dụ 1 — giải ngân khoản vay `50,000,000 VND`

KH A được giải ngân 50tr, tiền vào thẳng tài khoản tiền gửi (không rút tiền mặt).

| # | Mã GL | Tài khoản | Debit | Credit |
| :-: | :--- | :--- | ---: | ---: |
| 1 | `1101` | Dư nợ cho vay — KH A | 50,000,000 | |
| 2 | `2001` | Tiền gửi khách hàng — KH A | | 50,000,000 |
| | | **Tổng** | **50,000,000** | **50,000,000** |

Đọc từng dòng:

- **Dòng 1** (`Dr 1101`): ngân hàng có thêm tài sản — quyền đòi A 50tr. Asset tăng → Debit.
- **Dòng 2** (`Cr 2001`): đồng thời ngân hàng nợ A 50tr vì đã hứa để tiền trong tài khoản. Liability tăng → Credit.
- Tiền không sinh từ hư không: Asset +50tr và Liability +50tr cùng lúc, bảng cân đối vẫn cân.
- **Biến thể rút tiền mặt:** dòng 2 thành `Cr 1001` — Asset giảm vì tiền thật rời két.
- **Trong Fineract:** `DISBURSEMENT` do `AccountingProcessorForLoan` sinh bút toán theo mapping `financial_activity` (`Loan portfolio` ↔ `Fund source`). Kênh Mobile/Web chỉ gửi lệnh, Core mới ghi sổ.

#### 5.4.1 "Đòi nợ" là đòi ai

| Vai | Ai đóng | Ghi ở đâu |
| :--- | :--- | :--- |
| **Con nợ** (debtor) | Khách vay A | Không có tài khoản riêng — chỉ tồn tại trong hợp đồng tín dụng |
| **Chủ nợ** (creditor) | Ngân hàng | `1101` — quyền đòi 50,000,000 |
| **Người giữ tiền hộ** | Ngân hàng (vai khác) | `2001` — nghĩa vụ trả lại 50,000,000 |

Bốn điểm dễ hiểu sai:

1. **Một khách, hai vai ngược nhau.** Cho vay: A nợ ngân hàng → `1101`. Nhận tiền gửi: ngân hàng nợ A → `2001`. Hai quan hệ pháp lý độc lập, **không triệt tiêu**: A rút sạch tiền thì `2001` = 0 nhưng `1101` vẫn 50tr.
2. **"Đòi" là quyền pháp lý, không phải hành động.** Người bị đòi duy nhất là chính A đã ký hợp đồng, theo lịch trả nợ.
3. **Khách trả gốc → `Dr 2001` / `Cr 1101`.** Quyền đòi giảm dần về 0. Trả bằng tiền mặt thì vế Debit đổi thành `1001`.
4. **Khách không trả → `1101` không biến mất.** Ngân hàng trích lập dự phòng `Dr 5001 / Cr 1291` (contra-asset). Báo cáo có **dư nợ gộp** (`1101`) và **dư nợ thuần** (`1101 − 1291`). Nợ xấu vẫn nằm trên sổ, không bị xoá.

### 5.5 Ví dụ 2 — thu lãi `500,000 VND` (2 bước)

Theo kế toán **dồn tích (accrual)**, thu lãi tách thành ghi nhận quyền thu rồi mới thu tiền thật.

**Bước 1 — dự thu tại EOD/COB** (chưa có tiền vào):

| # | Mã GL | Tài khoản | Debit | Credit |
| :-: | :--- | :--- | ---: | ---: |
| 1 | `1201` | Lãi dự thu | 500,000 | |
| 2 | `4001` | Thu nhập lãi | | 500,000 |
| | | **Tổng** | **500,000** | **500,000** |

**Bước 2 — thực thu** (trích từ tiền gửi của khách):

| # | Mã GL | Tài khoản | Debit | Credit |
| :-: | :--- | :--- | ---: | ---: |
| 1 | `2001` | Tiền gửi khách hàng — KH A | 500,000 | |
| 2 | `1201` | Lãi dự thu | | 500,000 |
| | | **Tổng** | **500,000** | **500,000** |

Vì sao phải 2 bước:

1. **Bước 1 không có tiền vào.** Lãi đã phát sinh theo kỳ nên phải ghi thu nhập ngay (`4001`); phần chưa thu nằm ở `1201` (quyền thu).
2. **Bước 2 chỉ đổi hình thức của quyền thu.** `1201` về 0, `2001` giảm 500,000. `4001` **không** ghi lại — ghi lần nữa là trùng doanh thu.
3. **Biến thể tiền mặt:** dòng 1 bước 2 thành `Dr 1001`. Hạch toán **cash basis** (bỏ dự thu) gộp còn `Dr 2001 / Cr 4001`, nhưng Core Banking chuẩn luôn dùng accrual để báo cáo đúng kỳ.

### 5.6 Kiểm tra cân đối sau cả 3 nghiệp vụ

| Hạng mục | Giá trị (VND) |
| :--- | ---: |
| Tổng Debit phát sinh (10tr + 50tr + 500k + 500k) | 61,000,000 |
| Tổng Credit phát sinh (10tr + 50tr + 500k + 500k) | 61,000,000 |
| `1001` Tiền mặt | 10,000,000 |
| `1101` Dư nợ cho vay | 50,000,000 |
| `1201` Lãi dự thu | 0 |
| `2001` Tiền gửi khách hàng | 59,500,000 |
| `4001` Thu nhập lãi | 500,000 |

Cân bằng: `Asset 60,000,000 = Liability 59,500,000 + Income 500,000`. ✔

### 5.7 Lưu ý khi triển khai

- Bút toán phải nằm **cùng DB transaction** với `Transaction` sinh ra nó. Thiếu một vế là lỗi nghiêm trọng, không phải "retry sau".
- Số tiền lưu dạng **minor unit** theo `currency.decimalPlaces` (VND = 0 chữ số thập phân), không dùng `float`.
- Mỗi bút toán mang `transaction_id` + `business_date`. `business_date` quyết định kỳ kế toán, **không** phải `created_at` — giao dịch nhập muộn vẫn phải vào đúng ngày nghiệp vụ.
- Bút toán đã ghi là **bất biến**; sửa sai = ghi bút toán đảo tham chiếu bút toán gốc.

---

## 6. EOD/COB — đóng sổ cuối ngày

Batch cuối ngày chạy theo **business date**, không theo giờ thực. 5 bước cố định:

| Bước | Việc | Nếu lỗi |
| :-: | :--- | :--- |
| 1 | **Cut-off time** — khoá ngày; giao dịch sau mốc tính sang ngày kế tiếp | Chưa khoá thì EOD không chạy được |
| 2 | **Batch jobs** — tính lãi dự thu/dự chi, thu phí định kỳ, kiểm tra nợ quá hạn | Job lỗi → chạy lại từ checkpoint, **không** chạy chồng |
| 3 | **Tổng hợp vào GL** — số liệu batch đổ vào General Ledger | GL lệch → chặn bước 5 |
| 4 | **Reconciliation** — đối soát | Cho phép chuyển ngày kèm cảnh báo (tuỳ chính sách) |
| 5 | **Business Date + 1** — mở ngày giao dịch mới | Đã chuyển ngày thì không rollback ngược được |

**EOD lỗi giữa chừng thì sao?** (câu phỏng vấn hay gặp)

EOD phải **idempotent và resumable**: mỗi job ghi trạng thái `RUNNING / COMPLETED / FAILED` theo `(business_date, job_name)`. Chạy lại bắt đầu từ job lỗi, bỏ qua job đã xong — nếu không sẽ tính lãi hai lần. **Tuyệt đối không** chuyển business date khi bước 2–3 chưa hoàn tất, vì giao dịch ngày mới sẽ trộn vào kỳ chưa đóng.

---

## 7. Settlement vs Reconciliation

| | **Settlement** (quyết toán) | **Reconciliation** (đối soát) |
| :--- | :--- | :--- |
| Bản chất | **Chuyển tiền thật** giữa các bên | **So khớp số liệu** giữa hai nguồn |
| Mục đích | Tất toán nghĩa vụ tài chính | Phát hiện thiếu / thừa / lệch |
| Phạm vi | Liên ngân hàng (NAPAS, SWIFT, VISA/Mastercard) | Core ↔ Payment Gateway / đối tác / ví điện tử |
| Kết quả | Tiền rời tài khoản tại NHNN / ngân hàng đại lý | Danh sách giao dịch khớp và không khớp |
| Thứ tự | Thường sau đối soát | Trước hoặc song song settlement |

Điểm dễ nhầm: **đối soát không làm tiền chuyển đi**, và **settlement không phát hiện sai lệch**. Hai việc khác nhau, thường do hai team khác nhau làm.

Ba loại lệch thường gặp:

| Loại lệch | Nghĩa | Xử lý |
| :--- | :--- | :--- |
| **Missing in Core** | Đối tác có, Core không có | Giao dịch rơi ở integration layer → replay |
| **Missing at partner** | Core có, đối tác không có | Gửi lại (replay) hoặc ghi bút toán đảo |
| **Amount mismatch** | Lệch số tiền/phí | Sai cấu hình charge hoặc làm tròn |

---

## 8. Mười khái niệm cốt lõi

| # | Khái niệm | Là gì | Fineract |
| :-: | :--- | :--- | :--- |
| 1 | **Customer** | Hồ sơ định danh (KYC/CIF) — chủ thể sở hữu tài khoản | `Client` |
| 2 | **Product** | Khuôn mẫu luật chơi: lãi suất, phí, kỳ hạn, GL mapping | `Product` (savings/loan) |
| 3 | **Account** | Thể hiện cụ thể của Product, gắn với một Customer | `SavingsAccount`, `LoanAccount` |
| 4 | **Transaction** | Sự kiện tài chính làm thay đổi số dư | `SavingsTransaction`, `LoanTransaction` |
| 5 | **Charges** | Phí áp lên Product hoặc Transaction | `Charge` |
| 6 | **Ledger** | Lịch sử bút toán Dr/Cr bất biến — nguồn chân lý | `acc_gl_journal_entry` |
| 7 | **General Ledger** | Sổ cái tổng hợp theo Chart of Accounts | `acc_gl_account` (cây COA) |
| 8 | **Settlement** | Quyết toán — chuyển tiền thật giữa các bên | Ngoài Fineract |
| 9 | **Reconciliation** | Đối soát — so khớp giao dịch giữa Core và đối tác | Làm ở Integration Layer |
| 10 | **EOD/COB** | Đóng sổ: cắt ngày → batch → GL → đối soát → business date +1 | Batch jobs + `business date` |

**Toàn bộ bài trong một câu:** `Customer` mở `Account` theo `Product`; `Account` phát sinh `Transaction` (có thể kèm `Charges`); `Transaction` sinh `Ledger` entries; `Ledger` tổng hợp thành `GL`; `EOD/COB` đóng kỳ, `Reconciliation` so khớp với đối tác, rồi `Settlement` chuyển tiền thật.

---

## 9. Tự kiểm tra

Trả lời được 5 câu này là nắm bài:

1. Khách nộp 10tr tiền mặt. Ghi 2 dòng bút toán nào, vì sao `2001` là Credit?
2. Vì sao `1101` là Asset mà `2001` là Liability, dù cả hai đều liên quan tới cùng một khách?
3. Balance lệch 1 đồng so với `SUM(ledger)`. Sửa cái nào, vì sao?
4. Bút toán hôm qua ghi sai. Xoá nó đi được không? Làm gì thay thế?
5. Đối tác báo có giao dịch 500k mà Core không có. Đây là settlement hay reconciliation?

<details>
<summary>Đáp án ngắn</summary>

1. `Dr 1001 10tr` / `Cr 2001 10tr`. `2001` là Liability → tăng thì Credit.
2. `1101` là **quyền đòi** khách (tài sản của ngân hàng); `2001` là **nghĩa vụ trả** khách (nợ của ngân hàng). Hai quan hệ ngược chiều trên cùng một người.
3. Sửa **balance** — nó là dữ liệu suy ra. Ledger là nguồn chân lý.
4. Không xoá. Ghi **bút toán đảo** (reversal) tham chiếu bút toán gốc.
5. Reconciliation — so khớp số liệu, chưa có tiền chuyển đi.

</details>
