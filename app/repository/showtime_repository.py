from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from app.model.ghe_suat_chieu import GheSuatChieu
from app.model.phim import Phim
from app.model.phong_chieu import PhongChieu
from app.model.suat_chieu import SuatChieu
from app.repository.i_repository import IRepository


class ShowtimeRepository(IRepository[SuatChieu]):
    """Đọc/ghi danh sách SuatChieu kèm trạng thái GheSuatChieu từ file JSON."""

    def __init__(
        self,
        file_path: str | Path,
        movie_repo: IRepository[Phim],
        room_repo: IRepository[PhongChieu],
    ) -> None:
        self._file_path = Path(file_path)
        self._movie_repo = movie_repo
        self._room_repo = room_repo
        self._showtimes: list[SuatChieu] = []
        self._load()

    def _load(self) -> None:
        if not self._file_path.exists():
            self._showtimes = []
            return
        try:
            with self._file_path.open("r", encoding="utf-8") as file:
                raw_data = json.load(file)
            if not isinstance(raw_data, list):
                raise ValueError(f"Dữ liệu {self._file_path} phải là danh sách JSON.")

            loaded: list[SuatChieu] = []
            for item in raw_data:
                ma_phim = str(item["maPhim"])
                ma_phong = str(item["maPhong"])
                phim = self._movie_repo.find_by_id(ma_phim)
                phong = self._room_repo.find_by_id(ma_phong)
                if phim is None or phong is None:
                    raise ValueError(
                        f"Suất chiếu {item.get('maSuat')} tham chiếu phim '{ma_phim}' "
                        f"hoặc phòng '{ma_phong}' không tồn tại."
                    )

                raw_seats = item.get("danhSachGheSuatChieu", [])
                gsc_list: list[GheSuatChieu] = []
                for seat_item in raw_seats:
                    ma_ghe = str(seat_item["maGhe"])
                    ghe = phong.tim_ghe(ma_ghe)
                    if ghe is None:
                        raise ValueError(
                            f"Ghế '{ma_ghe}' không tồn tại trong phòng '{ma_phong}'."
                        )
                    gsc_list.append(
                        GheSuatChieu(None, ghe, str(seat_item.get("trangThai", "Trong")))
                    )

                suat = SuatChieu(
                    ma_suat=str(item["maSuat"]),
                    phim=phim,
                    phong_chieu=phong,
                    thoi_gian_bat_dau=datetime.fromisoformat(str(item["thoiGianBatDau"])),
                    thoi_gian_ket_thuc=datetime.fromisoformat(str(item["thoiGianKetThuc"])),
                    gia_ve_co_ban=float(item["giaVeCoBan"]),
                    danh_sach_ghe_suat_chieu=gsc_list if gsc_list else None,
                )
                loaded.append(suat)
            self._showtimes = loaded
        except (OSError, json.JSONDecodeError, KeyError, ValueError) as exc:
            raise RuntimeError(
                f"Không thể đọc file suất chiếu '{self._file_path}': {exc}"
            ) from exc

    def _persist(self) -> None:
        try:
            self._file_path.parent.mkdir(parents=True, exist_ok=True)
            with self._file_path.open("w", encoding="utf-8") as file:
                json.dump(
                    [showtime.to_dict() for showtime in self._showtimes],
                    file,
                    ensure_ascii=False,
                    indent=2,
                )
        except OSError as exc:
            raise RuntimeError(
                f"Không thể ghi file suất chiếu '{self._file_path}': {exc}"
            ) from exc

    def find_all(self) -> list[SuatChieu]:
        return list(self._showtimes)

    def find_by_id(self, item_id: str) -> SuatChieu | None:
        target = item_id.strip().upper()
        for showtime in self._showtimes:
            if showtime.ma_suat.upper() == target:
                return showtime
        return None

    def save(self, item: SuatChieu) -> None:
        for idx, existing in enumerate(self._showtimes):
            if existing.ma_suat.upper() == item.ma_suat.upper():
                self._showtimes[idx] = item
                self._persist()
                return
        self._showtimes.append(item)
        self._persist()

    def delete(self, item_id: str) -> bool:
        target = item_id.strip().upper()
        for idx, showtime in enumerate(self._showtimes):
            if showtime.ma_suat.upper() == target:
                del self._showtimes[idx]
                self._persist()
                return True
        return False
