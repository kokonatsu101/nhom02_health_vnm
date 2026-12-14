"""Kiem thu cau hinh nguon WHO va bo nam bieu do."""

import copy
from importlib import import_module

import pytest


def _tao_cau_hinh(du_lieu, cau_hinh_mau):
    """Tao cau hinh tu noi dung da bien doi trong mot test."""
    module = import_module("chi_tieu_y_te.cau_hinh")
    return module.CauHinh(du_lieu, cau_hinh_mau.thu_muc_goc)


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
    loi,
    khoa,
):
    """Thieu khoa WHO bat buoc phai bao CauHinhError."""
    du_lieu = copy.deepcopy(noi_dung_yaml)
    del du_lieu["nguon"]["who"][khoa]

    with pytest.raises(loi.CauHinhError):
        _tao_cau_hinh(du_lieu, cau_hinh_mau)


def test_chi_so_bat_buoc_phai_duoc_khai_bao(
    cau_hinh_mau,
    noi_dung_yaml,
    loi,
):
    """Ten bien bat buoc phai ton tai trong chi_so_who."""
    du_lieu = copy.deepcopy(noi_dung_yaml)
    du_lieu["nguon"]["who"]["chi_so_bat_buoc"] = [
        "chi_so_khong_co"
    ]

    with pytest.raises(loi.CauHinhError):
        _tao_cau_hinh(du_lieu, cau_hinh_mau)


def test_hau_to_so_chinh_rong_la_hop_le(
    cau_hinh_mau,
    noi_dung_yaml,
):
    """Hau to rong cua gia_tri_so_who la hop le."""
    du_lieu = copy.deepcopy(noi_dung_yaml)
    du_lieu["nguon"]["who"]["hau_to"]["gia_tri_so_who"] = ""

    ch = _tao_cau_hinh(du_lieu, cau_hinh_mau)
    assert ch.nguon("who")["hau_to"]["gia_tri_so_who"] == ""


def test_cau_hinh_co_dung_nam_hinh(cau_hinh_mau):
    """Cau hinh hien tai khai bao du nam ten PNG khac nhau."""
    cac_tep = cau_hinh_mau.tham_so("bieu_do")["ten_tep"]

    assert len(cac_tep) == 5
    assert len({ten.casefold() for ten in cac_tep}) == 5
    assert all(ten.lower().endswith(".png") for ten in cac_tep)


@pytest.mark.parametrize("so_hinh", [0, 3, 4, 6])
def test_cau_hinh_sai_so_hinh(
    cau_hinh_mau,
    noi_dung_yaml,
    loi,
    so_hinh,
):
    """Khong chap nhan danh sach khac nam hinh."""
    du_lieu = copy.deepcopy(noi_dung_yaml)
    du_lieu["tham_so"]["bieu_do"]["ten_tep"] = [
        f"h{i}.png" for i in range(so_hinh)
    ]

    with pytest.raises(loi.CauHinhError):
        _tao_cau_hinh(du_lieu, cau_hinh_mau)


@pytest.mark.parametrize(
    "ten_trung",
    ["h1.png", "H1.PNG"],
)
def test_cau_hinh_ten_hinh_trung(
    cau_hinh_mau,
    noi_dung_yaml,
    loi,
    ten_trung,
):
    """Khong chap nhan ten trung, ke ca khac hoa thuong."""
    du_lieu = copy.deepcopy(noi_dung_yaml)
    du_lieu["tham_so"]["bieu_do"]["ten_tep"] = [
        "h1.png",
        ten_trung,
        "h3.png",
        "h4.png",
        "h5.png",
    ]

    with pytest.raises(loi.CauHinhError):
        _tao_cau_hinh(du_lieu, cau_hinh_mau)


@pytest.mark.parametrize(
    "ten_sai",
    [
        "../h1.png",
        "thu_muc/h1.png",
        r"thu_muc\h1.png",
        r"C:\h1.png",
        "h1.jpg",
        "",
        "h1\x00.png",
    ],
)
def test_cau_hinh_ten_hinh_khong_hop_le(
    cau_hinh_mau,
    noi_dung_yaml,
    loi,
    ten_sai,
):
    """Ten hinh phai la ten PNG, khong kem duong dan."""
    du_lieu = copy.deepcopy(noi_dung_yaml)
    du_lieu["tham_so"]["bieu_do"]["ten_tep"][0] = ten_sai

    with pytest.raises(loi.CauHinhError):
        _tao_cau_hinh(du_lieu, cau_hinh_mau)


def test_cau_hinh_nhan_bieu_do_sai_kieu(
    cau_hinh_mau,
    noi_dung_yaml,
    loi,
):
    """Bang nhan gioi tinh phai la anh xa chuoi sang chuoi."""
    du_lieu = copy.deepcopy(noi_dung_yaml)
    du_lieu["tham_so"]["bieu_do"]["nhan_gioi_tinh"] = ["Nam", "Nu"]

    with pytest.raises(loi.CauHinhError):
        _tao_cau_hinh(du_lieu, cau_hinh_mau)


def test_cau_hinh_dpi_qua_thap(
    cau_hinh_mau,
    noi_dung_yaml,
    loi,
):
    """DPI duoi nguong quy dinh phai bao loi."""
    du_lieu = copy.deepcopy(noi_dung_yaml)
    du_lieu["tham_so"]["dpi"] = 100

    with pytest.raises(loi.CauHinhError):
        _tao_cau_hinh(du_lieu, cau_hinh_mau)


def test_tham_so_tra_ve_ban_sao(cau_hinh_mau):
    """Sua gia tri lay ra khong lam thay doi cau hinh goc."""
    ban_sao = cau_hinh_mau.tham_so("bieu_do")
    ban_sao["ten_tep"][0] = "da_sua.png"

    assert (
        cau_hinh_mau.tham_so("bieu_do")["ten_tep"][0]
        != "da_sua.png"
    )


def test_khong_cho_ghi_vao_raw(cau_hinh_mau, loi):
    """Bao ve du lieu tho khoi thao tac ghi."""
    tep = cau_hinh_mau.duong_dan("raw") / "khong_duoc_ghi.csv"

    with pytest.raises(loi.CauHinhError):
        cau_hinh_mau.kiem_tra_cho_phep_ghi(tep)
