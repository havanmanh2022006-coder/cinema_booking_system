from __future__ import annotations

LOAI_GHE_HOP_LE = ("Thuong", "VIP", "Couple")


class Ghe:
    """Thực thể đại diện cho một vị trí ghế ngồi trong phòng chiếu."""

    def __init__(
        self,
        ma_ghe: str,
        hang_ghe: str,
        so_ghe: int,
        loai_ghe: str,
    ) -> None:
        self.ma_ghe = ma_ghe
        self.hang_ghe = hang_ghe
        self.so_ghe = so_ghe
        self.loai_ghe = loai_ghe

    @property
    def ma_ghe(self) -> str:
        return self._ma_ghe

    @ma_ghe.setter
    def ma_ghe(self, value: str) -> None:
        if not value or not value.strip():
            raise ValueError("Mã ghế không được để trống.")
        self._ma_ghe = value.strip()

    @property
    def hang_ghe(self) -> str:
        return self._hang_ghe

    @hang_ghe.setter
    def hang_ghe(self, value: str) -> None:
        if not value or not value.strip():
            raise ValueError("Hàng ghế không được để trống.")
        self._hang_ghe = value.strip().upper()

    @property
    def so_ghe(self) -> int:
        return self._so_ghe

    @so_ghe.setter
    def so_ghe(self, value: int) -> None:
        if int(value) <= 0:
            raise ValueError("Số ghế phải lớn hơn 0.")
        self._so_ghe = int(value)

    @property
    def loai_ghe(self) -> str:
        return self._loai_ghe

    @loai_ghe.setter
    def loai_ghe(self, value: str) -> None:
        if value not in LOAI_GHE_HOP_LE:
            raise ValueError(f"Loại ghế không hợp lệ: {value}. Cho phép: {LOAI_GHE_HOP_LE}")
        self._loai_ghe = value

    def to_dict(self) -> dict[str, object]:
        return {
            "maGhe": self._ma_ghe,
            "hangGhe": self._hang_ghe,
            "soGhe": self._so_ghe,
            "loaiGhe": self._loai_ghe,
        }

    @classmethod
    def from_dict(cls, data: dict[str, object]) -> Ghe:
        return cls(
            ma_ghe=str(data["maGhe"]),
            hang_ghe=str(data["hangGhe"]),
            so_ghe=int(data["soGhe"]),
            loai_ghe=str(data["loaiGhe"]),
        )

    def __str__(self) -> str:
        return f"{self._ma_ghe} ({self._loai_ghe})"
