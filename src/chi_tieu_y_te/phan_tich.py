"""Phan tich chi y te cong, tuoi tho va ganh nang benh tat (DALY) cua Viet Nam.

Tra loi cau hoi: o nhung nam tuoi tho tang cham du chi y te cong
binh quan dau nguoi tang, ganh nang benh tat co giam cham tuong ung hay khong,
va moi nhom benh dong gop bao nhieu vao su thay doi do o nam va nu."""
from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import (
    BangRongError,
    CotRongError,
    LoiDuAn,
    ThieuCotError,
)

logger = logging.getLogger(__name__)

CAC_THONG_KE_MO_TA = {
    "mean": "trung_binh",
    "median": "trung_vi",
    "std": "do_lech_chuan",
    "min": "nho_nhat",
    "max": "lon_nhat",
}

def _yeu_cau_cot(df: pd.DataFrame, cac_cot: list[str]) -> None:
    thieu = [cot for cot in cac_cot if cot not in df.columns]
    if thieu:
        raise ThieuCotError(thieu)

class ChuanBiPhanTich:
    """Chon chi so nghien cuu va ghep bang trong bo nho."""

    def __init__(self, cau_hinh: CauHinh) -> None:
        """Nhan cau hinh da kiem tra."""
        self._ch = cau_hinh

    def _loc(self, df: pd.DataFrame, dieu_kien: dict[str, str]) -> pd.DataFrame:
        _yeu_cau_cot(df, list(dieu_kien))
        giu = pd.Series(True, index=df.index)
        for cot, gia_tri in dieu_kien.items():
            giu &= (
                df[cot].astype("string").str.strip()
                .eq(str(gia_tri)).fillna(False)
            )
        return df.loc[giu].copy()

    def _ghep(
        self,
        trai: pd.DataFrame,
        phai: pd.DataFrame,
        khoa: list[str],
        ten: str,
    ) -> pd.DataFrame:
        if phai.duplicated(khoa).any() or phai[khoa].isna().any().any():
            raise LoiDuAn(f"Bang {ten} co khoa thieu hoac trung.", cot=khoa)

        khoa_trai = set(trai[khoa].itertuples(index=False, name=None))
        khoa_phai = set(phai[khoa].itertuples(index=False, name=None))

        logger.info(
            "[ghep %s] chi o GBD=%d; chi o nguon=%d",
            ten, len(khoa_trai - khoa_phai), len(khoa_phai - khoa_trai),
        )

        trung = (set(trai.columns) & set(phai.columns)) - set(khoa)
        if trung:
            raise LoiDuAn("Cot trung khi ghep.", cot=sorted(trung))

        return trai.merge(
            phai, on=khoa, how="left", validate="many_to_one"
        )

    def tao(self, df: pd.DataFrame) -> pd.DataFrame:
        """Chon va ghep bang nghien cuu, khong ghi tep.
        Tham so:
            df: bang sach day du co nguon, hoac bang rong da chuan bi.
        Tra ve:
            Bang rong theo nam, gioi tinh va nhom benh.
        Ngoai le:
            LoiDuAn: khi nguon, chi so hoac khoa khong hop le.
        """
        if not isinstance(df, pd.DataFrame):
            raise LoiDuAn("Dau vao phai la DataFrame.")
        if df.empty:
            raise BangRongError()
        if "nguon" not in df.columns:
            return df.copy(deep=True)

        _yeu_cau_cot(df, ["nguon", "nam"])
        dau, cuoi = self._ch.khoang_nam
        nam = pd.to_numeric(df["nam"], errors="coerce")

        giu = (
            nam.between(dau, cuoi)
            & nam.mod(1).eq(0)
            & ~nam.isin(self._ch.tham_so("nam_loai_tru"))
        ).fillna(False)

        trong_nam = df.loc[giu].copy()
        trong_nam["nam"] = nam.loc[giu].astype("int64")

        gbd = trong_nam.loc[trong_nam["nguon"].eq("gbd")].copy()
        who = trong_nam.loc[trong_nam["nguon"].eq("who")].copy()
        if gbd.empty or who.empty:
            raise LoiDuAn("Khong co du GBD va WHO trong pham vi nghien cuu.")

        gbd = self._loc(gbd, self._ch.loc_gbd())
        nhom_hop_le = set(self._ch.chuan_hoa_danh_muc("nhom_benh").values())
        gioi_hop_le = set(self._ch.chuan_hoa_danh_muc("gioi_tinh").values())

        gbd = gbd.loc[
            gbd["nhom_benh"].isin(nhom_hop_le)
            & gbd["gioi_tinh"].isin(gioi_hop_le)
        ].copy()

        khoa = ["nam", "gioi_tinh", "nhom_benh"]
        _yeu_cau_cot(gbd, khoa + ["gia_tri_gbd"])
        gbd = gbd[khoa + ["gia_tri_gbd"]].drop_duplicates()
        gbd = gbd.dropna(subset=khoa + ["gia_tri_gbd"])
        gbd = gbd.rename(columns={"gia_tri_gbd": "daly_chuan_hoa_tuoi"})

        if gbd.empty:
            raise BangRongError()
        if gbd.duplicated(khoa).any():
            raise LoiDuAn("GBD trung khoa nhung khac gia tri.", cot=khoa)

        nguon_who = self._ch.nguon("who")
        who = self._loc(who, nguon_who.get("loc", {}))
        anh_xa = self._ch.chi_so_who()
        who = who.loc[who["ma_chi_so_who"].isin(anh_xa.values())].copy()

        ket = gbd
        theo_nam = set(nguon_who["chi_so_theo_nam"])

        for ten, ma in anh_xa.items():
            nhom = who.loc[who["ma_chi_so_who"].eq(ma)].copy()
            if nhom.empty:
                if ten in nguon_who["chi_so_bat_buoc"]:
                    raise LoiDuAn(f"Thieu chi so WHO bat buoc: {ten}.")
                continue

            if ten in theo_nam:
                loai = nhom["loai_chieu"].astype("string")
                ma_chieu = nhom["ma_chieu"].astype("string")
                khong_chieu = (
                    loai.fillna("").eq("") & ma_chieu.fillna("").eq("")
                )
                la_chung = (
                    loai.eq(nguon_who["loai_chieu_gioi"]).fillna(False)
                    & nhom["gioi_tinh"]
                    .eq(nguon_who["gioi_tinh_chung"]).fillna(False)
                )
                if not (khong_chieu | la_chung).all():
                    raise LoiDuAn(f"Chi so {ten} co chieu chua duoc ho tro.")
                khoa_who = ["nam"]
            else:
                khoa_who = ["nam", "gioi_tinh"]
                hop_le = (
                    nhom["loai_chieu"].eq(nguon_who["loai_chieu_gioi"])
                    & nhom["gioi_tinh"].isin(gioi_hop_le)
                ).fillna(False)
                if not hop_le.all():
                    raise LoiDuAn(f"Chi so {ten} co gioi tinh khong hop le.")

            bang = (
                nhom[khoa_who + ["gia_tri_so_who"]]
                .drop_duplicates()
                .rename(columns={"gia_tri_so_who": ten})
            )
            ket = self._ghep(ket, bang, khoa_who, ten)

        if "chi_so_gia" in trong_nam.columns:
            gia = trong_nam.loc[
                trong_nam["nguon"].eq("chi_so_gia"),
                ["nam", "chi_so_gia"],
            ].drop_duplicates()
            if not gia.empty:
                ket = self._ghep(ket, gia, ["nam"], "chi_so_gia")

        logger.info(
            "[chuan-bi-phan-tich] bang sach=%d; bang nghien cuu=%d",
            len(df), len(ket),
        )
        return ket.reset_index(drop=True)

