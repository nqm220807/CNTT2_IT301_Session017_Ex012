# Phân tích và thiết kế: công cụ đo số phép so sánh

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `make_data(kind, n, seed=15)` | `kind` (`str` trong `KINDS`), `n` (`int >= 0`), `seed` (`int`) | `list[int]` gồm `n` giá trị phân biệt đúng loại (`xáo trộn`, `đã xếp`, `xếp ngược`, `gần xếp xong`). | **Bẫy 1**: gọi nhiều lần cùng `(kind, n, seed)` luôn ra list giống hệt.<br>**Bẫy 3**: loại sai → `ValueError("Loại dữ liệu không hợp lệ: <kind>")`.<br>**Bẫy 5**: `n < 2` với `"gần xếp xong"` không thực hiện đổi chỗ, không lỗi. |
| `count(algorithm, data)` | `algorithm` (`str`: `"selection"`, `"bubble"`, `"insertion"`), `data` (`list`) | `int`: số phép so sánh hai phần tử khi sắp xếp một **bản chép** của `data`. | **Bẫy 2**: `data` gốc giữ nguyên sau khi gọi.<br>**Bẫy 3**: tên sai → `ValueError("Thuật toán không hợp lệ: <algorithm>")`.<br>**Bẫy 5**: `data = []` hoặc `[7]` → trả `0`. |
| `growth(algorithm, kind, n)` | `algorithm` (`str`), `kind` (`str`), `n` (`int`) | `str` dạng `"<c1> -> <c2> (×<tỉ lệ 2 chữ số>)"` so sánh số phép so sánh tại `n` và `2n`. | **Bẫy 3**: tên thuật toán/loại dữ liệu sai báo đúng `ValueError`.<br>**Bẫy 5**: `n < 2` trả `"Không đủ dữ liệu"`, tránh chia cho `0`. |
| `recommend(n)` | `n` (`int`) | `list[str]` gồm 4 dòng ứng với 4 loại dữ liệu trong `KINDS`, mỗi dòng `<loại>: <sel> / <bub> / <ins> -> <gợi ý>`. | **Bẫy 1**: `recommend(100)` khớp đúng 4 dòng chuẩn Lesson 04.<br>**Bẫy 4 (hòa)**: 2 thuật toán cùng nhỏ nhất nối bằng `" hoặc "` theo thứ tự Selection, Bubble, Insertion (`Bubble hoặc Insertion`); cả 3 bằng nhau ghi `"như nhau"`. |

## 2. Quy trình đo từng bước và hàm tương ứng

Quy trình 6 bước chuẩn (Lesson 04) và ánh xạ sang các hàm trong `phong_do.py`:

1. **B1 — Chọn phép toán đếm (độc lập máy):** Đếm số phép **so sánh hai phần tử** trong ba hàm `_selection_sort_count`, `_bubble_sort_count`, `_insertion_sort_count` (đặt `comparisons += 1` ngay trên mỗi câu lệnh so sánh).
2. **B2 — Dựng 4 loại dữ liệu lặp lại được:** `make_data(kind, n, seed=15)` tạo đủ 4 loại `xáo trộn`, `gần xếp xong`, `đã xếp`, `xếp ngược` với hạt giống cố định.
3. **B3 — Chạy đo công bằng trên cùng bản đầu vào:** `count(algorithm, data)` sao chép `work = list(data)` trước khi sắp xếp để cả 3 thuật toán luôn đo trên cùng một dữ liệu gốc không bị biến đổi.
4. **B4 — Kiểm tra tốc độ tăng khi gấp đôi kích thước (`n → 2n`):** `growth(algorithm, kind, n)` đo ở `n` và `2n`, tính tỉ số `count_2n / count_n` để phân biệt thực nghiệm $O(n)$ (tăng ~×2) và $O(n^2)$ (tăng ~×4).
5. **B5 — Tổng hợp bảng so sánh:** `recommend(n)` chạy đủ 3 thuật toán trên cả 4 loại dữ liệu và định dạng bảng số đếm.
6. **B6 — Kết luận / đề xuất thuật toán:** Phần chọn `winners` cuối `recommend(n)` tự động chỉ ra thuật toán ít phép so sánh nhất (hoặc hòa) cho từng loại dữ liệu.

