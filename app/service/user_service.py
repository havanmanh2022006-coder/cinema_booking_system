from __future__ import annotations

from app.model.khach_hang import KhachHang
from app.model.nguoi_dung import NguoiDung
from app.repository.i_repository import IUserRepository


class UserService:
    """Quản lý đăng nhập, đăng ký, cộng điểm tích lũy và phân quyền."""

    def __init__(
        self,
        user_repo: IUserRepository,
        membership_thresholds: dict[str, int] | None = None,
    ) -> None:
        self._user_repo = user_repo
        thresholds = membership_thresholds or {"Vang": 300, "KimCuong": 1000}
        self._nguong_vang = int(thresholds.get("Vang", 300))
        self._nguong_kim_cuong = int(thresholds.get("KimCuong", 1000))
        self.last_error: str = ""

    def login(self, email_or_phone: str, password: str) -> NguoiDung | None:
        self.last_error = ""
        key = email_or_phone.strip()
        if not key or not password:
            self.last_error = "Vui lòng nhập đầy đủ email/SĐT và mật khẩu."
            return None
        user = self._user_repo.find_by_email_or_phone(key)
        if user is None or not user.kiem_tra_mat_khau(password):
            self.last_error = "Sai thông tin đăng nhập hoặc mật khẩu."
            return None
        return user

    def register_customer(self, kh: KhachHang) -> bool:
        self.last_error = ""
        if self._user_repo.find_by_id(kh.ma_nd) is not None:
            self.last_error = f"Mã người dùng '{kh.ma_nd}' đã tồn tại."
            return False
        if self._user_repo.find_by_email_or_phone(kh.email) is not None:
            self.last_error = f"Email '{kh.email}' đã được đăng ký."
            return False
        if self._user_repo.find_by_email_or_phone(kh.so_dien_thoai) is not None:
            self.last_error = f"Số điện thoại '{kh.so_dien_thoai}' đã được đăng ký."
            return False
        self._user_repo.save(kh)
        return True

    def update_points(self, ma_kh: str, diem_cong: int) -> bool:
        self.last_error = ""
        user = self._user_repo.find_by_id(ma_kh)
        if not isinstance(user, KhachHang):
            self.last_error = f"Không tìm thấy khách hàng '{ma_kh}'."
            return False
        if diem_cong < 0:
            self.last_error = "Điểm cộng không được âm."
            return False
        user.cong_diem(
            diem_cong,
            nguong_vang=self._nguong_vang,
            nguong_kim_cuong=self._nguong_kim_cuong,
        )
        self._user_repo.save(user)
        return True

    def check_permission(self, user: NguoiDung | None, role: str) -> bool:
        if user is None:
            return False
        actual = user.get_vai_tro()
        if role in ("Admin", "QuanLy"):
            return actual == "QuanLy"
        if role == "Staff":
            return actual in ("BanVe", "SoatVe", "QuanLy")
        if role == "BanVe":
            return actual in ("BanVe", "QuanLy")
        if role == "SoatVe":
            return actual in ("SoatVe", "QuanLy")
        if role in ("Customer", "KhachHang"):
            return actual == "KhachHang"
        return actual == role

    def find_customer_by_phone(self, phone: str) -> KhachHang | None:
        user = self._user_repo.find_by_email_or_phone(phone.strip())
        if isinstance(user, KhachHang):
            return user
        return None

    def generate_customer_id(self) -> str:
        max_num = 0
        for user in self._user_repo.find_all():
            if user.ma_nd.upper().startswith("KH"):
                suffix = user.ma_nd[2:]
                if suffix.isdigit():
                    max_num = max(max_num, int(suffix))
        return f"KH{max_num + 1:02d}"
