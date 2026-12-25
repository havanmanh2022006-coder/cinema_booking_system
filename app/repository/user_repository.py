from __future__ import annotations

import json
from pathlib import Path

from app.factory.user_creator import CustomerCreator, StaffCreator, UserCreator
from app.model.nguoi_dung import NguoiDung
from app.repository.i_repository import IUserRepository


class UserRepository(IUserRepository):
    """Đọc/ghi chung KhachHang và NhanVien từ file JSON."""

    def __init__(
        self,
        file_path: str | Path,
        creators: dict[str, UserCreator] | None = None,
    ) -> None:
        self._file_path = Path(file_path)
        # Nếu không truyền creators (vd test cũ), mặc định nạp 2 Creator cơ bản
        self._creators: dict[str, UserCreator] = (
            dict(creators)
            if creators is not None
            else {
                "KhachHang": CustomerCreator(),
                "NhanVien": StaffCreator(),
            }
        )
        self._users: list[NguoiDung] = []
        self._load()

    def _load(self) -> None:
        if not self._file_path.exists():
            self._users = []
            return
        try:
            with self._file_path.open("r", encoding="utf-8") as file:
                raw_data = json.load(file)
            if not isinstance(raw_data, list):
                raise ValueError(f"Dữ liệu {self._file_path} phải là danh sách JSON.")

            loaded: list[NguoiDung] = []
            for item in raw_data:
                if not isinstance(item, dict):
                    raise ValueError("Mỗi bản ghi người dùng phải là đối tượng JSON.")
                loai = str(item.get("loaiNguoiDung", ""))
                creator = self._creators.get(loai)
                if creator is None:
                    raise ValueError(f"Loại người dùng không hợp lệ: '{loai}'.")
                loaded.append(creator.build_user(item))
            self._users = loaded
            
        except (OSError, json.JSONDecodeError, KeyError, ValueError) as exc:
            raise RuntimeError(
                f"Không thể đọc file người dùng '{self._file_path}': {exc}"
            ) from exc

    def _persist(self) -> None:
        try:
            self._file_path.parent.mkdir(parents=True, exist_ok=True)
            with self._file_path.open("w", encoding="utf-8") as file:
                json.dump(
                    [user.to_dict() for user in self._users],
                    file,
                    ensure_ascii=False,
                    indent=2,
                )
        except OSError as exc:
            raise RuntimeError(
                f"Không thể ghi file người dùng '{self._file_path}': {exc}"
            ) from exc

    def find_all(self) -> list[NguoiDung]:
        return list(self._users)

    def find_by_id(self, item_id: str) -> NguoiDung | None:
        target = item_id.strip().upper()
        for user in self._users:
            if user.ma_nd.upper() == target:
                return user
        return None

    def find_by_email_or_phone(self, key: str) -> NguoiDung | None:
        target = key.strip().lower()
        for user in self._users:
            if user.email.lower() == target or user.so_dien_thoai == key.strip():
                return user
        return None

    def save(self, item: NguoiDung) -> None:
        for idx, existing in enumerate(self._users):
            if existing.ma_nd.upper() == item.ma_nd.upper():
                self._users[idx] = item
                self._persist()
                return
        self._users.append(item)
        self._persist()

    def delete(self, item_id: str) -> bool:
        target = item_id.strip().upper()
        for idx, user in enumerate(self._users):
            if user.ma_nd.upper() == target:
                del self._users[idx]
                self._persist()
                return True
        return False
