"""Bộ 12 ca kiểm thử hệ thống cho Hệ thống Đặt vé & Xem phim tại rạp.

Bao phủ trọn bộ 7 quy tắc nghiệp vụ (BR1–BR7), các Use Case chính (UC01–UC06)
và 4 lớp tầng dịch vụ (MovieScheduleService, BookingService, CheckInService, UserService).
Dữ liệu kiểm thử được sao chép ra thư mục tạm để không ghi đè lên thư mục data/ thật.
"""

from __future__ import annotations

import shutil
import sys
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

# Đảm bảo import được gói `app` và `main` khi chạy trực tiếp file test
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.model.khach_hang import KhachHang
from app.model.nhan_vien import NhanVien
from app.model.suat_chieu import SuatChieu
from app.model.ve import Ve
from app.repository.invoice_repository import InvoiceRepository
from app.repository.movie_repository import MovieRepository
from app.repository.room_repository import RoomRepository
from app.repository.showtime_repository import ShowtimeRepository
from app.repository.ticket_repository import TicketRepository
from app.repository.user_repository import UserRepository
from app.service.booking_service import BookingService
from app.service.check_in_service import CheckInService
from app.service.movie_schedule_service import MovieScheduleService
from app.service.user_service import UserService
from main import load_config


class BaseCinemaTestCase(unittest.TestCase):
    """Lớp nền khởi tạo bản sao dữ liệu tạm, 6 Repository thật và 4 Service."""

    def setUp(self) -> None:
        self._temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._temp_dir.cleanup)

        temp_data_dir = Path(self._temp_dir.name) / "data"
        shutil.copytree(ROOT_DIR / "data", temp_data_dir)

        config = load_config(ROOT_DIR / "config.json")
        data_paths = config["data_paths"]
        rules = config["business_rules"]
        assert isinstance(data_paths, dict) and isinstance(rules, dict)
        self.rules = rules

        # Khởi tạo 6 Repository đọc/ghi trên bản sao JSON tạm
        self.movie_repo = MovieRepository(temp_data_dir / Path(str(data_paths["movies"])).name)
        self.room_repo = RoomRepository(temp_data_dir / Path(str(data_paths["rooms"])).name)
        self.user_repo = UserRepository(temp_data_dir / Path(str(data_paths["users"])).name)
        self.showtime_repo = ShowtimeRepository(
            temp_data_dir / Path(str(data_paths["showtimes"])).name,
            movie_repo=self.movie_repo,
            room_repo=self.room_repo,
        )
        self.ticket_repo = TicketRepository(
            temp_data_dir / Path(str(data_paths["tickets"])).name,
            showtime_repo=self.showtime_repo,
        )
        self.invoice_repo = InvoiceRepository(
            temp_data_dir / Path(str(data_paths["invoices"])).name,
            ticket_repo=self.ticket_repo,
            user_repo=self.user_repo,
        )
        self._temp_data_dir = temp_data_dir

        # Khởi tạo 4 Service theo đúng cơ chế tiêm phụ thuộc như main.py
        raw_thresholds = rules.get("membership_thresholds", {"Vang": 300, "KimCuong": 1000})
        raw_labels = rules.get("age_restricted_labels", ["T13", "T16", "T18"])
        assert isinstance(raw_thresholds, dict) and isinstance(raw_labels, list)

        self.user_service = UserService(
            user_repo=self.user_repo,
            membership_thresholds={k: int(v) for k, v in raw_thresholds.items()},
        )
        self.schedule_service = MovieScheduleService(
            movie_repo=self.movie_repo,
            room_repo=self.room_repo,
            showtime_repo=self.showtime_repo,
            cleaning_buffer_minutes=int(rules.get("cleaning_buffer_minutes", 15)),
        )
        self.booking_service = BookingService(
            ticket_repo=self.ticket_repo,
            invoice_repo=self.invoice_repo,
            schedule_service=self.schedule_service,
            user_service=self.user_service,
            config=rules,
        )
        self.check_in_service = CheckInService(
            ticket_repo=self.ticket_repo,
            checkin_before_minutes=int(rules.get("checkin_before_minutes", 30)),
            checkin_after_minutes=int(rules.get("checkin_after_minutes", 30)),
            age_restricted_labels=tuple(str(label) for label in raw_labels),
        )

        # Các thực thể mẫu lấy từ bản sao dữ liệu JSON
        self.now = datetime(2027, 12, 24, 8, 0)
        self.kh_vang = self._get_customer("KH01")
        self.kh_kim_cuong = self._get_customer("KH02")
        self.kh_bac = self._get_customer("KH03")
        self.nv_ban_ve = self._get_staff("NV01")
        self.nv_soat_ve = self._get_staff("NV02")
        self.nv_quan_ly = self._get_staff("NV03")

        self.sc01 = self._require_showtime("SC01")  # M01 (T18), P01 (2D), 10:15-12:15, 70.000đ
        self.sc02 = self._require_showtime("SC02")  # M02 (P),   P01 (2D), 12:30-14:15, 70.000đ
        self.sc03 = self._require_showtime("SC03")  # M03 (T16), P02 (3D), 18:00-20:10, 85.000đ
        self.sc04 = self._require_showtime("SC04")  # M01 (T18), P03 (IMAX), 19:30-21:30, 95.000đ

    def _get_customer(self, ma_kh: str) -> KhachHang:
        user = self.user_repo.find_by_id(ma_kh)
        assert isinstance(user, KhachHang), f"Không tìm thấy khách hàng mẫu {ma_kh}"
        return user

    def _get_staff(self, ma_nv: str) -> NhanVien:
        user = self.user_repo.find_by_id(ma_nv)
        assert isinstance(user, NhanVien), f"Không tìm thấy nhân viên mẫu {ma_nv}"
        return user

    def _require_showtime(self, ma_suat: str) -> SuatChieu:
        suat = self.schedule_service.get_showtime_by_id(ma_suat)
        assert suat is not None, f"Không tìm thấy suất chiếu mẫu {ma_suat}"
        return suat

    def _get_seat(self, suat: SuatChieu, ma_ghe: str):
        ghe = suat.phong_chieu.tim_ghe(ma_ghe)
        assert ghe is not None, f"Không tìm thấy ghế {ma_ghe} trong phòng {suat.phong_chieu.ma_phong}"
        return ghe


