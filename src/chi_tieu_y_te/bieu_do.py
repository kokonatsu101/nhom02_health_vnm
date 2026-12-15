"""Ve nam hinh phuc vu cau hoi nghien cuu suc khoe Viet Nam.

Hinh 1: tuoi tho va DALY tat ca nguyen nhan theo nam.
Hinh 2: chi y te cong va ty le thay doi theo nam.
Hinh 3: thay doi tuoi tho va cac nam duoc danh dau.
Hinh 4: dong gop nhom benh tai cac nam tuoi tho tang cham du chi tang.
Hinh 5: doi chieu thay doi tuoi tho va thay doi DALY.

Hinh chi chua tieu de, truc, don vi, chu giai va nhan nam.
Nhan xet va ket luan duoc trinh bay trong bao cao.
"""

from __future__ import annotations

import logging
from pathlib import Path, PureWindowsPath

import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle
from matplotlib.ticker import FuncFormatter, MaxNLocator

from .cau_hinh import CauHinh
from .lop_co_so import (
    BangRongError,
    CauHinhError,
    CotRongError,
    LoiDuAn,
    ThieuCotError,
)
from .phan_tich import PhanTichChiYTe


NHAT_KY = logging.getLogger(__name__)
KIEU_GACH = ("", "//", "..", "xx")


