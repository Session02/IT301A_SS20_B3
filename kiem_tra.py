"""Tự kiểm tra: python kiem_tra.py (4 mục). Test do mình tự viết vì đề không kèm bản gốc."""
import ast, inspect, random, subprocess, sys, time
from bisect import bisect_left, bisect_right
import loc_gia
from loc_gia import (make_catalog, check_price, parse_price, find_range, find_below,
                     find_from, suggest, add_product)

ok_all = True
def check(name, cond):
    global ok_all
    print(("  OK  " if cond else "  LỖI ") + name)
    ok_all &= bool(cond)

def codes(items): return [i[1] for i in items]
def err(fn, *a):
    try: fn(*a)
    except ValueError as e: return str(e)

print("Mục 1: lọc theo giá, bẫy 1-2")
cat = make_catalog()
check("giá hợp lệ / sai", check_price("3.990.000") and check_price("8990000") and check_price("0") and check_price("200.000.000")
      and not check_price("200000001") and not check_price("-5") and not check_price("1.5") and not check_price("abc") and not check_price(""))
check("bẫy 1: [3.990.000, 8.990.000] đủ 5 sản phẩm gồm hai đầu",
      codes(find_range(cat, 3990000, 8990000)) == ["NK1002","NK1005","NK1001","NK1004","NK1008"])
check("bisect_right(catalog, (đến,)) sai: mất hai sản phẩm bằng giá đến",
      len(cat[bisect_left(cat, (3990000,)):bisect_right(cat, (8990000,))]) == 3)
check("bẫy 2: khoảng ngược báo lỗi", err(find_range, cat, 9000000, 3000000) == "Khoảng giá không hợp lệ: 9.000.000đ - 3.000.000đ")
check("bẫy 2: khoảng rỗng", find_range(cat, 9000000, 9500000) == [] and find_range([], 0, 100) == [])
check("dưới mức giá (nhỏ hơn hẳn)", codes(find_below(cat, 3990000)) == ["NK1007"])
check("từ mức giá trở lên", codes(find_from(cat, 12990000)) == ["NK1003","NK1006"])
check("danh mục gốc không bị sửa", cat == make_catalog())
check("vị trí các mốc 3.990.000/4.000.000/8.990.000/9.000.000", [bisect_left(cat,(g,)) for g in (3990000,4000000,8990000,9000000)] == [1,3,4,6])

print("Mục 2: gợi ý ngân sách (bẫy 3), thêm sản phẩm (bẫy 4)")
fit, over = suggest(cat, 7000000)
check("ngân sách 7.000.000", fit[1] == "NK1001" and over[1] == "NK1004")
fit, over = suggest(cat, 8990000)
check("ngân sách đúng bằng giá: vừa túi tiền là giá đó", fit[0] == 8990000 and over[1] == "NK1003")
check("ngân sách nhỏ hơn mọi giá", suggest(cat, 100) == (None, cat[0]))
check("ngân sách lớn hơn mọi giá", suggest(cat, 200000000) == (cat[-1], None))
check("danh mục rỗng: cả hai không có", suggest([], 5) == (None, None))
c2 = make_catalog()
check("bẫy 4: NK1009 3.990.000 đứng sau NK1002, NK1005", add_product(c2, "3.990.000", "nk1009", "Quạt") == (4, "NK1009") and codes(c2)[1:4] == ["NK1002","NK1005","NK1009"])
before = list(c2)
check("lỗi giá", err(add_product, c2, "abc", "NK1010", "A") == "Giá phải là số nguyên từ 0 đến 200000000")
check("lỗi mã", err(add_product, c2, "100", "XX12", "A") == "Mã sản phẩm phải có dạng NK và 4 chữ số")
check("mã đã có", err(add_product, c2, "100", "NK1001", "A") == "Mã sản phẩm đã có: NK1001")
check("tên rỗng / quá 40", err(add_product, c2, "100", "NK1010", "  ") == "Tên sản phẩm phải có từ 1 đến 40 ký tự" and err(add_product, c2, "100", "NK1010", "x"*41) == "Tên sản phẩm phải có từ 1 đến 40 ký tự")
check("dữ liệu sai thì không thêm", c2 == before)
check("thêm vào đầu và cuối", add_product(c2, "0", "NK1011", "Rẻ nhất")[0] == 1 and add_product(c2, "200000000", "NK1012", "Đắt nhất")[0] == len(c2))

print("Mục 3: bẫy 5, 100.000 sản phẩm")
random.seed(3)
big = sorted((random.randint(0, 200_000_000), f"NK{n:04d}" if n < 10000 else f"NK{n}", "SP") for n in range(100000))
t = time.perf_counter()
for _ in range(1000):
    low = random.randint(0, 150_000_000); high = low + random.randint(0, 5_000_000)
    find_range(big, low, high); find_below(big, high); find_from(big, low); suggest(big, high)
dt = time.perf_counter() - t
check(f"1.000 lượt truy vấn trên 100.000 sản phẩm: {dt:.2f}s (< 2s)", dt < 2)
res = find_range(big, 50_000_000, 60_000_000)
check("kết quả khớp lọc trực tiếp", res == [i for i in big if 50_000_000 <= i[0] <= 60_000_000])
tree = ast.parse(inspect.getsource(loc_gia))
bad = [f.name for f in ast.walk(tree) if isinstance(f, ast.FunctionDef) and f.name in ("find_range","find_below","find_from","suggest")
       and any(isinstance(n, (ast.For, ast.While, ast.ListComp, ast.GeneratorExp, ast.SetComp, ast.DictComp)) for n in ast.walk(f))]
check("hàm lọc và gợi ý không dùng for/while", not bad)

print("Mục 4: chạy main.py với dữ liệu sai")
inp = "\n".join(["1","2","1","3.990.000","8990000","2","1","9000000","3000000","2","1","abc","5","2","7","2","4","3","7000000","3","1000","3","200.000.000","3","5000","4","3.990.000","nk1009","Quạt","4","abc","XX","A","4","100","NK1001","A","4","100","NK1013","","9","5"]) + "\n"
out = subprocess.run([sys.executable, "main.py"], input=inp, capture_output=True, text=True, timeout=10).stdout
for line in ["1. NK1007 | Nồi chiên không dầu | 2.490.000đ", "Có 8 sản phẩm", "Có 5 sản phẩm",
             "Lỗi: Khoảng giá không hợp lệ: 9.000.000đ - 3.000.000đ", "Lỗi: Giá phải là số nguyên từ 0 đến 200000000",
             "Lỗi: Lựa chọn lọc phải từ 1 đến 4", "Vừa túi tiền nhất: NK1001 | Máy giặt 8kg | 6.490.000đ",
             "Rẻ nhất vượt ngân sách: NK1004 | Tủ lạnh 300L | 8.990.000đ", "Vừa túi tiền nhất: không có",
             "Rẻ nhất vượt ngân sách: không có", "Đã thêm NK1009 ở vị trí 4", "Lỗi: Mã sản phẩm đã có: NK1001",
             "Lỗi: Tên sản phẩm phải có từ 1 đến 40 ký tự", "Lỗi: Chức năng phải từ 1 đến 5"]:
    check(line, line in out)
check("thoát bình thường", out.rstrip().endswith("Tạm biệt!"))
print("\nĐẠT CẢ 4 MỤC" if ok_all else "\nCÒN LỖI")
sys.exit(0 if ok_all else 1)
