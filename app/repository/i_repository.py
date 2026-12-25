from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Generic, TypeVar

from app.model.nguoi_dung import NguoiDung
from app.model.ve import Ve

T = TypeVar("T")


class IRepository(Generic[T], ABC):
    """Giao diện lập trình tổng quát (Generic Interface) cho tầng Repository."""
    @abstractmethod
    def find_all(self) -> list[T]:
        pass
    @abstractmethod
    def find_by_id(self, item_id: str) -> T | None:
        pass
    @abstractmethod
    def save(self, item: T) -> None:
        pass
    @abstractmethod
    def delete(self, item_id: str) -> bool:
        pass

class ITicketRepository(IRepository[Ve], ABC):
    """Interface mở rộng cho TicketRepository hỗ trợ tìm vé theo mã QR."""

    @abstractmethod
    def find_by_qr_code(self, ma_qr: str) -> Ve | None:
        pass

class IUserRepository(IRepository[NguoiDung], ABC):
    """Interface mở rộng cho UserRepository hỗ trợ tìm người dùng theo email/SĐT."""

    @abstractmethod
    def find_by_email_or_phone(self, key: str) -> NguoiDung | None:
        pass
