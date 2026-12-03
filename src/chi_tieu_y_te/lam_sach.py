from __future__ import annotations

import logging
import os
from abc import ABC, abstractmethod
from collections.abc import Iterable, Iterator, Sequence

import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import BangRongError, CotRongError, ThieuCotError

logger = logging.getLogger(__name__)

COT_NAM = "nam"
COT_GIOI_TINH = "gioi_tinh"
COT_NHOM_BENH = "nhom_benh"
COT_GIA_TRI_GBD = "gia_tri_gbd"
COT_CAN_DUOI_GBD = "can_duoi_gbd"
COT_CAN_TREN_GBD = "can_tren_gbd"
COT_MA_CHI_SO_WHO = "ma_chi_so_who"
COT_TEN_CHIEU = "ten_chieu"
COT_GIA_TRI_SO_WHO = "gia_tri_so_who"
COT_GIA_TRI_CHUOI_WHO = "gia_tri_chuoi_who"
COT_CAN_DUOI_WHO = "can_duoi_who"
COT_CAN_TREN_WHO = "can_tren_who"

class BuocLamSach(ABC):
    """Giao dien chung cua mot buoc lam sach
    Moi buoc lo MOT khuyet tat: nhan DataFrame, tra ve DataFrame moi, khong sua dau vao,
    khong ghi tep, giu nguyen chi so dong. Lop con bat buoc cai dat ap_dung
    """

    def __init__(self, ch: CauHinh) -> None:
        """Khoi tao buoc lam sach
        Tham so: ch: doi tuong cau hinh da doc tu cau_hinh.yaml
        """
        self._ch = ch

    @abstractmethod
    def ap_dung(self, df: pd.DataFrame) -> pd.DataFrame:
        """Ap dung buoc len mot bang du lieu
        Tham so: df: bang du lieu dau vao; lop con KHONG duoc sua bang nay
        Tra ve: Bang moi sau khi xu ly, giu nguyen chi so cac dong con lai
        Ngoai le:
            ThieuCotError: khi bang thieu cot ma buoc can
            CotRongError: khi cot quan trong toan gia tri thieu
        """

    @property
    def ten(self) -> str:
        """Ten buoc (ten lop), dung khi ghi nhat ky"""
        return type(self).__name__

    def _ghi(self, vao: int, ra: int, ly_do: str) -> None:
        """Ghi nhat ky: so dong vao, ra, bi loai va ly do cua buoc
        Tham so:
            vao: so dong truoc buoc
            ra: so dong sau buoc
            ly_do: viec da lam va ly do chon cach do
        """
        logger.info("%s | vao=%d ra=%d loai=%d | %s", self.ten, vao, ra, vao - ra, ly_do)

    @staticmethod
    def _yeu_cau_cot(df: pd.DataFrame, cac_cot: Iterable[str]) -> None:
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

    def __call__(self, df: pd.DataFrame) -> pd.DataFrame:
        """Goi buoc nhu ham: buoc(df) tuong duong buoc.ap_dung(df)
        Tham so: df: bang du lieu dau vao
        Tra ve: Ket qua cua ap_dung
        """
        return self.ap_dung(df)

    def __repr__(self) -> str:
        """Bieu dien ngan gon, vi du 'BuocLoaiTrung()'"""
        return f"{self.ten}()"

class BuocLoaiTrung(BuocLamSach):
    """Cat khoang trang, doi chuoi rong thanh thieu, roi loai dong trung (giu dong dau)"""

    @staticmethod
    def chuan_bi_khoa(df: pd.DataFrame) -> pd.DataFrame:
        """Tao ban sao ma cac cot chuoi da cat khoang trang, chuoi rong thanh thieu
        Dung de phat hien trung lap va de dem thieu/sai kieu
        Tham so: df: bang du lieu
        Tra ve: Bang moi cung chi so dong, cac cot chuoi da duoc chuan bi"""
        khoa = df.copy()
        for cot in khoa.columns:
            if not (pd.api.types.is_object_dtype(khoa[cot])
                    or pd.api.types.is_string_dtype(khoa[cot])):
                continue
            chuoi = khoa[cot].astype("string").str.strip()
            rong = chuoi.isna() | chuoi.eq("")
            moi = chuoi.astype(object)
            moi[rong.to_numpy()] = np.nan
            khoa[cot] = moi
        return khoa

    def ap_dung(self, df: pd.DataFrame) -> pd.DataFrame:
        """Loai cac dong trung lap hoan toan, giu ban ghi dau tien
        Tham so: df: bang du lieu
        Tra ve: Bang da cat khoang trang va khong con dong trung, giu nguyen chi so"""
        vao = len(df)
        khoa = self.chuan_bi_khoa(df)
        ket = khoa.loc[~khoa.duplicated()]
        self._ghi(vao, len(ket), 
                  "loai dong trung lap hoan toan sau khi cat khoang trang; giu ban ghi dau "
                  "vi ban sao khong them thong tin, giu ca se tinh mot quan sat nhieu lan")
        return ket