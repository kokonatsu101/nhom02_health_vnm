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


def _dem_doi(truoc: pd.Series, sau: pd.Series) -> int:
    """Dem so o co gia tri khac nhau giua hai cot (so sanh dang chuoi)

    Hai o cung thieu duoc coi la bang nhau

    Tham so:
        truoc: cot truoc khi doi
        sau: cot sau khi doi, cung chi so

    Tra ve:
        So o bi doi
    """
    cu = truoc.astype("string")
    moi = sau.astype("string")
    bang_nhau = cu.eq(moi).fillna(False) | (cu.isna() & moi.isna())
    return int((~bang_nhau).sum())


def _cac_cot_so_sanh(ch: CauHinh, nguon: str) -> list[str]:
    """Lay danh sach cot so sanh khong phan biet hoa thuong cua mot nguon

    Tham so:
        ch: doi tuong cau hinh
        nguon: ten nguon (gbd, who, chi_so_gia)

    Tra ve:
        Danh sach ten cot; rong neu nguon khong khai bao

    Ngoai le:
        CauHinhError: khi gia tri khai bao khong phai danh sach ten cot
    """
    cac_cot = ch.nguon(nguon).get(KHOA_COT_SO_SANH, [])
    if not isinstance(cac_cot, list) or not all(
        isinstance(cot, str) and cot.strip() for cot in cac_cot
    ):
        raise CauHinhError(
            "Phai la danh sach ten cot.",
            cot=f"nguon.{nguon}.{KHOA_COT_SO_SANH}",
        )
    return cac_cot


def _khoa_so_sanh_trung(df: pd.DataFrame, ch: CauHinh) -> pd.DataFrame:
    """Tao ban so sanh de nhan dien trung, chi chuan hoa nhung truong duoc quy dinh

    Ban nay chi dung de goi duplicated(); bang ket qua van giu gia tri goc

    Tham so:
        df: bang da qua _chuan_bi_chuoi, co cot nguon
        ch: doi tuong cau hinh

    Tra ve:
        Ban sao cua df, cung chi so dong, voi nhan danh muc da chuan hoa va
        cac cot so sanh da doi ve chu thuong
    """
    khoa = df.copy(deep=True)

    for nguon, nhom in df.groupby("nguon", sort=False):
        idx = nhom.index

        for cot in ("gioi_tinh", "nhom_benh"):
            if cot in nhom.columns:
                khoa[cot] = khoa[cot].astype("object")
                khoa.loc[idx, cot] = _chuan_hoa_giu_nhan(
                    nhom[cot], ch.chuan_hoa_danh_muc(cot)
                )

        if nguon == "who":
            thong_tin = ch.nguon("who")
            if "loai_chieu" in nhom.columns:
                loai = _chuan_gia_tri_da_biet(
                    nhom["loai_chieu"], thong_tin["loai_chieu_gioi"]
                )
                khoa["loai_chieu"] = khoa["loai_chieu"].astype("object")
                khoa.loc[idx, "loai_chieu"] = loai
                la_gioi = loai.eq(thong_tin["loai_chieu_gioi"]).fillna(False)

                for cot in ("ma_chieu", "ten_chieu"):
                    if cot in nhom.columns:
                        khoa[cot] = khoa[cot].astype("object")
                        idx_gioi = nhom.index[la_gioi]
                        khoa.loc[idx_gioi, cot] = _chuan_hoa_giu_nhan(
                            nhom.loc[idx_gioi, cot],
                            ch.chuan_hoa_danh_muc("gioi_tinh"),
                        )

        for cot in _cac_cot_so_sanh(ch, nguon):
            if cot in khoa.columns:
                khoa[cot] = khoa[cot].astype("object")
                khoa.loc[idx, cot] = _rut_gon_nhan(
                    khoa.loc[idx, cot]
                ).str.casefold()

    return khoa


