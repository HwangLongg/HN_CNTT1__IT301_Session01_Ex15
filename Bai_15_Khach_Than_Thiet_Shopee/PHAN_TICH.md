# Phản biện mã do AI viết: báo cáo khách hàng thân thiết

## 1. Bộ dữ liệu thử (dự đoán đúng trước, sau đó chạy mã AI gốc)

Quy tắc: `strip().upper()` để chuẩn hóa mã, đếm số đơn **từ** `min_orders` trở lên, và trả về list mã khách tăng dần. Cột "Kết quả đúng" được xác định theo nghiệp vụ trước khi đối chiếu mã AI. Các đầu vào đều là list mã khách, không có hàm nào được sửa list đầu vào.

| Bộ | Dữ liệu (`buyers`, `min_orders`) | Kết quả đúng | Mã AI gốc thực tế | Đúng/Sai | Sau khi sửa (hàm 1 / hàm 2) |
|---|---|---|---|---|---|
| 1 | `['KH01', 'KH02', 'KH01', 'KH03', 'KH01']`, `2` | `['KH01']` | `['KH01']` | Đúng | `['KH01']` / `['KH01']` ✅ |
| 2 | `['KH01', 'KH01']`, `2` | `['KH01']` | `[]` | Sai | `['KH01']` / `['KH01']` ✅ |
| 3 | `['kh03 ', 'KH03']`, `2` | `['KH03']` | `[]` | Sai | `['KH03']` / `['KH03']` ✅ |
| 4 | `['KH09', 'KH09', 'KH02', 'KH02']`, `2` | `['KH02', 'KH09']` | `[]` | Sai | `['KH02', 'KH09']` / `['KH02', 'KH09']` ✅ |
| 5 | `['KH03', 'KH01', 'kh03 ', 'KH02', ' kh01', 'KH03']`, `2` | `['KH01', 'KH03']` | `[]` | Sai | `['KH01', 'KH03']` / `['KH01', 'KH03']` ✅ |
| 6 | `['KH01', 'KH02']`, `2` | `[]` | `[]` | Đúng | `[]` / `[]` ✅ |
| 7 | `[]`, `2` | `[]` | `[]` | Đúng | `[]` / `[]` ✅ |
| 8 | `[' kh02 ', 'KH02', 'Kh02', 'KH01', 'KH01']`, `3` | `['KH02']` | `[]` | Sai | `['KH02']` / `['KH02']` ✅ |
| 9 | `['KH09', 'KH02', 'KH09', 'KH02', 'KH09', 'KH02']`, `2` | `['KH02', 'KH09']` | `['KH09', 'KH02']` | Sai | `['KH02', 'KH09']` / `['KH02', 'KH09']` ✅ |

Các bộ 2, 3, 4, 5, 8 và 9 làm lộ lỗi. Bộ 9 có cả hai khách **3 đơn** vượt ngưỡng 2, vì thế tách riêng được lỗi thứ tự khỏi lỗi `>`.

## 2. Các lỗi tìm được

| Lỗi | Dữ liệu tối thiểu / minh họa | Dòng gây lỗi | Nguyên nhân |
|---|---|---|---|
| Bỏ sót khách đúng ngưỡng | `(["KH01", "KH01"], 2)` | `buyers.count(b) > min_orders` | Dùng `>` thay vì `>=` |
| Không chuẩn hóa mã | `(["kh01", "KH01"], 2)` | `buyers.count(b)` và `result.append(b)` | Phân biệt hoa/thường, khoảng trắng; không gom về cùng một khách |
| Không sắp xếp theo mã | `(["KH09", "KH02", "KH09", "KH02", "KH09", "KH02"], 2)` | `result.append(b)` rồi `return result` | Kết quả theo thứ tự xuất hiện, không theo mã tăng dần |
| Độ phức tạp bị đánh giá sai | n đơn | `buyers.count(b)` nằm bên trong vòng `for` | Mỗi `count` quét cả danh sách, không phải O(1) |

### Chạy tay lỗi 1: đúng ngưỡng vẫn bị bỏ qua

Dữ liệu `buyers=["KH01", "KH01"]`, `min_orders=2`, `result=[]`.

| Lượt | b | `buyers.count(b)` | `count > 2` | result |
|---|---|---|---|---|
| 1 | KH01 | 2 | False | `[]` |
| 2 | KH01 | 2 | False | `[]` |

Kết quả gốc `[]`; đúng phải là `["KH01"]`.

### Chạy tay lỗi 2: cùng một khách nhưng khác cách viết

Dữ liệu `buyers=["kh01", "KH01"]`, `min_orders=2`.

| Lượt | b nguyên bản | `buyers.count(b)` | `count > 2` | result |
|---|---|---|---|---|
| 1 | kh01 | 1 | False | `[]` |
| 2 | KH01 | 1 | False | `[]` |

Sau khi chuẩn hóa, cả hai mã đều là `KH01`, có đủ 2 đơn. Đúng phải là `["KH01"]`. Sửa riêng dấu `>` chưa đủ: nếu chưa chuẩn hóa, `1 >= 2` vẫn False.

### Chạy tay lỗi 3: thứ tự kết quả

Dữ liệu `buyers=["KH09","KH02","KH09","KH02","KH09","KH02"]`, `min_orders=2`.

| Lượt | b | `buyers.count(b)` | `b not in result` | result sau lượt |
|---|---|---|---|---|
| 1 | KH09 | 3 | True | `["KH09"]` |
| 2 | KH02 | 3 | True | `["KH09", "KH02"]` |
| 3 | KH09 | 3 | False | `["KH09", "KH02"]` |
| 4 | KH02 | 3 | False | `["KH09", "KH02"]` |
| 5 | KH09 | 3 | False | `["KH09", "KH02"]` |
| 6 | KH02 | 3 | False | `["KH09", "KH02"]` |

