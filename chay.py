"""Diem vao duy nhat cua chuong trinh.

Cach goi:
    python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml
    python chay.py --giai-doan nap | lam-sach | phan-tich | bieu-do
"""
from __future__ import annotations

import argparse
import json
import logging
import platform
import random
import sys
import time
from pathlib import Path
from typing import TYPE_CHECKING, Any, Callable

import numpy as np
import pandas as pd

if TYPE_CHECKING:
    from chi_tieu_y_te.cau_hinh import CauHinh

THU_MUC_GOC = Path(__file__).resolve().parent
CAC_GIAI_DOAN = ("nap", "lam-sach", "phan-tich", "bieu-do")
CAC_KHOA_TOM_TAT = ("nhom", "thanh_vien", "cau_hoi", "nguon_du_lieu", "so_dong_tho",
                    "so_dong_sach", "thong_ke_lam_sach", "ket_qua", "hinh", "bang", "seed",
                    "phien_ban_python", "thoi_gian_chay_giay")


def tao_bo_doc_tham_so() -> argparse.ArgumentParser:
    """Tao bo doc tham so dong lenh cho chay.py.

    Tra ve:
        ArgumentParser nhan --giai-doan va --cau-hinh.
    """
    bo_doc = argparse.ArgumentParser(
        prog="chay.py", description="Chay chuong trinh phan tich suc khoe Viet Nam.")
    bo_doc.add_argument("--giai-doan", default="tat-ca", choices=(*CAC_GIAI_DOAN, "tat-ca"),
                        help="giai doan can chay (mac dinh: tat-ca)")
    bo_doc.add_argument("--cau-hinh", default="cau_hinh.yaml",
                        help="duong dan tep cau hinh (mac dinh: cau_hinh.yaml o thu muc goc)")
    return bo_doc


