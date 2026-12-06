"""Mo-dun nap va ghep cac nguon du lieu GBD, WHO va chi so gia."""

import logging
from abc import ABC, abstractmethod
from pathlib import Path

import pandas as pd

try:
    from .lop_co_so import NguonDuLieuError
except ImportError:

    class NguonDuLieuError(Exception):
        """Loi du phong khi lop_co_so.py chua khai bao NguonDuLieuError."""


logger = logging.getLogger(__name__)


class NapDuLieuBase(ABC):
    """Lop truu tuong lam giao dien chung cho moi nguon du lieu."""

    def __init__(self, duong_dan: str | Path) -> None:
        """Khoi tao bo nap voi duong dan tep nguon."""
        self.duong_dan = Path(duong_dan)

    def _kiem_tra_tep(self) -> None:
        """Kiem tra tep ton tai, bao NguonDuLieuError neu khong tim thay."""
        if not self.duong_dan.is_file():
            raise NguonDuLieuError(f"Khong tim thay tep du lieu: {self.duong_dan}")

    @abstractmethod
    def nap(self) -> pd.DataFrame:
        """Doc va tra ve DataFrame tu nguon du lieu."""

    def __repr__(self) -> str:
        """Tra ve chuoi bieu dien doi tuong nap du lieu."""
        return f"{type(self).__name__}(duong_dan={str(self.duong_dan)!r})"


class NapGBDCSV(NapDuLieuBase):
    """Nap du lieu ganh nang benh tat GBD tu tep CSV."""

    def nap(self) -> pd.DataFrame:
        """Doc tep CSV GBD va chuan bi cot khoa (nam, gioi_tinh)."""
        self._kiem_tra_tep()
        df = pd.read_csv(self.duong_dan, encoding="utf-8-sig", low_memory=False)
        df = df.rename(columns={"year": "nam", "sex_name": "gioi_tinh"})
        df["nam"] = pd.to_numeric(df["nam"], errors="coerce").astype("Int64")
        df["gioi_tinh"] = (
            df["gioi_tinh"].astype(str).str.strip().replace({"Both sexes": "Both"})
        )
        return df


