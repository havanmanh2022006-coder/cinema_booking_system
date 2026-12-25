from __future__ import annotations

from datetime import datetime, timedelta

from app.model.ghe_suat_chieu import GheSuatChieu
from app.model.phim import Phim
from app.model.phong_chieu import PhongChieu
from app.model.suat_chieu import SuatChieu
from app.repository.i_repository import IRepository


class MovieScheduleService:
    """Quản lý phim, phòng chiếu, suất chiếu và kiểm tra trùng lịch (BR2)."""

    def __init__(
        self,
        movie_repo: IRepository[Phim],
        room_repo: IRepository[PhongChieu],
        showtime_repo: IRepository[SuatChieu],
        cleaning_buffer_minutes: int = 15,
    ) -> None:
        self._movie_repo = movie_repo
        self._room_repo = room_repo
        self._showtime_repo = showtime_repo
        self._cleaning_buffer = timedelta(minutes=int(cleaning_buffer_minutes))
        self.last_error: str = ""

    @property
    def cleaning_buffer_minutes(self) -> int:
        return int(self._cleaning_buffer.total_seconds() // 60)

    def get_all_movies(self) -> list[Phim]:
        return self._movie_repo.find_all()

    def get_movie_by_id(self, ma_phim: str) -> Phim | None:
        return self._movie_repo.find_by_id(ma_phim)

    def search_movies(self, keyword: str) -> list[Phim]:
        key = keyword.strip().lower()
        if not key:
            return self.get_all_movies()
        return [
            movie
            for movie in self._movie_repo.find_all()
            if key in movie.ten_phim.lower()
            or key in movie.the_loai.lower()
            or key in movie.dao_dien.lower()
            or key in movie.ma_phim.lower()
        ]

    def add_movie(self, phim: Phim) -> bool:
        self.last_error = ""
        if self._movie_repo.find_by_id(phim.ma_phim) is not None:
            self.last_error = f"Mã phim '{phim.ma_phim}' đã tồn tại."
            return False
        self._movie_repo.save(phim)
        return True

    def update_movie(
        self,
        ma_phim: str,
        ten_phim: str | None = None,
        the_loai: str | None = None,
        thoi_luong: int | None = None,
        dao_dien: str | None = None,
        do_tuoi_gioi_han: str | None = None,
        trang_thai: str | None = None,
    ) -> bool:
        self.last_error = ""
        movie = self._movie_repo.find_by_id(ma_phim)
        if movie is None:
            self.last_error = f"Không tìm thấy phim '{ma_phim}'."
            return False
        try:
            if ten_phim is not None and ten_phim.strip():
                movie.ten_phim = ten_phim
            if the_loai is not None and the_loai.strip():
                movie.the_loai = the_loai
            if thoi_luong is not None:
                movie.thoi_luong = thoi_luong
            if dao_dien is not None and dao_dien.strip():
                movie.dao_dien = dao_dien
            if do_tuoi_gioi_han is not None and do_tuoi_gioi_han.strip():
                movie.do_tuoi_gioi_han = do_tuoi_gioi_han
            if trang_thai is not None and trang_thai.strip():
                movie.trang_thai = trang_thai
        except ValueError as exc:
            self.last_error = str(exc)
            return False
        self._movie_repo.save(movie)
        return True

    def delete_movie(self, ma_phim: str) -> bool:
        self.last_error = ""
        movie = self._movie_repo.find_by_id(ma_phim)
        if movie is None:
            self.last_error = f"Không tìm thấy phim '{ma_phim}'."
            return False
        for showtime in self._showtime_repo.find_all():
            if showtime.phim.ma_phim.upper() == ma_phim.strip().upper():
                self.last_error = (
                    f"Không thể xóa phim '{ma_phim}' vì đã có suất chiếu '{showtime.ma_suat}'."
                )
                return False
        return self._movie_repo.delete(ma_phim)

    def get_all_rooms(self) -> list[PhongChieu]:
        return self._room_repo.find_all()

    def get_room_by_id(self, ma_phong: str) -> PhongChieu | None:
        return self._room_repo.find_by_id(ma_phong)

    def get_all_showtimes(self) -> list[SuatChieu]:
        return sorted(
            self._showtime_repo.find_all(),
            key=lambda s: s.thoi_gian_bat_dau,
        )

    def get_showtime_by_id(self, ma_suat: str) -> SuatChieu | None:
        return self._showtime_repo.find_by_id(ma_suat)

    def get_showtimes_by_movie(self, ma_phim: str) -> list[SuatChieu]:
        target = ma_phim.strip().upper()
        return sorted(
            [
                s
                for s in self._showtime_repo.find_all()
                if s.phim.ma_phim.upper() == target
            ],
            key=lambda s: s.thoi_gian_bat_dau,
        )

    def is_room_available(
        self,
        ma_phong: str,
        bat_dau: datetime,
        ket_thuc: datetime,
        exclude_ma_suat: str | None = None,
    ) -> bool:
        """BR2: Kiểm tra cùng phòng không chồng lấn giờ và nghỉ tối thiểu 15 phút."""
        if ket_thuc <= bat_dau:
            return False
        target_room = ma_phong.strip().upper()
        exclude_id = exclude_ma_suat.strip().upper() if exclude_ma_suat else None

        for existing in self._showtime_repo.find_all():
            if existing.phong_chieu.ma_phong.upper() != target_room:
                continue
            if exclude_id and existing.ma_suat.upper() == exclude_id:
                continue
            # Hợp lệ khi suất mới bắt đầu sau (kết thúc cũ + buffer)
            # HOẶC suất cũ bắt đầu sau (kết thúc mới + buffer)
            no_conflict = (
                bat_dau >= existing.thoi_gian_ket_thuc + self._cleaning_buffer
                or existing.thoi_gian_bat_dau >= ket_thuc + self._cleaning_buffer
            )
            if not no_conflict:
                return False
        return True

    def create_showtime(self, suat: SuatChieu, now: datetime | None = None) -> bool:
        """Tạo suất chiếu mới (kiểm tra trùng mã, thời gian quá khứ và BR2)."""
        self.last_error = ""
        if self._showtime_repo.find_by_id(suat.ma_suat) is not None:
            self.last_error = f"Mã suất chiếu '{suat.ma_suat}' đã tồn tại."
            return False
        if self._movie_repo.find_by_id(suat.phim.ma_phim) is None:
            self.last_error = f"Phim '{suat.phim.ma_phim}' không tồn tại."
            return False
        if self._room_repo.find_by_id(suat.phong_chieu.ma_phong) is None:
            self.last_error = f"Phòng '{suat.phong_chieu.ma_phong}' không tồn tại."
            return False
        if now is not None and suat.thoi_gian_bat_dau <= now:
            self.last_error = "Thời gian bắt đầu suất chiếu phải ở tương lai."
            return False
        if not self.is_room_available(
            suat.phong_chieu.ma_phong,
            suat.thoi_gian_bat_dau,
            suat.thoi_gian_ket_thuc,
        ):
            self.last_error = (
                f"Phòng {suat.phong_chieu.ten_phong} bị trùng lịch hoặc chưa đủ "
                f"khoảng nghỉ dọn phòng tối thiểu {self.cleaning_buffer_minutes} phút (BR2)."
            )
            return False
        self._showtime_repo.save(suat)
        return True

    def save_showtime(self, suat: SuatChieu) -> None:
        self._showtime_repo.save(suat)

    def get_seat_status_by_showtime(self, ma_suat: str) -> list[GheSuatChieu]:
        suat = self._showtime_repo.find_by_id(ma_suat)
        if suat is None:
            return []
        return suat.danh_sach_ghe_suat_chieu

    def generate_movie_id(self) -> str:
        max_num = 0
        for movie in self._movie_repo.find_all():
            if movie.ma_phim.upper().startswith("M"):
                suffix = movie.ma_phim[1:]
                if suffix.isdigit():
                    max_num = max(max_num, int(suffix))
        return f"M{max_num + 1:02d}"

    def generate_showtime_id(self) -> str:
        max_num = 0
        for st in self._showtime_repo.find_all():
            if st.ma_suat.upper().startswith("SC"):
                suffix = st.ma_suat[2:]
                if suffix.isdigit():
                    max_num = max(max_num, int(suffix))
        return f"SC{max_num + 1:02d}"