Mã gốc trả `["KH09", "KH02"]`; cần `["KH02", "KH09"]`.

## 3. Độ phức tạp thật của mã AI

- `list.count(b)` phải so sánh `b` với **tất cả n phần tử**. Gọi trong vòng `for` n lần nên có khoảng **n² phép so sánh**. Với n=50.000 là **2.500.000.000** lần xem/xét phần tử theo mô hình đếm lý thuyết.
- Với **n đơn của n khách khác nhau, ngưỡng `min_orders=1`**, do mã AI viết `> 1`, không khách nào được thêm, nên phép `b not in result` đối chiếu **0 phần tử**, nhưng `count()` vẫn phải quét n² lượt. Nếu đặt ngưỡng `min_orders=0`, tất cả khách được thêm, phép `b not in result` phải kiểm tra `0+1+...+(n-1)=n(n-1)/2` phần tử, cũng O(n²). Các trường hợp nhiều khách đủ ngưỡng cũng có thể khiến kiểm tra trùng trong kết quả tốn O(n²).
- Độ phức tạp **thời gian O(n²)**, **bộ nhớ phụ O(n)** trong trường hợp xấu nhất vì `result` có thể có n khách. Khẳng định "O(n), bộ nhớ phụ O(1)" của AI là sai.

**Đo thực nghiệm 50.000 đơn của 25.000 khách**: `buyers=[f"KH{i:05d}" for i in range(25000)] * 2`, `min_orders=2`. Máy thử nghiệm: Linux x86_64, Python 3.13.5 (môi trường thực thi của bài này). Thời gian đo bằng `time.perf_counter()` trên một lần chạy:

- **Mã AI gốc: 23,79267 giây**, trả sai 0 khách do `>`.
- **`loyal_customers` đã sửa: 12,08418 giây**, trả đúng 25.000 khách.
- **`loyal_customers_fast`: 0,01097 giây**, trả đúng 25.000 khách.

Thời gian thực tế có thể khác tùy máy; đây là số đo của môi trường thử nghiệm, không phải thời gian giả định.

## 4. Nhật ký giữ – sửa – loại bỏ

| Phần trong mã AI | Quyết định | Lý do |
|---|---|---|
| Vòng `for b in buyers` | Sửa | Duyệt các mã đã chuẩn hóa và sắp xếp; giảm số lần gọi `count()` cho mã lặp |
| `buyers.count(b) > min_orders` | Sửa | Đổi thành `normalized.count(code) >= min_orders`, chỉ đếm khi sang mã mới |
| `b not in result` và `append` | Sửa | Dữ liệu đã sắp xếp, so `previous` để tránh trùng, không cần tìm tuyến tính trong `result` |
| `return result` | Giữ | Trả về list đúng theo hợp đồng hàm |
| Lời giải thích "O(n), bộ nhớ phụ O(1)" | Loại bỏ | Thực tế mã gốc O(n²) thời gian, O(n) bộ nhớ phụ |

## 5. Giải pháp thứ hai

**Ý tưởng:** Tạo danh sách mã chuẩn hóa và **sắp xếp**, rồi đếm số phần tử liên tiếp bằng hai chỉ số `i`, `j`. Các mã giống nhau đứng liền nhau. Không sử dụng `set`, `dict` hay `collections`; không sửa danh sách gốc.

Mã giả:

```text
ordered = sorted(các mã sau khi strip và upper)
result = []
i = 0
while i < len(ordered):
    j = i + 1
    while j < len(ordered) và ordered[j] == ordered[i]:
        j += 1
    if j - i >= min_orders:
        result.append(ordered[i])
    i = j
return result
```

Trong vòng lặp, `i` tăng theo từng nhóm; `j` chỉ tiến tới. Sau bước sắp xếp O(n log n), việc duyệt các nhóm chỉ O(n).

| Tiêu chí | `loyal_customers` đã sửa (giữ `count`) | `loyal_customers_fast` |
|---|---|---|
| Thời gian (Big-O) | O(n²) trường hợp xấu nhất; thêm sắp xếp O(n log n) | O(n log n) do sắp xếp |
| Bộ nhớ phụ (Big-O) | O(n) (list chuẩn hóa và kết quả) | O(n) (list chuẩn hóa và kết quả) |
| Thời gian đo 50.000 đơn | 12,08418 giây | 0,01097 giây |
| Dễ đọc | Dễ hiểu nhờ `count()`, nhưng quét lại dữ liệu nhiều lần | Hơi nhiều dòng hơn, nhưng các bước rõ ràng |
| Phù hợp 100 đơn / 50.000 đơn | 100 đơn: được; 50.000 đơn: chậm | 100 đơn: được; 50.000 đơn: rất phù hợp |

**Chọn `loyal_customers_fast`** cho báo cáo quý, vì kết quả đúng và tốc độ tốt hơn hẳn khi có 50.000 đơn. Giữ `loyal_customers` để đối chiếu và đáp ứng yêu cầu phản biện mã AI.

## 6. Kết quả kiểm chứng sau khi sửa

Cả hai hàm đã chạy lại **9/9 bộ dữ liệu** ở mục 1 và cho kết quả đúng như dự đoán. Chạy `python kiem_tra.py` từ bộ kiểm tra gốc vẫn **đạt 3/3 mục**. Chạy `python than_thiet.py` in ra kết quả của từng bộ dữ liệu trên cả hai hàm, gồm cột `khop: True`.
