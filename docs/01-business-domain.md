# 01 — Kiến trúc Core Banking & Miền nghiệp vụ (Business Domain)

## 1. Core Banking vs CRUD Backend

Một ứng dụng CRUD thông thường cập nhật trực tiếp trạng thái (ví dụ `UPDATE users SET balance = balance - 100`). Trong ngân hàng, mô hình này không đáp ứng được vì 5 lý do cốt lõi:

1. **Sổ cái bất biến (No In-place Update / Immutable Ledger):** Mọi biến động số dư phải tạo ra bút toán mới, không ghi đè dữ liệu cũ để đảm bảo Audit Trail.
2. **Kế toán kép (Double-entry Accounting):** Mỗi giao dịch luôn có bút toán **Nợ (Debit)** và **Có (Credit)** cân bằng (tổng bằng 0).
3. **Cách ly hệ thống lõi (Network & Security Isolation):** Kênh số (Mobile/Web/ATM) có tải đọc lớn và tiếp xúc trực tiếp với Internet, không được phép gọi thẳng vào Core Banking.
4. **Chu trình ngày nghiệp vụ (Business Date & EOD/COB):** Hệ thống vận hành theo ngày làm việc ngân hàng và có quy trình đóng sổ cuối ngày (tính lãi, thu phí, đối soát, chuyển ngày).
5. **Tính nhất quán & Chịu lỗi (Idempotency & Reliability):** Giao dịch không được trùng lặp khi retry (`Idempotency`) và không được mất dữ liệu khi sự cố.

---

## 2. Sơ đồ phân tầng kiến trúc (`Channel → Gateway → Integration → Core → Downstream`)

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

### Vai trò từng tầng
* **Digital Channels (Mobile / Web / ATM):** Giao diện tương tác với khách hàng, không chứa logic kế toán.
* **API Gateway / BFF:** Cửa ngõ bảo mật (TLS, OAuth2/JWT, Rate Limiting, Routing).
* **Integration Layer:** Lớp đệm giữa kênh số và Core; chuẩn hóa dữ liệu, gắn `Correlation ID`, xử lý `Idempotency`, điều phối luồng và che giấu cấu trúc nội bộ của Core.
* **Core Banking (Apache Fineract + PostgreSQL):** Nguồn chân lý duy nhất (Single Source of Truth) về khách hàng, sản phẩm tài chính, tài khoản, giao dịch và sổ cái kế toán.
* **Async Downstream (Fraud, Notification, DWH):** Nhận sự kiện bất đồng bộ qua Kafka để xử lý cảnh báo gian lận, gửi thông báo và phân tích dữ liệu mà không làm chậm luồng giao dịch chính.

---

## 3. Sơ đồ nghiệp vụ (`Client → Product → Account → Transaction → Ledger → GL`)

```mermaid
flowchart LR
    CL["Client<br/>(Khách hàng / KYC-CIF)"] -->|"Mở (1-N)"| AC["Account<br/>(Tài khoản cụ thể của Client)"]
    PR["Product<br/>(Tiết kiệm 5%/năm<br/>Vay tín chấp 12%/năm)"] -->|"Định nghĩa luật chơi (1-N)"| AC
    AC -->|"Phát sinh (1-N)"| TX["Transaction<br/>(Nạp / Rút / Chuyển khoản<br/>Giải ngân / Trả nợ)"]
    CH["Charges / Fee<br/>(Phí mở TK, phí chuyển khoản,<br/>phí phạt trả chậm)"] -->|"Áp lên"| TX
    TX -->|"Sinh ra bút toán kép (1-N)"| LE["Ledger Entries<br/>(Bút toán Nợ / Có bất biến)"]
    LE -->|"Tổng hợp theo mã tài khoản"| GL["General Ledger (GL)<br/>(Chart of Accounts)"]
```

### Ý nghĩa từng thành phần nghiệp vụ

