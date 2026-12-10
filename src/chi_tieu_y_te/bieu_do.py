"""Ve bon hinh tra loi cau hoi phan tich va luu vao tep png"""

from __future__ import annotations

import logging
from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.figure import Figure

from .lop_co_so import CauHinhError
from .phan_tich import DUONG_DAN_CAU_HINH_MAC_DINH, PhanTichChiYTe

logger = logging.getLogger(__name__)

DPI_TOI_THIEU = 150
TEN_TEP_HINH = ("h1_tuoi_tho.png", "h2_chi_y_te_cong.png",
                "h3_nam_tang_cham.png", "h4_dong_gop_nhom_benh.png")
NHAN_GIOI_TINH = {"nam": "Nam", "nu": "Nữ", "chung": "Chung"}
NHAN_NHOM_BENH = {"truyen_nhiem": "Truyền nhiễm, mẹ - sơ sinh, dinh dưỡng",
                  "khong_lay": "Không lây nhiễm", "chan_thuong": "Chấn thương"}
KIEU_GACH = ("", "//", "..", "xx")

class VeBieuDo:
    """Dung bon hinh ket qua tu PhanTichChiYTe va luu vao thu muc dich."""

    def __init__(self, phan_tich: PhanTichChiYTe) -> None:
        """Khoi tao tren mot bo phan tich da san sang.
        Tham so: 
            phan_tich: doi tuong PhanTichChiYTe (quan he chua: lop nay chua doi tuong do).
        Ngoai le:
            CauHinhError: khi dpi_hing trong cau hinh nho hon 150."""
        self._phan_tich = phan_tich
        if phan_tich.tham_so.dpi_hinh < DPI_TOI_THIEU:
            raise CauHinhError(f"dpi_hinh phai tu {DPI_TOI_THIEU} tro len.")

    @classmethod
    def tu_tep_cau_hinh(cls, df: pd.DataFrame,
                            duong_dan: str | Path = DUONG_DAN_CAU_HINH_MAC_DINH) -> "VeBieuDo":
        """Tao mot doi tuong tu bang sach va tep cau_hinh.yaml.
        Tham so: 
            df: bang du lieu da lam sach.
            duong_dan: duong dan tuong doi toi tep cau hinh.
        Tra ve: 
            Doi tuong VeBieuDo san sang ve.
        Ngoai le:
            CauHinhError: khi tep co cau hinh khong hop le
            BangRongError, ThieuCotError, CotRongError: khi bang sach khong hop le.
        """
        return cls(PhanTichChiYTe.tu_tep_cau_hinh(df, duong_dan))

    @staticmethod
    def _nhan_gioi(gioi: str) -> str:
        """Ten gioi tinh de hien tren hinh."""
        return NHAN_GIOI_TINH.get(gioi, str(gioi).title())

    @staticmethod
    def _khoang_nam(bang: pd.DataFrame, cot_nam: str) -> str:
        """Chuoi khoang nam ``dau-cuoi`` cua bang, dung trong tieu de."""
        return f"{int(bang[cot_nam].min())}–{int(bang[cot_nam].max())}" 