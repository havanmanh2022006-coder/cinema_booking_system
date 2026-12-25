# Quy ước code chung – Hệ thống Đặt vé & Xem phim tại rạp (`cinema_booking_system`)

---

## 1. Đặt tên

| Loại | Quy tắc | Ví dụ |
|---|---|---|
| File, thư mục | `snake_case` | `suat_chieu.py`, `booking_service.py`, `ticket_repository.py` |
| Lớp (Entity, Service, Repository, View) | `PascalCase` | `SuatChieu`, `BookingService`, `TicketRepository`, `BookingView` |
| Interface (ABC chỉ có hàm trừu tượng) | Tiền tố `I` + `PascalCase` | `IRepository`, `ITicketRepository`, `IUserRepository` |
| Lớp trừu tượng (có code dùng chung) | `PascalCase`, không có tiền tố | `NguoiDung` |
| Hàm, phương thức, biến | `snake_case`, hàm bắt đầu bằng động từ | `calculate_ticket_price()`, `cancel_ticket()`, `tim_ghe()` |
| Hàm trả về `bool` | `is_` / `requires_` / `check_` / `kiem_tra_` | `is_room_available()`, `requires_age_warning()`, `kiem_tra_mat_khau()` |
| Hằng số | `UPPER_SNAKE_CASE` | `LOAI_GHE_HOP_LE`, `TRANG_THAI_VE_HOP_LE`, `DEFAULT_SEAT_SURCHARGES` |
| Thuộc tính private / nội bộ | `self._ten` (1 dấu gạch dưới) | `self._ma_ve`, `self._ticket_repo` |

**Quy ước ngôn ngữ:**
- **Tầng `model/`:** Tên lớp, thuộc tính, phương thức nghiệp vụ dùng **tiếng Việt không dấu** (đồng bộ 100% với báo cáo & sơ đồ lớp UML: `Phim`, `SuatChieu`, `Ve`, `HoaDon`, `NguoiDung`, `KhachHang`, `NhanVien`, `PhongChieu`, `Ghe`, `GheSuatChieu`).
- **Tầng `service/`, `repository/`, `view/`:** Tên lớp và phương thức dùng **tiếng Anh** theo chuẩn kiến trúc (`BookingService`, `MovieScheduleService`, `CheckInService`, `UserService`, `IRepository`, `BookingView`, ...).
- **Docstring, comment, thông báo lỗi, chữ in ra màn hình:** **Tiếng Việt có dấu**.

---

## 2. Quy tắc phân tầng (3 tầng)

Chiều gọi lệnh chỉ đi **một hướng** từ trên xuống: `view → service → model & repository`, và `repository ╌╌> model`.

| Tầng (Package) | Được làm | Cấm |
|---|---|---|
| `view/` | `input()`, `print()`, chuyển chuỗi nhập thành `int`/`float`/`datetime`, gọi `service`, hiển thị kết quả và thông báo lỗi | Tính tiền, kiểm tra `BR1–BR7`, đọc/ghi file JSON, `import` từ `repository/` |
| `service/` | Điều phối Use Case (`UC1–UC6`), kiểm tra quy tắc nghiệp vụ (`BR1–BR7`), thao tác thực thể `model`, gọi đọc/ghi qua `IRepository*` | `print()`, `input()`, `import` từ `view/`, `import` trực tiếp lớp cụ thể `*Repository` |
| `repository/` | Đọc/ghi file JSON, chuyển đổi qua lại giữa JSON và đối tượng `model` (`to_dict`/`from_dict`) | `print()`, `input()`, chứa quy tắc nghiệp vụ, `import` từ `service/` hoặc `view/` |
| `model/` | Đóng gói thuộc tính, kiểm tra dữ liệu hợp lệ (validate trong setter), `to_dict()`, `from_dict()` | `print()`, `input()`, đọc/ghi file, `import` từ `repository/`, `service/`, hoặc `view/` |

