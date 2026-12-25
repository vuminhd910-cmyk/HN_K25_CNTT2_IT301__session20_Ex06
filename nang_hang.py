"""Danh sách chờ nâng hạng ghế của Vietnam Airlines: xếp ưu tiên theo nhiều tiêu chí bằng một khóa tuple."""

import re

TIERS = ("Bạch kim", "Vàng", "Titan", "Bạc", "Thường")  # thứ tự ưu tiên giảm dần
TIER_RANK = {name: k for k, name in enumerate(TIERS)}    # Bạch kim -> 0, ..., Thường -> 4

_TIER_LOOKUP = {name.casefold(): name for name in TIERS}
_CODE_PATTERN = re.compile(r"^VN\d{4}$")
_TIME_PATTERN = re.compile(r"^(\d{2}):(\d{2})$")
_INT_PATTERN = re.compile(r"^[+-]?\d+$")
_MAX_POINTS = 10_000_000


def make_waitlist():
    """Có sẵn. Dữ liệu mẫu: list (mã, tên, hạng thẻ, điểm tích lũy, giờ check-in) theo thứ tự đăng ký chờ."""
    return [("VN1001", "An", "Bạc", 52000, "06:40"), ("VN1002", "Bình", "Vàng", 88000, "06:55"),
            ("VN1003", "Chi", "Bạch kim", 150000, "07:20"), ("VN1004", "Dũng", "Vàng", 88000, "06:30"),
            ("VN1005", "Giang", "Titan", 61000, "06:10"), ("VN1006", "Hà", "Thường", 0, "06:05"),
            ("VN1007", "Khánh", "Vàng", 120000, "07:05")]


def check_tier(text):
    """Chuẩn hóa hạng thẻ (không phân biệt hoa thường, bỏ khoảng trắng thừa); trả tên đúng trong TIERS."""
    normalized = " ".join(str(text).split()).casefold()
    if normalized not in _TIER_LOOKUP:
        raise ValueError("Hạng thẻ phải là một trong: Bạch kim, Vàng, Titan, Bạc, Thường")
    return _TIER_LOOKUP[normalized]


def _validate_code(code_text):
    """Chuẩn hóa và kiểm tra mã hành khách dạng VN + 4 chữ số."""
    code = str(code_text).strip().upper()
    if not _CODE_PATTERN.fullmatch(code):
        raise ValueError("Mã hành khách phải có dạng VN và 4 chữ số")
    return code


def _validate_points(points_text):
    """Kiểm tra điểm tích lũy là số nguyên từ 0 đến 10.000.000."""
    text = str(points_text).strip()
    if not _INT_PATTERN.fullmatch(text):
        raise ValueError("Điểm tích lũy phải là số nguyên từ 0 đến 10000000")
    points = int(text)
    if points < 0 or points > _MAX_POINTS:
        raise ValueError("Điểm tích lũy phải là số nguyên từ 0 đến 10000000")
    return points


def _validate_time(time_text):
    """Kiểm tra giờ check-in dạng HH:MM hợp lệ."""
    text = str(time_text).strip()
    match = _TIME_PATTERN.fullmatch(text)
    if not match:
        raise ValueError("Giờ check-in phải có dạng HH:MM")
    hour = int(match.group(1))
    minute = int(match.group(2))
    if not (0 <= hour <= 23 and 0 <= minute <= 59):
        raise ValueError("Giờ check-in phải có dạng HH:MM")
    return f"{hour:02d}:{minute:02d}"


def add_passenger(waitlist, code, name, tier_text, points_text, time_text):
    """Thêm hành khách vào cuối danh sách chờ; trả mã. Kiểm tra theo thứ tự: mã, trùng mã, tên, hạng, điểm, giờ."""
    norm_code = _validate_code(code)

    # Kiểm tra trùng mã (so sánh không phân biệt hoa thường để an toàn)
    for item in waitlist:
        if str(item[0]).strip().upper() == norm_code:
            raise ValueError(f"Hành khách đã trong danh sách chờ: {norm_code}")

    norm_name = str(name).strip()
    if not norm_name:
        raise ValueError("Tên hành khách không được để trống")

    norm_tier = check_tier(tier_text)
    points = _validate_points(points_text)
    norm_time = _validate_time(time_text)

    waitlist.append((norm_code, norm_name, norm_tier, points, norm_time))
    return norm_code


def priority_list(waitlist):
    """List MỚI theo thứ tự ưu tiên: hạng thẻ cao trước, điểm cao trước, check-in sớm trước, mã nhỏ trước.

    Một lần sorted với khóa tuple; hạng thẻ so bằng TIER_RANK, không so chuỗi tên hạng; không sửa waitlist.
    """
    return sorted(
        waitlist,
        key=lambda row: (TIER_RANK[row[2]], -row[3], row[4], row[0]),
    )


def upgrade(waitlist, seats_text):
    """Cấp k ghế hạng Thương gia cho k người đầu danh sách ưu tiên: xóa họ khỏi waitlist, trả list người được cấp."""
    if not waitlist:
        raise ValueError("Danh sách chờ đang trống")

    text = str(seats_text).strip()
    max_seats = len(waitlist)
    if not _INT_PATTERN.fullmatch(text):
        raise ValueError(f"Số ghế phải từ 1 đến {max_seats}")

    seats = int(text)
    if seats < 1 or seats > max_seats:
        raise ValueError(f"Số ghế phải từ 1 đến {max_seats}")

    ranked = priority_list(waitlist)
    upgraded = ranked[:seats]
    upgraded_codes = {row[0] for row in upgraded}

    # Xóa người được cấp khỏi waitlist nhưng giữ nguyên thứ tự đăng ký của người còn lại
    remaining = [row for row in waitlist if row[0] not in upgraded_codes]
    waitlist[:] = remaining
    return upgraded 