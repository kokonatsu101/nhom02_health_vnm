"""Ve bon hinh tra loi cau hoi phan tich va luu vao tep png"""

from __future__ import annotations

import logging
from pathlib import Path, PureWindowsPath

import numpy as np
import pandas as pd
from matplotlib.figure import Figure

from .lop_co_so import (
    BangRongError,
    CauHinhError,
    CotRongError,
    LoiDuAn,
    ThieuCotError,
)
from .cau_hinh import CauHinh
from .phan_tich import PhanTichChiYTe

NHAT_KY = logging.getLogger(__name__)
KIEU_GACH = ("", "//", "..", "xx")

class VeBieuDo:
    """Nhan doi tuong phan tich va tao bon hinh."""

    def __init__(self, phan_tich: PhanTichChiYTe,
                 cau_hinh: CauHinh | None = None,) -> None:
        """Nhan doi tuong phan tich va cau hinh.
        Tham so:
            phan_tich: doi tuong PhanTichChiYTe da san sang phan tich.
            cau_hinh: cau hinh; None thi lay cau hinh trong tham so cua phan_tich,
                neu van khong co thi dung CauHinh.mac_dinh().
        Ngoai le:
            CauHinhError: khi muc tham_so.bieu_do khong hop le (ten tep, bang nhan)
                hoac dpi_hinh nho hon CauHinh.DPI_TOI_THIEU.
        """
        self._phan_tich = phan_tich
        ch = cau_hinh
        if ch is None:
            ch = getattr(phan_tich.tham_so, "cau_hinh", None)
        self._ch = ch if ch is not None else CauHinh.mac_dinh()
        self._thiet_lap = self._ch.tham_so("bieu_do")
        self._kiem_tra_cau_hinh()

    @classmethod
    def tu_tep_cau_hinh(cls, df: pd.DataFrame, duong_dan: str | Path | None = None,) -> VeBieuDo:
        """Tao mot doi tuong tu bang sach va tep cau_hinh.yaml.
        Tham so: 
            df: bang du lieu da lam sach.
            duong_dan: duong dan tep cau hinh; None thi dung CauHinh.mac_dinh().
        Tra ve: 
            Doi tuong VeBieuDo san sang ve.
        Ngoai le:
            CauHinhError: khi tep co cau hinh khong hop le.
            BangRongError, ThieuCotError, CotRongError: khi bang sach khong hop le.
            LoiDuAn: khi du lieu khong ghep hoac kiem tra duoc trong khau phan tich.
        """
        return cls(PhanTichChiYTe.tu_tep_cau_hinh(df, duong_dan))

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
        """Ten gioi tinh de hien tren hinh."""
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
    def _cac_gioi(bang: pd.DataFrame, cot: str) -> list[str]:
        if bang[cot].isna().any():
            raise LoiDuAn("Gioi tinh ve khong duoc thieu.", cot=cot)
        return sorted(bang[cot].unique().tolist())

    @staticmethod
    def _khoang_nam(bang: pd.DataFrame, cot: str) -> str:
        return f"{int(bang[cot].min())}–{int(bang[cot].max())}"

    def ve_tuoi_tho(self, bang: pd.DataFrame) -> Figure:
        """Hinh 1: duong tuoi tho luc sinh theo nam, tach nam va nu.
        Tham so:
            bang: bang tra ve tu PhanTichChiYTe.tinh_thay_doi.
        Tra ve:
            Doi tuong Figure, chua luu ra tep.
        """
        ts = self._phan_tich.tham_so
        self._kiem_tra_bang(
            bang, [ts.cot_nam, ts.cot_gioi_tinh, "tuoi_tho"]
        )
        self._kiem_tra_so(bang["tuoi_tho"], "tuoi_tho")
        hinh = Figure(figsize=(8, 4.8), layout="constrained")
        truc = hinh.subplots()

        for gioi in self._cac_gioi(bang, ts.cot_gioi_tinh):
            nhom = bang.loc[bang[ts.cot_gioi_tinh].eq(gioi)]
            chuoi = self._chuoi_nam(nhom, ts.cot_nam, "tuoi_tho")
            truc.plot(
                chuoi.index, chuoi.values,
                marker="o", markersize=3,
                label=self._nhan_gioi(gioi),
            )

        truc.set_title(
            f"Tuổi thọ lúc sinh, {self._khoang_nam(bang, ts.cot_nam)}"
        )
        truc.set_xlabel("Năm")
        truc.set_ylabel("Tuổi thọ lúc sinh (năm)")
        truc.grid(alpha=0.3)
        truc.legend(title="Giới tính")
        if not np.isclose(truc.get_ylim()[0], 0):
            hinh.supxlabel(
                "Lưu ý: trục tung được thu phóng, không bắt đầu từ 0.",
                fontsize=9,
            )
        return hinh

    def ve_chi_y_te(self, bang: pd.DataFrame) -> Figure:
        """Hinh 2: duong chi y te cong binh quan dau nguoi theo nam.
        Co chi so gia (dieu_chinh_gia: true) thi ve chi_y_te_cong_thuc theo gia co dinh
        nam goc; khong thi ve chi_y_te_cong_binh_quan_usd theo gia hien hanh.
        Co so gia duoc ghi o dong thu hai cua tieu de.
        Tham so:
            bang: bang tra ve tu PhanTichChiYTe.tinh_thay_doi.
        Tra ve:
            Doi tuong Figure, chua luu ra tep.
        """
        ts = self._phan_tich.tham_so
        dieu_chinh = ts.cot_chi_so_gia is not None
        cot = (
            "chi_y_te_cong_thuc"
            if dieu_chinh else "chi_y_te_cong_binh_quan_usd"
        )
        self._kiem_tra_bang(bang, [ts.cot_nam, cot])
        self._kiem_tra_so(bang[cot], cot)

        if bang.groupby(ts.cot_nam)[cot].nunique(dropna=True).gt(1).any():
            raise LoiDuAn(
                "Chi tieu chung khong nhat quan theo nam.",
                cot=[ts.cot_nam, cot],
            )

        theo_nam = bang.groupby(ts.cot_nam)[cot].first().reset_index()
        chuoi = self._chuoi_nam(theo_nam, ts.cot_nam, cot)
        co_so = (
            f"Giá cố định năm {ts.nam_goc_gia}"
            if dieu_chinh else "Giá hiện hành, chưa điều chỉnh lạm phát"
        )

        hinh = Figure(figsize=(8, 4.8), layout="constrained")
        truc = hinh.subplots()
        truc.plot(
            chuoi.index, chuoi.values,
            marker="o", markersize=3,
            label="Chi y tế công bình quân đầu người",
        )
        truc.set_ylim(bottom=0)
        truc.set_title(
            f"Chi y tế công, {self._khoang_nam(bang, ts.cot_nam)}\n{co_so}"
        )
        truc.set_xlabel("Năm")
        truc.set_ylabel(ts.don_vi_chi)
        truc.grid(alpha=0.3)
        truc.legend()
        return hinh

    def ve_nam_tang_cham(self, bang: pd.DataFrame) -> Figure:
        """Hinh 3: thay doi tuoi tho moi nam, danh dau nam tang cham du chi tang.
        Moi giai tinh la mot khung. Duong ngang net dut la nguong phan vi; dau tron la nam
        tuoi tho tang cham du chi tang; dau X la nam do co them DALY giam cham.

        Tham so:
            bang_da_danh_dau: bang tra ve tu PhanTichChiYTe.danh_dau_nam_tang_it.
        Tra ve:
            Doi tuong Figure, chua luu ra tep.
        """
        ts = self._phan_tich.tham_so
        self._kiem_tra_bang(bang, [
            ts.cot_nam, ts.cot_gioi_tinh,
            "thay_doi_tuoi_tho", "thay_doi_daly_chuan_hoa",
            "nguong_tuoi_tho_tang_it",
            "tang_cham_du_chi_tang", "co_dong_thoi",
        ])
        self._kiem_tra_so(bang["thay_doi_tuoi_tho"], "thay_doi_tuoi_tho")
        for cot in ("tang_cham_du_chi_tang", "co_dong_thoi"):
            if not pd.api.types.is_bool_dtype(bang[cot]):
                raise LoiDuAn("Cot danh dau phai la boolean.", cot=cot)

        cac_gioi = self._cac_gioi(bang, ts.cot_gioi_tinh)
        hinh = Figure(
            figsize=(6 * len(cac_gioi), 5), layout="constrained"
        )
        cac_truc = hinh.subplots(
            1, len(cac_gioi), sharey=True, squeeze=False
        )[0]

        for truc, gioi in zip(cac_truc, cac_gioi):
            nhom = bang.loc[
                bang[ts.cot_gioi_tinh].eq(gioi)
            ].sort_values(ts.cot_nam)
            chuoi = self._chuoi_nam(nhom, ts.cot_nam, "thay_doi_tuoi_tho")
            truc.plot(
                chuoi.index, chuoi.values,
                color="gray", label="Thay đổi tuổi thọ",
            )
            truc.axhline(0, color="gray", linewidth=0.7)

            nguong = nhom["nguong_tuoi_tho_tang_it"].dropna().unique()
            if len(nguong) > 1:
                raise LoiDuAn("Nguong tuoi tho khong nhat quan trong cung gioi.")
            if len(nguong) == 1:
                truc.axhline(
                    nguong[0], color="black", linestyle="--",
                    label=f"Ngưỡng phân vị {ts.phan_vi_nguong:.0%}",
                )

            p3 = nhom["tang_cham_du_chi_tang"].fillna(False)
            dong_thoi = nhom["co_dong_thoi"].fillna(False)
            co_daly = nhom["thay_doi_daly_chuan_hoa"].notna()
            cac_diem = (
                (p3 & ~dong_thoi & co_daly, "o", "Tăng chậm dù chi tăng"),
                (p3 & dong_thoi & co_daly, "X", "Đồng thời DALY giảm chậm"),
                (p3 & ~co_daly, "^", "Thiếu DALY để đối chiếu"),
            )
            for mat_na, ky_hieu, nhan in cac_diem:
                diem = nhom.loc[mat_na]
                if not diem.empty:
                    truc.scatter(
                        diem[ts.cot_nam], diem["thay_doi_tuoi_tho"],
                        marker=ky_hieu, s=60, zorder=3, label=nhan,
                    )

            truc.set_title(self._nhan_gioi(gioi))
            truc.set_xlabel("Năm")
            truc.grid(alpha=0.3)
            truc.legend(fontsize=8)

        cac_truc[0].set_ylabel(
            "Thay đổi tuổi thọ (năm; âm = giảm, dương = tăng)"
        )
        co_so = "giá cố định" if ts.cot_chi_so_gia else "giá hiện hành"
        hinh.suptitle(
            f"Tuổi thọ tăng chậm dù chi y tế tăng — chi tiêu theo {co_so}"
        )
        return hinh

    def ve_dong_gop(self, dong_gop: pd.DataFrame) -> Figure:
        """Hinh 4: dong gop cua tung nhom benh vao thay doi DALY, theo giai doan.

        Moi giai tinh la mot khung; cot nhom theo giai doan, moi nhom benh mot kieu gach.
        Gia tri am nghia la DALY giam.
        Gia tri am nghia la DALY giam. Giai doan thieu du lieu duoc danh dau x sat chan
        truc, khong dien bang 0.
        Tham so:
            dong_gop: bang tra ve tu PhanTichChiYTe.dong_gop_nhom_benh voi theo=["giai_doan"].
        Tra ve:
            Doi tuong Figure, chua luu ra tep.
        """
        ts = self._phan_tich.tham_so
        khoa = [ts.cot_gioi_tinh, "giai_doan", ts.cot_nhom_benh]
        self._kiem_tra_bang(dong_gop, khoa + ["dong_gop_nhom_benh"])
        self._kiem_tra_so(
            dong_gop["dong_gop_nhom_benh"], "dong_gop_nhom_benh"
        )
        if dong_gop[khoa].isna().any().any() or dong_gop.duplicated(khoa).any():
            raise LoiDuAn("Khoa bang dong gop thieu hoac trung.", cot=khoa)

        cac_gioi = self._cac_gioi(dong_gop, ts.cot_gioi_tinh)
        cac_giai_doan = [f"{dau}-{cuoi}" for dau, cuoi in ts.cac_giai_doan]
        cac_nhom = self._phan_tich.cac_nhom_benh

        if not cac_giai_doan or not cac_nhom:
            raise LoiDuAn("Khong co giai doan hoac nhom benh de ve.")
        if not set(dong_gop["giai_doan"]).issubset(set(cac_giai_doan)):
            raise LoiDuAn("Giai doan khong khop cau hinh.")

        hinh = Figure(figsize=(6 * len(cac_gioi), 5.5))
        cac_truc = hinh.subplots(
            1, len(cac_gioi), sharey=True, squeeze=False
        )[0]
        vi_tri = np.arange(len(cac_giai_doan))
        be_rong = 0.8 / len(cac_nhom)

        for truc, gioi in zip(cac_truc, cac_gioi):
            bang = dong_gop.loc[dong_gop[ts.cot_gioi_tinh].eq(gioi)]
            da_ghi_thieu = False

            for i, nhom in enumerate(cac_nhom):
                gia_tri = (
                    bang.loc[bang[ts.cot_nhom_benh].eq(nhom)]
                    .set_index("giai_doan")["dong_gop_nhom_benh"]
                    .reindex(cac_giai_doan)
                )
                x = vi_tri + (i - (len(cac_nhom) - 1) / 2) * be_rong
                nhan = self._thiet_lap["nhan_nhom_benh"].get(nhom, nhom)

                truc.bar(
                    x, gia_tri.to_numpy(dtype=float, na_value=np.nan),
                    width=be_rong,
                    hatch=KIEU_GACH[i % len(KIEU_GACH)],
                    edgecolor="black", label=nhan,
                )

                thieu = gia_tri.isna().to_numpy()
                if thieu.any():
                    truc.plot(
                        x[thieu], np.full(int(thieu.sum()), 0.03),
                        marker="x", linestyle="none", color="black",
                        transform=truc.get_xaxis_transform(),
                        label="Thiếu dữ liệu" if not da_ghi_thieu else "_nolegend_",
                    )
                    da_ghi_thieu = True

            truc.axhline(0, color="black", linewidth=0.8)
            truc.set_xticks(vi_tri, cac_giai_doan)
            truc.set_title(self._nhan_gioi(gioi))
            truc.set_xlabel("Giai đoạn")
            truc.grid(axis="y", alpha=0.3)

        cac_truc[0].set_ylabel(
            f"Thay đổi {ts.don_vi_daly}; âm = giảm, dương = tăng"
        )
        chu_giai = {}
        for truc in cac_truc:
            doi_tuong, nhan = truc.get_legend_handles_labels()
            for dt, n in zip(doi_tuong, nhan):
                chu_giai.setdefault(n, dt)

        hinh.legend(
            list(chu_giai.values()), list(chu_giai.keys()),
            loc="lower center", bbox_to_anchor=(0.5, 0.04),
            ncol=min(len(chu_giai), 3), fontsize=8,
        )
        hinh.suptitle("Đóng góp nhóm bệnh vào thay đổi DALY chuẩn hoá tuổi")
        hinh.text(
            0.5, 0.01,
            "Dấu × sát chân trục: thiếu dữ liệu, không phải đóng góp bằng 0.",
            ha="center", fontsize=8,
        )
        hinh.subplots_adjust(bottom=0.25, top=0.84, wspace=0.15)
        return hinh

    def ve_tat_ca(self, thu_muc_ra: str | Path) -> list[Path]:
        """Ve bon hinh va luu thanh tep png trong thu muc dich.
        Tham so:
            thu_muc_ra: thu muc se chua cac tep png; tao moi neu chua co.
        Tra ve:
            Danh sach duong dan bon tep da luu, theo thu tu hinh 1 den hinh 4.
        """
        thu_muc = Path(thu_muc_ra).resolve()
        try:
            thu_muc.mkdir(parents=True, exist_ok=True)
        except OSError as loi:
            raise LoiDuAn(
                f"Khong tao duoc thu muc hinh: {loi}", tep=thu_muc
            ) from loi

        thay = self._phan_tich.tinh_thay_doi()
        danh_dau = self._phan_tich.danh_dau_nam_tang_it(thay)
        dong_gop = self._phan_tich.dong_gop_nhom_benh(
            danh_dau, ["giai_doan"]
        )
        cac_buoc = (
            (self.ve_tuoi_tho, thay),
            (self.ve_chi_y_te, thay),
            (self.ve_nam_tang_cham, danh_dau),
            (self.ve_dong_gop, dong_gop),
        )

        cac_tep = []
        for (ham_ve, bang), ten in zip(
            cac_buoc, self._thiet_lap["ten_tep"]
        ):
            tep = (thu_muc / ten).resolve()
            if tep.parent != thu_muc:
                raise LoiDuAn("Tep hinh vuot thu muc dau ra.", tep=tep)

            hinh = ham_ve(bang)
            try:
                hinh.savefig(
                    tep,
                    dpi=self._phan_tich.tham_so.dpi_hinh,
                    bbox_inches="tight",
                )
            except OSError as loi:
                raise LoiDuAn(f"Khong ghi duoc hinh: {loi}", tep=tep) from loi
            finally:
                hinh.clear()

            NHAT_KY.info("Da luu hinh %s", tep)
            cac_tep.append(tep)
        return cac_tep


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Ve cac bieu do ket qua va luu vao thu muc dich.
    Tham so:
        df: bang du lieu da lam sach.
        thu_muc_ra: thu muc se chua cac tep png.
    Tra ve:
        Danh sach duong dan cac tep png da luu.
    Ngoai le:
        LoiDuAn: khi du lieu, cau hinh hoac tep dau ra khong hop le.
    """
    return VeBieuDo.tu_tep_cau_hinh(df).ve_tat_ca(thu_muc_ra)