| Thành phần | Vai trò | Ví dụ |
| :--- | :--- | :--- |
| **Client** | Chủ thể sở hữu tài khoản (định danh KYC/CIF) | KH A, CIF `0001234` |
| **Product** | **Định nghĩa luật chơi**: lãi suất, phí, chu kỳ tính lãi, kỳ hạn, tài khoản GL liên kết | `Tiết kiệm 5%/năm`, `Vay tín chấp 12%/năm` |
| **Account** | Tài khoản cụ thể: **kế thừa luật từ Product**, gắn với **một Client** | `TK tiết kiệm của KH A` |
| **Transaction** | Sự kiện tài chính phát sinh trên Account | Nạp / Rút / Chuyển khoản / Giải ngân / Trả nợ |
| **Charges / Fee** | Phí áp lên sản phẩm hoặc giao dịch | Phí mở TK, phí chuyển khoản, phí phạt trả chậm |
| **Ledger** | Các dòng bút toán **Debit / Credit** bất biến sinh ra từ mỗi Transaction | `Dr 1001 10tr` / `Cr 2001 10tr` |
| **General Ledger (GL)** | Sổ cái tổng hợp toàn ngân hàng theo Chart of Accounts | `1001`, `1101`, `2001`, `4001`… |

**Điểm mấu chốt về Product:** `Product` là nơi duy nhất định nghĩa luật, `Account` **không** tự có lãi suất riêng. Sửa lãi suất của Product → mọi Account đang dùng Product đó chịu ảnh hưởng (tuỳ chính sách version). Đây là lý do không được hard-code lãi suất vào Account.

### 3.1 Ledger khác Balance như thế nào

| | **Balance** (số dư) | **Ledger** (sổ cái chi tiết) |
| :--- | :--- | :--- |
| Bản chất | Con số tổng hợp tại một thời điểm | Lịch sử toàn bộ bút toán cộng/trừ |
| Mục đích | Hiển thị nhanh cho người dùng, tra cứu O(1) | Nguồn chân lý, kiểm toán, tính lại |
| Tính chất | **Suy ra được**, có thể cache/materialize | **Bất biến**, chỉ thêm (append-only) |
| Khi sai lệch | Không tự sửa được | Là nguồn duy nhất để tính lại |

Quan hệ: $\text{Balance} = \sum \text{Ledger Entries}$ — balance là **hàm của** ledger, không phải dữ liệu độc lập.

Hệ quả kỹ thuật:

* **Không bao giờ** `UPDATE account SET balance = ...` rồi coi đó là sự thật. Balance chỉ là bản tổng hợp lại được.
* Mọi biến động phải sinh ledger entry trước, balance cập nhật cùng DB transaction như một **materialized view**.
* Balance lệch → chỉ cần `SUM()` lại từ ledger là biết đúng/sai, không cần điều tra mò.
* Bút toán đã ghi không sửa; sai thì ghi **bút toán đảo (reversal)** tham chiếu bút toán gốc.

---

## 4. Bút toán Double-entry: Giải ngân khoản vay & Thu lãi

Nguyên tắc bắt buộc: **Tổng Debit == Tổng Credit** cho mỗi `Transaction`. Không có tài khoản nào bị `UPDATE` — sai sót được xử lý bằng **bút toán đảo (reversal)**, giữ nguyên lịch sử.

### 4.1 Chart of Accounts rút gọn dùng trong ví dụ

| Mã GL | Tên tài khoản | Loại | Ý nghĩa loại tài khoản | Chiều làm tăng số dư |
| :--- | :--- | :--- | :--- | :--- |
| `1001` | Tiền mặt tại quỹ (Cash) | Asset | **Tài sản** — thứ ngân hàng đang sở hữu, có quyền thu hồi hoặc sử dụng | Debit |
| `1101` | Dư nợ cho vay (Loan Portfolio) | Asset | **Tài sản** — quyền đòi nợ khách vay; ngân hàng sở hữu khoản phải thu này | Debit |
| `1201` | Lãi dự thu (Interest Receivable) | Asset | **Tài sản** — lãi đã phát sinh theo kỳ nhưng chưa thu được tiền; vẫn là quyền đòi | Debit |
| `2001` | Tiền gửi khách hàng (Customer Deposit) | Liability | **Nợ phải trả** — tiền khách gửi là nghĩa vụ ngân hàng phải trả lại khách | Credit |
| `4001` | Thu nhập lãi (Interest Income) | Income | **Thu nhập** — doanh thu ngân hàng kiếm được, làm tăng vốn chủ sở hữu | Credit |

