from __future__ import annotations

from datetime import datetime, timedelta

from app.model.phim import Phim
from app.model.suat_chieu import SuatChieu
from app.service.booking_service import BookingService
from app.service.movie_schedule_service import MovieScheduleService


class AdminView:
    """Giao diện quản trị phim, phòng chiếu, suất chiếu và doanh thu (UC06)."""

    def __init__(
        self,
        schedule_service: MovieScheduleService,
        booking_service: BookingService,
    ) -> None:
        self._schedule_service = schedule_service
        self._booking_service = booking_service

    def show_admin_menu(self) -> None:
        while True:
            print("\n=== MENU QUẢN LÝ RẠP (ADMIN) ===")
            print("1. Danh sách phim")
            print("2. Thêm phim mới")
            print("3. Cập nhật thông tin phim")
            print("4. Xóa phim")
            print("5. Xem phòng chiếu & cấu hình ghế")
            print("6. Danh sách lịch chiếu")
            print("7. Tạo suất chiếu mới")
            print("8. Báo cáo doanh thu")
            print("0. Quay lại")
            choice = input("Chọn chức năng: ").strip()

            if choice == "1":
                self._show_movies()
            elif choice == "2":
                self.input_new_movie()
            elif choice == "3":
                self.input_update_movie()
            elif choice == "4":
                self.input_delete_movie()
            elif choice == "5":
                self._show_rooms()
            elif choice == "6":
                self._show_showtimes()
            elif choice == "7":
                self.input_new_showtime()
            elif choice == "8":
                self.show_revenue_report()
            elif choice == "0":
                return
            else:
                print("Lựa chọn không hợp lệ.")

    def _show_movies(self) -> None:
        print("\n--- DANH SÁCH PHIM ---")
        for movie in self._schedule_service.get_all_movies():
            print(f"  {movie}")

    def _show_rooms(self) -> None:
        print("\n--- PHÒNG CHIẾU ---")
        for room in self._schedule_service.get_all_rooms():
            print(f"  {room}")
            print("    Ghế: " + ", ".join(str(g) for g in room.danh_sach_ghe))

    def _show_showtimes(self) -> None:
        print("\n--- LỊCH CHIẾU ---")
        for suat in self._schedule_service.get_all_showtimes():
            print(f"  {suat}")

    def input_new_movie(self) -> None:
        print("\n=== THÊM PHIM MỚI ===")
        suggested_id = self._schedule_service.generate_movie_id()
        ma_phim = input(f"Mã phim (Enter dùng {suggested_id}): ").strip().upper() or suggested_id
        ten_phim = input("Tên phim: ").strip()
        the_loai = input("Thể loại: ").strip()
        raw_duration = input("Thời lượng (phút): ").strip()
        dao_dien = input("Đạo diễn: ").strip()
        do_tuoi = input("Nhãn độ tuổi (P / T13 / T16 / T18): ").strip().upper()
        trang_thai = (
            input("Trạng thái (DangChieu / SapChieu / NgungChieu) [DangChieu]: ").strip()
            or "DangChieu"
        )

        try:
            phim = Phim(
                ma_phim=ma_phim,
                ten_phim=ten_phim,
                the_loai=the_loai,
                thoi_luong=int(raw_duration),
                dao_dien=dao_dien,
                do_tuoi_gioi_han=do_tuoi,
                trang_thai=trang_thai,
            )
        except ValueError as exc:
            print(f"[LỖI DỮ LIỆU] {exc}")
            return

        if self._schedule_service.add_movie(phim):
            print(f"[THÀNH CÔNG] Đã thêm phim: {phim}")
        else:
            print(f"[THẤT BẠI] {self._schedule_service.last_error}")

    def input_update_movie(self) -> None:
        self._show_movies()
        ma_phim = input("\nNhập mã phim cần sửa (0 để hủy): ").strip().upper()
        if ma_phim == "0":
            return
        if self._schedule_service.get_movie_by_id(ma_phim) is None:
            print(f"Không tìm thấy phim '{ma_phim}'.")
            return
        print("(Enter để giữ nguyên giá trị cũ)")
        ten_phim = input("Tên phim mới: ").strip() or None
        the_loai = input("Thể loại mới: ").strip() or None
        raw_duration = input("Thời lượng mới (phút): ").strip()
        thoi_luong: int | None = None
        if raw_duration:
            try:
                thoi_luong = int(raw_duration)
            except ValueError:
                print("[LỖI] Thời lượng phải là số nguyên.")
                return
        dao_dien = input("Đạo diễn mới: ").strip() or None
        do_tuoi = input("Nhãn độ tuổi mới (P/T13/T16/T18): ").strip().upper() or None
        trang_thai = input("Trạng thái mới (DangChieu/SapChieu/NgungChieu): ").strip() or None

        if self._schedule_service.update_movie(
            ma_phim,
            ten_phim=ten_phim,
            the_loai=the_loai,
            thoi_luong=thoi_luong,
            dao_dien=dao_dien,
            do_tuoi_gioi_han=do_tuoi,
            trang_thai=trang_thai,
        ):
            print(f"[THÀNH CÔNG] Đã cập nhật phim {ma_phim}.")
        else:
            print(f"[THẤT BẠI] {self._schedule_service.last_error}")

    def input_delete_movie(self) -> None:
        self._show_movies()
        ma_phim = input("\nNhập mã phim cần xóa (0 để hủy): ").strip().upper()
        if ma_phim == "0":
            return
        if self._schedule_service.delete_movie(ma_phim):
            print(f"[THÀNH CÔNG] Đã xóa phim {ma_phim}.")
        else:
            print(f"[THẤT BẠI] {self._schedule_service.last_error}")

    def input_new_showtime(self) -> None:
        print("\n=== TẠO SUẤT CHIẾU MỚI ===")
        self._show_movies()
        self._show_rooms()
        self._show_showtimes()

        suggested_id = self._schedule_service.generate_showtime_id()
        ma_suat = (
            input(f"\nMã suất chiếu (Enter dùng {suggested_id}): ").strip().upper()
            or suggested_id
        )
        ma_phim = input("Mã phim: ").strip().upper()
        ma_phong = input("Mã phòng: ").strip().upper()
        raw_start = input("Thời gian bắt đầu (YYYY-MM-DD HH:MM, vd 2026-12-24 14:30): ").strip()
        raw_price = input("Giá vé cơ bản (VNĐ): ").strip()

        phim = self._schedule_service.get_movie_by_id(ma_phim)
        phong = self._schedule_service.get_room_by_id(ma_phong)
        if phim is None or phong is None:
            print("[LỖI] Mã phim hoặc mã phòng không tồn tại.")
            return

        try:
            bat_dau = datetime.strptime(raw_start, "%Y-%m-%d %H:%M")
            gia_co_ban = float(raw_price)
            ket_thuc = bat_dau + timedelta(minutes=phim.thoi_luong)
            suat = SuatChieu(
                ma_suat=ma_suat,
                phim=phim,
                phong_chieu=phong,
                thoi_gian_bat_dau=bat_dau,
                thoi_gian_ket_thuc=ket_thuc,
                gia_ve_co_ban=gia_co_ban,
            )
        except ValueError as exc:
            print(f"[LỖI DỮ LIỆU] {exc}")
            return

        if self._schedule_service.create_showtime(suat):
            print(f"[THÀNH CÔNG] Đã tạo suất chiếu: {suat}")
        else:
            print(f"[THẤT BẠI] {self._schedule_service.last_error}")

    def show_revenue_report(self) -> None:
        summary = self._booking_service.get_revenue_summary()
        total = float(summary["total_revenue"])  # type: ignore[arg-type]
        print("\n=== BÁO CÁO DOANH THU ===")
        print(f"  Tổng doanh thu (DaThanhToan): {int(total):,}đ")
        print(f"  Số hóa đơn đã thanh toán    : {summary['paid_invoice_count']}")
        print(f"  Số hóa đơn đã hoàn tiền     : {summary['refunded_invoice_count']}")
        print("  --- Theo kênh bán ---")
        by_channel = summary["by_channel"]
        if isinstance(by_channel, dict):
            for channel, amount in by_channel.items():
                print(f"    {channel}: {int(amount):,}đ")
        print("  --- Theo phim (vé hiệu lực) ---")
        by_movie = summary["by_movie"]
        if isinstance(by_movie, dict) and by_movie:
            for title, amount in by_movie.items():
                print(f"    {title}: {int(amount):,}đ")
        else:
            print("    (Chưa có vé hiệu lực.)")
