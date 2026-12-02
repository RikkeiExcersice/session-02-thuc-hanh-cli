"""Nghiệp vụ nhật ký quẹt thẻ ra vào tòa nhà văn phòng Viettel Tower.

Mỗi lượt quẹt là một list: [mã thẻ, giờ quẹt tính bằng phút từ 00:00]. Nhật ký xếp theo thời gian, cũ trước mới sau.
"""
import re
import timeit

SAMPLE_LOGS = [
    ["VT1024", 470], ["VT2048", 475], ["VT1024", 485], ["VT3001", 490],
    ["VT2048", 520], ["VT1024", 720], ["VT3001", 725], ["VT4096", 810],
]

_TIME_PATTERN = re.compile(r"^\d{2}:\d{2}$")
_CARD_PATTERN = re.compile(r"^VT\d{4}$")


def make_logs():
    """Có sẵn. Trả về bản sao nhật ký mẫu."""
    return [log[:] for log in SAMPLE_LOGS]


def make_big_logs(n):
    """Có sẵn. Nhật ký giả lập n lượt (xếp theo thời gian) dùng để đo hiệu năng."""
    return [[f"VT{1000 + k % 500}", k * 1440 // n] for k in range(n)]


def to_text(minute):
    """Có sẵn. 485 -> "08:05"."""
    return f"{minute // 60:02d}:{minute % 60:02d}"


def parse_time(text):
    """Đổi "HH:MM" thành số phút từ 00:00. Sai dạng hoặc ngoài 00:00-23:59 báo
    ValueError("Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59")."""
    if not isinstance(text, str) or not _TIME_PATTERN.match(text):
        raise ValueError("Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59")

    hour_str, minute_str = text.split(":")
    hour = int(hour_str)
    minute = int(minute_str)

    # Kiểm tra phạm vi giờ 00..23 và phút 00..59
    if hour < 0 or hour > 23 or minute < 0 or minute > 59:
        raise ValueError("Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59")

    return hour * 60 + minute


def latest(logs, k):
    """List k lượt gần nhất, mới nhất trước (ít hơn k thì trả tất cả); không làm đổi logs."""
    if k <= 0:
        return []

    total = len(logs)
    limit = min(total, k)
    result = []

    # Duyệt ngược từ cuối danh sách để lấy lượt mới nhất trước mà không sửa logs
    for idx in range(total - 1, total - 1 - limit, -1):
        result.append(logs[idx][:])

    return result


def add_swipe(logs, card, time_text):
    """Ghi lượt quẹt vào cuối nhật ký, trả về lượt mới. Lỗi (nhật ký giữ nguyên):
    "Mã thẻ phải gồm VT và 4 chữ số", thông báo của parse_time,
    "Giờ quẹt không được sớm hơn lượt trước (<HH:MM>)"."""
    normalized_card = card.strip().upper() if isinstance(card, str) else ""
    if not _CARD_PATTERN.match(normalized_card):
        raise ValueError("Mã thẻ phải gồm VT và 4 chữ số")

    swipe_minute = parse_time(time_text)

    if logs:
        last_minute = logs[-1][1]
        if swipe_minute < last_minute:
            raise ValueError(
                f"Giờ quẹt không được sớm hơn lượt trước ({to_text(last_minute)})"
            )

    new_entry = [normalized_card, swipe_minute]
    logs.append(new_entry)
    return new_entry[:]


def count_card(logs, card):
    """Số lượt quẹt của một thẻ (không phân biệt hoa thường)."""
    target_card = card.strip().upper() if isinstance(card, str) else ""
    total_count = 0

    for entry in logs:
        if entry[0] == target_card:
            total_count += 1

    return total_count


def busiest_hour(logs):
    """(giờ đông nhất 0-23, số lượt trong giờ đó); bằng nhau lấy giờ sớm hơn; nhật ký rỗng trả (None, 0).
    Dùng một list 24 bộ đếm: bộ nhớ phụ không tăng theo số lượt."""
    if not logs:
        return (None, 0)

    hour_counts = [0] * 24
    for entry in logs:
        hour_index = entry[1] // 60
        hour_counts[hour_index] += 1

    best_hour = 0
    max_count = hour_counts[0]

    # Chỉ cập nhật khi lớn hơn strictly (>) để trường hợp bằng nhau giữ giờ sớm hơn
    for hour in range(1, 24):
        if hour_counts[hour] > max_count:
            max_count = hour_counts[hour]
            best_hour = hour

    return (best_hour, max_count)


def benchmark(sizes, number=10):
    """Đo bằng timeit trên make_big_logs(n) với từng n trong sizes. Trả về list bộ
    (n, ms một lần count_card(logs, "VT1000"), ms một lần busiest_hour(logs))."""
    results = []

    for n in sizes:
        logs = make_big_logs(n)
        count_seconds = timeit.timeit(
            lambda: count_card(logs, "VT1000"), number=number
        )
        busiest_seconds = timeit.timeit(
            lambda: busiest_hour(logs), number=number
        )

        count_ms = (count_seconds / number) * 1000.0
        busiest_ms = (busiest_seconds / number) * 1000.0
        results.append((n, count_ms, busiest_ms))

    return results