@dataclass(frozen=True)
class ThamSoPhanTich:
    """Tham so cua khau phan tich, dung tu cac muc trong cau_hinh.yaml"""
    cot_nam: str
    cot_gioi_tinh: str
    cot_nhom_benh: str
    cot_tuoi_tho: str
    cot_chi_cong: str
    cot_daly: str
    cot_chi_so_gia: str | None
    nam_goc_gia: int | None
    nhom_benh_tong: str
    gioi_tinh: tuple[str, ...]
    nam_loai_tru: tuple[int, ...]
    cac_giai_doan: tuple[tuple[int, int], ...]
    phan_vi_tang_it: float
    phan_vi_giam_it: float
    sai_so_mau_so: float
    so_chu_so_lam_tron: int
    don_vi_chi: str
    don_vi_daly: str
    dpi_hinh: int

    @staticmethod
    def chia_giai_doan(dau: int, cuoi: int, do_dai: int) -> tuple[tuple[int, int], ...]:
        """Chia [dau, cuoi] thanh cac giai doan do_dai nam, giai doan cuoi co the ngan hon."""
        return tuple((d, min(d + do_dai - 1, cuoi)) for d in range(dau, cuoi + 1, do_dai))

    @classmethod
    def tu_cau_hinh(cls, cau_hinh: CauHinh) -> "ThamSoPhanTich":
        """Dung tham so tu doi tuong cau hinh
        Tham so: 
            cau_hinh: doi tuong CauHinh da duoc kiem tra
        Tra ve:
            Doi tuong ThamSoPhanTich bat bien
        Ngoai le:
            CauHinhError: khi cau hinh thieu khoa can cho phan tich
        """
        dau, cuoi = cau_hinh.khoang_nam
        return cls(
            cot_nam="nam",
            cot_gioi_tinh="gioi_tinh",
            cot_nhom_benh="nhom_benh",
            cot_tuoi_tho="tuoi_tho",
            cot_chi_cong="chi_y_te_cong_binh_quan_usd",
            cot_daly="daly_chuan_hoa_tuoi",
            cot_chi_so_gia="chi_so_gia" if cau_hinh.tham_so("dieu_chinh_gia") else None,
            nam_goc_gia=cau_hinh.tham_so("nam_goc_gia"),
            nhom_benh_tong=cau_hinh.tham_so("nhom_benh_tong"),
            gioi_tinh=tuple(cau_hinh.tham_so("gioi_tinh_ve")),
            nam_loai_tru=tuple(cau_hinh.tham_so("nam_loai_tru") or ()),
            cac_giai_doan=cls.chia_giai_doan(dau, cuoi,
                                             cau_hinh.tham_so("so_nam_moi_giai_doan")),
            phan_vi_tang_it=cau_hinh.tham_so("phan_vi_tang_it"),
            phan_vi_giam_it=cau_hinh.tham_so("phan_vi_giam_it"),
            sai_so_mau_so=float(cau_hinh.tham_so("sai_so_mau_so")),
            so_chu_so_lam_tron=cau_hinh.tham_so("so_chu_so_lam_tron"),
            don_vi_chi=cau_hinh.nhan_bieu_do("don_vi_chi_y_te"),
            don_vi_daly=cau_hinh.nhan_bieu_do("don_vi_daly"),
            dpi_hinh=cau_hinh.dpi,
        )

    @property
    def cot_so_lieu(self) -> list[str]:
        """Danh sach cot so lieu dung de tong hop mo ta"""
        return [self.cot_tuoi_tho, self.cot_chi_cong, self.cot_daly]

