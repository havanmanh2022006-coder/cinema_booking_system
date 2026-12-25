from __future__ import annotations

from app.model.ghe import Ghe
from app.model.khach_hang import KhachHang
from app.model.nhan_vien import NhanVien
from app.service.booking_service import BookingService
from app.service.movie_schedule_service import MovieScheduleService
from app.service.user_service import UserService


class BookingView:
    """Giao diện tra cứu phim, lịch chiếu, sơ đồ ghế, đặt/bán vé và hủy/đổi vé."""

    def __init__(
        self,
        schedule_service: MovieScheduleService,
        booking_service: BookingService,
        user_service: UserService | None = None,
    ) -> None:
        self._schedule_service = schedule_service
        self._booking_service = booking_service
        self._user_service = user_service

    def show_movie_list(self) -> None:
        movies = self._schedule_service.get_all_movies()
        print("\n=== DANH SÁCH PHIM ===")
        if not movies:
            print("(Chưa có dữ liệu phim.)")
            return
        for movie in movies:
            print(f"  {movie}")

    def search_movies_prompt(self) -> None:
        keyword = input("\nNhập từ khóa (tên phim / thể loại / đạo diễn): ").strip()
        results = self._schedule_service.search_movies(keyword)
        print(f"\n=== KẾT QUẢ TÌM KIẾM ('{keyword}') ===")
        if not results:
            print("Không tìm thấy phim phù hợp.")
            return
        for movie in results:
            print(f"  {movie}")

    def show_showtimes(self, ma_phim: str | None = None) -> None:
        if ma_phim:
            showtimes = self._schedule_service.get_showtimes_by_movie(ma_phim)
            print(f"\n=== LỊCH CHIẾU PHIM {ma_phim.upper()} ===")
        else:
            showtimes = self._schedule_service.get_all_showtimes()
            print("\n=== TOÀN BỘ LỊCH CHIẾU ===")
        if not showtimes:
            print("(Chưa có suất chiếu nào.)")
            return
        for suat in showtimes:
            print(f"  {suat}")

    def show_seat_map(self, ma_suat: str) -> None:
        seat_statuses = self._schedule_service.get_seat_status_by_showtime(ma_suat)
        if not seat_statuses:
            print(f"Không tìm thấy suất chiếu '{ma_suat}'.")
            return
        print(f"\n=== SƠ ĐỒ GHẾ SUẤT {ma_suat.upper()} ===")
        print("  Chú thích: [ ] Trống | [~] Giữ chỗ | [X] Đã bán")
        rows: dict[str, list[str]] = {}
        for gsc in seat_statuses:
            mark = " " if gsc.trang_thai == "Trong" else ("~" if gsc.trang_thai == "GiuCho" else "X")
            label = f"{gsc.ghe.ma_ghe}({gsc.ghe.loai_ghe})[{mark}]"
            rows.setdefault(gsc.ghe.hang_ghe, []).append(label)
        for row_key in sorted(rows.keys()):
            print(f"  Hàng {row_key}: " + "  ".join(rows[row_key]))

    def _parse_seats_from_input(self, ma_suat: str, raw_input: str) -> list[Ghe] | None:
        suat = self._schedule_service.get_showtime_by_id(ma_suat)
        if suat is None:
            print(f"Không tìm thấy suất chiếu '{ma_suat}'.")
            return None
        tokens = [tok.strip().upper() for tok in raw_input.split(",") if tok.strip()]
        if not tokens:
            print("Bạn chưa nhập mã ghế nào.")
            return None
        selected: list[Ghe] = []
        for token in tokens:
            ghe = suat.phong_chieu.tim_ghe(token)
            if ghe is None:
                print(f"Mã ghế '{token}' không tồn tại trong {suat.phong_chieu.ten_phong}.")
                return None
            selected.append(ghe)
        return selected

    def input_booking_order(self, kh: KhachHang) -> None:
        """UC02: Luồng đặt vé trực tuyến dành cho Khách hàng."""
        print("\n=== ĐẶT VÉ TRỰC TUYẾN (ONLINE) ===")
        self.show_showtimes()
        ma_suat = input("\nNhập mã suất chiếu (0 để hủy): ").strip().upper()
        if ma_suat == "0":
            return
        self.show_seat_map(ma_suat)
        if self._schedule_service.get_showtime_by_id(ma_suat) is None:
            return

        while True:
            raw_seats = input(
                "Nhập danh sách mã ghế (cách nhau bởi dấu phẩy, vd P01-A1,P01-A2; 0 để hủy): "
            ).strip()
            if raw_seats == "0":
                return
            ds_ghe = self._parse_seats_from_input(ma_suat, raw_seats)
            if ds_ghe is None:
                continue
            if not self._booking_service.reserve_seats(ma_suat, ds_ghe, kenh_ban="Online"):
                print(f"[LỖI] {self._booking_service.last_error}")
                self.show_seat_map(ma_suat)
                continue
            break

        details, total = self._booking_service.preview_order_price(ma_suat, ds_ghe, kh)
        print("\n--- TÓM TẮT ĐƠN HÀNG ---")
        for ghe, price in details:
            print(f"  Ghế {ghe.ma_ghe} ({ghe.loai_ghe}): {int(price):,}đ")
        print(f"  Hạng thành viên: {kh.hang_thanh_vien}")
        print(f"  TỔNG TIỀN      : {int(total):,}đ")

        confirm = input("Xác nhận thanh toán Online? (y/n): ").strip().lower()
        payment_ok = confirm == "y"
        invoice = self._booking_service.create_order(
            kh=kh,
            nv=None,
            ma_suat=ma_suat,
            ds_ghe=ds_ghe,
            kenh_ban="Online",
            payment_confirmed=payment_ok,
            seats_already_held=True,
        )
        if invoice is None:
            print(f"\n[THÔNG BÁO] {self._booking_service.last_error}")
            return

        print("\n[THÀNH CÔNG] Đặt vé Online hoàn tất!")
        print(f"  {invoice}")
        for ve in invoice.danh_sach_ve:
            print(f"    -> {ve}")

    def input_counter_sale(self, nv: NhanVien) -> None:
        """UC03: Luồng bán vé trực tiếp tại quầy dành cho Nhân viên."""
        print("\n=== BÁN VÉ TẠI QUẦY (OFFLINE) ===")
        self.show_showtimes()
        ma_suat = input("\nNhập mã suất chiếu (0 để hủy): ").strip().upper()
        if ma_suat == "0":
            return
        self.show_seat_map(ma_suat)
        if self._schedule_service.get_showtime_by_id(ma_suat) is None:
            return

        while True:
            raw_seats = input(
                "Nhập danh sách mã ghế (cách nhau bởi dấu phẩy; 0 để hủy): "
            ).strip()
            if raw_seats == "0":
                return
            ds_ghe = self._parse_seats_from_input(ma_suat, raw_seats)
            if ds_ghe is None:
                continue
            if not self._booking_service.reserve_seats(ma_suat, ds_ghe, kenh_ban="Offline"):
                print(f"[LỖI] {self._booking_service.last_error}")
                self.show_seat_map(ma_suat)
                continue
            break

        kh: KhachHang | None = None
        if self._user_service is not None:
            phone = input("Nhập SĐT hội viên (Enter để bỏ qua nếu khách vãng lai): ").strip()
            if phone:
                found = self._user_service.find_customer_by_phone(phone)
                if found is None:
                    print("Không tìm thấy hội viên với SĐT này -> tính như khách vãng lai.")
                else:
                    kh = found
                    print(f"Đã gắn hội viên: {kh.ho_ten} (Hạng {kh.hang_thanh_vien})")

        age_confirmed = True
        needs_warn, label = self._booking_service.requires_age_warning(ma_suat)
        if needs_warn:
            print(f"\n[CẢNH BÁO ĐỘ TUỔI] Phim gắn nhãn {label}.")
            age_confirmed = (
                input("Xác nhận khách hàng đủ độ tuổi xem phim? (y/n): ").strip().lower() == "y"
            )
            if not age_confirmed:
                self._booking_service.release_seats(ma_suat, ds_ghe)
                print("Đã hủy giao dịch do khách không đủ độ tuổi.")
                return

        details, total = self._booking_service.preview_order_price(ma_suat, ds_ghe, kh)
        print("\n--- TÓM TẮT HÓA ĐƠN QUẦY ---")
        for ghe, price in details:
            print(f"  Ghế {ghe.ma_ghe} ({ghe.loai_ghe}): {int(price):,}đ")
        print(f"  TỔNG TIỀN: {int(total):,}đ")

        payment_ok = (
            input("Xác nhận đã thu tiền mặt / chuyển khoản? (y/n): ").strip().lower() == "y"
        )
        invoice = self._booking_service.create_order(
            kh=kh,
            nv=nv,
            ma_suat=ma_suat,
            ds_ghe=ds_ghe,
            kenh_ban="Offline",
            payment_confirmed=payment_ok,
            age_confirmed=age_confirmed,
            seats_already_held=True,
        )
        if invoice is None:
            print(f"\n[THÔNG BÁO] {self._booking_service.last_error}")
            return

        print("\n[THÀNH CÔNG] Xuất vé tại quầy hoàn tất!")
        print(f"  {invoice}")
        for ve in invoice.danh_sach_ve:
            print(f"    -> {ve}")

    def show_customer_tickets(self, kh: KhachHang) -> None:
        tickets = self._booking_service.get_tickets_by_customer(kh.ma_nd)
        print(f"\n=== VÉ CỦA {kh.ho_ten.upper()} ===")
        if not tickets:
            print("(Bạn chưa có vé nào.)")
            return
        for ve in tickets:
            print(f"  {ve}")

    def input_cancel_ticket(self, kh: KhachHang | None = None) -> None:
        """UC04: Hủy vé."""
        print("\n=== HỦY VÉ ===")
        if kh is not None:
            self.show_customer_tickets(kh)
        else:
            print("Danh sách vé hiện có:")
            for ve in self._booking_service.get_all_tickets():
                print(f"  {ve}")
        ma_ve = input("\nNhập mã vé cần hủy (0 để quay lại): ").strip().upper()
        if ma_ve == "0":
            return
        if self._booking_service.cancel_ticket(ma_ve):
            print(f"[THÀNH CÔNG] Đã hủy vé {ma_ve} và giải phóng ghế về trạng thái trống.")
        else:
            print(f"[THẤT BẠI] {self._booking_service.last_error}")

    def input_change_showtime(
        self,
        kh: KhachHang | None = None,
        nv: NhanVien | None = None,
    ) -> None:
        """UC04: Đổi suất chiếu."""
        print("\n=== ĐỔI SUẤT CHIẾU ===")
        if kh is not None:
            self.show_customer_tickets(kh)
        else:
            for ve in self._booking_service.get_all_tickets():
                print(f"  {ve}")
        ma_ve = input("\nNhập mã vé cần đổi (0 để quay lại): ").strip().upper()
        if ma_ve == "0":
            return
        self.show_showtimes()
        new_ma_suat = input("Nhập mã suất chiếu mới: ").strip().upper()
        self.show_seat_map(new_ma_suat)
        new_ma_ghe = input("Nhập mã ghế mới: ").strip().upper()
        new_invoice = self._booking_service.change_showtime(
            ma_ve, new_ma_suat, new_ma_ghe, nv=nv
        )
        if new_invoice is None:
            print(f"[THẤT BẠI] {self._booking_service.last_error}")
            return
        print("[THÀNH CÔNG] Đổi suất chiếu thành công!")
        print(f"  {new_invoice}")
        for ve in new_invoice.danh_sach_ve:
            print(f"    -> {ve}")
