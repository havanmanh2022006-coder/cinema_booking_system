from __future__ import annotations

import json
from pathlib import Path

from app.model.phong_chieu import PhongChieu
from app.repository.i_repository import IRepository


class RoomRepository(IRepository[PhongChieu]):
    """Đọc/ghi danh sách PhongChieu kèm danhSachGhe từ file JSON."""

    def __init__(self, file_path: str | Path) -> None:
        self._file_path = Path(file_path)
        self._rooms: list[PhongChieu] = []
        self._load()

    def _load(self) -> None:
        if not self._file_path.exists():
            self._rooms = []
            return
        try:
            with self._file_path.open("r", encoding="utf-8") as file:
                raw_data = json.load(file)
            if not isinstance(raw_data, list):
                raise ValueError(f"Dữ liệu {self._file_path} phải là danh sách JSON.")
            self._rooms = [PhongChieu.from_dict(item) for item in raw_data]
        except (OSError, json.JSONDecodeError, KeyError, ValueError) as exc:
            raise RuntimeError(f"Không thể đọc file phòng '{self._file_path}': {exc}") from exc

    def _persist(self) -> None:
        try:
            self._file_path.parent.mkdir(parents=True, exist_ok=True)
            with self._file_path.open("w", encoding="utf-8") as file:
                json.dump(
                    [room.to_dict() for room in self._rooms],
                    file,
                    ensure_ascii=False,
                    indent=2,
                )
        except OSError as exc:
            raise RuntimeError(f"Không thể ghi file phòng '{self._file_path}': {exc}") from exc

    def find_all(self) -> list[PhongChieu]:
        return list(self._rooms)

    def find_by_id(self, item_id: str) -> PhongChieu | None:
        target = item_id.strip().upper()
        for room in self._rooms:
            if room.ma_phong.upper() == target:
                return room
        return None

    def save(self, item: PhongChieu) -> None:
        for idx, existing in enumerate(self._rooms):
            if existing.ma_phong.upper() == item.ma_phong.upper():
                self._rooms[idx] = item
                self._persist()
                return
        self._rooms.append(item)
        self._persist()

    def delete(self, item_id: str) -> bool:
        target = item_id.strip().upper()
        for idx, room in enumerate(self._rooms):
            if room.ma_phong.upper() == target:
                del self._rooms[idx]
                self._persist()
                return True
        return False
