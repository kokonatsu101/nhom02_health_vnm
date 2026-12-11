"""Cac buoc lam sach bang du lieu xep chong GBD + WHO va ham dem thong ke lam sach"""

from __future__ import annotations

import logging
import os
from abc import ABC, abstractmethod
from collections.abc import Iterable, Iterator, Sequence

import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import BangRongError, CotRongError, LoiDuAn, ThieuCotError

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

COT_NAM_DU_NGUON = "nam_co_o_moi_nguon"
COT_GIA_TRI = (COT_GIA_TRI_SO_WHO, COT_GIA_TRI_GBD)
NHOM_COT_WHO = (COT_GIA_TRI_SO_WHO, COT_CAN_DUOI_WHO, COT_CAN_TREN_WHO)
NHOM_COT_GBD = (COT_GIA_TRI_GBD, COT_CAN_DUOI_GBD, COT_CAN_TREN_GBD)
COT_BAT_BUOC = (COT_NAM, COT_GIOI_TINH, COT_NHOM_BENH, COT_MA_CHI_SO_WHO, COT_TEN_CHIEU,
                COT_GIA_TRI_SO_WHO, COT_GIA_TRI_GBD)
COT_KHONG_DUOC_TOAN_THIEU = (COT_NAM, COT_GIA_TRI_SO_WHO, COT_GIA_TRI_GBD)
KIEU_DICH = {COT_NAM: "int", **{cot: "float" for cot in NHOM_COT_WHO + NHOM_COT_GBD}}
COT_LOAI_CHIEU = "loai_chieu"


def kieu_dich_tu_cau_hinh(ch: CauHinh) -> dict[str, str]:
    """Kieu dich cua tung cot: nam la int, cac cot so trong cot.so_who/so_gbd/so_gia la float"""
    cot_so = ch.cot_bat_buoc("so_who") + ch.cot_bat_buoc("so_gbd") + ch.cot_bat_buoc("so_gia")
    return {COT_NAM: "int", **{cot: "float" for cot in cot_so}}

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

