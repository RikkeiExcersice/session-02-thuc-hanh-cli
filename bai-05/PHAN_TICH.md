Phân tích và Thiết kế — Viettel Tower Access Log CLI1. Input / Output & Xử lý bẫy dữ liệuMỗi phần tử trong nhật ký có dạng [ma_the, phut] với ma_the là chuỗi VT + 4 chữ số (ví dụ "VT1024") và phut là số nguyên trong đoạn $[0, 1439]$.Chức năng / HàmInput hợp lệOutput hợp lệCác bẫy dữ liệu & Thông báo / Xử lýChức năng 1 — Xem lượt gần nhất (latest / latest_menu)k là số nguyên dương (1, 2, 3...)In từng dòng `. HH:MM<mã thẻ> (ibắt đầu từ1, lượt mới nhất lên đầu); không làm đổi logs`.Chức năng 2 — Ghi lượt quẹt mới (parse_time, add_swipe, add_menu)card (ví dụ vt1024 hoặc VT1024) và time_text dạng HH:MM (00:00–23:59)Chuẩn hóa mã thẻ chữ hoa (VT1024), đổi HH:MM sang phút, thêm [card, minute] vào cuối logs, trả về lượt mới (hoặc in xác nhận ở menu).- Bẫy 1 (Giờ sai) như 7:05, 24:00, 08:60, 08-30: ValueError("Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59"); ở add_menu in Lỗi: Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59.- Bẫy 2 (Giờ lùi): nếu logs không rỗng và minute < logs[-1][1], báo ValueError(f"Giờ quẹt không được sớm hơn lượt trước ({to_text(logs[-1][1])})") (in Lỗi: ... ở menu). Bằng giờ lượt cuối (minute == logs[-1][1]) vẫn hợp lệ.- Bẫy 3 (Mã thẻ sai): không khớp ^VT\d{4}$ sau khi chuẩn hóa: báo ValueError("Mã thẻ phải gồm VT và 4 chữ số") (in Lỗi: ... ở menu).- Mọi lỗi đều giữ nguyên logs.Chức năng 3.1 — Số lượt của thẻ (count_card)card (không phân biệt hoa thường, ví dụ vt1024)Trả về số lượt (int); menu in Thẻ <CARD> quẹt <số> lượt.- Không phân biệt chữ hoa/thường (card.strip().upper()). Không có lượt nào thì trả về 0.Chức năng 3.2 — Giờ đông nhất (busiest_hour)Nhật ký logsTrả về (gio, so_luot) với gio trong 0..23; bằng nhau lấy giờ nhỏ hơn (0..23 duyệt tăng dần với >). Menu in Giờ đông nhất: <HH:00>-<HH:59> với <số> lượt.- Nhật ký rỗng: trả về (None, 0).- Dùng list counts = [0] * 24: bộ nhớ phụ không tăng theo $n$.Chức năng 4 — Đo hiệu năng (benchmark / benchmark_menu)sizes = (20000, 40000, 80000), number=10Trả về list (n, ms_count, ms_busiest) và in bảng ms kèm tỉ lệ (x...) so với n trước đó.- Bẫy 4: Với $n = 200.000$, mỗi thao tác quét tuyến tính mất chỉ vài mili-giây (nhỏ hơn nhiều so với ngưỡng 3 giây).Chức năng 5 — Thoát (main)Chọn 5In Đã lưu nhật ký. Tạm biệt! và thoát vòng lặp.- Bẫy 5 (Menu sai): menu chính nhập khác 1..5 in Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.; menu phụ nhập khác 1..2 in Lựa chọn không hợp lệ..2. Luồng chương trình tổng quát (Mã giả)KHỞI TẠO logs <- make_logs()
LẶP VÔ HẠN:
    IN menu chính (1..5)
    ĐỌC choice
    NẾU choice == "1":
        LẶP ĐẾN KHI nhập được số nguyên dương k:
            ĐỌC raw_k
            NẾU raw_k không phải số nguyên dương:
                IN "Lỗi: Số lượt phải là số nguyên dương"
        GỌI recent <- latest(logs, k)
        IN từng phần tử dạng "<i>. <HH:MM> | <mã thẻ>"
    NGƯỢC LẠI NẾU choice == "2":
        ĐỌC card, time_text
        THỬ:
            entry <- add_swipe(logs, card, time_text)
            IN xác nhận đã ghi
        BẮT ValueError AS err:
            IN "Lỗi: " + str(err)
    NGƯỢC LẠI NẾU choice == "3":
        IN menu phụ (1. Số lượt của một thẻ  2. Giờ đông nhất)
        LẶP ĐẾN KHI nhập sub_choice là "1" hoặc "2":
            ĐỌC sub_choice
            NẾU sub_choice == "1":
                ĐỌC card
                IN "Thẻ <CARD> quẹt <count_card(logs, card)> lượt."
            NGƯỢC LẠI NẾU sub_choice == "2":
                (gio, so_luot) <- busiest_hour(logs)
                IN "Giờ đông nhất: <HH:00>-<HH:59> với <so_luot> lượt."
            NGƯỢC LẠI:
                IN "Lựa chọn không hợp lệ."
    NGƯỢC LẠI NẾU choice == "4":
        rows <- benchmark((20000, 40000, 80000))
        IN bảng kết quả ms và tỉ lệ tăng so với n trước đó
    NGƯỢC LẠI NẾU choice == "5":
        IN "Đã lưu nhật ký. Tạm biệt!"
        THOÁT VÒNG LẶP
    NGƯỢC LẠI:
        IN "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
