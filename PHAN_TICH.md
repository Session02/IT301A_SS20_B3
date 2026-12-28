# Phân tích: Nguyễn Kim Price Filter CLI

> Lưu ý: đề không kèm bản gốc `loc_gia.py`/`kiem_tra.py`, nên tên hàm (ngoài `make_catalog`, `check_price`), thông báo ngoài đề (vd. `Chức năng phải từ 1 đến 5`) và test là do mình tự đặt; có thể khác bản của thầy.

## 1. Input / Output

| Chức năng | Input | Output thường | Bẫy |
|---|---|---|---|
| 1. Xem danh mục | không | các dòng `<stt>. <mã> | <tên> | <giá>đ`, rồi `Có <n> sản phẩm` | danh mục rỗng: `Có 0 sản phẩm` |
| 2. Lọc theo giá | cách lọc 1-4; giá (số nguyên 0..200.000.000, viết liền hoặc có dấu chấm) | danh sách + `Có <n> sản phẩm` | đúng bằng hai đầu vẫn lấy (bẫy 1); khoảng ngược: `Khoảng giá không hợp lệ: 9.000.000đ - 3.000.000đ`; khoảng rỗng: `Có 0 sản phẩm` (bẫy 2); cách lọc sai: `Lựa chọn lọc phải từ 1 đến 4` |
| 3. Gợi ý | ngân sách | `Vừa túi tiền nhất: ...` và `Rẻ nhất vượt ngân sách: ...` | ngân sách nhỏ/lớn hơn mọi giá: một dòng `không có`; danh mục rỗng: cả hai `không có` (bẫy 3) |
| 4. Thêm sản phẩm | giá, mã, tên (hỏi đủ rồi mới kiểm tra) | `Đã thêm NK1009 ở vị trí 4` | thêm vào nhóm cùng giá thì xếp theo mã (bẫy 4); dữ liệu sai thì không thêm; thứ tự lỗi: giá, dạng mã, mã trùng, tên |
| 5. Thoát | không | thoát | EOF cũng thoát |

Luồng: `lặp: in menu → đọc lựa chọn → match: "1" xem | "2" lọc | "3" gợi ý | "4" thêm | "5" thoát | khác: báo lỗi`. Lỗi nghiệp vụ là `ValueError`, `main.py` bắt và in sau `Lỗi:`, không dừng.

## 2. Mốc tìm cho `bisect_left` của mỗi truy vấn

Danh mục là list các bộ `(giá, mã, tên)` xếp tăng. Python so bộ từng phần tử từ trái sang phải, và khi một bộ là **phần đầu** của bộ kia thì bộ ngắn hơn **nhỏ hơn**. Nên `(giá,)` đứng **trước mọi sản phẩm cùng giá**: `(3990000,) < (3990000, "NK1002", ...)`. Vì vậy `bisect_left(catalog, (giá,))` là vị trí **đầu nhóm** có giá đó (hoặc chỗ nhóm đó sẽ chèn vào).

| Truy vấn | Cách tính (chỉ bisect và lát cắt) |
|---|---|
| trong khoảng [từ, đến] | `catalog[bisect_left(c, (từ,)) : bisect_left(c, (đến + 1,))]` |
| dưới mức giá p (nhỏ hơn hẳn) | `catalog[: bisect_left(c, (p,))]` |
| từ mức giá p trở lên | `catalog[bisect_left(c, (p,)) :]` |
| gợi ý ngân sách b | `cut = bisect_left(c, (b + 1,))`; vừa túi tiền = `c[cut - 1]` (nếu `cut > 0`), rẻ nhất vượt = `c[cut]` (nếu `cut < len`) |

### Bảng vị trí các mốc (danh mục mẫu, chỉ số từ 0)

Danh mục: 0 NK1007 (2.490.000), 1 NK1002 (3.990.000), 2 NK1005 (3.990.000), 3 NK1001 (6.490.000), 4 NK1004 (8.990.000), 5 NK1008 (8.990.000), 6 NK1003 (12.990.000), 7 NK1006 (24.990.000).

