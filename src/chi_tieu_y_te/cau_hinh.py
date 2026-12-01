"""Doc va kiem tra cau_hinh.yaml, cung cap gia tri cau hinh cho cac khau khac."""
from __future__ import annotations

import copy
from pathlib import Path, PureWindowsPath
from typing import Any

import yaml

from .lop_co_so import CauHinhError


class CauHinh:
    """Giu cau hinh da kiem tra cua chuong trinh; moi khau doc gia tri tu day.

    Thuoc tinh lop:
        KHOA_BAT_BUOC: cac khoa cap ngoai cung bat buoc phai co.
        KHOA_DUONG_DAN: cac khoa bat buoc trong muc `duong_dan`.
    """

    KHOA_BAT_BUOC = ("nhom", "thanh_vien", "cau_hoi", "seed", "duong_dan", "nguon_du_lieu",
                     "who", "gbd", "moc_nam", "chuan_hoa", "phan_tich")
    KHOA_DUONG_DAN = ("raw", "external", "interim", "processed", "hinh", "bang", "tom_tat",
                      "nhat_ky", "du_lieu_nap", "du_lieu_sach")

    def __init__(self, du_lieu: dict[str, Any], thu_muc_goc: str | Path,
                 ten_tep: str = "cau_hinh.yaml") -> None:
        """Nhan noi dung cau hinh da doc, kiem tra gia tri roi luu lai.

        Tham so:
            du_lieu: tu dien doc tu cau_hinh.yaml.
            thu_muc_goc: thu muc goc kho ma, noi cac duong dan tuong doi duoc tinh tu do.
            ten_tep: ten tep cau hinh, chi dung de ghi vao thong bao loi.

        Ngoai le:
            CauHinhError: khi thieu khoa, sai kieu hoac gia tri khong hop le.
        """
        self._ten_tep = ten_tep
        self._goc = Path(thu_muc_goc)
        self._du_lieu = copy.deepcopy(du_lieu)
        self._kiem_tra()

    @classmethod
    def tu_tep(cls, duong_dan: str | Path,
               thu_muc_goc: str | Path | None = None) -> CauHinh:
        """Doc cau_hinh.yaml tu tep va tao doi tuong CauHinh da kiem tra.

        Tham so:
            duong_dan: duong dan toi tep cau_hinh.yaml.
            thu_muc_goc: thu muc goc kho ma; mac dinh la thu muc chua tep cau hinh.

        Tra ve:
            Doi tuong CauHinh hop le.

        Ngoai le:
            CauHinhError: khi khong co tep, tep khong doc duoc, sai cu phap YAML
                hoac noi dung khong hop le.
        """
        tep = Path(duong_dan)
        if not tep.is_file():
            raise CauHinhError("Khong tim thay tep cau hinh.", tep)
        try:
            du_lieu = yaml.safe_load(tep.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError) as loi:
            raise CauHinhError(f"Khong doc duoc tep ({loi}).", tep) from loi
        except yaml.YAMLError as loi:
            raise CauHinhError(f"Sai cu phap YAML ({loi}).", tep) from loi
        if not isinstance(du_lieu, dict):
            raise CauHinhError("Noi dung phai la mot tu dien khoa: gia tri.", tep)
        goc = tep.resolve().parent if thu_muc_goc is None else thu_muc_goc
        return cls(du_lieu, goc, tep.name)

    # ------------------------------------------------------------------ kiem tra
    def _loi(self, thong_bao: str) -> CauHinhError:
        """Tao CauHinhError gan voi ten tep cau hinh."""
        return CauHinhError(thong_bao, self._ten_tep)

    def _lay(self, khoa: str, kieu: type, goc: dict[str, Any] | None = None) -> Any:
        """Lay gia tri theo khoa va kiem tra kieu; bao loi neu thieu hoac sai kieu."""
        nguon = self._du_lieu if goc is None else goc
        if khoa not in nguon:
            raise self._loi(f"Thieu khoa '{khoa}'.")
        gia_tri = nguon[khoa]
        sai_bool = kieu is int and isinstance(gia_tri, bool)
        if not isinstance(gia_tri, kieu) or sai_bool:
            raise self._loi(f"Khoa '{khoa}' phai co kieu {kieu.__name__}, "
                            f"dang la {type(gia_tri).__name__}.")
        return gia_tri

    @staticmethod
    def _la_duong_dan_tuong_doi(chuoi: str) -> bool:
        """Cho biet chuoi la duong dan tuong doi, khong tuyet doi va khong chua '..'."""
        kieu_win = PureWindowsPath(chuoi)
        if Path(chuoi).is_absolute() or kieu_win.is_absolute() or kieu_win.drive:
            return False
        return ".." not in kieu_win.parts

    def _kiem_tra_duong_dan(self, khoa: str, chuoi: str) -> None:
        """Bao loi neu `chuoi` rong hoac khong phai duong dan tuong doi."""
        if not chuoi.strip() or not self._la_duong_dan_tuong_doi(chuoi):
            raise self._loi(f"'{khoa}' phai la duong dan tuong doi, khong rong: '{chuoi}'.")

    def _kiem_tra_danh_sach_chuoi(self, khoa: str, goc: dict[str, Any],
                                  khong_rong: bool) -> None:
        """Kiem tra `khoa` la danh sach chuoi khong rong (neu `khong_rong`)."""
        ds = self._lay(khoa, list, goc)
        if khong_rong and not ds:
            raise self._loi(f"Danh sach '{khoa}' khong duoc rong.")
        if not all(isinstance(x, str) and x for x in ds):
            raise self._loi(f"Moi phan tu cua '{khoa}' phai la chuoi khong rong.")

    def _kiem_tra_tu_dien_chuoi(self, khoa: str, goc: dict[str, Any]) -> None:
        """Kiem tra `khoa` la tu dien khong rong, ca khoa va gia tri deu la chuoi."""
        td = self._lay(khoa, dict, goc)
        if not td:
            raise self._loi(f"'{khoa}' khong duoc rong.")
        if not all(isinstance(k, str) and isinstance(v, str) for k, v in td.items()):
            raise self._loi(f"Khoa va gia tri trong '{khoa}' phai deu la chuoi.")

    def _kiem_tra(self) -> None:
        """Kiem tra toan bo cau hinh; dung o loi dau tien gap phai."""
        thieu = [k for k in self.KHOA_BAT_BUOC if k not in self._du_lieu]
        if thieu:
            raise self._loi("Thieu khoa bat buoc: " + ", ".join(thieu) + ".")

        self._lay("nhom", str)
        self._lay("cau_hoi", str)
        if self._lay("seed", int) < 0:
            raise self._loi("'seed' phai la so nguyen khong am.")
        self._kiem_tra_danh_sach_chuoi("thanh_vien", self._du_lieu, khong_rong=True)
        if not 3 <= len(self._du_lieu["thanh_vien"]) <= 4:
            raise self._loi("'thanh_vien' phai co tu 3 den 4 ma so sinh vien.")

        duong_dan = self._lay("duong_dan", dict)
        for khoa in self.KHOA_DUONG_DAN:
            self._kiem_tra_duong_dan(khoa, self._lay(khoa, str, duong_dan))

        nguon = self._lay("nguon_du_lieu", list)
        if len(nguon) < 2:
            raise self._loi("'nguon_du_lieu' phai co it nhat hai nguon.")
        for muc in nguon:
            if not isinstance(muc, dict):
                raise self._loi("Moi muc trong 'nguon_du_lieu' phai la tu dien.")
            self._lay("ten", str, muc)
            self._lay("loai", str, muc)
            self._kiem_tra_duong_dan("nguon_du_lieu.duong_dan",
                                     self._lay("duong_dan", str, muc))

        who = self._lay("who", dict)
        self._kiem_tra_danh_sach_chuoi("ma_chi_so", who, khong_rong=True)
        self._kiem_tra_danh_sach_chuoi("ma_chi_so_tuy_chon", who, khong_rong=False)
        self._kiem_tra_tu_dien_chuoi("doi_ten", who)

        gbd = self._lay("gbd", dict)
        self._lay("nhom_tuoi", str, gbd)
        self._lay("loai_chi_so", str, gbd)
        self._kiem_tra_danh_sach_chuoi("cot_hang_so", gbd, khong_rong=False)
        self._kiem_tra_tu_dien_chuoi("doi_ten", gbd)

        moc = self._lay("moc_nam", dict)
        tu, den = self._lay("tu", int, moc), self._lay("den", int, moc)
        if tu > den:
            raise self._loi(f"'moc_nam' khong hop le: tu={tu} lon hon den={den}.")

        chuan_hoa = self._lay("chuan_hoa", dict)
        for khoa in ("gioi_tinh", "nhom_benh"):
            self._kiem_tra_tu_dien_chuoi(khoa, chuan_hoa)

        phan_tich = self._lay("phan_tich", dict)
        self._kiem_tra_danh_sach_chuoi("tong_hop_theo", phan_tich, khong_rong=True)
        self._lay("ten_bang_tong_hop", str, phan_tich)
        phan_vi = phan_tich.get("phan_vi_nguong")
        if (not isinstance(phan_vi, (int, float)) or isinstance(phan_vi, bool)
                or not 0 < phan_vi < 1):
            raise self._loi("'phan_vi_nguong' phai la so trong khoang (0, 1).")

    # ------------------------------------------------------------------ truy cap
    @property
    def thu_muc_goc(self) -> Path:
        """Thu muc goc kho ma, dung de ghep voi cac duong dan tuong doi."""
        return self._goc

    @property
    def nhom(self) -> str:
        """Ma so nhom, vi du "02"."""
        return self._du_lieu["nhom"]

    @property
    def thanh_vien(self) -> list[str]:
        """Danh sach MSSV cac thanh vien."""
        return list(self._du_lieu["thanh_vien"])

    @property
    def cau_hoi(self) -> str:
        """Cau hoi phan tich cua de tai."""
        return self._du_lieu["cau_hoi"]

    @property
    def seed(self) -> int:
        """Gia tri seed dung cho moi cho co yeu to ngau nhien."""
        return self._du_lieu["seed"]

    @property
    def nguon_du_lieu(self) -> list[dict[str, str]]:
        """Danh sach nguon du lieu, moi nguon gom ten, loai, duong_dan."""
        return copy.deepcopy(self._du_lieu["nguon_du_lieu"])

    @property
    def ma_chi_so_who(self) -> list[str]:
        """Ma chi so WHO bat buoc phai lay."""
        return list(self._du_lieu["who"]["ma_chi_so"])

    @property
    def ma_chi_so_who_tuy_chon(self) -> list[str]:
        """Ma chi so WHO lay them neu co trong du lieu."""
        return list(self._du_lieu["who"]["ma_chi_so_tuy_chon"])

    @property
    def doi_ten_who(self) -> dict[str, str]:
        """Bang doi ten cot goc cua tep WHO sang ten bien cua nhom."""
        return dict(self._du_lieu["who"]["doi_ten"])

    @property
    def doi_ten_gbd(self) -> dict[str, str]:
        """Bang doi ten cot goc cua tep GBD sang ten bien cua nhom."""
        return dict(self._du_lieu["gbd"]["doi_ten"])

    @property
    def loc_gbd(self) -> dict[str, str]:
        """Dieu kien loc GBD: gia tri `nhom_tuoi` va `loai_chi_so` can giu."""
        gbd = self._du_lieu["gbd"]
        return {"nhom_tuoi": gbd["nhom_tuoi"], "loai_chi_so": gbd["loai_chi_so"]}

    @property
    def cot_hang_so_gbd(self) -> list[str]:
        """Cac cot GBD phai hang so, kiem tra roi bo sau khi nap."""
        return list(self._du_lieu["gbd"]["cot_hang_so"])

    @property
    def moc_nam(self) -> tuple[int, int]:
        """Khoang nam giu lai, dang (nam_dau, nam_cuoi), gom ca hai dau mut."""
        moc = self._du_lieu["moc_nam"]
        return moc["tu"], moc["den"]

    @property
    def quy_tac_chuan_hoa(self) -> dict[str, dict[str, str]]:
        """Quy tac chuan hoa danh muc: {ten_cot: {gia_tri_goc: gia_tri_chuan}}."""
        return copy.deepcopy(self._du_lieu["chuan_hoa"])

    @property
    def tham_so_phan_tich(self) -> dict[str, Any]:
        """Tham so khau phan tich: cot nhom, phan vi nguong, ten bang tong hop."""
        return copy.deepcopy(self._du_lieu["phan_tich"])

    def duong_dan(self, khoa: str) -> Path:
        """Tra ve duong dan da ghep voi thu muc goc cho mot khoa trong muc `duong_dan`.

        Tham so:
            khoa: mot trong `KHOA_DUONG_DAN`, vi du "raw" hoac "tom_tat".

        Tra ve:
            Duong dan day du tinh tu thu muc goc kho ma.

        Ngoai le:
            CauHinhError: khi `khoa` khong co trong muc `duong_dan`.
        """
        duong_dan = self._du_lieu["duong_dan"]
        if khoa not in duong_dan:
            raise self._loi(f"Khong co duong dan mang khoa '{khoa}'.")
        return self._goc / duong_dan[khoa]

    def __repr__(self) -> str:
        """Tom tat cau hinh: nhom, so thanh vien, seed, khoang nam, thu muc goc."""
        return (f"CauHinh(nhom={self.nhom!r}, thanh_vien={len(self.thanh_vien)}, "
                f"seed={self.seed}, moc_nam={self.moc_nam}, goc={str(self._goc)!r})")