def _doi_so(
    bang: pd.DataFrame,
    cot: str,
    khong_am: bool = False,
    duong: bool = False,
) -> int:
    """Doi mot cot cua bang sang so (sua tai cho) va luu ban goc vao cot <cot>_goc

    Tham so:
        bang: bang can doi; bi sua truc tiep (goi tren ban sao)
        cot: ten cot can doi.
        khong_am: True thi so am bi coi la sai (thanh NaN)
        duong: True thi so <= 0 bi coi la sai (uu tien hon khong_am)

    Tra ve:
        So o co gia tri nhung khong doc duoc hoac vi pham dieu kien dau
    """
    goc = bang[cot].copy()
    if f"{cot}_goc" not in bang.columns:
        bang[f"{cot}_goc"] = goc

    moi = _doc_so(goc)
    if duong:
        moi = moi.where(moi > 0)
    elif khong_am:
        moi = moi.where(moi >= 0)

    bang[cot] = moi
    return int((goc.notna() & moi.isna()).sum())


class LamSachNguon(ABC):
    """Giao dien chung cua bo lam sach mot nguon du lieu

    Lop con khai bao TEN_NGUON (trung voi khoa trong cot va nguon cua cau hinh)
    va cai dat _xu_ly. Phuong thuc ap_dung (mau khuon) kiem tra cot bat buoc,
    tao ban sao, dat lai bo dem roi goi _xu_ly, nen dau vao khong bi sua

    Thuoc tinh:
        TEN_NGUON: ten nguon ma lop xu ly
        kieu_sai: so o sai kieu cua lan ap_dung gan nhat
        danh_muc_chuan_hoa: so o danh muc bi doi cua lan ap_dung gan nhat
    """

    TEN_NGUON: ClassVar[str]

    def __init__(self, cau_hinh: CauHinh) -> None:
        """Nhan cau hinh va khoi tao bo dem

        Tham so:
            cau_hinh: doi tuong CauHinh da kiem tra
        """
        self._ch = cau_hinh
        self.kieu_sai = 0
        self.danh_muc_chuan_hoa = 0

    def ap_dung(self, df: pd.DataFrame) -> pd.DataFrame:
        """Lam sach cac dong cua nguon nay

        Tham so:
            df: cac dong cua nguon (cung gia tri cot nguon); khong bi sua

        Tra ve:
            Bang moi da lam sach, giu nguyen chi so dong

        Ngoai le:
            ThieuCotError: khi thieu cot trong cot.<TEN_NGUON> cua cau hinh
            CotRongError: khi cot gia tri chinh toan thieu (tuy lop con)
        """
        _yeu_cau_cot(df, self._ch.cot_bat_buoc(self.TEN_NGUON))
        ket = df.copy()
        self.kieu_sai = 0
        self.danh_muc_chuan_hoa = 0
        return self._xu_ly(ket)

    @abstractmethod
    def _xu_ly(self, ket: pd.DataFrame) -> pd.DataFrame:
        """Cac buoc rieng cua nguon, chay tren ban sao va cap nhat bo dem

        Tham so:
            ket: ban sao cua bang dau vao, duoc phep sua

        Tra ve:
            Bang da lam sach
        """

    def __repr__(self) -> str:
        """Bieu dien ngan gon, vd 'LamSachGBD()'"""
        return f"{type(self).__name__}()"


class LamSachGBD(LamSachNguon):
    """Chuan hoa GBD, khong loai pham vi ngoai cau hoi nghien cuu"""

    TEN_NGUON = "gbd"

    @staticmethod
    def chuan_hoa_nhom_benh(
        cot: pd.Series,
        quy_tac: dict[str, str],
    ) -> pd.Series:
        """Chuan hoa nhan nhom benh da biet, giu nhan benh khac.

        Tham so:
            cot: cot nhom_benh can chuan hoa.
            quy_tac: bang {nhan_goc: nhan_chuan} lay tu cau hinh.

        Tra ve:
            Cot moi cung chi so voi nhan da chuan hoa.
        """
        return _chuan_hoa_giu_nhan(cot, quy_tac)

    def _xu_ly(self, ket: pd.DataFrame) -> pd.DataFrame:
        """Chuan hoa gioi tinh, nhom benh, dieu kien loc va chuyen cac cot so

        Tham so:
            ket: ban sao cac dong GBD

        Tra ve:
            Bang GBD da chuan hoa; so am trong cot so bi coi la sai

        Ngoai le:
            CotRongError: khi gia_tri_gbd toan thieu
        """
        for cot in ("gioi_tinh", "nhom_benh"):
            quy_tac = self._ch.chuan_hoa_danh_muc(cot)
            moi = (
                self.chuan_hoa_nhom_benh(ket[cot], quy_tac)
                if cot == "nhom_benh"
                else _chuan_hoa_giu_nhan(ket[cot], quy_tac)
            )
            self.danh_muc_chuan_hoa += _dem_doi(ket[cot], moi)
            ket[cot] = moi

        for cot, gia_tri in self._ch.loc_gbd().items():
            if cot in ket.columns:
                moi = _chuan_gia_tri_da_biet(ket[cot], gia_tri)
                self.danh_muc_chuan_hoa += _dem_doi(ket[cot], moi)
                ket[cot] = moi

        for cot in self._ch.cot_bat_buoc("so_gbd"):
            if cot in ket.columns:
                self.kieu_sai += _doi_so(ket, cot, khong_am=True)

        if ket["gia_tri_gbd"].isna().all():
            raise CotRongError("gia_tri_gbd")
        return ket