Quy ước số dư: **Asset / Expense** tăng bên **Debit**; **Liability / Equity / Income** tăng bên **Credit**.
| Loại | Hiểu đơn giản | Tăng bằng | Giảm |
|---|---|---|---|
| **Asset** | Tài sản | **Debit** | credit |
| **Expense** | Chi phí | **Debit** | credit |
| **Liability** | Nợ phải trả | **Credit** | debit |
| **Equity** | Vốn chủ sở hữu | **Credit** | debit |
| **Income/Revenue** | Thu nhập/doanh thu | **Credit** | debit |
> **Chú thích — hiểu cả bảng trong 5 ý:**
>
> 1. **Bảng này là từ điển, không phải dữ liệu.** Bút toán chỉ ghi mã (`1101`); bảng nói mã đó *là loại gì* và *tăng bên nào*. Thiếu bảng thì `Dr 1101` vô nghĩa với người đọc.
> 2. **Cột "Loại" là cột quyết định.** Debit/Credit **không** có nghĩa tăng/giảm — chúng chỉ là cột trái/phải của sổ. Tăng hay giảm do Loại quyết định, nên cột "Chiều làm tăng" chỉ là hệ quả để khỏi phải nhớ.
> 3. **Quy ước mã số phản ánh loại:** `1xxx` = Asset, `2xxx` = Liability, `3xxx` = Equity, `4xxx` = Income, `5xxx` = Expense. Nhìn đầu số đoán được bản chất.
> 4. **"Rút gọn" = chỉ 5 mã mà 2 nghiệp vụ trong bài chạm tới.** Ngân hàng thật có hàng trăm đến hàng nghìn GL account: tách theo sản phẩm, chi nhánh, loại tiền, trạng thái nợ (lãi trong hạn và lãi quá hạn là **hai mã khác nhau**). Fineract sinh mapping GL riêng cho từng product.
> 5. **Đọc bảng theo 3 bước:** (1) tra **Loại** → biết bản chất kinh tế; (2) xác định nghiệp vụ làm số dư **tăng hay giảm**; (3) đối chiếu **Chiều làm tăng** → chọn đúng cột Debit/Credit.
>
> Ví dụ áp dụng với `2001` (Liability): khách gửi tiền → nghĩa vụ tăng → **Credit**; khách rút/trả nợ → nghĩa vụ giảm → **Debit**. Cùng một tài khoản, hai chiều ghi khác nhau — vì Loại cố định còn nghiệp vụ thì thay đổi.

### 4.1.1 Ví dụ ngắn: nộp tiền mặt `10,000,000`

| Mã GL | Debit | Credit | Loại thay đổi |
| :--- | ---: | ---: | :--- |
| `1001` Tiền mặt | 10,000,000 | | Asset +10tr — két có thêm tiền thật |
| `2001` Tiền gửi KH | | 10,000,000 | Liability +10tr — nợ khách thêm |

> **Chú thích 1 — tiền khách gửi không phải tiền của ngân hàng.** Đó là món nợ (Liability): ngân hàng giữ hộ rồi đem cho vay lại. Coi số dư khách gửi là tài sản ngân hàng là sai ngay bảng cân đối.
>
> **Chú thích 2 — mỗi loại trả lời một câu hỏi.** Asset = *đang có gì*; Liability = *đang nợ ai*; Income = *kiếm được bao nhiêu*; Expense = *tốn bao nhiêu*; Equity = *còn lại thực sự của cổ đông*. Hằng đẳng thức: `Asset = Liability + Equity + (Income − Expense)`.
>
> **Chú thích 3 — cùng là Asset nhưng khác thanh khoản.** `1001` dùng được ngay; `1101`/`1201` chỉ là quyền đòi, phải chờ khách trả. `2001` tăng cả khi khách nộp tiền lẫn khi khách vay — vì cả hai đều làm nghĩa vụ trả tăng.