class VeBieuDo:
    """Nhan doi tuong phan tich va tao nam hinh."""

    SO_HINH = 5

    def __init__(
        self,
        phan_tich: PhanTichChiYTe,
        cau_hinh: CauHinh | None = None,
    ) -> None:
        """Nhan doi tuong phan tich va cau hinh.

        Tham so:
            phan_tich: doi tuong PhanTichChiYTe da khoi tao.
            cau_hinh: None thi lay tu phan_tich hoac cau hinh mac dinh.

        Ngoai le:
            CauHinhError: khi cau hinh bieu do khong hop le.
        """
        self._phan_tich = phan_tich
        ch = cau_hinh
        if ch is None:
            ch = phan_tich.tham_so.cau_hinh

        self._ch = ch if ch is not None else CauHinh.mac_dinh()
        self._thiet_lap = self._ch.tham_so("bieu_do")
        self._kiem_tra_cau_hinh()

    def __repr__(self) -> str:
        """Bieu dien ngan gon bo ve: so hinh va doi tuong phan tich."""
        return (
            f"VeBieuDo(so_hinh={len(self._thiet_lap['ten_tep'])}, "
            f"phan_tich={self._phan_tich!r})"
        )

    @classmethod
    def tu_tep_cau_hinh(
        cls,
        df: pd.DataFrame,
        duong_dan: str | Path | None = None,
    ) -> VeBieuDo:
        """Tao bo ve tu bang sach va tep cau hinh.

        Tham so:
            df: bang sach day du hoac bang nghien cuu da chuan bi.
            duong_dan: tep YAML; None thi dung cau hinh hien hanh.

        Tra ve:
            Doi tuong VeBieuDo.

        Ngoai le:
            LoiDuAn: khi cau hinh hoac du lieu khong hop le.
        """
        pt = PhanTichChiYTe.tu_tep_cau_hinh(df, duong_dan)
        return cls(pt)

    def _kiem_tra_cau_hinh(self) -> None:
        muc = self._thiet_lap
        if not isinstance(muc, dict):
            raise CauHinhError("tham_so.bieu_do phai la tu dien.")

        ten_tep = muc.get("ten_tep")
        if (
            not isinstance(ten_tep, list)
            or len(ten_tep) != self.SO_HINH
            or not all(
                isinstance(ten, str) and ten.strip()
                for ten in ten_tep
            )
        ):
            raise CauHinhError("Can dung nam ten tep PNG.")

        if len({ten.casefold() for ten in ten_tep}) != self.SO_HINH:
            raise CauHinhError("Ten tep hinh bi trung.")

        for ten in ten_tep:
            if (
                Path(ten).name != ten
                or PureWindowsPath(ten).drive
                or "\\" in ten
                or "\x00" in ten
                or Path(ten).suffix.lower() != ".png"
            ):
                raise CauHinhError(
                    "Chi khai bao ten tep PNG, khong kem duong dan."
                )

        for khoa in ("nhan_gioi_tinh", "nhan_nhom_benh"):
            tra = muc.get(khoa)
            if not isinstance(tra, dict) or not all(
                isinstance(k, str) and isinstance(v, str)
                for k, v in tra.items()
            ):
                raise CauHinhError("Bang nhan khong hop le.", cot=khoa)

        if self._phan_tich.tham_so.dpi_hinh < CauHinh.DPI_TOI_THIEU:
            raise CauHinhError("DPI phai tu 150 tro len.")

    def _nhan_gioi(self, gioi: str) -> str:
        return self._thiet_lap["nhan_gioi_tinh"].get(gioi, str(gioi))

    def _mau_gioi(self, gioi: str) -> str:
        cac_gioi = list(self._phan_tich.tham_so.gioi_tinh)
        vi_tri = cac_gioi.index(gioi) if gioi in cac_gioi else 0
        return f"C{vi_tri % 10}"

    @staticmethod
    def _kiem_tra_bang(
        bang: pd.DataFrame,
        cac_cot: list[str],
        cho_rong: bool = False,
    ) -> None:
        if not isinstance(bang, pd.DataFrame):
            raise LoiDuAn("Du lieu ve phai la DataFrame.")
        if bang.columns.duplicated().any():
            raise LoiDuAn("Bang ve co ten cot trung.")

        thieu = [cot for cot in cac_cot if cot not in bang.columns]
        if thieu:
            raise ThieuCotError(thieu)

        if bang.empty and not cho_rong:
            raise BangRongError()

    @staticmethod
    def _kiem_tra_so(
        cot: pd.Series,
        ten: str,
        cho_toan_thieu: bool = False,
    ) -> None:
        if cot.isna().all():
            if cho_toan_thieu:
                return
            raise CotRongError(ten)

        if not pd.api.types.is_numeric_dtype(cot):
            raise LoiDuAn("Cot ve phai la so.", cot=ten)

        so = cot.dropna().to_numpy(dtype=float)
        if not np.isfinite(so).all():
            raise LoiDuAn("Cot ve co gia tri vo han.", cot=ten)

    @staticmethod
    def _kiem_tra_co(bang: pd.DataFrame, cac_cot: list[str]) -> None:
        for cot in cac_cot:
            if not pd.api.types.is_bool_dtype(bang[cot]):
                raise LoiDuAn(
                    "Cot danh dau phai la boolean.",
                    cot=cot,
                )

    def _kiem_tra_khoa(self, bang: pd.DataFrame) -> None:
        ts = self._phan_tich.tham_so
        khoa = [ts.cot_nam, ts.cot_gioi_tinh]
        self._kiem_tra_bang(bang, khoa)

        if bang[khoa].isna().any().any():
            raise LoiDuAn("Khoa ve co gia tri thieu.", cot=khoa)

        nam = pd.to_numeric(bang[ts.cot_nam], errors="coerce")
        if (
            nam.isna().any()
            or not np.isfinite(nam.to_numpy(dtype=float)).all()
            or not nam.mod(1).eq(0).all()
        ):
            raise LoiDuAn("Nam ve khong hop le.", cot=ts.cot_nam)

        khoa_chuan = pd.DataFrame({
            ts.cot_nam: nam,
            ts.cot_gioi_tinh: bang[ts.cot_gioi_tinh],
        })
        if khoa_chuan.duplicated().any():
            raise LoiDuAn(
                "Bang ve trung khoa nam va gioi tinh.",
                cot=khoa,
            )

    def _cac_gioi(self, bang: pd.DataFrame) -> list[str]:
        ts = self._phan_tich.tham_so
        if bang[ts.cot_gioi_tinh].isna().any():
            raise LoiDuAn(
                "Gioi tinh ve khong duoc thieu.",
                cot=ts.cot_gioi_tinh,
            )

        co = set(bang[ts.cot_gioi_tinh])
        du = co - set(ts.gioi_tinh)
        if du:
            raise LoiDuAn(
                "Gioi tinh ve khong khop cau hinh.",
                cot=ts.cot_gioi_tinh,
            )

        return [gioi for gioi in ts.gioi_tinh if gioi in co]

    def _kiem_tra_cau_hinh(self) -> None:
        muc = self._thiet_lap
        if not isinstance(muc, dict):
            raise CauHinhError("tham_so.bieu_do phai la tu dien.")

        ten_tep = muc.get("ten_tep")
        if (
            not isinstance(ten_tep, list)
            or len(ten_tep) != 4
            or not all(isinstance(ten, str) for ten in ten_tep)
        ):
            raise CauHinhError("Can bon ten tep PNG.")
        if len({ten.casefold() for ten in ten_tep}) != 4:
            raise CauHinhError("Ten tep hinh bi trung.")

        for ten in ten_tep:
            if (
                Path(ten).name != ten
                or PureWindowsPath(ten).drive
                or "\\" in ten
                or "\x00" in ten
                or Path(ten).suffix.lower() != ".png"
            ):
                raise CauHinhError("Chi khai bao ten tep PNG, khong kem duong dan.")

        for khoa in ("nhan_gioi_tinh", "nhan_nhom_benh"):
            tra = muc.get(khoa)
            if not isinstance(tra, dict) or not all(
                isinstance(k, str) and isinstance(v, str)
                for k, v in tra.items()
            ):
                raise CauHinhError("Bang nhan khong hop le.", cot=khoa)

        if self._phan_tich.tham_so.dpi_hinh < CauHinh.DPI_TOI_THIEU:
            raise CauHinhError("DPI phai tu 150 tro len.")

    def _nhan_gioi(self, gioi: str) -> str:
        return self._thiet_lap["nhan_gioi_tinh"].get(gioi, str(gioi))

    @staticmethod
    def _kiem_tra_bang(bang: pd.DataFrame, cac_cot: list[str]) -> None:
        if not isinstance(bang, pd.DataFrame):
            raise LoiDuAn("Du lieu ve phai la DataFrame.")
        if bang.empty:
            raise BangRongError()
        if bang.columns.duplicated().any():
            raise LoiDuAn("Bang ve co ten cot trung.")
        thieu = [cot for cot in cac_cot if cot not in bang.columns]
        if thieu:
            raise ThieuCotError(thieu)

    @staticmethod
    def _kiem_tra_so(cot: pd.Series, ten: str) -> None:
        if cot.isna().all():
            raise CotRongError(ten)
        if not pd.api.types.is_numeric_dtype(cot):
            raise LoiDuAn("Cot ve phai la so.", cot=ten)
        if not np.isfinite(cot.dropna().to_numpy(dtype=float)).all():
            raise LoiDuAn("Cot ve co gia tri vo han.", cot=ten)

    @staticmethod
    def _chuoi_nam(
        bang: pd.DataFrame,
        cot_nam: str,
        cot_gia_tri: str,
    ) -> pd.Series:
        nam = pd.to_numeric(bang[cot_nam], errors="coerce")
        if (
            nam.isna().any()
            or not np.isfinite(nam.to_numpy(dtype=float)).all()
            or not nam.mod(1).eq(0).all()
            or nam.duplicated().any()
        ):
            raise LoiDuAn("Nam trong chuoi thieu, sai hoac trung.", cot=cot_nam)

        chuoi = pd.Series(
            bang[cot_gia_tri].to_numpy(dtype=float, na_value=np.nan),
            index=nam.astype("int64").to_numpy(),
        ).sort_index()
        return chuoi.reindex(
            range(int(chuoi.index.min()), int(chuoi.index.max()) + 1)
        )

    @staticmethod
    def _chuoi_nam(
        bang: pd.DataFrame,
        cot_nam: str,
        cot_gia_tri: str,
    ) -> pd.Series:
        nam = pd.to_numeric(bang[cot_nam], errors="coerce")
        if (
            nam.isna().any()
            or not np.isfinite(nam.to_numpy(dtype=float)).all()
            or not nam.mod(1).eq(0).all()
            or nam.duplicated().any()
        ):
            raise LoiDuAn(
                "Nam trong chuoi thieu, sai hoac trung.",
                cot=cot_nam,
            )

        chuoi = pd.Series(
            bang[cot_gia_tri].to_numpy(
                dtype=float,
                na_value=np.nan,
            ),
            index=nam.astype("int64").to_numpy(),
        ).sort_index()

        return chuoi.reindex(
            range(int(chuoi.index.min()), int(chuoi.index.max()) + 1)
        )

    @staticmethod
    def _nguong(nhom: pd.DataFrame, cot: str) -> float | None:
        gia_tri = nhom[cot].dropna().unique()
        if len(gia_tri) > 1:
            raise LoiDuAn(
                "Nguong khong nhat quan trong cung gioi.",
                cot=cot,
            )
        if len(gia_tri) == 0:
            return None
        return float(gia_tri[0])

    @staticmethod
    def _truc_nam(truc) -> None:
        truc.set_xlabel("Năm")
        truc.xaxis.set_major_locator(MaxNLocator(integer=True))
        truc.grid(alpha=0.25)

    @staticmethod
    def _danh_dau_thieu(truc, x, nhan: str = "Thiếu dữ liệu") -> None:
        """Danh dau thieu theo toa do tuong doi, khong gia tao gia tri 0."""
        x = np.asarray(x)
        if len(x) == 0:
            return
        truc.plot(
            x,
            np.full(len(x), 0.025),
            marker="x",
            linestyle="none",
            color="black",
            transform=truc.get_xaxis_transform(),
            label=nhan,
        )

    def ve_tuoi_tho(self, bang: pd.DataFrame) -> Figure:
        """Ve hinh 1: tuoi tho va DALY tong theo nam.

        Tham so:
            bang: ket qua PhanTichChiYTe.tinh_thay_doi().

        Tra ve:
            Figure gom hai truc, chua ghi tep.
        """
        ts = self._phan_tich.tham_so
        cot_daly = "daly_chuan_hoa_tuoi_tat_ca"
        self._kiem_tra_bang(
            bang,
            [ts.cot_nam, ts.cot_gioi_tinh, "tuoi_tho", cot_daly],
        )
        self._kiem_tra_khoa(bang)
        self._kiem_tra_so(bang["tuoi_tho"], "tuoi_tho")
        self._kiem_tra_so(bang[cot_daly], cot_daly)

        hinh = Figure(figsize=(10, 7), layout="constrained")
        truc_tuoi, truc_daly = hinh.subplots(2, 1, sharex=True)

        for gioi in self._cac_gioi(bang):
            nhom = bang.loc[bang[ts.cot_gioi_tinh].eq(gioi)]
            for truc, cot in (
                (truc_tuoi, "tuoi_tho"),
                (truc_daly, cot_daly),
            ):
                chuoi = self._chuoi_nam(nhom, ts.cot_nam, cot)
                truc.plot(
                    chuoi.index,
                    chuoi.values,
                    color=self._mau_gioi(gioi),
                    marker="o",
                    markersize=3,
                    label=self._nhan_gioi(gioi),
                )

        truc_tuoi.set_title("Tuổi thọ lúc sinh")
        truc_tuoi.set_ylabel("Tuổi thọ (năm)")
        truc_daly.set_title("DALY chuẩn hóa tuổi — tất cả nguyên nhân")
        truc_daly.set_ylabel(ts.don_vi_daly)

        # De 6.2: truc khong bat dau tu 0 thi phai ghi ro tren hinh.
        for truc in (truc_tuoi, truc_daly):
            if truc.get_ylim()[0] > 0:
                truc.set_ylabel(
                    truc.get_ylabel() + "\n(trục không bắt đầu từ 0)"
                )

        for truc in (truc_tuoi, truc_daly):
            self._truc_nam(truc)
            truc.legend(title="Giới tính")

        hinh.suptitle("Tuổi thọ và DALY chuẩn hóa tuổi theo năm")
        return hinh

    def ve_chi_y_te(self, bang: pd.DataFrame) -> Figure:
        """Ve hinh 2: mot chuoi chi toan quoc va ty le thay doi.

        Tham so:
            bang: ket qua tinh_thay_doi(), co chi tieu chi duoc
                su dung trong phan tich va ty le thay doi lien nam.

        Tra ve:
            Figure gom hai truc, chua ghi tep.

        Ngoai le:
            LoiDuAn: khi chi tieu chung khong nhat quan trong mot nam.
        """
        ts = self._phan_tich.tham_so
        cot_chi = "chi_y_te_cong_phan_tich"
        cot_ty_le = "ty_le_thay_doi_chi_y_te_cong_phan_tich"
        self._kiem_tra_bang(
            bang,
            [ts.cot_nam, ts.cot_gioi_tinh, cot_chi, cot_ty_le],
        )
        self._kiem_tra_khoa(bang)
        self._kiem_tra_so(bang[cot_chi], cot_chi)
        self._kiem_tra_so(
            bang[cot_ty_le],
            cot_ty_le,
            cho_toan_thieu=True,
        )

        if bang[cot_chi].dropna().lt(0).any():
            raise LoiDuAn("Chi y te khong duoc am.", cot=cot_chi)

        # Hai gioi dung chung chi tieu toan quoc.
        # Chi lay mot gia tri sau khi da kiem tra tinh nhat quan.
        for cot in (cot_chi, cot_ty_le):
            if bang.groupby(ts.cot_nam)[cot].nunique().gt(1).any():
                raise LoiDuAn(
                    "Chi tieu chung khong nhat quan trong cung nam.",
                    cot=[ts.cot_nam, cot],
                )

        quoc_gia = (
            bang.groupby(ts.cot_nam)[[cot_chi, cot_ty_le]]
            .first()
            .reset_index()
        )
        chi = self._chuoi_nam(quoc_gia, ts.cot_nam, cot_chi)
        ty_le = self._chuoi_nam(quoc_gia, ts.cot_nam, cot_ty_le) * 100

        hinh = Figure(figsize=(10, 7), layout="constrained")
        truc_chi, truc_tang = hinh.subplots(2, 1, sharex=True)

        truc_chi.plot(
            chi.index,
            chi.values,
            color="C0",
            marker="o",
            markersize=4,
            label="Toàn quốc",
        )
        truc_chi.set_ylim(bottom=0)
        truc_chi.set_title("Chi y tế công bình quân đầu người")
        truc_chi.set_ylabel(
            f"{ts.don_vi_chi}\n(giá hiện hành)"
        )
        truc_chi.legend()

        cac_nhom = (
            (ty_le.gt(0), "C0", "Tăng"),
            (ty_le.lt(0), "C3", "Giảm"),
            (ty_le.eq(0), "gray", "Không đổi"),
        )
        for mat_na, mau, nhan in cac_nhom:
            if mat_na.any():
                truc_tang.bar(
                    ty_le.index[mat_na],
                    ty_le.loc[mat_na].to_numpy(),
                    color=mau,
                    width=0.7,
                    label=nhan,
                )

        truc_tang.axhline(0, color="black", linewidth=0.8)
        self._danh_dau_thieu(
            truc_tang,
            ty_le.index[ty_le.isna()],
        )
        truc_tang.set_title("Thay đổi chi y tế công so với năm trước")
        truc_tang.set_ylabel("Thay đổi (%)")

        tay, _ = truc_tang.get_legend_handles_labels()
        if tay:
            truc_tang.legend()

        for truc in (truc_chi, truc_tang):
            self._truc_nam(truc)

        hinh.suptitle("Chi y tế công theo năm")
        return hinh

    def ve_nam_tang_cham(self, bang: pd.DataFrame) -> Figure:
        """Ve hinh 3: thay doi tuoi tho va cac nam duoc danh dau.

        Tham so:
            bang: ket qua danh_dau_nam_tang_it().

        Tra ve:
            Figure voi mot khung cho moi gioi tinh.
        """
        ts = self._phan_tich.tham_so
        cac_cot = [
            ts.cot_nam,
            ts.cot_gioi_tinh,
            "thay_doi_tuoi_tho",
            "thay_doi_daly_chuan_hoa",
            "nguong_tuoi_tho_tang_it",
            "tang_cham_du_chi_tang",
            "co_dong_thoi",
        ]
        self._kiem_tra_bang(bang, cac_cot)
        self._kiem_tra_khoa(bang)
        self._kiem_tra_co(
            bang,
            ["tang_cham_du_chi_tang", "co_dong_thoi"],
        )
        for cot in (
            "thay_doi_tuoi_tho",
            "thay_doi_daly_chuan_hoa",
            "nguong_tuoi_tho_tang_it",
        ):
            self._kiem_tra_so(
                bang[cot],
                cot,
                cho_toan_thieu=True,
            )

        cac_gioi = self._cac_gioi(bang)
        hinh = Figure(
            figsize=(6 * len(cac_gioi), 5.2),
            layout="constrained",
        )
        cac_truc = hinh.subplots(
            1,
            len(cac_gioi),
            sharey=True,
            squeeze=False,
        )[0]

        for truc, gioi in zip(cac_truc, cac_gioi):
            nhom = bang.loc[
                bang[ts.cot_gioi_tinh].eq(gioi)
            ].sort_values(ts.cot_nam)
            chuoi = self._chuoi_nam(
                nhom,
                ts.cot_nam,
                "thay_doi_tuoi_tho",
            )
            truc.plot(
                chuoi.index,
                chuoi.values,
                color="gray",
                linewidth=1.2,
                label="Thay đổi tuổi thọ",
            )
            truc.axhline(0, color="black", linewidth=0.7)

            nguong = self._nguong(
                nhom,
                "nguong_tuoi_tho_tang_it",
            )
            if nguong is not None:
                truc.axhline(
                    nguong,
                    color="black",
                    linestyle="--",
                    linewidth=1,
                    label=f"Phân vị {ts.phan_vi_nguong:.0%}",
                )

            chon = nhom["tang_cham_du_chi_tang"].fillna(False)
            dong_thoi = nhom["co_dong_thoi"].fillna(False)
            co_daly = nhom["thay_doi_daly_chuan_hoa"].notna()

            cac_diem = (
                (
                    chon & ~dong_thoi & co_daly,
                    "o",
                    "Tuổi thọ ≤ ngưỡng, chi tăng",
                ),
                (
                    chon & dong_thoi & co_daly,
                    "X",
                    "Đồng thời DALY cải thiện chậm",
                ),
                (
                    chon & ~co_daly,
                    "^",
                    "Năm được chọn, thiếu DALY",
                ),
            )
            for mat_na, ky_hieu, nhan in cac_diem:
                diem = nhom.loc[mat_na]
                if not diem.empty:
                    truc.scatter(
                        diem[ts.cot_nam],
                        diem["thay_doi_tuoi_tho"],
                        marker=ky_hieu,
                        s=65,
                        color=self._mau_gioi(gioi),
                        edgecolors="black",
                        linewidths=0.5,
                        label=nhan,
                        zorder=3,
                    )

            # Nhan nam xen ke tren/duoi de hai nam lien nhau khong de chu.
            cac_dong = nhom.loc[chon].dropna(subset=["thay_doi_tuoi_tho"])
            for thu_tu, (_, dong) in enumerate(cac_dong.iterrows()):
                truc.annotate(
                    str(int(dong[ts.cot_nam])),
                    (dong[ts.cot_nam], dong["thay_doi_tuoi_tho"]),
                    xytext=(0, 8 if thu_tu % 2 == 0 else -14),
                    textcoords="offset points",
                    ha="center",
                    fontsize=8,
                )

            truc.set_title(self._nhan_gioi(gioi))
            self._truc_nam(truc)
            truc.legend(fontsize=8)

        cac_truc[0].set_ylabel("Thay đổi tuổi thọ (năm)")
        hinh.suptitle("Thay đổi tuổi thọ và các năm được chọn")
        return hinh

    def chuan_bi_dong_gop(
        self,
        bang_da_danh_dau: pd.DataFrame,
    ) -> pd.DataFrame:
        """Lay dong gop tung nam chi tren tap nam duoc chon.

        Tham so:
            bang_da_danh_dau: ket qua danh_dau_nam_tang_it().

        Tra ve:
            Bang dong gop theo gioi tinh, nam va nhom benh.
            Tra bang rong dung cot neu khong co nam duoc chon.

        Chu y:
            Chon bang tang_cham_du_chi_tang, khong chon bang
            co_dong_thoi. Viec tinh dong gop van do lop phan tich
            thuc hien tren du lieu goc, nen khong mat nam nen.
        """
        ts = self._phan_tich.tham_so
        self._kiem_tra_bang(
            bang_da_danh_dau,
            [
                ts.cot_nam,
                ts.cot_gioi_tinh,
                "tang_cham_du_chi_tang",
            ],
        )
        self._kiem_tra_khoa(bang_da_danh_dau)
        self._kiem_tra_co(
            bang_da_danh_dau,
            ["tang_cham_du_chi_tang"],
        )

        chon = bang_da_danh_dau.loc[
            bang_da_danh_dau["tang_cham_du_chi_tang"].fillna(False)
        ].copy()

        if chon.empty:
            NHAT_KY.info(
                "[hinh-4] khong co nam tuoi tho tang cham du chi tang"
            )
            return pd.DataFrame(columns=[
                ts.cot_gioi_tinh,
                ts.cot_nam,
                ts.cot_nhom_benh,
                "so_nam",
                "dong_gop_nhom_benh",
                "thay_doi_daly_tong",
                "ty_le_dong_gop_nhom_benh",
            ])

        ket = self._phan_tich.dong_gop_nhom_benh(
            chon,
            [ts.cot_nam],
        )
        NHAT_KY.info(
            "[hinh-4] nam duoc chon theo gioi=%s",
            chon.groupby(ts.cot_gioi_tinh)[ts.cot_nam]
            .apply(list)
            .to_dict(),
        )
        return ket

    def ve_dong_gop(self, dong_gop: pd.DataFrame) -> Figure:
        """Ve hinh 4: dong gop nhom benh tai tung nam duoc chon.

        Tham so:
            dong_gop: ket qua chuan_bi_dong_gop().

        Tra ve:
            Figure voi cac cot nhom benh va diem DALY tong.
            Nam thieu du lieu duoc danh dau, khong dien bang 0.
        """
        ts = self._phan_tich.tham_so
        khoa = [
            ts.cot_gioi_tinh,
            ts.cot_nam,
            ts.cot_nhom_benh,
        ]
        self._kiem_tra_bang(
            dong_gop,
            khoa + [
                "dong_gop_nhom_benh",
                "thay_doi_daly_tong",
                "so_nam",
            ],
            cho_rong=True,
        )

        if (
            dong_gop[khoa].isna().any().any()
            or dong_gop.duplicated(khoa).any()
        ):
            raise LoiDuAn(
                "Khoa bang dong gop thieu hoac trung.",
                cot=khoa,
            )

        for cot in ("dong_gop_nhom_benh", "thay_doi_daly_tong"):
            self._kiem_tra_so(
                dong_gop[cot],
                cot,
                cho_toan_thieu=True,
            )

        cac_gioi = list(ts.gioi_tinh)
        cac_nhom = self._phan_tich.cac_nhom_benh
        if not cac_gioi or not cac_nhom:
            raise LoiDuAn("Khong co gioi tinh hoac nhom benh de ve.")

        if not set(dong_gop[ts.cot_nhom_benh]).issubset(cac_nhom):
            raise LoiDuAn("Nhom benh ve khong khop cau hinh.")
        if not set(dong_gop[ts.cot_gioi_tinh]).issubset(cac_gioi):
            raise LoiDuAn("Gioi tinh ve khong khop cau hinh.")

        hinh = Figure(
            figsize=(6.5 * len(cac_gioi), 5.8),
            layout="constrained",
        )
        cac_truc = hinh.subplots(
            1,
            len(cac_gioi),
            sharey=True,
            squeeze=False,
        )[0]

        for truc, gioi in zip(cac_truc, cac_gioi):
            bang = dong_gop.loc[
                dong_gop[ts.cot_gioi_tinh].eq(gioi)
            ].copy()

            truc.set_title(self._nhan_gioi(gioi))
            truc.set_xlabel("Năm được chọn")
            truc.axhline(0, color="black", linewidth=0.8)
            truc.grid(axis="y", alpha=0.25)

            if bang.empty:
                truc.set_xticks([])
                NHAT_KY.info(
                    "[hinh-4] gioi=%s khong co nam duoc chon",
                    gioi,
                )
                continue

            nam_so = pd.to_numeric(bang[ts.cot_nam], errors="coerce")
            if (
                nam_so.isna().any()
                or not np.isfinite(nam_so.to_numpy(dtype=float)).all()
                or not nam_so.mod(1).eq(0).all()
            ):
                raise LoiDuAn(
                    "Nam dong gop khong hop le.",
                    cot=ts.cot_nam,
                )
            bang[ts.cot_nam] = nam_so.astype("int64")

            if bang.duplicated([ts.cot_nam, ts.cot_nhom_benh]).any():
                raise LoiDuAn("Trung nam va nhom benh trong bang ve.")

            cac_nam = sorted(bang[ts.cot_nam].unique().tolist())
            vi_tri = np.arange(len(cac_nam))
            be_rong = 0.78 / len(cac_nhom)
            da_ghi_thieu = False

            for i, nhom in enumerate(cac_nhom):
                gia_tri = (
                    bang.loc[bang[ts.cot_nhom_benh].eq(nhom)]
                    .set_index(ts.cot_nam)["dong_gop_nhom_benh"]
                    .reindex(cac_nam)
                )
                x = vi_tri + (i - (len(cac_nhom) - 1) / 2) * be_rong
                nhan = self._thiet_lap["nhan_nhom_benh"].get(
                    nhom,
                    nhom,
                )
                truc.bar(
                    x,
                    gia_tri.to_numpy(dtype=float, na_value=np.nan),
                    width=be_rong,
                    color=f"C{i % 10}",
                    hatch=KIEU_GACH[i % len(KIEU_GACH)],
                    edgecolor="black",
                    linewidth=0.5,
                    label=nhan,
                )

                thieu = gia_tri.isna().to_numpy()
                if thieu.any():
                    self._danh_dau_thieu(
                        truc,
                        x[thieu],
                        "Thiếu dữ liệu" if not da_ghi_thieu else "_nolegend_",
                    )
                    da_ghi_thieu = True

            if (
                bang.groupby(ts.cot_nam)["thay_doi_daly_tong"]
                .nunique()
                .gt(1)
                .any()
            ):
                raise LoiDuAn(
                    "DALY tong khong nhat quan trong cung nam.",
                    cot="thay_doi_daly_tong",
                )

            tong = (
                bang.groupby(ts.cot_nam)["thay_doi_daly_tong"]
                .first()
                .reindex(cac_nam)
            )
            truc.scatter(
                vi_tri,
                tong.to_numpy(dtype=float, na_value=np.nan),
                color="black",
                marker="D",
                s=38,
                label="Tất cả nguyên nhân",
                zorder=4,
            )
            truc.set_xticks(vi_tri, [str(nam) for nam in cac_nam])
            truc.legend(fontsize=8)

        cac_truc[0].set_ylabel(
            f"Thay đổi DALY chuẩn hóa tuổi\n({ts.don_vi_daly})"
        )
        hinh.suptitle(
            "Đóng góp nhóm bệnh tại các năm tuổi thọ ≤ ngưỡng, chi y tế tăng"
        )
        return hinh

    def ve_tuoi_tho_va_daly(self, bang: pd.DataFrame) -> Figure:
        """Ve hinh 5: thay doi tuoi tho so voi thay doi DALY.

        Tham so:
            bang: ket qua danh_dau_nam_tang_it().

        Tra ve:
            Figure voi mot khung cho moi gioi tinh.

        Chu y:
            Chi ve diem co du thay doi tuoi tho, DALY va chi y te.
            Moi gioi dung truc DALY rieng vi muc thay doi khac nhau;
            truc tuoi tho dung chung de so sanh hai gioi.
            Vung to xam: tuoi tho <= nguong va DALY giam it (tren nguong).
            Nhan nam duoc xep tranh chong, noi ve diem bang doan manh.
            He so r tinh tren cung tap diem nhu tra_loi(); khong ghi ket luan.
        """
        ts = self._phan_tich.tham_so
        x = "thay_doi_tuoi_tho"
        y = "thay_doi_daly_chuan_hoa"
        chi = "thay_doi_chi_y_te_cong_phan_tich"

        self._kiem_tra_bang(bang, [
            ts.cot_nam,
            ts.cot_gioi_tinh,
            x,
            y,
            chi,
            "nguong_tuoi_tho_tang_it",
            "nguong_daly_giam_it",
            "tang_cham_du_chi_tang",
            "co_dong_thoi",
        ])
        self._kiem_tra_khoa(bang)
        self._kiem_tra_co(
            bang,
            ["tang_cham_du_chi_tang", "co_dong_thoi"],
        )
        for cot in (
            x,
            y,
            chi,
            "nguong_tuoi_tho_tang_it",
            "nguong_daly_giam_it",
        ):
            self._kiem_tra_so(
                bang[cot],
                cot,
                cho_toan_thieu=True,
            )

        def so_viet(gia_tri: float, _vi_tri=None) -> str:
            """Dinh dang so kieu Viet Nam: dau phay thap phan, dau tru dai."""
            return f"{gia_tri:g}".replace(".", ",").replace("-", "−")

        cac_gioi = self._cac_gioi(bang)
        hinh = Figure(
            figsize=(6.4 * len(cac_gioi), 6.2),
            layout="constrained",
        )
        cac_truc = hinh.subplots(
            1,
            len(cac_gioi),
            sharex=True,
            sharey=False,
            squeeze=False,
        )[0]
        q_tuoi = ts.phan_vi_nguong
        q_daly = ts.phan_vi_daly
        mau_vung = "#ececec"

        cac_khung = []
        for truc, gioi in zip(cac_truc, cac_gioi):
            cua_gioi = bang.loc[bang[ts.cot_gioi_tinh].eq(gioi)]
            nhom = cua_gioi.dropna(subset=[x, y, chi]).copy()
            chon = nhom["tang_cham_du_chi_tang"].fillna(False)
            dong_thoi = nhom["co_dong_thoi"].fillna(False)
            mau = self._mau_gioi(gioi)

            cac_diem = (
                (~chon, "o", "#9e9e9e", 30, "white"),
                (chon & ~dong_thoi, "o", mau, 80, "white"),
                (chon & dong_thoi, "X", mau, 130, "black"),
            )
            for mat_na, ky_hieu, mau_diem, co, vien in cac_diem:
                diem = nhom.loc[mat_na]
                if diem.empty:
                    continue
                truc.scatter(
                    diem[x],
                    diem[y],
                    marker=ky_hieu,
                    color=mau_diem,
                    s=co,
                    edgecolors=vien,
                    linewidths=0.7,
                    zorder=3,
                )

            nguong_tuoi = self._nguong(cua_gioi, "nguong_tuoi_tho_tang_it")
            nguong_giam = self._nguong(cua_gioi, "nguong_daly_giam_it")
            if nguong_tuoi is not None:
                truc.axvline(
                    nguong_tuoi, color="black", linestyle="--", linewidth=1,
                )
            if nguong_giam is not None:
                truc.axhline(
                    -nguong_giam, color="dimgray", linestyle=":", linewidth=1.3,
                )
            truc.axhline(0, color="black", linewidth=0.6)

            tuong_quan = np.nan
            if (
                len(nhom) >= 2
                and nhom[x].nunique() > 1
                and nhom[y].nunique() > 1
            ):
                tuong_quan = nhom[x].corr(nhom[y])
            if pd.notna(tuong_quan):
                truc.text(
                    0.98, 0.03, f"r = {so_viet(round(tuong_quan, 2))}",
                    transform=truc.transAxes, ha="right", va="bottom",
                    fontsize=10,
                    bbox={"facecolor": "white", "edgecolor": "0.7",
                          "boxstyle": "round,pad=0.3"},
                )

            truc.set_title(self._nhan_gioi(gioi), fontsize=12)
            truc.set_xlabel("Thay đổi tuổi thọ so với năm trước (năm)")
            truc.set_ylabel(
                "Thay đổi DALY so với năm trước\n"
                f"({ts.don_vi_daly}; âm = giảm)"
            )
            truc.grid(alpha=0.25)
            truc.xaxis.set_major_formatter(FuncFormatter(so_viet))
            truc.yaxis.set_major_formatter(FuncFormatter(so_viet))
            cac_khung.append((truc, nhom.loc[chon], nguong_tuoi, nguong_giam))

        # Lan hai: gioi han truc da co dinh, moi to vung va xep nhan.
        for truc, chon, nguong_tuoi, nguong_giam in cac_khung:
            truc.autoscale_view()
            x0, x1 = truc.get_xlim()
            y0, y1 = truc.get_ylim()
            dy = y1 - y0
            y1 = y1 + 0.06 * dy
            truc.set_xlim(x0, x1)
            truc.set_ylim(y0, y1)

            if nguong_tuoi is not None and nguong_giam is not None:
                day = -nguong_giam
                truc.add_patch(Rectangle(
                    (x0, day), nguong_tuoi - x0, y1 - day,
                    facecolor=mau_vung, edgecolor="none", zorder=0,
                ))

            # Toa do nhan theo ty le khung (0-1) nen khong phu thuoc bo cuc.
            cac_nhan = []
            for _, dong in chon.iterrows():
                fx = (dong[x] - x0) / (x1 - x0)
                fy = (dong[y] - y0) / (y1 - y0)
                ben_phai = fx < 0.15
                cac_nhan.append({
                    "nam": int(dong[ts.cot_nam]),
                    "diem": (dong[x], dong[y]),
                    "fx": fx,
                    "fy": fy,
                    "lx": fx + 0.06 if ben_phai else fx - 0.06,
                    "ha": "left" if ben_phai else "right",
                })

            khoang_cach = 0.05
            cac_nhan.sort(key=lambda n: (n["fy"], n["nam"]))
            da_dat: list[dict] = []
            for nhan in cac_nhan:
                ly = nhan["fy"]
                for khac in da_dat:
                    cung_cot = (
                        khac["ha"] == nhan["ha"]
                        and abs(khac["lx"] - nhan["lx"]) < 0.2
                    )
                    if cung_cot and ly < khac["ly"] + khoang_cach:
                        ly = khac["ly"] + khoang_cach
                nhan["ly"] = min(ly, 0.97)
                da_dat.append(nhan)

            for nhan in cac_nhan:
                truc.annotate(
                    str(nhan["nam"]),
                    xy=nhan["diem"],
                    xycoords="data",
                    xytext=(nhan["lx"], nhan["ly"]),
                    textcoords="axes fraction",
                    ha=nhan["ha"],
                    va="center",
                    fontsize=9,
                    arrowprops={
                        "arrowstyle": "-",
                        "color": "0.45",
                        "linewidth": 0.6,
                        "shrinkA": 1,
                        "shrinkB": 4,
                    },
                    zorder=4,
                )

        tay = [
            Line2D([], [], marker="o", linestyle="none",
                   markerfacecolor="#9e9e9e", markeredgecolor="white",
                   markersize=6, label="Các năm còn lại"),
            Line2D([], [], marker="o", linestyle="none",
                   markerfacecolor="0.3", markeredgecolor="white",
                   markersize=8, label="Tuổi thọ tăng chậm dù chi tăng"),
            Line2D([], [], marker="X", linestyle="none",
                   markerfacecolor="0.3", markeredgecolor="black",
                   markersize=10,
                   label=(
                       "Tuổi thọ tăng chậm dù chi tăng, "
                       "đồng thời DALY giảm chậm"
                   )),
            Line2D([], [], color="black", linestyle="--", linewidth=1,
                   label=f"Ngưỡng tuổi thọ tăng chậm (P{q_tuoi * 100:g})"),
            Line2D([], [], color="dimgray", linestyle=":", linewidth=1.3,
                   label=f"Ngưỡng mức giảm DALY (P{q_daly * 100:g})"),
            Patch(facecolor=mau_vung, edgecolor="0.7",
                  label="Vùng tuổi thọ tăng chậm và DALY giảm chậm"),
        ]
        hinh.legend(
            handles=tay,
            loc="outside lower center",
            ncol=3,
            fontsize=9,
            frameon=False,
        )
        hinh.suptitle(
            "Năm tuổi thọ tăng chậm có đi kèm DALY giảm chậm không?",
            fontsize=13,
        )
        return hinh

    def ve_tat_ca(self, thu_muc_ra: str | Path) -> list[Path]:
        """Ve nam hinh va luu thanh PNG.

        Tham so:
            thu_muc_ra: thu muc dich, tao moi neu chua co.

        Tra ve:
            Danh sach nam duong dan theo thu tu hinh 1 den hinh 5.

        Ngoai le:
            LoiDuAn: khi du lieu hoac tep dau ra khong hop le.
        """
        thu_muc = Path(thu_muc_ra).resolve()
        try:
            thu_muc.mkdir(parents=True, exist_ok=True)
        except OSError as loi:
            raise LoiDuAn(
                f"Khong tao duoc thu muc hinh: {loi}",
                tep=thu_muc,
            ) from loi

        thay = self._phan_tich.tinh_thay_doi()
        danh_dau = self._phan_tich.danh_dau_nam_tang_it(thay)
        dong_gop = self.chuan_bi_dong_gop(danh_dau)

        cac_buoc = (
            (self.ve_tuoi_tho, thay),
            (self.ve_chi_y_te, thay),
            (self.ve_nam_tang_cham, danh_dau),
            (self.ve_dong_gop, dong_gop),
            (self.ve_tuoi_tho_va_daly, danh_dau),
        )

        cac_tep: list[Path] = []
        for (ham_ve, bang), ten in zip(
            cac_buoc,
            self._thiet_lap["ten_tep"],
        ):
            tep = (thu_muc / ten).resolve()
            if tep.parent != thu_muc:
                raise LoiDuAn(
                    "Tep hinh vuot thu muc dau ra.",
                    tep=tep,
                )

            hinh = ham_ve(bang)
            try:
                hinh.savefig(
                    tep,
                    dpi=self._phan_tich.tham_so.dpi_hinh,
                    bbox_inches="tight",
                )
            except OSError as loi:
                raise LoiDuAn(
                    f"Khong ghi duoc hinh: {loi}",
                    tep=tep,
                ) from loi
            finally:
                hinh.clear()

            NHAT_KY.info("Da luu hinh %s", tep.name)
            cac_tep.append(tep)

        return cac_tep


def ve_bieu_do(
    df: pd.DataFrame,
    thu_muc_ra: str | Path,
) -> list[Path]:
    """Ve nam bieu do ket qua va luu vao thu muc dich.

    Tham so:
        df: bang du lieu da lam sach.
        thu_muc_ra: thu muc chua cac tep PNG.

    Tra ve:
        Danh sach duong dan nam tep PNG.

    Ngoai le:
        LoiDuAn: khi du lieu, cau hinh hoac tep dau ra khong hop le.
    """
    return VeBieuDo.tu_tep_cau_hinh(df).ve_tat_ca(thu_muc_ra)