class LamSachWHO(LamSachNguon):
    """Lam sach WHO, giu ca chi so so hoc va noi dung dang chu"""

    TEN_NGUON = "who"

    @staticmethod
    def chuan_hoa_gioi_tinh(
        cot: pd.Series,
        quy_tac: dict[str, str],
    ) -> pd.Series:
        """Chuan hoa nhan gioi tinh da biet, giu nhan khac.

        Tham so:
            cot: cot ma_chieu (vi du SEX_MLE) can chuan hoa.
            quy_tac: bang {nhan_goc: nhan_chuan} lay tu cau hinh.

        Tra ve:
            Cot moi cung chi so voi nhan da chuan hoa.
        """
        return _chuan_hoa_giu_nhan(cot, quy_tac)

    @staticmethod
    def lay_so_tu_chuoi(cot: pd.Series) -> pd.Series:
        """Doc so tu cot Value cua WHO, bo phan khoang bat dinh '[...]'.

        Tham so:
            cot: cot chuoi, vi du "68.2 [67-69]".

        Tra ve:
            Cot float64 cung chi so; noi dung khong doc duoc thanh NaN.
        """
        return _doc_so(cot)

    def _xu_ly(self, ket: pd.DataFrame) -> pd.DataFrame:
        """Chuan hoa gia tri loc, suy gioi_tinh tu ma_chieu, chuyen cot so

        Gioi tinh chi duoc dien cho dong co loai_chieu bang loai_chieu_gioi
        gia_tri_so_who thieu thi bo sung tu gia_tri_chuoi_who, khong noi suy

        Tham so:
            ket: ban sao cac dong WHO

        Tra ve:
            Bang WHO da chuan hoa
        """
        nguon = self._ch.nguon("who")

        quy_uoc = dict(nguon.get("loc", {}))
        quy_uoc["loai_chieu"] = nguon["loai_chieu_gioi"]
        for cot, gia_tri in quy_uoc.items():
            if cot in ket.columns:
                moi = _chuan_gia_tri_da_biet(ket[cot], gia_tri)
                self.danh_muc_chuan_hoa += _dem_doi(ket[cot], moi)
                ket[cot] = moi

        if "gioi_tinh" not in ket.columns:
            ket["gioi_tinh"] = pd.NA

        cu = ket["gioi_tinh"].copy()
        la_gioi = (
            ket["loai_chieu"].astype("string")
            .eq(nguon["loai_chieu_gioi"]).fillna(False)
        )
        nhan = self.chuan_hoa_gioi_tinh(
            ket["ma_chieu"],
            self._ch.chuan_hoa_danh_muc("gioi_tinh"),
        )
        ket["gioi_tinh"] = ket["gioi_tinh"].astype("object")
        ket.loc[la_gioi, "gioi_tinh"] = nhan.loc[la_gioi]
        self.danh_muc_chuan_hoa += _dem_doi(cu, ket["gioi_tinh"])

        for cot in self._ch.cot_bat_buoc("so_who"):
            if cot in ket.columns:
                self.kieu_sai += _doi_so(ket, cot)

        if "gia_tri_chuoi_who" in ket.columns:
            tu_chuoi = self.lay_so_tu_chuoi(ket["gia_tri_chuoi_who"])
            ket["gia_tri_so_who"] = ket["gia_tri_so_who"].fillna(tu_chuoi)

        return ket


