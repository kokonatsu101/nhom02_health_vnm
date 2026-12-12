"""Mo-dun nap va ghep cac nguon du lieu GBD, WHO va chi so gia."""

from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any

import pandas as pd

try:
    from .lop_co_so import BangRongError, NguonDuLieuError
except ImportError:

    class NguonDuLieuError(Exception):
        """Loi du phong khi lop_co_so.py chua khai bao NguonDuLieuError."""

    class BangRongError(NguonDuLieuError):
        """Loi du phong khi bang du lieu rong."""


logger = logging.getLogger(__name__)

DOI_TEN_GBD: dict[str, str] = {
    "population_group_id": "ma_nhom_dan_so",
    "population_group_name": "ten_nhom_dan_so",
    "measure_id": "ma_thuoc_do",
    "measure_name": "ten_thuoc_do",
    "location_id": "ma_dia_diem",
    "location_name": "ten_dia_diem",
    "sex_id": "ma_gioi_tinh",
    "sex_name": "gioi_tinh",
    "age_id": "ma_nhom_tuoi",
    "age_name": "nhom_tuoi",
    "cause_id": "ma_nhom_benh",
    "cause_name": "nhom_benh",
    "metric_id": "ma_loai_chi_so",
    "metric_name": "loai_chi_so",
    "year": "nam",
    "val": "gia_tri_gbd",
    "upper": "can_tren_gbd",
    "lower": "can_duoi_gbd",
}

COT_HANG_SO_GBD: tuple[str, ...] = (
    "ma_nhom_dan_so",
    "ten_nhom_dan_so",
    "ma_thuoc_do",
    "ten_thuoc_do",
    "ma_dia_diem",
    "ten_dia_diem",
)

DOI_TEN_WHO: dict[str, str] = {
    "GHO (CODE)": "ma_chi_so_who",
    "GHO (DISPLAY)": "ten_chi_so_who",
    "GHO (URL)": "duong_dan_chi_so",
    "YEAR (DISPLAY)": "nam",
    "STARTYEAR": "nam_bat_dau",
    "ENDYEAR": "nam_ket_thuc",
    "REGION (CODE)": "ma_khu_vuc",
    "REGION (DISPLAY)": "ten_khu_vuc",
    "COUNTRY (CODE)": "ma_quoc_gia",
    "COUNTRY (DISPLAY)": "ten_quoc_gia",
    "DIMENSION (TYPE)": "loai_chieu",
    "DIMENSION (CODE)": "ma_chieu",
    "DIMENSION (NAME)": "ten_chieu",
    "Numeric": "gia_tri_so_who",
    "Value": "gia_tri_chuoi_who",
    "Low": "can_duoi_who",
    "High": "can_tren_who",
}

ANH_XA_CHI_SO_WHO: dict[str, str] = {
    "WHOSIS_000001": "tuoi_tho",
    "WHOSIS_000002": "tuoi_tho_khoe_manh",
    "GHED_GGHE-D_pc_US_SHA2011": "chi_y_te_cong_binh_quan_usd",
    "GHED_CHE_pc_US_SHA2011": "chi_y_te_binh_quan_usd",
}

ANH_XA_GIOI_TINH: dict[str, str] = {
    "SEX_MLE": "nam",
    "SEX_FMLE": "nu",
    "SEX_BTSX": "chung",
    "Male": "nam",
    "Female": "nu",
    "Both": "chung",
    "Both sexes": "chung",
}


def _chuan_hoa_gioi_tinh(series: pd.Series) -> pd.Series:
    """Chuan hoa cot gioi tinh va giu nguyen gia tri thieu (NaN/None/pd.NA)."""
    # Chi strip/anh xa gia tri khac thieu de khong bien NaN thanh chuoi "nan".
    khop = series.notna()
    ket_qua = series.where(khop, None)
    if khop.any():
        chuan = ket_qua.loc[khop].astype(str).str.strip().replace(ANH_XA_GIOI_TINH)
        ket_qua.loc[khop] = chuan
    return ket_qua