class NapWHOCSV(NapDuLieuBase):
    """Nap va loc dung cac chi so WHO can dung tu tep CSV."""

    MA_CHI_SO_MAC_DINH: tuple[str, ...] = (
        "WHOSIS_000001",
        "WHOSIS_000002",
        "GHED_GGHE-D_pc_US_SHA2011",
        "GHED_CHE_pc_US_SHA2011",
        "GHED_GGHE-DCHE_SHA2011",
        "GHED_GGHE-DGGE_SHA2011",
        "GHED_OOPSCHE_SHA2011",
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
        """Doc tep CSV WHO, loc dung ma chi so va chuan bi cot khoa."""
        self._kiem_tra_tep()
        df = pd.read_csv(self.duong_dan, encoding="utf-8-sig", low_memory=False)
        if self.ma_chi_so:
            df = df[df["GHO (CODE)"].isin(self.ma_chi_so)].copy()
        df = df.rename(
            columns={
                "YEAR (DISPLAY)": "nam",
                "DIMENSION (NAME)": "gioi_tinh",
            }
        )
        df["nam"] = pd.to_numeric(df["nam"], errors="coerce").astype("Int64")
        if "gioi_tinh" in df.columns:
            df["gioi_tinh"] = (
                df["gioi_tinh"]
                .where(df["gioi_tinh"].notna(), None)
                .replace({"Both sexes": "Both"})
            )
        return df

    def __repr__(self) -> str:
        """Tra ve chuoi bieu dien doi tuong nap WHO."""
        return (
            f"{type(self).__name__}(duong_dan={str(self.duong_dan)!r}, "
            f"so_chi_so={len(self.ma_chi_so)})"
        )


class NapChiSoGiaCSV(NapDuLieuBase):
    """Nap du lieu chi so gia (CPI) tu tep CSV."""

    def nap(self) -> pd.DataFrame:
        """Doc tep CSV chi so gia va chuan bi cot nam."""
        self._kiem_tra_tep()
        df = pd.read_csv(self.duong_dan, encoding="utf-8-sig", low_memory=False)
        doi_ten: dict[str, str] = {}
        for cot in df.columns:
            chuan = cot.strip().lower()
            if chuan in ("year", "nam", "year (display)"):
                doi_ten[cot] = "nam"
            elif chuan in ("cpi", "chi_so_gia", "value", "val"):
                doi_ten[cot] = "chi_so_gia"
        df = df.rename(columns=doi_ten)
        if "nam" in df.columns:
            df["nam"] = pd.to_numeric(df["nam"], errors="coerce").astype("Int64")
        return df


class GhepNguon:
    """Ghep cac nguon du lieu theo khoa (nam, gioi_tinh) qua quan he chua."""

    def __init__(
        self,
        nap_gbd: NapDuLieuBase,
        nap_who: NapDuLieuBase,
        nap_chi_so_gia: NapDuLieuBase | None = None,
    ) -> None:
        """Nhan cac doi tuong nap du lieu de chuan bi ghep bang."""
        self.nap_gbd = nap_gbd
        self.nap_who = nap_who
        self.nap_chi_so_gia = nap_chi_so_gia
        self.so_khoa_khong_khop: dict[str, int] = {}

    def _tach_bang_who(self, df_who: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
        """Tach chi so WHO co gioi tinh va chi so cap quoc gia theo nam."""
        cot_gt = "Numeric" if "Numeric" in df_who.columns else "Value"
        co_gt = df_who[df_who["gioi_tinh"].notna()].copy()
        khong_gt = df_who[df_who["gioi_tinh"].isna()].copy()

        if not co_gt.empty:
            who_gt = co_gt.pivot_table(
                index=["nam", "gioi_tinh"],
                columns="GHO (CODE)",
                values=cot_gt,
                aggfunc="first",
            ).reset_index()
        else:
            who_gt = pd.DataFrame(columns=["nam", "gioi_tinh"])

        if not khong_gt.empty:
            who_nam = khong_gt.pivot_table(
                index="nam",
                columns="GHO (CODE)",
                values=cot_gt,
                aggfunc="first",
            ).reset_index()
        else:
            who_nam = pd.DataFrame(columns=["nam"])

        return who_gt, who_nam

    def ghep(self) -> pd.DataFrame:
        """Nap, ghep tat ca nguon va ghi nhat ky so khoa khong khop."""
        df_gbd = self.nap_gbd.nap()
        df_who = self.nap_who.nap()
        who_gt, who_nam = self._tach_bang_who(df_who)

        khoa_gbd = set(zip(df_gbd["nam"], df_gbd["gioi_tinh"]))
        khoa_who = set(zip(who_gt["nam"], who_gt["gioi_tinh"]))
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
                sorted(chi_co_gbd)[:5],
            )
        if chi_co_who:
            logger.warning(
                "Co %d khoa (nam, gioi_tinh) o WHO khong khop GBD (vd: %s)",
                len(chi_co_who),
                sorted(chi_co_who)[:5],
            )

        ket_qua = df_gbd.merge(who_gt, on=["nam", "gioi_tinh"], how="left")
        if not who_nam.empty:
            ket_qua = ket_qua.merge(who_nam, on="nam", how="left")

        if self.nap_chi_so_gia is not None:
            df_cpi = self.nap_chi_so_gia.nap()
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


def nap_du_lieu(
    duong_dan_gbd: str | Path,
    duong_dan_who: str | Path,
    duong_dan_chi_so_gia: str | Path | None = None,
    ma_chi_so_who: list[str] | tuple[str, ...] | None = None,
) -> pd.DataFrame:
    """Tao cac doi tuong nap, ghep nguon va tra ve mot bang da ghep."""
    nap_gbd = NapGBDCSV(duong_dan_gbd)
    nap_who = NapWHOCSV(duong_dan_who, ma_chi_so=ma_chi_so_who)
    nap_cpi = (
        NapChiSoGiaCSV(duong_dan_chi_so_gia)
        if duong_dan_chi_so_gia is not None
        else None
    )
    bo_ghep = GhepNguon(nap_gbd, nap_who, nap_cpi)
    return bo_ghep.ghep()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s - %(message)s")
    df_ghep = nap_du_lieu(
        duong_dan_gbd="data/raw/IHME-GBD_2023_DATA-5f64631d-1.csv",
        duong_dan_who="data/raw/health_indicators_vnm.csv",
    )
    print("Kich thuoc bang sau khi ghep:", df_ghep.shape)
    print("Cac cot:", list(df_ghep.columns))