### 4.2 Nghiệp vụ 1 — Giải ngân khoản vay `50,000,000 VND`

Khách hàng A được giải ngân khoản vay `50,000,000 VND`, tiền vào thẳng tài khoản tiền gửi của A (không rút tiền mặt).

| # | Mã GL | Tài khoản | Debit (VND) | Credit (VND) |
| :-: | :--- | :--- | ---: | ---: |
| 1 | `1101` | Dư nợ cho vay — KH A | 50,000,000 | |
| 2 | `2001` | Tiền gửi khách hàng — KH A | | 50,000,000 |
| | | **Tổng** | **50,000,000** | **50,000,000** |

> **Chú thích — đọc từng dòng:**
>
> * Dòng 1 (`Dr 1101`): ngân hàng có thêm **tài sản** là quyền đòi A 50tr. Asset tăng → ghi Debit.
> * Dòng 2 (`Cr 2001`): đồng thời ngân hàng **nợ** A 50tr vì đã hứa để tiền trong tài khoản. Liability tăng → ghi Credit.
> * Tiền không sinh từ hư không: Asset +50tr và Liability +50tr cùng lúc, bảng cân đối vẫn cân.
> * **Biến thể tiền mặt:** dòng 2 đổi thành `Cr 1001` — Asset giảm vì tiền thật rời két.
> * **Trong Fineract:** `DISBURSEMENT` do `AccountingProcessorForLoan` sinh bút toán theo `financial_activity` mapping (`Loan portfolio` ↔ `Fund source`). Kênh Mobile/Web chỉ gửi lệnh, Core mới ghi sổ.

#### 4.2.1 "Đòi nợ" là đòi ai

| Vai | Ai đóng | Ghi ở đâu |
| :--- | :--- | :--- |
| **Con nợ** (debtor) | Khách vay A | Không có tài khoản riêng — chỉ tồn tại trong hợp đồng tín dụng |
| **Chủ nợ** (creditor) | Ngân hàng | `1101` — quyền đòi 50,000,000 |
| **Người giữ tiền hộ** | Ngân hàng (vai khác) | `2001` — nghĩa vụ trả lại 50,000,000 |

> **Chú thích — bốn điều dễ hiểu sai:**
>
> 1. **Một khách, hai vai ngược nhau.** Cho vay: A nợ ngân hàng → `1101`. Nhận tiền gửi: ngân hàng nợ A → `2001`. Hai quan hệ pháp lý độc lập, không triệt tiêu: A rút sạch tiền thì `2001` = 0 nhưng `1101` vẫn 50tr.
> 2. **"Đòi" là quyền pháp lý, không phải hành động.** Chủ thể bị đòi duy nhất là chính A đã ký hợp đồng, theo lịch trả nợ. Kế toán chỉ ghi quyền đó thành con số.
> 3. **Khách trả gốc → `Dr 2001` / `Cr 1101`.** Quyền đòi giảm dần về 0; trả bằng tiền mặt thì vế Debit đổi thành `1001`.
> 4. **Khách không trả → `1101` không biến mất.** Ngân hàng trích lập dự phòng `Dr 5001 / Cr 1291` (contra-asset). Báo cáo có **dư nợ gộp** (`1101`) và **dư nợ thuần** (`1101 − 1291`) — nợ xấu vẫn nằm trên sổ, không bị xoá.

### 4.3 Nghiệp vụ 2 — Thu lãi `500,000 VND`

Theo kế toán **dồn tích (accrual)**, thu lãi gồm 2 bước tách biệt: ghi nhận quyền thu (dự thu) rồi mới thu tiền thật.

**Bước 1 — Dự thu lãi tại EOD/COB** (chưa có tiền vào):

| # | Mã GL | Tài khoản | Debit (VND) | Credit (VND) |
| :-: | :--- | :--- | ---: | ---: |
| 1 | `1201` | Lãi dự thu | 500,000 | |
| 2 | `4001` | Thu nhập lãi | | 500,000 |
| | | **Tổng** | **500,000** | **500,000** |

**Bước 2 — Thực thu lãi** (trích từ tiền gửi của khách hàng):