class TaoBangPhanTich:
    """Chon chi so can dung tu bang sach dang dai va ghep GBD voi WHO thanh bang rong"""

    def __init__(self, cau_hinh: CauHinh, tham_so: ThamSoPhanTich) -> None:
        """Tham so:
            cau_hinh: cau hinh (loc_gbd, chi_so_who, cot.bieu_do)
            tham_so: tham so phan tich (ten cot)
        """
        self._ch = cau_hinh
        self._ts = tham_so

    def tao(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tra ve bang rong, moi dong la (nam, gioi_tinh, nhom_benh)
        Bang da rong (co san cot DALY) thi tra ve ban sao

        Moi chi so WHO thanh mot nhom cot: ten bien (tu chi_so_who) + hau to cua tung cot
        gia tri (nguon.who.hau_to), vd tuoi_tho, tuoi_tho_can_duoi_who. Chi so trong
        nguon.who.chi_so_theo_nam duoc ghep theo nam, cac chi so con lai theo (nam, gioi_tinh).

        Ngoai le:
            ThieuCotError: khi bang dai thieu cot can de ghep, hoac bang ket qua thieu
                cot trong cot.phan_tich.            
            BangRongError: khi sau khi loc khong con dong GBD nao
        """
        ts = self._ts
        if ts.cot_daly in df.columns:
            return df.copy()
        loc = self._ch.loc_gbd_sau_nap()
        hau_to = {c: h for c, h in self._ch.hau_to_who.items() if c in df.columns}
        can = [ts.cot_nam, ts.cot_gioi_tinh, ts.cot_nhom_benh, "gia_tri_gbd",
               "ma_chi_so_who", "gia_tri_so_who", *loc]
        thieu = [c for c in can if c not in df.columns]
        if thieu:
            raise ThieuCotError(thieu)
        gbd = df[df["gia_tri_gbd"].notna()]
        for cot, gia_tri in loc.items():
            gbd = gbd[gbd[cot] == gia_tri]
        if gbd.empty:
            raise BangRongError()
        gbd = (gbd[[ts.cot_nam, ts.cot_gioi_tinh, ts.cot_nhom_benh, "gia_tri_gbd"]]
               .rename(columns={"gia_tri_gbd": ts.cot_daly}))
        chi_so = self._ch.chi_so_who()
        theo_nam = set(self._ch.chi_so_theo_nam)
        rong = gbd
        for ten, ma in chi_so.items():
            dong = df[(df["ma_chi_so_who"] == ma) & df["gia_tri_so_who"].notna()]
            khoa = [ts.cot_nam] if ten in theo_nam else [ts.cot_nam, ts.cot_gioi_tinh]
            dong = dong.dropna(subset=khoa)
            bang = (dong.groupby(khoa)[list(hau_to)].first()
                    .rename(columns={c: f"{ten}{h}" for c, h in hau_to.items()}))
            rong = rong.merge(bang.reset_index(), on=khoa, how="left", validate="many_to_one")
        thieu_ra = [c for c in self._ch.cot_bat_buoc("phan_tich") if c not in rong.columns]
        if thieu_ra:
            raise ThieuCotError(thieu_ra)
        khong_khop = int(rong[ts.cot_tuoi_tho].isna().sum())
        logger.info("TaoBangPhanTich | vao=%d ra=%d | %d dong GBD khong ghep duoc tuoi tho",
                    len(df), len(rong), khong_khop)
        return rong

class PhanTichChiYTe:
    """Tinh sai phan theo nam, danh dau nam tuoi tang it va phan ra dong gop cua cac nhom benh"""
    def __init__(self, df: pd.DataFrame, tham_so: ThamSoPhanTich) -> None:
        """Khoi tao tren bang sach, khong sua bang goc
        Tham so:
            df: bang du lieu da lam sach, moi dong la mot to hop nam - gioi_tinh - nhom_benh
            tham_so: ThamSoPhanTich (quan he chua: lop nay dung doi tuong do)
        Ngoai le:
            BangRongError: khi df khong co dong nao
            ThieuCotError: khi thieu mot cot bat buoc
            CotRongError: khi mot cot du lieu toan gia tri thieu
        """
        self._tham_so = tham_so
        self._kiem_tra(df)
        self._df = df.copy()

    @classmethod
    def tu_cau_hinh(cls, df: pd.DataFrame, 
                        cau_hinh: CauHinh | None = None) -> "PhanTichChiYTe":
        """Tao doi tuong tu bang sach (dang dai hoac rong) va cau hinh hien hanh
            Tham so:
                df: bang du lieu da lam sach
                cau_hinh: cau hinh; None thi dung CauHinh.mac_dinh()
            Tra ve:
                Doi tuong PhanTichChiYTe san sang phan tich
            Ngoai le:
                CauHinhError: khi cau hinh khong hop le
                BangRongError, ThieuCotError, CotRongError: nhu ``__init__``
        """
        ch = cau_hinh if cau_hinh is not None else CauHinh.mac_dinh()
        tham_so = ThamSoPhanTich.tu_cau_hinh(ch)
        return cls(TaoBangPhanTich(ch, tham_so).tao(df), tham_so)

    @property
    def tham_so(self) -> ThamSoPhanTich:
        """Tham so phan tich dang dung (chi doc)"""
        return self._tham_so

    def __repr__(self) -> str:
        """Tom tat so dong, gioi tinh phan tich va phan vi nguong"""
        ts = self._tham_so
        return (f"PhanTichChiYTe(so_dong={len(self._df)}, gioi_tinh={list(ts.gioi_tinh)}, "
                f"phan_vi=({ts.phan_vi_tang_it}, {ts.phan_vi_giam_it}))")

    def __len__(self) -> int:
        """So dong bang du lieu dang phan tich"""
        return len(self._df)

    @property
    def cac_cot(self) -> list[str]:
        """Ten cac cot cua bang phan tich dang rong."""
        return list(self._df.columns)

    @property
    def cac_nhom_benh(self) -> list[str]:
        """Cac nhom benh thanh phan (khong gom tu tong), sap xep theo ten"""
        ts = self._tham_so
        nhom = self._df[ts.cot_nhom_benh].dropna().unique().tolist()
        return sorted(n for n in nhom if n != ts.nhom_benh_tong)

    @staticmethod
    def _khoa(*phan: object) -> str:
        """Ghep cac phan thanh mot khoa chu thuong, noi bang gach duoi"""
        return "_".join(str(p).strip().lower().replace(" ","_") for p in phan)
    
    def _lam_tron(self, so:float) -> float|None:
        """Lam tron theo cau hinh; tra None neu là NaN de ghi duoc vao JSON"""
        return None if pd.isna(so) else round(float(so), self._tham_so.so_chu_so_lam_tron)        

    def _kiem_tra(self, df: pd.DataFrame) -> None:
        """Kiem tra tinh hop le cua du lieu dau vao"""
        ts = self._tham_so
        can_co = [ts.cot_nam, ts.cot_gioi_tinh, ts.cot_nhom_benh,
                  ts.cot_tuoi_tho, ts.cot_chi_cong, ts.cot_daly]
        if ts.cot_chi_so_gia:
            can_co.append(ts.cot_chi_so_gia)
        thieu = [c for c in can_co if c not in df.columns]
        if thieu:
            raise ThieuCotError(thieu)
        if df.empty:
            raise BangRongError()
        for cot in ts.cot_so_lieu:
            if df[cot].isna().all():
                raise CotRongError(cot)
        if not (df[ts.cot_nhom_benh] == ts.nhom_benh_tong).any():
            raise LoiDuAn(f"Bang khong co dong nao cua nhom tong '{ts.nhom_benh_tong}'.")

    def _gan_giai_doan(self, nam: pd.Series) -> pd.Series:
        """Gan nhan giai doan ``dau-cuoi`` theo cac moc trong cau hinh; ngoai moc la NaN."""
        nhan = pd.Series(np.nan, index=nam.index, dtype="object")
        for dau, cuoi in self._tham_so.cac_giai_doan:
            nhan[(nam >= dau) & (nam <= cuoi)] = f"{dau}-{cuoi}"
        return nhan
    
    def _thay_doi_lien_nam(self, chuoi: pd.DataFrame, cot: str) -> pd.Series:
        """Nam sau tru nam truoc theo gioi tinh; NaN neu hai nam khong lien tiep"""
        ts = self._tham_so
        nhom = chuoi.groupby(ts.cot_gioi_tinh)
        return nhom[cot].diff().where(nhom[ts.cot_nam].diff() == 1)

    def _daly_tat_ca(self, df: pd.DataFrame) -> pd.Series:
        """DALY tat ca nguyen nhan theo (nam, gioi_tinh): 
                dung dong nhom neu co, neu khong thi cong 3 nhom"""
        ts = self._tham_so
        tong = df[df[ts.cot_nhom_benh] == ts.nhom_benh_tong]
        daly = tong.groupby([ts.cot_nam, ts.cot_gioi_tinh])[ts.cot_daly].mean()
        return daly.rename("daly_tat_ca")

    def tinh_thay_doi(self) -> pd.DataFrame:
        """Tinh chuoi theo nam va thay doi lien nam cua tuoi tho, chi y te cong thuc, DALY.

        Tra ve:
            Bang moi, moi dong la mot cap (nam, gioi_tinh), gom tuoi_tho,
            chi_y_te_cong_thuc, daly_chuan_hoa_tuoi_tat_ca, thay_doi_tuoi_tho,
            thay_doi_chi_y_te_cong_thuc, ty_le_thay_doi_chi_y_te_cong_thuc,
            thay_doi_daly_chuan_hoa.

        Ngoai le:
            LoiDuAn: khi khong tim thay chi so gia cua nam goc.
        """
        ts = self._tham_so
        df = self._df[self._df[ts.cot_gioi_tinh].isin(ts.gioi_tinh)
                      & ~self._df[ts.cot_nam].isin(ts.nam_loai_tru)]
        khoa = [ts.cot_nam, ts.cot_gioi_tinh]
        cot_chung = [ts.cot_tuoi_tho, ts.cot_chi_cong]
        if ts.cot_chi_so_gia:
            cot_chung.append(ts.cot_chi_so_gia)
        chuoi = df.groupby(khoa)[cot_chung].mean().join(self._daly_tat_ca(df)).reset_index()
        if ts.cot_chi_so_gia:
            goc = chuoi.loc[chuoi[ts.cot_nam] == ts.nam_goc_gia, ts.cot_chi_so_gia].mean()
            if pd.isna(goc):
                raise LoiDuAn(f"Khong co chi so gia cua nam goc {ts.nam_goc_gia}")
            chuoi["chi_y_te_cong_thuc"] = chuoi[ts.cot_chi_cong] / chuoi[ts.cot_chi_so_gia] * goc
        else:
            chuoi["chi_y_te_cong_thuc"] = chuoi[ts.cot_chi_cong]
        chuoi = chuoi.rename(columns={ts.cot_tuoi_tho: "tuoi_tho",
                                      "daly_tat_ca": "daly_chuan_hoa_tuoi_tat_ca"})
        chuoi = chuoi.sort_values([ts.cot_gioi_tinh, ts.cot_nam]).reset_index(drop=True)
        chuoi["thay_doi_tuoi_tho"] = self._thay_doi_lien_nam(chuoi, "tuoi_tho")
        chuoi["thay_doi_chi_y_te_cong_thuc"] = self._thay_doi_lien_nam(chuoi, "chi_y_te_cong_thuc")
        chi_nam_truoc = chuoi.groupby(ts.cot_gioi_tinh)["chi_y_te_cong_thuc"].shift(1)
        chuoi["ty_le_thay_doi_chi_y_te_cong_thuc"] = (
            chuoi["thay_doi_chi_y_te_cong_thuc"] / chi_nam_truoc)
        chuoi["thay_doi_daly_chuan_hoa"] = self._thay_doi_lien_nam(
            chuoi, "daly_chuan_hoa_tuoi_tat_ca")
        return chuoi[[ts.cot_nam, ts.cot_gioi_tinh, "tuoi_tho", "chi_y_te_cong_thuc",
                      "daly_chuan_hoa_tuoi_tat_ca", "thay_doi_tuoi_tho",
                      "thay_doi_chi_y_te_cong_thuc", "ty_le_thay_doi_chi_y_te_cong_thuc",
                      "thay_doi_daly_chuan_hoa"]]

    def danh_dau_nam_tang_it(self, thay_doi: pd.DataFrame) -> pd.DataFrame:
        """Danh dau nam tuoi tho tang it, DALY giam it va nam xay ra dong thoi ca hai.

        Quy tac (lay phan vi tu cau hinh, tinh rieng tung gioi tinh):
            - tuoi_tho_tang_it: thay_doi_tuoi_tho <= phan vi "phan_vi_tuoi_tho_tang_it"
            - chi_tang: thay_doi_chi_y_te_cong_thuc > 0
            - tang_cham_du_chi_tang: tuoi_tho_tang_it va chi_tang (cau hoi P3)
            - daly_giam_it: muc giam DALY (= - thay_doi_daly_chuan_hoa) <= phan vi
                "phan_vi_daly_giam_it"; nam DALY tang cung la giam it
                "nguong_daly_giam_it" la nguong tren muc giam DALY
            - co_dong_thoi: tang_cham_du_chi_tang va daly_giam_it (cau hoi P4)
 
        Tham so:
            thay_doi: bang tra ve tu tinh_thay_doi.

        Tra ve:
            Ban sao bang them cot nguong_tuoi_tho_tang_it, tuoi_tho_tang_it,
            nguong_daly_giam_it, daly_giam_it, co_dong_thoi, giai_doan.

        Ngoai le:
            ThieuCotError: khi bang khong co cot thay doi can thiet.
        """        
        ts = self._tham_so
        can = [ts.cot_gioi_tinh, ts.cot_nam, "thay_doi_tuoi_tho", "thay_doi_daly_chuan_hoa", "thay_doi_chi_y_te_cong_thuc"]
        thieu = [c for c in can if c not in thay_doi.columns]
        if thieu:
            raise ThieuCotError(thieu)
        kq = thay_doi.copy()
        muc_giam = -kq["thay_doi_daly_chuan_hoa"]
        theo_gioi = kq.groupby(ts.cot_gioi_tinh)
        kq["nguong_tuoi_tho_tang_it"] = theo_gioi["thay_doi_tuoi_tho"].transform(
            lambda s: s.quantile(ts.phan_vi_tang_it))
        kq["nguong_daly_giam_it"] = muc_giam.groupby(kq[ts.cot_gioi_tinh]).transform(
            lambda s: s.quantile(ts.phan_vi_giam_it))
        kq["tuoi_tho_tang_it"] = kq["thay_doi_tuoi_tho"] <= kq["nguong_tuoi_tho_tang_it"]
        kq["daly_giam_it"] = muc_giam <= kq["nguong_daly_giam_it"]
        kq["chi_tang"] = kq["thay_doi_chi_y_te_cong_thuc"] > 0
        kq["tang_cham_du_chi_tang"] = kq["tuoi_tho_tang_it"] & kq["chi_tang"]
        kq["co_dong_thoi"] = kq["tang_cham_du_chi_tang"] & kq["daly_giam_it"]
        kq["giai_doan"] = self._gan_giai_doan(kq[ts.cot_nam])
        return kq

    def so_sanh_ganh_nang(self, bang_da_danh_dau: pd.DataFrame) -> pd.DataFrame:
        """Trong cac nam tuoi tho tang cham du chi tang, DALY co giam cham khong (cau hoi P4).
        Chi xet cac nam co du ba thay doi (tuoi tho, chi, DALY).
        Tham so:
            bang_da_danh_dau: bang tra ve tu danh_dau_nam_tang_it.
        Tra ve:
            Bang moi, moi dong la mot gioi tinh: so_nam_tang_cham, so_nam_co_dong_thoi,
            ty_le_dong_thoi (= co_dong_thoi / tang_cham, NaN neu khong co nam nao),
            ty_le_daly_giam_it_nam_con_lai, thay_doi_daly_tb_nam_tang_cham,
            thay_doi_daly_tb_nam_con_lai va tuong_quan giua thay doi tuoi tho voi thay doi DALY.
        """
        ts = self._tham_so
        cot_can = ["thay_doi_tuoi_tho", "thay_doi_daly_chuan_hoa", "thay_doi_chi_y_te_cong_thuc"]
        dong = []
        for gioi, nhom in bang_da_danh_dau.groupby(ts.cot_gioi_tinh):
            hop_le = nhom.dropna(subset=cot_can)
            tang_cham = hop_le[hop_le["tang_cham_du_chi_tang"]]
            con_lai = hop_le[~hop_le["tang_cham_du_chi_tang"]]
            so_tang_cham = len(tang_cham)
            so_dong_thoi = int(hop_le["co_dong_thoi"].sum())
            dong.append({
                ts.cot_gioi_tinh: gioi,
                "so_nam_tang_cham": so_tang_cham,
                "so_nam_co_dong_thoi": so_dong_thoi,
                "ty_le_dong_thoi": so_dong_thoi / so_tang_cham if so_tang_cham else np.nan,
                "ty_le_daly_giam_it_nam_con_lai": con_lai["daly_giam_it"].mean(),
                "thay_doi_daly_tb_nam_tang_cham": tang_cham["thay_doi_daly_chuan_hoa"].mean(),
                "thay_doi_daly_tb_nam_con_lai": con_lai["thay_doi_daly_chuan_hoa"].mean(),
                "tuong_quan": hop_le["thay_doi_tuoi_tho"].corr(hop_le["thay_doi_daly_chuan_hoa"]),
            })
        return pd.DataFrame(dong)

    def dong_gop_nhom_benh(self, bang_da_danh_dau: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
        """Phan ra nhom thay doi DALY tat ca thanh dong gop cua tung nhom benh.
        Cong thay_doi DALY cua nhom qua cac nam trong moi tap(gioi_tinh + cot "theo"),
        roi chia cho tong thay doi cua ca tap do de ra ty le dong gop
            Tham so:
                bang_da_danh_dau: bang tra ve tu danh_dau_nam_tang_it
                theo: cot chua them tap nam, vd tuoi_tho_tang_it hoac giai_doan; danh sach rong la ca giai doan
            Tra ve: 
                Bang moi gom gioi_tinh, cac cot "theo", nhom_benh, so_nam, dong_gop_nhom_benh,
                    ty_le_dong_gop_nhom_benh (NaN khi mau so gan 0 theo sai_so_mau_so).
            Ngoai le:
                ThieuCotError: khi ten cot trong 'theo' khong co trong bang_da_danh_dau
        """
        ts = self._tham_so
        thieu = [c for c in theo if c not in bang_da_danh_dau.columns]  
        if thieu:
            raise ThieuCotError(thieu)
        df = self._df[self._df[ts.cot_gioi_tinh].isin(ts.gioi_tinh)
                      & ~self._df[ts.cot_nam].isin(ts.nam_loai_tru)
                      & (self._df[ts.cot_nhom_benh] != ts.nhom_benh_tong)] 
        rong = df.pivot_table(index=[ts.cot_gioi_tinh, ts.cot_nam], columns=ts.cot_nhom_benh,
                              values=ts.cot_daly, aggfunc="mean").sort_index()
        nam = rong.index.get_level_values(1).to_series(index=rong.index)
        thay = rong.groupby(level=0).diff().where(nam.groupby(level=0).diff() == 1)
        dau = bang_da_danh_dau.set_index([ts.cot_gioi_tinh, ts.cot_nam])
        thay = thay.loc[thay.index.isin(dau.index)]
        for cot in theo:
            thay[cot] = dau[cot].reindex(thay.index)
        dai = thay.melt(id_vars=theo, value_vars=self.cac_nhom_benh, var_name=ts.cot_nhom_benh,
                        value_name="d", ignore_index=False).reset_index()
        dai = dai.dropna(subset=["d"] + theo)
        tap = [ts.cot_gioi_tinh] + theo
        bang = (
            dai.groupby(tap + [ts.cot_nhom_benh])
            .agg(so_nam=("d", "size"), dong_gop_nhom_benh=("d", "sum"))
            .reset_index()
        )
        mau = bang.groupby(tap)["dong_gop_nhom_benh"].transform("sum")
        bang["ty_le_dong_gop_nhom_benh"] = np.where(
            mau.abs() > ts.sai_so_mau_so, bang["dong_gop_nhom_benh"] / mau, np.nan)
        return bang

    def tong_quan_ca_giai_doan(self, thay_doi: pd.DataFrame) -> pd.DataFrame:
        """Tom tat nam dau - nam cuoi: tuoi tho, chi y te cong thuc va DALY tat ca.
            Tham so: 
                thay_doi: bang tra ve tu tinh_thay_doi
            Tra ve:
                Bang moi, moi dong la mot gioi tinh: nam_dau, nam_cuoi,
                    tuoi_tho_dau, tuoi_tho_cuoi, he_so_chi_y_te_cong_thuc(cuoi / dau),
                    daly_dau, daly_cuoi.
        """
        ts = self._tham_so
        dong = []
        for gioi, nhom in thay_doi.groupby(ts.cot_gioi_tinh):
            nhom = nhom.sort_values(ts.cot_nam)
            dau, cuoi = nhom.iloc[0], nhom.iloc[-1]
            dong.append({
                ts.cot_gioi_tinh: gioi, "nam_dau": int(dau[ts.cot_nam]),
                "nam_cuoi": int(cuoi[ts.cot_nam]),
                "tuoi_tho_dau": dau["tuoi_tho"], "tuoi_tho_cuoi": cuoi["tuoi_tho"],
                "he_so_chi_y_te_cong_thuc": cuoi["chi_y_te_cong_thuc"] / dau["chi_y_te_cong_thuc"],
                "daly_dau": dau["daly_chuan_hoa_tuoi_tat_ca"],
                "daly_cuoi": cuoi["daly_chuan_hoa_tuoi_tat_ca"],
            })
        return pd.DataFrame(dong)


    def tong_hop(self, theo: list[str]) -> pd.DataFrame:
        """Tong hop so lieu theo cac cot duoc chi dinh.

        Tham so:
            theo: danh sach ten cot dung de nhom.

        Tra ve:
            Bang moi, moi dong la mot nhom, cot so_dong va cac cot <cot>_<thong ke>.

        Ngoai le:
            ThieuCotError: khi mot ten cot trong `theo` khong co trong bang.
        """
        if not theo:
            raise LoiDuAn("Danh sach cot nhom 'theo' khong duoc rong.")
        thieu = [c for c in theo if c not in self._df.columns]
        if thieu:
            raise ThieuCotError(thieu)
        nhom = self._df.groupby(theo)
        bang = nhom[self._tham_so.cot_so_lieu].agg(list(CAC_THONG_KE_MO_TA))
        bang.columns = [f"{c}_{CAC_THONG_KE_MO_TA[s]}" for c, s in bang.columns]
        bang.insert(0, "so_dong", nhom.size())
        return bang.reset_index()

    def tra_loi(self) -> dict[str, object]:
        """Ghep cau tra loi cuoi thanh cac khoa phang, ghi duoc vao tom_tat.json
        Tra ve:
            Tu dien khoa chuoi -> so hoac chuoi, moi khoa ket thuc bang ten gioi tinh
            (vd "so_nam_tang_cham_nam", "ty_le_dong_thoi_nu",
            "nhom_benh_dong_gop_lon_nhat_nam"), cung cac khoa dong gop theo nhom benh.
        """
        ts = self._tham_so
        thay_doi = self.tinh_thay_doi()
        bang = self.danh_dau_nam_tang_it(thay_doi)
        kq: dict[str, object] = {
            "chi_y_te_da_quy_ve_gia_co_dinh": bool(ts.cot_chi_so_gia),
            "phan_vi_tang_it": ts.phan_vi_tang_it,
            "phan_vi_giam_it": ts.phan_vi_giam_it,
        }
        for _, d in self.tong_quan_ca_giai_doan(thay_doi).iterrows():
            g = d[ts.cot_gioi_tinh]
            for ten in ("tuoi_tho_dau", "tuoi_tho_cuoi", "he_so_chi_y_te_cong_thuc",
                        "daly_dau", "daly_cuoi"):
                kq[self._khoa(ten, g)] = self._lam_tron(d[ten])
        for _, d in self.so_sanh_ganh_nang(bang).iterrows():
            g = d[ts.cot_gioi_tinh]
            cua_gioi = bang[bang[ts.cot_gioi_tinh] == g]
            for cot, ten in (("tang_cham_du_chi_tang", "cac_nam_tang_cham"),
                             ("co_dong_thoi", "cac_nam_co_dong_thoi")):
                nam = cua_gioi.loc[cua_gioi[cot], ts.cot_nam]
                kq[self._khoa(ten, g)] = ", ".join(str(int(n)) for n in nam)
            kq[self._khoa("so_nam_tang_cham", g)] = int(d["so_nam_tang_cham"])
            kq[self._khoa("so_nam_co_dong_thoi", g)] = int(d["so_nam_co_dong_thoi"])
            for ten in ("ty_le_dong_thoi", "ty_le_daly_giam_it_nam_con_lai",
                        "thay_doi_daly_tb_nam_tang_cham", "thay_doi_daly_tb_nam_con_lai",
                        "tuong_quan"):
                kq[self._khoa(ten, g)] = self._lam_tron(d[ten])
        dong_gop = self.dong_gop_nhom_benh(bang, [])
        for _, d in dong_gop.iterrows():
            ten = self._khoa("dong_gop_ca_giai_doan", d[ts.cot_gioi_tinh], d[ts.cot_nhom_benh])
            kq[ten] = self._lam_tron(d["ty_le_dong_gop_nhom_benh"])
        for gioi, nhom in dong_gop.groupby(ts.cot_gioi_tinh):
            lon_nhat = nhom.loc[nhom["ty_le_dong_gop_nhom_benh"].idxmax(), ts.cot_nhom_benh]
            kq[self._khoa("nhom_benh_dong_gop_lon_nhat", gioi)] = lon_nhat
        logger.info("Phan tich xong %r: %d dong vao, %d nam, %d khoa ket qua",
                    self, len(self), len(bang), len(kq))
        return kq 
    
def tong_hop(df: pd.DataFrame, theo: list[str]) ->pd.DataFrame:
    """Tong hop so lieu cac cot chi dinh
    Tham so:
        df: bang du lieu da duoc lam sach
        theo: danh sach ten cot dung de nhom
    Tra ve: 
        Bang moi, moi dong la mot nhom, kem cac cot thong ke mo ta
    Ngoai le:
        ThieuCotError: khi mot ten cot trong 'theo' khong co trong df
    """
    return PhanTichChiYTe.tu_cau_hinh(df).tong_hop(theo)

def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Tra loi cau hoi phan tich tu so lieu cu the
    Tham so: 
        df: bang du lieu da duoc lam sach
    Tra ve: 
        Tu ket qua (khoa chuoi, gia tri hoac chuoi) de ghi vap tom_tat.json
    Ngoai le:
        BangRongError: khi df rong.
        ThieuCotError: khi df thieu cot bat buoc.
        CotRongError: khi mot cot so lieu toan gia tri thieu
    """
    return PhanTichChiYTe.tu_cau_hinh(df).tra_loi() 