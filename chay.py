"""Diem vao chuong trinh phan tich chi tieu y te.

Cach goi:
    python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml
    python chay.py --giai-doan nap
    python chay.py --giai-doan lam-sach
    python chay.py --giai-doan phan-tich
    python chay.py --giai-doan bieu-do
"""

from __future__ import annotations

import argparse
import json
import logging
import math
import platform
import random
import sys
import time
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    import pandas as pd

    from chi_tieu_y_te.cau_hinh import CauHinh


THU_MUC_GOC = Path(__file__).resolve().parent
NHAT_KY = logging.getLogger(__name__)


class DieuPhoi:
    """Dieu phoi cac ham cong khai, ghi tep trung gian va tong hop ket qua.

    Thuoc tinh:
        THU_TU: thu tu cac giai doan.
        KHOA_THONG_KE: bon khoa bat buoc cua thong_ke_lam_sach.
    """

    THU_TU = ("nap", "lam-sach", "phan-tich", "bieu-do")

    KHOA_THONG_KE = {
        "gia_tri_thieu",
        "ban_ghi_trung",
        "kieu_sai",
        "danh_muc_chuan_hoa",
    }

    KHOA_THEO_GIAI_DOAN = {
        "nap": ("so_dong_tho", "nguon_du_lieu"),
        "lam-sach": ("so_dong_sach", "thong_ke_lam_sach"),
        "phan-tich": ("ket_qua", "bang"),
        "bieu-do": ("hinh",),
    }

    def __init__(self, cau_hinh: CauHinh) -> None:
        """Nhan cau hinh da kiem tra.

        Tham so:
            cau_hinh: doi tuong CauHinh cua lan chay.
        """
        self._cau_hinh = cau_hinh
        self._trang_thai: dict[str, Any] = {}

    def __repr__(self) -> str:
        """Bieu dien ngan gon: cau hinh va cac giai doan da xong."""
        da_xong = list(self._trang_thai.get("giay", {}))
        return f"DieuPhoi(cau_hinh={self._cau_hinh!r}, da_xong={da_xong})"

    def chay(self, giai_doan: str) -> None:
        """Chay mot giai doan hoac toan bo quy trinh.

        Tham so:
            giai_doan: nap, lam-sach, phan-tich, bieu-do hoac tat-ca.

        Ngoai le:
            LoiDuAn: khi cau hinh, du lieu hoac ket qua khong hop le.
        """
        import numpy as np

        from chi_tieu_y_te.lop_co_so import CauHinhError

        if giai_doan not in (*self.THU_TU, "tat-ca"):
            raise CauHinhError("Giai doan khong hop le.", cot="giai_doan")

        random.seed(self._cau_hinh.seed)
        np.random.seed(self._cau_hinh.seed)

        # Chay nap nghia la bat dau mot chuoi xu ly moi.
        if giai_doan in ("tat-ca", "nap"):
            self._trang_thai = {}
        else:
            self._trang_thai = self._doc_trang_thai()

        self._trang_thai["ma_cau_hinh"] = self._cau_hinh.ma_nhan_dien

        cac_giai_doan = self.THU_TU if giai_doan == "tat-ca" else (giai_doan,)
        cac_ham = {
            "nap": self._nap,
            "lam-sach": self._lam_sach,
            "phan-tich": self._phan_tich,
            "bieu-do": self._bieu_do,
        }

        for ten in cac_giai_doan:
            self._kiem_tra_buoc_truoc(ten)
            self._huy_ket_qua_cu(ten)

            NHAT_KY.info("[%s] bat dau", ten)
            bat_dau = time.perf_counter()
            ket_qua = cac_ham[ten]()

            self._trang_thai.update(ket_qua)
            self._trang_thai.setdefault("giay", {})[ten] = round(
                time.perf_counter() - bat_dau,
                6,
            )
            self._ghi_json(
                self._trang_thai,
                self._cau_hinh.duong_dan("trang_thai"),
            )

            # Chi ghi tom tat day du khi da co ket qua cua ca bon buoc.
            if all(
                buoc in self._trang_thai.get("giay", {})
                for buoc in self.THU_TU
            ):
                self._ghi_tom_tat()

            NHAT_KY.info("[%s] hoan tat", ten)
            print(f"[xong] {ten}")

    def _kiem_tra_buoc_truoc(self, ten: str) -> None:
        from chi_tieu_y_te.lop_co_so import NguonDuLieuError

        # Bieu do chi can bang sach, khong bat buoc phai phan tich truoc.
        buoc_truoc = {
            "lam-sach": "nap",
            "phan-tich": "lam-sach",
            "bieu-do": "lam-sach",
        }.get(ten)

        if buoc_truoc and buoc_truoc not in self._trang_thai.get("giay", {}):
            raise NguonDuLieuError(
                f"Chua co trang thai hop le; hay chay '{buoc_truoc}' truoc.",
                tep=self._cau_hinh.duong_dan("trang_thai"),
            )

    def _huy_ket_qua_cu(self, ten: str) -> None:
        # Lam sach lai thi phan tich va hinh cu khong con hop le.
        cac_buoc_huy = {
            "nap": self.THU_TU,
            "lam-sach": ("lam-sach", "phan-tich", "bieu-do"),
            "phan-tich": ("phan-tich",),
            "bieu-do": ("bieu-do",),
        }[ten]

        for buoc in cac_buoc_huy:
            for khoa in self.KHOA_THEO_GIAI_DOAN[buoc]:
                self._trang_thai.pop(khoa, None)
            self._trang_thai.setdefault("giay", {}).pop(buoc, None)

        tep_tom_tat = self._cau_hinh.kiem_tra_cho_phep_ghi(
            self._cau_hinh.duong_dan("tom_tat")
        )
        tep_tom_tat.unlink(missing_ok=True)
        self._ghi_json(
            self._trang_thai,
            self._cau_hinh.duong_dan("trang_thai"),
        )

    def _nap(self) -> dict[str, Any]:
        from chi_tieu_y_te import nap_du_lieu
        from chi_tieu_y_te.lop_co_so import NguonDuLieuError

        cac_nguon = []
        for ten, nguon in self._cau_hinh.cac_nguon.items():
            tep = self._cau_hinh.duong_dan_nguon(ten)
            if not tep.is_file():
                if nguon["bat_buoc"]:
                    raise NguonDuLieuError("Khong tim thay tep nguon.", tep=tep)
                # Lop nap ghi canh bao bo qua nguon tuy chon vao nhat ky.
                continue
            cac_nguon.append({
                khoa: nguon[khoa]
                for khoa in ("ten", "loai", "duong_dan")
            })

        bang = nap_du_lieu(self._cau_hinh.duong_dan("raw"))
        self._ghi_csv(bang, self._cau_hinh.duong_dan("du_lieu_tho"))
        NHAT_KY.info(
            "[nap] ra %d dong; so dong vao/loai tung nguon do lop nap ghi",
            len(bang),
        )
        return {
            "so_dong_tho": len(bang),
            "nguon_du_lieu": cac_nguon,
        }

    def _lam_sach(self) -> dict[str, Any]:
        import numpy as np

        from chi_tieu_y_te import lam_sach, thong_ke_lam_sach
        from chi_tieu_y_te.lop_co_so import LoiDuAn

        truoc = self._doc_csv(self._cau_hinh.duong_dan("du_lieu_tho"))
        sau = lam_sach(truoc)
        thong_ke = thong_ke_lam_sach(truoc, sau)

        if not isinstance(thong_ke, dict) or set(thong_ke) != self.KHOA_THONG_KE:
            raise LoiDuAn(
                "thong_ke_lam_sach phai tra ve dung bon khoa theo de.",
                cot=sorted(self.KHOA_THONG_KE),
            )

        for khoa, gia_tri in thong_ke.items():
            if (
                isinstance(gia_tri, (bool, np.bool_))
                or not isinstance(gia_tri, (int, np.integer))
                or gia_tri < 0
            ):
                raise LoiDuAn(
                    "Thong ke lam sach phai la so nguyen khong am.",
                    cot=khoa,
                )

        self._ghi_csv(sau, self._cau_hinh.duong_dan("du_lieu_sach"))
        NHAT_KY.info(
            "[lam-sach] vao %d, ra %d, chenh lech %d; thong ke xu ly: %s",
            len(truoc), len(sau), len(truoc) - len(sau), thong_ke,
        )
        return {
            "so_dong_sach": len(sau),
            "thong_ke_lam_sach": thong_ke,
        }

    def _phan_tich(self) -> dict[str, Any]:
        from chi_tieu_y_te import tong_hop, tra_loi_cau_hoi
        from chi_tieu_y_te.lop_co_so import LoiDuAn

        sach = self._doc_csv(self._cau_hinh.duong_dan("du_lieu_sach"))
        cac_tep = []

        for muc in self._cau_hinh.cac_bang_tong_hop:
            bang = tong_hop(sach, muc["theo"])
            tep = self._cau_hinh.duong_dan("bang") / f"{muc['ten']}.csv"
            self._ghi_csv(bang, tep)
            cac_tep.append(self._tuong_doi(tep))
            NHAT_KY.info(
                "[phan-tich] %s: vao %d, ra %d; tong hop theo %s",
                muc["ten"], len(sach), len(bang), muc["theo"],
            )

        ket_qua = tra_loi_cau_hoi(sach)
        if not isinstance(ket_qua, dict) or len(ket_qua) < 3:
            raise LoiDuAn(
                "tra_loi_cau_hoi phai tra ve tu dien co it nhat ba khoa.",
                tep="phan_tich.py",
            )

        return {"ket_qua": ket_qua, "bang": cac_tep}

    def _bieu_do(self) -> dict[str, Any]:
        from chi_tieu_y_te import ve_bieu_do
        from chi_tieu_y_te.lop_co_so import LoiDuAn

        sach = self._doc_csv(self._cau_hinh.duong_dan("du_lieu_sach"))
        thu_muc = self._cau_hinh.kiem_tra_cho_phep_ghi(
            self._cau_hinh.duong_dan("hinh")
        )
        thu_muc.mkdir(parents=True, exist_ok=True)
        cac_hinh = ve_bieu_do(sach, thu_muc)

        if not isinstance(cac_hinh, list) or not 3 <= len(cac_hinh) <= 5:
            raise LoiDuAn(
                "ve_bieu_do phai tra ve danh sach tu 3 den 5 hinh.",
                tep="bieu_do.py",
            )

        ket_qua = []
        for hinh in cac_hinh:
            tep = Path(hinh)
            if not tep.is_absolute():
                tep = self._cau_hinh.thu_muc_goc / tep
            tep = tep.resolve()

            if (
                not tep.is_relative_to(thu_muc)
                or tep.suffix.lower() != ".png"
                or not tep.is_file()
            ):
                raise LoiDuAn(
                    "Hinh phai la tep PNG da tao trong thu muc dau ra.",
                    tep=tep,
                )
            ket_qua.append(self._tuong_doi(tep))

        if len(ket_qua) != len(set(ket_qua)):
            raise LoiDuAn("Danh sach hinh co duong dan trung.", tep="bieu_do.py")

        NHAT_KY.info(
            "[bieu-do] vao %d dong, khong loai dong; xuat %d hinh",
            len(sach), len(ket_qua),
        )
        return {"hinh": ket_qua}

    def _doc_csv(self, tep: Path) -> pd.DataFrame:
        import pandas as pd

        from chi_tieu_y_te.lop_co_so import BangRongError, NguonDuLieuError

        try:
            bang = pd.read_csv(tep, encoding="utf-8-sig", low_memory=False)
        except pd.errors.EmptyDataError as loi:
            raise BangRongError(tep=tep) from loi
        except (OSError, UnicodeError, pd.errors.ParserError) as loi:
            raise NguonDuLieuError(f"Khong doc duoc CSV: {loi}", tep=tep) from loi

        if bang.empty:
            raise BangRongError(tep=tep)
        return bang

    def _ghi_csv(self, bang: pd.DataFrame, tep: Path) -> None:
        import pandas as pd

        from chi_tieu_y_te.lop_co_so import BangRongError, LoiDuAn

        if not isinstance(bang, pd.DataFrame):
            raise LoiDuAn("Ket qua phai la pandas.DataFrame.", tep=tep)
        if bang.empty:
            raise BangRongError(tep=tep)

        tep = self._cau_hinh.kiem_tra_cho_phep_ghi(tep)
        tep.parent.mkdir(parents=True, exist_ok=True)
        bang.to_csv(tep, index=False, encoding="utf-8")

    def _doc_trang_thai(self) -> dict[str, Any]:
        from chi_tieu_y_te.lop_co_so import NguonDuLieuError

        tep = self._cau_hinh.duong_dan("trang_thai")
        if not tep.is_file():
            return {}

        try:
            trang_thai = json.loads(tep.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, ValueError) as loi:
            raise NguonDuLieuError(
                "Tep trang thai bi loi; hay chay lai tat-ca.",
                tep=tep,
            ) from loi

        if (
            not isinstance(trang_thai, dict)
            or not isinstance(trang_thai.get("giay", {}), dict)
            or trang_thai.get("ma_cau_hinh") != self._cau_hinh.ma_nhan_dien
        ):
            raise NguonDuLieuError(
                "Trang thai khong khop cau hinh; hay chay lai tat-ca.",
                tep=tep,
            )
        return trang_thai

    def _ghi_json(self, noi_dung: Any, tep: Path) -> None:
        tep = self._cau_hinh.kiem_tra_cho_phep_ghi(tep)
        chuoi = json.dumps(
            self._chuan_hoa_json(noi_dung),
            ensure_ascii=False,
            indent=2,
            allow_nan=False,
        )
        tep.parent.mkdir(parents=True, exist_ok=True)
        tep.write_text(chuoi, encoding="utf-8")

    def _ghi_tom_tat(self) -> None:
        from chi_tieu_y_te.lop_co_so import NguonDuLieuError

        trang_thai = self._trang_thai
        cac_khoa = [
            khoa
            for cac_khoa_buoc in self.KHOA_THEO_GIAI_DOAN.values()
            for khoa in cac_khoa_buoc
        ]
        thieu = [khoa for khoa in cac_khoa if khoa not in trang_thai]
        if thieu:
            raise NguonDuLieuError(
                "Trang thai thieu ket qua; hay chay lai tat-ca.",
                tep=self._cau_hinh.duong_dan("trang_thai"),
                cot=thieu,
            )

        du_an = self._cau_hinh.thong_tin_du_an
        tom_tat = {
            "nhom": du_an["nhom"],
            "thanh_vien": du_an["thanh_vien"],
            "cau_hoi": " ".join(du_an["cau_hoi"].split()),
            "nguon_du_lieu": trang_thai["nguon_du_lieu"],
            "so_dong_tho": trang_thai["so_dong_tho"],
            "so_dong_sach": trang_thai["so_dong_sach"],
            "thong_ke_lam_sach": trang_thai["thong_ke_lam_sach"],
            "ket_qua": trang_thai["ket_qua"],
            "hinh": trang_thai["hinh"],
            "bang": trang_thai["bang"],
            "seed": self._cau_hinh.seed,
            "phien_ban_python": platform.python_version(),
            "thoi_gian_chay_giay": round(
                sum(trang_thai["giay"][ten] for ten in self.THU_TU),
                3,
            ),
        }
        self._ghi_json(tom_tat, self._cau_hinh.duong_dan("tom_tat"))
        NHAT_KY.info("Da ghi tom_tat.json day du.")

    def _tuong_doi(self, tep: Path) -> str:
        from chi_tieu_y_te.lop_co_so import CauHinhError

        tep = tep.resolve()
        try:
            return tep.relative_to(self._cau_hinh.thu_muc_goc).as_posix()
        except ValueError as loi:
            raise CauHinhError(
                "Duong dan nam ngoai thu muc goc.",
                tep=tep,
            ) from loi

    @staticmethod
    def _chuan_hoa_json(gia_tri: Any) -> Any:
        import numpy as np
        import pandas as pd

        from chi_tieu_y_te.lop_co_so import LoiDuAn

        if gia_tri is None or gia_tri is pd.NA or gia_tri is pd.NaT:
            return None
        if isinstance(gia_tri, dict):
            return {
                str(khoa): DieuPhoi._chuan_hoa_json(gia_tri_con)
                for khoa, gia_tri_con in gia_tri.items()
            }
        if isinstance(gia_tri, (list, tuple, pd.Series)):
            return [DieuPhoi._chuan_hoa_json(x) for x in gia_tri]
        if isinstance(gia_tri, np.ndarray):
            return DieuPhoi._chuan_hoa_json(gia_tri.tolist())
        if isinstance(gia_tri, (bool, np.bool_)):
            return bool(gia_tri)
        if isinstance(gia_tri, (int, np.integer)):
            return int(gia_tri)
        if isinstance(gia_tri, (float, np.floating)):
            return float(gia_tri) if math.isfinite(float(gia_tri)) else None
        if isinstance(gia_tri, str):
            return gia_tri
        if isinstance(gia_tri, Path):
            return gia_tri.as_posix()
        if isinstance(gia_tri, pd.Timestamp):
            return gia_tri.isoformat()

        raise LoiDuAn(
            f"Kieu du lieu khong ho tro ghi JSON: {type(gia_tri).__name__}."
        )


