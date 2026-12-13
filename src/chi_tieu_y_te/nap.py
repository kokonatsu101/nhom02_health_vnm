"""Doc day du cac nguon va tap hop ban ghi, khong loc pham vi phan tich."""

from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from pathlib import Path

import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import (
    BangRongError,
    CauHinhError,
    NguonDuLieuError,
    ThieuCotError,
)


NHAT_KY = logging.getLogger(__name__)


class NapDuLieuBase(ABC):
    """Giao dien chung cua cac bo nap."""

    def __init__(
        self,
        duong_dan: str | Path,
        cau_hinh: CauHinh | None = None,
    ) -> None:
        """Nhan duong dan tep va cau hinh."""
        self.cau_hinh = cau_hinh if cau_hinh is not None else CauHinh.mac_dinh()
        self.duong_dan = Path(duong_dan)
        if not self.duong_dan.is_absolute():
            self.duong_dan = self.cau_hinh.thu_muc_goc / self.duong_dan

    @abstractmethod
    def nap(self) -> pd.DataFrame:
        """Tra ve ban ghi cua nguon, khong ghi tep."""

    def __repr__(self) -> str:
        """Mo ta bo nap va tep nguon."""
        return f"{type(self).__name__}(duong_dan={str(self.duong_dan)!r})"

    def _doc(self, ten_nguon: str) -> pd.DataFrame:
        if not self.duong_dan.is_file():
            raise NguonDuLieuError("Khong tim thay tep nguon.", tep=self.duong_dan)

        try:
            bang = pd.read_csv(
                self.duong_dan,
                encoding="utf-8-sig",
                dtype="string",
                keep_default_na=False,
                low_memory=False,
            )
        except pd.errors.EmptyDataError as loi:
            raise BangRongError(tep=self.duong_dan) from loi
        except (OSError, UnicodeError, pd.errors.ParserError) as loi:
            raise NguonDuLieuError(
                f"Khong doc duoc CSV: {loi}", tep=self.duong_dan
            ) from loi

        if bang.empty:
            raise BangRongError(tep=self.duong_dan)

        bang.columns = bang.columns.str.strip()
        bang = bang.rename(columns=self.cau_hinh.doi_ten_cot(ten_nguon))

        if bang.columns.duplicated().any():
            raise NguonDuLieuError(
                "Ten cot trung sau khi doi ten.", tep=self.duong_dan
            )
        if "nguon" in bang.columns:
            raise NguonDuLieuError(
                "Cot nguon duoc danh rieng cho chuong trinh.", tep=self.duong_dan
            )

        thieu = [
            cot for cot in self.cau_hinh.cot_bat_buoc(ten_nguon)
            if cot not in bang.columns
        ]
        if thieu:
            raise ThieuCotError(thieu, tep=self.duong_dan)

        bang.insert(0, "nguon", ten_nguon)
        NHAT_KY.info(
            "[nap %s] vao=%d ra=%d loai=0; giu toan bo pham vi nguon",
            ten_nguon, len(bang), len(bang),
        )
        return bang


class NapGBDCSV(NapDuLieuBase):
    """Doc day du GBD, giu cac nam, nhom tuoi, nguyen nhan va loai chi so."""

    def nap(self) -> pd.DataFrame:
        """Tra ve bang GBD da doi ten cot."""
        return self._doc("gbd")


class NapWHOCSV(NapDuLieuBase):
    """Doc day du WHO, chua chon rieng cac chi so nghien cuu."""

    def nap(self) -> pd.DataFrame:
        """Tra ve bang WHO da doi ten cot."""
        return self._doc("who")


class NapChiSoGiaCSV(NapDuLieuBase):
    """Doc bang chi so gia neu co."""

    def nap(self) -> pd.DataFrame:
        """Tra ve bang gia, chua loc khoang nam."""
        return self._doc("chi_so_gia")


class GhepNguon:
    """Tap hop cac ban ghi vao bang dai co cot nhan dien nguon."""

    def __init__(
        self,
        nap_gbd: NapDuLieuBase,
        nap_who: NapDuLieuBase,
        nap_chi_so_gia: NapDuLieuBase | None = None,
    ) -> None:
        """Nhan cac doi tuong nap qua quan he chua."""
        self.nap_gbd = nap_gbd
        self.nap_who = nap_who
        self.nap_chi_so_gia = nap_chi_so_gia

    @classmethod
    def tu_cau_hinh(
        cls,
        duong_dan: str | Path,
        ch: CauHinh,
    ) -> GhepNguon:
        """Tao cac bo nap tu thu muc raw va cau hinh."""
        raw = Path(duong_dan)
        if not raw.is_absolute():
            raw = ch.thu_muc_goc / raw
        if not raw.is_dir():
            raise NguonDuLieuError("Khong tim thay thu muc raw.", tep=raw)

        cac_tep = {}
        for ten in ("gbd", "who"):
            try:
                tuong_doi = ch.duong_dan_nguon(ten).resolve().relative_to(
                    ch.duong_dan("raw").resolve()
                )
            except ValueError as loi:
                raise CauHinhError(
                    "Nguon GBD/WHO phai nam trong raw.",
                    cot=f"nguon.{ten}.duong_dan",
                ) from loi
            cac_tep[ten] = raw / tuong_doi

        nap_gia = None
        if "chi_so_gia" in ch.cac_nguon:
            nguon = ch.nguon("chi_so_gia")
            tep = ch.duong_dan_nguon("chi_so_gia")
            if tep.exists() or nguon["bat_buoc"]:
                nap_gia = NapChiSoGiaCSV(tep, ch)
            else:
                NHAT_KY.info("[nap] bo qua nguon gia tuy chon khong co: %s", tep)

        return cls(
            NapGBDCSV(cac_tep["gbd"], ch),
            NapWHOCSV(cac_tep["who"], ch),
            nap_gia,
        )

    def ghep(self) -> pd.DataFrame:
        """Tap hop ban ghi, khong ghep nhieu-nhieu cac quan sat khac y nghia.

        Tra ve:
            DataFrame dang dai co cot nguon, khong ghi tep.
        """
        cac_bang = [self.nap_gbd.nap(), self.nap_who.nap()]
        if self.nap_chi_so_gia is not None:
            cac_bang.append(self.nap_chi_so_gia.nap())

        ket = pd.concat(cac_bang, ignore_index=True, sort=False)
        NHAT_KY.info(
            "[tap-hop] vao=%d ra=%d loai=0; "
            "day la bang ban ghi nguon, chua phai bang ghep phan tich",
            sum(len(bang) for bang in cac_bang), len(ket),
        )
        return ket

    def __repr__(self) -> str:
        """Mo ta cac bo nap duoc chua."""
        return (
            f"GhepNguon(gbd={self.nap_gbd!r}, who={self.nap_who!r}, "
            f"gia={self.nap_chi_so_gia!r})"
        )


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Doc day du cac nguon va tra ve bang ban ghi nguon.

    Tham so:
        duong_dan: thu muc raw.

    Tra ve:
        Bang dai co cot nguon.

    Ngoai le:
        LoiDuAn: khi nguon hoac cau hinh khong hop le.
    """
    return GhepNguon.tu_cau_hinh(duong_dan, CauHinh.mac_dinh()).ghep()