3. Độ phức tạp thuật toán (Big-O)Gọi $n$ là số lượt trong logs và $k$ là số lượt cần xem:Thao tácThời gian (Time)Bộ nhớ phụ (Auxiliary Space)Ghi chúXem $k$ lượt gần nhất (latest)$O(\min(n, k))$$O(\min(n, k))$Duyệt ngược từ cuối danh sách tối đa $\min(n, k)$ phần tử và tạo list kết quả mới, không sửa logs.Ghi lượt quẹt mới (add_swipe)$O(1)$$O(1)$Kiểm tra định dạng chuỗi độ dài cố định, so sánh với logs[-1][1] và append vào cuối list.Đếm lượt theo thẻ (count_card)$O(n)$$O(1)$Duyệt qua toàn bộ $n$ lượt và cộng biến đếm.Giờ đông nhất (busiest_hour)$O(n)$$O(1)$Duyệt qua $n$ lượt, cập nhật mảng cố định 24 phần tử (minute // 60), sau đó duyệt 24 giờ.4. Số đo hiệu năng & Nhận xétMôi trường chạy mẫu: Python 3.10+ (khi nộp bài, chạy python main.py -> chọn 4 và điền số đo thực tế của máy bạn vào bảng dưới đây).n | đếm lượt một thẻ (ms) | giờ đông nhất (ms)
20000 | 0.39 | 0.76
40000 | 0.79 (x2.0) | 1.51 (x2.0)
80000 | 1.58 (x2.0) | 3.05 (x2.0)
Khi $n$ gấp đôi, thời gian tăng bao nhiêu lần? Có khớp Big-O không?Khi $n$ tăng gấp đôi (20.000 -> 40.000 -> 80.000), thời gian chạy của cả hai thao tác đều tăng xấp xỉ 2.0 lần.Kết quả này hoàn toàn khớp với Big-O tuyến tính $O(n)$ của cả count_card và busiest_hour.Vì sao không kết luận từ một lần chạy?Một lần chạy đơn lẻ dễ chịu sai số từ bộ nhớ đệm CPU (cache), chuyển ngữ cảnh tiến trình của hệ điều hành, cơ chế thu gom rác (Garbage Collection) hoặc tải nền nhất thời. Do đó cần đo lặp nhiều lần qua timeit để lấy trung bình ổn định.