# Bài 18 — Đối soát và xử lý lệch

> **Bạn sẽ hiểu:** vì sao đã có transaction mà vẫn lệch, cách so khớp hai chiều, và vì sao lệch thì treo chứ không sửa.
> **Cần trước:** [Bài 17](/05-observability-dr/lesson-17-dr-runbook) · **Thời gian:** 45 phút · **Trạng thái:** 🧭 tự dựng

## Vì sao

Transaction chỉ bảo đảm tính đúng **bên trong** một hệ thống. Đối soát so hai nguồn sự thật khác nhau: sổ của bạn và sao kê của ngân hàng đối tác, ví, cổng thanh toán. Hai nguồn không tự khớp, vì ba lý do.

**Retry.** Client timeout, gọi lại, và bản ghi thứ hai lọt vào nếu idempotency key bị đổi. Bạn có hai bút toán, đối tác có một.

**Batch lỗi giữa chừng.** EOD chết ở tài khoản 4.000/10.000. Nửa đầu đã tính lãi, nửa sau chưa. Sổ vẫn cân — Nợ bằng Có — nhưng số dư sai.

**Về muộn.** Lệnh liên ngân hàng ghi ngày T, tiền và sao kê về T+1. Đối soát ngày T thấy một dòng treo.

Vì vậy phải so **hai chiều, hai mức**. Mức tổng: `sum(core) == sum(statement)`. Mức dòng: từng `ref` có mặt cả hai bên, số tiền bằng nhau. Chỉ so tổng là bẫy — hai lỗi ngược chiều bù nhau, tổng vẫn khớp, tiền vẫn mất.

Lệch thì **treo, không sửa**. Không `UPDATE` số dư, không xoá bút toán. Ghi lệch vào hàng đợi ngoại lệ kèm mã lý do và người xử lý; phần điều chỉnh là một bút toán mới tham chiếu tới lệch gốc. Sửa tay là xoá dấu vết kiểm toán — thứ duy nhất chứng minh bạn không tự sinh tiền.

## Hình dung

| Loại lệch | Dấu hiệu | Xử lý |
| :--- | :--- | :--- |
| Trùng do retry | core 2 dòng, sao kê 1, cùng số tiền | Treo dòng thừa, đối chiếu idempotency key |
| Thiếu do batch chết | lệch đúng bằng lãi một ngày | Chạy lại theo ngày nghiệp vụ, không chạy lại cả kỳ |
| Về muộn | core có, sao kê chưa có, T+1 mới hiện | Treo có hạn, tự khớp ở kỳ sau |
| Lệch số tiền | cùng `ref`, khác số | Dừng, chuyển người, không tự điều chỉnh |

## Làm

Repo chưa có script đối soát — đây là bài tập. Đặt `tests/functional/recon.py`, nhận hai CSV `ref,amount`, in ra lệch:

```python
import csv, sys
core = {r["ref"]: int(r["amount"]) for r in csv.DictReader(open(sys.argv[1]))}
bank = {r["ref"]: int(r["amount"]) for r in csv.DictReader(open(sys.argv[2]))}
print("lệch tổng:", sum(core.values()) - sum(bank.values()))
for k in sorted(set(core) - set(bank)): print("CHỈ CORE", k, core[k])
for k in sorted(set(bank) - set(core)): print("CHỈ SAO KÊ", k, bank[k])
for k in sorted(core.keys() & bank.keys()):
    if core[k] != bank[k]: print("LỆCH TIỀN", k, core[k], bank[k])
```

Lấy dữ liệu core từ API bạn đã dùng ở [Bài 03](/01-nghiep-vu-loi/lesson-03-chay-fineract):

```bash
source infra/scripts/lib.sh
api GET "/journalentries?limit=500" > /tmp/je.json
python3 infra/scripts/jsonutil.py items < /tmp/je.json > je-items.json
```

Rồi map `transactionId → amount` từ mảng đó, xuất `core.csv`. Phần map viết tay — đó là chỗ bạn hiểu dữ liệu thật. `jsonutil.py journal` in bảng cho mắt người đọc, không phải để máy parse.

## Phải thấy

Kỳ vọng khi exercise chạy đúng:

- `lệch tổng: 0` khi hai file khớp; khác 0 khi bạn cố tình sửa một dòng.
- Danh sách lệch chỉ đích danh `ref` và số tiền hai bên — đủ để người xử lý tra cứu, không cần đọc code.
- Bạn thêm `sys.exit(1)` khi có lệch — CI mới chặn được.
- Không nhánh nào trong script ghi vào database.

Nếu script của bạn "sửa" dữ liệu cho hết lệch: sai thiết kế. Đối soát chỉ đọc.

## Hiện trạng repo

🧭 `tests/functional/` mới có `.gitkeep`. Chưa có script đối soát, chưa có bảng exception queue — bạn tự dựng.
Dựa vào được: `infra/scripts/lib.sh`, `infra/scripts/jsonutil.py`, `infra/scripts/core-journal.sh`.

## Tự kiểm

1. Tổng khớp mà vẫn mất tiền — cơ chế nào?
2. EOD chết giữa chừng: chạy lại từ đầu hay theo ngày nghiệp vụ? Vì sao?
3. Một dòng lệch 100.000đ, bạn ghi gì vào sổ để sửa?
