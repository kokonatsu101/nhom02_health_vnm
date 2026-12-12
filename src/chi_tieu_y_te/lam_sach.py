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

def _doc_so(cot: pd.Series, la_nam: bool = False) -> pd.Series:
    """Doc mot cot thanh so thuc; o khong doc duoc thanh NaN

    Voi cot chuoi: bo phan tu dau "[" tro di (khoang bat dinh cua WHO) va
    bo moi khoang trang (ke ca dau ngan nghin) truoc khi doc

    Tham so:
        cot: cot so hoac chuoi
        la_nam: True neu la cot nam; khi do chi giu so nguyen trong [1, 9999]

    Tra ve:
        Cot float64 cung chi so; gia tri vo han duoc coi la thieu
    """
    if la_nam or pd.api.types.is_numeric_dtype(cot):
        so = pd.to_numeric(cot, errors="coerce")
    else:
        chuoi = cot.astype("string").str.strip()
        chuoi = chuoi.str.split("[", n=1, regex=False).str[0]
        chuoi = chuoi.str.replace(r"\s+", "", regex=True)
        so = pd.to_numeric(chuoi, errors="coerce")

    so = so.astype("Float64")
    so = so.where(np.isfinite(so).fillna(False))
    if la_nam:
        so = so.where(so.mod(1).eq(0) & so.between(1, 9999))
    return so.astype("float64")

def _chuan_hoa_giu_nhan(cot: pd.Series, quy_tac: dict[str, str]) -> pd.Series:
    """Doi nhan theo quy tac, khong phan biet hoa thuong va khoang trang

    Nhan da o dang chuan (gia tri cua quy_tac) cung duoc nhan ra.
    Nhan chua co quy tac duoc giu nguyen (chi rut gon khoang trang)

    Tham so:
        cot: cot nhan can chuan hoa
        quy_tac: bang {nhan_goc: nhan_chuan} lay tu chuan_hoa_danh_muc

    Tra ve:
        Cot moi cung chi so voi nhan da chuan hoa
    """
    chuoi = _rut_gon_nhan(cot)
    tra = {
        " ".join(str(k).split()).casefold(): v
        for k, v in quy_tac.items()
    }
    tra.update({
        " ".join(str(v).split()).casefold(): v
        for v in quy_tac.values()
    })
    moi = chuoi.str.casefold().map(tra)
    return moi.where(moi.notna(), chuoi)

def _chuan_gia_tri_da_biet(cot: pd.Series, gia_tri: str) -> pd.Series:
    """Viet lai dung mot gia tri da biet neu o khop khong phan biet hoa thuong

    Vd gia_tri="SEX" thi "sex", " Sex " deu thanh "SEX"; o khac chi rut gon

    Tham so:
        cot: cot can chuan hoa
        gia_tri: gia tri chuan lay tu cau hinh

    Tra ve:
        Cot kieu string cung chi so
    """
    chuoi = _rut_gon_nhan(cot)
    khop = chuoi.str.casefold().eq(str(gia_tri).casefold()).fillna(False)
    return chuoi.mask(khop, str(gia_tri))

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