def tao_bo_doc_tham_so() -> argparse.ArgumentParser:
    """Tao bo doc tham so dong lenh.

    Tra ve:
        ArgumentParser nhan --giai-doan va --cau-hinh.
    """
    bo_doc = argparse.ArgumentParser(
        description="Phan tich chi tieu y te va suc khoe Viet Nam."
    )
    bo_doc.add_argument(
        "--giai-doan",
        choices=(*DieuPhoi.THU_TU, "tat-ca"),
        default="tat-ca",
        help="Giai doan can chay; mac dinh: tat-ca.",
    )
    bo_doc.add_argument(
        "--cau-hinh",
        default="cau_hinh.yaml",
        help="Tep YAML tinh tu thu muc goc.",
    )
    return bo_doc


def main(argv: list[str] | None = None) -> int:
    """Doc tham so va chay chuong trinh.

    Tham so:
        argv: danh sach tham so; None de lay tu dong lenh.

    Tra ve:
        0 neu thanh cong; 1 neu co loi.
    """
    args = tao_bo_doc_tham_so().parse_args(argv)
    da_cau_hinh_nhat_ky = False

    try:
        src = str(THU_MUC_GOC / "src")
        if src not in sys.path:
            sys.path.insert(0, src)

        # Dat import trong try de loi thieu goi khong tran traceback ra man hinh.
        from chi_tieu_y_te.cau_hinh import CauHinh

        cau_hinh = CauHinh.tu_tep(args.cau_hinh, THU_MUC_GOC)
        tep_nhat_ky = cau_hinh.kiem_tra_cho_phep_ghi(
            cau_hinh.duong_dan("nhat_ky")
        )
        tep_nhat_ky.parent.mkdir(parents=True, exist_ok=True)

        mode = "w" if args.giai_doan in ("tat-ca", "nap") else "a"
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s %(levelname)s %(name)s: %(message)s",
            handlers=[
                logging.FileHandler(tep_nhat_ky, mode=mode, encoding="utf-8")
            ],
            force=True,
        )
        da_cau_hinh_nhat_ky = True

        CauHinh.dat_hien_hanh(cau_hinh)
        try:
            DieuPhoi(cau_hinh).chay(args.giai_doan)
        finally:
            CauHinh.dat_hien_hanh(None)

    except Exception as loi:
        if da_cau_hinh_nhat_ky:
            NHAT_KY.exception("Giai doan %s that bai.", args.giai_doan)
        print(
            f"[loi] {args.giai_doan}: {type(loi).__name__}: {loi}",
            file=sys.stderr,
        )
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
