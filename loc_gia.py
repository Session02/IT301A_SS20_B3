"""Nguyễn Kim Price Filter: hàm nghiệp vụ (không input(), không print())."""
import re
from bisect import bisect_left, insort

PRICE_MAX = 200_000_000
ERR_PRICE = "Giá phải là số nguyên từ 0 đến 200000000"


def make_catalog():
    """Có sẵn: 8 sản phẩm (giá, mã, tên) đã xếp theo giá rồi theo mã."""
    return [
        (2490000, "NK1007", "Nồi chiên không dầu"),
        (3990000, "NK1002", "Máy lọc không khí"),
        (3990000, "NK1005", "Lò vi sóng"),
        (6490000, "NK1001", "Máy giặt 8kg"),
        (8990000, "NK1004", "Tủ lạnh 300L"),
        (8990000, "NK1008", "Điều hòa 1HP"),
        (12990000, "NK1003", "Tivi 55 inch"),
        (24990000, "NK1006", "Laptop văn phòng"),
    ]


def check_price(text):
    """Có sẵn: True nếu text là số nguyên 0..200.000.000, viết liền hoặc có dấu chấm ngăn nghìn."""
    text = str(text).strip()
    if not re.fullmatch(r"\d{1,3}(\.\d{3})+|\d+", text):
        return False
    return 0 <= int(text.replace(".", "")) <= PRICE_MAX


def parse_price(text):
    """Đổi text thành số nguyên; sai thì ném ValueError(ERR_PRICE)."""
    if not check_price(text):
        raise ValueError(ERR_PRICE)
    return int(str(text).strip().replace(".", ""))


def format_price(price):
    """3990000 -> '3.990.000đ'."""
    return f"{price:,}".replace(",", ".") + "đ"


def format_item(index, item):
    """'1. NK1007 | Nồi chiên không dầu | 2.490.000đ'."""
    price, code, name = item
    return f"{index}. {code} | {name} | {format_price(price)}"


def find_range(catalog, low, high):
    """Sản phẩm có low <= giá <= high (tính cả hai đầu). Chỉ dùng bisect và lát cắt."""
    if low > high:
        raise ValueError(f"Khoảng giá không hợp lệ: {format_price(low)} - {format_price(high)}")
    # (giá,) ngắn hơn mọi bộ cùng giá nên đứng trước chúng: bisect_left cho vị trí đầu nhóm giá
    return catalog[bisect_left(catalog, (low,)):bisect_left(catalog, (high + 1,))]


def find_below(catalog, price):
    """Sản phẩm có giá nhỏ hơn hẳn price."""
    return catalog[:bisect_left(catalog, (price,))]


def find_from(catalog, price):
    """Sản phẩm có giá từ price trở lên."""
    return catalog[bisect_left(catalog, (price,)):]


def suggest(catalog, budget):
    """(vừa túi tiền nhất, rẻ nhất vượt ngân sách); không có thì None.
    Vừa túi tiền: giá lớn nhất không quá ngân sách (cùng giá lấy sản phẩm cuối nhóm)."""
    cut = bisect_left(catalog, (budget + 1,))      # đầu nhóm giá > ngân sách
    fit = catalog[cut - 1] if cut > 0 else None
    over = catalog[cut] if cut < len(catalog) else None
    return fit, over


def add_product(catalog, price_text, code, name):
    """Thêm đúng chỗ; trả (vị trí từ 1, mã chuẩn hóa). Kiểm tra theo thứ tự của đề."""
    price = parse_price(price_text)
    code = str(code).strip().upper()
    if not re.fullmatch(r"NK\d{4}", code):
        raise ValueError("Mã sản phẩm phải có dạng NK và 4 chữ số")
    if code in {item[1] for item in catalog}:
        raise ValueError(f"Mã sản phẩm đã có: {code}")
    name = str(name).strip()
    if not 1 <= len(name) <= 40:
        raise ValueError("Tên sản phẩm phải có từ 1 đến 40 ký tự")
    item = (price, code, name)
    position = bisect_left(catalog, item)           # mã không trùng nên không có bộ bằng item
    insort(catalog, item)
    return position + 1, code
