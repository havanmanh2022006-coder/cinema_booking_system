from __future__ import annotations

from abc import ABC, abstractmethod

from app.model.khach_hang import KhachHang
from app.model.nguoi_dung import NguoiDung
from app.model.nhan_vien import NhanVien


class UserCreator(ABC):
    """Lớp Creator trừu tượng: định nghĩa khuôn mẫu tạo đối tượng NguoiDung."""

    def build_user(self, data: dict[str, object]) -> NguoiDung:
        """Kiểm tra khóa bắt buộc chung trước khi ủy quyền khởi tạo cho lớp con."""
        if "maND" not in data or "email" not in data:
            raise ValueError("Dữ liệu người dùng thiếu trường bắt buộc (maND/email).")
        return self.create_user(data)

    @abstractmethod
    def create_user(self, data: dict[str, object]) -> NguoiDung:
        """Factory Method: lớp con ghi đè để trả về đúng đối tượng Product."""


class CustomerCreator(UserCreator):
    """ConcreteCreator tạo đối tượng KhachHang từ dict JSON."""

    def create_user(self, data: dict[str, object]) -> KhachHang:
        return KhachHang.from_dict(data)


class StaffCreator(UserCreator):
    """ConcreteCreator tạo đối tượng NhanVien từ dict JSON."""

    def create_user(self, data: dict[str, object]) -> NhanVien:
        return NhanVien.from_dict(data)