**Quy tắc tiêm phụ thuộc (Dependency Injection):**
- Tầng `service/` **chỉ phụ thuộc vào interface** (`IRepository[T]`, `ITicketRepository`, `IUserRepository`), không biết dữ liệu lưu bằng JSON hay SQL.
- **`main.py`** là **nơi duy nhất** khởi tạo các đối tượng cụ thể (`MovieRepository`, `TicketRepository`, ...) và truyền vào qua constructor của `service` và `view`.

---

## 3. Cấu trúc thư mục
'''
cinema_booking_system/
├── app/
│   ├── __init__.py
│   ├── model/                              # 10 lớp thực thể miền (Entity)
│   │   ├── __init__.py
│   │   ├── nguoi_dung.py                   # NguoiDung (lớp cha trừu tượng)
│   │   ├── khach_hang.py                   # KhachHang (kế thừa NguoiDung)
│   │   ├── nhan_vien.py                    # NhanVien (kế thừa NguoiDung)
│   │   ├── phim.py                         # Phim
│   │   ├── phong_chieu.py                  # PhongChieu
│   │   ├── ghe.py                          # Ghe
│   │   ├── suat_chieu.py                   # SuatChieu
│   │   ├── ghe_suat_chieu.py               # GheSuatChieu
│   │   ├── ve.py                           # Ve
│   │   └── hoa_don.py                      # HoaDon
│   ├── repository/                         # Tầng lưu trữ (Repository Pattern)
│   │   ├── __init__.py
│   │   ├── i_repository.py                 # IRepository<T>
│   │   ├── movie_repository.py             # MovieRepository (IRepository[Phim])
│   │   ├── room_repository.py              # RoomRepository (IRepository[PhongChieu])
│   │   ├── showtime_repository.py       # ShowtimeRepository (IRepository[SuatChieu])
│   │   ├── ticket_repository.py            # TicketRepository (ITicketRepository)
│   │   ├── invoice_repository.py           # InvoiceRepository (IRepository[HoaDon])
│   │   └── user_repository.py              # UserRepository (IUserRepository)
│   ├── service/                            # 4 lớp xử lý nghiệp vụ (BR1–BR7)
│   │   ├── __init__.py
│   │   ├── movie_schedule_service.py       # MovieScheduleService
│   │   ├── booking_service.py              # BookingService
│   │   ├── check_in_service.py             # CheckInService
│   │   └── user_service.py                 # UserService
│   ├── strategy/                           
│   │   ├── __init__.py
│   │   └── strategy.py      
│   ├── factory/                           
│   │   ├── __init__.py
│   │   └── factory.py       
│   └── view/                               # 4 lớp giao diện Console (chỉ nhập/xuất)
│       ├── __init__.py
│       ├── main_menu_view.py               # MainMenuView
│       ├── booking_view.py                 # BookingView
│       ├── check_in_view.py                # CheckInView
│       └── admin_view.py                   # AdminView
├── data/                                   # 6 file dữ liệu JSON (tách khỏi mã nguồn)
│   ├── movies.json
│   ├── rooms.json
│   ├── showtimes.json
│   ├── tickets.json
│   ├── invoices.json
│   └── users.json
├── tests/                                  # Bộ kiểm thử đơn vị (unittest)
│   ├── __init__.py
│   └── test_cinema_system.py
├── main.py                                 # Điểm khởi chạy & tiêm phụ thuộc (DI)
├── config.json                         # Cấu hình đường dẫn dữ liệu & tham số BR1–BR7
├── CONVENTIONS.md                          # Quy ước đặt tên & cấu trúc code
├── .gitignore
├── cinema_booking_system.exe
└── README.md                               # Hướng dẫn cài đặt và chạy chương trình
'''


## 4. Import

Thứ tự nhóm import trong mỗi file `.py`:

```python
# 1. Future annotations & thư viện chuẩn
from __future__ import annotations

from datetime import datetime, timedelta
from pathlib import Path

# 2. Import nội bộ dự án (dùng import tuyệt đối từ tên package)
from model.hoa_don import HoaDon
from model.ve import Ve
from repository.i_repository import IRepository
from service.movie_schedule_service import MovieScheduleService
```

