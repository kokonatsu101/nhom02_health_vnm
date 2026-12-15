"""Nap day du cac nguon, doi ten cot va tao bang ban ghi co cot nguon.

Khau nap khong loc pham vi nghien cuu, khong lam sach gia tri,
khong loai trung va khong ghi tep.

GBD, WHO va chi so gia (neu co) duoc noi theo chieu doc.
Viec chon chi so va ghep theo khoa nam/gioi tinh nam trong
ChuanBiPhanTich cua mo-dun phan_tich.py.
"""

from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from pathlib import Path
from typing import ClassVar

import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import (
    BangRongError,
    CauHinhError,
    CotRongError,
    LoiDuAn,
    NguonDuLieuError,
    ThieuCotError,
)


NHAT_KY = logging.getLogger(__name__)


class NapDuLieuBase(ABC):
    """Giao dien chung cho cac bo nap CSV.

    Thuoc tinh:
        TEN_NGUON: khoa nguon trong cau_hinh.yaml.
        duong_dan: duong dan tep CSV can doc.
    """

    TEN_NGUON: ClassVar[str]

    def __init__(
        self,
        duong_dan: str | Path,
        cau_hinh: CauHinh | None = None,
    ) -> None:
        """Nhan duong dan CSV va cau hinh.

        Tham so:
            duong_dan: duong dan tep nguon.
            cau_hinh: None thi dung cau hinh hien hanh hoac mac dinh.
        """
        self.duong_dan = Path(duong_dan).resolve()
        self._ch = cau_hinh if cau_hinh is not None else CauHinh.mac_dinh()

    def _yeu_cau_cot(
        self,
        bang: pd.DataFrame,
        cac_cot: list[str],
    ) -> None:
        """Kiem tra cac cot bat buoc, kem duong dan trong thong bao loi."""
        thieu = [cot for cot in cac_cot if cot not in bang.columns]
        if thieu:
            raise ThieuCotError(thieu, tep=self.duong_dan)

    def _nhom_cot_can_du_lieu(self) -> list[tuple[str, ...]]:
        """Cac nhom cot, moi nhom phai co it nhat mot o co gia tri.

        Mac dinh moi cot bat buoc la mot nhom rieng. Lop con cai de
        khi nguon co cot duoc phep trong hoan toan.
        """
        return [(cot,) for cot in self._ch.cot_bat_buoc(self.TEN_NGUON)]

    def _yeu_cau_co_du_lieu(self, bang: pd.DataFrame) -> None:
        """Bao loi khi mot nhom cot bat buoc toan gia tri thieu.

        Chi kiem tra, khong sua gia tri trong bang.

        Tham so:
            bang: bang da doi ten cot.

        Ngoai le:
            CotRongError: khi moi o cua mot nhom cot deu thieu.
        """
        ky_hieu = {str(x).strip() for x in self._ch.gia_tri_thieu} | {""}
        cot_rong: list[str] = []

        for nhom in self._nhom_cot_can_du_lieu():
            co_du_lieu = any(
                not bang[cot].str.strip().isin(ky_hieu).all()
                for cot in nhom
                if cot in bang.columns
            )
            if not co_du_lieu:
                cot_rong.extend(nhom)

        if cot_rong:
            raise CotRongError(cot_rong, tep=self.duong_dan)

    def _doc_va_doi_ten(self) -> pd.DataFrame:
        """Doc CSV va doi ten cot theo cau hinh, khong xu ly gia tri.

        Doc cac cot o dang object va khong tu nhan dien ky hieu thieu.
        Nho do, cac chuoi nhu 'NA', 'n/a', '. . .' van duoc chuyen
        nguyen ven sang khau lam sach.

        Tra ve:
            Bang co ten cot da doi, chua them cot nguon.

        Ngoai le:
            NguonDuLieuError: khi tep khong doc duoc.
            BangRongError: khi tep khong co ban ghi.
            ThieuCotError: khi thieu cot bat buoc sau doi ten.
            CotRongError: khi cot bat buoc toan gia tri thieu.
            LoiDuAn: khi ten cot sau doi ten bi trung hoac co cot
                nguon trung voi cot danh dau cua chuong trinh.
        """
        if not self.duong_dan.is_file():
            raise NguonDuLieuError(
                "Khong tim thay tep CSV hoac duong dan khong phai tep.",
                tep=self.duong_dan,
            )

        try:
            bang = pd.read_csv(
                self.duong_dan,
                encoding="utf-8-sig",
                dtype=object,
                keep_default_na=False,
                low_memory=False,
            )
        except pd.errors.EmptyDataError as loi:
            raise BangRongError(tep=self.duong_dan) from loi
        except (OSError, UnicodeError, pd.errors.ParserError) as loi:
            raise NguonDuLieuError(
                f"Khong doc duoc CSV: {loi}",
                tep=self.duong_dan,
            ) from loi

        if bang.empty:
            raise BangRongError(tep=self.duong_dan)

        bang = bang.rename(
            columns=self._ch.doi_ten_cot(self.TEN_NGUON)
        )

        cot_trung = bang.columns[bang.columns.duplicated()].tolist()
        if cot_trung:
            raise LoiDuAn(
                "Ten cot bi trung sau khi doi ten.",
                tep=self.duong_dan,
                cot=cot_trung,
            )

        if "nguon" in bang.columns:
            raise LoiDuAn(
                "Cot nguon duoc danh rieng de danh dau nguon du lieu.",
                tep=self.duong_dan,
                cot="nguon",
            )

        self._yeu_cau_cot(
            bang,
            self._ch.cot_bat_buoc(self.TEN_NGUON),
        )
        self._yeu_cau_co_du_lieu(bang)
        return bang

    def _gan_nguon(self, bang: pd.DataFrame) -> pd.DataFrame:
        """Them cot nguon va ghi nhat ky, khong thay doi so ban ghi."""
        ket = bang.copy()
        ket.insert(0, "nguon", self.TEN_NGUON)

        NHAT_KY.info(
            "[nap %s] tep=%s; vao=%d; ra=%d; loai=0; "
            "giu day du cot va pham vi du lieu",
            self.TEN_NGUON,
            self._ch.duong_dan_tuong_doi(self.duong_dan),
            len(bang),
            len(ket),
        )
        return ket

    @abstractmethod
    def nap(self) -> pd.DataFrame:
        """Doc nguon va tra ve bang co cot nguon, khong ghi tep.

        Tra ve:
            Toan bo ban ghi cua nguon, them cot nguon.
        """

    def __repr__(self) -> str:
        """Bieu dien ngan gon bo nap."""
        return (
            f"{type(self).__name__}"
            f"(duong_dan={str(self.duong_dan)!r})"
        )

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

