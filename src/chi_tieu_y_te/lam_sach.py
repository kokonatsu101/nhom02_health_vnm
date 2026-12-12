"""Lam sach day du theo nguon va nhan dien trung sau chuan hoa danh muc"""

from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from typing import ClassVar

import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import (
    BangRongError, 
    CotRongError, 
    LoiDuAn, 
    ThieuCotError,
    CauHinhError,
)

NHAT_KY = logging.getLogger(__name__)
KHOA_COT_SO_SANH = "cot_so_sanh_khong_phan_biet_hoa_thuong"




def lam_sach(df: pd.DataFrame)-> pd.DataFrame:
    """Lam sach bang du lieu suc khoe da hop nhat 2 nguon
    Tham so: df: bang dau vao (cot nam, gioi_tinh, nhom_benh, gia_tri_who/gbd,...)
    Tra ve: Bang moi da lam sach, giu nguyen chi so dong; df dau vao khong bi sua
    Ngoai le:
        BangRongError: khi df rong hoac bi loai het dong
        ThieuCotError: khi df thieu cot bat buoc
        CotRongError: hi cot nam, hia_tri_so_who hoac gia_tri_gbd toan thieu"""
    return QuyTrinhLamSach.tu_cau_hinh(cau_hinh_mac_dinh()).chay(df)

def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Dem so o/dong da xu ly giua 2 bang truoc va sau lam sach
    Tham so:
        truoc: bang truoc lam sach
        sau: bang sau lam sach (ket qua cua lam_sach(truoc))
    Tra ve:
        Tu dien co dung bon khoa "gia_tri_thieu", "ban_ghi_trung", "kieu_sai", "danh_muc_chuan_hoa", moi gia tri la so nguyen
    Ngoai le: 
        BangRongError: khi truoc rong
        ThieuCotError: khi truoc thieu cot bat buoc, hoac sau thieu cot chuan hoa
        LoiDuAn: khi chi so dong cua truoc khong duy nhat"""
    return DemSuaDoi(truoc, sau, cau_hinh_mac_dinh()).thong_ke()