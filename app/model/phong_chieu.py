from __future__ import annotations

from app.model.ghe import Ghe

LOAI_PHONG_HOP_LE = ("2D", "3D", "IMAX")


class PhongChieu:
    """Thực thể phòng chiếu vật lý (quan hệ hợp thành với danh sách Ghe)."""

    def __init__(
        self,
        ma_phong: str,
        ten_phong: str,
        loai_phong: str,
        suc_chua: int,
        danh_sach_ghe: list[Ghe] | None = None,
    ) -> None:
        self.ma_phong = ma_phong
        self.ten_phong = ten_phong
        self.loai_phong = loai_phong
        self.suc_chua = suc_chua
        self._danh_sach_ghe: list[Ghe] = list(danh_sach_ghe) if danh_sach_ghe else []

    @property
    def ma_phong(self) -> str:
        return self._ma_phong

    @ma_phong.setter
    def ma_phong(self, value: str) -> None:
        if not value or not value.strip():
            raise ValueError("Mã phòng không được để trống.")
        self._ma_phong = value.strip()

    @property
    def ten_phong(self) -> str:
        return self._ten_phong

    @ten_phong.setter
    def ten_phong(self, value: str) -> None:
        if not value or not value.strip():
            raise ValueError("Tên phòng không được để trống.")
        self._ten_phong = value.strip()

    @property
    def loai_phong(self) -> str:
        return self._loai_phong

    @loai_phong.setter
    def loai_phong(self, value: str) -> None:
        if value not in LOAI_PHONG_HOP_LE:
            raise ValueError(f"Loại phòng không hợp lệ: {value}. Cho phép: {LOAI_PHONG_HOP_LE}")
        self._loai_phong = value

    @property
    def suc_chua(self) -> int:
        return self._suc_chua

    @suc_chua.setter
    def suc_chua(self, value: int) -> None:
        if int(value) <= 0:
            raise ValueError("Sức chứa phòng phải lớn hơn 0.")
        self._suc_chua = int(value)

    @property
    def danh_sach_ghe(self) -> list[Ghe]:
        return list(self._danh_sach_ghe)

    def them_ghe(self, ghe: Ghe) -> None:
        if self.tim_ghe(ghe.ma_ghe) is not None:
            raise ValueError(f"Mã ghế {ghe.ma_ghe} đã tồn tại trong phòng {self._ma_phong}.")
        self._danh_sach_ghe.append(ghe)

    def tim_ghe(self, ma_ghe: str) -> Ghe | None:
        target = ma_ghe.strip().upper()
        for ghe in self._danh_sach_ghe:
            if ghe.ma_ghe.upper() == target:
                return ghe
        return None

    def to_dict(self) -> dict[str, object]:
        return {
            "maPhong": self._ma_phong,
            "tenPhong": self._ten_phong,
            "loaiPhong": self._loai_phong,
            "sucChua": self._suc_chua,
            "danhSachGhe": [g.to_dict() for g in self._danh_sach_ghe],
        }

    @classmethod
    def from_dict(cls, data: dict[str, object]) -> PhongChieu:
        raw_seats = data.get("danhSachGhe", [])
        seats = [Ghe.from_dict(s) for s in raw_seats] if isinstance(raw_seats, list) else []
        return cls(
            ma_phong=str(data["maPhong"]),
            ten_phong=str(data["tenPhong"]),
            loai_phong=str(data["loaiPhong"]),
            suc_chua=int(data["sucChua"]),
            danh_sach_ghe=seats,
        )

    def __str__(self) -> str:
        return (
            f"[{self._ma_phong}] {self._ten_phong} ({self._loai_phong}) "
            f"- Sức chứa: {self._suc_chua} ghế"
        )
