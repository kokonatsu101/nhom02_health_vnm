"""Phan tich chi y te cong, tuoi tho va ganh nang benh tat (DALY) cua Viet Nam.

Mo-dun nay tra loi cau hoi: o nhung nam tuoi tho tang cham du chi y te cong
binh quan dau nguoi tang, ganh nang benh tat co giam cham tuong ung hay khong,
va moi nhom benh dong gop bao nhieu vao su thay doi do o nam va nu."""

from dataclasses import dataclass
import pandas as pd

@dataclass(frozen=True)
class ThamSoPhanTich:
    """Tham so cua khau phan tich,  doc tu muc ``phan_tich`` trong cau_hinh.yaml"""
    cot_nam: str
    cot_gioi_tinh: str
    cot_nhom_benh: str
    cot_tuoi_tho: str
    cot_chi_cong: str
    cot_daly: str
    cot_chi_so_gia: str | None
    nam_goc_gia: str | None
    nhom_benh_tong: str
    ds_gioi_tinh: tuple[str, ...]
    nam_loai_tru: tuple[int, ...]
    cac_giai_doan: tuple[tuple[int, int], ...]
    phan_vi_tuoi_tho_tang_it: float
    phan_vi_daily_giam_it: float
    sai_so_mau_so: float
    so_chu_so_lam_tron: int

    @classmethod
    def tu_cau_hinh(cls, cau_hinh: CauHinh) -> "ThamSoPhanTich":
        """Dung tham so tu doi tuong cau hinh"""
        raise NotImplementedError

    @property
    def cot_so_lieu(self) -> list[str]:
        """Danh sach cot so lieu dung de tong hop mo ta"""
        raise NotImplementedError

class PhanTichYTe:
    """Tinh sai phan theo nam, danh dau nam tuoi tang it va phan ra dong gop cua cac nhom benh"""
    def __init__(self, df: pd.DataFrame, tham_so: ThamSoPhanTich) -> None:
        """Khoi tao tren bang sach, khong sua bang goc"""
        self._tham_so = tham_so
        self._df = df

    def _lam_tron(self, so:float) -> float|None:
        """Lam tron theo cau hinh; tra None neu là NaN de ghi duoc vao JSON"""
        raise NotImplementedError

    def _kiem_tra(self, df: pd.DataFrame) -> None:
        """Kiem tra tinh hop le cua du lieu dau vao"""
        raise NotImplementedError

    def _sai_phan_lien_nam(self, chuoi: pd.DataFrame, cot: str) -> pd.Series:
        """Sai phan na, sau tru nam truoc theo gioi tinh; NaN neu hai nam khong lien tiep"""
        raise NotImplementedError

    def tinh_sai_phan(self) -> pd.DataFrame:
        """Tinh chuoi theo nam va sai phan cua tuoi tho, chi y te cong thuc, DALY tong"""
        raise NotImplementedError

    def danh_dau_nam_tang_it(self, sai_phan: pd.DataFrame) -> pd.DataFrame:
        """Danh dau nam chi y te cong tang nhung tuoi tho tang it"""
        raise NotImplementedError

    def phan_ra_nhom_benh(self, sai_phan: pd.DataFrame) -> pd.DataFrame:
        """Phan ra muc dong gop cua tung nhom benh vao su thay doi DALY"""
        raise NotImplementedError

    def tong_hop_mo_ta(self) -> dict[str, object]:
        """Tong hop cac chi so thong ke mo ta co ban"""
        raise NotImplementedError

    def chay_toan_bo(self) -> dict[str, object]:
        """Chay toan bo quy trinh phan tich va tra ve ket qua tong hop"""
        raise NotImplementedError