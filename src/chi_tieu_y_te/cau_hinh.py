"""Doc, kiem tra va cung cap cau hinh chung cua chuong trinh."""

from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import Any, ClassVar

import yaml

from .lop_co_so import CauHinhError


class CauHinh:
    """Quan ly cau hinh va cung cap ban sao cac gia tri cho cac mo-dun."""

    TEN_TEP_MAC_DINH = "cau_hinh.yaml"
    DPI_TOI_THIEU = 150
    SO_HINH = 5

    CAC_MUC_BAT_BUOC = (
        "du_an", "duong_dan", "nguon", "tham_so", "cot", "doi_ten_cot",
        "chi_so_who", "loc_gbd", "chuan_hoa_danh_muc", "gia_tri_thieu",
        "phan_tich", "nhan_bieu_do",
    )
    CAC_DUONG_DAN_BAT_BUOC = (
        "raw", "external", "interim", "processed", "ket_qua",
        "hinh", "bang", "tom_tat", "nhat_ky",
        "du_lieu_tho", "du_lieu_sach", "trang_thai",
    )
    _hien_hanh: ClassVar[CauHinh | None] = None

    def __init__(
        self,
        du_lieu: dict[str, Any],
        thu_muc_goc: str | Path,
        ten_tep: str = TEN_TEP_MAC_DINH,
    ) -> None:
        """Nhan du lieu YAML va kiem tra ngay.

        Tham so:
            du_lieu: noi dung cau hinh.
            thu_muc_goc: goc kho ma.
            ten_tep: tep hien trong thong bao loi.

        Ngoai le:
            CauHinhError: khi cau hinh khong hop le.
        """
        self._du_lieu = copy.deepcopy(du_lieu)
        self._thu_muc_goc = Path(thu_muc_goc).resolve()
        self._ten_tep = ten_tep
        self._kiem_tra()

    @classmethod
    def tu_tep(
        cls,
        duong_dan: str | Path = TEN_TEP_MAC_DINH,
        thu_muc_goc: str | Path | None = None,
    ) -> CauHinh:
        """Doc YAML va tra ve cau hinh da kiem tra.

        Tham so:
            duong_dan: tep YAML, tinh tu goc neu la duong dan tuong doi.
            thu_muc_goc: mac dinh suy ra tu vi tri ma nguon.

        Tra ve:
            Doi tuong CauHinh.

        Ngoai le:
            CauHinhError: khi khong doc duoc hoac YAML sai.
        """
        goc = (
            Path(thu_muc_goc).resolve()
            if thu_muc_goc is not None else cls.tim_thu_muc_goc()
        )
        tep = Path(duong_dan)
        if not tep.is_absolute():
            tep = goc / tep
        try:
            du_lieu = yaml.safe_load(tep.read_text(encoding="utf-8-sig"))
        except (OSError, UnicodeError, yaml.YAMLError) as loi:
            raise CauHinhError(
                f"Khong doc duoc cau hinh: {loi}", tep=tep
            ) from loi
        return cls(du_lieu, goc, str(tep))

    @staticmethod
    def tim_thu_muc_goc() -> Path:
        """Tim goc kho theo cau truc src/chi_tieu_y_te/cau_hinh.py.

        Tra ve:
            Thu muc goc kho ma (cha cua thu muc src).
        """
        return Path(__file__).resolve().parents[2]

    @classmethod
    def dat_hien_hanh(cls, cau_hinh: CauHinh | None) -> None:
        """Dat cau hinh dung chung cho cac ham cong khai.

        Tham so:
            cau_hinh: cau hinh can dung; None de huy cau hinh hien hanh.
        """
        cls._hien_hanh = cau_hinh

    @classmethod
    def mac_dinh(cls) -> CauHinh:
        """Lay cau hinh hien hanh, neu chua co thi doc tep mac dinh.

        Tra ve:
            Doi tuong CauHinh dang dung.

        Ngoai le:
            CauHinhError: khi tep mac dinh khong doc duoc hoac sai.
        """
        return cls._hien_hanh if cls._hien_hanh is not None else cls.tu_tep()

    @property
    def thu_muc_goc(self) -> Path:
        """Thu muc goc kho ma."""
        return self._thu_muc_goc

    @property
    def seed(self) -> int:
        """Seed cua chuong trinh."""
        return self._du_lieu["tham_so"]["seed"]

    @property
    def khoang_nam(self) -> tuple[int, int]:
        """Nam bat dau va ket thuc nghien cuu."""
        ts = self._du_lieu["tham_so"]
        return ts["nam_bat_dau"], ts["nam_ket_thuc"]

    @property
    def dpi(self) -> int:
        """Do phan giai hinh."""
        return self._du_lieu["tham_so"]["dpi"]

    @property
    def thong_tin_du_an(self) -> dict[str, Any]:
        """Ban sao thong tin nhom va cau hoi."""
        return copy.deepcopy(self._du_lieu["du_an"])

    @property
    def cac_nguon(self) -> dict[str, dict[str, Any]]:
        """Ban sao thong tin cac nguon."""
        return copy.deepcopy(self._du_lieu["nguon"])

    @property
    def cac_bang_tong_hop(self) -> list[dict[str, Any]]:
        """Cac bang can xuat."""
        return copy.deepcopy(self._du_lieu["phan_tich"]["bang"])

    @property
    def gia_tri_thieu(self) -> list[str]:
        """Cac ky hieu thieu khi lam sach."""
        return list(self._du_lieu["gia_tri_thieu"])

    @property
    def ma_nhan_dien(self) -> str:
        """Ma bam noi dung de doi chieu trang thai chay."""
        chuoi = json.dumps(
            self._du_lieu, sort_keys=True, ensure_ascii=False, default=str
        )
        return hashlib.sha256(chuoi.encode("utf-8")).hexdigest()

    def duong_dan(self, ten: str) -> Path:
        """Lay duong dan day du theo ten trong muc duong_dan.

        Tham so:
            ten: khoa trong muc duong_dan, vi du raw, hinh, tom_tat.

        Tra ve:
            Duong dan tinh tu thu muc goc.

        Ngoai le:
            CauHinhError: khi khong co khoa ten.
        """
        return self._thu_muc_goc / self._lay("duong_dan", ten)

    def duong_dan_tuong_doi(self, duong_dan: str | Path) -> str:
        """Doi duong dan sang dang tuong doi de ghi nhat ky.

        Tham so:
            duong_dan: duong dan tuyet doi hoac tuong doi.

        Tra ve:
            Chuoi duong dan tinh tu thu muc goc (dau /); neu nam ngoai
            kho thi chi tra ve ten tep.
        """
        tep = Path(duong_dan)
        if not tep.is_absolute():
            tep = self._thu_muc_goc / tep
        tep = tep.resolve()
        if tep.is_relative_to(self._thu_muc_goc):
            return tep.relative_to(self._thu_muc_goc).as_posix()
        return tep.name

    def nguon(self, ten: str) -> dict[str, Any]:
        """Lay ban sao mo ta mot nguon.

        Tham so:
            ten: khoa nguon, vi du gbd, who, chi_so_gia.

        Tra ve:
            Tu dien mo ta nguon (ten, loai, duong_dan, ...).

        Ngoai le:
            CauHinhError: khi khong co nguon ten.
        """
        return copy.deepcopy(self._lay("nguon", ten))

    def duong_dan_nguon(self, ten: str) -> Path:
        """Lay duong dan day du cua tep nguon.

        Tham so:
            ten: khoa nguon.

        Tra ve:
            Duong dan tep nguon tinh tu thu muc goc.

        Ngoai le:
            CauHinhError: khi khong co nguon ten.
        """
        return self._thu_muc_goc / self.nguon(ten)["duong_dan"]

    def tham_so(self, ten: str) -> Any:
        """Lay ban sao mot tham so trong muc tham_so.

        Tham so:
            ten: ten tham so, vi du phan_vi_tang_it.

        Tra ve:
            Gia tri tham so.

        Ngoai le:
            CauHinhError: khi khong co tham so ten.
        """
        return copy.deepcopy(self._lay("tham_so", ten))

    def cot_bat_buoc(self, ten_bang: str) -> list[str]:
        """Lay danh sach cot bat buoc cua mot bang.

        Tham so:
            ten_bang: khoa trong muc cot, vi du gbd, who, phan_tich.

        Tra ve:
            Danh sach ten cot.

        Ngoai le:
            CauHinhError: khi khong co khoa ten_bang.
        """
        return list(self._lay("cot", ten_bang))

    def doi_ten_cot(self, ten_bang: str) -> dict[str, str]:
        """Lay anh xa doi ten cot cua mot nguon.

        Tham so:
            ten_bang: khoa nguon trong muc doi_ten_cot.

        Tra ve:
            Tu dien {ten_cot_goc: ten_cot_moi}.

        Ngoai le:
            CauHinhError: khi khong co khoa ten_bang.
        """
        return dict(self._lay("doi_ten_cot", ten_bang))

    def chi_so_who(self) -> dict[str, str]:
        """Lay anh xa ten bien phan tich sang ma chi so WHO.

        Tra ve:
            Tu dien {ten_bien: ma_chi_so_who}.
        """
        return dict(self._du_lieu["chi_so_who"])

    def loc_gbd(self) -> dict[str, str]:
        """Lay dieu kien chon ban ghi GBD cho phan tich.

        Tra ve:
            Tu dien {ten_cot: gia_tri_can_chon}.
        """
        return dict(self._du_lieu["loc_gbd"])

    def chuan_hoa_danh_muc(self, ten_cot: str) -> dict[str, str]:
        """Lay quy tac chuan hoa danh muc cua mot cot.

        Tham so:
            ten_cot: ten cot, vi du gioi_tinh, nhom_benh.

        Tra ve:
            Tu dien {nhan_goc: nhan_chuan}.

        Ngoai le:
            CauHinhError: khi khong co quy tac cho ten_cot.
        """
        return dict(self._lay("chuan_hoa_danh_muc", ten_cot))

    def nhan_bieu_do(self, ten: str) -> str:
        """Lay mot nhan dung tren bieu do.

        Tham so:
            ten: khoa trong muc nhan_bieu_do.

        Tra ve:
            Chuoi nhan.

        Ngoai le:
            CauHinhError: khi khong co khoa ten.
        """
        return self._lay("nhan_bieu_do", ten)

    def kiem_tra_cho_phep_ghi(self, duong_dan: str | Path) -> Path:
        """Kiem tra dich ghi nam trong kho va ngoai cac nguon chi doc.

        Tham so:
            duong_dan: tep hoac thu muc dich.

        Tra ve:
            Duong dan da resolve.

        Ngoai le:
            CauHinhError: khi vi tri ghi khong duoc phep.
        """
        dich = Path(duong_dan)
        if not dich.is_absolute():
            dich = self._thu_muc_goc / dich
        dich = dich.resolve()

        if not dich.is_relative_to(self._thu_muc_goc):
            raise self._loi("Khong duoc ghi ngoai kho ma.", str(dich))
        for ten in ("raw", "external"):
            if dich.is_relative_to(self.duong_dan(ten).resolve()):
                raise self._loi("Khong duoc ghi vao nguon chi doc.", str(dich))
        for ten in self._du_lieu["nguon"]:
            if dich == self.duong_dan_nguon(ten).resolve():
                raise self._loi("Khong duoc ghi de tep nguon.", str(dich))
        return dich

    def __repr__(self) -> str:
        """Mo ta ngan gon cau hinh."""
        return f"CauHinh(tep={self._ten_tep!r}, khoang_nam={self.khoang_nam})"

    def _loi(self, thong_bao: str, khoa: str) -> CauHinhError:
        return CauHinhError(thong_bao, tep=self._ten_tep, cot=khoa)

    def _lay(self, muc: str, khoa: str) -> Any:
        if khoa not in self._du_lieu[muc]:
            raise self._loi("Thieu khoa cau hinh.", f"{muc}.{khoa}")
        return self._du_lieu[muc][khoa]

    @staticmethod
    def _la_chuoi(x: Any) -> bool:
        return isinstance(x, str) and bool(x.strip())

    def _ds_chuoi(self, x: Any, khoa: str, cho_rong: bool = False) -> None:
        if (
            not isinstance(x, list)
            or (not x and not cho_rong)
            or not all(self._la_chuoi(v) for v in x)
        ):
            raise self._loi("Phai la danh sach chuoi hop le.", khoa)
        if len(x) != len(set(x)):
            raise self._loi("Danh sach co gia tri trung.", khoa)

    def _anh_xa(self, x: Any, khoa: str, cho_rong: bool = False) -> None:
        if (
            not isinstance(x, dict)
            or (not x and not cho_rong)
            or not all(self._la_chuoi(k) and self._la_chuoi(v) for k, v in x.items())
        ):
            raise self._loi("Phai la anh xa chuoi sang chuoi.", khoa)

    def _duong_dan_hop_le(self, x: Any, khoa: str) -> None:
        if not self._la_chuoi(x):
            raise self._loi("Duong dan phai la chuoi khong rong.", khoa)
        win = PureWindowsPath(x)
        if (
            PurePosixPath(x).is_absolute()
            or win.drive or win.root or ".." in win.parts
            or "\\" in x or "\x00" in x or x.strip() == "."
        ):
            raise self._loi("Dung duong dan tuong doi voi dau '/'.", khoa)
        if not (self._thu_muc_goc / x).resolve().is_relative_to(self._thu_muc_goc):
            raise self._loi("Duong dan vuot ra ngoai kho.", khoa)

    def _kiem_tra(self) -> None:
        if not isinstance(self._du_lieu, dict):
            raise self._loi("YAML phai la tu dien.", "cau_hinh")
        for muc in self.CAC_MUC_BAT_BUOC:
            if muc not in self._du_lieu:
                raise self._loi("Thieu muc bat buoc.", muc)
            if muc != "gia_tri_thieu" and not isinstance(self._du_lieu[muc], dict):
                raise self._loi("Muc nay phai la tu dien.", muc)

        du_an = self._du_lieu["du_an"]
        for ten in ("nhom", "cau_hoi"):
            if not self._la_chuoi(du_an.get(ten)):
                raise self._loi("Phai la chuoi khong rong.", f"du_an.{ten}")
        self._ds_chuoi(du_an.get("thanh_vien"), "du_an.thanh_vien")
        if not 3 <= len(du_an["thanh_vien"]) <= 4:
            raise self._loi("Nhom can 3 den 4 thanh vien.", "du_an.thanh_vien")

        self._kiem_tra_duong_dan()
        self._kiem_tra_quy_tac()
        self._kiem_tra_nguon()
        self._kiem_tra_tham_so()
        self._kiem_tra_phan_tich()

    def _kiem_tra_duong_dan(self) -> None:
        muc = self._du_lieu["duong_dan"]
        for ten in self.CAC_DUONG_DAN_BAT_BUOC:
            if ten not in muc:
                raise self._loi("Thieu duong dan.", f"duong_dan.{ten}")
        for ten, gia_tri in muc.items():
            self._duong_dan_hop_le(gia_tri, f"duong_dan.{ten}")

        for ten in ("interim", "processed", "ket_qua"):
            dich = self.duong_dan(ten).resolve()
            for nguon in ("raw", "external"):
                goc = self.duong_dan(nguon).resolve()
                if dich.is_relative_to(goc) or goc.is_relative_to(dich):
                    raise self._loi(
                        "Thu muc dau ra khong duoc long voi thu muc nguon.",
                        f"duong_dan.{ten}",
                    )

        cha = {
            "du_lieu_tho": "interim", "trang_thai": "interim",
            "du_lieu_sach": "processed", "hinh": "ket_qua",
            "bang": "ket_qua", "tom_tat": "ket_qua", "nhat_ky": "ket_qua",
        }
        for con, ten_cha in cha.items():
            dich = self.duong_dan(con).resolve()
            goc = self.duong_dan(ten_cha).resolve()
            if dich == goc or not dich.is_relative_to(goc):
                raise self._loi(
                    f"Duong dan phai nam trong {ten_cha}.", f"duong_dan.{con}"
                )

        tep = [
            self.duong_dan(k).resolve()
            for k in (
                "du_lieu_tho", "du_lieu_sach", "trang_thai",
                "tom_tat", "nhat_ky",
            )
        ]
        if len(set(tep)) != len(tep):
            raise self._loi("Cac tep dau ra bi trung.", "duong_dan")

    def _kiem_tra_quy_tac(self) -> None:
        for ten in (
            "gbd", "who", "chi_so_gia", "lam_sach", "so_gbd",
            "so_who", "so_gia", "phan_tich", "bieu_do",
        ):
            self._ds_chuoi(self._du_lieu["cot"].get(ten), f"cot.{ten}")

        if len(self._du_lieu["cot"]["phan_tich"]) != 6:
            raise self._loi("Can dung sau cot phan tich.", "cot.phan_tich")
        if len(self._du_lieu["cot"]["chi_so_gia"]) != 2:
            raise self._loi("Can cot nam va cot chi so gia.", "cot.chi_so_gia")

        for ten in ("gbd", "who", "chi_so_gia"):
            self._anh_xa(
                self._du_lieu["doi_ten_cot"].get(ten),
                f"doi_ten_cot.{ten}",
                cho_rong=(ten == "chi_so_gia"),
            )

        who = self._du_lieu["chi_so_who"]
        self._anh_xa(who, "chi_so_who")
        for ten in ("tuoi_tho", "chi_y_te_cong_binh_quan_usd"):
            if ten not in who:
                raise self._loi("Thieu chi so WHO bat buoc.", f"chi_so_who.{ten}")
        if len(set(who.values())) != len(who):
            raise self._loi("Ma WHO bi trung.", "chi_so_who")

        self._anh_xa(self._du_lieu["loc_gbd"], "loc_gbd")
        for ten in ("nhom_tuoi", "loai_chi_so"):
            if ten not in self._du_lieu["loc_gbd"]:
                raise self._loi("Thieu dieu kien loc.", f"loc_gbd.{ten}")
        for ten in ("gioi_tinh", "nhom_benh"):
            self._anh_xa(
                self._du_lieu["chuan_hoa_danh_muc"].get(ten),
                f"chuan_hoa_danh_muc.{ten}",
            )

        thieu = self._du_lieu["gia_tri_thieu"]
        if not isinstance(thieu, list) or not all(isinstance(v, str) for v in thieu):
            raise self._loi("Phai la danh sach chuoi.", "gia_tri_thieu")

        self._anh_xa(self._du_lieu["nhan_bieu_do"], "nhan_bieu_do")
        for ten in ("don_vi_chi_y_te", "don_vi_daly"):
            if ten not in self._du_lieu["nhan_bieu_do"]:
                raise self._loi("Thieu nhan don vi.", f"nhan_bieu_do.{ten}")

    def _kiem_tra_nguon(self) -> None:
        muc = self._du_lieu["nguon"]
        for ten in ("gbd", "who"):
            if ten not in muc:
                raise self._loi("Thieu nguon bat buoc.", f"nguon.{ten}")

        for ten, nguon in muc.items():
            if not isinstance(nguon, dict):
                raise self._loi("Nguon phai la tu dien.", f"nguon.{ten}")
            for khoa in ("ten", "loai"):
                if not self._la_chuoi(nguon.get(khoa)):
                    raise self._loi("Phai la chuoi khong rong.", f"nguon.{ten}.{khoa}")
            self._duong_dan_hop_le(
                nguon.get("duong_dan"), f"nguon.{ten}.duong_dan"
            )
            if not isinstance(nguon.get("bat_buoc"), bool):
                raise self._loi("Phai la boolean.", f"nguon.{ten}.bat_buoc")

        self._ds_chuoi(
            muc["gbd"].get("cot_hang_so"),
            "nguon.gbd.cot_hang_so",
            cho_rong=True,
        )

        who = muc["who"]
        for ten in ("loai_chieu_gioi", "gioi_tinh_chung"):
            if not self._la_chuoi(who.get(ten)):
                raise self._loi("Phai la chuoi khong rong.", f"nguon.who.{ten}")
        gioi = set(self.chuan_hoa_danh_muc("gioi_tinh").values())
        if who["gioi_tinh_chung"] not in gioi:
            raise self._loi(
                "Nhan gioi chung chua duoc khai bao.",
                "nguon.who.gioi_tinh_chung",
            )

        self._anh_xa(who.get("loc", {}), "nguon.who.loc", cho_rong=True)
        cac_chi_so = self._du_lieu["chi_so_who"]
        for ten in ("chi_so_bat_buoc", "chi_so_theo_nam"):
            self._ds_chuoi(
                who.get(ten), f"nguon.who.{ten}",
                cho_rong=(ten == "chi_so_theo_nam"),
            )
            if not set(who[ten]).issubset(cac_chi_so):
                raise self._loi(
                    "Ten bien phai duoc khai bao trong chi_so_who.",
                    f"nguon.who.{ten}",
                )

        hau_to = who.get("hau_to")
        cac_khoa = (
            "gia_tri_so_who", "gia_tri_chuoi_who",
            "can_duoi_who", "can_tren_who",
        )
        if not isinstance(hau_to, dict):
            raise self._loi("hau_to phai la tu dien.", "nguon.who.hau_to")
        for ten in cac_khoa:
            if ten not in hau_to or not isinstance(hau_to[ten], str):
                raise self._loi("Thieu hoac sai hau to.", f"nguon.who.hau_to.{ten}")
        if hau_to["gia_tri_so_who"] != "":
            raise self._loi(
                "Hau to cot so chinh phai la chuoi rong.",
                "nguon.who.hau_to.gia_tri_so_who",
            )
        if any(not hau_to[k].strip() for k in cac_khoa[1:]):
            raise self._loi("Hau to cot phu khong duoc rong.", "nguon.who.hau_to")
        if len({hau_to[k] for k in cac_khoa}) != len(cac_khoa):
            raise self._loi("Cac hau to bi trung.", "nguon.who.hau_to")

    def _kiem_tra_tham_so(self) -> None:
        ts = self._du_lieu["tham_so"]
        cac_so_nguyen = (
            "seed", "nam_bat_dau", "nam_ket_thuc", "nam_goc_gia",
            "so_nam_moi_giai_doan", "dpi", "so_chu_so_lam_tron",
        )
        for ten in cac_so_nguyen:
            if isinstance(ts.get(ten), bool) or not isinstance(ts.get(ten), int):
                raise self._loi("Phai la so nguyen.", f"tham_so.{ten}")

        if not 0 <= ts["seed"] <= 2**32 - 1:
            raise self._loi("Seed ngoai mien numpy cho phep.", "tham_so.seed")
        for ten in ("nam_bat_dau", "nam_ket_thuc", "nam_goc_gia"):
            if not 1 <= ts[ten] <= 9999:
                raise self._loi("Nam khong hop le.", f"tham_so.{ten}")
        if ts["nam_bat_dau"] > ts["nam_ket_thuc"]:
            raise self._loi("Khoang nam bi dao.", "tham_so.nam_bat_dau")
        if ts["so_nam_moi_giai_doan"] < 1:
            raise self._loi(
                "Do dai giai doan phai duong.",
                "tham_so.so_nam_moi_giai_doan",
            )
        if ts["dpi"] < self.DPI_TOI_THIEU or ts["so_chu_so_lam_tron"] < 0:
            raise self._loi(
                "DPI hoac so chu so lam tron khong hop le.", "tham_so"
            )

        for ten in ("phan_vi_tang_it", "phan_vi_giam_it"):
            x = ts.get(ten)
            if (
                isinstance(x, bool)
                or not isinstance(x, (int, float))
                or not 0 < x < 1
            ):
                raise self._loi("Phan vi phai nam trong (0, 1).", f"tham_so.{ten}")

        x = ts.get("sai_so_mau_so")
        if (
            isinstance(x, bool) or not isinstance(x, (int, float))
            or not 0 < x < float("inf")
        ):
            raise self._loi(
                "Sai so phai la so huu han duong.",
                "tham_so.sai_so_mau_so",
            )
        if not isinstance(ts.get("dieu_chinh_gia"), bool):
            raise self._loi("Phai la boolean.", "tham_so.dieu_chinh_gia")

        nam_loai = ts.get("nam_loai_tru")
        if not isinstance(nam_loai, list) or not all(
            isinstance(n, int) and not isinstance(n, bool) for n in nam_loai
        ):
            raise self._loi("Phai la danh sach nam.", "tham_so.nam_loai_tru")

        self._ds_chuoi(ts.get("gioi_tinh_ve"), "tham_so.gioi_tinh_ve")
        if not set(ts["gioi_tinh_ve"]).issubset(
            set(self.chuan_hoa_danh_muc("gioi_tinh").values())
        ):
            raise self._loi(
                "Gioi tinh chua duoc chuan hoa.", "tham_so.gioi_tinh_ve"
            )
        if ts.get("nhom_benh_tong") not in self.chuan_hoa_danh_muc("nhom_benh").values():
            raise self._loi(
                "Nhom tong khong hop le.", "tham_so.nhom_benh_tong"
            )

        if "bieu_do" in ts:
            muc = ts["bieu_do"]
            if not isinstance(muc, dict):
                raise self._loi("Phai la tu dien.", "tham_so.bieu_do")

            khoa_ten = "tham_so.bieu_do.ten_tep"
            self._ds_chuoi(muc.get("ten_tep"), khoa_ten)
            ten_tep = muc["ten_tep"]

            if len(ten_tep) != self.SO_HINH:
                raise self._loi(
                    f"Can dung {self.SO_HINH} ten hinh.", khoa_ten
                )

            if len({ten.casefold() for ten in ten_tep}) != len(ten_tep):
                raise self._loi(
                    "Ten hinh bi trung khi khong phan biet hoa thuong.",
                    khoa_ten,
                )

            for ten in ten_tep:
                if (
                    Path(ten).name != ten
                    or "\\" in ten
                    or "\x00" in ten
                    or PureWindowsPath(ten).drive
                    or Path(ten).suffix.lower() != ".png"
                ):
                    raise self._loi(
                        "Ten hinh phai la ten tep PNG, khong kem duong dan.",
                        khoa_ten,
                    )

            for ten in ("nhan_gioi_tinh", "nhan_nhom_benh"):
                self._anh_xa(muc.get(ten), f"tham_so.bieu_do.{ten}")

    def _kiem_tra_phan_tich(self) -> None:
        cac_bang = self._du_lieu["phan_tich"].get("bang")
        if not isinstance(cac_bang, list) or not cac_bang:
            raise self._loi("Can danh sach bang.", "phan_tich.bang")
        ten_da_co = set()
        for i, bang in enumerate(cac_bang):
            khoa = f"phan_tich.bang[{i}]"
            if not isinstance(bang, dict):
                raise self._loi("Moi bang phai la tu dien.", khoa)
            ten = bang.get("ten")
            if not self._la_chuoi(ten) or not all(
                c.isascii() and (c.isalnum() or c == "_") for c in ten
            ):
                raise self._loi("Ten bang khong hop le.", f"{khoa}.ten")
            if ten in ten_da_co:
                raise self._loi("Ten bang bi trung.", f"{khoa}.ten")
            ten_da_co.add(ten)
            self._ds_chuoi(bang.get("theo"), f"{khoa}.theo")