class BuocChuanHoaKieu(BuocLamSach):
    """Ep nam sang so nguyen, cac cot do luong sang so thuc; trich so tu chuoi"""

    @staticmethod
    def lay_so_tu_chuoi(chuoi: pd.Series) -> pd.Series:
        """Lay so o dau chuoi
        Cat phan truoc dau "[" (bo khoang bat dinh), bo dau cach thuong va 
        dau cach khong ngat (dau ngan nghin cua WHO) roi doc thanh so
        Tham so: chuoi: cot chuoi can doc
        Tra ve: Cot float64 cung chi so; chuoi khong phai so thi la thieu
        """
        phan_dau = chuoi.astype("string").str.split("[", n=1).str[0]
        gon = phan_dau.str.replace("\u00a0", "", regex=False).str.replace(" ", "", regex=False)
        return pd.to_numeric(gon, errors="coerce").astype("float64")

    @staticmethod
    def chuyen_so(serie: pd.Series) -> pd.Series:
        """Chuyen mot cot sang so thuc; o khong doc duoc thanh thieu
        Cot da la so thi doi kieu; cot chuoi thi doc bang lay_so_tu_chuoi
        Tham so: serie: cot can chuyen (so hoac chuoi)
        Tra ve: cot float64 cung chi so: gia tri vo han duoc coi la thieu"""
        if pd.api.types.is_numeric_dtype(serie):
            so = serie.astype("Float64").astype("float64")
        else:
            so = BuocChuanHoaKieu.lay_so_tu_chuoi(serie.astype("string").str.strip())
        return so.where(np.isfinite(so))

    @staticmethod
    def chuyen_cot(serie: pd.Series, kieu: str) -> pd.Series:
        """Chuyen mot cot sang kieu_dich
        Tham so:
            serie: cot can chuyen
            kieu: "int" (tra ve Int64, so thap phan bi coi la sai kieu) hoac "float
        Tra ve: Cot moi cung chi so; o khong chuyen duoc la thieu"""
        so = BuocChuanHoaKieu.chuyen_so(serie)
        if kieu == "int":
            return so.where(so == so.round()).astype("Int64")
        return so

    @staticmethod
    def dem_o_sai(goc: pd.Series, moi: pd.Series) -> int:
        """Dem o co gia tri nhung khong chuyen duoc sang kieu dich
        Tham so:
            goc: cot truoc khi chuyen (da cat khoang trang)
            moi: cot sau khi chuyen bang chuyen_cot
        Tra ve: So o sai kieu"""
        return int((goc.notna() & moi.isna()).sum())

    @staticmethod
    def trich_tu_chuoi(so: pd.Series, chuoi: pd.Series) -> pd.Series:
        """Trich so tu cot chuoi cho cac dong ma cot so bi thieu
        Dung cho WHO: Numeric (gia_tri_so_who) thieu nhung Value (gia_tri_chuoi_who)
        van la mot con so viet dang chuoi. Chuoi nhu "Yes", "10 to 50" khong duoc trich
        Tham so: 
            so: cot so da chuyen (gia_tri_so_who)
            chuoi: cot chuoi tuong ung (gia_tri_chuoi_who)
        Tra ve: Cot float64 cung chi so: gia tri trich duoc, hoac thieu o cac dong con lai"""
        ket = pd.Series(np.nan, index=so.index, dtype="float64")
        can = so.isna() & chuoi.notna()
        if can.any():
            ket[can] = BuocChuanHoaKieu.lay_so_tu_chuoi(chuoi[can].astype("string").str.strip())
        return ket

    def ap_dung(self, df: pd.DataFrame) -> pd.DataFrame:
        """Ep kieu cac cot, trich so tu gia_tri_chuoi_who, loai dong khong doc duoc nam
        Tham so: df: bang da loai trung
        Tra ve: bang moi: nam la int64, cac cot do luong la float64
        Ngoai le:
            ThieuCotError: khi thieu cot trong COT_KHONG_DUOC_TOAN_THIEU
            CotRongError: khi mot cot trong COT_KHONG_DUOC_TOAN_THIEU toan thieu"""
        self._yeu_cau_cot(df, COT_KHONG_DUOC_TOAN_THIEU)
        vao = len(df)
        ket = df.copy()
        chi_tiet = []
        for cot, kieu in kieu_dich_tu_cau_hinh(self._ch).items():
            if cot not in ket.columns:
                continue
            moi = self.chuyen_cot(ket[cot], kieu)
            so_sai = self.dem_o_sai(ket[cot], moi)
            if so_sai:
                chi_tiet.append(f"{cot}: {so_sai} o sai kieu '{kieu}' -> thieu")
            ket[cot] = moi
        if COT_GIA_TRI_CHUOI_WHO in ket.columns:
            cuu = self.trich_tu_chuoi(ket[COT_GIA_TRI_SO_WHO], ket[COT_GIA_TRI_CHUOI_WHO])
            if cuu.notna().any():
                chi_tiet.append(f"{COT_GIA_TRI_SO_WHO}: trich {int(cuu.notna().sum())} so "
                                f"tu {COT_GIA_TRI_CHUOI_WHO} tu chuoi")
            ket[COT_GIA_TRI_SO_WHO] = ket[COT_GIA_TRI_SO_WHO].fillna(cuu)
        for cot in COT_KHONG_DUOC_TOAN_THIEU:
            if ket[cot].isna().all():
                raise CotRongError(cot)
        khong_co_nam = int(ket[COT_NAM].isna().sum())
        ket = ket.loc[ket[COT_NAM].notna()].copy()
        ket[COT_NAM] = ket[COT_NAM].astype("int64")
        if khong_co_nam:
            chi_tiet.append(f"loai {khong_co_nam} dong khong doc duoc nam")
        self._ghi(vao, len(ket),
                  "ep kieu, trich so tu chuoi; dong khong doc duoc nam bi loai vi khong "
                  "dat duoc vao truc thoi gian. Chi tiet: "
                  + "; ".join(chi_tiet or ["khong co o sai kieu"]))
        return ket