| Mốc `(giá,)` | `bisect_left` | Giải thích |
|---|---|---|
| 3.990.000 | **1** | đầu nhóm NK1002, NK1005 |
| 4.000.000 | **3** | giá này không có, chèn trước NK1001 |
| 8.990.000 | **4** | đầu nhóm NK1004, NK1008 |
| 9.000.000 | **6** | chèn trước NK1003 |

Ví dụ khoảng [3.990.000, 8.990.000]: từ `bisect_left((3990000,)) = 1` đến `bisect_left((8990001,)) = 6`, lát `catalog[1:6]` có 5 sản phẩm (NK1002, NK1005, NK1001, NK1004, NK1008).

## 3. Vì sao "giá đến" dùng mốc `giá đến + 1`

Giá là số nguyên, nên "giá <= đến" tức "giá < đến + 1". Mốc `(đến + 1,)` đứng trước mọi sản phẩm giá `đến + 1` và sau mọi sản phẩm giá `<= đến`, nên `bisect_left` của nó là vị trí ngay sau nhóm giá `đến`, lát cắt lấy trọn nhóm giá `đến` (bẫy 1).

`bisect_right(catalog, (đến,))` sai: không sản phẩm nào **bằng** bộ `(đến,)` (mọi bộ cùng giá đều dài hơn nên **lớn hơn** nó), nên `bisect_right` ra đúng chỗ `bisect_left` ra, tức **đầu** nhóm giá `đến`, và lát cắt **bỏ mất cả nhóm** giá bằng `đến`. Với đến = 8.990.000: `bisect_right` ra 4 nên lát `catalog[1:4]` chỉ có 3 sản phẩm, mất NK1004 và NK1008 (đây chính là lỗi "bản cũ loại sản phẩm đúng bằng" của đề). Mình có kiểm tra trong `kiem_tra.py`.

## 4. Big-O

- Truy vấn lọc: hai lần `bisect_left` O(log n); lát cắt **sao chép** các phần tử trả về, thêm O(k) với k là số kết quả. Tổng **O(log n + k)** thời gian, O(k) bộ nhớ cho kết quả. Gợi ý: **O(log n)** (chỉ lấy hai phần tử).
- Thêm sản phẩm: tìm chỗ O(log n), nhưng `insort` phải **dịch các phần tử sau chỗ chèn** nên **O(n)** (kèm kiểm tra mã trùng bằng tập hợp mã cũng O(n)). Tổng O(n), vẫn nhanh với n = 100.000 vì dịch bộ nhớ liên tục.
- So với bản cũ duyệt cả danh mục mỗi lần lọc: O(n) mỗi truy vấn. Đo 1.000 lượt (lọc 3 kiểu + gợi ý) trên 100.000 sản phẩm: dưới 2 giây (máy sandbox, bạn chạy lại trên máy mình).

## 5. Lưu ý chọn lựa của mình

- "Vừa túi tiền nhất" khi nhiều sản phẩm cùng giá cao nhất: lấy sản phẩm **cuối nhóm** (mã lớn nhất), vì `c[cut - 1]`. Ngân sách 8.990.000 cho NK1008. Đề không nêu rõ, nếu thầy muốn lấy đầu nhóm thì đổi sang lấy `c[bisect_left(c, (c[cut-1][0],))]`.
- "Rẻ nhất vượt ngân sách" là sản phẩm đầu của nhóm giá thấp nhất vượt ngân sách (mã nhỏ nhất).

## 6. Kiểm tra

`python kiem_tra.py` đạt cả 4 mục: lọc + bẫy 1-2; gợi ý + thêm + bẫy 3-4; 100.000 sản phẩm + quét `for`/`while` bằng `ast` ở các hàm lọc/gợi ý; chạy `main.py` với dữ liệu sai.
