"""Kiem thu cac khoa cau hinh can cho nap va lam sach."""

import copy
from importlib import import_module
from pathlib import Path

import pytest
import yaml


@pytest.fixture
def noi_dung_yaml():
    """Doc noi dung YAML du an de tao cac truong hop cau hinh sai."""
    tep = Path(__file__).resolve().parents[1] / "cau_hinh.yaml"
    return yaml.safe_load(tep.read_text(encoding="utf-8-sig"))


@pytest.mark.parametrize(
    "khoa",
    [
        "hau_to",
        "loai_chieu_gioi",
        "gioi_tinh_chung",
        "chi_so_bat_buoc",
        "chi_so_theo_nam",
    ],
)
def test_cau_hinh_thieu_khoa_who(
    cau_hinh_mau,
    noi_dung_yaml,
    khoa,
):
    """Thieu khoa WHO bat buoc phai bao CauHinhError."""
    module = import_module("chi_tieu_y_te.cau_hinh")
    loi = import_module("chi_tieu_y_te.lop_co_so")
    du_lieu = copy.deepcopy(noi_dung_yaml)

    del du_lieu["nguon"]["who"][khoa]

    with pytest.raises(loi.CauHinhError):
        module.CauHinh(
            du_lieu,
            cau_hinh_mau.thu_muc_goc,
        )


def test_cau_hinh_chi_so_bat_buoc_khong_duoc_khai_bao(
    cau_hinh_mau,
    noi_dung_yaml,
):
    """Ten bien bat buoc phai ton tai trong chi_so_who."""
    module = import_module("chi_tieu_y_te.cau_hinh")
    loi = import_module("chi_tieu_y_te.lop_co_so")
    du_lieu = copy.deepcopy(noi_dung_yaml)

    du_lieu["nguon"]["who"]["chi_so_bat_buoc"] = [
        "chi_so_khong_co"
    ]

    with pytest.raises(loi.CauHinhError):
        module.CauHinh(
            du_lieu,
            cau_hinh_mau.thu_muc_goc,
        )


def test_cau_hinh_hau_to_so_chinh_rong_la_hop_le(
    cau_hinh_mau,
    noi_dung_yaml,
):
    """Hau to rong cua gia_tri_so_who la cau hinh hop le."""
    module = import_module("chi_tieu_y_te.cau_hinh")
    du_lieu = copy.deepcopy(noi_dung_yaml)

    du_lieu["nguon"]["who"]["hau_to"]["gia_tri_so_who"] = ""

    ch = module.CauHinh(
        du_lieu,
        cau_hinh_mau.thu_muc_goc,
    )

    assert ch.nguon("who")["hau_to"]["gia_tri_so_who"] == ""