class NapGBDCSV(NapDuLieuBase):
    """Nap toan bo GBD, giu ca cot hang va moi nhom tuoi/loai chi so."""

    TEN_NGUON = "gbd"

    def nap(self) -> pd.DataFrame:
        """Doc GBD va danh dau nguon.

        Kiem tra cac cot can cho dieu kien loc ve sau, nhung khong
        ap dung dieu kien loc tai buoc nap.

        Tra ve:
            Toan bo ban ghi GBD voi cot nguon bang 'gbd'.
        """
        bang = self._doc_va_doi_ten()

        # Giu cac cot nay de ChuanBiPhanTich loc sau khi lam sach.
        self._yeu_cau_cot(bang, list(self._ch.loc_gbd()))

        return self._gan_nguon(bang)


class NapWHOCSV(NapDuLieuBase):
    """Nap toan bo WHO, giu cac chieu phan loai va noi dung dang chu."""

    TEN_NGUON = "who"

    def _nhom_cot_can_du_lieu(self) -> list[tuple[str, ...]]:
        """WHO chi bat buoc co ma chi so, nam va gia tri.

        Cac cot chieu co the trong khi chi so khong chia theo chieu.
        Gia tri co the nam o cot so hoac cot chuoi (Numeric, Value).
        """
        return [
            ("ma_chi_so_who",),
            ("nam",),
            ("gia_tri_so_who", "gia_tri_chuoi_who"),
        ]

    def nap(self) -> pd.DataFrame:
        """Doc WHO va danh dau nguon.

        Khong loc ma chi so, khong suy gioi tinh tu moi ten_chieu,
        khong xoay bang va khong loai trung theo nam/gioi tinh.

        Tra ve:
            Toan bo ban ghi WHO voi cot nguon bang 'who'.
        """
        bang = self._doc_va_doi_ten()
        dieu_kien = self._ch.nguon("who").get("loc", {})

        # Chi kiem tra luoc do; loc quoc gia o khau phan tich.
        self._yeu_cau_cot(bang, list(dieu_kien))

        return self._gan_nguon(bang)


