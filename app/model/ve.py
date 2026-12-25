from __future__ import annotations

from datetime import datetime

from app.model.ghe import Ghe
from app.model.suat_chieu import SuatChieu

TRANG_THAI_VE_HOP_LE = ("DaDat", "DaCheckIn", "DaHuy")


class Ve:
    """Thực thể chứng từ xác nhận quyền xem phim cho 1 ghế trong 1 suất chiếu."""

    def __init__(
        self,
        ma_ve: str,
        ma_qr: str,
        suat_chieu: SuatChieu,
        ghe: Ghe,
        gia_ve_thuc_te: float,
        trang_thai: str = "DaDat",
        thoi_gian_check_in: datetime | None = None,
    ) -> None:
        self.ma_ve = ma_ve
        self.ma_qr = ma_qr
        self._suat_chieu = suat_chieu
        self._ghe = ghe
        self.gia_ve_thuc_te = gia_ve_thuc_te
        self.trang_thai = trang_thai
        self._thoi_gian_check_in = thoi_gian_check_in

    @property
    def ma_ve(self) -> str:
        return self._ma_ve

    @ma_ve.setter
    def ma_ve(self, value: str) -> None:
        if not value or not value.strip():
            raise ValueError("Mã vé không được để trống.")
        self._ma_ve = value.strip()

    @property
    def ma_qr(self) -> str:
        return self._ma_qr

    @ma_qr.setter
    def ma_qr(self, value: str) -> None:
        if not value or not value.strip():
            raise ValueError("Mã QR không được để trống.")
        self._ma_qr = value.strip()

    @property
    def suat_chieu(self) -> SuatChieu:
        return self._suat_chieu

    @property
    def ghe(self) -> Ghe:
        return self._ghe

    @property
    def gia_ve_thuc_te(self) -> float:
        return self._gia_ve_thuc_te

    @gia_ve_thuc_te.setter
    def gia_ve_thuc_te(self, value: float) -> None:
        if float(value) < 0:
            raise ValueError("Giá vé thực tế không được âm.")
        self._gia_ve_thuc_te = float(value)

    @property
    def trang_thai(self) -> str:
        return self._trang_thai

    @trang_thai.setter
    def trang_thai(self, value: str) -> None:
        if value not in TRANG_THAI_VE_HOP_LE:
            raise ValueError(
                f"Trạng thái vé không hợp lệ: {value}. Cho phép: {TRANG_THAI_VE_HOP_LE}"
            )
        self._trang_thai = value

    @property
    def thoi_gian_check_in(self) -> datetime | None:
        return self._thoi_gian_check_in

    @thoi_gian_check_in.setter
    def thoi_gian_check_in(self, value: datetime | None) -> None:
        self._thoi_gian_check_in = value

    def to_dict(self) -> dict[str, object]:
        return {
            "maVe": self._ma_ve,
            "maQR": self._ma_qr,
            "maSuat": self._suat_chieu.ma_suat,
            "maGhe": self._ghe.ma_ghe,
            "giaVeThucTe": int(self._gia_ve_thuc_te)
            if self._gia_ve_thuc_te.is_integer()
            else self._gia_ve_thuc_te,
            "trangThai": self._trang_thai,
            "thoiGianCheckIn": (
                self._thoi_gian_check_in.isoformat(timespec="seconds")
                if self._thoi_gian_check_in
                else None
            ),
        }

    def __str__(self) -> str:
        start = self._suat_chieu.thoi_gian_bat_dau.strftime("%d/%m/%Y %H:%M")
        return (
            f"[{self._ma_ve}] QR: {self._ma_qr} | {self._suat_chieu.phim.ten_phim} | "
            f"{self._suat_chieu.phong_chieu.ten_phong} - Ghế {self._ghe.ma_ghe} ({self._ghe.loai_ghe}) | "
            f"{start} | {int(self._gia_ve_thuc_te):,}đ | {self._trang_thai}"
        )