def _mau_khoa_log(
    cac_khoa: set[tuple[Any, Any]], gioi_han: int = 5
) -> list[tuple[Any, Any]]:
    """Chuyen tap khoa sang dang de doc khi ghi log canh bao."""
    mau: list[tuple[Any, Any]] = []
    for nam_val, gt_val in sorted(cac_khoa, key=str)[:gioi_han]:
        nam_gon = None if pd.isna(nam_val) else int(nam_val)
        gt_gon = None if pd.isna(gt_val) else str(gt_val)
        mau.append((nam_gon, gt_gon))
    return mau


class NapDuLieuBase(ABC):
    """Lop truu tuong lam giao dien chung cho moi nguon du lieu."""

    def __init__(self, duong_dan: str | Path) -> None:
        """Khoi tao bo nap voi duong dan tep nguon."""
        self.duong_dan = Path(duong_dan)

    def _kiem_tra_tep(self) -> None:
        """Kiem tra tep ton tai, bao NguonDuLieuError neu khong tim thay."""
        if not self.duong_dan.is_file():
            raise NguonDuLieuError(f"Khong tim thay tep du lieu: {self.duong_dan}")

    @staticmethod
    def _kiem_tra_bang_khong_rong(df: pd.DataFrame, ten_nguon: str) -> None:
        """Bao BangRongError neu bang du lieu khong co dong nao."""
        if df.empty:
            raise BangRongError(f"Bang du lieu {ten_nguon} rong (0 dong).")

    @staticmethod
    def _kiem_tra_cot_bat_buoc(
        df: pd.DataFrame, cac_cot: tuple[str, ...], ten_nguon: str
    ) -> None:
        """Bao NguonDuLieuError neu thieu cot bat buoc trong bang."""
        cot_thieu = [cot for cot in cac_cot if cot not in df.columns]
        if cot_thieu:
            raise NguonDuLieuError(
                f"Bang du lieu {ten_nguon} thieu cot bat buoc: {cot_thieu}"
            )

    @staticmethod
    def _canh_bao_cot_toan_thieu(
        df: pd.DataFrame, cac_cot: tuple[str, ...], ten_nguon: str
    ) -> list[str]:
        """Ghi canh bao neu co cot toan gia tri thieu (NaN)."""
        cot_toan_nan = [
            cot for cot in cac_cot if cot in df.columns and df[cot].isna().all()
        ]
        for cot in cot_toan_nan:
            logger.warning(
                "Cot '%s' trong %s toan gia tri thieu (NaN).", cot, ten_nguon
            )
        return cot_toan_nan

    @abstractmethod
    def nap(self) -> pd.DataFrame:
        """Doc va tra ve DataFrame tu nguon du lieu."""

    def __repr__(self) -> str:
        """Tra ve chuoi bieu dien doi tuong nap du lieu."""
        return f"{type(self).__name__}(duong_dan={str(self.duong_dan)!r})"