class GhepNguon:
    """Chua cac bo nap va noi ban ghi nguon theo chieu doc.

    Day la bang luu ban ghi nguon, khong phai bang nghien cuu
    da ghep theo nam/gioi tinh.

    Cac cot khong ap dung cho mot nguon se trong sau khi noi.
    Khau lam sach phai thong ke gia tri thieu theo tung nguon.
    """

    CAC_BO_NAP: ClassVar[dict[str, type[NapDuLieuBase]]] = {
        "gbd": NapGBDCSV,
        "who": NapWHOCSV,
    }

    def __init__(self, cac_bo_nap: list[NapDuLieuBase]) -> None:
        """Nhan danh sach doi tuong nap de thuc hien quan he chua.

        Ngoai le:
            CauHinhError: khi danh sach rong hoac mot nguon bi lap.
        """
        if not cac_bo_nap:
            raise CauHinhError("Khong co nguon du lieu de nap.")

        ten_nguon = [bo.TEN_NGUON for bo in cac_bo_nap]
        if len(ten_nguon) != len(set(ten_nguon)):
            raise CauHinhError(
                "Mot nguon du lieu bi khai bao nhieu lan.",
                cot="nguon",
            )

        self._cac_bo_nap = list(cac_bo_nap)
        self._so_dong_theo_nguon: dict[str, int] = {}

    @property
    def so_dong_theo_nguon(self) -> dict[str, int]:
        """Ban sao so dong cua tung nguon trong lan nap gan nhat."""
        return dict(self._so_dong_theo_nguon)

    @classmethod
    def tu_thu_muc(
        cls,
        duong_dan: str | Path,
        cau_hinh: CauHinh | None = None,
    ) -> GhepNguon:
        """Tao cac bo nap tu thu muc raw va cau hinh.

        Tham so:
            duong_dan: thu muc chua du lieu raw. Duong dan tuong doi
                duoc tinh tu thu_muc_goc cua cau hinh.
            cau_hinh: None thi dung CauHinh.mac_dinh().

        Quy tac duong dan:
            Nguon nam trong raw cua cau hinh duoc tim theo cung
            duong dan con trong thu muc duong_dan truyen vao.
            Nguon ngoai raw, vi du trong external,
            van dung duong dan khai bao trong cau hinh.

        Tra ve:
            Doi tuong GhepNguon chua mot bo nap cho moi nguon co tep.

        Ngoai le:
            CauHinhError: khi nguon hoac loai tep chua duoc ho tro.
            NguonDuLieuError: khi thu muc raw hoac nguon bat buoc
                khong ton tai.
        """
        ch = cau_hinh if cau_hinh is not None else CauHinh.mac_dinh()

        raw = Path(duong_dan)
        if not raw.is_absolute():
            raw = ch.thu_muc_goc / raw
        raw = raw.resolve()

        if not raw.is_dir():
            raise NguonDuLieuError(
                "Duong dan nap phai la thu muc du lieu raw ton tai.",
                tep=raw,
            )

        raw_cau_hinh = ch.duong_dan("raw").resolve()
        cac_bo_nap: list[NapDuLieuBase] = []

        for ten, thong_tin in ch.cac_nguon.items():
            lop_nap = cls.CAC_BO_NAP.get(ten)
            if lop_nap is None:
                raise CauHinhError(
                    "Nguon du lieu chua co lop nap tuong ung.",
                    cot=f"nguon.{ten}",
                )

            if thong_tin["loai"].strip().casefold() != "csv":
                raise CauHinhError(
                    "Bo nap hien tai chi ho tro CSV.",
                    cot=f"nguon.{ten}.loai",
                )

            tep_cau_hinh = ch.duong_dan_nguon(ten).resolve()

            if tep_cau_hinh.is_relative_to(raw_cau_hinh):
                tep = raw / tep_cau_hinh.relative_to(raw_cau_hinh)
            else:
                tep = tep_cau_hinh

            if not tep.exists():
                if thong_tin["bat_buoc"]:
                    raise NguonDuLieuError(
                        "Khong tim thay tep nguon bat buoc.",
                        tep=tep,
                    )

                NHAT_KY.warning(
                    "[nap] bo qua nguon tuy chon %s vi khong co tep: %s",
                    ten,
                    ch.duong_dan_tuong_doi(tep),
                )
                continue

            # Nguon tuy chon co tep nhung tep hong van phai bao loi,
            # khong am tham bo qua.
            cac_bo_nap.append(lop_nap(tep, ch))

        return cls(cac_bo_nap)

    @classmethod
    def tu_tep(
        cls,
        duong_dan: str | Path,
        cau_hinh: CauHinh | None = None,
    ) -> GhepNguon:
        """Tao bo nap cho mot tep CSV, nhan dien nguon theo ten cot.

        Nguon duoc chon la nguon dau tien co du cac cot goc trong
        doi_ten_cot.<nguon> (hoac du cot.<nguon> neu anh xa rong).

        Tham so:
            duong_dan: tep CSV. Duong dan tuong doi tinh tu
                thu_muc_goc cua cau hinh.
            cau_hinh: None thi dung CauHinh.mac_dinh().

        Tra ve:
            Doi tuong GhepNguon chua dung mot bo nap.

        Ngoai le:
            NguonDuLieuError: khi khong doc duoc tieu de cua tep
                hoac ten cot khong khop nguon nao.
        """
        ch = cau_hinh if cau_hinh is not None else CauHinh.mac_dinh()

        tep = Path(duong_dan)
        if not tep.is_absolute():
            tep = ch.thu_muc_goc / tep
        tep = tep.resolve()

        try:
            tieu_de = set(
                pd.read_csv(tep, nrows=0, encoding="utf-8-sig").columns
            )
        except pd.errors.EmptyDataError as loi:
            raise BangRongError(tep=tep) from loi
        except (OSError, UnicodeError, pd.errors.ParserError) as loi:
            raise NguonDuLieuError(
                f"Khong doc duoc tieu de CSV: {loi}",
                tep=tep,
            ) from loi

        for ten in ch.cac_nguon:
            lop_nap = cls.CAC_BO_NAP.get(ten)
            if lop_nap is None:
                continue
            cot_goc = set(ch.doi_ten_cot(ten)) or set(ch.cot_bat_buoc(ten))
            if cot_goc and cot_goc <= tieu_de:
                return cls([lop_nap(tep, ch)])

        raise NguonDuLieuError(
            "Ten cot cua tep khong khop nguon nao trong cau hinh.",
            tep=tep,
        )

    def ghep(self) -> pd.DataFrame:
        """Nap cac nguon va noi ban ghi, khong ghep theo khoa nghien cuu.

        Tra ve:
            DataFrame co cot nguon, giu nguyen so ban ghi cua
            cac nguon da doc va giu moi cot sau doi ten.

        Ngoai le:
            LoiDuAn: khi ket qua nap khong dung cau truc.
            BangRongError: khi mot nguon khong co ban ghi.
        """
        self._so_dong_theo_nguon = {}
        cac_bang: list[pd.DataFrame] = []
        so_dong: dict[str, int] = {}

        for bo in self._cac_bo_nap:
            bang = bo.nap()

            if not isinstance(bang, pd.DataFrame):
                raise LoiDuAn(
                    "Bo nap phai tra ve DataFrame.",
                    tep=bo.duong_dan,
                )
            if bang.empty:
                raise BangRongError(tep=bo.duong_dan)
            if "nguon" not in bang.columns:
                raise ThieuCotError("nguon", tep=bo.duong_dan)
            if not bang["nguon"].eq(bo.TEN_NGUON).all():
                raise LoiDuAn(
                    "Nhan nguon khong khop bo nap.",
                    tep=bo.duong_dan,
                    cot="nguon",
                )

            cac_bang.append(bang)
            so_dong[bo.TEN_NGUON] = len(bang)

        ket = pd.concat(
            cac_bang,
            axis=0,
            ignore_index=True,
            sort=False,
        )

        if len(ket) != sum(so_dong.values()):
            raise LoiDuAn(
                "So dong sau noi khong bang tong so ban ghi nguon."
            )

        self._so_dong_theo_nguon = so_dong

        NHAT_KY.info(
            "[nap] noi ban ghi theo nguon=%s; ra=%d dong, %d cot; "
            "khong loc, khong loai trung, khong nhan ban ban ghi",
            self._so_dong_theo_nguon,
            len(ket),
            len(ket.columns),
        )
        NHAT_KY.info(
            "[nap] so dong nay la so ban ghi nguon da noi; "
            "khong phai so dong bang nghien cuu sau ghep theo khoa"
        )

        return ket

    def __repr__(self) -> str:
        """Bieu dien cac bo nap duoc chua trong doi tuong."""
        return f"GhepNguon(cac_bo_nap={self._cac_bo_nap!r})"


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Nap day du cac nguon va tra ve bang ban ghi co cot nguon.

    Tham so:
        duong_dan: thu muc raw (nap moi nguon khai bao trong cau hinh)
            hoac mot tep CSV (nguon nhan dien theo ten cot).

    Tra ve:
        DataFrame noi cac ban ghi GBD, WHO va chi so gia neu co.
        Khong loc pham vi nghien cuu, khong lam sach va khong ghi tep.

    Ngoai le:
        CauHinhError: khi cau hinh nguon khong hop le.
        NguonDuLieuError: khi khong doc duoc nguon.
        BangRongError: khi nguon khong co ban ghi.
        ThieuCotError: khi nguon thieu cot bat buoc.
        CotRongError: khi cot bat buoc toan gia tri thieu.
        LoiDuAn: khi cau truc bang khong hop le.
    """
    if Path(duong_dan).suffix.lower() == ".csv":
        return GhepNguon.tu_tep(duong_dan).ghep()
    return GhepNguon.tu_thu_muc(duong_dan).ghep()
