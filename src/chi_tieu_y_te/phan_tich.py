"""Phan tich chi y te cong, tuoi tho va ganh nang benh tat (DALY) cua Viet Nam.

Mo-dun nay tra loi cau hoi: o nhung nam tuoi tho tang cham du chi y te cong
binh quan dau nguoi tang, ganh nang benh tat co giam cham tuong ung hay khong,
va moi nhom benh dong gop bao nhieu vao su thay doi do o nam va nu."""

from dataclasses import dataclass
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import BangRongError, CotRongError, LoiDuAn, ThieuCotError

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
        """Dung tham so tu doi tuong cau hinh
        Tham so: 
            cau_hinh: doi tuong CauHinh da duoc kiem tra, co thuoc tinh "phan tich
        Tra ve:
            Doi tuong ThamSoPhanTich bat bien
        Ngoai le:
            LoiDuAn: khi muc "phan tich" sai khoa, phan vi ngoai (0,1) 
                     hoac thieu nam goc khi co cot chi so gia
        """
        muc = dict(cau_hinh.phan_tich)
        for khoa in ("gioi_tinh", "nam_loai_tru"):
            muc[khoa] = tuple(muc.get(khoa) or ())
        muc["cac_giai_doan"] = tuple(tuple(g) for g in muc.get("cac_giai_doan") or ())
        try:
            tham_so = cls(**muc)
        except TypeError as loi:
            raise LoiDuAn(f"Muc 'phan_tich' trong cau hinh sai khoa: {loi}") from loi
        for ten in ("phan_vi_tuoi_tho_tang_it", "phan_vi_daly_giam_it"):
            if not 0.0 < getattr(tham_so, ten) < 1.0:
                raise LoiDuAn(f"{ten} trong cau hinh phai nam trong khoang (0, 1)")
        if tham_so.cot_chi_so_gia and tham_so.nam_goc_gia is None:
            raise LoiDuAn("Co cot_chi_so_gia thi phai khai bao nam_goc_gia")
        return tham_so

    @property
    def cot_so_lieu(self) -> list[str]:
        """Danh sach cot so lieu dung de tong hop mo ta"""
        return [self.cot_tuoi_tho, self.cot_chi_cong, self.cot_daly]

class PhanTichYTe:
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

    def __repr__(self) -> str:
        ts = self._tham_so
        return (f"PhanTichYTe(so_dong={len(self._df)}, gioi_tinh={list(ts.gioi_tinh)}, "
                f"phan_vi=({ts.phan_vi_tuoi_tho_tang_it}, {ts.phan_vi_daily_giam_it}))")

    def __len__(self) -> int:
        return len(self._df)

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
            raise ThieuCotError(f"Bang du lieu thieu cot bat buoc: {thieu}")
        if df.empty:
            raise BangRongError("Bang du lieu rong, khong co dong nao de phan tich")
        for cot in ts.cot_so_lieu:
            if df[cot].isna().all():
                raise CotRongError(f"Cot '{cot}' toan gia tri thieu")

    
    def _thay_doi_lien_nam(self, chuoi: pd.DataFrame, cot: str) -> pd.Series:
        """Nam sau tru nam truoc theo gioi tinh; NaN neu hai nam khong lien tiep"""
        ts = self._tham_so
        nhom = chuoi.groupby(ts.cot_gioi_tinh)
        return nhom[cot].diff().where(nhom[ts.cot_nam].diff() == 1)

    def _daly_tat_ca(self, df: pd.DataFrame) -> pd.Series:
        """DALY tat ca nguyen nhan theo (nam, gioi_tinh): 
                dung dong nhom neu co, neu khong thi cong 3 nhom"""
        ts = self._tham_so
        khoa = [ts.cot_nam, ts.cot_gioi_tinh]
        tong = df[df[ts.cot_nhom_benh] == ts.nhom_benh_tong]
        if tong.empty:
            tong = df
            ham = lambda g: g[ts.cot_daly].sum(min_count=1)  # noqa: E731
            return tong.groupby(khoa).apply(ham, include_groups=False).rename("daly_tat_ca")
        return tong.groupby(khoa)[ts.cot_daly].mean().rename("daly_tat_ca")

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
        raise NotImplementedError
    
    def danh_dau_nam_tang_it(self, thay_doi: pd.DataFrame) -> pd.DataFrame:
        """Danh dau nam tuoi tho tang it, DALY giam it va nam xay ra dong thoi ca hai.

        Tham so:
            thay_doi: bang tra ve tu tinh_thay_doi.

        Tra ve:
            Ban sao bang them cot nguong_tuoi_tho_tang_it, tuoi_tho_tang_it,
            nguong_daly_giam_it, daly_giam_it, co_dong_thoi, giai_doan.

        Ngoai le:
            ThieuCotError: khi bang khong co cot thay doi can thiet.
        """        
        raise NotImplementedError

    

    def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
        """Tong hop so lieu theo cac cot duoc chi dinh.

        Tham so:
            df: bang du lieu da lam sach.
            theo: danh sach ten cot dung de nhom.

        Tra ve:
            Bang moi, moi dong la mot nhom, kem cac cot thong ke mo ta.

        Ngoai le:
            ThieuCotError: khi mot ten cot trong `theo` khong co trong df.
        """
        raise NotImplementedError

    