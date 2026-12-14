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
    CauHinhError,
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
        """Nhan cau hinh da kiem tra.

        Tham so:
            cau_hinh: doi tuong CauHinh da kiem tra.
        """
        self._ch = cau_hinh

    def __repr__(self) -> str:
        """Bieu dien ngan gon: khoang nam se chon."""
        dau, cuoi = self._ch.khoang_nam
        return f"ChuanBiPhanTich(khoang_nam=({dau}, {cuoi}))"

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
            BangRongError: khi bang rong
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
            "[chuan-bi-phan-tich] bang sach=%d; bang nghien cuu=%d; "
            "loai %d dong ngoai pham vi nam, chi so, nhom tuoi, loai chi so "
            "theo cau hinh (khong xoa khoi bang sach)",
            len(df), len(ket), len(df) - len(ket),
        )
        return ket.reset_index(drop=True)


@dataclass(frozen=True)
class ThamSoPhanTich:
    """Cac tham so phan tich lay tu CauHinh."""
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
    phan_vi_nguong: float
    sai_so_mau_so: float
    so_chu_so_lam_tron: int
    don_vi_chi: str
    don_vi_daly: str
    dpi_hinh: int
    cau_hinh: CauHinh | None = None
    phan_vi_giam_it: float | None = None

    def __post_init__(self) -> None:
        """Kiem tra hai phan vi va so chu so lam tron.

        Ngoai le:
            CauHinhError: khi phan vi khong nam trong (0, 1) hoac
                so chu so lam tron am.
        """
        for ten, gia_tri in (
            ("phan_vi_tang_it", self.phan_vi_nguong),
            ("phan_vi_giam_it", self.phan_vi_daly),
        ):
            if not 0 < gia_tri < 1:
                raise CauHinhError(
                    "Phan vi phai nam trong khoang (0, 1).",
                    cot=f"tham_so.{ten}",
                )
        if self.so_chu_so_lam_tron < 0:
            raise CauHinhError(
                "So chu so lam tron khong duoc am.",
                cot="tham_so.so_chu_so_lam_tron",
            )

    @classmethod
    def tu_cau_hinh(cls, ch: CauHinh) -> ThamSoPhanTich:
        """Tao doi tuong ThamSoPhanTich tu cau hinh da duoc kiem tra.

        Tham so:
            ch: Doi tuong CauHinh chua cac cot va tham so phan tich.

        Tra ve:
            Doi tuong ThamSoPhanTich duoc tao tu cau hinh.
        """
        cot = ch.cot_bat_buoc("phan_tich")
        dieu_chinh = ch.tham_so("dieu_chinh_gia")
        dau, cuoi = ch.khoang_nam
        do_dai = ch.tham_so("so_nam_moi_giai_doan")
        giai_doan = tuple(
            (n, min(n + do_dai - 1, cuoi))
            for n in range(dau, cuoi + 1, do_dai)
        )
        cot_gia = ch.cot_bat_buoc("chi_so_gia")
        return cls(
            cot_nam=cot[0],
            cot_gioi_tinh=cot[1],
            cot_nhom_benh=cot[2],
            cot_tuoi_tho=cot[3],
            cot_chi_cong=cot[4],
            cot_daly=cot[5],
            cot_chi_so_gia=cot_gia[1] if dieu_chinh else None,
            nam_goc_gia=ch.tham_so("nam_goc_gia") if dieu_chinh else None,
            nhom_benh_tong=ch.tham_so("nhom_benh_tong"),
            gioi_tinh=tuple(ch.tham_so("gioi_tinh_ve")),
            nam_loai_tru=tuple(ch.tham_so("nam_loai_tru")),
            cac_giai_doan=giai_doan,
            phan_vi_nguong=float(ch.tham_so("phan_vi_tang_it")),
            sai_so_mau_so=float(ch.tham_so("sai_so_mau_so")),
            so_chu_so_lam_tron=ch.tham_so("so_chu_so_lam_tron"),
            don_vi_chi=ch.nhan_bieu_do("don_vi_chi_y_te"),
            don_vi_daly=ch.nhan_bieu_do("don_vi_daly"),
            dpi_hinh=ch.dpi,
            cau_hinh=ch,
            phan_vi_giam_it=float(ch.tham_so("phan_vi_giam_it")),
        )

    @property
    def phan_vi_daly(self) -> float:
        """Phan vi nguong muc giam DALY; None thi dung phan_vi_nguong"""
        return (
            self.phan_vi_giam_it
            if self.phan_vi_giam_it is not None
            else self.phan_vi_nguong
        )

    @property
    def cot_so_lieu(self) -> list[str]:
        """Danh sach cot so lieu dung de tong hop mo ta"""
        return [self.cot_tuoi_tho, self.cot_chi_cong, self.cot_daly]


