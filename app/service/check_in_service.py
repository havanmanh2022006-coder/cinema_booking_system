from __future__ import annotations

from datetime import datetime, timedelta

from app.model.ve import Ve
from app.repository.i_repository import ITicketRepository


class CheckInService:
    """Soát vé / check-in tại rạp theo BR6 (±30p, 1 lần) và BR7 (độ tuổi)."""

    def __init__(
        self,
        ticket_repo: ITicketRepository,
        checkin_before_minutes: int = 30,
        checkin_after_minutes: int = 30,
        age_restricted_labels: tuple[str, ...] = ("T13", "T16", "T18"),
    ) -> None:
        self._ticket_repo = ticket_repo
        self._before_delta = timedelta(minutes=int(checkin_before_minutes))
        self._after_delta = timedelta(minutes=int(checkin_after_minutes))
        self._age_restricted_labels = tuple(age_restricted_labels)
        self.last_error: str = ""

    def find_ticket_by_code(self, ma_ve_or_qr: str) -> Ve | None:
        code = ma_ve_or_qr.strip()
        if not code:
            return None
        ve = self._ticket_repo.find_by_id(code)
        if ve is not None:
            return ve
        return self._ticket_repo.find_by_qr_code(code)

    def requires_age_warning(self, ve: Ve) -> bool:
        """BR7: Cảnh báo độ tuổi với phim T13, T16, T18."""
        return ve.suat_chieu.phim.do_tuoi_gioi_han in self._age_restricted_labels

    def validate_ticket_for_checkin(
        self,
        ma_ve_or_qr: str,
        now: datetime | None = None,
    ) -> tuple[bool, str, Ve | None]:
        """Kiểm tra toàn bộ điều kiện BR6 trước khi xác nhận độ tuổi & đổi trạng thái."""
        ve = self.find_ticket_by_code(ma_ve_or_qr)
        if ve is None:
            return False, f"Không tìm thấy mã vé hoặc mã QR: '{ma_ve_or_qr}'.", None

        if ve.trang_thai == "DaCheckIn":
            checked_at = (
                ve.thoi_gian_check_in.strftime("%d/%m/%Y %H:%M")
                if ve.thoi_gian_check_in
                else "trước đó"
            )
            return False, f"Vé '{ve.ma_ve}' đã được check-in lúc {checked_at} (BR6).", ve

        if ve.trang_thai == "DaHuy":
            return False, f"Vé '{ve.ma_ve}' đã bị hủy, không hợp lệ để vào rạp (BR6).", ve

        current_time = now or datetime.now()
        start = ve.suat_chieu.thoi_gian_bat_dau
        earliest = start - self._before_delta
        latest = start + self._after_delta

        if current_time < earliest:
            return (
                False,
                (
                    f"Chưa đến giờ check-in cho vé '{ve.ma_ve}'. "
                    f"Khung giờ hợp lệ: {earliest.strftime('%d/%m/%Y %H:%M')} "
                    f"- {latest.strftime('%H:%M')} (BR6)."
                ),
                ve,
            )

        if current_time > latest:
            return (
                False,
                (
                    f"Đã quá thời gian check-in cho vé '{ve.ma_ve}' "
                    f"(chỉ cho phép đến {latest.strftime('%d/%m/%Y %H:%M')}) (BR6)."
                ),
                ve,
            )

        return True, "Vé hợp lệ.", ve

    def check_in_ticket(
        self,
        ma_ve_or_qr: str,
        now: datetime | None = None,
        age_confirmed: bool = True,
    ) -> bool:
        """UC05: Xác thực và chuyển trạng thái vé sang DaCheckIn."""
        self.last_error = ""
        current_time = now or datetime.now()
        valid, msg, ve = self.validate_ticket_for_checkin(ma_ve_or_qr, now=current_time)
        if not valid or ve is None:
            self.last_error = msg
            return False

        if self.requires_age_warning(ve) and not age_confirmed:
            label = ve.suat_chieu.phim.do_tuoi_gioi_han
            self.last_error = (
                f"Khách hàng không đạt độ tuổi yêu cầu ({label}), đã từ chối check-in (BR7)."
            )
            return False

        ve.trang_thai = "DaCheckIn"
        ve.thoi_gian_check_in = current_time
        self._ticket_repo.save(ve)
        return True
