from __future__ import annotations

from typing import TYPE_CHECKING

from app.model.ghe import Ghe

if TYPE_CHECKING:
    from app.model.suat_chieu import SuatChieu

TRANG_THAI_GHE_HOP_LE = ("Trong", "GiuCho", "DaBan")


class GheSuatChieu:
    """Lớp trung gian quản lý trạng thái ghế theo từng suất chiếu cụ thể."""

    def __init__(
        self,
        suat_chieu: SuatChieu | None,
        ghe: Ghe,
        trang_thai: str = "Trong",
    ) -> None:
        self._suat_chieu = suat_chieu
        self._ghe = ghe
        self.trang_thai = trang_thai

    @property
    def suat_chieu(self) -> SuatChieu | None:
        return self._suat_chieu

    @suat_chieu.setter
    def suat_chieu(self, value: SuatChieu | None) -> None:
        self._suat_chieu = value

    @property
    def ghe(self) -> Ghe:
        return self._ghe

    @property
    def trang_thai(self) -> str:
        return self._trang_thai

    @trang_thai.setter
    def trang_thai(self, value: str) -> None:
        if value not in TRANG_THAI_GHE_HOP_LE:
            raise ValueError(
                f"Trạng thái ghế không hợp lệ: {value}. Cho phép: {TRANG_THAI_GHE_HOP_LE}"
            )
        self._trang_thai = value

    def to_dict(self) -> dict[str, object]:
        return {
            "maGhe": self._ghe.ma_ghe,
            "trangThai": self._trang_thai,
        }

    def __str__(self) -> str:
        return f"{self._ghe.ma_ghe} ({self._ghe.loai_ghe}): {self._trang_thai}"
