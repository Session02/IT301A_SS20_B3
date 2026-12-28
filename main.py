"""Nguyễn Kim Price Filter CLI."""
from loc_gia import (make_catalog, parse_price, format_price, format_item,
                     find_range, find_below, find_from, suggest, add_product)


def read_line(prompt):
    try:
        return input(prompt).strip()
    except EOFError:
        return None


def show_menu():
    print("===== NGUYỄN KIM - LỌC SẢN PHẨM THEO GIÁ =====")
    print("1. Xem danh mục")
    print("2. Lọc theo giá")
    print("3. Gợi ý theo ngân sách")
    print("4. Thêm sản phẩm")
    print("5. Thoát")


def print_list(items):
    for index, item in enumerate(items, start=1):
        print(format_item(index, item))
    print(f"Có {len(items)} sản phẩm")


def filter_menu(catalog):
    print("1. Trong khoảng giá")
    print("2. Dưới mức giá")
    print("3. Từ mức giá trở lên")
    print("4. Quay lại")
    choice = read_line("Chọn cách lọc (1-4): ")
    match choice:
        case "1":
            low_text = read_line("Giá từ: ")
            high_text = read_line("Giá đến: ")
            try:
                low = parse_price(low_text or "")
                high = parse_price(high_text or "")
                print_list(find_range(catalog, low, high))
            except ValueError as error:
                print(f"Lỗi: {error}")
        case "2" | "3":
            price_text = read_line("Mức giá: ")
            try:
                price = parse_price(price_text or "")
                found = find_below(catalog, price) if choice == "2" else find_from(catalog, price)
                print_list(found)
            except ValueError as error:
                print(f"Lỗi: {error}")
        case "4":
            pass
        case _:
            print("Lỗi: Lựa chọn lọc phải từ 1 đến 4")


def describe(item):
    if item is None:
        return "không có"
    return f"{item[1]} | {item[2]} | {format_price(item[0])}"


def suggest_budget(catalog):
    budget_text = read_line("Ngân sách: ")
    try:
        fit, over = suggest(catalog, parse_price(budget_text or ""))
    except ValueError as error:
        print(f"Lỗi: {error}")
        return
    print(f"Vừa túi tiền nhất: {describe(fit)}")
    print(f"Rẻ nhất vượt ngân sách: {describe(over)}")


def add(catalog):
    # Hỏi đủ 3 thông tin rồi mới kiểm tra
    price_text = read_line("Giá: ")
    code = read_line("Mã sản phẩm: ")
    name = read_line("Tên sản phẩm: ")
    try:
        position, code = add_product(catalog, price_text or "", code or "", name or "")
        print(f"Đã thêm {code} ở vị trí {position}")
    except ValueError as error:
        print(f"Lỗi: {error}")


def main():
    catalog = make_catalog()
    while True:
        show_menu()
        choice = read_line("Chọn chức năng (1-5): ")
        match choice:
            case "1":
                print_list(catalog)
            case "2":
                filter_menu(catalog)
            case "3":
                suggest_budget(catalog)
            case "4":
                add(catalog)
            case "5" | None:
                print("Tạm biệt!")
                break
            case _:
                print("Lỗi: Chức năng phải từ 1 đến 5")
        print()


if __name__ == "__main__":
    main()