class NapGBDCSV(NapDuLieuBase):
    """Nap du lieu ganh nang benh tat GBD tu tep CSV."""

    COT_BAT_BUOC: tuple[str, ...] = ("nam", "gioi_tinh", "gia_tri_gbd")
    COT_THEO_DOI_NAN: tuple[str, ...] = (
        "nam",
        "gioi_tinh",
        "nhom_benh",
        "gia_tri_gbd",
    )

    def nap(self) -> pd.DataFrame:
        """Doc tep CSV GBD, doi ten cot chuan, bo cot hang so va loc DALY."""
        self._kiem_tra_tep()
        df = pd.read_csv(self.duong_dan, encoding="utf-8-sig", low_memory=False)
        self._kiem_tra_bang_khong_rong(df, "GBD")

        df = df.rename(columns=DOI_TEN_GBD)
        self._kiem_tra_cot_bat_buoc(df, self.COT_BAT_BUOC, "GBD")

        cot_hang_so = [
            cot
            for cot in COT_HANG_SO_GBD
            if cot in df.columns and df[cot].nunique(dropna=False) <= 1
        ]
        if cot_hang_so:
            df = df.drop(columns=cot_hang_so)

        if "nhom_tuoi" in df.columns and "loai_chi_so" in df.columns:
            df = df[
                (df["nhom_tuoi"] == "Age-standardized") & (df["loai_chi_so"] == "Rate")
            ].copy()
        self._kiem_tra_bang_khong_rong(df, "GBD sau khi loc Age-standardized & Rate")

        df["nam"] = pd.to_numeric(df["nam"], errors="coerce").astype("Int64")
        df["gioi_tinh"] = _chuan_hoa_gioi_tinh(df["gioi_tinh"])
        self._canh_bao_cot_toan_thieu(df, self.COT_THEO_DOI_NAN, "GBD")
        return df


class NapWHOCSV(NapDuLieuBase):
    """Nap va loc dung cac chi so WHO can dung tu tep CSV."""

    MA_CHI_SO_MAC_DINH: tuple[str, ...] = (
        "WHOSIS_000001",
        "WHOSIS_000002",
        "GHED_GGHE-D_pc_US_SHA2011",
        "GHED_CHE_pc_US_SHA2011",
    )
    COT_BAT_BUOC: tuple[str, ...] = ("ma_chi_so_who", "nam")
    COT_THEO_DOI_NAN: tuple[str, ...] = (
        "nam",
        "gia_tri_so_who",
        "gia_tri_chuoi_who",
    )

    def __init__(
        self,
        duong_dan: str | Path,
        ma_chi_so: list[str] | tuple[str, ...] | None = None,
    ) -> None:
        """Khoi tao bo nap WHO voi duong dan tep va danh sach ma chi so."""
        super().__init__(duong_dan)
        self.ma_chi_so = (
            tuple(ma_chi_so) if ma_chi_so is not None else self.MA_CHI_SO_MAC_DINH
        )

    def nap(self) -> pd.DataFrame:
        """Doc tep CSV WHO, doi ten cot chuan va loc dung ma chi so."""
        self._kiem_tra_tep()
        df = pd.read_csv(self.duong_dan, encoding="utf-8-sig", low_memory=False)
        self._kiem_tra_bang_khong_rong(df, "WHO")

        df = df.rename(columns=DOI_TEN_WHO)
        self._kiem_tra_cot_bat_buoc(df, self.COT_BAT_BUOC, "WHO")

        if self.ma_chi_so:
            df = df[df["ma_chi_so_who"].isin(self.ma_chi_so)].copy()
        self._kiem_tra_bang_khong_rong(df, "WHO sau khi loc ma chi so")

        df["nam"] = pd.to_numeric(df["nam"], errors="coerce").astype("Int64")
        if "ten_chieu" in df.columns:
            df["gioi_tinh"] = _chuan_hoa_gioi_tinh(df["ten_chieu"])
        self._canh_bao_cot_toan_thieu(df, self.COT_THEO_DOI_NAN, "WHO")
        return df

    def __repr__(self) -> str:
        """Tra ve chuoi bieu dien doi tuong nap WHO."""
        return (
            f"{type(self).__name__}(duong_dan={str(self.duong_dan)!r}, "
            f"so_chi_so={len(self.ma_chi_so)})"
        )


