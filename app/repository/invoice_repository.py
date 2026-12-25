from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from app.model.hoa_don import HoaDon
from app.model.khach_hang import KhachHang
from app.model.nguoi_dung import NguoiDung
from app.model.nhan_vien import NhanVien
from app.model.ve import Ve
from app.repository.i_repository import IRepository


class InvoiceRepository(IRepository[HoaDon]):
    """Đọc/ghi danh sách HoaDon từ file JSON."""

    def __init__(
        self,
        file_path: str | Path,
        ticket_repo: IRepository[Ve],
        user_repo: IRepository[NguoiDung],
    ) -> None:
        self._file_path = Path(file_path)
        self._ticket_repo = ticket_repo
        self._user_repo = user_repo
        self._invoices: list[HoaDon] = []
        self._load()

    def _load(self) -> None:
        if not self._file_path.exists():
            self._invoices = []
            return
        try:
            with self._file_path.open("r", encoding="utf-8") as file:
                raw_data = json.load(file)
            if not isinstance(raw_data, list):
                raise ValueError(f"Dữ liệu {self._file_path} phải là danh sách JSON.")

            loaded: list[HoaDon] = []
            for item in raw_data:
                ma_kh = item.get("maKhachHang")
                khach_hang: KhachHang | None = None
                if ma_kh:
                    found_kh = self._user_repo.find_by_id(str(ma_kh))
                    if isinstance(found_kh, KhachHang):
                        khach_hang = found_kh

                ma_nv = item.get("maNhanVien")
                nhan_vien: NhanVien | None = None
                if ma_nv:
                    found_nv = self._user_repo.find_by_id(str(ma_nv))
                    if isinstance(found_nv, NhanVien):
                        nhan_vien = found_nv

                raw_ticket_ids = item.get("danhSachMaVe", [])
                tickets: list[Ve] = []
                for ma_ve in raw_ticket_ids:
                    ve = self._ticket_repo.find_by_id(str(ma_ve))
                    if ve is not None:
                        tickets.append(ve)

                loaded.append(
                    HoaDon(
                        ma_hoa_don=str(item["maHoaDon"]),
                        khach_hang=khach_hang,
                        nhan_vien=nhan_vien,
                        danh_sach_ve=tickets,
                        ngay_tao=datetime.fromisoformat(str(item["ngayTao"])),
                        tong_tien=float(item["tongTien"]),
                        kenh_ban=str(item["kenhBan"]),
                        trang_thai_thanh_toan=str(
                            item.get("trangThaiThanhToan", "DaThanhToan")
                        ),
                    )
                )
            self._invoices = loaded
        except (OSError, json.JSONDecodeError, KeyError, ValueError) as exc:
            raise RuntimeError(
                f"Không thể đọc file hóa đơn '{self._file_path}': {exc}"
            ) from exc

    def _persist(self) -> None:
        try:
            self._file_path.parent.mkdir(parents=True, exist_ok=True)
            with self._file_path.open("w", encoding="utf-8") as file:
                json.dump(
                    [inv.to_dict() for inv in self._invoices],
                    file,
                    ensure_ascii=False,
                    indent=2,
                )
        except OSError as exc:
            raise RuntimeError(
                f"Không thể ghi file hóa đơn '{self._file_path}': {exc}"
            ) from exc

    def find_all(self) -> list[HoaDon]:
        return list(self._invoices)

    def find_by_id(self, item_id: str) -> HoaDon | None:
        target = item_id.strip().upper()
        for invoice in self._invoices:
            if invoice.ma_hoa_don.upper() == target:
                return invoice
        return None

    def save(self, item: HoaDon) -> None:
        for idx, existing in enumerate(self._invoices):
            if existing.ma_hoa_don.upper() == item.ma_hoa_don.upper():
                self._invoices[idx] = item
                self._persist()
                return
        self._invoices.append(item)
        self._persist()

    def delete(self, item_id: str) -> bool:
        target = item_id.strip().upper()
        for idx, invoice in enumerate(self._invoices):
            if invoice.ma_hoa_don.upper() == target:
                del self._invoices[idx]
                self._persist()
                return True
        return False
