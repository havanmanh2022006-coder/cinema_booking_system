from __future__ import annotations

import json
from pathlib import Path

from app.model.phim import Phim
from app.repository.i_repository import IRepository


class MovieRepository(IRepository[Phim]):
    """Đọc/ghi danh sách Phim từ file JSON."""

    def __init__(self, file_path: str | Path) -> None:
        self._file_path = Path(file_path)
        self._movies: list[Phim] = []
        self._load()

    def _load(self) -> None:
        if not self._file_path.exists():
            self._movies = []
            return
        try:
            with self._file_path.open("r", encoding="utf-8") as file:
                raw_data = json.load(file)
            if not isinstance(raw_data, list):
                raise ValueError(f"Dữ liệu {self._file_path} phải là danh sách JSON.")
            self._movies = [Phim.from_dict(item) for item in raw_data]
        except (OSError, json.JSONDecodeError, KeyError, ValueError) as exc:
            raise RuntimeError(f"Không thể đọc file phim '{self._file_path}': {exc}") from exc

    def _persist(self) -> None:
        try:
            self._file_path.parent.mkdir(parents=True, exist_ok=True)
            with self._file_path.open("w", encoding="utf-8") as file:
                json.dump(
                    [movie.to_dict() for movie in self._movies],
                    file,
                    ensure_ascii=False,
                    indent=2,
                )
        except OSError as exc:
            raise RuntimeError(f"Không thể ghi file phim '{self._file_path}': {exc}") from exc

    def find_all(self) -> list[Phim]:
        return list(self._movies)

    def find_by_id(self, item_id: str) -> Phim | None:
        target = item_id.strip().upper()
        for movie in self._movies:
            if movie.ma_phim.upper() == target:
                return movie
        return None

    def save(self, item: Phim) -> None:
        for idx, existing in enumerate(self._movies):
            if existing.ma_phim.upper() == item.ma_phim.upper():
                self._movies[idx] = item
                self._persist()
                return
        self._movies.append(item)
        self._persist()

    def delete(self, item_id: str) -> bool:
        target = item_id.strip().upper()
        for idx, movie in enumerate(self._movies):
            if movie.ma_phim.upper() == target:
                del self._movies[idx]
                self._persist()
                return True
        return False