class NapChiSoGiaCSV(NapDuLieuBase):
    """Nap du lieu chi so gia (CPI / GDP deflator) tu tep CSV."""

    COT_BAT_BUOC: tuple[str, ...] = ("nam", "chi_so_gia")
    COT_THEO_DOI_NAN: tuple[str, ...] = ("nam", "chi_so_gia")

    def nap(self) -> pd.DataFrame:
        """Doc tep CSV chi so gia va chuan bi hai cot nam, chi_so_gia."""
        self._kiem_tra_tep()
        df = pd.read_csv(self.duong_dan, encoding="utf-8-sig", low_memory=False)
        self._kiem_tra_bang_khong_rong(df, "chi so gia")

        doi_ten: dict[str, str] = {}
        for cot in df.columns:
            chuan = cot.strip().lower()
            if chuan in ("year", "nam", "year (display)"):
                doi_ten[cot] = "nam"
            elif chuan in ("cpi", "chi_so_gia", "value", "val"):
                doi_ten[cot] = "chi_so_gia"
        df = df.rename(columns=doi_ten)
        self._kiem_tra_cot_bat_buoc(df, self.COT_BAT_BUOC, "chi so gia")

        df["nam"] = pd.to_numeric(df["nam"], errors="coerce").astype("Int64")
        df["chi_so_gia"] = pd.to_numeric(df["chi_so_gia"], errors="coerce")
        self._canh_bao_cot_toan_thieu(df, self.COT_THEO_DOI_NAN, "chi so gia")
        return df


