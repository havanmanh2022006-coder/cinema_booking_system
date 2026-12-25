from __future__ import annotations

from abc import ABC, abstractmethod


class NguoiDung(ABC):
    """Lớp cha trừu tượng cho các tác nhân người dùng (KhachHang, NhanVien)."""

    def __init__(
        self,
        ma_nd: str,
        ho_ten: str,
        so_dien_thoai: str,
        email: str,
        mat_khau: str,
    ) -> None:
        self.ma_nd = ma_nd
        self.ho_ten = ho_ten
        self.so_dien_thoai = so_dien_thoai
        self.email = email
        self.mat_khau = mat_khau

    @property
    def ma_nd(self) -> str:
        return self._ma_nd

    @ma_nd.setter
    def ma_nd(self, value: str) -> None:
        if not value or not value.strip():
            raise ValueError("Mã người dùng không được để trống.")
        self._ma_nd = value.strip()

    @property
    def ho_ten(self) -> str:
        return self._ho_ten

    @ho_ten.setter
    def ho_ten(self, value: str) -> None:
        if not value or not value.strip():
            raise ValueError("Họ tên không được để trống.")
        self._ho_ten = value.strip()

    @property
    def so_dien_thoai(self) -> str:
        return self._so_dien_thoai

    @so_dien_thoai.setter
    def so_dien_thoai(self, value: str) -> None:
        cleaned = value.strip()
        if not cleaned or not cleaned.isdigit() or len(cleaned) < 9:
            raise ValueError("Số điện thoại không hợp lệ (chỉ gồm chữ số, tối thiểu 9 số).")
        self._so_dien_thoai = cleaned

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, value: str) -> None:
        cleaned = value.strip()
        if not cleaned or "@" not in cleaned or "." not in cleaned.split("@")[-1]:
            raise ValueError("Email không hợp lệ.")
        self._email = cleaned

    @property
    def mat_khau(self) -> str:
        return self._mat_khau

    @mat_khau.setter
    def mat_khau(self, value: str) -> None:
        if not value or len(value) < 4:
            raise ValueError("Mật khẩu phải có tối thiểu 4 ký tự.")
        self._mat_khau = value

    def kiem_tra_mat_khau(self, mat_khau: str) -> bool:
        return self._mat_khau == mat_khau

    @abstractmethod
    def get_vai_tro(self) -> str:
        """Trả về vai trò của người dùng phục vụ phân quyền (đa hình)."""

    @abstractmethod
    def to_dict(self) -> dict[str, object]:
        """Chuyển đổi thực thể sang dictionary để lưu trữ JSON."""

    def __str__(self) -> str:
        return f"[{self._ma_nd}] {self._ho_ten} ({self.get_vai_tro()})"
