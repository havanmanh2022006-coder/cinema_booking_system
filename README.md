# Hệ thống Đặt vé & Xem phim tại rạp (Python OOP - 3 tầng)
## 1. Cách cài đặt chương trình

### Cách 1: Chạy trực tiếp bằng tệp thực thi `.exe` 

1. **Tải về và đặt vào một thư mục riêng:** Tạo một thư mục trống bất kỳ (ví dụ `D:\CinemaBooking\`) và đặt tệp `CinemaBookingSystem.exe` vào đó. *(Không nên đặt trực tiếp trong `C:\Program Files\` để tránh lỗi thiếu quyền ghi dữ liệu.)*
2. **Khởi chạy chương trình:**
   - **Nhấp đúp** trực tiếp vào `CinemaBookingSystem.exe` để mở cửa sổ dòng lệnh và sử dụng ngay.
   - *(Khuyên dùng nếu tiếng Việt có dấu bị lỗi font trên CMD cũ)*: Mở **Windows Terminal** hoặc **PowerShell** ngay tại thư mục chứa tệp `.exe`, sau đó chạy:
     ```powershell
     chcp 65001
     .\CinemaBookingSystem.exe
     ```
3. **Chờ khởi tạo lần đầu:** Vì ứng dụng được đóng gói dạng 1 tệp độc lập (`--onefile`), lần mở có thể mất vài giây để giải nén. Ở **lần chạy đầu tiên**, chương trình sẽ tự động tạo tệp `config.json` và thư mục `data/` (gồm 6 tệp dữ liệu mẫu: `movies.json`, `rooms.json`, `showtimes.json`, `tickets.json`, `invoices.json`, `users.json`) ngay cạnh tệp `.exe`.
4. **Lưu trữ & khôi phục dữ liệu:**
   - Mọi thao tác đặt vé, hủy vé, đổi suất chiếu, thêm phim hoặc đăng ký tài khoản đều được lưu bền vững vào thư mục `data/` cạnh tệp `.exe`. **Không xóa thư mục `data/`** nếu bạn muốn giữ lại dữ liệu đã thao tác.
   - Muốn **đặt lại dữ liệu gốc ban đầu**, chỉ cần tắt chương trình, xóa thư mục `data/` (và `config.json` nếu đã chỉnh sửa) rồi mở lại `CinemaBookingSystem.exe`.
5. **Xử lý cảnh báo bảo mật Windows (nếu có):** Do tệp `.exe` không gắn chữ ký số thương mại, lần đầu chạy Windows SmartScreen có thể hiển thị hộp thoại *"Windows protected your PC"*. Chọn **More info** → **Run anyway** để tiếp tục chạy chương trình.



## 2. Cách chạy chương trình trong Terminal

Mở Terminal tại thư mục `cinema_booking_system/` rồi chạy: 
```
python main.py
```
Thao tác đăng nhập/đăng ký/đăng xuất tài khoản, tra cứu/đặt vé/hủy vé/đổi vé trực tiếp bằng cách chọn số theo Menu hiện trên Terminal

## 3. Chạy bộ Unit Test

```bash
    python -m unittest discover -s tests -v
Hoặc
    python tests/test_cinema_system.py
```

*(Các test chạy trên bản sao tạm trong bộ nhớ tạm nên không làm hỏng dữ liệu mẫu trong `data/`.)*

## 4. Tài khoản đăng nhập mẫu

| Vai trò | Email | SĐT | Mật khẩu | Ghi chú |
| :--- | :--- | :--- | :--- | :--- |
| Khách hàng (`Vang`) | `minhanh@gmail.com` | `0901234561` | `123456` | 350 điểm, có vé `V01`, `V02` |
| Khách hàng (`KimCuong`) | `duchuy@gmail.com` | `0901234562` | `123456` | 1200 điểm, có vé `V03` |
| Khách hàng (`Bac`) | `thaovy@gmail.com` | `0901234563` | `123456` | 80 điểm, có vé đã hủy `V05` |
| Nhân viên Bán vé | `banve@cinema.vn` | `0911234561` | `staff123` | Menu UC03, UC04 |
| Nhân viên Soát vé | `soatve@cinema.vn` | `0911234562` | `staff123` | Menu UC05 |
| Quản lý (Admin) | `admin@cinema.vn` | `0911234563` | `admin123` | Toàn quyền UC03–UC06 |

## 5. Kịch bản demo 

### 5.1. Kịch bản chi tiết

* **Kịch bản 0 — Khởi chạy & đóng gói độc lập**
  * **Thao tác:** Sao chép duy nhất tệp `.exe` đã đóng gói (ví dụ `CinemaBookingSystem.exe`) vào một thư mục trống rồi chạy; hoặc mở thư mục mã nguồn chạy `python main.py` để thao tác. *(Nếu Windows SmartScreen cảnh báo, chọn **More info → Run anyway**.)*
  * **Kết quả kỳ vọng:** Tự sinh `config.json` và thư mục `data/` gồm đủ 6 tệp JSON mẫu (`movies`, `rooms`, `showtimes`, `tickets`, `invoices`, `users`) ngay cạnh tệp `.exe`; menu hiển thị đúng tiếng Việt.
 
* **Kịch bản 1 — Tra cứu phim & Đặt vé trực tuyến**
  * **Tài khoản:** Khách hàng `Vang` — `minhanh@gmail.com` / `123456` (`KH01`, 350 điểm).
  * **Thao tác:**
    1. Tra cứu phim với từ khóa chữ thường `"bóng đêm"`.
    2. Mở suất **`SC01`** (`M01` nhãn `T18`, phòng `P01` – 2D, `10:15–12:15`, giá cơ bản `70.000đ`), thử chọn ghế **`P01-B1`** (đã `DaBan`).
    3. Chuyển sang **`SC04`**, thử chọn **9 ghế** cùng lúc.
    4. Quay lại **`SC01`**, đặt hợp lệ **1 ghế VIP `P01-B3`** và xác nhận thanh toán `Online` *(ghi lại mã vé vừa sinh cho Kịch bản 2)*.
  * **Kết quả kỳ vọng:** Tìm đúng phim `M01` không phân biệt hoa/thường; từ chối `P01-B1` (**BR1**); từ chối 9 ghế do vượt giới hạn 8 ghế/đơn (**BR4**); tạo đơn thành công với giá **`81.000đ`** (`70.000 + 20.000 VIP − 10%` hạng `Vang`), `P01-B3` chuyển `DaBan` và cộng điểm theo cấu hình `points_per_1000_vnd = 1` (**BR3**).
 
* **Kịch bản 2 — Hủy vé & giải phóng ghế**
  * **Tài khoản:** Tiếp tục dùng `KH01` (`minhanh@gmail.com`).
  * **Thao tác:**
    1. Thử hủy vé **`V02`** (đã `DaCheckIn`).
    2. Hủy **vé mới đặt ở Kịch bản 1** (`SC01 / P01-B3`), rồi xem lại sơ đồ ghế `SC01`.
    3. Đăng xuất.
  * **Kết quả kỳ vọng:** Từ chối hủy `V02` vì đã check-in (**BR5**); hủy thành công vé mới (`DaHuy`, hóa đơn chuyển `DaHoanTien`), ghế **`P01-B3`** quay về **`Trong`**, doanh thu trở về mức nền **`379.000đ`**.

* **Kịch bản 3 — Bán vé tại quầy Offline**
  * **Tài khoản:** Nhân viên bán vé — `banve@cinema.vn` / `staff123` (`NV01`).
  * **Thao tác:**
    1. Quan sát menu sau đăng nhập (chỉ hiện chức năng `UC03`, `UC04`).
    2. Bán vé tại quầy cho suất **`SC02`** (`M02` nhãn `P`, phòng `P01` – 2D, `12:30–14:15`, giá `70.000đ`), chọn ghế **`P01-A1`**, bỏ qua SĐT hội viên (khách vãng lai) và xác nhận thu tiền.
    3. *(Tùy chọn)* Mở thử `SC01` (`T18`) để xem cảnh báo độ tuổi (**BR7**) rồi hủy thao tác.
    4. Đăng xuất.
  * **Kết quả kỳ vọng:** Phân quyền đúng chức vụ `BanVe`; tạo hóa đơn `Offline` gắn mã `NV01`, tổng tiền **`70.000đ`**, ghế `P01-A1` sang `DaBan`, tổng doanh thu tăng lên **`449.000đ`**.

* **Kịch bản 4 — Quản lý lịch chiếu & Báo cáo doanh thu**
  * **Tài khoản:** Quản lý — `admin@cinema.vn` / `admin123` (`NV03`).
  * **Thao tác:**
    1. Mở **Báo cáo doanh thu**.
    2. Vào **Quản lý suất chiếu → Tạo suất chiếu mới** cho phim `M02` tại phòng **`P01`**: thử đặt **`24/12/2027 14:29`** (chỉ cách `SC02` kết thúc `14:15` đúng 14 phút).
    3. Sửa giờ bắt đầu thành **`24/12/2027 14:30`** (đủ 15 phút).
    4. Tạo thêm **1 suất chiếu gần giờ hiện tại** (bắt đầu sau ~10 phút) với phim **`M01` (nhãn `T18`)** ở phòng `P03`, rồi bán nhanh 1 vé Offline để lấy mã vé cho Kịch bản 5.
    5. Đăng xuất.
  * **Kết quả kỳ vọng:** Doanh thu hiển thị **`449.000đ`** (`379.000đ` nền + `70.000đ` Kịch bản 3); chặn mốc `14:29` (**BR2**); tạo thành công mốc `14:30` và khởi tạo đầy đủ ghế phòng `P01` ở trạng thái `Trong`.

* **Kịch bản 5 — Check-in / Soát vé vào rạp**
  * **Tài khoản:** Nhân viên soát vé — `soatve@cinema.vn` / `staff123` (`NV02`).
  * **Thao tác:**
    1. Nhập mã không tồn tại **`MA_SAI_999`**.
    2. Nhập vé đã hủy **`V05`**.
    3. Nhập mã QR vé mẫu **`QR-SC01-P01B1`** (`V01`, chiếu `24/12/2027`).
    4. Nhập mã vé **suất chiếu gần giờ hiện tại** (phim `M01` nhãn `T18` tạo ở Kịch bản 4) và xác nhận khách đủ tuổi.
    5. Nhập lại chính mã vé vừa check-in lần 2.
  * **Kết quả kỳ vọng:** Báo không tìm thấy `MA_SAI_999`; từ chối `V05` (đã hủy); từ chối `V01` (ngoài khung `[-30, +30]` phút); hiện Kịch bản báo độ tuổi **`T18`** (**BR7**) và check-in thành công (đổi sang `DaCheckIn`, in phòng & ghế); từ chối lần quét thứ 2 (**BR6**).


* **Kịch bản 6 — Khôi phục dữ liệu & Kết thúc**
  * **Thao tác:** Tắt file cinema_booking_system.exe đó rồi xóa file data, config.json bên cạnh để kết thúc mà không ảnh hưởng dữ liệu gốc.


### 5.2. Tham chiếu nhanh dữ liệu kiểm thử BR1–BR7

| Quy tắc | Dữ liệu / Mốc kiểm chứng nhanh |
| --- | --- |
| **BR1** (Chống trùng ghế) | `P01-B1` (`SC01`) đang `DaBan`; `P02-B1` (`SC03`) đang `GiuCho` |
| **BR2** (Nghỉ dọn phòng ≥ 15 phút) | `SC01` kết thúc `12:15`, `SC02` bắt đầu `12:30` cùng phòng `P01` |
| **BR3** (Tính giá linh hoạt) | Ghế: `Thuong +0`, `VIP +20k`, `Couple +50k` • Phòng: `2D +0`, `3D/IMAX +30k` • Hạng: `Bac 5%`, `Vang 10%`, `KimCuong 15%` |
| **BR4** (Tối đa 8 ghế/đơn online) | Chọn 9 ghế online để kiểm tra chặn |
| **BR5** (Hủy/đổi trước 60 phút) | `V03` (`SC02`, chiếu `12:30`); `V05` là mẫu đã hủy & hoàn tiền |
| **BR6 & BR7** (Check-in ±30 phút & độ tuổi) | `V01` (`QR-SC01-P01B1`, `M01` nhãn `T18`, chiếu `10:15`); `V02` đã check-in |