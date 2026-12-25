from __future__ import annotations

from app.model.nguoi_dung import NguoiDung

HANG_THANH_VIEN_HOP_LE = ("Bac", "Vang", "KimCuong")


class KhachHang(NguoiDung):
    """Thực thể khách hàng/hội viên, kế thừa từ NguoiDung."""

    def __init__(
        self,
        ma_nd: str,
        ho_ten: str,
        so_dien_thoai: str,
        email: str,
        mat_khau: str,
        diem_tich_luy: int = 0,
        hang_thanh_vien: str = "Bac",
    ) -> None:
        super().__init__(ma_nd, ho_ten, so_dien_thoai, email, mat_khau)
        self.diem_tich_luy = diem_tich_luy
        self.hang_thanh_vien = hang_thanh_vien

    @property
    def diem_tich_luy(self) -> int:
        return self._diem_tich_luy

    @diem_tich_luy.setter
    def diem_tich_luy(self, value: int) -> None:
        if value < 0:
            raise ValueError("Điểm tích lũy không được âm.")
        self._diem_tich_luy = int(value)

    @property
    def hang_thanh_vien(self) -> str:
        return self._hang_thanh_vien

    @hang_thanh_vien.setter
    def hang_thanh_vien(self, value: str) -> None:
        if value not in HANG_THANH_VIEN_HOP_LE:
            raise ValueError(
                f"Hạng thành viên không hợp lệ: {value}. Cho phép: {HANG_THANH_VIEN_HOP_LE}"
            )
        self._hang_thanh_vien = value

    def cong_diem(
        self,
        diem_cong: int,
        nguong_vang: int = 300,
        nguong_kim_cuong: int = 1000,
    ) -> None:
        if diem_cong < 0:
            raise ValueError("Số điểm cộng không được âm.")
        self._diem_tich_luy += int(diem_cong)
        if self._diem_tich_luy >= nguong_kim_cuong:
            self._hang_thanh_vien = "KimCuong"
        elif self._diem_tich_luy >= nguong_vang:
            self._hang_thanh_vien = "Vang"
        else:
            self._hang_thanh_vien = "Bac"

    def get_vai_tro(self) -> str:
        return "KhachHang"

    def to_dict(self) -> dict[str, object]:
        return {
            "loaiNguoiDung": "KhachHang",
            "maND": self._ma_nd,
            "hoTen": self._ho_ten,
            "soDienThoai": self._so_dien_thoai,
            "email": self._email,
            "matKhau": self._mat_khau,
            "diemTichLuy": self._diem_tich_luy,
            "hangThanhVien": self._hang_thanh_vien,
        }

    @classmethod
    def from_dict(cls, data: dict[str, object]) -> KhachHang:
        return cls(
            ma_nd=str(data["maND"]),
            ho_ten=str(data["hoTen"]),
            so_dien_thoai=str(data["soDienThoai"]),
            email=str(data["email"]),
            mat_khau=str(data["matKhau"]),
            diem_tich_luy=int(data.get("diemTichLuy", 0)),
            hang_thanh_vien=str(data.get("hangThanhVien", "Bac")),
        )
