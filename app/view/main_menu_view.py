from __future__ import annotations

from app.model.khach_hang import KhachHang
from app.model.nguoi_dung import NguoiDung
from app.model.nhan_vien import NhanVien
from app.service.user_service import UserService
from app.view.admin_view import AdminView
from app.view.booking_view import BookingView
from app.view.check_in_view import CheckInView


class MainMenuView:
    """Màn hình chính: đăng nhập, đăng ký và điều hướng theo vai trò."""

    def __init__(
        self,
        user_service: UserService,
        booking_view: BookingView,
        check_in_view: CheckInView,
        admin_view: AdminView,
    ) -> None:
        self._user_service = user_service
        self._booking_view = booking_view
        self._check_in_view = check_in_view
        self._admin_view = admin_view

    def show_welcome_menu(self) -> None:
        while True:
            print("\n===========================================")
            print("  HỆ THỐNG ĐẶT VÉ VÀ XEM PHIM TẠI RẠP")
            print("===========================================")
            print("1. Đăng nhập")
            print("2. Đăng ký tài khoản khách hàng")
            print("3. Tra cứu phim & lịch chiếu")
            print("4. Tìm kiếm phim")
            print("0. Thoát")
            choice = input("Chọn chức năng: ").strip()

            if choice == "1":
                self.show_login_form()
            elif choice == "2":
                self.show_register_form()
            elif choice == "3":
                self._booking_view.show_movie_list()
                self._booking_view.show_showtimes()
            elif choice == "4":
                self._booking_view.search_movies_prompt()
            elif choice == "0":
                print("Tạm biệt!")
                return
            else:
                print("Lựa chọn không hợp lệ.")

    def show_login_form(self) -> None:
        print("\n=== ĐĂNG NHẬP ===")
        key = input("Email hoặc số điện thoại: ").strip()
        password = input("Mật khẩu: ").strip()
        user = self._user_service.login(key, password)
        if user is None:
            print(f"[THẤT BẠI] {self._user_service.last_error}")
            return
        print(f"\nXin chào {user.ho_ten} (Vai trò: {user.get_vai_tro()})!")
        self.navigate_by_role(user)

    def show_register_form(self) -> None:
        print("\n=== ĐĂNG KÝ TÀI KHOẢN KHÁCH HÀNG ===")
        ho_ten = input("Họ tên: ").strip()
        so_dien_thoai = input("Số điện thoại: ").strip()
        email = input("Email: ").strip()
        mat_khau = input("Mật khẩu (tối thiểu 4 ký tự): ").strip()

        try:
            kh = KhachHang(
                ma_nd=self._user_service.generate_customer_id(),
                ho_ten=ho_ten,
                so_dien_thoai=so_dien_thoai,
                email=email,
                mat_khau=mat_khau,
                diem_tich_luy=0,
                hang_thanh_vien="Bac",
            )
        except ValueError as exc:
            print(f"[LỖI DỮ LIỆU] {exc}")
            return

        if self._user_service.register_customer(kh):
            print(f"[THÀNH CÔNG] Đăng ký hoàn tất! Mã tài khoản: {kh.ma_nd}")
        else:
            print(f"[THẤT BẠI] {self._user_service.last_error}")

    def navigate_by_role(self, user: NguoiDung) -> None:
        if self._user_service.check_permission(user, "KhachHang") and isinstance(user, KhachHang):
            self._show_customer_menu(user)
        elif self._user_service.check_permission(user, "QuanLy") and isinstance(user, NhanVien):
            self._show_admin_hub_menu(user)
        elif self._user_service.check_permission(user, "BanVe") and isinstance(user, NhanVien):
            self._show_ticket_staff_menu(user)
        elif self._user_service.check_permission(user, "SoatVe") and isinstance(user, NhanVien):
            self._show_checkin_staff_menu(user)
        else:
            print("Tài khoản không có quyền truy cập phù hợp.")

    def _show_customer_menu(self, kh: KhachHang) -> None:
        while True:
            print(
                f"\n=== MENU KHÁCH HÀNG ({kh.ho_ten} | Hạng {kh.hang_thanh_vien} | "
                f"{kh.diem_tich_luy} điểm) ==="
            )
            print("1. Tra cứu phim & lịch chiếu")
            print("2. Tìm kiếm phim")
            print("3. Đặt vé trực tuyến (UC02)")
            print("4. Xem vé của tôi")
            print("5. Hủy vé (UC04)")
            print("6. Đổi suất chiếu (UC04)")
            print("0. Đăng xuất")
            choice = input("Chọn chức năng: ").strip()

            if choice == "1":
                self._booking_view.show_movie_list()
                self._booking_view.show_showtimes()
            elif choice == "2":
                self._booking_view.search_movies_prompt()
            elif choice == "3":
                self._booking_view.input_booking_order(kh)
            elif choice == "4":
                self._booking_view.show_customer_tickets(kh)
            elif choice == "5":
                self._booking_view.input_cancel_ticket(kh=kh)
            elif choice == "6":
                self._booking_view.input_change_showtime(kh=kh)
            elif choice == "0":
                return
            else:
                print("Lựa chọn không hợp lệ.")

    def _show_ticket_staff_menu(self, nv: NhanVien) -> None:
        while True:
            print(f"\n=== MENU NHÂN VIÊN BÁN VÉ ({nv.ho_ten}) ===")
            print("1. Tra cứu phim & lịch chiếu")
            print("2. Bán vé trực tiếp tại quầy (UC03)")
            print("3. Hủy vé cho khách (UC04)")
            print("4. Đổi suất chiếu cho khách (UC04)")
            print("0. Đăng xuất")
            choice = input("Chọn chức năng: ").strip()

            if choice == "1":
                self._booking_view.show_movie_list()
                self._booking_view.show_showtimes()
            elif choice == "2":
                self._booking_view.input_counter_sale(nv)
            elif choice == "3":
                self._booking_view.input_cancel_ticket()
            elif choice == "4":
                self._booking_view.input_change_showtime(nv=nv)
            elif choice == "0":
                return
            else:
                print("Lựa chọn không hợp lệ.")

    def _show_checkin_staff_menu(self, nv: NhanVien) -> None:
        while True:
            print(f"\n=== MENU NHÂN VIÊN SOÁT VÉ ({nv.ho_ten}) ===")
            print("1. Tra cứu phim & lịch chiếu")
            print("2. Check-in / Soát vé vào rạp (UC05)")
            print("0. Đăng xuất")
            choice = input("Chọn chức năng: ").strip()

            if choice == "1":
                self._booking_view.show_movie_list()
                self._booking_view.show_showtimes()
            elif choice == "2":
                self._check_in_view.input_ticket_code()
            elif choice == "0":
                return
            else:
                print("Lựa chọn không hợp lệ.")

    def _show_admin_hub_menu(self, nv: NhanVien) -> None:
        while True:
            print(f"\n=== MENU QUẢN LÝ RẠP ({nv.ho_ten}) ===")
            print("1. Quản lý phim, phòng, suất chiếu & doanh thu (UC06)")
            print("2. Bán vé trực tiếp tại quầy (UC03)")
            print("3. Check-in / Soát vé vào rạp (UC05)")
            print("4. Hủy / Đổi vé (UC04)")
            print("0. Đăng xuất")
            choice = input("Chọn chức năng: ").strip()

            if choice == "1":
                self._admin_view.show_admin_menu()
            elif choice == "2":
                self._booking_view.input_counter_sale(nv)
            elif choice == "3":
                self._check_in_view.input_ticket_code()
            elif choice == "4":
                sub = input("Chọn: (1) Hủy vé | (2) Đổi suất chiếu: ").strip()
                if sub == "1":
                    self._booking_view.input_cancel_ticket()
                elif sub == "2":
                    self._booking_view.input_change_showtime(nv=nv)
            elif choice == "0":
                return
            else:
                print("Lựa chọn không hợp lệ.")
