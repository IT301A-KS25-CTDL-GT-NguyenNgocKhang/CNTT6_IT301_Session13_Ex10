
# Phân tích và thiết kế: đối soát chuyến và thanh toán

## 1. Input / Output

| Hàm / phương thức | Đầu vào (kiểu dữ liệu)                                                              | Trả về khi hợp lệ                                                                                        | Trả về trong các bẫy                                                                                                                                                                                                                                                                                                                     |
| --------------------- | ----------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `normalize`         | `code`: chuỗi mã chuyến                                                              | Chuỗi đã bỏ khoảng trắng hai đầu và chuyển thành chữ hoa                                         | Mã viết thường hoặc thừa khoảng trắng được chuẩn hóa thành cùng một mã; ví dụ `" cx0003 "` thành `"CX0003"`                                                                                                                                                                                                          |
| `reconcile`         | `trips`: list chuỗi mã chuyến; `payments`: list tuple `(mã chuyến, số tiền)` | Dict có đúng ba khóa, mỗi giá trị là list mã chuyến duy nhất theo thứ tự xuất hiện lần đầu | Chuyến gửi lại chỉ tính một lần; thanh toán trùng được liệt kê một lần; mã vừa trùng vừa không có chuyến nằm ở cả hai danh sách tương ứng; một hoặc hai list rỗng vẫn trả đủ ba khóa với list rỗng khi không có kết quả; dữ liệu lớn được xử lý bằng tra cứu set/dict trung bình O(1) |
| `report`            | `result`: dict gồm ba list kết quả của `reconcile`                                | List ba chuỗi theo thứ tự: chưa thanh toán, thanh toán không có chuyến, thanh toán trùng          | List kết quả rỗng hiển thị `không có`; số trong ngoặc là số mã trong list tương ứng                                                                                                                                                                                                                                         |

## 2. Chạy tay reconcile của kịch bản

Sau khi duyệt `trips`, mã được chuẩn hóa và chỉ giữ lần xuất hiện đầu tiên:

- `trip_order = ["CX0001", "CX0002", "CX0003", "CX0004", "CX0005"]`
- `trip_set = {"CX0001", "CX0002", "CX0003", "CX0004", "CX0005"}`

Sau khi duyệt `payments`, lưu thứ tự xuất hiện đầu tiên và số lần thanh toán:

- `payment_order = ["CX0001", "CX0003", "CX0009", "CX0005"]`
- `payment_counts = {"CX0001": 3, "CX0003": 1, "CX0009": 2, "CX0005": 1}`

| Bước                   | Cấu trúc phụ 1                                         | Cấu trúc phụ 2                                                 | Cấu trúc phụ 3                           |
| ------------------------ | --------------------------------------------------------- | ----------------------------------------------------------------- | ------------------------------------------- |
| Duyệt xong `trips`    | `trip_order = [CX0001, CX0002, CX0003, CX0004, CX0005]` | `trip_set = {CX0001, CX0002, CX0003, CX0004, CX0005}`           | Chưa có dữ liệu thanh toán             |
| Duyệt xong `payments` | `payment_order = [CX0001, CX0003, CX0009, CX0005]`      | `payment_counts = {CX0001: 3, CX0003: 1, CX0009: 2, CX0005: 1}` | Giữ nguyên `trip_set` ở bước trước |
| Tạo kết quả           | `chua_thanh_toan = [CX0002, CX0004]`                    | `khong_co_chuyen = [CX0009]`                                    | `thanh_toan_trung = [CX0001, CX0009]`     |

## 3. Thiết kế cấu trúc phụ

- `trip_set` là set chứa các mã chuyến đã chuẩn hóa, dùng để kiểm tra một mã có chuyến hay không với thời gian trung bình O(1).
- `trip_order` là list chứa các mã chuyến duy nhất theo thứ tự xuất hiện đầu tiên trong `trips`.
- `payment_counts` là dict ánh xạ mã chuyến đã chuẩn hóa sang số lần mã đó xuất hiện trong `payments`.
- `payment_order` là list giữ thứ tự xuất hiện đầu tiên của các mã thanh toán, để tạo hai danh sách kết quả theo đúng thứ tự yêu cầu.
- Ba list kết quả được tạo bằng cách duyệt `trip_order` và `payment_order`; không dùng set để tạo kết quả vì cần giữ thứ tự.

## 4. Vì sao không dùng list(set(...))

