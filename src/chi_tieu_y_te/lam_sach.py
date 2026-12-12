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

def _yeu_cau_cot(df: pd.DataFrame, cac_cot: list[str]) -> None:
    """Kiem tra bang co du cac cot can thiet

    Tham so:
        df: bang can kiem tra
        cac_cot: ten cac cot bat buoc phai co

    Ngoai le:
        ThieuCotError: khi co it nhat mot cot khong co trong df
    """
    thieu = [cot for cot in cac_cot if cot not in df.columns]
    if thieu:
        raise ThieuCotError(thieu)

def _chuan_bi_chuoi(df: pd.DataFrame, gia_tri_thieu: list[str]) -> pd.DataFrame:
    """Cat khoang trang o cac cot chuoi va doi ky hieu thieu thanh pd.NA

    Tham so:
        df: bang dau vao; khong bi sua
        gia_tri_thieu: cac ky hieu duoc coi la thieu (vd "...", "n/a");
                       chuoi rong luon duoc coi la thieu

    Tra ve:
        Ban sao cua df, cung chi so dong. O khong phai chuoi giu nguyen
    """
    ket = df.copy(deep=True)
    ky_hieu = {str(x).strip() for x in gia_tri_thieu} | {""}
    for cot in ket.columns:
        if (
            pd.api.types.is_object_dtype(ket[cot])
            or pd.api.types.is_string_dtype(ket[cot])
        ):
            ket[cot] = ket[cot].map(
                lambda x: (
                    pd.NA if x.strip() in ky_hieu else x.strip()
                ) if isinstance(x, str) else x
            )
    return ket

def _rut_gon_nhan(cot: pd.Series) -> pd.Series:
    """Doi cot sang kieu string, gop khoang trang lien tiep va cat hai dau

    Tham so:
        cot: cot nhan can rut gon

    Tra ve:
        Cot kieu string cung chi so; o thieu van la thieu
    """
    return cot.astype("string").str.replace(r"\s+", " ", regex=True).str.strip()



def lam_sach(df: pd.DataFrame)-> pd.DataFrame:
    """Lam sach bang du lieu suc khoe da hop nhat 2 nguon
    Tham so: df: bang dau vao (cot nam, gioi_tinh, nhom_benh, gia_tri_who/gbd,...)
    Tra ve: Bang moi da lam sach, giu nguyen chi so dong; df dau vao khong bi sua
    Ngoai le:
        BangRongError: khi df rong hoac bi loai het dong
        ThieuCotError: khi df thieu cot bat buoc
        CotRongError: hi cot nam, hia_tri_so_who hoac gia_tri_gbd toan thieu"""
    raise NotImplemented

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
    return NotImplemented