# 01 — Core Banking & Nghiệp vụ nền tảng

> **Mục tiêu:** trả lời được 2 câu — (1) *vì sao* ngân hàng không làm `UPDATE balance`, (2) *đọc được* bút toán `Dr/Cr` bất kỳ mà không tra cứu.
>
> Mọi ảnh trong bài chụp từ hệ thống đang chạy trong lab (`docker compose up` + `core-flow.sh`), không phải mockup.

## 0. Bản đồ: lý thuyết ↔ thứ nhìn thấy được

| Khái niệm | Mục | Xem ở đâu trong hệ thống thật |
| :--- | :--- | :--- |
| CRUD vs Core Banking | [1](#1-crud-backend-vs-core-banking) | — (khái niệm) |
| Kiến trúc phân tầng | [2](#2-kiến-trúc-phân-tầng) | — |
| Client → Product → Account → Transaction → Ledger → GL | [3](#3-chuỗi-nghiệp-vụ) | màn hình Khách hàng, Tiết kiệm, Khoản vay |
| Balance vs Ledger | [4](#4-balance-vs-ledger-cái-nào-là-sự-thật) | số dư trên màn hình vs `GET /journalentries` |
| Debit / Credit | [5](#5-kế-toán-kép-trong-10-phút) | bảng `core-journal.sh` |
| Chart of Accounts | [5.2](#52-chart-of-accounts-rút-gọn) | màn hình *Kế toán → Biểu đồ tài khoản* |
| EOD/COB | [6](#6-eodcob--đóng-sổ-cuối-ngày) | — (batch, chưa bật trong lab) |
| Settlement vs Reconciliation | [7](#7-settlement-vs-reconciliation) | — |

---

## 1. CRUD backend vs Core Banking

Ứng dụng CRUD cập nhật **trạng thái cuối cùng**:

```sql
UPDATE users SET balance = balance - 100 WHERE id = 1;
```

Sau câu lệnh đó không ai biết 100 đồng đi đâu, vì sao, lúc nào. Ngân hàng không được phép làm vậy.

| Khía cạnh | CRUD backend | Core Banking |
| :--- | :--- | :--- |
| Đổi số dư | `UPDATE` ghi đè | Ghi **bút toán mới**; số dư là kết quả tính lại |
| Sai sót | `UPDATE`/`DELETE` sửa thẳng | Ghi **bút toán đảo** tham chiếu bút toán gốc |
| Kiểm toán | Không có lịch sử | Lịch sử **bất biến**, chỉ thêm |
| Một giao dịch | Có thể chạm 1 bảng | Luôn **2 vế cân bằng** |
| Thời gian | `created_at` | `business_date` — ngày nghiệp vụ |
| Truy cập | Client gọi thẳng API | Gateway → Integration → Core |
| Cuối ngày | Không có | **EOD/COB**: tính lãi, thu phí, đối soát, chuyển ngày |

Năm lý do gốc, xếp theo mức "không thể thương lượng":

1. **Sổ cái bất biến.** Mọi biến động sinh bút toán mới; không ghi đè. Điều kiện để kiểm toán và tra soát.
2. **Kế toán kép.** Mỗi giao dịch có ít nhất một Debit và một Credit, tổng luôn cân. Lệch một vế = hệ thống sai.
3. **Cô lập hệ thống lõi.** Kênh số chịu tải đọc lớn và tiếp xúc Internet; không gọi thẳng Core.
4. **Ngày nghiệp vụ & EOD/COB.** Chạy theo ngày làm việc ngân hàng, có đóng sổ — không phải 24/7.
5. **Idempotency & chịu lỗi.** Retry mạng không được tạo giao dịch trùng.

---

## 2. Kiến trúc phân tầng

```mermaid
flowchart LR
    C["Digital Channels<br/>(Mobile / Web / ATM)"] --> G["API Gateway / BFF<br/>(TLS, Auth, Rate Limit)"]
    G --> I["Integration Layer<br/>(Mapping, Correlation ID, Idempotency)"]
    I -->|"Sync REST / Command"| CB["Core Banking<br/>(Apache Fineract)"]
    CB --> DB[("PostgreSQL<br/>Single Source of Truth")]
    I -->|"Async Events (Kafka)"| D1["Fraud"]
    I -->|"Async Events (Kafka)"| D2["Notification"]
    I -->|"Async Events (Kafka)"| D3["Data Warehouse"]
```

| Tầng | Làm gì | Không được làm |
| :--- | :--- | :--- |
| **Digital Channels** | Hiển thị, thu ý định người dùng | Không chứa logic kế toán |
| **API Gateway / BFF** | TLS, OAuth2/JWT, rate limit, routing | Không biết nghiệp vụ tài chính |
| **Integration Layer** | Chuẩn hoá, `Correlation ID`, `Idempotency`, orchestration | Không tự ghi sổ |
| **Core Banking** | Nguồn chân lý: client, product, account, transaction, sổ cái | Không phơi API ra Internet |
| **Async Downstream** | Fraud, Notification, DWH qua Kafka | Không nằm trên đường tới hạn |

**Vì sao tách Integration thay vì để kênh gọi thẳng Core?**

- Core đắt và khó thay; đổi Core không được kéo theo đổi app Mobile.
- Kênh cần dữ liệu tổng hợp từ nhiều nguồn; Core chỉ trả phần lõi.
- Idempotency/retry cần một chỗ trung tâm — mỗi kênh tự làm thì mỗi kênh tự sai.

> Lab hiện chạy **Core + PostgreSQL + UI** (bỏ qua Gateway/Integration): đủ để học nghiệp vụ, chưa đủ để học bảo mật biên.

---

## 3. Chuỗi nghiệp vụ

```mermaid
flowchart LR
    CL["Client<br/>(KYC/CIF)"] -->|"mở (1-N)"| AC["Account<br/>(TK của Client)"]
    PR["Product<br/>(Tiết kiệm 5%/năm<br/>Vay 12%/năm)"] -->|"luật chơi (1-N)"| AC
    AC -->|"phát sinh (1-N)"| TX["Transaction<br/>(nạp/rút/giải ngân/trả nợ)"]
    CH["Charges / Fee"] -->|"áp lên"| TX
    TX -->|"sinh bút toán kép"| LE["Ledger Entries<br/>(Nợ / Có, bất biến)"]
    LE -->|"tổng hợp theo mã"| GL["General Ledger<br/>(Chart of Accounts)"]
```

| Thành phần | Vai trò | Ví dụ trong lab |
| :--- | :--- | :--- |
| **Client** | Chủ thể sở hữu tài khoản | `Lab Customer A 13910` (id 39) |
| **Product** | Khuôn: lãi suất, phí, kỳ hạn, GL mapping | `Lab Savings 13910` (5%/năm), `Lab Loan 13910` (12%/năm) |
| **Account** | Thể hiện cụ thể, gắn một Client | tài khoản tiết kiệm 13, khoản vay 9 |
| **Transaction** | Sự kiện tài chính | `S25` nạp 1.000, `L21` trả 500 |
| **Charges** | Phí trên Product/Transaction | chưa dùng trong lab |
| **Ledger** | Dòng Debit/Credit bất biến | `Dr 1001 1.000` / `Cr 2001 1.000` |
| **GL** | Sổ cái tổng hợp | `1001`, `1101`, `2001`, `4001`, `5001` |

### 3.1 Nhìn thấy trong giao diện

**Client** là bản ghi định danh. Màn hình *Khách hàng* liệt kê đúng những gì API trả:

<img src="images/ui/03-clients.webp" width="820" alt="Danh sách khách hàng trong hệ thống thật">

**Account** là nơi tiền thực sự nằm. Mở một tài khoản tiết kiệm:

<img src="images/ui/04-savings.webp" width="820" alt="Chi tiết tài khoản tiết kiệm, số dư 800">

Đọc màn hình này theo 3 tầng:

| Trên màn hình | Thuộc tầng | Ghi chú |
| :--- | :--- | :--- |
| `Lab Savings 13910` (sản phẩm) | Product | lãi suất/kỳ hạn nằm ở đây, không ở account |
| `000000013` (số tài khoản) | Account | thực thể của Client 39 |
| `Số dư hiện tại $800.00` | Balance | **suy ra** từ ledger, không phải cột được `UPDATE` |

> Dữ liệu gốc từ API vẫn tiếng Anh (`Active`, `Head Office`); bản dịch chỉ đổi nhãn giao diện.

### 3.2 Product khác Account ở đâu

**Product là bản thiết kế, Account là căn nhà đã xây.**

- Product giữ lãi suất, phí, kỳ hạn. Account **không** có lãi suất riêng.
- Đổi Product → mọi Account dùng Product đó chịu ảnh hưởng (tuỳ versioning).
- Vì vậy **không hard-code lãi suất vào Account**. Đây là lỗi phổ biến nhất của backend dev mới sang fintech.

Trong Fineract: `m_product_loan`, `m_savings_product` là Product; `m_loan`, `m_savings_account` là Account.

---

## 4. Balance vs Ledger: cái nào là sự thật

| | **Balance** | **Ledger** |
| :--- | :--- | :--- |
| Bản chất | số tổng hợp tại một thời điểm | lịch sử toàn bộ bút toán |
| Mục đích | hiển thị nhanh, O(1) | nguồn chân lý, kiểm toán |
| Tính chất | **suy ra được**, cache/materialize | **bất biến**, append-only |
| Khi lệch | không tự sửa | dùng để tính lại |

$$\text{Balance} = \sum \text{Ledger Entries}$$

Balance là **hàm của** ledger, không phải dữ liệu độc lập — giống số dư cuối sao kê: kết quả của danh sách giao dịch, không phải sự thật riêng.

Hệ quả kỹ thuật:

- **Không bao giờ** `UPDATE account SET balance = ...` rồi coi là sự thật.
- Mọi biến động ghi ledger **trước**, balance cập nhật trong **cùng DB transaction** như materialized view.
- Balance lệch → `SUM()` lại từ ledger là biết đúng/sai.
- Bút toán đã ghi **không sửa**; sai thì ghi **bút toán đảo**.

Con số `$800.00` ở màn hình trên là kết quả của đúng 2 dòng ledger: nạp 1.000 (`S25`) và rút 200 (`S26`). Xoá cache, tính lại từ journal, vẫn ra 800.

---

## 5. Kế toán kép trong 10 phút

Nguyên tắc duy nhất: **Tổng Debit == Tổng Credit** cho mỗi giao dịch. Không tài khoản nào bị `UPDATE`.

### 5.1 Debit/Credit không phải "tăng/giảm"

Hiểu nhầm số 1. Debit/Credit chỉ là **cột trái và cột phải của sổ**; chiều tăng/giảm do **loại tài khoản** quyết định.

| Loại | Hiểu đơn giản | Tăng bằng | Giảm bằng |
| :--- | :--- | :--- | :--- |
| **Asset** | đang có gì | **Debit** | Credit |
| **Expense** | tốn bao nhiêu | **Debit** | Credit |
| **Liability** | đang nợ ai | **Credit** | Debit |
| **Equity** | vốn chủ | **Credit** | Debit |
| **Income** | kiếm được bao nhiêu | **Credit** | Debit |

Ba bước đọc một bút toán:

1. Tra **loại** của mã GL → biết bản chất kinh tế.
2. Xác định nghiệp vụ làm số dư **tăng hay giảm**.
3. Đối chiếu cột "Tăng bằng" → chọn Debit hoặc Credit.

Ví dụ `2001` (Liability): khách gửi tiền → nghĩa vụ trả **tăng** → **Credit**. Khách rút → nghĩa vụ **giảm** → **Debit**. Cùng tài khoản, hai chiều ghi khác nhau.

Hằng đẳng thức: `Asset = Liability + Equity + (Income − Expense)`.

### 5.2 Chart of Accounts rút gọn

Đây là **5 tài khoản thật** trong DB lab — *Kế toán → Biểu đồ tài khoản*:

<img src="images/ui/05-chart-of-accounts.webp" width="820" alt="Chart of Accounts với 5 tài khoản GL">

| Mã GL | Tên | Loại | Vì sao loại đó |
| :--- | :--- | :--- | :--- |
| `1001` | Tiền mặt tại quỹ | Asset | tiền thật trong két, dùng được ngay |
| `1101` | Dư nợ cho vay | Asset | quyền đòi khách vay |
| `2001` | Tiền gửi khách hàng | Liability | tiền khách gửi là **nghĩa vụ trả lại** |
| `4001` | Thu nhập lãi | Income | doanh thu ngân hàng kiếm được |
| `5001` | Chi phí lãi | Expense | lãi phải trả khách gửi |

Mục 5.5 dùng thêm `1201 Lãi dự thu` (Asset) để minh hoạ kế toán dồn tích — mã này **không** được tạo trong lab, vì `core-flow.sh` không chạy nghiệp vụ accrual.

Quy ước số hiệu: `1xxx` Asset, `2xxx` Liability, `3xxx` Equity, `4xxx` Income, `5xxx` Expense. Nhìn đầu số là đoán được bản chất.

> Ngân hàng thật có hàng trăm đến hàng nghìn GL — tách theo sản phẩm, chi nhánh, loại tiền, trạng thái nợ (lãi trong hạn và lãi quá hạn là **hai mã khác nhau**). Fineract sinh mapping GL riêng cho từng product.

### 5.3 Ví dụ 0 — khách nộp tiền mặt `10,000,000`

| Mã GL | Debit | Credit | Thay đổi |
| :--- | ---: | ---: | :--- |
| `1001` Tiền mặt | 10,000,000 | | Asset **+10tr** |
| `2001` Tiền gửi KH | | 10,000,000 | Liability **+10tr** |
| | **10,000,000** | **10,000,000** | Cân ✔ |

Điều dễ hiểu sai: **tiền khách gửi không phải tiền của ngân hàng.** Đó là món nợ; ngân hàng giữ hộ rồi cho vay lại, nhưng trên bảng cân đối nó nằm ở cột nghĩa vụ.

### 5.4 Ví dụ 1 — giải ngân `50,000,000`

Tiền vào thẳng tài khoản tiền gửi (không rút tiền mặt):

| # | Mã GL | Tài khoản | Debit | Credit |
| :-: | :--- | :--- | ---: | ---: |
| 1 | `1101` | Dư nợ cho vay — KH A | 50,000,000 | |
| 2 | `2001` | Tiền gửi KH — KH A | | 50,000,000 |
| | | **Tổng** | **50,000,000** | **50,000,000** |

- **Dòng 1**: ngân hàng có thêm tài sản — quyền đòi A 50tr. Asset tăng → Debit.
- **Dòng 2**: đồng thời nợ A 50tr vì đã hứa giữ tiền trong tài khoản. Liability tăng → Credit.
- Asset +50tr và Liability +50tr cùng lúc → bảng cân đối vẫn cân.
- **Biến thể rút tiền mặt:** dòng 2 thành `Cr 1001` (Asset giảm vì tiền rời két).
- **Trong Fineract:** `DISBURSEMENT` do `AccountingProcessorForLoan` sinh theo mapping `financial_activity` (`Loan portfolio` ↔ `Fund source`).

#### 5.4.1 "Đòi nợ" là đòi ai

| Vai | Ai đóng | Ghi ở đâu |
| :--- | :--- | :--- |
| **Con nợ** | khách A | không có tài khoản riêng — nằm trong hợp đồng tín dụng |
| **Chủ nợ** | ngân hàng | `1101` — quyền đòi 50,000,000 |
| **Người giữ tiền hộ** | ngân hàng (vai khác) | `2001` — nghĩa vụ trả lại 50,000,000 |

Bốn điểm dễ hiểu sai:

1. **Một khách, hai vai ngược nhau.** Cho vay: A nợ ngân hàng → `1101`. Nhận tiền gửi: ngân hàng nợ A → `2001`. Hai quan hệ pháp lý độc lập, **không triệt tiêu**: A rút sạch tiền thì `2001` = 0 nhưng `1101` vẫn 50tr.
2. **"Đòi" là quyền pháp lý, không phải hành động.** Người bị đòi duy nhất là chính A đã ký hợp đồng, theo lịch trả nợ.
3. **Trả gốc → `Dr 2001` / `Cr 1101`.** Quyền đòi giảm về 0. Trả bằng tiền mặt thì vế Debit đổi thành `1001`.
4. **Không trả → `1101` không biến mất.** Ngân hàng trích lập dự phòng `Dr 5001 / Cr 1291` (contra-asset); báo cáo có **dư nợ gộp** và **dư nợ thuần**. Nợ xấu vẫn nằm trên sổ.

### 5.5 Ví dụ 2 — thu lãi `500,000` (2 bước)

Theo kế toán **dồn tích**, thu lãi tách thành ghi nhận quyền thu rồi mới thu tiền thật.

**Bước 1 — dự thu tại EOD** (chưa có tiền vào):

| # | Mã GL | Debit | Credit |
| :-: | :--- | ---: | ---: |
| 1 | `1201` Lãi dự thu | 500,000 | |
| 2 | `4001` Thu nhập lãi | | 500,000 |

**Bước 2 — thực thu** (trích từ tiền gửi khách):

| # | Mã GL | Debit | Credit |
| :-: | :--- | ---: | ---: |
| 1 | `2001` Tiền gửi KH | 500,000 | |
| 2 | `1201` Lãi dự thu | | 500,000 |

Vì sao 2 bước:

1. **Bước 1 không có tiền vào.** Lãi đã phát sinh theo kỳ nên ghi thu nhập ngay (`4001`); phần chưa thu nằm ở `1201`.
2. **Bước 2 chỉ đổi hình thức của quyền thu.** `1201` về 0, `2001` giảm 500.000. `4001` **không** ghi lại — ghi nữa là trùng doanh thu.
3. **Biến thể tiền mặt:** dòng 1 bước 2 thành `Dr 1001`. Cash basis gộp còn `Dr 2001 / Cr 4001`, nhưng Core chuẩn dùng accrual.

### 5.6 Kiểm tra cân đối sau cả 3 nghiệp vụ

| Hạng mục | Giá trị |
| :--- | ---: |
| Tổng Debit phát sinh | 61,000,000 |
| Tổng Credit phát sinh | 61,000,000 |
| `1001` Tiền mặt | 10,000,000 |
| `1101` Dư nợ cho vay | 50,000,000 |
| `1201` Lãi dự thu | 0 |
| `2001` Tiền gửi khách hàng | 59,500,000 |
| `4001` Thu nhập lãi | 500,000 |

`Asset 60,000,000 = Liability 59,500,000 + Income 500,000` ✔

### 5.7 Bút toán thật do Fineract sinh

Không cần tin lý thuyết — chạy `make core-journal` trên lab:

```text
DATE        GL    ACCOUNT                        TYPE     AMOUNT
2026-12-01  2001  Customer Savings Control       CREDIT     1000.00   ← nạp 1.000
2026-12-01  1001  Cash at Vault                  DEBIT      1000.00
2026-12-01  2001  Customer Savings Control       DEBIT       200.00   ← rút 200
2026-12-01  1001  Cash at Vault                  CREDIT      200.00
2026-12-01  1101  Loan Portfolio                 DEBIT      5000.00   ← giải ngân
2026-12-01  1001  Cash at Vault                  CREDIT     5000.00
2026-12-01  1101  Loan Portfolio                 CREDIT      403.94   ← trả nợ: gốc
2026-12-01  4001  Interest Income                CREDIT       96.06   ← trả nợ: lãi
2026-12-01  1001  Cash at Vault                  DEBIT       500.00
```

Đúng như lý thuyết: `Dr 1001 / Cr 2001` khi nạp, `Dr 1101 / Cr 1001` khi giải ngân. Kênh không ghi bút toán nào — Core tự sinh.

### 5.8 Lưu ý triển khai

- Bút toán phải nằm **cùng DB transaction** với Transaction sinh ra nó. Thiếu một vế là lỗi nghiêm trọng.
- Số tiền lưu dạng **minor unit** theo `currency.decimalPlaces` (VND = 0), không dùng `float`.
- Mỗi bút toán mang `transaction_id` + `business_date`. `business_date` quyết định kỳ kế toán, không phải `created_at`.
- Bút toán đã ghi là **bất biến**; sửa sai = ghi bút toán đảo.

---

## 6. EOD/COB — đóng sổ cuối ngày

Batch cuối ngày chạy theo **business date**, không theo giờ thực.

| Bước | Việc | Nếu lỗi |
| :-: | :--- | :--- |
| 1 | **Cut-off** — khoá ngày; giao dịch sau mốc sang ngày kế | chưa khoá thì EOD không chạy |
| 2 | **Batch jobs** — tính lãi dự thu/dự chi, thu phí, kiểm tra quá hạn | chạy lại từ checkpoint, **không** chạy chồng |
| 3 | **Tổng hợp vào GL** | GL lệch → chặn bước 5 |
| 4 | **Reconciliation** — đối soát | được phép chuyển ngày kèm cảnh báo |
| 5 | **Business Date + 1** | đã chuyển ngày thì không rollback |

**EOD lỗi giữa chừng?** (câu phỏng vấn hay gặp)

EOD phải **idempotent và resumable**: mỗi job ghi trạng thái `RUNNING / COMPLETED / FAILED` theo `(business_date, job_name)`. Chạy lại bắt đầu từ job lỗi, bỏ qua job đã xong — nếu không sẽ tính lãi hai lần. **Tuyệt đối không** chuyển business date khi bước 2–3 chưa xong.

---

## 7. Settlement vs Reconciliation

| | **Settlement** (quyết toán) | **Reconciliation** (đối soát) |
| :--- | :--- | :--- |
| Bản chất | **chuyển tiền thật** giữa các bên | **so khớp số liệu** giữa hai nguồn |
| Mục đích | tất toán nghĩa vụ tài chính | phát hiện thiếu/thừa/lệch |
| Phạm vi | liên ngân hàng (NAPAS, SWIFT, VISA) | Core ↔ Payment Gateway / đối tác |
| Kết quả | tiền rời tài khoản tại NHNN/đại lý | danh sách khớp và không khớp |
| Thứ tự | thường sau đối soát | trước hoặc song song settlement |

Điểm dễ nhầm: **đối soát không làm tiền chuyển đi**, và **settlement không phát hiện sai lệch**. Hai việc khác nhau, thường hai team khác nhau làm.

| Loại lệch | Nghĩa | Xử lý |
| :--- | :--- | :--- |
| **Missing in Core** | đối tác có, Core không | giao dịch rơi ở integration → replay |
| **Missing at partner** | Core có, đối tác không | gửi lại hoặc ghi bút toán đảo |
| **Amount mismatch** | lệch số tiền/phí | sai cấu hình charge hoặc làm tròn |

---

## 8. Mười khái niệm cốt lõi

| # | Khái niệm | Là gì | Fineract |
| :-: | :--- | :--- | :--- |
| 1 | **Customer** | hồ sơ định danh (KYC/CIF) | `Client` |
| 2 | **Product** | khuôn: lãi suất, phí, kỳ hạn, GL mapping | `Product` (savings/loan) |
| 3 | **Account** | thể hiện cụ thể của Product | `SavingsAccount`, `LoanAccount` |
| 4 | **Transaction** | sự kiện tài chính đổi số dư | `SavingsTransaction`, `LoanTransaction` |
| 5 | **Charges** | phí trên Product/Transaction | `Charge` |
| 6 | **Ledger** | bút toán Dr/Cr bất biến | `acc_gl_journal_entry` |
| 7 | **General Ledger** | sổ cái tổng hợp theo COA | `acc_gl_account` |
| 8 | **Settlement** | quyết toán, chuyển tiền thật | ngoài Fineract |
| 9 | **Reconciliation** | đối soát với đối tác | Integration Layer |
| 10 | **EOD/COB** | cắt ngày → batch → GL → đối soát → +1 | batch jobs + business date |

**Cả bài trong một câu:** `Customer` mở `Account` theo `Product`; `Account` phát sinh `Transaction` (có thể kèm `Charges`); `Transaction` sinh `Ledger`; `Ledger` tổng hợp thành `GL`; `EOD/COB` đóng kỳ, `Reconciliation` so khớp, `Settlement` chuyển tiền thật.

---

## 9. Tự kiểm tra

1. Khách nộp 10tr tiền mặt. Ghi 2 dòng nào, vì sao `2001` là Credit?
2. Vì sao `1101` là Asset mà `2001` là Liability, dù cùng một khách?
3. Balance lệch 1 đồng so với `SUM(ledger)`. Sửa cái nào, vì sao?
4. Bút toán hôm qua ghi sai. Xoá được không? Làm gì thay thế?
5. Đối tác báo có giao dịch 500k mà Core không có. Settlement hay reconciliation?
6. Mở màn hình tiết kiệm thấy `$800.00`. Nếu DB mất cột balance thì con số đó lấy lại được không, từ đâu?

<details>
<summary>Đáp án ngắn</summary>

1. `Dr 1001 10tr` / `Cr 2001 10tr`. `2001` là Liability → tăng thì Credit.
2. `1101` là **quyền đòi** khách (tài sản); `2001` là **nghĩa vụ trả** khách (nợ). Hai quan hệ ngược chiều trên cùng một người.
3. Sửa **balance** — dữ liệu suy ra. Ledger là nguồn chân lý.
4. Không xoá. Ghi **bút toán đảo** tham chiếu bút toán gốc.
5. Reconciliation — so khớp số liệu, chưa có tiền chuyển đi.
6. Được: `SUM()` các bút toán của tài khoản 13 trong `acc_gl_journal_entry` → 1.000 − 200 = 800.

</details>