- Không dùng `from ... import *`.
- Không import tương đối kiểu `from ..model import ...`.
- Dùng `if TYPE_CHECKING:` khi có tham chiếu vòng chỉ phục vụ type hint (ví dụ giữa `ghe_suat_chieu.py` và `suat_chieu.py`).

---

## 5. Đóng gói (Encapsulation)

- **Mọi thuộc tính đều nội bộ/private** (`self._x`). Bên ngoài đọc thông qua `@property`.
- Thuộc tính nào cho phép sửa thì có **setter kèm kiểm tra dữ liệu (`raise ValueError(...)`)**. Hàm `__init__` gán qua setter để chặn dữ liệu sai ngay từ lúc khởi tạo.
- **Không trả trực tiếp list gốc** của thuộc tính chứa danh sách (`danh_sach_ghe`, `danh_sach_ve`, `danh_sach_ghe_suat_chieu`). Luôn trả về bản sao `list(self._danh_sach_...)` để tránh bên ngoài sửa ngoài ý muốn.

```python
@property
def danh_sach_ve(self) -> list[Ve]:
    return list(self._danh_sach_ve)   # trả bản sao, không trả self._danh_sach_ve
```

---

## 6. Kiểu dữ liệu & Tiền tố mã định danh

| Dữ liệu | Kiểu | Quy tắc |
|---|---|---|
| Tiền (giá vé, tổng tiền) | `float` | Không âm; làm tròn nguyên đồng bằng `round(...)` và định dạng `f"{int(x):,}đ"` khi hiển thị |
| Ngày giờ chiếu, check-in | `datetime` | Không lưu chuỗi trong đối tượng; lưu ISO-8601 trong JSON (`isoformat(timespec="seconds")`). Hàm phụ thuộc "hiện tại" nhận tham số tùy chọn `now: datetime \| None = None` để dễ viết Unit Test |
| Mã định danh | `str` | Tiền tố + 2 chữ số (xem bảng dưới) |
| Trạng thái, phân loại | `str` (kiểm tra theo hằng tuple `*_HOP_LE`) | Ví dụ: `("Thuong", "VIP", "Couple")`, `("2D", "3D", "IMAX")`, `("DaDat", "DaCheckIn", "DaHuy")` |

**Tiền tố mã định danh:**

| Đối tượng | Tiền tố | Ví dụ |
|---|---|---|
| Phim | `M` | `M01`, `M02` |
| Phòng chiếu | `P` | `P01`, `P02` |
| Ghế | `<MaPhong>-<Hang><So>` | `P01-A1`, `P01-B2` |
| Suất chiếu | `SC` | `SC01`, `SC02` |
| Vé | `V` | `V01`, `V02` |
| Mã QR | `QR-<MaSuat>-<MaGhe>` | `QR-SC01-P01B1` |
| Hóa đơn | `HD` | `HD01`, `HD02` |
| Khách hàng | `KH` | `KH01`, `KH02` |
| Nhân viên | `NV` | `NV01`, `NV02` |

- **Type hint bắt buộc** cho tham số và giá trị trả về của mọi phương thức public.

---

## 7. Xử lý lỗi

- **Tầng `model/`:** Kiểm tra dữ liệu đầu vào trong setter và `raise ValueError("...")` với thông báo tiếng Việt rõ ràng.
- **Tầng `repository/`:** Khi đọc/ghi JSON thất bại, `raise RuntimeError(...)` kèm tên file và nguyên nhân lỗi.
- **Tầng `service/`:** Các hàm kiểm tra nghiệp vụ trả về `bool`, `None` hoặc `(bool, str)` và lưu thông báo lỗi chi tiết (kèm mã `BR1–BR7`) vào thuộc tính `self.last_error`.
- **Tầng `view/`:** Bắt `ValueError` khi người dùng nhập sai định dạng (số, ngày giờ) và in `service.last_error` ra màn hình khi nghiệp vụ từ chối.
- **Cấm `except:` trống** không rõ nguyên nhân.

