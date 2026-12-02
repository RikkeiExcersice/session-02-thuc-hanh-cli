"""Chương trình menu dòng lệnh nhật ký quẹt thẻ Viettel Tower. Chạy: python main.py"""
from quet_the import make_logs, to_text, latest, add_swipe, count_card, busiest_hour, benchmark

SIZES = (20000, 40000, 80000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VIETTEL TOWER - NHẬT KÝ QUẸT THẺ =====")
    print("1. Xem các lượt quẹt gần nhất")
    print("2. Ghi lượt quẹt mới")
    print("3. Tra cứu")
    print("4. Đo hiệu năng")
    print("5. Thoát")


def latest_menu(logs):
    """Chức năng 1: hỏi số lượt k (số nguyên dương), in k lượt gần nhất "<i>. <HH:MM> | <mã thẻ>"."""
    raw_k = input("Số lượt cần xem: ").strip()
    try:
        k = int(raw_k)
    except ValueError:
        print("Lỗi: Số lượt phải là số nguyên dương")
        return

    if k <= 0:
        print("Lỗi: Số lượt phải là số nguyên dương")
        return

    recent_logs = latest(logs, k)
    for index, entry in enumerate(recent_logs, start=1):
        print(f"{index}. {to_text(entry[1])} | {entry[0]}")


def add_menu(logs):
    """Chức năng 2: hỏi mã thẻ, giờ quẹt; in kết quả hoặc "Lỗi: <thông báo>"."""
    card = input("Mã thẻ: ").strip()
    time_text = input("Giờ quẹt (HH:MM): ").strip()

    try:
        new_entry = add_swipe(logs, card, time_text)
    except ValueError as exc:
        print(f"Lỗi: {exc}")
        return

    print(f"Đã ghi lượt: {to_text(new_entry[1])} | {new_entry[0]}")


def search_menu(logs):
    """Chức năng 3, menu phụ: 1 số lượt của một thẻ, 2 giờ đông nhất."""
    print("1. Số lượt của một thẻ  2. Giờ đông nhất")
    choice = input("Chọn tra cứu: ").strip()
    if choice == "1":
        card = input("Mã thẻ: ").strip()
        normalized_card = card.upper()
        total = count_card(logs, normalized_card)
        print(f"Thẻ {normalized_card} quẹt {total} lượt.")
    elif choice == "2":
        hour, total = busiest_hour(logs)
        if hour is None:
            print("Nhật ký chưa có lượt quẹt nào.")
        else:
            print(f"Giờ đông nhất: {hour:02d}:00-{hour:02d}:59 với {total} lượt.")
    else:
        print("Lựa chọn không hợp lệ.")


def benchmark_menu():
    """Chức năng 4: in bảng thời gian của hai thao tác với n = 20.000, 40.000, 80.000 và tỉ lệ so với n trước đó."""
    rows = benchmark(SIZES, number=10)
    print("n | đếm lượt một thẻ (ms) | giờ đông nhất (ms)")

    prev_count_ms = None
    prev_busiest_ms = None

    for n, count_ms, busiest_ms in rows:
        if prev_count_ms is None or prev_busiest_ms is None:
            print(f"{n} | {count_ms:.2f} | {busiest_ms:.2f}")
        else:
            ratio_count = count_ms / prev_count_ms if prev_count_ms > 0 else 0.0
            ratio_busiest = busiest_ms / prev_busiest_ms if prev_busiest_ms > 0 else 0.0
            print(
                f"{n} | {count_ms:.2f} (x{ratio_count:.1f}) | {busiest_ms:.2f} (x{ratio_busiest:.1f})"
            )
        prev_count_ms = count_ms
        prev_busiest_ms = busiest_ms


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lựa chọn sai in thông báo và hỏi lại."""
    logs = make_logs()

    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
        except EOFError:
            break

        try:
            if choice == "1":
                latest_menu(logs)
            elif choice == "2":
                add_menu(logs)
            elif choice == "3":
                search_menu(logs)
            elif choice == "4":
                benchmark_menu()
            elif choice == "5":
                print("Đã lưu nhật ký. Tạm biệt!")
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
        except EOFError:
            break


if __name__ == "__main__":
    main()