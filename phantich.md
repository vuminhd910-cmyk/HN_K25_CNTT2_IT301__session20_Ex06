# Phân tích và thiết kế: danh sách chờ nâng hạng Vietnam Airlines

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem danh sách ưu tiên | Không (đọc `waitlist` hiện tại) | Danh sách đánh số từ 1 theo thứ tự ưu tiên (`mã tên \| hạng \| điểm điểm \| giờ`) | Danh sách rỗng thì không in dòng hành khách; không làm hỏng vòng lặp |
| 2. Thêm hành khách chờ | `code`, `name`, `tier_text`, `points_text`, `time_text` (`str`) | `Đã thêm <MÃ>` | `Lỗi: Mã hành khách phải có dạng VN và 4 chữ số`; `Lỗi: Hành khách đã trong danh sách chờ: <mã>`; `Lỗi: Tên hành khách không được để trống`; `Lỗi: Hạng thẻ phải là một trong: Bạch kim, Vàng, Titan, Bạc, Thường`; `Lỗi: Điểm tích lũy phải là số nguyên từ 0 đến 10000000`; `Lỗi: Giờ check-in phải có dạng HH:MM` |
| 3. Cấp ghế Thương gia | `seats_text` (`str`) | `Được nâng hạng:`, danh sách được cấp, `Còn <n> hành khách chờ` | `Lỗi: Danh sách chờ đang trống`; `Lỗi: Số ghế phải từ 1 đến <n>` |
| 4. Thoát | Lựa chọn `"4"` | `Tạm biệt!` và thoát vòng lặp | Lựa chọn khác `1-4`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` |

## 2. Luồng chương trình

1. `main()` khởi tạo `waitlist = make_waitlist()`.
2. Lặp vô hạn: in menu qua `show_menu()`, đọc lựa chọn và `.strip()`.
3. Nếu `"1"`: gọi `priority_list(waitlist)` (không sửa `waitlist`) rồi `show_rows(...)`.
4. Nếu `"2"`: đọc 5 trường, gọi `add_passenger(...)` trong khối `try/except ValueError`; lỗi in `Lỗi: <msg>`, thành công in `Đã thêm <mã>`.
5. Nếu `"3"`: đọc số ghế, gọi `upgrade(...)` trong khối `try/except ValueError`; lỗi in `Lỗi: <msg>`, thành công in `Được nâng hạng:`, danh sách được cấp, và `Còn <n> hành khách chờ`.
6. Nếu `"4"`: in `Tạm biệt!` và `break`.
7. Khác: in thông báo lựa chọn không hợp lệ, tiếp tục vòng lặp.

## 3. Khóa tuple, chạy tay

Khóa sắp xếp trong `priority_list`:
```python
key=lambda row: (TIER_RANK[row[2]], -row[3], row[4], row[0])
```
Python so sánh tuple theo từng phần tử từ trái sang phải (lexicographical):
1. `TIER_RANK[row[2]]`: số nhỏ hơn đứng trước (`Bạch kim` = 0 ... `Thường` = 4).
2. `-row[3]`: đổi dấu điểm nên điểm cao hơn có giá trị âm nhỏ hơn, đứng trước.
3. `row[4]`: chuỗi `HH:MM` so tăng dần nên giờ check-in sớm hơn đứng trước.
4. `row[0]`: mã hành khách so tăng dần làm tiêu chí phá hòa cuối cùng.

Chạy tay trên 7 hành khách mẫu của `make_waitlist()`:

| Mã | Tên | Hạng | Điểm | Giờ | Khóa tuple `(rank, -points, time, code)` | Thứ tự sau xếp |
|---|---|---|---|---|---|---|
| VN1003 | Chi | Bạch kim | 150000 | 07:20 | `(0, -150000, "07:20", "VN1003")` | 1 |
| VN1007 | Khánh | Vàng | 120000 | 07:05 | `(1, -120000, "07:05", "VN1007")` | 2 |
| VN1004 | Dũng | Vàng | 88000 | 06:30 | `(1, -88000, "06:30", "VN1004")` | 3 |
| VN1002 | Bình | Vàng | 88000 | 06:55 | `(1, -88000, "06:55", "VN1002")` | 4 |
| VN1005 | Giang | Titan | 61000 | 06:10 | `(2, -61000, "06:10", "VN1005")` | 5 |
| VN1001 | An | Bạc | 52000 | 06:40 | `(3, -52000, "06:40", "VN1001")` | 6 |
| VN1006 | Hà | Thường | 0 | 06:05 | `(4, 0, "06:05", "VN1006")` | 7 |

## 4. Hai cách làm sai và kết quả sai

- **So tên hạng thẻ như chuỗi (`row[2]`):** Sắp theo bảng chữ cái tiếng Việt/Unicode nên `"Bạc"` đứng trước `"Bạch kim"`, và `"Thường"` đứng trước `"Vàng"` — sai hoàn toàn so với thứ tự ưu tiên nghiệp vụ.
- **Dùng khóa `(rank, points, time)` kèm `reverse=True`:** Đảo chiều toàn bộ tuple, làm điểm thấp đứng trước điểm cao, giờ check-in muộn (`07:20`) đứng trước giờ sớm (`06:05`), và mã lớn đứng trước mã nhỏ khi hòa.

## 5. Big-O

- **`priority_list(waitlist)`:** $O(n \log n)$ thời gian (Timsort của `sorted()`), $O(n)$ bộ nhớ phụ cho danh sách kết quả và khóa tạm. Với $n = 30.000$, chạy thoải mái dưới 2 giây.
- **`upgrade(waitlist, seats_text)`:** $O(n \log n)$ thời gian (do gọi `priority_list` để xác định $k$ người đầu; lọc `remaining` là $O(n)$), $O(n)$ bộ nhớ.
- **Vì sao tra `TIER_RANK` là $O(1)$:** `TIER_RANK` là `dict` (bảng băm). Khi tra `TIER_RANK[tier]`, Python băm khóa, tính chỉ số bucket và so sánh trực tiếp trong thời gian trung bình không phụ thuộc vào số hạng thẻ. 