class PhanTichChiYTe:
    """Tinh thay doi theo nam, danh dau nam tuoi tho tang it, phan ra dong gop nhom benh."""

    def __init__(self, df: pd.DataFrame, tham_so: ThamSoPhanTich) -> None:
        """Khoi tao tren bang sach, khong sua bang goc

        Tham so:
            df: bang du lieu da lam sach(bang nguon dang dai co cot `nguon`
                hoac bang rong theo tung to hop nam - gioi_tinh - nhom_benh).
            tham_so: ThamSoPhanTich

        Ngoai le:
            BangRongError: khi df khong co dong nao
            ThieuCotError: khi thieu mot cot bat buoc
            CotRongError: khi mot cot du lieu toan gia tri thieu
        """
        self._tham_so = tham_so
        if not isinstance(df, pd.DataFrame):
            raise LoiDuAn("Dau vao phan tich phai la DataFrame.")

        if "nguon" in df.columns:
            ch = tham_so.cau_hinh or CauHinh.mac_dinh()
            bang = ChuanBiPhanTich(ch).tao(df)
        else:
            bang = df.copy(deep=True)

        self._kiem_tra(bang)

        if tham_so.cau_hinh is not None:
            dau, cuoi = tham_so.cau_hinh.khoang_nam
            bang = bang.loc[
                bang[tham_so.cot_nam].between(dau, cuoi)
            ].copy()
            self._kiem_tra(bang)

        self._df = bang

    @classmethod
    def tu_tep_cau_hinh(cls, df: pd.DataFrame,
                        duong_dan: str | Path | None = None,) -> PhanTichChiYTe:
        """Tao doi tuong PhanTichChiYTe tu bang du lieu va cau hinh.

        Tham so:
            df: Bang du lieu da lam sach.
            duong_dan: Duong dan den tep cau hinh; None thi dung
                cau hinh mac dinh.

        Tra ve:
            Doi tuong PhanTichChiYTe san sang phan tich.
        """
        ch = (
            CauHinh.mac_dinh()
            if duong_dan is None else CauHinh.tu_tep(duong_dan)
        )
        return cls(df, ThamSoPhanTich.tu_cau_hinh(ch))

    @property
    def tham_so(self) -> ThamSoPhanTich:
        """Tham so phan tich dang dung (chi doc)"""
        return self._tham_so

    @property
    def cac_nhom_benh(self) -> list[str]:
        """Cac nhom thanh phan duoc khai bao, khong gom nhom tong."""
        ts = self._tham_so
        if ts.cau_hinh is not None:
            nhom = ts.cau_hinh.chuan_hoa_danh_muc("nhom_benh").values()
        else:
            nhom = self._df[ts.cot_nhom_benh].dropna().unique()
        return sorted(set(nhom) - {ts.nhom_benh_tong})

    def __repr__(self) -> str:
        """Tom tat so dong, gioi tinh phan tich va phan vi nguong"""
        ts = self._tham_so
        return (f"PhanTichChiYTe(so_dong={len(self._df)}, gioi_tinh={list(ts.gioi_tinh)}, "
                f"phan_vi_tang_it={ts.phan_vi_nguong}, "
                f"phan_vi_giam_it={ts.phan_vi_daly})")

    def __len__(self) -> int:
        """So dong bang du lieu dang phan tich"""
        return len(self._df)

    @staticmethod
    def _khoa(*phan: object) -> str:
        """Ghep cac phan thanh mot khoa chu thuong, noi bang gach duoi"""
        return "_".join(str(p).strip().lower().replace(" ", "_") for p in phan)

    def _lam_tron(self, so: float) -> float | None:
        """Lam tron theo cau hinh; tra None neu la NaN/inf/-inf de ghi duoc vao JSON"""
        if pd.isna(so) or not np.isfinite(float(so)):
            return None
        return round(float(so), self._tham_so.so_chu_so_lam_tron)

    def _kiem_tra(self, df: pd.DataFrame) -> None:
        """Kiem tra tinh hop le cua du lieu dau vao"""
        ts = self._tham_so
        if df.empty:
            raise BangRongError()
        if df.columns.duplicated().any():
            raise LoiDuAn("Bang phan tich co ten cot trung.")

        khoa = [ts.cot_nam, ts.cot_gioi_tinh, ts.cot_nhom_benh]
        cot_so = [ts.cot_nam] + ts.cot_so_lieu
        if ts.cot_chi_so_gia:
            cot_so.append(ts.cot_chi_so_gia)

        _yeu_cau_cot(df, list(dict.fromkeys(khoa + cot_so)))

        if df[khoa].isna().any().any() or df.duplicated(khoa).any():
            raise LoiDuAn("Khoa phan tich thieu hoac trung.", cot=khoa)

        for cot in cot_so:
            if not pd.api.types.is_numeric_dtype(df[cot]):
                raise LoiDuAn("Cot phan tich phai la so.", cot=cot)
            if df[cot].isna().all():
                raise CotRongError(cot)
            if not np.isfinite(df[cot].dropna().to_numpy(dtype=float)).all():
                raise LoiDuAn("Cot co gia tri vo han.", cot=cot)

        for cot in ts.cot_so_lieu:
            if df[cot].dropna().lt(0).any():
                raise LoiDuAn("Chi so nghien cuu khong duoc am.", cot=cot)

        if not df[ts.cot_nam].mod(1).eq(0).all():
            raise LoiDuAn("Nam phai la so nguyen.", cot=ts.cot_nam)
        if not df[ts.cot_nhom_benh].eq(ts.nhom_benh_tong).any():
            raise LoiDuAn("Khong co nhom benh tong.")

        if ts.cot_chi_so_gia and df[ts.cot_chi_so_gia].dropna().le(0).any():
            raise LoiDuAn("Chi so gia phai duong.", cot=ts.cot_chi_so_gia)

        cac_khoa = {
            ts.cot_tuoi_tho: [ts.cot_nam, ts.cot_gioi_tinh],
            ts.cot_chi_cong: [ts.cot_nam],
        }
        if ts.cot_chi_so_gia:
            cac_khoa[ts.cot_chi_so_gia] = [ts.cot_nam]

        for cot, theo in cac_khoa.items():
            if df.groupby(theo)[cot].nunique(dropna=True).gt(1).any():
                raise LoiDuAn("Chi so chung khong nhat quan.", cot=theo + [cot])

    def _gan_giai_doan(self, nam: pd.Series) -> pd.Series:
        """Gan nhan giai doan ``dau-cuoi`` theo cac moc trong cau hinh; ngoai moc la NaN."""
        nhan = pd.Series(np.nan, index=nam.index, dtype="object")
        for dau, cuoi in self._tham_so.cac_giai_doan:
            nhan.loc[nam.between(dau, cuoi)] = f"{dau}-{cuoi}"
        return nhan

    def _thay_doi_lien_nam(self, chuoi: pd.DataFrame, cot: str) -> pd.Series:
        """Nam sau tru nam truoc theo gioi tinh; NaN neu hai nam khong lien tiep"""
        ts = self._tham_so
        nhom = chuoi.groupby(ts.cot_gioi_tinh)
        return nhom[cot].diff().where(nhom[ts.cot_nam].diff().eq(1))

    def _daly_tat_ca(self, df: pd.DataFrame) -> pd.Series:
        """DALY tat ca nguyen nhan theo (nam, gioi_tinh):
                chi lay dong thuoc nhom_benh_tong trong cau hinh.

        Tra ve:
            Series DALY chuan hoa theo tuoi cua tat ca nhom benh,
        duoc danh chi muc theo (nam, gioi_tinh).
        """
        ts = self._tham_so
        tong = df.loc[df[ts.cot_nhom_benh].eq(ts.nhom_benh_tong)]
        return tong.set_index(
            [ts.cot_nam, ts.cot_gioi_tinh]
        )[ts.cot_daly].rename("daly_chuan_hoa_tuoi_tat_ca")

    def tinh_thay_doi(self) -> pd.DataFrame:
        """Tinh chuoi so lieu va thay doi lien nam cua tuoi tho, chi y te cong va DALY.

        Du lieu duoc tong hop theo nam va gioi tinh, loai tru cac nam
        khong duoc su dung va chi giu lai cac gioi tinh trong cau hinh.

        Tham so:
            Khong co.

        Tra ve:
            Bang moi, moi dong la mot cap (nam, gioi_tinh), gom cac thong tin:
            - tuoi_tho: Tuoi tho trung binh.
            - chi_y_te_cong_binh_quan_usd: Chi y te cong binh quan (USD).
            - daly_chuan_hoa_tuoi_tat_ca: DALY chuan hoa theo tuoi, tinh
                tren tat ca nhom benh.
            - chi_y_te_cong_thuc: Chi y te cong sau khi dieu chinh gia.
            - chi_y_te_cong_phan_tich: Chi tieu chi y te cong duoc su dung
                trong phan tich.
            - chi_y_te_da_quy_ve_gia_co_dinh: Danh dau chi tieu da duoc
                quy ve gia co dinh hay chua.
            - thay_doi_tuoi_tho: Muc thay doi tuoi tho lien nam.
            - thay_doi_daly_chuan_hoa: Muc thay doi DALY lien nam.
            - thay_doi_chi_y_te_cong_thuc: Muc thay doi chi y te cong
                sau dieu chinh gia.
            - ty_le_thay_doi_chi_y_te_cong_thuc: Ty le thay doi chi y te
                    cong sau dieu chinh gia.
            - thay_doi_chi_y_te_cong_phan_tich: Muc thay doi chi tieu
                chi y te cong dung trong phan tich.
            - ty_le_thay_doi_chi_y_te_cong_phan_tich: Ty le thay doi
                chi tieu chi y te cong dung trong phan tich.

        Ngoai le:
            BangRongError: Khi khong co du lieu sau khi loc theo gioi tinh
                va nam loai tru.
            LoiDuAn: Khi co dieu chinh gia nhung khong tim thay chi so gia
                cua nam goc.
        """
        ts = self._tham_so
        df = self._df.loc[
            self._df[ts.cot_gioi_tinh].isin(ts.gioi_tinh)
            & ~self._df[ts.cot_nam].isin(ts.nam_loai_tru)
        ].copy()
        if df.empty:
            raise BangRongError()

        khoa = [ts.cot_nam, ts.cot_gioi_tinh]
        cot_chung = [ts.cot_tuoi_tho, ts.cot_chi_cong]
        if ts.cot_chi_so_gia:
            cot_chung.append(ts.cot_chi_so_gia)

        chuoi = df.groupby(khoa)[cot_chung].first()
        chuoi = chuoi.join(self._daly_tat_ca(df)).reset_index()
        chuoi = chuoi.rename(columns={
            ts.cot_tuoi_tho: "tuoi_tho",
            ts.cot_chi_cong: "chi_y_te_cong_binh_quan_usd",
        }).sort_values(
            [ts.cot_gioi_tinh, ts.cot_nam]
        ).reset_index(drop=True)

        chuoi["chi_y_te_cong_thuc"] = np.nan
        if ts.cot_chi_so_gia:
            goc = chuoi.loc[
                chuoi[ts.cot_nam].eq(ts.nam_goc_gia),
                ts.cot_chi_so_gia,
            ].dropna()
            if goc.empty:
                raise LoiDuAn(
                    f"Khong co chi so gia nam goc {ts.nam_goc_gia}."
                )
            chuoi["chi_y_te_cong_thuc"] = (
                chuoi["chi_y_te_cong_binh_quan_usd"]
                / chuoi[ts.cot_chi_so_gia]
                * float(goc.iloc[0])
            )

        cot_chi = (
            "chi_y_te_cong_thuc"
            if ts.cot_chi_so_gia
            else "chi_y_te_cong_binh_quan_usd"
        )
        chuoi["chi_y_te_cong_phan_tich"] = chuoi[cot_chi]
        chuoi["chi_y_te_da_quy_ve_gia_co_dinh"] = bool(ts.cot_chi_so_gia)

        chuoi["thay_doi_tuoi_tho"] = self._thay_doi_lien_nam(
            chuoi, "tuoi_tho"
        )
        chuoi["thay_doi_daly_chuan_hoa"] = self._thay_doi_lien_nam(
            chuoi, "daly_chuan_hoa_tuoi_tat_ca"
        )

        for cot in ("chi_y_te_cong_thuc", "chi_y_te_cong_phan_tich"):
            thay = self._thay_doi_lien_nam(chuoi, cot)
            truoc = chuoi.groupby(ts.cot_gioi_tinh)[cot].shift(1)
            chuoi[f"thay_doi_{cot}"] = thay
            chuoi[f"ty_le_thay_doi_{cot}"] = (
                thay / truoc.where(truoc.abs() > ts.sai_so_mau_so)
            )
        return chuoi

    def danh_dau_nam_tang_it(self, thay_doi: pd.DataFrame) -> pd.DataFrame:
        """Danh dau cac nam tuoi tho tang it, DALY giam it va nam xay ra dong thoi.

        Quy tac (tinh rieng theo tung gioi tinh):
        - tuoi_tho_tang_it: thay_doi_tuoi_tho <= nguong phan vi
            phan_vi_nguong trong cau hinh.
        - chi_tang: thay_doi_chi_y_te_cong_phan_tich > 0.
        - tang_cham_du_chi_tang: tuoi_tho_tang_it va chi_tang.
        - daly_giam_it: muc giam DALY (= - thay_doi_daly_chuan_hoa)
            <= nguong phan vi phan_vi_giam_it; cac nam DALY tang
            cung duoc xem la DALY giam it.
        - co_dong_thoi: tang_cham_du_chi_tang va daly_giam_it.

        Tham so:
            thay_doi: Bang du lieu tra ve tu tinh_thay_doi.

        Tra ve:
            Ban sao bang du lieu duoc bo sung cac cot:
            - nguong_tuoi_tho_tang_it: Nguong phan vi cua thay doi tuoi tho.
            - nguong_daly_giam_it: Nguong phan vi cua muc giam DALY.
            - tuoi_tho_tang_it: Danh dau nam tuoi tho tang it.
            - daly_giam_it: Danh dau nam DALY giam it.
            - chi_tang: Danh dau nam chi y te cong tang.
            - tang_cham_du_chi_tang: Danh dau nam tuoi tho tang it du chi tang.
            - co_dong_thoi: Danh dau nam thoa man dong thoi hai dieu kien.
            - giai_doan: Giai doan phan tich cua tung nam.

        Ngoai le:
            ThieuCotError: Khi bang du lieu thieu cot can thiet.
        """
        ts = self._tham_so
        cot_chi = "thay_doi_chi_y_te_cong_phan_tich"

        _yeu_cau_cot(thay_doi, [
            ts.cot_nam,
            ts.cot_gioi_tinh,
            cot_chi,
            "thay_doi_tuoi_tho",
            "thay_doi_daly_chuan_hoa",
        ])

        ket = thay_doi.copy()
        muc_giam = -ket["thay_doi_daly_chuan_hoa"]

        ket["nguong_tuoi_tho_tang_it"] = (
            ket.groupby(ts.cot_gioi_tinh)["thay_doi_tuoi_tho"]
            .transform(lambda s: s.quantile(ts.phan_vi_nguong))
        )

        q_daly = ts.phan_vi_daly
        ket["nguong_daly_giam_it"] = (
            muc_giam.groupby(ket[ts.cot_gioi_tinh])
            .transform(lambda s: s.quantile(q_daly))
        )

        ket["tuoi_tho_tang_it"] = (
            ket["thay_doi_tuoi_tho"] <= ket["nguong_tuoi_tho_tang_it"]
        )
        ket["daly_giam_it"] = (
            (muc_giam <= ket["nguong_daly_giam_it"]) | (muc_giam < 0)
        )
        ket["chi_tang"] = ket[cot_chi] > 0
        ket["tang_cham_du_chi_tang"] = (
            ket["tuoi_tho_tang_it"] & ket["chi_tang"]
        )
        ket["co_dong_thoi"] = (
            ket["tang_cham_du_chi_tang"] & ket["daly_giam_it"]
        )
        ket["giai_doan"] = self._gan_giai_doan(ket[ts.cot_nam])
        return ket

    def so_sanh_ganh_nang(self, bang: pd.DataFrame) -> pd.DataFrame:
        """So sanh muc giam DALY trong cac nam tuoi tho tang cham du chi tang.
        Chi xet cac nam co day du thay doi tuoi tho, DALY va chi y te cong.

        Tham so:
            bang: Bang du lieu da duoc danh dau boi danh_dau_nam_tang_it.

        Tra ve:
            Bang tong hop theo gioi tinh, gom cac thong tin:
                - so_nam_tang_cham: So nam tuoi tho tang cham du chi tang.
                - so_nam_co_dong_thoi: So nam co dong thoi.
                - ty_le_dong_thoi: Ty le nam co dong thoi tren so nam tang cham.
                - ty_le_daly_giam_it_nam_con_lai: Ty le nam DALY giam it
                  trong cac nam con lai.
                - thay_doi_daly_tb_nam_tang_cham: Muc thay doi DALY trung binh
                  trong cac nam tang cham.
                - thay_doi_daly_tb_nam_con_lai: Muc thay doi DALY trung binh
                  trong cac nam con lai.
                - tuong_quan: Tuong quan giua thay doi tuoi tho va thay doi DALY.
        """
        ts = self._tham_so
        cot_du = [
            "thay_doi_tuoi_tho",
            "thay_doi_daly_chuan_hoa",
            "thay_doi_chi_y_te_cong_phan_tich",
        ]
        cac_dong = []
        for gioi, nhom in bang.groupby(ts.cot_gioi_tinh):
            hop_le = nhom.dropna(subset=cot_du)
            cham = hop_le.loc[hop_le["tang_cham_du_chi_tang"]]
            khac = hop_le.loc[~hop_le["tang_cham_du_chi_tang"]]
            so_cham = len(cham)
            so_dong_thoi = int(cham["co_dong_thoi"].sum())

            tuong_quan = np.nan
            if (
                len(hop_le) >= 2
                and hop_le["thay_doi_tuoi_tho"].nunique() > 1
                and hop_le["thay_doi_daly_chuan_hoa"].nunique() > 1
            ):
                tuong_quan = hop_le["thay_doi_tuoi_tho"].corr(
                    hop_le["thay_doi_daly_chuan_hoa"]
                )

            cac_dong.append({
                ts.cot_gioi_tinh: gioi,
                "so_nam_tang_cham": so_cham,
                "so_nam_co_dong_thoi": so_dong_thoi,
                "ty_le_dong_thoi": so_dong_thoi / so_cham if so_cham else np.nan,
                "ty_le_daly_giam_it_nam_con_lai": khac["daly_giam_it"].mean(),
                "thay_doi_daly_tb_nam_tang_cham": cham["thay_doi_daly_chuan_hoa"].mean(),
                "thay_doi_daly_tb_nam_con_lai": khac["thay_doi_daly_chuan_hoa"].mean(),
                "tuong_quan": tuong_quan,
            })
        return pd.DataFrame(cac_dong)

    def dong_gop_nhom_benh(
        self,
        bang_da_danh_dau: pd.DataFrame,
        theo: list[str],
    ) -> pd.DataFrame:
        """Phan ra dong gop thay doi DALY theo tung nhom benh tren cung tap cap nam du du lieu.

        Chi tinh tren cac cap nam lien tiep (nam sau va nam truoc) co day du
        tat ca nhom benh thanh phan va nhom tong trong du lieu goc.

        Tham so:
            bang_da_danh_dau: Bang du lieu da danh dau nam nghien cuu,
                chua khoa (gioi_tinh, nam) va cac cot trong `theo`.
            theo: Danh sach ten cot dung de chia nhom cac nam hop le
                (vi du: ["giai_doan"]), khong trung lap va khong chua
                cot nhom benh.

        Tra ve:
            Bang tong hop theo tung to hop (gioi_tinh, *theo, nhom_benh).
            Neu khong co cap nam lien tiep nao du du lieu, `so_nam` bang 0
            va cac cot gia tri de NaN. Cac cot gom:
            - cot gioi tinh, cac cot trong `theo`, cot nhom benh: To hop phan tich.
            - so_nam: So cap nam lien tiep du du lieu trong nhom.
            - dong_gop_nhom_benh: Tong muc thay doi DALY cua tung nhom benh.
            - thay_doi_daly_tong: Tong muc thay doi DALY tat ca nguyen nhan.
            - ty_le_dong_gop_nhom_benh: Ty le dong gop cua nhom benh tren
              `thay_doi_daly_tong`; NaN neu mau so khong vuot qua `sai_so_mau_so`.

        Ngoai le:
            BangRongError: Khi `bang_da_danh_dau` rong hoac khong con du lieu
                sau khi loc theo gioi tinh va nam loai tru.
            ThieuCotError: Khi `bang_da_danh_dau` thieu cot khoa hoac cot trong `theo`.
            LoiDuAn: Khi `theo` bi trung hoac chua cot nhom benh; khoa bi
                thieu hoac trung; thieu nhom benh thanh phan trong cau hinh;
                hoac tong cac nhom thanh phan khong khop DALY tong.
        """
        ts = self._tham_so
        khoa = [ts.cot_gioi_tinh, ts.cot_nam]

        if bang_da_danh_dau.empty:
            raise BangRongError()
        if len(theo) != len(set(theo)):
            raise LoiDuAn("Danh sach cot chia nhom bi trung.")
        if ts.cot_nhom_benh in theo:
            raise LoiDuAn("Khong dua cot nhom benh vao tham so theo.")

        _yeu_cau_cot(
            bang_da_danh_dau,
            list(dict.fromkeys(khoa + theo)),
        )
        if (
            bang_da_danh_dau[khoa].isna().any().any()
            or bang_da_danh_dau.duplicated(khoa).any()
        ):
            raise LoiDuAn("Bang danh dau co khoa thieu hoac trung.", cot=khoa)

        cac_nhom = self.cac_nhom_benh
        if not cac_nhom:
            raise LoiDuAn("Khong co nhom benh thanh phan trong cau hinh.")

        giu = (
            self._df[ts.cot_gioi_tinh].isin(ts.gioi_tinh)
            & ~self._df[ts.cot_nam].isin(ts.nam_loai_tru)
        )
        df = self._df.loc[giu]
        if df.empty:
            raise BangRongError()

        cot_daly = cac_nhom + [ts.nhom_benh_tong]
        rong = df.pivot(
            index=khoa,
            columns=ts.cot_nhom_benh,
            values=ts.cot_daly,
        ).reindex(columns=cot_daly).sort_index()

        nam = rong.index.get_level_values(
            ts.cot_nam
        ).to_series(index=rong.index)

        lien_tiep = nam.groupby(level=0).diff().eq(1)
        du_hien_tai = rong.notna().all(axis=1)
        du_nam_truoc = du_hien_tai.groupby(level=0).shift(1).eq(True)
        du_cap = lien_tiep & du_hien_tai & du_nam_truoc

        if du_hien_tai.any():
            phan_du = rong.loc[du_hien_tai]
            tong_nhom = phan_du[cac_nhom].sum(
                axis=1,
                min_count=len(cac_nhom),
            )
            tong = phan_du[ts.nhom_benh_tong]
            sai = (tong_nhom - tong).abs() > ts.sai_so_mau_so

            if sai.any():
                vi_du = list(phan_du.index[sai][:5])
                raise LoiDuAn(
                    f"Tong nhom benh khong khop DALY tat_ca: {vi_du}",
                    cot=[ts.cot_nhom_benh, ts.cot_daly],
                )

        thay = rong.groupby(level=0).diff().loc[du_cap].copy()

        dau = bang_da_danh_dau.loc[
            bang_da_danh_dau[ts.cot_gioi_tinh].isin(ts.gioi_tinh)
            & ~bang_da_danh_dau[ts.cot_nam].isin(ts.nam_loai_tru)
        ].copy()

        cot_nhan = list(dict.fromkeys(khoa + theo))
        nhan = dau[cot_nhan].dropna(subset=theo)
        chi_so_nhan = pd.MultiIndex.from_frame(nhan[khoa])
        thay = thay.loc[thay.index.isin(chi_so_nhan)]

        tap = list(dict.fromkeys([ts.cot_gioi_tinh] + theo))
        cac_tap = nhan[tap].drop_duplicates()
        luoi = cac_tap.merge(
            pd.DataFrame({ts.cot_nhom_benh: cac_nhom}),
            how="cross",
        )

        if thay.empty:
            luoi["so_nam"] = 0
            luoi["dong_gop_nhom_benh"] = np.nan
            luoi["thay_doi_daly_tong"] = np.nan
            luoi["ty_le_dong_gop_nhom_benh"] = np.nan
            logger.warning(
                "[dong-gop] khong co cap nam lien tiep du cac nhom va tong"
            )
            return luoi

        tong_thay_doi = thay[ts.nhom_benh_tong]
        tong_thanh_phan = thay[cac_nhom].sum(
            axis=1,
            min_count=len(cac_nhom),
        )
        if (
            (tong_thanh_phan - tong_thay_doi)
            .abs().gt(ts.sai_so_mau_so).any()
        ):
            raise LoiDuAn("Tong dong gop khong khop thay doi DALY tong.")

        dai = thay[cac_nhom].reset_index().melt(
            id_vars=khoa,
            value_vars=cac_nhom,
            var_name=ts.cot_nhom_benh,
            value_name="dong_gop_nam",
        )

        cot_them = [cot for cot in theo if cot not in khoa]
        if cot_them:
            dai = dai.merge(
                nhan[khoa + cot_them],
                on=khoa,
                how="inner",
                validate="many_to_one",
            )

        bang = (
            dai.groupby(tap + [ts.cot_nhom_benh], dropna=False)
            .agg(
                so_nam=("dong_gop_nam", "size"),
                dong_gop_nhom_benh=("dong_gop_nam", "sum"),
            )
            .reset_index()
        )

        mau = tong_thay_doi.rename("thay_doi_daly_tong").reset_index()
        if cot_them:
            mau = mau.merge(
                nhan[khoa + cot_them],
                on=khoa,
                how="inner",
                validate="one_to_one",
            )

        mau = (
            mau.groupby(tap, dropna=False)["thay_doi_daly_tong"]
            .sum()
            .reset_index()
        )

        ket = luoi.merge(
            bang,
            on=tap + [ts.cot_nhom_benh],
            how="left",
            validate="one_to_one",
        ).merge(
            mau,
            on=tap,
            how="left",
            validate="many_to_one",
        )

        ket["so_nam"] = ket["so_nam"].fillna(0).astype("int64")
        mau_hop_le = ket["thay_doi_daly_tong"].where(
            ket["thay_doi_daly_tong"].abs() > ts.sai_so_mau_so
        )
        ket["ty_le_dong_gop_nhom_benh"] = (
            ket["dong_gop_nhom_benh"] / mau_hop_le
        )

        logger.info(
            "[dong-gop] dung %d cap nam-gioi du du lieu; "
            "cac nhom cung tap nam, khong dien thieu bang 0",
            len(thay),
        )
        return ket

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
        cac_dong = []
        for gioi, nhom in thay_doi.groupby(ts.cot_gioi_tinh):
            nhom = nhom.sort_values(ts.cot_nam)
            dau, cuoi = nhom.iloc[0], nhom.iloc[-1]
            mau = dau["chi_y_te_cong_phan_tich"]
            he_so = (
                cuoi["chi_y_te_cong_phan_tich"] / mau
                if pd.notna(mau) and abs(mau) > ts.sai_so_mau_so
                else np.nan
            )
            cac_dong.append({
                ts.cot_gioi_tinh: gioi,
                "nam_dau": int(dau[ts.cot_nam]),
                "nam_cuoi": int(cuoi[ts.cot_nam]),
                "tuoi_tho_dau": dau["tuoi_tho"],
                "tuoi_tho_cuoi": cuoi["tuoi_tho"],
                "he_so_chi_y_te_cong_thuc": he_so,
                "daly_dau": dau["daly_chuan_hoa_tuoi_tat_ca"],
                "daly_cuoi": cuoi["daly_chuan_hoa_tuoi_tat_ca"],
            })
        return pd.DataFrame(cac_dong)

    def tong_hop(self, theo: list[str]) -> pd.DataFrame:
        """Tong hop theo dung muc quan sat cua tung chi so.

        Tham so:
            theo: cac cot nhom, khong rong va khong trung.

        Tra ve:
            Bang tong hop gom cac cot trong `theo`, `so_dong`, cung cac cot
            thong ke (`<cot>_<thong_ke>`) va `<cot>_so_quan_sat` cho tung chi so.
            Khi khong nhom theo cot benh, DALY chi tinh tren dong `nhom_benh_tong`.

        Ngoai le:
            LoiDuAn: khi ``theo`` rong hoac ten cot trung nhau
            ThieuCotError: khi ``theo`` chua cot khong ton tai
                trong bang (tu _yeu_cau_cot)
        """
        if not theo or len(theo) != len(set(theo)):
            raise LoiDuAn(
                "Danh sach cot nhom phai khong rong va khong trung."
            )

        _yeu_cau_cot(self._df, theo)
        ts = self._tham_so

        ket = (
            self._df.groupby(theo, dropna=False)
            .size()
            .to_frame("so_dong")
        )

        cac_khoa = {
            ts.cot_tuoi_tho: [ts.cot_nam, ts.cot_gioi_tinh],
            ts.cot_chi_cong: [ts.cot_nam],
            ts.cot_daly: [
                ts.cot_nam,
                ts.cot_gioi_tinh,
                ts.cot_nhom_benh,
            ],
        }

        for cot, khoa_goc in cac_khoa.items():
            bang = self._df

            if cot == ts.cot_daly and ts.cot_nhom_benh not in theo:
                bang = bang.loc[
                    bang[ts.cot_nhom_benh].eq(ts.nhom_benh_tong)
                ]

            khoa = list(dict.fromkeys(theo + khoa_goc))
            bang = (
                bang.dropna(subset=[cot])
                .drop_duplicates(subset=khoa)
            )
            nhom = bang.groupby(theo, dropna=False)[cot]
            thong_ke = nhom.agg(list(CAC_THONG_KE_MO_TA))
            thong_ke.columns = [
                f"{cot}_{CAC_THONG_KE_MO_TA[ten]}"
                for ten in thong_ke.columns
            ]
            thong_ke[f"{cot}_so_quan_sat"] = nhom.count()
            ket = ket.join(thong_ke, how="left")

        for cot in ts.cot_so_lieu:
            ten_dem = f"{cot}_so_quan_sat"
            ket[ten_dem] = ket[ten_dem].fillna(0).astype("int64")

        return ket.reset_index()

    def tra_loi(self) -> dict[str, object]:
        """Ghep cau tra loi cuoi thanh cac khoa phang, ghi duoc vao tom_tat.json

        Tra ve:
            Tu dien anh xa khoa chuoi sang gia tri (so, chuoi, bool hoac None),
            gom cac khoa chung (`so_dong_bang_nghien_cuu`, `co_so_gia_chi_y_te`, ...),
            cac khoa tong hop theo gioi tinh (ket thuc bang `_<gioi_tinh>`),
            va cac khoa ty le dong gop theo tung cap gioi tinh - nhom benh.
        """
        ts = self._tham_so
        thay = self.tinh_thay_doi()
        bang = self.danh_dau_nam_tang_it(thay)
        ket: dict[str, object] = {
            "so_dong_bang_nghien_cuu": len(self),
            "chi_y_te_da_quy_ve_gia_co_dinh": bool(ts.cot_chi_so_gia),
            "co_so_gia_chi_y_te": (
                "gia_co_dinh" if ts.cot_chi_so_gia else "gia_hien_hanh"
            ),
            "phan_vi_nguong": ts.phan_vi_nguong,
            "phan_vi_giam_it": ts.phan_vi_daly,
        }

        for _, dong in self.tong_quan_ca_giai_doan(thay).iterrows():
            gioi = dong[ts.cot_gioi_tinh]
            for ten in ("tuoi_tho_dau", "tuoi_tho_cuoi",
                        "he_so_chi_y_te_cong_thuc",
                        "daly_dau", "daly_cuoi"):
                ket[self._khoa(ten, gioi)] = self._lam_tron(dong[ten])

        cot_du = [
            "thay_doi_tuoi_tho",
            "thay_doi_daly_chuan_hoa",
            "thay_doi_chi_y_te_cong_phan_tich",
        ]

        for _, dong in self.so_sanh_ganh_nang(bang).iterrows():
            gioi = dong[ts.cot_gioi_tinh]
            cua_gioi = bang.loc[bang[
                ts.cot_gioi_tinh].eq(gioi)
            ].dropna(subset=cot_du)

            for cot, ten in (("tang_cham_du_chi_tang", "cac_nam_tang_cham"),
                             ("co_dong_thoi", "cac_nam_co_dong_thoi")):
                nam = cua_gioi.loc[cua_gioi[cot], ts.cot_nam]
                ket[self._khoa(ten, gioi)] = ", ".join(str(int(n)) for n in nam)
            for ten in ("so_nam_tang_cham", "so_nam_co_dong_thoi"):
                ket[self._khoa(ten, gioi)] = int(dong[ten])

            for ten in (
                "ty_le_dong_thoi",
                "ty_le_daly_giam_it_nam_con_lai",
                "thay_doi_daly_tb_nam_tang_cham",
                "thay_doi_daly_tb_nam_con_lai",
                "tuong_quan",
            ):
                ket[self._khoa(ten, gioi)] = self._lam_tron(dong[ten])

        # Dong gop theo hai cach:
        # - ca giai doan: moi cap nam lien tiep tu du lieu (de so sanh);
        # - nam_tang_cham: chi cac nam tuoi tho tang cham du chi tang,
        #   dung "su thay doi do" trong cau hoi nghien cuu.
        bang_tang_cham = bang.copy()
        bang_tang_cham["nhom_nam"] = bang_tang_cham["tang_cham_du_chi_tang"].map(
            {True: "tang_cham"}
        )
        cac_cach = (
            ("ca_giai_doan", self.dong_gop_nhom_benh(bang, [])),
            ("nam_tang_cham",
             self.dong_gop_nhom_benh(bang_tang_cham, ["nhom_nam"])),
        )

        for cach, dong_gop in cac_cach:
            for _, dong in dong_gop.iterrows():
                ten = self._khoa(
                    "dong_gop", cach,
                    dong[ts.cot_gioi_tinh],
                    dong[ts.cot_nhom_benh],
                )
                ket[ten] = self._lam_tron(dong["ty_le_dong_gop_nhom_benh"])

            # Khoa cua cach ca giai doan giu ten cu de tuong thich.
            hau_to = () if cach == "ca_giai_doan" else (cach,)
            for gioi in ts.gioi_tinh:
                nhom = dong_gop.loc[dong_gop[ts.cot_gioi_tinh].eq(gioi)]
                if nhom.empty and cach == "ca_giai_doan":
                    continue
                ket[self._khoa("so_nam_du_du_lieu_dong_gop", *hau_to, gioi)] = (
                    int(nhom["so_nam"].max()) if not nhom.empty else 0
                )
                hop_le = nhom.dropna(subset=["ty_le_dong_gop_nhom_benh"])
                ket[self._khoa("nhom_benh_dong_gop_lon_nhat", *hau_to, gioi)] = (
                    hop_le.loc[
                        hop_le["ty_le_dong_gop_nhom_benh"].idxmax(),
                        ts.cot_nhom_benh,
                    ] if not hop_le.empty else None
                )

        return ket


def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Tong hop so lieu theo cac cot chi dinh.

    Tham so:
        df: bang du lieu da duoc lam sach.
        theo: danh sach ten cot dung de nhom.

    Tra ve:
        Bang moi, moi dong la mot nhom, kem cac cot thong ke mo ta.

    Ngoai le:
        ThieuCotError: khi mot ten cot trong `theo` khong co trong df.
        LoiDuAn: khi du lieu hoac cau hinh khong hop le.
    """
    return PhanTichChiYTe.tu_tep_cau_hinh(df).tong_hop(theo)


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Tra loi cau hoi phan tich tu so lieu cu the

    Tham so:
        df: bang du lieu da duoc lam sach

    Tra ve:
        Tu dien ket qua (khoa chuoi, gia tri so hoac chuoi) de ghi vao
        tom_tat.json.

    Ngoai le:
        LoiDuAn: khi du lieu hoac cau hinh khong hop le
    """
    return PhanTichChiYTe.tu_tep_cau_hinh(df).tra_loi()