class TestCinemaBookingSystem(BaseCinemaTestCase):
    """Bộ 12 ca kiểm thử chính (TC01–TC12) tương ứng bảng Phần 18 (STT 18)."""

    # --- MovieScheduleService (UC01, UC06, BR2) ---

    def test_tc01_search_movies(self) -> None:
        """TC01: Tìm kiếm phim không phân biệt hoa/thường và trả [] khi không khớp (UC01)."""
        by_lower = self.schedule_service.search_movies("bóng đêm")
        by_upper = self.schedule_service.search_movies("BÓNG ĐÊM")
        self.assertEqual(len(by_lower), 1)
        self.assertEqual(by_lower[0].ma_phim, "M01")
        self.assertEqual([m.ma_phim for m in by_upper], ["M01"])

        by_genre = self.schedule_service.search_movies("hoạt hình")
        self.assertEqual([m.ma_phim for m in by_genre], ["M02"])

        by_director = self.schedule_service.search_movies("lê hoàng nam")
        self.assertEqual([m.ma_phim for m in by_director], ["M03"])

        self.assertEqual(self.schedule_service.search_movies("phim khong ton tai"), [])

    def test_tc02_br2_showtime_cleaning_buffer(self) -> None:
        """TC02 [BR2]: Chặn trùng giờ hoặc nghỉ 14 phút; cho phép đúng 15 phút và tạo ghế Trong."""
        movie_p = self.schedule_service.get_movie_by_id("M02")
        room_p01 = self.schedule_service.get_room_by_id("P01")
        assert movie_p is not None and room_p01 is not None
        duration = timedelta(minutes=movie_p.thoi_luong)

        # Trùng giờ với SC01 (10:15-12:15) trong phòng P01 -> phải chặn
        overlap_start = self.sc01.thoi_gian_bat_dau + timedelta(minutes=30)
        overlapping = SuatChieu(
            "SC05", movie_p, room_p01, overlap_start, overlap_start + duration, 70_000
        )
        self.assertFalse(
            self.schedule_service.is_room_available(
                "P01", overlapping.thoi_gian_bat_dau, overlapping.thoi_gian_ket_thuc
            )
        )
        self.assertFalse(self.schedule_service.create_showtime(overlapping, now=self.now))
        self.assertIn("BR2", self.schedule_service.last_error)

        # Cách SC02 (kết thúc 14:15) đúng 14 phút -> phải chặn
        gap_14_start = self.sc02.thoi_gian_ket_thuc + timedelta(minutes=14)
        too_close = SuatChieu(
            "SC06", movie_p, room_p01, gap_14_start, gap_14_start + duration, 70_000
        )
        self.assertFalse(
            self.schedule_service.is_room_available(
                "P01", too_close.thoi_gian_bat_dau, too_close.thoi_gian_ket_thuc
            )
        )
        self.assertFalse(self.schedule_service.create_showtime(too_close, now=self.now))
        self.assertIn("BR2", self.schedule_service.last_error)

        # Cách SC02 đúng 15 phút -> hợp lệ và khởi tạo đủ ghế ở trạng thái Trong
        gap_15_start = self.sc02.thoi_gian_ket_thuc + timedelta(minutes=15)
        exact_15 = SuatChieu(
            "SC07", movie_p, room_p01, gap_15_start, gap_15_start + duration, 70_000
        )
        self.assertTrue(
            self.schedule_service.is_room_available(
                "P01", exact_15.thoi_gian_bat_dau, exact_15.thoi_gian_ket_thuc
            )
        )
        self.assertTrue(self.schedule_service.create_showtime(exact_15, now=self.now))

        seat_statuses = self.schedule_service.get_seat_status_by_showtime("SC07")
        self.assertEqual(len(seat_statuses), len(room_p01.danh_sach_ghe))
        self.assertTrue(all(gsc.trang_thai == "Trong" for gsc in seat_statuses))

        # Xác nhận đã ghi xuống file JSON tạm
        reloaded_showtime_repo = ShowtimeRepository(
            self._temp_data_dir / "showtimes.json",
            movie_repo=self.movie_repo,
            room_repo=self.room_repo,
        )
        self.assertIsNotNone(reloaded_showtime_repo.find_by_id("SC07"))

    # --- BookingService (UC02, UC03, UC04, UC06, BR1, BR3, BR4, BR5) ---

    def test_tc03_br1_prevent_double_booking(self) -> None:
        """TC03 [BR1]: Không cho phép đặt trùng ghế đã ở trạng thái DaBan trong cùng suất."""
        # P01-B1 trong SC01 đã DaBan trong dữ liệu mẫu -> phải chặn
        sold_seat = self._get_seat(self.sc01, "P01-B1")
        blocked_initial = self.booking_service.create_order(
            self.kh_bac, None, "SC01", [sold_seat], "Online", now=self.now
        )
        self.assertIsNone(blocked_initial)
        self.assertIn("BR1", self.booking_service.last_error)

        # Đặt ghế trống P01-A1 lần 1 thành công, lần 2 cùng ghế phải bị chặn
        tickets_before = len(self.ticket_repo.find_all())
        free_seat = self._get_seat(self.sc01, "P01-A1")
        first_order = self.booking_service.create_order(
            self.kh_bac, None, "SC01", [free_seat], "Online", now=self.now
        )
        self.assertIsNotNone(first_order)

        duplicate_online = self.booking_service.create_order(
            self.kh_vang, None, "SC01", [free_seat], "Online", now=self.now
        )
        self.assertIsNone(duplicate_online)
        self.assertIn("BR1", self.booking_service.last_error)

        duplicate_offline = self.booking_service.create_order(
            None, self.nv_ban_ve, "SC01", [free_seat], "Offline", now=self.now
        )
        self.assertIsNone(duplicate_offline)
        self.assertIn("BR1", self.booking_service.last_error)
        self.assertEqual(len(self.ticket_repo.find_all()), tickets_before + 1)

    def test_tc04_br3_calculate_ticket_price(self) -> None:
        """TC04 [BR3]: Tính đúng giá vé theo loại ghế, định dạng phòng và hạng thành viên."""
        # Không áp dụng giảm giá thành viên (kh=None)
        price_std_2d = self.booking_service.calculate_ticket_price(
            self.sc01, self._get_seat(self.sc01, "P01-A1"), None
        )
        price_vip_2d = self.booking_service.calculate_ticket_price(
            self.sc01, self._get_seat(self.sc01, "P01-B3"), None
        )
        price_couple_3d = self.booking_service.calculate_ticket_price(
            self.sc03, self._get_seat(self.sc03, "P02-C1"), None
        )
        price_std_imax = self.booking_service.calculate_ticket_price(
            self.sc04, self._get_seat(self.sc04, "P03-A1"), None
        )
        self.assertEqual(price_std_2d, 70_000.0)     # Giá gốc 2D
        self.assertEqual(price_vip_2d, 90_000.0)     # 70.000 + 20.000 (VIP)
        self.assertEqual(price_couple_3d, 165_000.0) # 85.000 + 50.000 (Couple) + 30.000 (3D)
        self.assertEqual(price_std_imax, 125_000.0)  # 95.000 + 30.000 (IMAX)

        # Kiểm tra giảm giá theo hạng thành viên từ config.json (Bac 5%, Vang 10%, KimCuong 15%)
        self.assertEqual(
            self.booking_service.calculate_ticket_price(
                self.sc04, self._get_seat(self.sc04, "P03-A1"), self.kh_bac
            ),
            118_750.0,
        )
        self.assertEqual(
            self.booking_service.calculate_ticket_price(
                self.sc01, self._get_seat(self.sc01, "P01-B3"), self.kh_vang
            ),
            81_000.0,
        )
        self.assertEqual(
            self.booking_service.calculate_ticket_price(
                self.sc02, self._get_seat(self.sc02, "P01-C2"), self.kh_kim_cuong
            ),
            102_000.0,
        )

    def test_tc05_br4_online_max_8_seats(self) -> None:
        """TC05 [BR4]: Hóa đơn Online chỉ cho đặt tối đa 8 ghế/lần."""
        # SC04 (phòng P03) còn nguyên 10 ghế trống
        all_seats = self.sc04.phong_chieu.danh_sach_ghe
        tickets_before = len(self.ticket_repo.find_all())

        # Đặt 9 ghế Online -> phải từ chối
        order_9 = self.booking_service.create_order(
            self.kh_bac, None, "SC04", all_seats[:9], "Online", now=self.now
        )
        self.assertIsNone(order_9)
        self.assertIn("BR4", self.booking_service.last_error)
        self.assertEqual(len(self.ticket_repo.find_all()), tickets_before)

        # Đặt đúng 8 ghế Online -> thành công
        order_8 = self.booking_service.create_order(
            self.kh_bac, None, "SC04", all_seats[:8], "Online", now=self.now
        )
        self.assertIsNotNone(order_8)
        assert order_8 is not None
        self.assertEqual(len(order_8.danh_sach_ve), 8)
        self.assertEqual(len(self.ticket_repo.find_all()), tickets_before + 8)
        for ghe in all_seats[:8]:
            gsc = self.sc04.tim_ghe_suat_chieu(ghe.ma_ghe)
            assert gsc is not None
            self.assertEqual(gsc.trang_thai, "DaBan")

    def test_tc06_offline_order_walk_in_customer(self) -> None:
        """TC06 [UC03]: Bán vé Offline cho khách vãng lai (kh=None, gắn nhan_vien) hợp lệ."""
        seat = self._get_seat(self.sc02, "P01-A1")

        # Thiếu tài khoản nhân viên khi bán Offline -> phải chặn
        no_staff_order = self.booking_service.create_order(
            None, None, "SC02", [seat], "Offline", now=self.now
        )
        self.assertIsNone(no_staff_order)

        # Hợp lệ khi kh=None và có nhân viên bán vé NV01
        order = self.booking_service.create_order(
            None, self.nv_ban_ve, "SC02", [seat], "Offline", now=self.now
        )
        self.assertIsNotNone(order)
        assert order is not None
        self.assertEqual(order.kenh_ban, "Offline")
        self.assertIsNone(order.khach_hang)
        self.assertIsNotNone(order.nhan_vien)
        assert order.nhan_vien is not None
        self.assertEqual(order.nhan_vien.ma_nd, "NV01")
        self.assertEqual(order.trang_thai_thanh_toan, "DaThanhToan")
        self.assertEqual(order.tong_tien, 70_000.0)

        gsc = self.sc02.tim_ghe_suat_chieu("P01-A1")
        assert gsc is not None
        self.assertEqual(gsc.trang_thai, "DaBan")

    def test_tc07_br5_cancel_ticket_and_release_seat(self) -> None:
        """TC07 [BR5]: Hủy vé khi còn >= 60p, chưa check-in; hủy xong ghế về Trong."""
        seat1 = self._get_seat(self.sc04, "P03-A1")
        seat2 = self._get_seat(self.sc04, "P03-A2")
        order = self.booking_service.create_order(
            self.kh_vang, None, "SC04", [seat1, seat2], "Online", now=self.now
        )
        assert order is not None
        t1, t2 = order.danh_sach_ve
        start = self.sc04.thoi_gian_bat_dau

        # Còn 59 phút -> phải từ chối
        self.assertFalse(
            self.booking_service.cancel_ticket(t1.ma_ve, now=start - timedelta(minutes=59))
        )
        self.assertIn("BR5", self.booking_service.last_error)

        # Còn đúng 60 phút -> hợp lệ, vé DaHuy và ghế P03-A1 quay về Trong
        self.assertTrue(
            self.booking_service.cancel_ticket(t1.ma_ve, now=start - timedelta(minutes=60))
        )
        reloaded_t1 = self.ticket_repo.find_by_id(t1.ma_ve)
        assert reloaded_t1 is not None
        self.assertEqual(reloaded_t1.trang_thai, "DaHuy")
        gsc1 = next(
            g for g in self.schedule_service.get_seat_status_by_showtime("SC04")
            if g.ghe.ma_ghe == "P03-A1"
        )
        self.assertEqual(gsc1.trang_thai, "Trong")

        # Check-in vé t2 rồi thử hủy dù còn 120 phút -> phải từ chối
        self.assertTrue(
            self.check_in_service.check_in_ticket(t2.ma_ve, now=start - timedelta(minutes=10))
        )
        self.assertFalse(
            self.booking_service.cancel_ticket(t2.ma_ve, now=start - timedelta(minutes=120))
        )
        self.assertIn("BR5", self.booking_service.last_error)
        reloaded_t2 = self.ticket_repo.find_by_id(t2.ma_ve)
        assert reloaded_t2 is not None
        self.assertEqual(reloaded_t2.trang_thai, "DaCheckIn")

        # Hủy toàn bộ vé trong một hóa đơn đơn (V04 thuộc HD03) -> hóa đơn chuyển DaHoanTien
        self.assertTrue(
            self.booking_service.cancel_ticket(
                "V04", now=self.sc03.thoi_gian_bat_dau - timedelta(minutes=60)
            )
        )
        hd03 = self.invoice_repo.find_by_id("HD03")
        assert hd03 is not None
        self.assertEqual(hd03.trang_thai_thanh_toan, "DaHoanTien")

    def test_tc08_total_revenue_calculation(self) -> None:
        """TC08 [UC06]: Tổng doanh thu cộng đúng các hóa đơn đã thanh toán (trừ DaHoanTien)."""
        # Dữ liệu mẫu: HD01 (162.000) + HD02 (102.000) + HD03 (115.000) = 379.000
        # HD04 (118.750) có trạng thái DaHoanTien nên không được cộng
        base_revenue = self.booking_service.get_total_revenue()
        self.assertEqual(base_revenue, 379_000.0)

        order1 = self.booking_service.create_order(
            None, self.nv_ban_ve, "SC01", [self._get_seat(self.sc01, "P01-A1")],
            "Offline", now=self.now,
        )  # 70.000
        order2 = self.booking_service.create_order(
            None, self.nv_ban_ve, "SC01", [self._get_seat(self.sc01, "P01-B3")],
            "Offline", now=self.now,
        )  # 90.000
        assert order1 is not None and order2 is not None
        expected = base_revenue + order1.tong_tien + order2.tong_tien
        self.assertEqual(self.booking_service.get_total_revenue(), expected)

        # Hoàn tiền order1 -> doanh thu phải trừ đi order1.tong_tien
        self.assertTrue(
            self.booking_service.cancel_ticket(
                order1.danh_sach_ve[0].ma_ve,
                now=self.sc01.thoi_gian_bat_dau - timedelta(hours=2),
            )
        )
        self.assertEqual(
            self.booking_service.get_total_revenue(),
            base_revenue + order2.tong_tien,
        )

    # --- CheckInService (UC05, BR6, BR7) ---

    def test_tc09_br6_checkin_window_and_single_use(self) -> None:
        """TC09 [BR6]: Tìm vé theo mã/QR; check-in 1 lần trong [-30p, +30p]; chặn vé DaHuy."""
        # Đặt 2 vé phim nhãn P (SC02) để không bị ảnh hưởng bởi cảnh báo độ tuổi
        order = self.booking_service.create_order(
            self.kh_bac,
            None,
            "SC02",
            [self._get_seat(self.sc02, "P01-A1"), self._get_seat(self.sc02, "P01-A2")],
            "Online",
            now=self.now,
        )
        assert order is not None
        t1, t2 = order.danh_sach_ve
        start = self.sc02.thoi_gian_bat_dau

        # Tìm theo mã vé, mã QR (không phân biệt hoa/thường) và mã không tồn tại
        found_by_id = self.check_in_service.find_ticket_by_code(t1.ma_ve)
        found_by_qr = self.check_in_service.find_ticket_by_code(t1.ma_qr.lower())
        assert found_by_id is not None and found_by_qr is not None
        self.assertEqual(found_by_id.ma_ve, t1.ma_ve)
        self.assertEqual(found_by_qr.ma_ve, t1.ma_ve)
        self.assertIsNone(self.check_in_service.find_ticket_by_code("MA_SAI_999"))

        # Biên ngoài -31 phút -> từ chối; biên đúng -30 phút -> hợp lệ
        self.assertFalse(
            self.check_in_service.check_in_ticket(t1.ma_ve, now=start - timedelta(minutes=31))
        )
        self.assertIn("BR6", self.check_in_service.last_error)
        self.assertTrue(
            self.check_in_service.check_in_ticket(t1.ma_qr, now=start - timedelta(minutes=30))
        )
        reloaded_t1 = self.ticket_repo.find_by_id(t1.ma_ve)
        assert reloaded_t1 is not None
        self.assertEqual(reloaded_t1.trang_thai, "DaCheckIn")
        self.assertEqual(reloaded_t1.thoi_gian_check_in, start - timedelta(minutes=30))

        # Quét lại lần 2 -> từ chối
        self.assertFalse(self.check_in_service.check_in_ticket(t1.ma_ve, now=start))
        self.assertIn("BR6", self.check_in_service.last_error)

        # Biên ngoài +31 phút -> từ chối; biên đúng +30 phút -> hợp lệ
        self.assertFalse(
            self.check_in_service.check_in_ticket(t2.ma_ve, now=start + timedelta(minutes=31))
        )
        self.assertTrue(
            self.check_in_service.check_in_ticket(t2.ma_ve, now=start + timedelta(minutes=30))
        )

        # Vé đã hủy (V05 trong dữ liệu mẫu) -> phải từ chối
        self.assertFalse(
            self.check_in_service.check_in_ticket("V05", now=self.sc04.thoi_gian_bat_dau)
        )
        self.assertIn("BR6", self.check_in_service.last_error)

    def test_tc10_br7_age_warning_restricted_movies(self) -> None:
        """TC10 [BR7]: Cảnh báo độ tuổi với phim T13/T16/T18; không cảnh báo với phim P."""
        t_t18 = self.ticket_repo.find_by_id("V01")  # M01 - T18
        t_p = self.ticket_repo.find_by_id("V03")    # M02 - P
        t_t16 = self.ticket_repo.find_by_id("V04")  # M03 - T16
        assert t_t18 is not None and t_p is not None and t_t16 is not None

        # Tạo suất chiếu & vé tạm cho phim M04 (nhãn T13)
        movie_t13 = self.schedule_service.get_movie_by_id("M04")
        room_p03 = self.schedule_service.get_room_by_id("P03")
        assert movie_t13 is not None and room_p03 is not None
        start_t13 = datetime(2027, 12, 25, 10, 0)
        sc_t13 = SuatChieu(
            "SC05",
            movie_t13,
            room_p03,
            start_t13,
            start_t13 + timedelta(minutes=movie_t13.thoi_luong),
            90_000,
        )
        t_t13 = Ve("V99", "QR-SC05-P03A1", sc_t13, room_p03.danh_sach_ghe[0], 90_000, "DaDat")

        self.assertFalse(self.check_in_service.requires_age_warning(t_p))
        self.assertTrue(self.check_in_service.requires_age_warning(t_t13))
        self.assertTrue(self.check_in_service.requires_age_warning(t_t16))
        self.assertTrue(self.check_in_service.requires_age_warning(t_t18))

        # Từ chối check-in phim T18 khi nhân viên không xác nhận độ tuổi
        self.assertFalse(
            self.check_in_service.check_in_ticket(
                t_t18.ma_ve,
                now=self.sc01.thoi_gian_bat_dau,
                age_confirmed=False,
            )
        )
        self.assertIn("BR7", self.check_in_service.last_error)

    # --- UserService (Xác thực, Hội viên, Phân quyền) ---

    def test_tc11_user_login_register_and_points(self) -> None:
        """TC11: Đăng nhập đúng/sai mật khẩu, chặn trùng email/SĐT và cộng điểm tích lũy."""
        # Đăng nhập bằng email (không phân biệt hoa/thường), SĐT và sai mật khẩu
        self.assertIsNotNone(self.user_service.login("minhanh@gmail.com", "123456"))
        self.assertIsNotNone(self.user_service.login("MINHANH@GMAIL.COM", "123456"))
        self.assertIsNotNone(self.user_service.login("0901234561", "123456"))
        self.assertIsNone(self.user_service.login("minhanh@gmail.com", "sai_pass"))

        # Chặn đăng ký trùng email hoặc trùng số điện thoại
        users_before = len(self.user_repo.find_all())
        dup_email = KhachHang(
            "KH90", "Trung Email", "0999999991", "minhanh@gmail.com", "123456", 0, "Bac"
        )
        dup_phone = KhachHang(
            "KH91", "Trung SDT", "0901234561", "khac@gmail.com", "123456", 0, "Bac"
        )
        self.assertFalse(self.user_service.register_customer(dup_email))
        self.assertFalse(self.user_service.register_customer(dup_phone))

        # Đăng ký tài khoản hợp lệ mới (dùng đúng mã hạng không dấu "Bac")
        new_kh = KhachHang(
            "KH99", "Khach Hang Moi", "0908888888", "moi@gmail.com", "123456", 0, "Bac"
        )
        self.assertTrue(self.user_service.register_customer(new_kh))
        self.assertEqual(len(self.user_repo.find_all()), users_before + 1)

        # Cộng điểm tích lũy & tự động nâng hạng (Bac -> Vang tại 300, KimCuong tại 1000)
        self.assertTrue(self.user_service.update_points("KH03", 220))  # 80 + 220 = 300
        kh03 = self._get_customer("KH03")
        self.assertEqual(kh03.diem_tich_luy, 300)
        self.assertEqual(kh03.hang_thanh_vien, "Vang")

        self.assertTrue(self.user_service.update_points("KH03", 700))  # 300 + 700 = 1000
        kh03 = self._get_customer("KH03")
        self.assertEqual(kh03.diem_tich_luy, 1000)
        self.assertEqual(kh03.hang_thanh_vien, "KimCuong")

    def test_tc12_user_role_permission(self) -> None:
        """TC12: Trả True khi đúng vai trò; False khi sai vai trò hoặc user=None."""
        self.assertTrue(self.user_service.check_permission(self.nv_quan_ly, "QuanLy"))
        self.assertTrue(self.user_service.check_permission(self.nv_quan_ly, "Admin"))
        self.assertTrue(self.user_service.check_permission(self.nv_quan_ly, "Staff"))
        self.assertTrue(self.user_service.check_permission(self.nv_ban_ve, "BanVe"))
        self.assertTrue(self.user_service.check_permission(self.nv_soat_ve, "SoatVe"))
        self.assertTrue(self.user_service.check_permission(self.kh_vang, "KhachHang"))

        self.assertFalse(self.user_service.check_permission(self.nv_ban_ve, "QuanLy"))
        self.assertFalse(self.user_service.check_permission(self.nv_ban_ve, "SoatVe"))
        self.assertFalse(self.user_service.check_permission(self.nv_soat_ve, "BanVe"))
        self.assertFalse(self.user_service.check_permission(self.kh_vang, "QuanLy"))
        self.assertFalse(self.user_service.check_permission(self.kh_vang, "Staff"))
        self.assertFalse(self.user_service.check_permission(None, "SoatVe"))


if __name__ == "__main__":
    unittest.main(verbosity=2)