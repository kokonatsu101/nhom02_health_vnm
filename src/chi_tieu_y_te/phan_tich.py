"""Phan tich chi y te cong, tuoi tho va ganh nang benh tat (DALY) cua Viet Nam.

Mo-dun nay tra loi cau hoi: o nhung nam tuoi tho tang cham du chi y te cong
binh quan dau nguoi tang, ganh nang benh tat co giam cham tuong ung hay khong,
va moi nhom benh dong gop bao nhieu vao su thay doi do o nam va nu."""

from dataclasses import dataclass

@dataclass(frozen=True)
class ThamSoPhanTich:
    """Tham so cua khau phan tich,  doc tu muc ``phan_tich`` trong cau_hinh.yaml"""
    cot_nam:                 str
    cot_gioi_tinh:           str
    cot_nhom_benh:           str
    cot_tuoi_tho:            str
    cot_chi_te_cong_thuc:    str
    cot_daly_chuan_hoa_tuoi: str
    cot_chi_so_gia:          str | None
    nhom_benh_tong:          str | None
    ds_gioi_tinh:           tuple[str,...]
    phan_vi_tang_it:     float
    sai_so_mau_so:       float
    so_chu_so_lam_tron:  int

    @classmethod
    def tu_cau_hinh(cls, cau_hinh: CauHinh) -> "ThamSoPhanTich":
        """Dung tham so tu doi tuong cau hinh"""
        raise NotImplementedError

    @property
    def cot_so_lieu(self) -> list[str]:
        """Danh sach cot so lieu dung de tong hop mo ta"""
        raise NotImplementedError