class GhepNguon:
    """Ghep cac nguon du lieu theo khoa (nam, gioi_tinh) qua quan he chua."""

    def __init__(
        self,
        nap_gbd: NapDuLieuBase,
        nap_who: NapDuLieuBase,
        nap_chi_so_gia: NapDuLieuBase | None = None,
        bat_buoc_chi_so_gia: bool = False,
    ) -> None:
        """Nhan cac doi tuong nap du lieu de chuan bi ghep bang."""
        self.nap_gbd = nap_gbd
        self.nap_who = nap_who
        self.nap_chi_so_gia = nap_chi_so_gia
        self.bat_buoc_chi_so_gia = bat_buoc_chi_so_gia
        self.so_khoa_khong_khop: dict[str, int] = {}

    def _tach_bang_who(self, df_who: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
        """Tach chi so WHO co gioi tinh va chi so cap quoc gia theo nam."""
        if "gia_tri_so_who" in df_who.columns:
            cot_gt = "gia_tri_so_who"
        elif "gia_tri_chuoi_who" in df_who.columns:
            cot_gt = "gia_tri_chuoi_who"
        else:
            raise NguonDuLieuError(
                "Bang WHO thieu ca hai cot gia tri: 'gia_tri_so_who' va 'gia_tri_chuoi_who'."
            )

        if "gioi_tinh" in df_who.columns:
            co_gt = df_who[df_who["gioi_tinh"].notna()].copy()
            khong_gt = df_who[df_who["gioi_tinh"].isna()].copy()
        else:
            co_gt = pd.DataFrame(columns=["nam", "gioi_tinh", "ma_chi_so_who", cot_gt])
            khong_gt = df_who.copy()

        if not co_gt.empty:
            who_gt = (
                co_gt.pivot_table(
                    index=["nam", "gioi_tinh"],
                    columns="ma_chi_so_who",
                    values=cot_gt,
                    aggfunc="first",
                )
                .reset_index()
                .rename(columns=ANH_XA_CHI_SO_WHO)
            )
        else:
            who_gt = pd.DataFrame(columns=["nam", "gioi_tinh"])

        if not khong_gt.empty:
            who_nam = (
                khong_gt.pivot_table(
                    index="nam",
                    columns="ma_chi_so_who",
                    values=cot_gt,
                    aggfunc="first",
                )
                .reset_index()
                .rename(columns=ANH_XA_CHI_SO_WHO)
            )
        else:
            who_nam = pd.DataFrame(columns=["nam"])

        return who_gt, who_nam

    def ghep(self) -> pd.DataFrame:
        """Nap, ghep tat ca nguon va ghi nhat ky so khoa khong khop."""
        df_gbd = self.nap_gbd.nap()
        df_who = self.nap_who.nap()
        NapDuLieuBase._kiem_tra_bang_khong_rong(df_gbd, "GBD")
        NapDuLieuBase._kiem_tra_bang_khong_rong(df_who, "WHO")

        who_gt, who_nam = self._tach_bang_who(df_who)

        khoa_gbd = set(zip(df_gbd["nam"], df_gbd["gioi_tinh"]))
        khoa_who = (
            set(zip(who_gt["nam"], who_gt["gioi_tinh"])) if not who_gt.empty else set()
        )
        chi_co_gbd = khoa_gbd - khoa_who
        chi_co_who = khoa_who - khoa_gbd

        self.so_khoa_khong_khop = {
            "gbd_khong_khop_who": len(chi_co_gbd),
            "who_khong_khop_gbd": len(chi_co_who),
        }
        logger.info(
            "Doi chieu khoa (nam, gioi_tinh) GBD vs WHO: "
            "chi co o GBD=%d, chi co o WHO=%d",
            len(chi_co_gbd),
            len(chi_co_who),
        )
        if chi_co_gbd:
            logger.warning(
                "Co %d khoa (nam, gioi_tinh) o GBD khong khop WHO (vd: %s)",
                len(chi_co_gbd),
                _mau_khoa_log(chi_co_gbd),
            )
        if chi_co_who:
            logger.warning(
                "Co %d khoa (nam, gioi_tinh) o WHO khong khop GBD (vd: %s)",
                len(chi_co_who),
                _mau_khoa_log(chi_co_who),
            )

        ket_qua = (
            df_gbd.merge(who_gt, on=["nam", "gioi_tinh"], how="left")
            if not who_gt.empty
            else df_gbd.copy()
        )
        if not who_nam.empty:
            ket_qua = ket_qua.merge(who_nam, on="nam", how="left")

        if self.nap_chi_so_gia is not None:
            try:
                df_cpi = self.nap_chi_so_gia.nap()
            except NguonDuLieuError:
                if self.bat_buoc_chi_so_gia:
                    raise
                logger.warning(
                    "Bo qua nguon chi so gia tuy chon khong co: %s",
                    self.nap_chi_so_gia.duong_dan,
                )
                df_cpi = None

            if df_cpi is not None:
                nam_gbd = set(ket_qua["nam"].dropna())
                nam_cpi = set(df_cpi["nam"].dropna())
                khong_khop_cpi = nam_gbd - nam_cpi
                self.so_khoa_khong_khop["khong_khop_chi_so_gia"] = len(khong_khop_cpi)
                logger.info(
                    "Doi chieu khoa nam voi chi so gia: khong khop=%d",
                    len(khong_khop_cpi),
                )
                ket_qua = ket_qua.merge(df_cpi, on="nam", how="left")

        return ket_qua

    def __repr__(self) -> str:
        """Tra ve chuoi bieu dien doi tuong ghep nguon."""
        return (
            f"{type(self).__name__}(nap_gbd={self.nap_gbd!r}, "
            f"nap_who={self.nap_who!r}, "
            f"nap_chi_so_gia={self.nap_chi_so_gia!r})"
        )


def _tim_tep_gbd(thu_muc_raw: Path) -> Path:
    """Tim tep CSV GBD trong thu muc raw."""
    tep_chuan = thu_muc_raw / "IHME-GBD_2023_DATA-5f64631d-1.csv"
    if tep_chuan.is_file():
        return tep_chuan
    cac_tep = sorted(thu_muc_raw.glob("*GBD*.csv"))
    return cac_tep[0] if cac_tep else tep_chuan


def _tim_tep_who(thu_muc_raw: Path) -> Path:
    """Tim tep CSV WHO trong thu muc raw."""
    tep_chuan = thu_muc_raw / "health_indicators_vnm.csv"
    if tep_chuan.is_file():
        return tep_chuan
    cac_tep = sorted(thu_muc_raw.glob("*who*.csv")) + sorted(
        thu_muc_raw.glob("*health_indicators*.csv")
    )
    return cac_tep[0] if cac_tep else tep_chuan


def nap_du_lieu(
    duong_dan_gbd: str | Path | Any,
    duong_dan_who: str | Path | None = None,
    duong_dan_chi_so_gia: str | Path | None = None,
    ma_chi_so_who: list[str] | tuple[str, ...] | None = None,
) -> pd.DataFrame:
    """Nap va ghep du lieu tu CauHinh, thu muc raw, hoac cac tep CSV cu the."""
    if hasattr(duong_dan_gbd, "duong_dan") and hasattr(duong_dan_gbd, "cac_nguon"):
        cau_hinh = duong_dan_gbd
        nguon_gbd = cau_hinh.cac_nguon.get("gbd", {})
        nguon_who = cau_hinh.cac_nguon.get("who", {})
        nguon_cpi = cau_hinh.cac_nguon.get("chi_so_gia", {})

        tep_gbd = cau_hinh.duong_dan_nguon("gbd")
        tep_who = cau_hinh.duong_dan_nguon("who")
        tep_cpi = cau_hinh.duong_dan_nguon("chi_so_gia") if nguon_cpi else None
        bat_buoc_cpi = bool(nguon_cpi.get("bat_buoc", False))

        if nguon_gbd.get("bat_buoc", True) and not tep_gbd.is_file():
            raise NguonDuLieuError(f"Khong tim thay tep GBD bat buoc: {tep_gbd}")
        if nguon_who.get("bat_buoc", True) and not tep_who.is_file():
            raise NguonDuLieuError(f"Khong tim thay tep WHO bat buoc: {tep_who}")

        nap_gbd = NapGBDCSV(tep_gbd)
        nap_who = NapWHOCSV(tep_who, ma_chi_so=ma_chi_so_who)
        nap_cpi = NapChiSoGiaCSV(tep_cpi) if tep_cpi is not None else None
        return GhepNguon(
            nap_gbd,
            nap_who,
            nap_cpi,
            bat_buoc_chi_so_gia=bat_buoc_cpi,
        ).ghep()

    path_dau = Path(duong_dan_gbd)
    if duong_dan_who is None and path_dau.is_dir():
        tep_gbd = _tim_tep_gbd(path_dau)
        tep_who = _tim_tep_who(path_dau)
        tep_cpi_ung_vien = [
            path_dau.parent / "external" / "chi_so_gia.csv",
            path_dau / "chi_so_gia.csv",
        ]
        tep_cpi = next((p for p in tep_cpi_ung_vien if p.is_file()), None)
        return GhepNguon(
            NapGBDCSV(tep_gbd),
            NapWHOCSV(tep_who, ma_chi_so=ma_chi_so_who),
            NapChiSoGiaCSV(tep_cpi) if tep_cpi is not None else None,
            bat_buoc_chi_so_gia=False,
        ).ghep()

    if duong_dan_who is None:
        raise NguonDuLieuError(
            "Thieu duong_dan_who khi goi nap_du_lieu voi duong dan tep GBD."
        )

    nap_gbd = NapGBDCSV(path_dau)
    nap_who = NapWHOCSV(duong_dan_who, ma_chi_so=ma_chi_so_who)
    nap_cpi = (
        NapChiSoGiaCSV(duong_dan_chi_so_gia)
        if duong_dan_chi_so_gia is not None
        else None
    )
    bo_ghep = GhepNguon(nap_gbd, nap_who, nap_cpi, bat_buoc_chi_so_gia=True)
    return bo_ghep.ghep()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s - %(message)s")
    df_ghep = nap_du_lieu(
        duong_dan_gbd="data/raw/IHME-GBD_2023_DATA-5f64631d-1.csv",
        duong_dan_who="data/raw/health_indicators_vnm.csv",
    )
    print("Kich thuoc bang sau khi ghep:", df_ghep.shape)
    print("Cac cot:", list(df_ghep.columns))