class BuocXuLyThieu(BuocLamSach):
    """Xu ly gia tri thieu tung cot theo quy tac rieng"""

    LY_DO_LOAI = ("dong khong co so do o ca 2 cot gia tri thi khong dung duoc cho phan tich; khong noi suy vi se tao so lieu khong co that")
    COT_GIU = {
        COT_CAN_DUOI_WHO: "khoang bat dinh khong phai chi so nao cung cong bo",
        COT_CAN_TREN_WHO: "khoang bat dinh khong phai chi so nao cung cong bo",
        COT_CAN_DUOI_GBD: "khoang bat dinh khong phai chi so nao cung cong bo",
        COT_CAN_TREN_GBD: "khoang bat dinh khong phai chi so nao cung cong bo",
        COT_GIA_TRI_CHUOI_WHO: "chi la ban chu cua gia_tri_so_who, thieu thi khong anh huong",
        COT_GIOI_TINH: "chi so cap quoc gia (vd chi tieu y te) khong chia theo gioi",
        COT_NHOM_BENH: "chi du lieu benh tat cua GBD moi co nhom benh",
    }
    def ap_dung(self, df: pd.DataFrame) -> pd.DataFrame:
        """Loai dong khong co so do nao; giu nguyen o thieu o cac cot con lai
        Tham so: df: bang da ep kieu
        Tra ve: Bang moi da xu ly thieu
        Ngoai le: ThieuCotError: khi thieu cot gia tri"""
        self._yeu_cau_cot(df, COT_GIA_TRI)
        vao = len(df)
        khong_co_so = df[list(COT_GIA_TRI)].isna().all(axis=1)
        ket = df.loc[~khong_co_so].copy()
        ghi_chu = [f"{int(khong_co_so.sum())} dong thieu ca {' va '.join(COT_GIA_TRI)}, "
                   f"cach 'loai' ({self.LY_DO_LOAI})"]
        for cot, ly_do in self.COT_GIU.items():
            if cot in ket.columns:
                ghi_chu.append(f"{cot}: {int(ket[cot].isna().sum())} o thieu, cach 'giu' "
                               f"({ly_do})")
        self._ghi(vao, len(ket), "xu ly thieu theo tung cot: " + "; ".join(ghi_chu))
        return ket

class BuocDongBoGioiTinh(BuocLamSach):
    """Dien gioi_tinh cho dong WHO tu ten_chieu khi ten_chieu la 1 nhan gioi tinh"""

    def ap_dung(self, df: pd.DataFrame) -> pd.DataFrame:
        """Chep ten_chieu sang gioi_tinh o dong WHO co chieu la gioi tinh
        Dong WHO duoc coi la phan theo gioi neu loai_chieu bang nguon.who.loai_chieu_gioi       
        trong cau hinh (vd "SEX")
        Cac chieu khac (Total, Rural, nhom tuoi) khong bi chep. Nhan duoc chuan hoa o buoc sau
        Tham so: df: bang da xu ly thieu
        Tra ve: bang moi co gioi_tinh duoc bo sung cho cac dong WHO phan theo gioi
        Ngoai le: ThieuCotError: khi thieu cot gioi_tinh, ten_chieu hoac loai_chieu"""
        self._yeu_cau_cot(df, [COT_GIOI_TINH, COT_TEN_CHIEU, COT_LOAI_CHIEU])
        ket = df.copy()
        loai = ket[COT_LOAI_CHIEU].astype("string").str.strip()
        la_gioi = (ket[COT_GIOI_TINH].isna() & loai.eq(self._ch.loai_chieu_gioi)).fillna(False)
        la_gioi = la_gioi.astype(bool)
        ket[COT_GIOI_TINH] = ket[COT_GIOI_TINH].astype(object)
        ket.loc[la_gioi, COT_GIOI_TINH] = ket.loc[la_gioi, COT_TEN_CHIEU]
        self._ghi(len(df), len(ket),
                  f"chep {COT_TEN_CHIEU} sang {COT_GIOI_TINH} cho {int(la_gioi.sum())} dong WHO "
                  "phan theo gioi de hai nguon cung mot cot gioi tinh khi doi chieu")
        return ket
        
