from __future__ import annotations

from abc import ABC, abstractmethod

from app.model.ghe import Ghe
from app.model.khach_hang import KhachHang
from app.model.suat_chieu import SuatChieu

DEFAULT_SEAT_SURCHARGES: dict[str, float] = {
    "Thuong": 0.0,
    "VIP": 20000.0,
    "Couple": 50000.0,
}
DEFAULT_ROOM_SURCHARGES: dict[str, float] = {
    "2D": 0.0,
    "3D": 30000.0,
    "IMAX": 30000.0,
}
DEFAULT_MEMBER_DISCOUNTS: dict[str, float] = {
    "Bac": 0.05,
    "Vang": 0.10,
    "KimCuong": 0.15,
}


class IPricingStrategy(ABC):
    """Giao diện chiến lược tính giá vé theo quy tắc nghiệp vụ BR3."""

    @abstractmethod
    def calculate_price(
        self,
        suat: SuatChieu,
        ghe: Ghe,
        kh: KhachHang | None = None,
    ) -> float:
        """Tính giá vé thực tế cho một ghế trong suất chiếu."""


class StandardPricingStrategy(IPricingStrategy):
    """Chiến lược tính giá chuẩn (bảo toàn 100% công thức BR3 và ca kiểm thử TC04)."""

    def __init__(
        self,
        seat_surcharges: dict[str, float] | None = None,
        room_surcharges: dict[str, float] | None = None,
        member_discounts: dict[str, float] | None = None,
    ) -> None:
        raw_seat = seat_surcharges if seat_surcharges is not None else DEFAULT_SEAT_SURCHARGES
        raw_room = room_surcharges if room_surcharges is not None else DEFAULT_ROOM_SURCHARGES
        raw_discount = (
            member_discounts if member_discounts is not None else DEFAULT_MEMBER_DISCOUNTS
        )
        self._seat_surcharges: dict[str, float] = {k: float(v) for k, v in raw_seat.items()}
        self._room_surcharges: dict[str, float] = {k: float(v) for k, v in raw_room.items()}
        self._member_discounts: dict[str, float] = {k: float(v) for k, v in raw_discount.items()}

    def calculate_price(
        self,
        suat: SuatChieu,
        ghe: Ghe,
        kh: KhachHang | None = None,
    ) -> float:
        """BR3: Giá vé = (cơ bản + phụ thu ghế + phụ thu phòng) * (1 - giảm giá)."""
        phu_thu_ghe = self._seat_surcharges.get(ghe.loai_ghe, 0.0)
        phu_thu_phong = self._room_surcharges.get(suat.phong_chieu.loai_phong, 0.0)
        base_total = suat.gia_ve_co_ban + phu_thu_ghe + phu_thu_phong
        discount_rate = 0.0
        if kh is not None:
            discount_rate = self._member_discounts.get(kh.hang_thanh_vien, 0.0)
        return float(round(base_total * (1.0 - discount_rate)))


class HolidayPricingStrategy(IPricingStrategy):
    """Chiến lược giá dịp lễ/cuối tuần (minh họa đa hình và mở rộng OCP cho BR3)."""

    def __init__(
        self,
        base_strategy: IPricingStrategy,
        holiday_surcharge: float = 20000.0,
    ) -> None:
        if holiday_surcharge < 0:
            raise ValueError("Phụ thu dịp lễ không được âm.")
        self._base_strategy = base_strategy
        self._holiday_surcharge = float(holiday_surcharge)

    def calculate_price(
        self,
        suat: SuatChieu,
        ghe: Ghe,
        kh: KhachHang | None = None,
    ) -> float:
        """Cộng thêm phụ thu dịp lễ lên trên kết quả của chiến lược nền."""
        base_price = self._base_strategy.calculate_price(suat, ghe, kh)
        return float(round(base_price + self._holiday_surcharge))