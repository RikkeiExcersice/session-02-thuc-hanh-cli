"""Nghiệp vụ đối soát giao dịch cuối ngày giữa hệ thống cổng thanh toán VNPAY và sao kê ngân hàng.

Mỗi giao dịch là một list: [mã giao dịch, số tiền (đồng)]. Trong mỗi sổ, mã không trùng nhau;
thứ tự trong sổ là thứ tự ghi nhận, không xếp theo mã.
"""
import timeit

SAMPLE_SYSTEM = [["VP1001", 150000], ["VP1002", 2300000], ["VP1003", 89000], ["VP1005", 560000], ["VP1006", 1200000]]
SAMPLE_BANK = [["VP1006", 1200000], ["VP1001", 150000], ["VP1003", 98000], ["VP1004", 45000], ["VP1002", 2300000]]


def make_books():
    """Có sẵn. Trả về (bản sao sổ hệ thống, bản sao sao kê ngân hàng)."""
    return [tx[:] for tx in SAMPLE_SYSTEM], [tx[:] for tx in SAMPLE_BANK]


def make_big_books(n):
    """Có sẵn. Hai sổ giả lập khoảng n giao dịch, có vài giao dịch thiếu và lệch tiền, thứ tự xáo trộn."""
    system = [[f"VP{(k * 7919) % (n + 17):07d}", 10000 + k] for k in range(n)]
    bank = [[code, amount + (1 if k % 97 == 0 else 0)] for k, (code, amount) in enumerate(system) if k % 50]
    bank.reverse()
    return system, bank


def money(amount):
    """Có sẵn. 2300000 -> "2.300.000đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def add_tx(book, code_text, amount_text):
    """Th?m giao d?ch h?p l?; d? li?u sai raise ValueError theo th?ng b?o quy ??nh."""
    code = code_text.strip().upper()
    if len(code) < 6 or not code.startswith("VP") or not code[2:].isdigit():
        raise ValueError("M\u00e3 giao d\u1ecbch ph\u1ea3i g\u1ed3m VP v\u00e0 4 ch\u1eef s\u1ed1 tr\u1edf l\u00ean")
    if any(tx[0] == code for tx in book):
        raise ValueError(f"M\u00e3 {code} \u0111\u00e3 c\u00f3 trong s\u1ed5")
    try:
        amount = int(amount_text.strip())
    except (ValueError, AttributeError):
        raise ValueError("S\u1ed1 ti\u1ec1n ph\u1ea3i l\u00e0 s\u1ed1 nguy\u00ean d\u01b0\u01a1ng")
    if amount <= 0:
        raise ValueError("S\u1ed1 ti\u1ec1n ph\u1ea3i l\u00e0 s\u1ed1 nguy\u00ean d\u01b0\u01a1ng")
    tx = [code, amount]
    book.append(tx)
    return tx


def summary(book):
    """Tr? v? s? giao d?ch v? t?ng ti?n."""
    return len(book), sum(tx[1] for tx in book)


def reconcile_v1(system, bank):
    """??i so?t b?ng t?m ki?m tu?n t? l?ng nhau, kh?ng thay ??i hai s?."""
    only_system, only_bank, mismatched = [], [], []
    for code, amount in system:
        match = None
        for bank_code, bank_amount in bank:
            if code == bank_code:
                match = bank_amount
                break
        if match is None:
            only_system.append(code)
        elif amount != match:
            mismatched.append((code, amount, match))
    for bank_code, _ in bank:
        if not any(bank_code == code for code, _ in system):
            only_bank.append(bank_code)
    only_system.sort()
    only_bank.sort()
    mismatched.sort(key=lambda row: row[0])
    return only_system, only_bank, mismatched


def reconcile_v2(system, bank):
    """S?p x?p b?n sao theo m? r?i tr?n hai d?y trong O(n log n)."""
    left = sorted(system, key=lambda tx: tx[0])
    right = sorted(bank, key=lambda tx: tx[0])
    only_system, only_bank, mismatched = [], [], []
    i = j = 0
    while i < len(left) and j < len(right):
        code_a, amount_a = left[i]
        code_b, amount_b = right[j]
        if code_a < code_b:
            only_system.append(code_a)
            i += 1
        elif code_b < code_a:
            only_bank.append(code_b)
            j += 1
        else:
            if amount_a != amount_b:
                mismatched.append((code_a, amount_a, amount_b))
            i += 1
            j += 1
    only_system.extend(tx[0] for tx in left[i:])
    only_bank.extend(tx[0] for tx in right[j:])
    return only_system, only_bank, mismatched


def benchmark(sizes, number=1):
    """?o th?i gian m?t l?n ch?y trung b?nh b?ng timeit, tr? v? mili gi?y."""
    rows = []
    for n in sizes:
        system, bank = make_big_books(n)
        t1 = timeit.timeit(lambda: reconcile_v1(system, bank), number=number) * 1000 / number
        t2 = timeit.timeit(lambda: reconcile_v2(system, bank), number=number) * 1000 / number
        rows.append((n, t1, t2))
    return rows