class BuocChuanHoaDanhMuc(BuocLamSach):
    """Thong nhat nhan danh muc (gioi tinh, nhom benh) theo quy tac trong cau hinh"""

    @staticmethod
    def tao_bang_tra(quy_tac: dict[str, str]) -> dict[str, str]:
        """Doi khoa cua bang quy tac sang chu thuong, bo khoang trang de tra khong phan biet
        Tham so: quy_tac: bang {gia_tri_goc: gia_tri_chuan} cua mot cot
        Tra ve: Bang tra moi voi khoa da casefold va strip"""
        return {str(khoa).strip().casefold(): chuan for khoa, chuan in quy_tac.items()}

    def ap_dung(self, df: pd.DataFrame) -> pd.DataFrame:
        """Doi nhan cac cot co quy tac; nhan chua co quy tac duoc giu va ghi nhat ky
        Tham so: df: bang da xu ly thieu
        Tra ve: bang moi voi cac nhan da chuan hoa"""
        ket = df.copy()
        ghi_chu = []
        for cot, quy_tac in self._ch.quy_tac_chuan_hoa.items():
            if cot not in ket.columns:
                continue
            tra = self.tao_bang_tra(quy_tac)
            da_chuan = {str(chuan).strip().casefold() for chuan in quy_tac.values()}
            duy_nhat = ket[cot].dropna().unique()
            doi = {goc: tra.get(str(goc).strip().casefold(), goc) for goc in duy_nhat}
            moi = ket[cot].map(doi)
            so_doi = int((ket[cot].notna() & (moi != ket[cot]).fillna(False)).sum())
            la_la = sorted(str(g) for g in duy_nhat
                           if str(g).strip().casefold() not in tra
                           and str(g).strip().casefold() not in da_chuan)
            ket[cot] = moi
            ghi_chu.append(f"{cot}: {so_doi} o doi nhan; {len(la_la)} nhan chua co quy tac "
                           f"(vd {la_la[:5] or 'khong co'})")
        self._ghi(len(df), len(ket),
                  "chuan hoa danh muc theo quy tac trong cau_hinh.yaml de hai nguon cung "
                  "nhan khi doi chieu: " + "; ".join(ghi_chu))
        return ket

class BuocLocMocNam(BuocLamSach):
    """Giu cac dong trong khoang nam cua cau hinh (moc_nam), loai phan con lai"""

    def ap_dung(self, df: pd.DataFrame) -> pd.DataFrame:
        """Loai dong co nam nam ngoai khoang [tu, den] cua cau_hinh.moc_nam
        Tham so: df: bang da chuan hoa danh muc, co cot nam
        Tra ve: Bang moi chi con cac nam trong khoang
        Ngoai le: ThieuCotError: khi df khong co cot nam"""
        self._yeu_cau_cot(df, [COT_NAM])
        tu, den = self._ch.moc_nam
        trong = df[COT_NAM].between(tu, den)
        ket = df.loc[trong].copy()
        self._ghi(len(df), len(ket),
                  f"giu nam {tu}-{den}; loai {int((~trong).sum())} dong ngoai khoang "
                  "(nam qua khu xa hoac nam uoc tinh tuong lai khong thuoc pham vi de tai)")
        return ket