def cau_hinh_nhat_ky(tep_nhat_ky: Path) -> None:
    """Cau hinh logging ghi vao tep nhat ky, ghi de nhat ky cua lan chay truoc.

    Tham so:
        tep_nhat_ky: duong dan tep nhat ky (tu dong tao thu muc cha).
    """
    tep_nhat_ky.parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(filename=tep_nhat_ky, filemode="w", encoding="utf-8", level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(message)s", force=True)


def dat_seed(seed: int) -> None:
    """Dat seed cho random va numpy de hai lan chay cho ket qua giong nhau.

    Tham so:
        seed: gia tri seed lay tu cau hinh.
    """
    random.seed(seed)
    np.random.seed(seed)


def doc_csv(tep: Path, giai_doan_truoc: str) -> pd.DataFrame:
    """Doc bang trung gian do giai doan truoc ghi ra.

    Tham so:
        tep: duong dan tep CSV can doc.
        giai_doan_truoc: ten giai doan phai chay truoc, dung trong thong bao loi.

    Tra ve:
        Bang du lieu doc tu tep.

    Ngoai le:
        LoiDuAn: khi tep chua ton tai.
    """
    if not tep.is_file():
        from chi_tieu_y_te.lop_co_so import LoiDuAn
        raise LoiDuAn(f"Chua co du lieu trung gian; hay chay giai doan '{giai_doan_truoc}' "
                      "truoc.", tep)
    return pd.read_csv(tep, encoding="utf-8")


def ghi_csv(bang: pd.DataFrame, tep: Path) -> None:
    """Ghi bang ra CSV UTF-8 (khong ghi chi so dong), tu tao thu muc cha.

    Tham so:
        bang: bang can ghi.
        tep: duong dan tep dich.
    """
    tep.parent.mkdir(parents=True, exist_ok=True)
    bang.to_csv(tep, index=False, encoding="utf-8")


def duong_dan_tuong_doi(tep: Path, ch: CauHinh) -> str:
    """Doi duong dan thanh chuoi tuong doi so voi thu muc goc kho ma (dau '/')."""
    return tep.relative_to(ch.thu_muc_goc).as_posix()


def giai_doan_nap(ch: CauHinh) -> dict[str, Any]:
    """Nap du lieu tho tu thu muc raw, luu ban trung gian vao interim.

    Tham so:
        ch: cau hinh da kiem tra.

    Tra ve:
        Cac khoa cua tom_tat.json do giai doan nay dien: so_dong_tho, nguon_du_lieu.
    """
    from chi_tieu_y_te import nap_du_lieu

    bang = nap_du_lieu(ch.duong_dan("raw"))
    ghi_csv(bang, ch.duong_dan("du_lieu_nap"))
    logging.info("nap: ra %d dong, %d cot", len(bang), bang.shape[1])
    return {"so_dong_tho": len(bang), "nguon_du_lieu": ch.nguon_du_lieu}


def giai_doan_lam_sach(ch: CauHinh) -> dict[str, Any]:
    """Lam sach du lieu da nap, luu vao processed va ghi nhat ky so dong vao/ra/bi loai.

    Tham so:
        ch: cau hinh da kiem tra.

    Tra ve:
        Cac khoa cua tom_tat.json do giai doan nay dien: so_dong_sach, thong_ke_lam_sach.
    """
    from chi_tieu_y_te import lam_sach, thong_ke_lam_sach

    truoc = doc_csv(ch.duong_dan("du_lieu_nap"), "nap")
    sau = lam_sach(truoc)
    thong_ke = thong_ke_lam_sach(truoc, sau)
    ghi_csv(sau, ch.duong_dan("du_lieu_sach"))
    logging.info("lam-sach: vao %d dong, ra %d dong, bi loai %d dong, thong ke %s",
                 len(truoc), len(sau), len(truoc) - len(sau), thong_ke)
    return {"so_dong_sach": len(sau), "thong_ke_lam_sach": thong_ke}


def giai_doan_phan_tich(ch: CauHinh) -> dict[str, Any]:
    """Tong hop theo cot cau hinh, tra loi cau hoi phan tich va luu bang ket qua.

    Tham so:
        ch: cau hinh da kiem tra.

    Tra ve:
        Cac khoa cua tom_tat.json do giai doan nay dien: ket_qua, bang.
    """
    from chi_tieu_y_te import tong_hop, tra_loi_cau_hoi

    sach = doc_csv(ch.duong_dan("du_lieu_sach"), "lam-sach")
    tham_so = ch.tham_so_phan_tich
    bang_tong_hop = tong_hop(sach, tham_so["tong_hop_theo"])
    tep_bang = ch.duong_dan("bang") / tham_so["ten_bang_tong_hop"]
    ghi_csv(bang_tong_hop, tep_bang)
    ket_qua = tra_loi_cau_hoi(sach)
    logging.info("phan-tich: vao %d dong, bang tong hop %d dong, ket qua %d khoa",
                 len(sach), len(bang_tong_hop), len(ket_qua))
    return {"ket_qua": ket_qua, "bang": [duong_dan_tuong_doi(tep_bang, ch)]}


def giai_doan_bieu_do(ch: CauHinh) -> dict[str, Any]:
    """Ve cac bieu do tu du lieu sach va luu .png vao ket_qua/hinh.

    Tham so:
        ch: cau hinh da kiem tra.

    Tra ve:
        Khoa cua tom_tat.json do giai doan nay dien: hinh.
    """
    from chi_tieu_y_te import ve_bieu_do

    sach = doc_csv(ch.duong_dan("du_lieu_sach"), "lam-sach")
    cac_hinh = ve_bieu_do(sach, ch.duong_dan("hinh"))
    logging.info("bieu-do: vao %d dong, xuat %d hinh", len(sach), len(cac_hinh))
    return {"hinh": [duong_dan_tuong_doi(Path(h).resolve(), ch) for h in cac_hinh]}


GIAI_DOAN: dict[str, Callable[[CauHinh], dict[str, Any]]] = {
    "nap": giai_doan_nap,
    "lam-sach": giai_doan_lam_sach,
    "phan-tich": giai_doan_phan_tich,
    "bieu-do": giai_doan_bieu_do,
}


def chuyen_sang_json(doi_tuong: object) -> object:
    """Doi cac kieu numpy/pandas va Path sang kieu json ghi duoc."""
    if hasattr(doi_tuong, "item"):
        return doi_tuong.item()
    return str(doi_tuong)


def ghi_tom_tat(ch: CauHinh, ket_qua_giai_doan: dict[str, Any], so_giay: float) -> None:
    """Gop ket qua cac giai doan vao ket_qua/tom_tat.json (giu phan cua lan chay truoc).

    Tham so:
        ch: cau hinh da kiem tra.
        ket_qua_giai_doan: cac khoa do cac giai doan vua chay dien.
        so_giay: tong thoi gian lan chay nay, tinh bang giay.
    """
    tep = ch.duong_dan("tom_tat")
    tom_tat: dict[str, Any] = dict.fromkeys(CAC_KHOA_TOM_TAT)
    if tep.is_file():
        tom_tat.update(json.loads(tep.read_text(encoding="utf-8")))
    tom_tat.update({"nhom": ch.nhom, "thanh_vien": ch.thanh_vien, "cau_hoi": ch.cau_hoi,
                    "nguon_du_lieu": ch.nguon_du_lieu, "seed": ch.seed,
                    "phien_ban_python": platform.python_version(),
                    "thoi_gian_chay_giay": round(so_giay, 1)})
    tom_tat.update(ket_qua_giai_doan)
    tep.parent.mkdir(parents=True, exist_ok=True)
    tep.write_text(json.dumps({k: tom_tat[k] for k in CAC_KHOA_TOM_TAT}, ensure_ascii=False,
                              indent=2, default=chuyen_sang_json), encoding="utf-8")


def main(tham_so: list[str] | None = None) -> int:
    """Doc tham so, chay cac giai doan duoc chon va tra ve ma thoat.

    Tham so:
        tham_so: danh sach tham so dong lenh; None thi lay tu sys.argv.

    Tra ve:
        0 neu thanh cong, 1 neu co loi du an (da in thong bao ro tep/cot gay loi).
    """
    args = tao_bo_doc_tham_so().parse_args(tham_so)
    sys.path.insert(0, str(THU_MUC_GOC / "src"))
    from chi_tieu_y_te.cau_hinh import CauHinh
    from chi_tieu_y_te.lop_co_so import LoiDuAn

    bat_dau = time.perf_counter()
    tep_cau_hinh = Path(args.cau_hinh)
    if not tep_cau_hinh.is_absolute():
        tep_cau_hinh = THU_MUC_GOC / tep_cau_hinh
    danh_sach = CAC_GIAI_DOAN if args.giai_doan == "tat-ca" else (args.giai_doan,)
    try:
        ch = CauHinh.tu_tep(tep_cau_hinh, THU_MUC_GOC)
        cau_hinh_nhat_ky(ch.duong_dan("nhat_ky"))
        dat_seed(ch.seed)
        ket_qua: dict[str, Any] = {}
        for ten in danh_sach:
            logging.info("bat dau giai doan %s", ten)
            ket_qua.update(GIAI_DOAN[ten](ch))
            print(f"[xong] {ten}")
        ghi_tom_tat(ch, ket_qua, time.perf_counter() - bat_dau)
    except (LoiDuAn, FileNotFoundError, ImportError, OSError) as loi:
        if logging.getLogger().handlers:
            logging.error("loi: %s", loi)
        print(f"[loi] {loi}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
