from __future__ import annotations

import json
import sys
from pathlib import Path

from app.model.hoa_don import HoaDon
from app.model.phim import Phim
from app.model.phong_chieu import PhongChieu
from app.model.suat_chieu import SuatChieu
from app.repository.i_repository import IRepository, ITicketRepository, IUserRepository
from app.repository.invoice_repository import InvoiceRepository
from app.repository.movie_repository import MovieRepository
from app.repository.room_repository import RoomRepository
from app.repository.showtime_repository import ShowtimeRepository
from app.repository.ticket_repository import TicketRepository
from app.repository.user_repository import UserRepository
from app.service.booking_service import BookingService
from app.service.check_in_service import CheckInService
from app.service.movie_schedule_service import MovieScheduleService
from app.service.user_service import UserService
from app.view.admin_view import AdminView
from app.view.booking_view import BookingView
from app.view.check_in_view import CheckInView
from app.view.main_menu_view import MainMenuView
from app.factory.user_creator import CustomerCreator, StaffCreator, UserCreator
from app.strategy.pricing_strategy import StandardPricingStrategy


def load_config(config_path: Path) -> dict[str, object]:
    """Đọc file cấu hình config.json (đường dẫn dữ liệu & tham số nghiệp vụ)."""
    with config_path.open("r", encoding="utf-8") as file:
        data = json.load(file)
    if not isinstance(data, dict):
        raise ValueError("config.json phải là một đối tượng JSON.")
    return data


def build_app(base_dir: Path) -> MainMenuView:
    """Nơi duy nhất khởi tạo đối tượng thật và tiêm phụ thuộc (DI)."""
    config = load_config(base_dir / "config.json")
    data_paths = config.get("data_paths", {})
    rules = config.get("business_rules", {})
    if not isinstance(data_paths, dict) or not isinstance(rules, dict):
        raise ValueError("Cấu trúc data_paths hoặc business_rules trong config.json không hợp lệ.")

    # Tầng đáy (Repository): đọc/ghi JSON
    movie_repo: IRepository[Phim] = MovieRepository(base_dir / str(data_paths["movies"]))
    room_repo: IRepository[PhongChieu] = RoomRepository(base_dir / str(data_paths["rooms"]))
    user_creators: dict[str, UserCreator] = {
        "KhachHang": CustomerCreator(),
        "NhanVien": StaffCreator(),
    }
    user_repo: IUserRepository = UserRepository(
        base_dir / str(data_paths["users"]),
        creators=user_creators,
    )
    showtime_repo: IRepository[SuatChieu] = ShowtimeRepository(
        base_dir / str(data_paths["showtimes"]),
        movie_repo=movie_repo,
        room_repo=room_repo,
    )
    ticket_repo: ITicketRepository = TicketRepository(
        base_dir / str(data_paths["tickets"]),
        showtime_repo=showtime_repo,
    )
    invoice_repo: IRepository[HoaDon] = InvoiceRepository(
        base_dir / str(data_paths["invoices"]),
        ticket_repo=ticket_repo,
        user_repo=user_repo,
    )

    # Tầng giữa (Service): chỉ phụ thuộc interface IRepository*
    user_service = UserService(
        user_repo=user_repo,
        membership_thresholds=rules.get("membership_thresholds"),  # type: ignore[arg-type]
    )
    schedule_service = MovieScheduleService(
        movie_repo=movie_repo,
        room_repo=room_repo,
        showtime_repo=showtime_repo,
        cleaning_buffer_minutes=int(rules.get("cleaning_buffer_minutes", 15)),
    )
    pricing_strategy = StandardPricingStrategy(
        seat_surcharges=rules.get("seat_surcharges") or None,  # type: ignore[arg-type]
        room_surcharges=rules.get("room_surcharges") or None,  # type: ignore[arg-type]
        member_discounts=rules.get("member_discounts") or None,  # type: ignore[arg-type]
    )
    booking_service = BookingService(
        ticket_repo=ticket_repo,
        invoice_repo=invoice_repo,
        schedule_service=schedule_service,
        user_service=user_service,
        config=rules,
        pricing_strategy=pricing_strategy,
    )
    raw_labels = rules.get("age_restricted_labels", ["T13", "T16", "T18"])
    check_in_service = CheckInService(
        ticket_repo=ticket_repo,
        checkin_before_minutes=int(rules.get("checkin_before_minutes", 30)),
        checkin_after_minutes=int(rules.get("checkin_after_minutes", 30)),
        age_restricted_labels=tuple(str(x) for x in raw_labels),  # type: ignore[union-attr]
    )

    # Tầng trên (View): chỉ phụ thuộc Service
    booking_view = BookingView(schedule_service, booking_service, user_service)
    check_in_view = CheckInView(check_in_service)
    admin_view = AdminView(schedule_service, booking_service)
    return MainMenuView(user_service, booking_view, check_in_view, admin_view)


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass
    base_dir = Path(__file__).resolve().parent
    try:
        main_menu = build_app(base_dir)
        main_menu.show_welcome_menu()
    except (FileNotFoundError, json.JSONDecodeError, ValueError, RuntimeError) as exc:
        print(f"[LỖI KHỞI ĐỘNG] {exc}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nĐã dừng chương trình.")


if __name__ == "__main__":
    main()