class BuocLocChiSo(BuocLamSach):
    """Giu cac dong can cho cau hoi; chi so WHO trong chi_so_who va dong GBD theo loc_gbd"""
    def ap_dung(self, df: pd.DataFrame) -> pd.DataFrame:
        """Loai dong WHO co ma chi so khong khai bao va dong GBD khong khop dieu kien loc
        Tham so: df: bang da loc moc nam
        Tra ve: Bang moi chi con dong cua 4 chi so WHO va DALY chuan hoa tuoi (Rate) cua GBD
        Ngoai le: ThieuCotError: khi thieu cot ma_chi_so_who hoac cot dieu kien loc GBD"""
        loc_gbd = self._ch.loc_gbd_sau_nap()
        loc_who = self._ch.loc_who
        self._yeu_cau_cot(df, [COT_MA_CHI_SO_WHO, *loc_gbd, *loc_who])
        la_who = df[COT_MA_CHI_SO_WHO].notna()
        giu_who = la_who & df[COT_MA_CHI_SO_WHO].isin(self._ch.ma_chi_so_who)
        for cot, gia_tri in loc_who.items():
            giu_who &= df[cot].eq(gia_tri).fillna(False).astype(bool) 
        giu_gbd = ~la_who
        for cot, gia_tri in loc_gbd.items():
            giu_gbd &= df[cot].eq(gia_tri).fillna(False).astype(bool)
        giu = giu_who | giu_gbd
        ket = df.loc[giu].copy()
        self._ghi(len(df), len(ket),
                  f"giu {int(giu_who.sum())} dong WHO cua {len(self._ch.ma_chi_so_who)} chi so "
                  f"trong cau hinh khop {loc_who} va {int(giu_gbd.sum())} dong GBD khop {loc_gbd}; "
                  "cac chi so va nhom tuoi khac khong dung cho cau hoi")
        return ket

class BuocDoiChieuKhoa(BuocLamSach):
    """Doi chieu khoa nam giua 2 nguon, gan co nhung khong loai dong khong khop"""

    def ap_dung(self, df: pd.DataFrame) -> pd.DataFrame:
        """Them cot nam_co_o_moi_nguon: True neu nam do co so do o ca WHO va GBD
        Dong WHO la dong co gia_tri-so_who, dong GBD la dong co gia_tri_gbd
        Nam chi co o mot nguon van duoc giu (de phan tich quyet dinh), nhung bi ghi nhat ky de
        khong bo im lang khoa khong khop
        Tham so: df: bang da loc moc nam
        Tra ve: Bang moi co them cot nam_co_o_moi_nguon
        Ngoai le: ThieuCotError: khi df khong co cot nam hoac cot gia tri"""
        self._yeu_cau_cot(df, [COT_NAM, *COT_GIA_TRI])
        ket = df.copy()
        nam_theo_nguon = {cot: set(ket.loc[ket[cot].notna(), COT_NAM]) for cot in COT_GIA_TRI}
        chung = set.intersection(*nam_theo_nguon.values())
        le = sorted(set.union(*nam_theo_nguon.values()) - chung)
        ket[COT_NAM_DU_NGUON] = ket[COT_NAM].isin(chung)
        self._ghi(len(df), len(ket),
                  f"doi chieu nam giua WHO va GBD: {len(chung)} nam co o ca hai nguon; "
                  f"nam chi co o mot nguon: {le or 'khong co'}; giu dong, chi gan co")
        return ket

class BuocKiemTraDuChiSo(BuocLamSach):
    """Kiem tra bang sach con du chi so WHO bat buoc va du nhan nhom benh chuan"""
    def ap_dung(self, df: pd.DataFrame) -> pd.DataFrame:
        """Bao loi neu thieu so do cua 1 chi so WHO bat buoc hoac mot nhom benh chuan
        Tham so: df: bang da doi chieu khoa
        Tra ve: Chinh bang dau vao (chi kiem tra, khong doi du lieu)
        Ngoai le:
            ThieuCotError: khi thieu cot ma_chi_so_who, nhom_benh hoac cot gia tri
            LoiDuAn: khi thieu so do cua chi so WHO bat buoc hoac nhom benh chuan"""
        self._yeu_cau_cot(df, [COT_MA_CHI_SO_WHO, COT_NHOM_BENH, *COT_GIA_TRI])
        co_who = set(df.loc[df[COT_GIA_TRI_SO_WHO].notna(), COT_MA_CHI_SO_WHO])
        ma_bat_buoc = [self._ch.chi_so_who()[ten] for ten in self._ch.chi_so_bat_buoc]
        thieu_who = [ma for ma in ma_bat_buoc if ma not in co_who]
        nhan_chuan = set(self._ch.quy_tac_chuan_hoa.get(COT_NHOM_BENH, {}).values())
        co_benh = set(df.loc[df[COT_GIA_TRI_GBD].notna(), COT_NHOM_BENH])
        thieu_benh = sorted(nhan_chuan - co_benh)
        if thieu_who or thieu_benh:
            raise LoiDuAn(f"Thieu so do sau khi lam sach: chi so WHO {thieu_who or 'du'}, "
                          f"nhom benh {thieu_benh or 'du'}.")
        self._ghi(len(df), len(df),
                  f"du {len(ma_bat_buoc)} chi so WHO bat buoc va {len(nhan_chuan)} "
                  "nhan nhom benh chuan; khong doi du lieu")
        return df
    
