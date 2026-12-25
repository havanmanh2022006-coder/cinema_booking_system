from __future__ import annotations

from datetime import datetime

from app.service.check_in_service import CheckInService


class CheckInView:
    """Giao diện soát vé / check-in tại cửa phòng chiếu (UC05)."""

    def __init__(self, check_in_service: CheckInService) -> None:
        self._check_in_service = check_in_service

    def input_ticket_code(self) -> None:
        print("\n=== CHECK-IN / SOÁT VÉ VÀO RẠP ===")
        print("(Nhập '0' để quay lại)")
        while True:
            code = input("Nhập mã vé hoặc quét mã QR: ").strip()
            if code == "0":
                return

            now = datetime.now()
            valid, msg, ve = self._check_in_service.validate_ticket_for_checkin(code, now=now)
            if not valid or ve is None:
                self.show_check_in_result(f"[TỪ CHỐI] {msg}")
                if ve is None:
                    continue
                return

            age_confirmed = True
            if self._check_in_service.requires_age_warning(ve):
                age_confirmed = self.show_age_warning(ve.suat_chieu.phim.do_tuoi_gioi_han)

            success = self._check_in_service.check_in_ticket(
                code,
                now=now,
                age_confirmed=age_confirmed,
            )
            if success:
                self.show_check_in_result(
                    f"[THÀNH CÔNG] Vé {ve.ma_ve} đã check-in!\n"
                    f"  Phim : {ve.suat_chieu.phim.ten_phim}\n"
                    f"  Phòng: {ve.suat_chieu.phong_chieu.ten_phong} "
                    f"({ve.suat_chieu.phong_chieu.loai_phong})\n"
                    f"  Ghế  : {ve.ghe.ma_ghe} ({ve.ghe.loai_ghe})\n"
                    f"  Suất : {ve.suat_chieu.thoi_gian_bat_dau.strftime('%d/%m/%Y %H:%M')}"
                )
            else:
                self.show_check_in_result(f"[TỪ CHỐI] {self._check_in_service.last_error}")
            return

    def show_check_in_result(self, msg: str) -> None:
        print(f"\n{msg}")

    def show_age_warning(self, do_tuoi: str) -> bool:
        print(f"\n[CẢNH BÁO ĐỘ TUỔI] Phim gắn nhãn {do_tuoi}.")
        choice = input("Xác nhận khách hàng đủ độ tuổi xem phim? (y/n): ").strip().lower()
        return choice == "y"