class QuyTrinhLamSach:
    """Lam sach theo nguon va thong ke cac thao tac da thuc hien"""

    def __init__(self, cau_hinh: CauHinh, ghi_nhat_ky: bool = True) -> None:
        """Nhan cau hinh va tuy chon ghi nhat ky

        Tham so:
            cau_hinh: doi tuong CauHinh da kiem tra
            ghi_nhat_ky: False de khong ghi nhat ky (dung khi chi tinh thong ke)
        """
        self._ch = cau_hinh
        self._ghi_nhat_ky = ghi_nhat_ky
        self._bo_lam_sach: dict[str, LamSachNguon] = {
            bo.TEN_NGUON: bo
            for bo in (LamSachGBD(cau_hinh), LamSachWHO(cau_hinh))
        }
        self._thong_ke: dict[str, int] = {}

    def _dem_thieu(self, df: pd.DataFrame) -> int:
        """Dem o thieu o cac cot can thiet cua tung nguon

        GBD: nam, gioi_tinh, nhom_benh va cac cot so_gbd
        WHO: nam, ma_chi_so_who; cac cot so_who chi xet o dong co so lieu
        (co gia tri so, chuoi doc duoc thanh so, hoac la chi so nghien cuu)
        Chi so gia: nam va cac cot so_gia

        Tham so:
            df: bang da loai trung

        Tra ve:
            Tong so o thieu
        """
        tong = 0
        for nguon, nhom in df.groupby("nguon", sort=False):
            if nguon == "gbd":
                cot = ["nam", "gioi_tinh", "nhom_benh"]
                cot += self._ch.cot_bat_buoc("so_gbd")
                cot = list(dict.fromkeys(c for c in cot if c in nhom.columns))
                tong += int(nhom[cot].isna().sum().sum())

            elif nguon == "who":
                tong += int(nhom[["nam", "ma_chi_so_who"]].isna().sum().sum())
                co_so = nhom["gia_tri_so_who"].notna()
                if "gia_tri_chuoi_who" in nhom.columns:
                    co_so |= _doc_so(nhom["gia_tri_chuoi_who"]).notna()
                co_so |= nhom["ma_chi_so_who"].isin(
                    self._ch.chi_so_who().values()
                )
                cot = [
                    c for c in self._ch.cot_bat_buoc("so_who")
                    if c in nhom.columns
                ]
                tong += int(nhom.loc[co_so, cot].isna().sum().sum())

            else:
                cot = ["nam"] + self._ch.cot_bat_buoc("so_gia")
                cot = [c for c in cot if c in nhom.columns]
                tong += int(nhom[cot].isna().sum().sum())

        return tong

    def chay(self, df: pd.DataFrame) -> pd.DataFrame:
        """Lam sach day du va loai ban sao tuong duong sau chuan hoa

        Tham so:
            df: bang ban ghi nguon tu nap_du_lieu

        Tra ve:
            Bang moi, khong loc truoc nam/chi so/nhom tuoi nghien cuu

        Ngoai le:
            LoiDuAn: khi dau vao khong hop le
        """
        if not isinstance(df, pd.DataFrame):
            raise LoiDuAn("Dau vao lam sach phai la DataFrame")
        if df.empty:
            raise BangRongError()
        if df.columns.duplicated().any():
            raise LoiDuAn("Bang co ten cot trung")

        _yeu_cau_cot(df, self._ch.cot_bat_buoc("lam_sach"))
        ket = _chuan_bi_chuoi(df, self._ch.gia_tri_thieu)

        if not ket["nguon"].isin(["gbd", "who", "chi_so_gia"]).all():
            raise LoiDuAn("Cot nguon thieu hoac khong duoc ho tro", cot="nguon")

        for nguon, nhom in ket.groupby("nguon", sort=False):
            _yeu_cau_cot(nhom, self._ch.cot_bat_buoc(nguon))

        so_trung_truoc_chuan_hoa = int(ket.duplicated().sum())
        khoa = _khoa_so_sanh_trung(ket, self._ch)
        la_trung = khoa.duplicated(keep="first")
        so_trung = int(la_trung.sum())
        ket = ket.loc[~la_trung].reset_index(drop=True)
        so_thieu = self._dem_thieu(ket)

        if "nam_goc_nguon" not in ket.columns:
            ket["nam_goc_nguon"] = ket["nam"].copy()

        nam = _doc_so(ket["nam"], la_nam=True)
        sai_nam = int((ket["nam"].notna() & nam.isna()).sum())
        if nam.isna().all():
            raise CotRongError("nam")
        ket["nam"] = nam.astype("Int64")

        cac_bang = []
        so_sai = sai_nam
        so_danh_muc = 0

        for nguon, nhom in ket.groupby("nguon", sort=False):
            bo = self._bo_lam_sach.get(nguon)
            if bo is not None:
                bang = bo.ap_dung(nhom)
                so_sai += bo.kieu_sai
                so_danh_muc += bo.danh_muc_chuan_hoa
            else:
                bang = nhom.copy()
                for cot in self._ch.cot_bat_buoc("so_gia"):
                    if cot in bang.columns:
                        so_sai += _doi_so(bang, cot, duong=True)
            cac_bang.append(bang)

        sau = (
            pd.concat(cac_bang, axis=0, sort=False)
            .sort_index().reset_index(drop=True)
        )
        sau["nam"] = sau["nam"].astype("Int64")

        cac_cot_so = (
            self._ch.cot_bat_buoc("so_gbd")
            + self._ch.cot_bat_buoc("so_who")
            + self._ch.cot_bat_buoc("so_gia")
        )
        for cot in dict.fromkeys(cac_cot_so):
            if cot in sau.columns:
                sau[cot] = _doc_so(sau[cot])

        self._thong_ke = {
            "gia_tri_thieu": so_thieu,
            "ban_ghi_trung": so_trung,
            "kieu_sai": so_sai,
            "danh_muc_chuan_hoa": so_danh_muc,
        }

        if self._ghi_nhat_ky:
            NHAT_KY.info(
                "[lam-sach] trung sau chuan bi chuoi=%d; "
                "trung them sau chuan hoa danh muc=%d",
                so_trung_truoc_chuan_hoa,
                so_trung - so_trung_truoc_chuan_hoa,
            )
            NHAT_KY.info(
                "[lam-sach] vao=%d ra=%d loai=%d; "
                "giu pham vi nguon, khong dien mean/median; %s",
                len(df), len(sau), len(df) - len(sau), self._thong_ke,
            )
            NHAT_KY.info(
                "[lam-sach] dong theo nguon=%s; nam chua doc duoc=%d",
                sau["nguon"].value_counts().to_dict(),
                int(sau["nam"].isna().sum()),
            )
        return sau

    def thong_ke(self, truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
        """Tai hien xu ly va doi chieu hai bang truoc khi tra thong ke

        Tham so:
            truoc: bang dau vao cua lam_sach
            sau: ket qua lam_sach(truoc) voi cung cau hinh

        Tra ve:
            Tu dien bon khoa gia_tri_thieu, ban_ghi_trung, kieu_sai,
            danh_muc_chuan_hoa; moi gia tri la int

        Ngoai le:
            LoiDuAn: khi sau khong khop ket qua lam sach cua truoc
        """
        ket = self.chay(truoc)
        if not ket.equals(sau):
            raise LoiDuAn("Bang sau khong khop ket qua lam sach voi cung cau hinh")
        return dict(self._thong_ke)

    def __repr__(self) -> str:
        """Liet ke cac bo lam sach theo nguon"""
        return (
            f"QuyTrinhLamSach(gbd={self._bo_lam_sach['gbd']!r}, "
            f"who={self._bo_lam_sach['who']!r})"
        )


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Lam sach toan bo ban ghi nguon

    Tham so:
        df: bang dai co cot nguon

    Tra ve:
        Bang moi, khong sua dau vao va khong ghi tep

    Ngoai le:
        LoiDuAn: khi du lieu hoac cau hinh khong hop le
    """
    return QuyTrinhLamSach(CauHinh.mac_dinh()).chay(df)


def thong_ke_lam_sach(
    truoc: pd.DataFrame,
    sau: pd.DataFrame,
) -> dict[str, int]:
    """Tra ve bon thong ke cua buoc lam sach

    Tham so:
        truoc: bang dau vao
        sau: ket qua lam_sach voi cung cau hinh

    Tra ve:
        Tu dien dung bon khoa thong ke

    Ngoai le:
        LoiDuAn: khi hai bang khong tuong ung
    """
    return QuyTrinhLamSach(
        CauHinh.mac_dinh(), ghi_nhat_ky=False
    ).thong_ke(truoc, sau)