| # | Mã GL | Tài khoản | Debit (VND) | Credit (VND) |
| :-: | :--- | :--- | ---: | ---: |
| 1 | `2001` | Tiền gửi khách hàng — KH A | 500,000 | |
| 2 | `1201` | Lãi dự thu | | 500,000 |
| | | **Tổng** | **500,000** | **500,000** |

> **Chú thích — vì sao phải 2 bước:**
>
> 1. **Bước 1 không có tiền vào.** Lãi đã phát sinh theo kỳ nên phải ghi thu nhập ngay (`4001`), phần chưa thu nằm ở `1201` (Asset = quyền thu).
> 2. **Bước 2 chỉ đổi hình thức của quyền thu.** `1201` về 0, `2001` giảm 500,000. `4001` **không** ghi lại — ghi lần nữa là trùng doanh thu.
> 3. **Biến thể:** khách trả tiền mặt → dòng 1 của bước 2 là `Dr 1001`. Hạch toán **cash basis** (bỏ dự thu) → gộp còn `Dr 2001 / Cr 4001`, nhưng Core Banking chuẩn luôn dùng accrual để báo cáo đúng kỳ.

### 4.4 Kiểm tra cân đối sau cả 2 nghiệp vụ

| Hạng mục | Giá trị (VND) |
| :--- | ---: |
| Tổng Debit phát sinh (50,000,000 + 500,000 + 500,000) | 51,000,000 |
| Tổng Credit phát sinh (50,000,000 + 500,000 + 500,000) | 51,000,000 |
| `1101` Dư nợ cho vay | 50,000,000 |
| `1201` Lãi dự thu | 0 |
| `2001` Tiền gửi khách hàng | 49,500,000 |
| `4001` Thu nhập lãi | 500,000 |

Cân bằng: `Tài sản 50,000,000 = Nợ phải trả 49,500,000 + Thu nhập 500,000`. ✔

### 4.5 Lưu ý khi triển khai

* Mọi bút toán phải nằm trong **cùng một DB transaction** với `Transaction` sinh ra nó; thiếu một vế là dấu hiệu lỗi nghiêm trọng, không phải "retry sau".
* Số tiền lưu dạng **minor unit** theo `currency.decimalPlaces` (VND = 0 chữ số thập phân), không dùng `float`.
* Mỗi bút toán mang `transaction_id` + `business_date`: `business_date` quyết định kỳ kế toán, **không** phải `created_at` — giao dịch nhập muộn vẫn phải vào đúng ngày nghiệp vụ.
* Bút toán đã ghi là **bất biến**; sửa sai = ghi bút toán đảo (reversal) tham chiếu bút toán gốc.

---

## 5. EOD/COB, Settlement & Reconciliation

### 5.1 EOD/COB (End of Day / Close of Business)

Batch cuối ngày chạy theo **business date**, không theo giờ thực. 5 bước cố định:

| Bước | Việc | Nếu lỗi |
| :-: | :--- | :--- |
| 1 | **Cut-off time** — khoá/cắt ngày, giao dịch sau mốc tính sang ngày kế tiếp | Chưa khoá thì EOD không chạy được |
| 2 | **Batch jobs** — tính lãi dự thu/dự chi, thu phí định kỳ, kiểm tra nợ quá hạn (loan arrears) | Job lỗi → phải chạy lại từ checkpoint, **không** chạy chồng |
| 3 | **Tổng hợp vào GL** — số liệu batch đổ vào General Ledger | GL lệch → chặn bước 5 |
| 4 | **Reconciliation** — đối soát | Cho phép chuyển ngày kèm cảnh báo (tuỳ chính sách) |
| 5 | **Business Date + 1** — mở ngày giao dịch mới | Đã chuyển ngày thì không rollback ngược được |

**EOD lỗi giữa chừng thì sao?** Đây là câu phỏng vấn hay gặp. Nguyên tắc: EOD phải **idempotent và resumable** — mỗi job ghi trạng thái `RUNNING / COMPLETED / FAILED` theo `(business_date, job_name)`. Chạy lại bắt đầu từ job lỗi, không chạy lại job đã xong (nếu không sẽ tính lãi hai lần). **Tuyệt đối không** chuyển business date khi bước 2–3 chưa hoàn tất, vì giao dịch ngày mới sẽ trộn lẫn vào kỳ chưa đóng.

