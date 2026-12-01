"""Cac lop ngoai le rieng cua chuong trinh 
Moi ngoai le do chuong trinh chu dong phat ra deu ke thua tu LoiDuAn,
LoiDuAn ke thua tu Exception.
"""
from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path


class LoiDuAn(Exception):
    """Ngoai le goc cua du an: moi loi do chuong trinh phat ra deu ke thua lop nay.

    Thuoc tinh:
        thong_bao: noi dung loi.
        tep: duong dan tep gay loi, hoac None neu khong gan voi tep nao.
    """

    def __init__(self, thong_bao: str, tep: str | Path | None = None) -> None:
        """Tao ngoai le kem thong bao va (tuy chon) tep gay loi.

        Tham so:
            thong_bao: noi dung loi.
            tep: duong dan tep gay loi, co the bo trong.
        """
        super().__init__(thong_bao)
        self.thong_bao = thong_bao
        self.tep = None if tep is None else str(tep)

    def __str__(self) -> str:
        """Tra ve thong bao, co tien to ten tep neu biet tep gay loi."""
        if self.tep is None:
            return self.thong_bao
        return f"[{self.tep}] {self.thong_bao}"

class NguonDuLieuError(LoiDuAn):
    """Loi khi khong tim thay hoac khong doc duoc nguon du lieu."""

class CauHinhError(LoiDuAn):
    """Loi khi doc hoac kiem tra cau_hinh.yaml (thieu khoa, sai kieu, sai gia tri)."""


class ThieuCotError(LoiDuAn):
    """Bang du lieu thieu mot hay nhieu cot bat buoc.

    Thuoc tinh:
        cot_thieu: danh sach ten cot con thieu.
    """

    def __init__(self, cot_thieu: Iterable[str], tep: str | Path | None = None) -> None:
        """Tao ngoai le liet ke cac cot con thieu.

        Tham so:
            cot_thieu: cac ten cot bat buoc khong co trong bang.
            tep: duong dan tep nguon cua bang, co the bo trong.
        """
        self.cot_thieu = list(cot_thieu)
        super().__init__("Thieu cot bat buoc: " + ", ".join(self.cot_thieu), tep)


class BangRongError(LoiDuAn):
    """Bang du lieu khong co dong nao."""

    def __init__(self, tep: str | Path | None = None) -> None:
        """Tao ngoai le bao bang rong.

        Tham so:
            tep: duong dan tep nguon cua bang, co the bo trong.
        """
        super().__init__("Bang du lieu rong (0 dong).", tep)


class CotRongError(LoiDuAn):
    """Mot cot bat buoc chi toan gia tri thieu nen khong dung duoc.

    Thuoc tinh:
        cot: ten cot toan gia tri thieu.
    """

    def __init__(self, cot: str, tep: str | Path | None = None) -> None:
        """Tao ngoai le chi ra cot toan gia tri thieu.

        Tham so:
            cot: ten cot toan gia tri thieu.
            tep: duong dan tep nguon cua bang, co the bo trong.
        """
        self.cot = cot
        super().__init__(f"Cot '{cot}' toan gia tri thieu.", tep)
