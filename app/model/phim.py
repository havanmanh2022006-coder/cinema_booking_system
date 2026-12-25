from __future__ import annotations

DO_TUOI_HOP_LE = ("P", "T13", "T16", "T18")
TRANG_THAI_PHIM_HOP_LE = ("DangChieu", "SapChieu", "NgungChieu")


class Phim:
    """Thực thể lưu trữ thông tin bộ phim."""

    def __init__(
        self,
        ma_phim: str,
        ten_phim: str,
        the_loai: str,
        thoi_luong: int,
        dao_dien: str,
        do_tuoi_gioi_han: str,
        trang_thai: str = "DangChieu",
    ) -> None:
        self.ma_phim = ma_phim
        self.ten_phim = ten_phim
        self.the_loai = the_loai
        self.thoi_luong = thoi_luong
        self.dao_dien = dao_dien
        self.do_tuoi_gioi_han = do_tuoi_gioi_han
        self.trang_thai = trang_thai

    @property
    def ma_phim(self) -> str:
        return self._ma_phim

    @ma_phim.setter
    def ma_phim(self, value: str) -> None:
        if not value or not value.strip():
            raise ValueError("Mã phim không được để trống.")
        self._ma_phim = value.strip()

    @property
    def ten_phim(self) -> str:
        return self._ten_phim

    @ten_phim.setter
    def ten_phim(self, value: str) -> None:
        if not value or not value.strip():
            raise ValueError("Tên phim không được để trống.")
        self._ten_phim = value.strip()

    @property
    def the_loai(self) -> str:
        return self._the_loai

    @the_loai.setter
    def the_loai(self, value: str) -> None:
        if not value or not value.strip():
            raise ValueError("Thể loại phim không được để trống.")
        self._the_loai = value.strip()

    @property
    def thoi_luong(self) -> int:
        return self._thoi_luong

    @thoi_luong.setter
    def thoi_luong(self, value: int) -> None:
        if int(value) <= 0:
            raise ValueError("Thời lượng phim phải lớn hơn 0 phút.")
        self._thoi_luong = int(value)

    @property
    def dao_dien(self) -> str:
        return self._dao_dien

    @dao_dien.setter
    def dao_dien(self, value: str) -> None:
        if not value or not value.strip():
            raise ValueError("Tên đạo diễn không được để trống.")
        self._dao_dien = value.strip()

    @property
    def do_tuoi_gioi_han(self) -> str:
        return self._do_tuoi_gioi_han

    @do_tuoi_gioi_han.setter
    def do_tuoi_gioi_han(self, value: str) -> None:
        if value not in DO_TUOI_HOP_LE:
            raise ValueError(f"Nhãn độ tuổi không hợp lệ: {value}. Cho phép: {DO_TUOI_HOP_LE}")
        self._do_tuoi_gioi_han = value

    @property
    def trang_thai(self) -> str:
        return self._trang_thai

    @trang_thai.setter
    def trang_thai(self, value: str) -> None:
        if value not in TRANG_THAI_PHIM_HOP_LE:
            raise ValueError(
                f"Trạng thái phim không hợp lệ: {value}. Cho phép: {TRANG_THAI_PHIM_HOP_LE}"
            )
        self._trang_thai = value

    def to_dict(self) -> dict[str, object]:
        return {
            "maPhim": self._ma_phim,
            "tenPhim": self._ten_phim,
            "theLoai": self._the_loai,
            "thoiLuong": self._thoi_luong,
            "daoDien": self._dao_dien,
            "doTuoiGioiHan": self._do_tuoi_gioi_han,
            "trangThai": self._trang_thai,
        }

    @classmethod
    def from_dict(cls, data: dict[str, object]) -> Phim:
        return cls(
            ma_phim=str(data["maPhim"]),
            ten_phim=str(data["tenPhim"]),
            the_loai=str(data["theLoai"]),
            thoi_luong=int(data["thoiLuong"]),
            dao_dien=str(data["daoDien"]),
            do_tuoi_gioi_han=str(data["doTuoiGioiHan"]),
            trang_thai=str(data.get("trangThai", "DangChieu")),
        )

    def __str__(self) -> str:
        return (
            f"[{self._ma_phim}] {self._ten_phim} | {self._the_loai} | "
            f"{self._thoi_luong}p | Nhãn {self._do_tuoi_gioi_han} | {self._trang_thai}"
        )