## 3. Hạt giống riêng và bản chép

- **Vì sao `make_data` phải dùng `random.Random(seed)` riêng thay vì `random.sample` trực tiếp?**
  - Hàm `random.sample(...)` dùng bộ sinh số ngẫu nhiên **toàn cục (global RNG)**; trạng thái của nó thay đổi sau mỗi lần gọi ở bất kỳ đâu trong chương trình hoặc bài test khác.
  - Tạo đối tượng `random.Random(seed)` riêng giúp `make_data` **hoàn toàn cô lập và tất định (reproducible)**: mọi lần gọi với cùng `(kind, n, seed)` ở bất kỳ thời điểm nào đều sinh ra đúng một dãy số giống hệt nhau, không bị ảnh hưởng bởi các lời gọi ngẫu nhiên bên ngoài.
- **Vì sao `count` phải xếp trên một bản chép (`work = list(data)`)?**
  - Vì cả 3 thuật toán sắp xếp đều hoạt động **tại chỗ (in-place)**. Nếu sửa trực tiếp `data`:
    1. Làm hỏng dữ liệu thật đang dùng trên trang web của Lazada.
    2. Khi đo liên tiếp `count("selection", data)` rồi `count("bubble", data)` và `count("insertion", data)`, hai thuật toán sau sẽ vô tình đo trên **dữ liệu đã được xếp sẵn**, làm sai lệch hoàn toàn kết quả so sánh!

## 4. Chạy tay count trên [13, 10, 14]

- **Selection sort (`3` phép so sánh):**
  - Lượt `i = 0` (`min_index = 0`, giá trị `13`):
    1. So `work[1] < work[0]` (`10 < 13`, Đúng) → `min_index = 1`
    2. So `work[2] < work[1]` (`14 < 10`, Sai) → giữ `min_index = 1`
    → Đổi chỗ `[0] ↔ [1]` → `[10, 13, 14]`
  - Lượt `i = 1` (`min_index = 1`, giá trị `13`):
    3. So `work[2] < work[1]` (`14 < 13`, Sai) → giữ `min_index = 1`
    → Đổi chỗ `[1] ↔ [1]` → `[10, 13, 14]`
  - **Tổng:** **`3` phép so sánh**.

- **Bubble sort có cờ dừng sớm (`3` phép so sánh):**
  - Lượt `i = 0` (`swapped = False`):
    1. So `work[0] > work[1]` (`13 > 10`, Đúng) → đổi thành `[10, 13, 14]`, `swapped = True`
    2. So `work[1] > work[2]` (`13 > 14`, Sai)
    → Vì `swapped == True`, tiếp tục sang lượt `i = 1`.
  - Lượt `i = 1` (`swapped = False`):
    3. So `work[0] > work[1]` (`10 > 13`, Sai)
    → `swapped == False` → dừng sớm.
  - **Tổng:** **`3` phép so sánh**.

- **Insertion sort (`2` phép so sánh):**
  - Lượt `i = 1` (`key = 10`, `j = 0`):
    1. So `work[0] > 10` (`13 > 10`, Đúng) → dịch `13` sang `[1]`, `j = -1` (vòng dừng vì `j < 0`), đặt `10` vào `[0]` → `[10, 13, 14]`.
  - Lượt `i = 2` (`key = 14`, `j = 1`):
    2. So `work[1] > 14` (`13 > 14`, Sai) → `break` (dừng vòng dịch), giữ `14` ở `[2]` → `[10, 13, 14]`.
  - **Tổng:** **`2` phép so sánh**.

## 5. Kết luận gửi nhóm

Từ kết quả `recommend(100)` và `growth`:
- `xáo trộn`: `4950 / 4830 / 2388 -> Insertion`
- `gần xếp xong`: `4950 / 294 / 104 -> Insertion`
- `đã xếp`: `4950 / 99 / 99 -> Bubble hoặc Insertion`
- `xếp ngược`: `4950 / 4950 / 4950 -> như nhau`
- `Insertion, gần xếp xong: 104 -> 204 (×1.96)` (gấp đôi $n$ số phép so sánh chỉ tăng ~**×2** → dấu hiệu thực nghiệm của **$O(n)$**).
- `Selection, đã xếp: 4950 -> 19900 (×4.02)` (gấp đôi $n$ số phép so sánh tăng ~**×4** → dấu hiệu thực nghiệm của **$O(n^2)$**).