`set` không đảm bảo thứ tự xuất hiện ban đầu. Ví dụ đầu vào `trips = ["CX2", "CX1", "CX2"]` cần kết quả duy nhất là `["CX2", "CX1"]`. Dùng `list(set(trips))` có thể trả về `["CX1", "CX2"]` hoặc thứ tự khác, không bảo đảm giữ `CX2` đứng trước `CX1`.

Set chỉ dùng để kiểm tra trùng và tra cứu nhanh; list riêng lưu thứ tự lần xuất hiện đầu tiên.

## 5. Chi phí nếu tra trên list

Nếu với mỗi một trong 200.000 chuyến phải dùng `code in payment_codes` trên list 200.000 mã thanh toán, mỗi lần tra có thể phải so sánh tối đa 200.000 phần tử.

Trường hợp xấu nhất: `200.000 × 200.000 = 40.000.000.000` phép so sánh. Vì vậy không dùng list để kiểm tra thành viên; dùng set/dict có thời gian tra cứu trung bình O(1).

## 6. Bộ dữ liệu thử

| Đầu vào                                                                               | Kết quả mong đợi                                                                                 | Kết quả chạy thật                     |
| ---------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------- | ----------------------------------------- |
| `trips=["CX1", "CX2", "CX1"]`; `payments=[("CX1", 10), ("CX9", 20), ("CX9", 30)]`    | Chưa thanh toán `[CX2]`; không có chuyến `[CX9]`; thanh toán trùng `[CX9]`              | Đúng: `[CX2]`; `[CX9]`; `[CX9]`   |
| `trips=["CX1", "CX1", "CX1"]`; `payments=[]`                                         | Chưa thanh toán `[CX1]` một lần; hai list còn lại rỗng                                      | Đúng: `[CX1]`; `[]`; `[]`         |
| `trips=["CX1"]`; `payments=[("CX9", 1), ("cx9", 2), ("CX9", 3)]`                     | Không có chuyến `[CX9]`; thanh toán trùng `[CX9]` một lần                                 | Đúng: `[]`; `[CX9]`; `[CX9]`      |
| `trips=[" cx0003 "]`; `payments=[("CX0003", 48000)]`                                 | Cùng một mã sau chuẩn hóa; cả ba list rỗng                                                    | Đúng: `[]`; `[]`; `[]`            |
| `trips=[]`; `payments=[]`                                                            | Cả ba list rỗng; báo cáo cả ba dòng có `không có`                                         | Đúng: `[]`; `[]`; `[]`            |
| `trips=[]`; `payments=[("CX7", 1), ("CX8", 2), ("CX7", 3)]`                          | Không có chuyến `[CX7, CX8]`; thanh toán trùng `[CX7]`; chưa thanh toán rỗng             | Đúng: `[]`; `[CX7, CX8]`; `[CX7]` |
| `trips=["CX000000" ... "CX199999"]`; `payments=[("CX001000" ... "CX200999", 50000)]` | Chưa thanh toán 1.000 mã đầu; không có chuyến 1.000 mã cuối; không có thanh toán trùng | Đúng: 1.000; 1.000; 0                   |

## 7. Độ phức tạp

Gọi `n` là số phần tử trong `trips`, `m` là số phần tử trong `payments`, `u` là số mã khác nhau trong cả hai nguồn.

| Hàm          | Thời gian                                                                   | Bộ nhớ phụ                                                  |
| ------------- | ---------------------------------------------------------------------------- | -------------------------------------------------------------- |
| `normalize` | O(L), với L là độ dài mã                                               | O(L) cho chuỗi chuẩn hóa                                    |
| `reconcile` | O(n + m) trung bình, chưa tính tổng chi phí chuẩn hóa chuỗi          | O(u), gồm các set, dict, list thứ tự và ba list kết quả |
| `report`    | O(r), với r là tổng số ký tự mã được đưa vào ba dòng báo cáo | O(r) để tạo các chuỗi báo cáo                           |

`reconcile` duyệt mỗi phần tử của `trips` và `payments` một lần. Mỗi lần kiểm tra/thêm vào set hoặc dict có thời gian trung bình O(1), nên tổng thời gian trung bình là O(n + m). Nếu tính cả chuẩn hóa, cộng thêm tổng độ dài các chuỗi mã đầu vào. Bộ nhớ phụ tỷ lệ với số mã khác nhau, O(u).
