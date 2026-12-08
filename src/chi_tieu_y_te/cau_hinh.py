"""Doc, kiem tra va cung cap cau hinh cho cac khau cua chuong trinh."""

from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import Any, ClassVar

import yaml

from .lop_co_so import CauHinhError


class CauHinh:
    """Quan ly cau hinh da kiem tra.

    Thuoc tinh:
        thu_muc_goc: thu muc goc kho ma.

    Quy uoc:
        Cac ham vo cua goi lay cau hinh bang CauHinh.mac_dinh().
        chay.py dat cau hinh hien hanh truoc khi goi cac ham vo.
    """

    TEN_TEP_MAC_DINH = "cau_hinh.yaml"
    DPI_TOI_THIEU = 150

    CAC_MUC_BAT_BUOC = (
        "du_an", "duong_dan", "nguon", "tham_so", "cot",
        "doi_ten_cot", "chi_so_who", "loc_gbd",
        "chuan_hoa_danh_muc", "gia_tri_thieu", "phan_tich",
        "nhan_bieu_do",
    )

    CAC_DUONG_DAN_BAT_BUOC = (
        "raw", "external", "interim", "processed", "ket_qua",
        "hinh", "bang", "tom_tat", "nhat_ky",
        "du_lieu_tho", "du_lieu_sach", "trang_thai",
    )

    CAC_THAM_SO_NGUYEN = (
        "seed", "nam_bat_dau", "nam_ket_thuc",
        "nam_goc_gia", "so_nam_moi_giai_doan", "dpi",
    )

    _hien_hanh: ClassVar[CauHinh | None] = None

    def __init__(
        self,
        du_lieu: dict[str, Any],
        thu_muc_goc: str | Path,
        ten_tep: str = TEN_TEP_MAC_DINH,
    ) -> None:
        """Nhan va kiem tra du lieu cau hinh.

        Tham so:
            du_lieu: tu dien doc tu YAML.
            thu_muc_goc: thu muc goc kho ma.
            ten_tep: ten tep dung trong thong bao loi.

        Ngoai le:
            CauHinhError: khi cau hinh khong hop le.
        """
        self._ten_tep = ten_tep
        self._thu_muc_goc = Path(thu_muc_goc).resolve()
        self._du_lieu = copy.deepcopy(du_lieu)
        self._kiem_tra()

    @classmethod
    def tu_tep(
        cls,
        duong_dan: str | Path = TEN_TEP_MAC_DINH,
        thu_muc_goc: str | Path | None = None,
    ) -> CauHinh:
        """Doc YAML va tao cau hinh.

        Tham so:
            duong_dan: tep YAML; neu tuong doi thi tinh tu thu muc goc.
            thu_muc_goc: mac dinh suy ra tu vi tri ma nguon.

        Tra ve:
            Doi tuong CauHinh da kiem tra.

        Ngoai le:
            CauHinhError: khi khong doc duoc hoac noi dung khong hop le.
        """
        goc = (
            Path(thu_muc_goc).resolve()
            if thu_muc_goc is not None
            else cls.tim_thu_muc_goc()
        )
        tep = Path(duong_dan)
        if not tep.is_absolute():
            tep = goc / tep

        try:
            noi_dung = yaml.safe_load(tep.read_text(encoding="utf-8-sig"))
        except (OSError, UnicodeError) as loi:
            raise CauHinhError(
                f"Khong doc duoc tep cau hinh: {loi}",
                tep=tep,
            ) from loi
        except yaml.YAMLError as loi:
            raise CauHinhError(
                f"Sai cu phap YAML: {loi}",
                tep=tep,
            ) from loi

        return cls(noi_dung, goc, str(tep))

    @staticmethod
    def tim_thu_muc_goc() -> Path:
        """Tra ve thu muc goc theo cau truc src/chi_tieu_y_te/cau_hinh.py."""
        return Path(__file__).resolve().parents[2]

    @classmethod
    def dat_hien_hanh(cls, cau_hinh: CauHinh | None) -> None:
        """Dat cau hinh dung chung trong mot lan chay.

        Tham so:
            cau_hinh: cau hinh da doc, hoac None de huy.
        """
        cls._hien_hanh = cau_hinh

    @classmethod
    def mac_dinh(cls) -> CauHinh:
        """Lay cau hinh hien hanh, hoac doc tep mac dinh neu chua dat.

        Tra ve:
            Cau hinh dung cho cac ham vo.

        Ngoai le:
            CauHinhError: khi tep mac dinh khong hop le.
        """
        if cls._hien_hanh is not None:
            return cls._hien_hanh
        return cls.tu_tep()

    @property
    def thu_muc_goc(self) -> Path:
        """Thu muc goc kho ma."""
        return self._thu_muc_goc

    @property
    def seed(self) -> int:
        """Seed dung cho random va numpy."""
        return self._du_lieu["tham_so"]["seed"]

    @property
    def khoang_nam(self) -> tuple[int, int]:
        """Cap nam bat dau va nam ket thuc."""
        return (
            self._du_lieu["tham_so"]["nam_bat_dau"],
            self._du_lieu["tham_so"]["nam_ket_thuc"],
        )

    @property
    def dpi(self) -> int:
        """Do phan giai khi luu bieu do."""
        return self._du_lieu["tham_so"]["dpi"]

    @property
    def thong_tin_du_an(self) -> dict[str, Any]:
        """Ban sao thong tin nhom va cau hoi."""
        return copy.deepcopy(self._du_lieu["du_an"])

    @property
    def cac_nguon(self) -> dict[str, dict[str, Any]]:
        """Ban sao cac nguon du lieu."""
        return copy.deepcopy(self._du_lieu["nguon"])

    @property
    def cac_bang_tong_hop(self) -> list[dict[str, Any]]:
        """Danh sach cac bang can tong hop."""
        return copy.deepcopy(self._du_lieu["phan_tich"]["bang"])

    @property
    def gia_tri_thieu(self) -> list[str]:
        """Cac chuoi bieu dien gia tri thieu."""
        return list(self._du_lieu["gia_tri_thieu"])

    @property
    def ma_nhan_dien(self) -> str:
        """Ma bam de tranh dung trang thai cu khi noi dung cau hinh thay doi."""
        noi_dung = json.dumps(
            self._du_lieu,
            ensure_ascii=False,
            sort_keys=True,
            default=str,
        )
        return hashlib.sha256(noi_dung.encode("utf-8")).hexdigest()

    def duong_dan(self, ten: str) -> Path:
        """Lay duong dan theo khoa.

        Tham so:
            ten: khoa trong muc duong_dan.

        Tra ve:
            Duong dan tinh tu thu muc goc.

        Ngoai le:
            CauHinhError: khi khoa khong ton tai.
        """
        return self._thu_muc_goc / self._lay("duong_dan", ten)

    def nguon(self, ten: str) -> dict[str, Any]:
        """Tra ve ban sao thong tin nguon co ten duoc chi dinh."""
        return copy.deepcopy(self._lay("nguon", ten))

    def duong_dan_nguon(self, ten: str) -> Path:
        """Tra ve duong dan day du cua nguon du lieu."""
        return self._thu_muc_goc / self.nguon(ten)["duong_dan"]

    def tham_so(self, ten: str) -> Any:
        """Tra ve ban sao gia tri tham so theo ten."""
        return copy.deepcopy(self._lay("tham_so", ten))

    def cot_bat_buoc(self, ten_bang: str) -> list[str]:
        """Tra ve danh sach cot bat buoc cua bang."""
        return list(self._lay("cot", ten_bang))

    def doi_ten_cot(self, ten_bang: str) -> dict[str, str]:
        """Tra ve bang doi ten cot goc sang ten bien cua nhom."""
        return dict(self._lay("doi_ten_cot", ten_bang))

    def chi_so_who(self) -> dict[str, str]:
        """Tra ve anh xa ten bien sang ma chi so WHO."""
        return dict(self._du_lieu["chi_so_who"])

    def loc_gbd(self) -> dict[str, str]:
        """Tra ve dieu kien loc du lieu GBD."""
        return dict(self._du_lieu["loc_gbd"])

    def chuan_hoa_danh_muc(self, ten_cot: str) -> dict[str, str]:
        """Tra ve quy tac chuan hoa cua mot cot danh muc."""
        return dict(self._lay("chuan_hoa_danh_muc", ten_cot))

    def nhan_bieu_do(self, ten: str) -> str:
        """Tra ve nhan bieu do theo ten."""
        return self._lay("nhan_bieu_do", ten)

    def kiem_tra_cho_phep_ghi(self, duong_dan: str | Path) -> Path:
        """Kiem tra tep dich khong nam ngoai kho ma hoac trong nguon chi doc.

        Tham so:
            duong_dan: duong dan tep hoac thu muc dich.

        Tra ve:
            Duong dan dich da resolve.

        Ngoai le:
            CauHinhError: khi vi tri ghi khong duoc phep.
        """
        dich = Path(duong_dan)
        if not dich.is_absolute():
            dich = self._thu_muc_goc / dich
        dich = dich.resolve()

        if not dich.is_relative_to(self._thu_muc_goc):
            raise self._loi("Khong duoc ghi ra ngoai thu muc goc.", str(dich))

        for khoa in ("raw", "external"):
            nguon = self.duong_dan(khoa).resolve()
            if dich == nguon or dich.is_relative_to(nguon):
                raise self._loi(
                    f"Khong duoc ghi vao thu muc chi doc '{khoa}'.",
                    str(dich),
                )

        for ten in self._du_lieu["nguon"]:
            if dich == self.duong_dan_nguon(ten).resolve():
                raise self._loi("Khong duoc ghi de tep nguon.", str(dich))

        return dich

    def __repr__(self) -> str:
        """Tra ve mo ta ngan cua cau hinh."""
        return (
            f"CauHinh(tep={self._ten_tep!r}, "
            f"seed={self.seed}, khoang_nam={self.khoang_nam})"
        )

    def _loi(self, thong_bao: str, khoa: str) -> CauHinhError:
        return CauHinhError(thong_bao, tep=self._ten_tep, cot=khoa)

    def _lay(self, muc: str, khoa: str) -> Any:
        if khoa not in self._du_lieu[muc]:
            raise self._loi("Thieu khoa cau hinh.", f"{muc}.{khoa}")
        return self._du_lieu[muc][khoa]

    @staticmethod
    def _la_chuoi(gia_tri: Any) -> bool:
        return isinstance(gia_tri, str) and bool(gia_tri.strip())

    def _kiem_tra_ds_chuoi(self, gia_tri: Any, khoa: str) -> None:
        if (
            not isinstance(gia_tri, list)
            or not gia_tri
            or not all(self._la_chuoi(x) for x in gia_tri)
        ):
            raise self._loi("Phai la danh sach chuoi khong rong.", khoa)
        if len(gia_tri) != len(set(gia_tri)):
            raise self._loi("Danh sach khong duoc co phan tu trung.", khoa)

    def _kiem_tra_anh_xa(
        self,
        gia_tri: Any,
        khoa: str,
        cho_phep_rong: bool = False,
    ) -> None:
        hop_le = isinstance(gia_tri, dict)
        if hop_le:
            hop_le = (bool(gia_tri) or cho_phep_rong) and all(
                self._la_chuoi(k) and self._la_chuoi(v)
                for k, v in gia_tri.items()
            )
        if not hop_le:
            raise self._loi("Phai la tu dien anh xa chuoi sang chuoi.", khoa)

    def _kiem_tra_duong_dan(self, gia_tri: Any, khoa: str) -> None:
        if not self._la_chuoi(gia_tri):
            raise self._loi("Duong dan phai la chuoi khong rong.", khoa)

        posix = PurePosixPath(gia_tri)
        windows = PureWindowsPath(gia_tri)
        if (
            posix.is_absolute()
            or windows.drive
            or windows.root
            or ".." in windows.parts
            or "\\" in gia_tri
            or "\x00" in gia_tri
            or gia_tri.strip() == "."
        ):
            raise self._loi(
                "Dung duong dan tuong doi voi dau '/', khong chua '..'.",
                khoa,
            )

        dich = (self._thu_muc_goc / gia_tri).resolve()
        if not dich.is_relative_to(self._thu_muc_goc):
            raise self._loi("Duong dan vuot ra ngoai thu muc goc.", khoa)

    def _kiem_tra(self) -> None:
        if not isinstance(self._du_lieu, dict):
            raise self._loi("Noi dung YAML phai la tu dien.", "cau_hinh")

        for muc in self.CAC_MUC_BAT_BUOC:
            if muc not in self._du_lieu:
                raise self._loi("Thieu muc bat buoc.", muc)
            if muc != "gia_tri_thieu" and not isinstance(self._du_lieu[muc], dict):
                raise self._loi("Muc nay phai la tu dien.", muc)

        self._kiem_tra_du_an()
        self._kiem_tra_cac_duong_dan()
        self._kiem_tra_nguon()
        self._kiem_tra_tham_so()
        self._kiem_tra_quy_tac()
        self._kiem_tra_phan_tich()

    def _kiem_tra_du_an(self) -> None:
        du_an = self._du_lieu["du_an"]
        for khoa in ("nhom", "cau_hoi"):
            if not self._la_chuoi(du_an.get(khoa)):
                raise self._loi("Phai la chuoi khong rong.", f"du_an.{khoa}")

        thanh_vien = du_an.get("thanh_vien")
        self._kiem_tra_ds_chuoi(thanh_vien, "du_an.thanh_vien")
        if not 3 <= len(thanh_vien) <= 4:
            raise self._loi("Nhom phai co 3 den 4 thanh vien.", "du_an.thanh_vien")

    def _kiem_tra_cac_duong_dan(self) -> None:
        cac_duong_dan = self._du_lieu["duong_dan"]
        for khoa in self.CAC_DUONG_DAN_BAT_BUOC:
            if khoa not in cac_duong_dan:
                raise self._loi("Thieu duong dan.", f"duong_dan.{khoa}")
        for khoa, gia_tri in cac_duong_dan.items():
            self._kiem_tra_duong_dan(gia_tri, f"duong_dan.{khoa}")

        for khoa in ("interim", "processed", "ket_qua"):
            dich = self.duong_dan(khoa).resolve()
            for ten_nguon in ("raw", "external"):
                nguon = self.duong_dan(ten_nguon).resolve()
                if dich.is_relative_to(nguon) or nguon.is_relative_to(dich):
                    raise self._loi(
                        "Thu muc dau ra khong duoc long voi thu muc nguon.",
                        f"duong_dan.{khoa}",
                    )

        cha_bat_buoc = {
            "du_lieu_tho": "interim",
            "trang_thai": "interim",
            "du_lieu_sach": "processed",
            "hinh": "ket_qua",
            "bang": "ket_qua",
            "tom_tat": "ket_qua",
            "nhat_ky": "ket_qua",
        }
        for con, cha in cha_bat_buoc.items():
            dich = self.duong_dan(con).resolve()
            thu_muc = self.duong_dan(cha).resolve()
            if dich == thu_muc or not dich.is_relative_to(thu_muc):
                raise self._loi(
                    f"Duong dan phai nam ben trong '{cha}'.",
                    f"duong_dan.{con}",
                )

        cac_tep = [
            self.duong_dan(k).resolve()
            for k in (
                "du_lieu_tho", "du_lieu_sach", "trang_thai",
                "tom_tat", "nhat_ky",
            )
        ]
        if len(cac_tep) != len(set(cac_tep)):
            raise self._loi("Cac tep dau ra khong duoc trung nhau.", "duong_dan")

    def _kiem_tra_nguon(self) -> None:
        cac_nguon = self._du_lieu["nguon"]
        for ten in ("gbd", "who"):
            if ten not in cac_nguon:
                raise self._loi("Thieu nguon bat buoc.", f"nguon.{ten}")

        for ten, nguon in cac_nguon.items():
            if not isinstance(nguon, dict):
                raise self._loi("Moi nguon phai la tu dien.", f"nguon.{ten}")

            for khoa in ("ten", "loai"):
                if not self._la_chuoi(nguon.get(khoa)):
                    raise self._loi(
                        "Phai la chuoi khong rong.",
                        f"nguon.{ten}.{khoa}",
                    )

            self._kiem_tra_duong_dan(
                nguon.get("duong_dan"),
                f"nguon.{ten}.duong_dan",
            )
            if not isinstance(nguon.get("bat_buoc"), bool):
                raise self._loi(
                    "Phai la true hoac false.",
                    f"nguon.{ten}.bat_buoc",
                )

    def _kiem_tra_tham_so(self) -> None:
        tham_so = self._du_lieu["tham_so"]
        for khoa in self.CAC_THAM_SO_NGUYEN:
            gia_tri = tham_so.get(khoa)
            if isinstance(gia_tri, bool) or not isinstance(gia_tri, int):
                raise self._loi("Phai la so nguyen.", f"tham_so.{khoa}")

        if not 0 <= tham_so["seed"] <= 2**32 - 1:
            raise self._loi(
                "Seed phai nam trong khoang 0 den 2**32 - 1.",
                "tham_so.seed",
            )

        for khoa in ("nam_bat_dau", "nam_ket_thuc", "nam_goc_gia"):
            if not 1 <= tham_so[khoa] <= 9999:
                raise self._loi("Nam khong hop le.", f"tham_so.{khoa}")

        if tham_so["nam_bat_dau"] > tham_so["nam_ket_thuc"]:
            raise self._loi(
                "Nam bat dau khong duoc lon hon nam ket thuc.",
                "tham_so.nam_bat_dau",
            )

        if tham_so["so_nam_moi_giai_doan"] < 1:
            raise self._loi(
                "Do dai giai doan phai tu 1 tro len.",
                "tham_so.so_nam_moi_giai_doan",
            )

        if tham_so["dpi"] < self.DPI_TOI_THIEU:
            raise self._loi("DPI phai tu 150 tro len.", "tham_so.dpi")

        for khoa in ("phan_vi_tang_it", "phan_vi_giam_it"):
            gia_tri = tham_so.get(khoa)
            if (
                isinstance(gia_tri, bool)
                or not isinstance(gia_tri, (int, float))
                or not 0 < gia_tri < 1
            ):
                raise self._loi("Phai la so trong khoang (0, 1).", f"tham_so.{khoa}")

        if not self._la_chuoi(tham_so.get("nhom_benh_tong")):
            raise self._loi("Phai la chuoi khong rong.", "tham_so.nhom_benh_tong")
        self._kiem_tra_ds_chuoi(tham_so.get("gioi_tinh_ve"), "tham_so.gioi_tinh_ve")

    def _kiem_tra_quy_tac(self) -> None:
        for ten in ("gbd", "who", "chi_so_gia", "bieu_do"):
            self._kiem_tra_ds_chuoi(
                self._du_lieu["cot"].get(ten),
                f"cot.{ten}",
            )

        for ten in ("gbd", "who", "chi_so_gia"):
            self._kiem_tra_anh_xa(
                self._du_lieu["doi_ten_cot"].get(ten),
                f"doi_ten_cot.{ten}",
                cho_phep_rong=(ten == "chi_so_gia"),
            )

        who = self._du_lieu["chi_so_who"]
        self._kiem_tra_anh_xa(who, "chi_so_who")
        for ten in ("tuoi_tho", "chi_y_te_cong_binh_quan_usd"):
            if ten not in who:
                raise self._loi("Thieu chi so WHO bat buoc.", f"chi_so_who.{ten}")
        if len(set(who.values())) != len(who):
            raise self._loi("Ma chi so WHO khong duoc trung nhau.", "chi_so_who")

        loc = self._du_lieu["loc_gbd"]
        self._kiem_tra_anh_xa(loc, "loc_gbd")
        for ten in ("nhom_tuoi", "loai_chi_so"):
            if ten not in loc:
                raise self._loi("Thieu dieu kien loc GBD.", f"loc_gbd.{ten}")

        chuan_hoa = self._du_lieu["chuan_hoa_danh_muc"]
        for ten in ("gioi_tinh", "nhom_benh"):
            self._kiem_tra_anh_xa(chuan_hoa.get(ten), f"chuan_hoa_danh_muc.{ten}")

        gioi_hop_le = set(chuan_hoa["gioi_tinh"].values())
        if not set(self.tham_so("gioi_tinh_ve")).issubset(gioi_hop_le):
            raise self._loi(
                "Gioi tinh ve phai nam trong cac gia tri da chuan hoa.",
                "tham_so.gioi_tinh_ve",
            )

        if self.tham_so("nhom_benh_tong") not in chuan_hoa["nhom_benh"].values():
            raise self._loi(
                "Nhom benh tong phai co trong quy tac chuan hoa.",
                "tham_so.nhom_benh_tong",
            )

        gia_tri_thieu = self._du_lieu["gia_tri_thieu"]
        if (
            not isinstance(gia_tri_thieu, list)
            or not all(isinstance(x, str) for x in gia_tri_thieu)
        ):
            raise self._loi("Phai la danh sach chuoi.", "gia_tri_thieu")

        nhan = self._du_lieu["nhan_bieu_do"]
        self._kiem_tra_anh_xa(nhan, "nhan_bieu_do")
        for ten in ("don_vi_chi_y_te", "don_vi_daly"):
            if ten not in nhan:
                raise self._loi("Thieu nhan bieu do.", f"nhan_bieu_do.{ten}")

    def _kiem_tra_phan_tich(self) -> None:
        cac_bang = self._du_lieu["phan_tich"].get("bang")
        if not isinstance(cac_bang, list) or not cac_bang:
            raise self._loi("Phai co danh sach bang khong rong.", "phan_tich.bang")

        cac_ten = set()
        for vi_tri, bang in enumerate(cac_bang):
            khoa = f"phan_tich.bang[{vi_tri}]"
            if not isinstance(bang, dict):
                raise self._loi("Moi bang phai la tu dien.", khoa)

            ten = bang.get("ten")
            if (
                not self._la_chuoi(ten)
                or not all(ky_tu.isascii() and (ky_tu.isalnum() or ky_tu == "_")
                           for ky_tu in ten)
            ):
                raise self._loi(
                    "Ten bang chi gom chu khong dau, so va dau gach duoi.",
                    f"{khoa}.ten",
                )

            if ten in cac_ten:
                raise self._loi("Ten bang bi trung.", f"{khoa}.ten")
            cac_ten.add(ten)
            self._kiem_tra_ds_chuoi(bang.get("theo"), f"{khoa}.theo")
