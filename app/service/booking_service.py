from __future__ import annotations

from datetime import datetime, timedelta

from app.model.ghe import Ghe
from app.model.hoa_don import HoaDon
from app.model.khach_hang import KhachHang
from app.model.nhan_vien import NhanVien
from app.model.suat_chieu import SuatChieu
from app.model.ve import Ve
from app.repository.i_repository import IRepository
from app.service.movie_schedule_service import MovieScheduleService
from app.service.user_service import UserService
from app.strategy.pricing_strategy import IPricingStrategy, StandardPricingStrategy

DEFAULT_AGE_RESTRICTED = ("T13", "T16", "T18")


class BookingService:
    """Xử lý đặt vé online/offline, tính giá, hủy/đổi vé và thống kê doanh thu (BR1, BR3–BR5, BR7)."""

    def __init__(
        self,
        ticket_repo: IRepository[Ve],
        invoice_repo: IRepository[HoaDon],
        schedule_service: MovieScheduleService,
        user_service: UserService | None = None,
        config: dict[str, object] | None = None,
        pricing_strategy: IPricingStrategy | None = None,
    ) -> None:
        self._ticket_repo = ticket_repo
        self._invoice_repo = invoice_repo
        self._schedule_service = schedule_service
        self._user_service = user_service

        cfg = config or {}
        self._max_seats_per_order = int(cfg.get("max_seats_per_order", 8))
        self._cancel_before_minutes = int(cfg.get("cancel_before_minutes", 60))
        # Nếu không tiêm chiến lược (vd test cũ), tự tạo StandardPricingStrategy từ config
        if pricing_strategy is not None:
            self._pricing_strategy: IPricingStrategy = pricing_strategy
        else:
            self._pricing_strategy = StandardPricingStrategy(
                seat_surcharges=cfg.get("seat_surcharges") or None,  # type: ignore[arg-type]
                room_surcharges=cfg.get("room_surcharges") or None,  # type: ignore[arg-type]
                member_discounts=cfg.get("member_discounts") or None,  # type: ignore[arg-type]
            )

        self._points_per_1000_vnd = int(cfg.get("points_per_1000_vnd", 1))
        raw_labels = cfg.get("age_restricted_labels") or DEFAULT_AGE_RESTRICTED
        self._age_restricted_labels = tuple(str(x) for x in raw_labels)  # type: ignore[union-attr]
        self.last_error: str = ""

    @property
    def max_seats_per_order(self) -> int:
        return self._max_seats_per_order

    @property
    def cancel_before_minutes(self) -> int:
        return self._cancel_before_minutes

    @property
    def pricing_strategy(self) -> IPricingStrategy:
        return self._pricing_strategy

    def set_pricing_strategy(self, strategy: IPricingStrategy) -> None:
        """Thay đổi chiến lược tính giá vé ngay lúc chạy (Strategy Pattern)."""
        self._pricing_strategy = strategy

    def requires_age_warning(self, ma_suat: str) -> tuple[bool, str]:
        """BR7: Kiểm tra suất chiếu có thuộc phim giới hạn độ tuổi (T13/T16/T18)."""
        suat = self._schedule_service.get_showtime_by_id(ma_suat)
        if suat is None:
            return False, ""
        label = suat.phim.do_tuoi_gioi_han
        return label in self._age_restricted_labels, label

    def calculate_ticket_price(
        self,
        suat: SuatChieu,
        ghe: Ghe,
        kh: KhachHang | None = None,
    ) -> float:
        """BR3: Ủy quyền tính giá vé cho đối tượng IPricingStrategy hiện tại."""
        return self._pricing_strategy.calculate_price(suat, ghe, kh)

    def preview_order_price(
        self,
        ma_suat: str,
        ds_ghe: list[Ghe],
        kh: KhachHang | None = None,
    ) -> tuple[list[tuple[Ghe, float]], float]:
        suat = self._schedule_service.get_showtime_by_id(ma_suat)
        if suat is None:
            return [], 0.0
        details = [(ghe, self.calculate_ticket_price(suat, ghe, kh)) for ghe in ds_ghe]
        total = float(sum(price for _, price in details))
        return details, total

    def validate_seat_selection(
        self,
        ma_suat: str,
        ds_ghe: list[Ghe],
        kenh_ban: str = "Online",
        allow_held: bool = False,
    ) -> tuple[bool, str]:
        """Kiểm tra BR1 (ghế trống) và BR4 (tối đa 8 ghế/đơn online)."""
        suat = self._schedule_service.get_showtime_by_id(ma_suat)
        if suat is None:
            return False, f"Không tìm thấy suất chiếu '{ma_suat}'."
        if not ds_ghe:
            return False, "Danh sách ghế chọn không được để trống."

        seen_ids: set[str] = set()
        for ghe in ds_ghe:
            seat_key = ghe.ma_ghe.upper()
            if seat_key in seen_ids:
                return False, f"Ghế '{ghe.ma_ghe}' bị chọn lặp lại."
            seen_ids.add(seat_key)

        if kenh_ban == "Online" and len(ds_ghe) > self._max_seats_per_order:
            return (
                False,
                f"Mỗi hóa đơn Online chỉ được chọn tối đa {self._max_seats_per_order} ghế (BR4).",
            )

        allowed_states = ("Trong", "GiuCho") if allow_held else ("Trong",)
        for ghe in ds_ghe:
            gsc = suat.tim_ghe_suat_chieu(ghe.ma_ghe)
            if gsc is None:
                return False, f"Ghế '{ghe.ma_ghe}' không thuộc suất chiếu '{ma_suat}'."
            if gsc.trang_thai not in allowed_states:
                return (
                    False,
                    f"Ghế '{ghe.ma_ghe}' hiện ở trạng thái '{gsc.trang_thai}', không thể đặt (BR1).",
                )
        return True, ""

    def reserve_seats(
        self,
        ma_suat: str,
        ds_ghe: list[Ghe],
        kenh_ban: str = "Online",
    ) -> bool:
        """Tạm giữ chỗ (Trong -> GiuCho) trước bước thanh toán."""
        self.last_error = ""
        ok, err = self.validate_seat_selection(ma_suat, ds_ghe, kenh_ban=kenh_ban)
        if not ok:
            self.last_error = err
            return False
        suat = self._schedule_service.get_showtime_by_id(ma_suat)
        if suat is None:
            self.last_error = f"Không tìm thấy suất chiếu '{ma_suat}'."
            return False
        for ghe in ds_ghe:
            gsc = suat.tim_ghe_suat_chieu(ghe.ma_ghe)
            if gsc is not None:
                gsc.trang_thai = "GiuCho"
        self._schedule_service.save_showtime(suat)
        return True

    def release_seats(self, ma_suat: str, ds_ghe: list[Ghe]) -> None:
        """Giải phóng các ghế đang giữ chỗ (GiuCho -> Trong) khi thanh toán thất bại/hủy."""
        suat = self._schedule_service.get_showtime_by_id(ma_suat)
        if suat is None:
            return
        changed = False
        for ghe in ds_ghe:
            gsc = suat.tim_ghe_suat_chieu(ghe.ma_ghe)
            if gsc is not None and gsc.trang_thai == "GiuCho":
                gsc.trang_thai = "Trong"
                changed = True
        if changed:
            self._schedule_service.save_showtime(suat)

    def create_order(
        self,
        kh: KhachHang | None,
        nv: NhanVien | None,
        ma_suat: str,
        ds_ghe: list[Ghe],
        kenh_ban: str = "Online",
        payment_confirmed: bool = True,
        age_confirmed: bool = True,
        seats_already_held: bool = False,
        now: datetime | None = None,
    ) -> HoaDon | None:
        """Tạo HoaDon và sinh danh sách Ve kèm mã QR (UC02, UC03)."""
        self.last_error = ""
        current_time = now or datetime.now()

        if kenh_ban not in ("Online", "Offline"):
            self.last_error = f"Kênh bán không hợp lệ: '{kenh_ban}'."
            return None
        if kenh_ban == "Online" and kh is None:
            self.last_error = "Đặt vé Online yêu cầu đăng nhập tài khoản khách hàng."
            return None
        if kenh_ban == "Offline" and nv is None:
            self.last_error = "Bán vé tại quầy yêu cầu tài khoản nhân viên."
            return None

        suat = self._schedule_service.get_showtime_by_id(ma_suat)
        if suat is None:
            self.last_error = f"Không tìm thấy suất chiếu '{ma_suat}'."
            return None
        if now is not None and suat.thoi_gian_bat_dau <= current_time:
            if seats_already_held:
                self.release_seats(ma_suat, ds_ghe)
            self.last_error = "Suất chiếu đã bắt đầu hoặc đã kết thúc, không thể đặt vé."
            return None

        ok, err = self.validate_seat_selection(
            ma_suat,
            ds_ghe,
            kenh_ban=kenh_ban,
            allow_held=seats_already_held,
        )
        if not ok:
            self.last_error = err
            return None

        if kenh_ban == "Offline":
            needs_warn, label = self.requires_age_warning(ma_suat)
            if needs_warn and not age_confirmed:
                if seats_already_held:
                    self.release_seats(ma_suat, ds_ghe)
                self.last_error = f"Khách hàng không đạt yêu cầu độ tuổi {label} (BR7)."
                return None

        if not payment_confirmed:
            if seats_already_held:
                self.release_seats(ma_suat, ds_ghe)
            self.last_error = "Thanh toán không thành công hoặc đã bị hủy. Ghế đã được giải phóng."
            return None

        # Sinh vé & cập nhật trạng thái ghế sang DaBan
        existing_qrs = {t.ma_qr.upper() for t in self._ticket_repo.find_all()}
        created_tickets: list[Ve] = []
        total_amount = 0.0
        for ghe in ds_ghe:
            price = self.calculate_ticket_price(suat, ghe, kh)
            ma_ve = self._generate_ticket_id()
            base_qr = f"QR-{suat.ma_suat}-{ghe.ma_ghe.replace('-', '')}"
            ma_qr = base_qr if base_qr.upper() not in existing_qrs else f"{base_qr}-{ma_ve}"
            existing_qrs.add(ma_qr.upper())

            ve = Ve(
                ma_ve=ma_ve,
                ma_qr=ma_qr,
                suat_chieu=suat,
                ghe=ghe,
                gia_ve_thuc_te=price,
                trang_thai="DaDat",
                thoi_gian_check_in=None,
            )
            self._ticket_repo.save(ve)
            created_tickets.append(ve)
            total_amount += price

            gsc = suat.tim_ghe_suat_chieu(ghe.ma_ghe)
            if gsc is not None:
                gsc.trang_thai = "DaBan"

        self._schedule_service.save_showtime(suat)

        hoa_don = HoaDon(
            ma_hoa_don=self._generate_invoice_id(),
            khach_hang=kh,
            nhan_vien=nv if kenh_ban == "Offline" else None,
            danh_sach_ve=created_tickets,
            ngay_tao=current_time,
            tong_tien=total_amount,
            kenh_ban=kenh_ban,
            trang_thai_thanh_toan="DaThanhToan",
        )
        self._invoice_repo.save(hoa_don)

        if kh is not None and self._user_service is not None:
            diem_cong = int(total_amount // 1000) * self._points_per_1000_vnd
            if diem_cong > 0:
                self._user_service.update_points(kh.ma_nd, diem_cong)

        return hoa_don

    def cancel_ticket(self, ma_ve: str, now: datetime | None = None) -> bool:
        """BR5: Hủy vé trước giờ chiếu tối thiểu 60 phút, chưa check-in, giải phóng ghế."""
        self.last_error = ""
        current_time = now or datetime.now()
        ve = self._ticket_repo.find_by_id(ma_ve)
        if ve is None:
            self.last_error = f"Không tìm thấy vé '{ma_ve}'."
            return False
        if ve.trang_thai != "DaDat":
            self.last_error = (
                f"Vé '{ve.ma_ve}' hiện ở trạng thái '{ve.trang_thai}', không thể hủy (BR5)."
            )
            return False

        time_remaining = ve.suat_chieu.thoi_gian_bat_dau - current_time
        if time_remaining < timedelta(minutes=self._cancel_before_minutes):
            self.last_error = (
                f"Chỉ được hủy vé trước giờ chiếu tối thiểu {self._cancel_before_minutes} phút (BR5)."
            )
            return False

        ve.trang_thai = "DaHuy"
        self._ticket_repo.save(ve)

        gsc = ve.suat_chieu.tim_ghe_suat_chieu(ve.ghe.ma_ghe)
        if gsc is not None:
            gsc.trang_thai = "Trong"
            self._schedule_service.save_showtime(ve.suat_chieu)

        # Nếu toàn bộ vé trong hóa đơn đều đã hủy -> chuyển hóa đơn sang DaHoanTien
        for invoice in self._invoice_repo.find_all():
            if any(t.ma_ve.upper() == ve.ma_ve.upper() for t in invoice.danh_sach_ve):
                if all(t.trang_thai == "DaHuy" for t in invoice.danh_sach_ve):
                    invoice.trang_thai_thanh_toan = "DaHoanTien"
                    self._invoice_repo.save(invoice)
                break
        return True

    def change_showtime(
        self,
        ma_ve: str,
        new_ma_suat: str,
        new_ma_ghe: str,
        nv: NhanVien | None = None,
        now: datetime | None = None,
    ) -> HoaDon | None:
        """UC04: Đổi suất chiếu (hủy vé cũ theo BR5 và xuất vé mới theo BR1, BR3)."""
        self.last_error = ""
        current_time = now or datetime.now()
        old_ve = self._ticket_repo.find_by_id(ma_ve)
        if old_ve is None:
            self.last_error = f"Không tìm thấy vé '{ma_ve}'."
            return None
        if old_ve.trang_thai != "DaDat":
            self.last_error = f"Vé '{old_ve.ma_ve}' ở trạng thái '{old_ve.trang_thai}', không thể đổi."
            return None
        if old_ve.suat_chieu.thoi_gian_bat_dau - current_time < timedelta(
            minutes=self._cancel_before_minutes
        ):
            self.last_error = (
                f"Chỉ được đổi vé trước giờ chiếu tối thiểu {self._cancel_before_minutes} phút (BR5)."
            )
            return None

        new_suat = self._schedule_service.get_showtime_by_id(new_ma_suat)
        if new_suat is None:
            self.last_error = f"Không tìm thấy suất chiếu mới '{new_ma_suat}'."
            return None
        new_ghe = new_suat.phong_chieu.tim_ghe(new_ma_ghe)
        if new_ghe is None:
            self.last_error = f"Ghế '{new_ma_ghe}' không tồn tại trong suất '{new_ma_suat}'."
            return None

        ok, err = self.validate_seat_selection(new_ma_suat, [new_ghe], kenh_ban="Offline")
        if not ok:
            self.last_error = err
            return None

        # Xác định khách hàng & kênh bán từ hóa đơn cũ
        old_invoice = self._find_invoice_by_ticket(old_ve.ma_ve)
        kh = old_invoice.khach_hang if old_invoice else None
        kenh = old_invoice.kenh_ban if old_invoice else "Offline"
        staff = nv if kenh == "Offline" else None
        if kenh == "Online" and kh is None:
            kenh = "Offline"
            staff = nv

        if not self.cancel_ticket(old_ve.ma_ve, now=current_time):
            return None

        return self.create_order(
            kh=kh,
            nv=staff,
            ma_suat=new_ma_suat,
            ds_ghe=[new_ghe],
            kenh_ban=kenh,
            payment_confirmed=True,
            age_confirmed=True,
            now=current_time,
        )

    def get_tickets_by_customer(self, ma_kh: str) -> list[Ve]:
        target = ma_kh.strip().upper()
        result: list[Ve] = []
        for invoice in self._invoice_repo.find_all():
            if invoice.khach_hang and invoice.khach_hang.ma_nd.upper() == target:
                result.extend(invoice.danh_sach_ve)
        return result

    def get_all_tickets(self) -> list[Ve]:
        return self._ticket_repo.find_all()

    def get_all_invoices(self) -> list[HoaDon]:
        return self._invoice_repo.find_all()

    def get_total_revenue(self) -> float:
        """Tổng hợp doanh thu từ các hóa đơn đã thanh toán (loại trừ DaHoanTien)."""
        return float(
            sum(
                inv.tong_tien
                for inv in self._invoice_repo.find_all()
                if inv.trang_thai_thanh_toan == "DaThanhToan"
            )
        )

    def get_revenue_summary(self) -> dict[str, object]:
        paid = [
            inv
            for inv in self._invoice_repo.find_all()
            if inv.trang_thai_thanh_toan == "DaThanhToan"
        ]
        refunded = [
            inv
            for inv in self._invoice_repo.find_all()
            if inv.trang_thai_thanh_toan == "DaHoanTien"
        ]
        by_channel: dict[str, float] = {"Online": 0.0, "Offline": 0.0}
        by_movie: dict[str, float] = {}
        for inv in paid:
            by_channel[inv.kenh_ban] = by_channel.get(inv.kenh_ban, 0.0) + inv.tong_tien
            for ve in inv.danh_sach_ve:
                if ve.trang_thai != "DaHuy":
                    title = ve.suat_chieu.phim.ten_phim
                    by_movie[title] = by_movie.get(title, 0.0) + ve.gia_ve_thuc_te

        return {
            "total_revenue": float(sum(inv.tong_tien for inv in paid)),
            "paid_invoice_count": len(paid),
            "refunded_invoice_count": len(refunded),
            "by_channel": by_channel,
            "by_movie": by_movie,
        }

    def _find_invoice_by_ticket(self, ma_ve: str) -> HoaDon | None:
        target = ma_ve.strip().upper()
        for inv in self._invoice_repo.find_all():
            if any(t.ma_ve.upper() == target for t in inv.danh_sach_ve):
                return inv
        return None

    def _generate_ticket_id(self) -> str:
        max_num = 0
        for ticket in self._ticket_repo.find_all():
            if ticket.ma_ve.upper().startswith("V"):
                suffix = ticket.ma_ve[1:]
                if suffix.isdigit():
                    max_num = max(max_num, int(suffix))
        return f"V{max_num + 1:02d}"

    def _generate_invoice_id(self) -> str:
        max_num = 0
        for inv in self._invoice_repo.find_all():
            if inv.ma_hoa_don.upper().startswith("HD"):
                suffix = inv.ma_hoa_don[2:]
                if suffix.isdigit():
                    max_num = max(max_num, int(suffix))
        return f"HD{max_num + 1:02d}"
