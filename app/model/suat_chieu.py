from __future__ import annotations

from datetime import datetime

from app.model.ghe_suat_chieu import GheSuatChieu
from app.model.phim import Phim
from app.model.phong_chieu import PhongChieu


class SuatChieu:
    """Thực thể kết nối một Phim với một PhongChieu trong một khung giờ."""

    def __init__(
        self,
        ma_suat: str,
        phim: Phim,
        phong_chieu: PhongChieu,
        thoi_gian_bat_dau: datetime,
        thoi_gian_ket_thuc: datetime,
        gia_ve_co_ban: float,
        danh_sach_ghe_suat_chieu: list[GheSuatChieu] | None = None,
    ) -> None:
        self.ma_suat = ma_suat
        self._phim = phim
        self._phong_chieu = phong_chieu
        if thoi_gian_ket_thuc <= thoi_gian_bat_dau:
            raise ValueError("Thời gian kết thúc phải sau thời gian bắt đầu.")
        self._thoi_gian_bat_dau = thoi_gian_bat_dau
        self._thoi_gian_ket_thuc = thoi_gian_ket_thuc
        self.gia_ve_co_ban = gia_ve_co_ban

        if danh_sach_ghe_suat_chieu is not None:
            self._danh_sach_ghe_suat_chieu: list[GheSuatChieu] = []
            for gsc in danh_sach_ghe_suat_chieu:
                gsc.suat_chieu = self
                self._danh_sach_ghe_suat_chieu.append(gsc)
        else:
            self._danh_sach_ghe_suat_chieu = [
                GheSuatChieu(self, ghe, "Trong")
                for ghe in phong_chieu.danh_sach_ghe
            ]

    @property
    def ma_suat(self) -> str:
        return self._ma_suat

    @ma_suat.setter
    def ma_suat(self, value: str) -> None:
        if not value or not value.strip():
            raise ValueError("Mã suất chiếu không được để trống.")
        self._ma_suat = value.strip()

    @property
    def phim(self) -> Phim:
        return self._phim

    @property
    def phong_chieu(self) -> PhongChieu:
        return self._phong_chieu

    @property
    def thoi_gian_bat_dau(self) -> datetime:
        return self._thoi_gian_bat_dau

    @property
    def thoi_gian_ket_thuc(self) -> datetime:
        return self._thoi_gian_ket_thuc

    @property
    def gia_ve_co_ban(self) -> float:
        return self._gia_ve_co_ban

    @gia_ve_co_ban.setter
    def gia_ve_co_ban(self, value: float) -> None:
        if float(value) < 0:
            raise ValueError("Giá vé cơ bản không được âm.")
        self._gia_ve_co_ban = float(value)

    @property
    def danh_sach_ghe_suat_chieu(self) -> list[GheSuatChieu]:
        return list(self._danh_sach_ghe_suat_chieu)

    def tim_ghe_suat_chieu(self, ma_ghe: str) -> GheSuatChieu | None:
        target = ma_ghe.strip().upper()
        for gsc in self._danh_sach_ghe_suat_chieu:
            if gsc.ghe.ma_ghe.upper() == target:
                return gsc
        return None

    def so_ghe_trong(self) -> int:
        return sum(1 for gsc in self._danh_sach_ghe_suat_chieu if gsc.trang_thai == "Trong")

    def to_dict(self) -> dict[str, object]:
        return {
            "maSuat": self._ma_suat,
            "maPhim": self._phim.ma_phim,
            "maPhong": self._phong_chieu.ma_phong,
            "thoiGianBatDau": self._thoi_gian_bat_dau.isoformat(timespec="seconds"),
            "thoiGianKetThuc": self._thoi_gian_ket_thuc.isoformat(timespec="seconds"),
            "giaVeCoBan": int(self._gia_ve_co_ban)
            if self._gia_ve_co_ban.is_integer()
            else self._gia_ve_co_ban,
            "danhSachGheSuatChieu": [g.to_dict() for g in self._danh_sach_ghe_suat_chieu],
        }

    def __str__(self) -> str:
        start = self._thoi_gian_bat_dau.strftime("%d/%m/%Y %H:%M")
        end = self._thoi_gian_ket_thuc.strftime("%H:%M")
        return (
            f"[{self._ma_suat}] {self._phim.ten_phim} | "
            f"{self._phong_chieu.ten_phong} ({self._phong_chieu.loai_phong}) | "
            f"{start}-{end} | Cơ bản: {int(self._gia_ve_co_ban):,}đ | "
            f"Trống: {self.so_ghe_trong()}/{len(self._danh_sach_ghe_suat_chieu)}"
        )