---

## 8. Cấu hình (`config.json`)

- Mọi đường dẫn file dữ liệu (`data_paths`) và các tham số quy tắc nghiệp vụ (`business_rules`: `max_seats_per_order`, `cleaning_buffer_minutes`, `cancel_before_minutes`, `checkin_before_minutes`, `checkin_after_minutes`, `seat_surcharges`, `room_surcharges`, `member_discounts`, `membership_thresholds`, `points_per_1000_vnd`, `age_restricted_labels`) đều đặt trong `config.json`.
- Chỉ `main.py` đọc `config.json` thông qua hàm `load_config()` và truyền tham số xuống các Service.
- Không gán cứng đường dẫn tuyệt đối; luôn dùng `pathlib.Path` tính từ thư mục dự án.

---

## 9. Lưu dữ liệu (JSON)

Mỗi lớp thực thể cần lưu trữ có 2 phương thức:

```python
def to_dict(self) -> dict[str, object]: ...

@classmethod
def from_dict(cls, data: dict[str, object]) -> "TenLop": ...
```

Quy ước trong file JSON:
- Khóa (key) dùng **`camelCase`** (ví dụ: `maPhim`, `thoiGianBatDau`, `giaVeThucTe`, `trangThaiThanhToan`) đồng bộ với thiết kế lớp trong báo cáo.
- `datetime` lưu dạng chuỗi ISO: `"2026-12-24T10:15:00"`.
- Lớp có kế thừa (`NguoiDung` → `KhachHang`, `NhanVien`) lưu thêm khóa `"loaiNguoiDung"` (`"KhachHang"` hoặc `"NhanVien"`) để `UserRepository` khởi tạo đúng lớp con.
- Các đối tượng liên kết tham chiếu bằng **mã định danh** (`maPhim`, `maPhong`, `maSuat`, `maGhe`, `danhSachMaVe`), không lồng nguyên đối tượng con vào JSON.

---

## 10. Docstring & comment

- Mỗi lớp có docstring ngắn gọn mô tả vai trò của lớp.
- Các hàm trong `service/` ghi rõ mã Use Case (`UC01–UC06`) và quy tắc nghiệp vụ (`BR1–BR7`) trong docstring:

```python
def cancel_ticket(self, ma_ve: str, now: datetime | None = None) -> bool:
    """BR5: Hủy vé trước giờ chiếu tối thiểu 60 phút, chưa check-in, giải phóng ghế."""
```

- Comment ngắn gọn giải thích **vì sao** xử lý như vậy (ví dụ giải phóng ghế khi thanh toán lỗi, chuyển hóa đơn sang `DaHoanTien` khi mọi vé trong hóa đơn đều đã hủy).

---

## 11. Kiểm thử (`unittest`)

- Bộ kiểm thử đặt trong `tests/test_cinema_system.py`, sử dụng thư viện chuẩn **`unittest`**.
- Tên hàm test bắt đầu bằng `test_`, nêu rõ quy tắc/nghiệp vụ kiểm tra (ví dụ: ` test_tc01_search_movies `, `test_tc03_br1_prevent_double_booking `, `test_tc05_br4_online_max_8_seats `, `test_tc12_user_role_permission `).
- **Không ghi đè lên thư mục `data/` thật:** dùng `tempfile.TemporaryDirectory()` và `shutil.copytree()` để tạo bản sao tạm trong `setUp()`.

- Chạy kiểm thử trước khi đóng gói/nộp bài:

```bash
python -m unittest discover -s tests -v

hoặc

python tests/test_cinema_system.py
```

---

## 12. Định dạng code

- Thụt lề **4 dấu cách**, không dùng tab.
- Độ dài dòng khuyến nghị tối đa **100 ký tự**.
- Mỗi file `.py` chứa **một lớp chính** tương ứng với tên file (ví dụ `booking_service.py` chứa `BookingService`).
- Mã hóa file: **UTF-8**.
