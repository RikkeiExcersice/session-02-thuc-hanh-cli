# Phân tích và thiết kế: VNPAY Reconciliation CLI

## 1. Input / Output và trường hợp biên

| Chức năng | Input | Output thông thường | Trường hợp biên / lỗi |
|---|---|---|---|
| Xem tóm tắt | Hai list giao dịch `[mã, tiền]` | Mỗi sổ một dòng: số giao dịch, tổng tiền | Sổ rỗng có 0 giao dịch, tổng 0đ. |
| Thêm giao dịch | Chọn sổ 1/2, mã, tiền dạng chuỗi | Thêm cuối sổ và in xác nhận | Mã sai: `Mã giao dịch phải gồm VP và 4 chữ số trở lên`; trùng: `Mã <MÃ> đã có trong sổ`; tiền sai: `Số tiền phải là số nguyên dương`. Lỗi không làm đổi sổ. |
| Đối soát | Chọn giải pháp 1/2 | Ba nhóm mã tăng dần; nhóm rỗng in `(không có)` | Hai sổ rỗng: ba nhóm rỗng. Một sổ rỗng: toàn bộ mã sổ kia thuộc nhóm chỉ có. Không thay đổi sổ; menu phụ sai in `Lựa chọn không hợp lệ.` |
| Benchmark | Không có; n = 1.000, 2.000, 4.000 | Bảng ms và tỉ lệ so với n trước | Thời gian phụ thuộc máy. |
| Thoát | Chọn 5 | `Đã lưu biên bản đối soát. Tạm biệt!` | Menu chính sai in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

1. Sao chép sổ mẫu; lặp menu chính cho đến khi chọn thoát.
2. Tóm tắt tính số lượng/tổng; thêm thì xác thực trước khi append.
3. Đối soát theo phương pháp đã chọn; benchmark tạo sổ giả lập riêng. Lỗi nhập liệu chỉ in thông báo, không dừng chương trình.

## 3. Hai giải pháp

### Giải pháp 1: tìm tuần tự lồng nhau

Với mỗi giao dịch hệ thống, quét sổ ngân hàng để tìm mã và so tiền. Sau đó quét ngược để tìm mã chỉ có ở ngân hàng. Trên mẫu: `VP1005` chỉ hệ thống, `VP1004` chỉ ngân hàng, `VP1003` lệch 89.000/98.000đ.

```text
cho mỗi tx hệ thống: tìm tuần tự trong ngân hàng; ghi nhóm thiếu hoặc lệch
cho mỗi tx ngân hàng: nếu không tìm thấy trong hệ thống thì ghi nhóm thiếu
sắp xếp các nhóm theo mã
```

Thời gian O(S×B + S log S + B log B), hai sổ cỡ n là O(n²); bộ nhớ phụ O(R) cho kết quả.

### Giải pháp 2: sắp xếp bản sao rồi trộn

Sắp xếp hai bản sao theo mã, rồi dùng hai chỉ số. Mã nhỏ hơn chỉ có trong một sổ; mã bằng nhau thì so tiền. Phần còn lại ở cuối dãy là nhóm thiếu. Mã đầu ra đã tăng dần.

```text
left = bản sao hệ thống sắp theo mã; right = bản sao ngân hàng sắp theo mã
i = j = 0
trong khi cả hai còn phần tử:
    nếu left[i].mã nhỏ hơn: ghi chỉ hệ thống, tăng i
    nếu right[j].mã nhỏ hơn: ghi chỉ ngân hàng, tăng j
    nếu bằng nhau: so tiền, tăng cả hai
ghi phần đuôi còn lại
```

Thời gian O(S log S + B log B), bộ nhớ phụ O(S+B+R). Sổ gốc không bị thay đổi.

## 4. So sánh và số đo

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ | O(n²), gần x4 khi gấp đôi | O(n log n), gần x2 |
| Bộ nhớ phụ | O(R), không sao chép sổ | O(S+B+R), bản sao và kết quả |
| Độ dễ đọc | Rất dễ hiểu với vòng lặp | Cần hiểu trộn hai chỉ số |
| Dễ bảo trì | Rõ ràng nhưng quét lặp lại | Quy tắc so mã tập trung, đầu ra có thứ tự |
| Phù hợp ngày sale | Không phù hợp khi n vượt 100.000 | Phù hợp; kiểm tra 100.000 giao dịch dưới 2 giây |

Đo `timeit`, một lần mỗi cỡ, Windows, Python 3.11. Số liệu có thể dao động theo tải máy.

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---:|---:|---:|
| 1.000 | 68.4 | 1.4 |
| 2.000 | 221.0 (x3.2) | 2.1 (x1.5) |
| 4.000 | 966.8 (x4.4) | 4.1 (x2.0) |

Chọn giải pháp 2 cho ngày sale: benchmark và kiểm tra dung lượng lớn cho thấy thời gian tăng thấp hơn rõ rệt; chi phí bộ nhớ phụ là các bản sao để bảo toàn sổ kiểm toán.
