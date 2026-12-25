from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from app.model.suat_chieu import SuatChieu
from app.model.ve import Ve
from app.repository.i_repository import IRepository, ITicketRepository


class TicketRepository(ITicketRepository):
    """Đọc/ghi danh sách Ve từ file JSON và hỗ trợ tìm theo mã QR."""

    def __init__(
        self,
        file_path: str | Path,
        showtime_repo: IRepository[SuatChieu],
    ) -> None:
        self._file_path = Path(file_path)
        self._showtime_repo = showtime_repo
        self._tickets: list[Ve] = []
        self._load()

    def _load(self) -> None:
        if not self._file_path.exists():
            self._tickets = []
            return
        try:
            with self._file_path.open("r", encoding="utf-8") as file:
                raw_data = json.load(file)
            if not isinstance(raw_data, list):
                raise ValueError(f"Dữ liệu {self._file_path} phải là danh sách JSON.")

            loaded: list[Ve] = []
            for item in raw_data:
                ma_suat = str(item["maSuat"])
                ma_ghe = str(item["maGhe"])
                suat = self._showtime_repo.find_by_id(ma_suat)
                if suat is None:
                    raise ValueError(
                        f"Vé {item.get('maVe')} tham chiếu suất chiếu '{ma_suat}' không tồn tại."
                    )
                ghe = suat.phong_chieu.tim_ghe(ma_ghe)
                if ghe is None:
                    raise ValueError(
                        f"Vé {item.get('maVe')} tham chiếu ghế '{ma_ghe}' không tồn tại."
                    )
                raw_checkin = item.get("thoiGianCheckIn")
                checkin_dt = datetime.fromisoformat(str(raw_checkin)) if raw_checkin else None
                loaded.append(
                    Ve(
                        ma_ve=str(item["maVe"]),
                        ma_qr=str(item["maQR"]),
                        suat_chieu=suat,
                        ghe=ghe,
                        gia_ve_thuc_te=float(item["giaVeThucTe"]),
                        trang_thai=str(item.get("trangThai", "DaDat")),
                        thoi_gian_check_in=checkin_dt,
                    )
                )
            self._tickets = loaded
        except (OSError, json.JSONDecodeError, KeyError, ValueError) as exc:
            raise RuntimeError(f"Không thể đọc file vé '{self._file_path}': {exc}") from exc

    def _persist(self) -> None:
        try:
            self._file_path.parent.mkdir(parents=True, exist_ok=True)
            with self._file_path.open("w", encoding="utf-8") as file:
                json.dump(
                    [ticket.to_dict() for ticket in self._tickets],
                    file,
                    ensure_ascii=False,
                    indent=2,
                )
        except OSError as exc:
            raise RuntimeError(f"Không thể ghi file vé '{self._file_path}': {exc}") from exc

    def find_all(self) -> list[Ve]:
        return list(self._tickets)

    def find_by_id(self, item_id: str) -> Ve | None:
        target = item_id.strip().upper()
        for ticket in self._tickets:
            if ticket.ma_ve.upper() == target:
                return ticket
        return None

    def find_by_qr_code(self, ma_qr: str) -> Ve | None:
        target = ma_qr.strip().upper()
        for ticket in self._tickets:
            if ticket.ma_qr.upper() == target:
                return ticket
        return None

    def save(self, item: Ve) -> None:
        for idx, existing in enumerate(self._tickets):
            if existing.ma_ve.upper() == item.ma_ve.upper():
                self._tickets[idx] = item
                self._persist()
                return
        self._tickets.append(item)
        self._persist()

    def delete(self, item_id: str) -> bool:
        target = item_id.strip().upper()
        for idx, ticket in enumerate(self._tickets):
            if ticket.ma_ve.upper() == target:
                del self._tickets[idx]
                self._persist()
                return True
        return False
