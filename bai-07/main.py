"""Chương trình menu dòng lệnh đối soát VNPAY. Chạy: python main.py"""
from doi_soat import make_books, money, add_tx, summary, reconcile_v1, reconcile_v2, benchmark

SIZES = (1000, 2000, 4000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VNPAY - ĐỐI SOÁT CUỐI NGÀY =====")
    print("1. Xem tóm tắt hai sổ")
    print("2. Thêm giao dịch")
    print("3. Đối soát")
    print("4. Đo so sánh hai giải pháp")
    print("5. Thoát")


def print_result(result):
    """In trois groupes dans l'ordre attendu."""
    only_system, only_bank, mismatched = result
    print("Ch\u1ec9 c\u00f3 \u1edf h\u1ec7 th\u1ed1ng: " + (", ".join(only_system) if only_system else "(kh\u00f4ng c\u00f3)"))
    print("Ch\u1ec9 c\u00f3 \u1edf ng\u00e2n h\u00e0ng: " + (", ".join(only_bank) if only_bank else "(kh\u00f4ng c\u00f3)"))
    if mismatched:
        details = ", ".join(f"{code} h\u1ec7 th\u1ed1ng {money(left)}, ng\u00e2n h\u00e0ng {money(right)}" for code, left, right in mismatched)
    else:
        details = "(kh\u00f4ng c\u00f3)"
    print("L\u1ec7ch s\u1ed1 ti\u1ec1n: " + details)


def add_menu(system, bank):
    """Ch\u1ecdn s? ??ch v? nh?p m?, s? ti?n."""
    print("1. S\u1ed5 h\u1ec7 th\u1ed1ng  2. S\u1ed5 ng\u00e2n h\u00e0ng")
    choice = input("Ch\u1ecdn s?: ").strip()
    if choice not in ("1", "2"):
        print("L\u1ef1a ch\u1ecdn kh\u00f4ng h\u1ee3p l\u1ec7.")
        return
    book = system if choice == "1" else bank
    code = input("Nh\u1eadp m\u00e3 giao d\u1ecbch: ")
    amount = input("Nh\u1eadp s\u1ed1 ti\u1ec1n: ")
    try:
        tx = add_tx(book, code, amount)
        print(f"\u0110\u00e3 th\u00eam {tx[0]} {money(tx[1])}. S\u1ed5 c\u00f3 {len(book)} giao d\u1ecbch.")
    except ValueError as error:
        print("L\u1ed7i: " + str(error))


def reconcile_menu(system, bank):
    """Ch\u1ecdn ph??ng ph?p ??i so?t."""
    print("1. Gi\u1ea3i ph\u00e1p 1  2. Gi\u1ea3i ph\u00e1p 2")
    choice = input("Ch\u1ecdn gi\u1ea3i ph\u00e1p: ").strip()
    if choice == "1":
        print_result(reconcile_v1(system, bank))
    elif choice == "2":
        print_result(reconcile_v2(system, bank))
    else:
        print("L\u1ef1a ch\u1ecdn kh\u00f4ng h\u1ee3p l\u1ec7.")


def benchmark_menu():
    """Hi?n th? b?ng benchmark v? h? s? t?ng th?i gian theo n."""
    rows = benchmark(SIZES)
    print("n | gi\u1ea3i ph\u00e1p 1 (ms) | gi\u1ea3i ph\u00e1p 2 (ms)")
    previous = [None, None]
    for n, t1, t2 in rows:
        cells = []
        for index, value in enumerate((t1, t2)):
            cell = f"{value:.1f}"
            if previous[index] is not None:
                cell += f" (x{value / previous[index]:.1f})"
            cells.append(cell)
            previous[index] = value
        print(f"{n} | {cells[0]} | {cells[1]}")


def main():
    """V?ng l?p CLI; l?i thao t?c kh?ng k?t th?c ch??ng tr?nh."""
    system, bank = make_books()
    while True:
        show_menu()
        choice = input("Ch\u1ecdn ch?c n?ng (1-5): ").strip()
        if choice == "1":
            count, total = summary(system)
            print(f"H\u1ec7 th\u1ed1ng: {count} giao d\u1ecbch, t\u1ed5ng {money(total)}")
            count, total = summary(bank)
            print(f"Ng\u00e2n h\u00e0ng: {count} giao d\u1ecbch, t\u1ed5ng {money(total)}")
        elif choice == "2":
            add_menu(system, bank)
        elif choice == "3":
            reconcile_menu(system, bank)
        elif choice == "4":
            benchmark_menu()
        elif choice == "5":
            print("\u0110\u00e3 l\u01b0u bi\u00ean b\u1ea3n \u0111\u1ed1i so\u00e1t. T\u1ea1m bi\u1ec7t!")
            return
        else:
            print("L\u1ef1a ch\u1ecdn kh\u00f4ng h\u1ee3p l\u1ec7, vui l\u00f2ng nh\u1eadp s\u1ed1 t\u1eeb 1 \u0111\u1ebfn 5.")


if __name__ == "__main__":
    main()
