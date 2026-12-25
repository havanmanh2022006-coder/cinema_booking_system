from __future__ import annotations

from datetime import datetime

from app.model.khach_hang import KhachHang
from app.model.nhan_vien import NhanVien
from app.model.ve import Ve

KENH_BAN_HOP_LE = ("Online", "Offline")
TRANG_THAI_THANH_TOAN_HOP_LE = ("DaThanhToan", "DaHoanTien")


class HoaDon:
    """Thực thể hóa đơn gom nhóm một hoặc nhiều Ve (quan hệ kết tập)."""

    def __init__(
        self,
        ma_hoa_don: str,
        khach_hang: KhachHang | None,
        nhan_vien: NhanVien | None,
        danh_sach_ve: list[Ve],
        ngay_tao: datetime,
        tong_tien: float,
        kenh_ban: str,
        trang_thai_thanh_toan: str = "DaThanhToan",
    ) -> None:
        self.ma_hoa_don = ma_hoa_don
        self._khach_hang = khach_hang
        self._nhan_vien = nhan_vien
        self._danh_sach_ve: list[Ve] = list(danh_sach_ve)
        self._ngay_tao = ngay_tao
        self.tong_tien = tong_tien
        self.kenh_ban = kenh_ban
        self.trang_thai_thanh_toan = trang_thai_thanh_toan

    @property
    def ma_hoa_don(self) -> str:
        return self._ma_hoa_don

    @ma_hoa_don.setter
    def ma_hoa_don(self, value: str) -> None:
        if not value or not value.strip():
            raise ValueError("Mã hóa đơn không được để trống.")
        self._ma_hoa_don = value.strip()

    @property
    def khach_hang(self) -> KhachHang | None:
        return self._khach_hang

    @property
    def nhan_vien(self) -> NhanVien | None:
        return self._nhan_vien

    @property
    def danh_sach_ve(self) -> list[Ve]:
        return list(self._danh_sach_ve)

    def them_ve(self, ve: Ve) -> None:
        self._danh_sach_ve.append(ve)

    @property
    def ngay_tao(self) -> datetime:
        return self._ngay_tao

    @property
    def tong_tien(self) -> float:
        return self._tong_tien

    @tong_tien.setter
    def tong_tien(self, value: float) -> None:
        if float(value) < 0:
            raise ValueError("Tổng tiền hóa đơn không được âm.")
        self._tong_tien = float(value)

    @property
    def kenh_ban(self) -> str:
        return self._kenh_ban

    @kenh_ban.setter
    def kenh_ban(self, value: str) -> None:
        if value not in KENH_BAN_HOP_LE:
            raise ValueError(f"Kênh bán không hợp lệ: {value}. Cho phép: {KENH_BAN_HOP_LE}")
        self._kenh_ban = value

    @property
    def trang_thai_thanh_toan(self) -> str:
        return self._trang_thai_thanh_toan

    @trang_thai_thanh_toan.setter
    def trang_thai_thanh_toan(self, value: str) -> None:
        if value not in TRANG_THAI_THANH_TOAN_HOP_LE:
            raise ValueError(
                f"Trạng thái thanh toán không hợp lệ: {value}. "
                f"Cho phép: {TRANG_THAI_THANH_TOAN_HOP_LE}"
            )
        self._trang_thai_thanh_toan = value

    def to_dict(self) -> dict[str, object]:
        return {
            "maHoaDon": self._ma_hoa_don,
            "maKhachHang": self._khach_hang.ma_nd if self._khach_hang else None,
            "maNhanVien": self._nhan_vien.ma_nd if self._nhan_vien else None,
            "danhSachMaVe": [v.ma_ve for v in self._danh_sach_ve],
            "ngayTao": self._ngay_tao.isoformat(timespec="seconds"),
            "tongTien": int(self._tong_tien) if self._tong_tien.is_integer() else self._tong_tien,
            "kenhBan": self._kenh_ban,
            "trangThaiThanhToan": self._trang_thai_thanh_toan,
        }

    def __str__(self) -> str:
        kh_label = self._khach_hang.ho_ten if self._khach_hang else "Khách vãng lai"
        nv_label = self._nhan_vien.ho_ten if self._nhan_vien else "Tự đặt Online"
        return (
            f"[{self._ma_hoa_don}] {self._kenh_ban} | KH: {kh_label} | NV: {nv_label} | "
            f"{len(self._danh_sach_ve)} vé | Tổng: {int(self._tong_tien):,}đ | "
            f"{self._trang_thai_thanh_toan}"
        )