**Khuyến nghị gửi nhóm hạ tầng:**
1. **Ưu tiên Insertion sort** trong ba thuật toán cơ bản: vượt trội nhất trên dữ liệu **xáo trộn** (ít hơn Selection/Bubble khoảng 2 lần), đặc biệt nhanh trên dữ liệu **gần xếp xong** và **đã xếp** (tuyến tính $O(n)$, tỉ lệ `×1.96` khi gấp đôi $n$).
2. **Không dùng Selection sort** khi dữ liệu có xu hướng gần xếp xong hoặc đã xếp, vì Selection sort luôn mù quáng chạy đủ $\frac{n(n-1)}{2}$ phép so sánh (`×4.02` khi gấp đôi $n$).
3. Với dữ liệu **xếp ngược** (hoặc kích thước $n$ rất lớn), cả ba thuật toán cơ bản đều chạm $O(n^2)$ (`4950` phép so sánh ở $n = 100$) — khi đó cần chuyển sang thuật toán $O(n \log n)$ như Merge sort / Timsort.

## 6. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| **Bẫy 1 (lặp lại được):** `make_data("xáo trộn", 100) == make_data("xáo trộn", 100)` và `recommend(100)` | `True`; 4 dòng đúng `4950/4830/2388`, `4950/294/104`, `4950/99/99`, `4950/4950/4950` | Đạt (khớp từng số) |
| **Bẫy 2 (không sửa dữ liệu):** `data = make_data("xáo trộn", 5)`, gọi `count("bubble", data)` | Trả `9` và `data` giữ nguyên `[988, 213, 11, 533, 753]` | Đạt (`9`, `data` giữ nguyên) |
| **Bẫy 3a (thuật toán sai):** `count("heap", [3, 1, 2])` | `ValueError("Thuật toán không hợp lệ: heap")` | Đạt |
| **Bẫy 3b (loại dữ liệu sai):** `make_data("ngẫu nhiên", 5)` | `ValueError("Loại dữ liệu không hợp lệ: ngẫu nhiên")` | Đạt |
| **Bẫy 4 (hòa):** `recommend(100)` ở `đã xếp` và `xếp ngược` | `-> Bubble hoặc Insertion` và `-> như nhau` | Đạt |
| **Bẫy 5 (dữ liệu nhỏ):** `count("insertion", [])`, `count("bubble", [7])`, `growth("bubble", "xáo trộn", 1)` | `0`, `0`, `"Không đủ dữ liệu"` (không chia cho `0`) | Đạt |

## 7. Độ phức tạp

| Hàm / Thuật toán | Thời gian (tốt nhất) | Thời gian (xấu nhất) | Bộ nhớ phụ |
|---|---|---|---|
| `count("selection", data)` | **$O(n^2)$** (luôn $\frac{n(n-1)}{2}$ phép so sánh) | **$O(n^2)$** | **$O(n)$** (bản chép `work`) |
| `count("bubble", data)` | **$O(n)$** (dữ liệu đã xếp: 1 lượt `n - 1` phép so sánh rồi dừng sớm) | **$O(n^2)$** (xếp ngược: $\frac{n(n-1)}{2}$) | **$O(n)$** (bản chép `work`) |
| `count("insertion", data)` | **$O(n)$** (đã xếp: `n - 1` phép so sánh; gần xếp xong: $O(n)$) | **$O(n^2)$** (xếp ngược: $\frac{n(n-1)}{2}$) | **$O(n)$** (bản chép `work`) |
| `recommend(n)` | **$O(n^2)$** | **$O(n^2)$** (gọi `make_data` 4 lần $O(n^2)$ + chạy cả 3 thuật toán trên 4 bộ dữ liệu cỡ $n$, trong đó Selection và dữ liệu xếp ngược luôn tốn $\Theta(n^2)$) | **$O(n)$** |