class QuyTrinhLamSach:
    """Chay tuan tu danh sach BuocLamSach tren 1 bang du lieu"""

    def __init__(self, cac_buoc: Sequence[BuocLamSach], 
                 cot_bat_buoc: Sequence[str] = COT_BAT_BUOC) -> None:
        """Khoi tao quy trinh (quan he chua: nhan cac buoc qua __init__)
        Tham so: cac_buoc: cac buoc theo dung thu tu thuc thi"""
        self._cac_buoc = list(cac_buoc)
        self._cot_bat_buoc = list(cot_bat_buoc)

    @classmethod
    def tu_cau_hinh(cls, ch: CauHinh) -> QuyTrinhLamSach:
        """Dung quy trinh day du 7 buoc tu cau hinh
        Tham so: ch: doi tuong cau hinh
        Tra ve: QuyTrinhLamSach gom: loai trung, ep kieu, xu ly thieu, dong bo gioi tinh,
        chuan hoa danh muc, loc moc nam, doi chieu khoa"""
        return cls([BuocLoaiTrung(ch), BuocChuanHoaKieu(ch), BuocXuLyThieu(ch),BuocDongBoGioiTinh(ch), 
                    BuocChuanHoaDanhMuc(ch), BuocLocMocNam(ch), BuocDoiChieuKhoa(ch), BuocKiemTraDuChiSo(ch)], ch.cot_bat_buoc("lam_sach"))

    def chay(self, df: pd.DataFrame) -> pd.DataFrame:
        """Chay lan luot cac buoc tren ban sao cua df; khong sua df dau vao
        Tham so: df
        Tra ve: Bang da lam sach, giu nguyen chi so cac dong con lai
        Ngaoi le: 
            BangRongError: khi df rong, hoac mot buoc loai het moi dong
            LoiDuAn: khi chi so dong khong duy nhat, hoac thieu so do cua chi so bat buoc
            ThieuCotError: khi df thieu cot trong COT_BAT_BUOC
            CotRongError: khi cot nam, gia_tri_so_who hoac gia_tri_gbd toan thieu"""
        if df.empty:
            raise BangRongError()
        thieu = [cot for cot in self._cot_bat_buoc if cot not in df.columns]
        if thieu: 
            raise ThieuCotError(thieu)
        if not df.index.is_unique:
            raise LoiDuAn("Chi so dong cua bang dau vao khong duy nhat;"
                           "dung ignore_index=True khi xep chong cac nguon")
        logger.info("Bat dau lam sach: %d dong, %d buoc", len(df), len(self))
        ket = df.copy()
        for buoc in self:
            ket = buoc(ket)
            if ket.empty:
                logger.error("%s loai het moi dong", buoc.ten)
                raise BangRongError()
        logger.info("Xong lam sach: %d dong vao, %d dong ra", len(df), len(ket))
        return ket

    def __len__(self) -> int:
        """So buoc trong quy trinh"""
        return len(self._cac_buoc)

    def __iter__(self) -> Iterator[BuocLamSach]:
        """Duyet cac buoc theo thu tu thuc thi"""
        return iter(self._cac_buoc)

    def __repr__(self) -> str:
        """Liet ke ten cac buoc, dung khi ghi nhat ky"""
        return "QuyTrinhLamSach([" + " -> ".join(buoc.ten for buoc in self) + "])"

