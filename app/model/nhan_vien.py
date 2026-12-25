from __future__ import annotations

from app.model.nguoi_dung import NguoiDung

CHUC_VU_HOP_LE = ("BanVe", "SoatVe", "QuanLy")


class NhanVien(NguoiDung):
    """Thực thể nhân viên rạp (Bán vé / Soát vé / Quản lý), kế thừa từ NguoiDung."""

    def __init__(
        self,
        ma_nd: str,
        ho_ten: str,
        so_dien_thoai: str,
        email: str,
        mat_khau: str,
        chuc_vu: str,
        ca_lam_viec: str,
    ) -> None:
        super().__init__(ma_nd, ho_ten, so_dien_thoai, email, mat_khau)
        self.chuc_vu = chuc_vu
        self.ca_lam_viec = ca_lam_viec

    @property
    def chuc_vu(self) -> str:
        return self._chuc_vu

    @chuc_vu.setter
    def chuc_vu(self, value: str) -> None:
        if value not in CHUC_VU_HOP_LE:
            raise ValueError(f"Chức vụ không hợp lệ: {value}. Cho phép: {CHUC_VU_HOP_LE}")
        self._chuc_vu = value

    @property
    def ca_lam_viec(self) -> str:
        return self._ca_lam_viec

    @ca_lam_viec.setter
    def ca_lam_viec(self, value: str) -> None:
        if not value or not value.strip():
            raise ValueError("Ca làm việc không được để trống.")
        self._ca_lam_viec = value.strip()

    def get_vai_tro(self) -> str:
        return self._chuc_vu

    def to_dict(self) -> dict[str, object]:
        return {
            "loaiNguoiDung": "NhanVien",
            "maND": self._ma_nd,
            "hoTen": self._ho_ten,
            "soDienThoai": self._so_dien_thoai,
            "email": self._email,
            "matKhau": self._mat_khau,
            "chucVu": self._chuc_vu,
            "caLamViec": self._ca_lam_viec,
        }

    @classmethod
    def from_dict(cls, data: dict[str, object]) -> NhanVien:
        return cls(
            ma_nd=str(data["maND"]),
            ho_ten=str(data["hoTen"]),
            so_dien_thoai=str(data["soDienThoai"]),
            email=str(data["email"]),
            mat_khau=str(data["matKhau"]),
            chuc_vu=str(data["chucVu"]),
            ca_lam_viec=str(data["caLamViec"]),
        )