### 5.2 Settlement vs Reconciliation

| | **Settlement** (quyết toán) | **Reconciliation** (đối soát) |
| :--- | :--- | :--- |
| Bản chất | **Chuyển tiền thật** giữa các bên | **So khớp số liệu** giữa hai nguồn |
| Mục đích | Tất toán nghĩa vụ tài chính | Phát hiện thiếu / thừa / lệch |
| Phạm vi | Liên ngân hàng (NAPAS, SWIFT, VISA/Mastercard) | Core ↔ Payment Gateway / đối tác / ví điện tử |
| Kết quả | Tiền rời tài khoản tại NHNN / ngân hàng đại lý | Danh sách giao dịch khớp và không khớp |
| Thứ tự | Thường sau đối soát | Trước hoặc song song settlement |

Điểm dễ nhầm: **đối soát không làm tiền chuyển đi**, và **settlement không phát hiện sai lệch**. Hai việc khác nhau, thường do hai team khác nhau làm.

Ba loại lệch thường gặp khi đối soát:

* **Missing in Core** — đối tác có, Core không có → giao dịch bị rơi ở integration layer.
* **Missing at partner** — Core có, đối tác không có → cần gửi lại (replay) hoặc đảo bút toán.
* **Amount mismatch** — lệch số tiền/phí → sai cấu hình charge hoặc làm tròn.

---

## 6. Bảng 10 khái niệm cốt lõi

| # | Khái niệm | Là gì | Ví dụ | Fineract |
| :-: | :--- | :--- | :--- | :--- |
| 1 | **Customer** | Hồ sơ định danh khách hàng (KYC/CIF) — chủ thể sở hữu tài khoản | KH A, CIF `0001234` | `Client` |
| 2 | **Product** | Khuôn mẫu định nghĩa luật chơi: lãi suất, phí, kỳ hạn, chu kỳ tính lãi, GL mapping | Tiết kiệm 5%/năm, vay 12%/năm | `Product` (savings/loan) |
| 3 | **Account** | Thể hiện cụ thể của Product gắn với một Customer | TK tiết kiệm của KH A | `SavingsAccount`, `LoanAccount` |
| 4 | **Transaction** | Sự kiện tài chính làm thay đổi số dư | Nạp / Rút / Chuyển / Giải ngân / Trả nợ | `SavingsTransaction`, `LoanTransaction` |
| 5 | **Charges** | Phí áp lên Product hoặc Transaction | Phí mở TK, phí chuyển khoản, phí phạt trả chậm | `Charge` |
| 6 | **Ledger** | Lịch sử bút toán Dr/Cr bất biến — nguồn chân lý | `Dr 1001 10tr` / `Cr 2001 10tr` | `acc_gl_journal_entry` |
| 7 | **General Ledger (GL)** | Sổ cái tổng hợp theo Chart of Accounts, phục vụ báo cáo tài chính | `1001`, `1101`, `2001`, `4001` | `acc_gl_account` (cây COA) |
| 8 | **Settlement** | Quyết toán — chuyển tiền thật giữa các bên | NAPAS bù trừ cuối ngày | Ngoài Fineract (hệ thống thanh toán) |
| 9 | **Reconciliation** | Đối soát — so khớp giao dịch giữa Core và đối tác | So file sao kê NAPAS với bảng transaction | Làm ở Integration Layer |
| 10 | **EOD/COB** | Đóng sổ cuối ngày: cắt ngày → batch → GL → đối soát → business date +1 | Job tính lãi 23:00, chuyển ngày | Batch jobs + `business date` |

**Quan hệ một câu:** `Customer` mở `Account` theo `Product`; `Account` phát sinh `Transaction` (có thể kèm `Charges`); `Transaction` sinh `Ledger` entries; `Ledger` tổng hợp thành `GL`; `EOD/COB` đóng kỳ rồi `Reconciliation` so khớp với đối tác trước khi `Settlement` chuyển tiền thật.