class DemSuaDoi:
    """Dem so o/dong da xu ly giua bang truoc va sau lam sach
    Dinh nghia, tat ca tinh tren cac dong KHONG trung:
        - ban_ghi_trung: so dong trung hoan toan voi mot dong truoc do, sau khi cat
          khoang trang va coi chuoi rong la thieu
        - gia_tri_thieu: so o thieu o cac cot do luong CUA NGUON CUA DONG: dong co
          ma_chi_so_who thi xet gia_tri_so_who, can_duoi_who, can_tren_who; dong con lai
          (GBD) xet gia_tri_gbd, can_duoi_gbd, can_tren_gbd
        - kieu_sai: so o co gia tri nhung khong doc duoc thanh nam/so, cong so o
          gia_tri_so_who thieu nhung gia_tri_chuoi_who la mot con so (duoc trich tu chuoi)
        - danh_muc_chuan_hoa: so o o cac cot co quy tac chuan hoa (gioi_tinh, nhom_benh)
          ma gia tri o `sau` khac gia tri o `truoc` (ke ca o gioi_tinh duoc suy ra tu
          ten_chieu), so sanh theo chi so dong, chi xet dong con trong `sau`"""

    def __init__(self, truoc: pd.DataFrame, sau: pd.DataFrame, ch: CauHinh) -> None:
        """Khoi tao bo dem
        Tham so:
            truoc: bang truoc lam sach (cung bang dua vao lam_sach)
            sau: bang sau lam_sach, giu nguyen chi so ding cua truoc
            ch: doi tuong cau hinh
        Ngoai le: 
            BangRongError: khi truoc rong
            ThieuCotError: khi truoc thieu cot bat buocn hoac sau thieu cot co quy tac chuan hoa
            LoiDuAn: khi chi so dong cua truoc khong duy nhat (khong the so sanh theo chi so)"""
        if truoc.empty:
            raise BangRongError()
        thieu = [cot for cot in ch.cot_bat_buoc("lam_sach") if cot not in truoc.columns]
        if thieu:
            raise ThieuCotError(thieu)
        thieu_sau = [cot for cot in ch.quy_tac_chuan_hoa if cot not in sau.columns]
        if thieu_sau:
            raise ThieuCotError(thieu_sau)
        if not truoc.index.is_unique:
            raise LoiDuAn("Chi so dong cua bang truoc khong duy nhat")
        self._truoc = truoc
        self._sau = sau
        self._ch = ch

    @staticmethod
    def dem_ban_ghi_trung(khoa: pd.DataFrame) -> int:
        """Dem so dong trung lap
        Tham so: khoa: bang da qua BuocLoaiTrung.chuan_bi_khoa
        Tra ve: So dong trung voi mot dong dung truoc no"""
        return int(khoa.duplicated().sum())

    @staticmethod
    def dem_gia_tri_thieu(khoa_duy_nhat: pd.DataFrame,
                          nhom_who: Sequence[str] = NHOM_COT_WHO,
                          nhom_gbd: Sequence[str] = NHOM_COT_GBD) -> int:
        """Dem o thieu o cac cot do luong cua nguon cua tung dong
        Tham so: khoa_duy_nhat: bang chuan bi, khong con dong trung
        Tra ve: Tong so o thieu (cot nao khong co trong bang thi bo qua)"""
        if COT_MA_CHI_SO_WHO in khoa_duy_nhat.columns:
            la_who = khoa_duy_nhat[COT_MA_CHI_SO_WHO].notna()
        else:
            la_who = pd.Series(False, index=khoa_duy_nhat.index)
        tong = 0
        for nhom, mat_na in ((nhom_who, la_who), (nhom_gbd, ~la_who)):
            cot = [c for c in nhom if c in khoa_duy_nhat.columns]
            tong += int(khoa_duy_nhat.loc[mat_na, cot].isna().sum().sum())
        return tong

    @staticmethod
    def dem_kieu_sai(khoa_duy_nhat: pd.DataFrame,
                     kieu_dich: dict[str, str] = KIEU_DICH) -> int:
        """Dem o sai kieu, dung chinh ham chuyen cua BuocChuanHoaKieu
        Tham so: khoa_duy_nhat: bang chuan bi, khong con dong trung
        Tra ve: Tong so o khong chuyen duoc sang kieu dich, cong so o so duoc trich tu chuoi"""
        tong = 0
        for cot, kieu in kieu_dich.items():
            if cot in khoa_duy_nhat.columns:
                goc = khoa_duy_nhat[cot]
                moi = BuocChuanHoaKieu.chuyen_cot(goc, kieu)
                tong += BuocChuanHoaKieu.dem_o_sai(goc, moi)
                if cot == COT_GIA_TRI_SO_WHO and COT_GIA_TRI_CHUOI_WHO in khoa_duy_nhat.columns:
                    cuu = BuocChuanHoaKieu.trich_tu_chuoi(moi, khoa_duy_nhat[COT_GIA_TRI_CHUOI_WHO])
                    tong += int(cuu.notna().sum())
        return tong

    @staticmethod
    def dem_danh_muc_chuan_hoa(truoc_duy_nhat: pd.DataFrame, sau: pd.DataFrame, cac_cot: Iterable[str]) -> int:
        """Dem o danh muc bi doi hoac duoc suy ra sau chuan hoa, so sanh theo chi so dong
        Tham so:
            truoc_duy_nhat: bang truoc (gia tri goc), khong con dong trung
            sau: bang sau lam sach
            cac_cot: ten cac cot co quy tac chuan hoa
        Tra ve: So o co gia tri o `sau` khac gia tri o `truoc`, tren cac dong con trong `sau`"""
        chung = truoc_duy_nhat.index.intersection(sau.index)
        tong = 0
        for cot in cac_cot:
            if cot in truoc_duy_nhat.columns and cot in sau.columns:
                goc = truoc_duy_nhat.loc[chung, cot]
                moi = sau.loc[chung, cot]
                khac = (goc != moi).fillna(True).astype(bool)
                tong += int((moi.notna() & khac).sum())
        return tong

    def thong_ke(self) -> dict[str, int]:
        """Tinh bon so thong ke lam sach
        Tra ve: Tu dien dung bon khoa gia_tri_thieu, ban_ghi_trung, kieu_sai, danh_muc_chuan_hoa; moi gia tri la int"""
        khoa = BuocLoaiTrung.chuan_bi_khoa(self._truoc)
        la_trung = khoa.duplicated()
        khoa_dn = khoa.loc[~la_trung]
        truoc_dn = self._truoc.loc[~la_trung]
        return {
            "gia_tri_thieu": self.dem_gia_tri_thieu(khoa_dn, self._ch.cot_bat_buoc("so_who"), self._ch.cot_bat_buoc("so_gbd")),
            "ban_ghi_trung": self.dem_ban_ghi_trung(khoa),
            "kieu_sai": self.dem_kieu_sai(khoa_dn, kieu_dich_tu_cau_hinh(self._ch)),
            "danh_muc_chuan_hoa": self.dem_danh_muc_chuan_hoa(
                truoc_dn, self._sau, list(self._ch.quy_tac_chuan_hoa)),
        }

def cau_hinh_mac_dinh() -> CauHinh:
    """Doc cau hinh mac dinh cho cac ham vo cong khai
    Dung tep trong bien moi truong CAU_HINH_YAML (de kiem thu),
    neu khong thi dung cau_hinh.yaml o thu muc
    Tra ve: Doi tuong CauHinh da kiem tra
    Ngoai le: CauHinhError: khi khong doc duoc hoac noi dung cau hinh khong hop le"""
    duong_dan = os.environ.get("CAU_HINH_YAML")
    return CauHinh.tu_tep(duong_dan) if duong_dan else CauHinh.mac_dinh()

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