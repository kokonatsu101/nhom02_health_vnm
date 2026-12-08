"""Cac lop ngoai le rieng cua chuong trinh.

Moi ngoai le do chuong trinh chu dong phat ra deu ke thua LoiDuAn.
LoiDuAn ke thua Exception.
"""

from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path


class LoiDuAn(Exception):
    """Ngoai le goc, kem thong tin tep va cot gay loi.

    Thuoc tinh:
        thong_bao: noi dung loi.
        tep: duong dan tep, hoac None.
        cot: danh sach cot hoac khoa cau hinh lien quan.
    """

    def __init__(
        self,
        thong_bao: str,
        tep: str | Path | None = None,
        cot: str | Iterable[str] | None = None,
    ) -> None:
        """Khoi tao ngoai le.

        Tham so:
            thong_bao: noi dung loi.
            tep: tep lien quan, neu co.
            cot: mot ten cot hoac danh sach ten cot.
        """
        super().__init__(thong_bao)
        self.thong_bao = thong_bao
        self.tep = None if tep is None else str(tep)
        self.cot = self.chuan_hoa_cot(cot)

    @staticmethod
    def chuan_hoa_cot(cot: str | Iterable[str] | None) -> list[str]:
        """Chuyen ten cot ve danh sach, khong tach chuoi thanh tung ky tu.

        Tham so:
            cot: ten cot, danh sach ten cot hoac None.

        Tra ve:
            Danh sach ten cot dang chuoi.
        """
        if cot is None:
            return []
        if isinstance(cot, str):
            return [cot]
        return [str(ten) for ten in cot]

    def __str__(self) -> str:
        """Tra ve thong bao kem tep va cot lien quan."""
        cac_phan = [self.thong_bao]
        if self.tep:
            cac_phan.append(f"tep: {self.tep}")
        if self.cot:
            cac_phan.append("cot: " + ", ".join(self.cot))
        return " | ".join(cac_phan)


class NguonDuLieuError(LoiDuAn):
    """Nguon du lieu hoac tep trung gian khong ton tai, khong doc duoc."""


class CauHinhError(LoiDuAn):
    """Cau hinh thieu khoa, sai cu phap, sai kieu hoac sai gia tri."""


class ThieuCotError(LoiDuAn):
    """Bang du lieu thieu cot bat buoc.

    Thuoc tinh:
        cot_thieu: danh sach ten cot con thieu.
    """

    def __init__(
        self,
        cot_thieu: str | Iterable[str],
        tep: str | Path | None = None,
    ) -> None:
        """Khoi tao loi thieu cot.

        Tham so:
            cot_thieu: mot ten cot hoac danh sach cot con thieu.
            tep: tep du lieu lien quan.
        """
        self.cot_thieu = self.chuan_hoa_cot(cot_thieu)
        super().__init__(
            "Thieu cot bat buoc.",
            tep=tep,
            cot=self.cot_thieu,
        )


class BangRongError(LoiDuAn):
    """Bang du lieu khong co dong nao."""

    def __init__(self, tep: str | Path | None = None) -> None:
        """Khoi tao loi bang rong.

        Tham so:
            tep: tep du lieu lien quan.
        """
        super().__init__("Bang du lieu rong (0 dong).", tep=tep)


class CotRongError(LoiDuAn):
    """Mot hoac nhieu cot bat buoc toan gia tri thieu."""

    def __init__(
        self,
        cot: str | Iterable[str],
        tep: str | Path | None = None,
    ) -> None:
        """Khoi tao loi cot rong.

        Tham so:
            cot: mot ten cot hoac danh sach cot toan gia tri thieu.
            tep: tep du lieu lien quan.
        """
        super().__init__(
            "Cot bat buoc toan gia tri thieu.",
            tep=tep,
            cot=cot,
        )
