"""Ve bon hinh tra loi cau hoi phan tich va luu vao tep png"""

from __future__ import annotations

import logging
from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.figure import Figure

from .lop_co_so import CauHinhError, ThieuCotError
from .cau_hinh import CauHinh
from .phan_tich import PhanTichChiYTe

logger = logging.getLogger(__name__)

DPI_TOI_THIEU = 150
TEN_TEP_HINH = ("h1_tuoi_tho.png", "h2_chi_y_te_cong.png",
                "h3_nam_tang_cham.png", "h4_dong_gop_nhom_benh.png")
NHAN_GIOI_TINH = {"nam": "Nam", "nu": "Nữ", "chung": "Chung"}
NHAN_NHOM_BENH = {"truyen_nhiem": "Truyền nhiễm, mẹ - sơ sinh, dinh dưỡng",
                  "khong_lay": "Không lây nhiễm", "chan_thuong": "Chấn thương"}
KIEU_GACH = ("", "//", "..", "xx")

class VeBieuDo:
    """Dung bon hinh ket qua tu PhanTichChiYTe va luu vao thu muc dich."""

    def __init__(self, phan_tich: PhanTichChiYTe,
                 ten_tep: tuple[str, ...] | list[str] = TEN_TEP_HINH,
                 nhan_gioi_tinh: dict[str, str] | None = None,
                 nhan_nhom_benh: dict[str, str] | None = None) -> None:
        """Khoi tao tren mot bo phan tich da san sang.
        Tham so: 
            phan_tich: doi tuong PhanTichChiYTe (quan he chua: lop nay chua doi tuong do).
            ten_tep: ten bon tep png theo thu tu hinh 1 den hinh 4.
            nhan_gioi_tinh, nhan_nhom_benh: nhan hien tren hinh; None thi dung mac dinh.
        Ngoai le:
            CauHinhError: khi dpi_hinh nho hon 150 hoac khong du 4 ten tep."""
        self._phan_tich = phan_tich
        self._ten_tep = tuple(ten_tep)
        self._nhan_gioi_tinh = dict(nhan_gioi_tinh or NHAN_GIOI_TINH)
        self._nhan_nhom_benh = dict(nhan_nhom_benh or NHAN_NHOM_BENH)
        if len(self._ten_tep) != 4:
            raise CauHinhError("Can dung 4 ten tep hinh.", cot="tham_so.bieu_do.ten_tep")
        if phan_tich.tham_so.dpi_hinh < DPI_TOI_THIEU:
            raise CauHinhError(f"dpi_hinh phai tu {DPI_TOI_THIEU} tro len.")

    @classmethod
    def tu_cau_hinh(cls, df: pd.DataFrame, cau_hinh: CauHinh | None = None) -> "VeBieuDo":
        """Tao mot doi tuong tu bang sach va tep cau_hinh.yaml.
        Tham so: 
            df: bang du lieu da lam sach.
            cau_hinh: cau hinh; None thi dung CauHinh.mac_dinh().
        Tra ve: 
            Doi tuong VeBieuDo san sang ve.
        Ngoai le:
            CauHinhError: khi tep co cau hinh khong hop le.
            BangRongError, ThieuCotError, CotRongError: khi bang sach khong hop le.
        """
        ch = cau_hinh if cau_hinh is not None else CauHinh.mac_dinh()
        phan_tich = PhanTichChiYTe.tu_cau_hinh(df, ch)
        thieu = [c for c in ch.cot_bat_buoc("bieu_do") if c not in phan_tich.cac_cot]
        if thieu:
            raise ThieuCotError(thieu)
        cau_hinh_hinh = ch.tham_so_bieu_do
        return cls(phan_tich, cau_hinh_hinh["ten_tep"], cau_hinh_hinh["nhan_gioi_tinh"],
                   cau_hinh_hinh["nhan_nhom_benh"])

    @property
    def phan_tich(self) -> PhanTichChiYTe:
        """Bo phan tich dang dung (chi doc)."""
        return self._phan_tich
    
    def _nhan_gioi(self, gioi: str) -> str:
        """Ten gioi tinh de hien tren hinh."""
        return self._nhan_gioi_tinh.get(gioi, str(gioi).title())
 
    @staticmethod
    def _khoang_nam(bang: pd.DataFrame, cot_nam: str) -> str:
        """Chuoi khoang nam ``dau-cuoi`` cua bang, dung trong tieu de."""
        return f"{int(bang[cot_nam].min())}–{int(bang[cot_nam].max())}"

    def ve_tuoi_tho(self, bang: pd.DataFrame) -> Figure:
        """Hinh 1: duong tuoi tho luc sinh theo nam, tach nam va nu.
        Tham so:
            bang: bang tra ve tu PhanTichChiYTe.tinh_thay_doi.
        Tra ve:
            Doi tuong Figure, chua luu ra tep.
        """
        ts = self._phan_tich.tham_so
        hinh = Figure(figsize=(8, 4.5))
        truc = hinh.subplots()
        for gioi, nhom in bang.groupby(ts.cot_gioi_tinh):
            truc.plot(nhom[ts.cot_nam], nhom["tuoi_tho"], marker="o", markersize=3,
                      label=self._nhan_gioi(gioi))
        truc.set_title(f"Tuổi thọ lúc sinh của người Việt, {self._khoang_nam(bang, ts.cot_nam)}")
        truc.set_xlabel("Năm")
        truc.set_ylabel("Tuổi thọ lúc sinh (năm; trục tung không bắt đầu từ 0)")
        truc.grid(alpha=0.3)
        truc.legend(title="Giới tính")
        return hinh

    def ve_chi_y_te(self, bang: pd.DataFrame) -> Figure:
        """Hinh 2: duong chi y te cong binh quan dau nguoi theo nam.
        Tham so:
            bang: bang tra ve tu PhanTichChiYTe.tinh_thay_doi.
        Tra ve:
            Doi tuong Figure, chua luu ra tep.
        """
        ts = self._phan_tich.tham_so
        chi = bang.groupby(ts.cot_nam)["chi_y_te_cong_thuc"].mean()
        hinh = Figure(figsize=(8, 4.5))
        truc = hinh.subplots()
        truc.plot(chi.index, chi.values, marker="o", markersize=3,
                  label="Chi y tế công bình quân đầu người")
        truc.set_ylim(bottom=0)
        truc.set_title(f"Chi y tế công bình quân đầu người, {self._khoang_nam(bang, ts.cot_nam)}")
        truc.set_xlabel("Năm")
        truc.set_ylabel(ts.don_vi_chi)
        truc.grid(alpha=0.3)
        truc.legend()
        return hinh

    def ve_nam_tang_cham(self, bang_da_danh_dau: pd.DataFrame) -> Figure:
        """Hinh 3: thay doi tuoi tho moi nam, danh dau nam tang cham du chi tang.
        Moi giai tinh la mot khung. Duong ngang net dut la nguong phan vi; dau tron la nam
        tuoi tho tang cham du chi tang; dau X la nam do co them DALY giam cham.

        Tham so:
            bang_da_danh_dau: bang tra ve tu PhanTichChiYTe.danh_dau_nam_tang_it.
        Tra ve:
            Doi tuong Figure, chua luu ra tep.
        """
        ts = self._phan_tich.tham_so
        cac_gioi = list(bang_da_danh_dau.groupby(ts.cot_gioi_tinh).groups)
        hinh = Figure(figsize=(6 * len(cac_gioi), 4.5), layout="constrained")
        cac_truc = np.atleast_1d(hinh.subplots(1, len(cac_gioi), sharey=True))
        for truc, gioi in zip(cac_truc, cac_gioi):
            nhom = bang_da_danh_dau[bang_da_danh_dau[ts.cot_gioi_tinh] == gioi]
            truc.plot(nhom[ts.cot_nam], nhom["thay_doi_tuoi_tho"], color="gray", linewidth=1,
                      label="Thay đổi tuổi thọ so với năm trước")
            truc.axhline(nhom["nguong_tuoi_tho_tang_it"].iloc[0], linestyle="--", color="black",
                         linewidth=1, label=f"Ngưỡng phân vị {ts.phan_vi_tang_it:.0%}")
            chi_p3 = nhom[nhom["tang_cham_du_chi_tang"] & ~nhom["co_dong_thoi"]]
            ca_hai = nhom[nhom["co_dong_thoi"]]
            truc.scatter(chi_p3[ts.cot_nam], chi_p3["thay_doi_tuoi_tho"], marker="o", s=50,
                         zorder=3, label="Tuổi thọ tăng chậm dù chi y tế tăng")
            truc.scatter(ca_hai[ts.cot_nam], ca_hai["thay_doi_tuoi_tho"], marker="X", s=90,
                         zorder=3, label="... và DALY giảm chậm")
            truc.set_title(self._nhan_gioi(gioi))
            truc.set_xlabel("Năm")
            truc.grid(alpha=0.3)
            truc.legend(fontsize=8)
        cac_truc[0].set_ylabel("Thay đổi tuổi thọ so với năm trước (năm)")
        hinh.suptitle("Những năm tuổi thọ tăng chậm dù chi y tế công tăng")
        return hinh

    def ve_dong_gop(self, dong_gop: pd.DataFrame) -> Figure:
        """Hinh 4: dong gop cua tung nhom benh vao thay doi DALY, theo giai doan.

        Moi giai tinh la mot khung; cot nhom theo giai doan, moi nhom benh mot kieu gach.
        Gia tri am nghia la DALY giam.
        Tham so:
            dong_gop: bang tra ve tu PhanTichChiYTe.dong_gop_nhom_benh voi theo=["giai_doan"].
        Tra ve:
            Doi tuong Figure, chua luu ra tep.
        """
        ts = self._phan_tich.tham_so
        cac_gioi = sorted(dong_gop[ts.cot_gioi_tinh].unique())
        cac_giai_doan = sorted(dong_gop["giai_doan"].unique())
        cac_nhom = self._phan_tich.cac_nhom_benh
        be_rong = 0.8 / max(len(cac_nhom), 1)
        hinh = Figure(figsize=(6 * len(cac_gioi), 4.5), layout="constrained")
        cac_truc = np.atleast_1d(hinh.subplots(1, len(cac_gioi), sharey=True))
        vi_tri = np.arange(len(cac_giai_doan))
        for truc, gioi in zip(cac_truc, cac_gioi):
            bang = dong_gop[dong_gop[ts.cot_gioi_tinh] == gioi]
            for i, nhom in enumerate(cac_nhom):
                gia_tri = (bang[bang[ts.cot_nhom_benh] == nhom].set_index("giai_doan")
                           ["dong_gop_nhom_benh"].reindex(cac_giai_doan).fillna(0.0))
                truc.bar(vi_tri + (i - (len(cac_nhom) - 1) / 2) * be_rong, gia_tri.values,
                         width=be_rong, hatch=KIEU_GACH[i % len(KIEU_GACH)], edgecolor="black",
                         label=self._nhan_nhom_benh.get(nhom, nhom))
            truc.axhline(0, color="black", linewidth=0.8)
            truc.set_xticks(vi_tri, cac_giai_doan)
            truc.set_title(self._nhan_gioi(gioi))
            truc.set_xlabel("Giai đoạn")
            truc.grid(axis="y", alpha=0.3)
        cac_truc[0].set_ylabel(f"Thay đổi {ts.don_vi_daly}; âm = giảm")
        hinh.legend(*cac_truc[0].get_legend_handles_labels(), loc="outside lower center",
                    ncol=max(len(cac_nhom), 1), fontsize=9)
        hinh.suptitle("Đóng góp của từng nhóm bệnh vào thay đổi DALY chuẩn hoá tuổi")
        return hinh

    def ve_tat_ca(self, thu_muc_ra: str | Path) -> list[Path]:
        """Ve bon hinh va luu thanh tep png trong thu muc dich.

        Tham so:
            thu_muc_ra: thu muc se chua cac tep png; tao moi neu chua co.
        Tra ve:
            Danh sach duong dan bon tep da luu, theo thu tu hinh 1 den hinh 4.
        """
        thu_muc = Path(thu_muc_ra)
        thu_muc.mkdir(parents=True, exist_ok=True)
        thay_doi = self._phan_tich.tinh_thay_doi()
        bang = self._phan_tich.danh_dau_nam_tang_it(thay_doi)
        dong_gop = self._phan_tich.dong_gop_nhom_benh(bang, ["giai_doan"])
        cac_hinh = (self.ve_tuoi_tho(thay_doi), self.ve_chi_y_te(thay_doi),
                    self.ve_nam_tang_cham(bang), self.ve_dong_gop(dong_gop))
        duong_dan = []
        for hinh, ten in zip(cac_hinh, self._ten_tep):
            tep = thu_muc / ten
            hinh.savefig(tep, dpi=self._phan_tich.tham_so.dpi_hinh, bbox_inches="tight")
            logger.info("Da luu hinh %s", tep)
            duong_dan.append(tep)
        return duong_dan


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Ve cac bieu do ket qua va luu vao thu muc dich.

    Tham so:
        df: bang du lieu da lam sach.
        thu_muc_ra: thu muc se chua cac tep png.

    Tra ve:
        Danh sach duong dan cac tep png da luu.

    Ngoai le:
        BangRongError: khi df rong.
        ThieuCotError: khi df thieu cot bat buoc.
        CotRongError: khi mot cot so lieu toan gia tri thieu.
    """
    def __len__(self) -> int:
        """So dong bang du lieu dang phan tich"""
        return len(self._df)
