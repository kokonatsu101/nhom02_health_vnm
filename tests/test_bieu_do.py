"""Kiem thu ve_bieu_do va lua chon chi tieu cho hinh 2 va hinh 5."""

from importlib import import_module

import numpy as np
import pytest


def test_ve_bieu_do_thuong(api, bang_phan_tich, tmp_path):
    """Tao dung nam tep PNG trong thu muc duoc truyen vao."""
    thu_muc = tmp_path / "hinh"
    cac_tep = api.ve_bieu_do(bang_phan_tich, thu_muc)

    assert len(cac_tep) == 5
    assert len(set(cac_tep)) == 5

    for tep in cac_tep:
        assert tep.is_file()
        assert tep.suffix.lower() == ".png"
        assert tep.stat().st_size > 0
        assert tep.resolve().parent == thu_muc.resolve()


def test_ve_bieu_do_bang_rong(
    api,
    loi,
    bang_phan_tich,
    tmp_path,
):
    """Bang rong phai bao BangRongError."""
    with pytest.raises(loi.BangRongError):
        api.ve_bieu_do(
            bang_phan_tich.iloc[:0],
            tmp_path / "hinh",
        )


def test_ve_bieu_do_thieu_cot(
    api,
    loi,
    bang_phan_tich,
    tmp_path,
):
    """Thieu cot DALY phai bao ThieuCotError."""
    bang = bang_phan_tich.drop(columns="daly_chuan_hoa_tuoi")

    with pytest.raises(loi.ThieuCotError):
        api.ve_bieu_do(bang, tmp_path / "hinh")


def test_ve_bieu_do_cot_toan_thieu(
    api,
    loi,
    bang_phan_tich,
    tmp_path,
):
    """Cot tuoi tho toan thieu phai bao CotRongError."""
    bang = bang_phan_tich.copy()
    bang["tuoi_tho"] = float("nan")

    with pytest.raises(loi.CotRongError):
        api.ve_bieu_do(bang, tmp_path / "hinh")


def _bo_ve(bang_phan_tich):
    pt_module = import_module("chi_tieu_y_te.phan_tich")
    ve_module = import_module("chi_tieu_y_te.bieu_do")
    pt = pt_module.PhanTichChiYTe.tu_tep_cau_hinh(bang_phan_tich)
    return pt, ve_module.VeBieuDo(pt)


def test_ve_chi_va_tuoi_tho_moi_gioi_mot_duong(cau_hinh_mau, bang_phan_tich):
    """Hinh 2: moi gioi tinh mot duong, truc x thang log, dung chi gia hien hanh."""
    pt, bo_ve = _bo_ve(bang_phan_tich)
    danh_dau = pt.danh_dau_nam_tang_it(pt.tinh_thay_doi())
    hinh = bo_ve.ve_chi_va_tuoi_tho(danh_dau)
    try:
        truc = hinh.axes[0]
        so_gioi = danh_dau["gioi_tinh"].nunique()
        assert len(truc.lines) == so_gioi
        assert truc.get_xscale() == "log"
        np.testing.assert_allclose(truc.lines[0].get_xdata(), [10, 12, 15])
    finally:
        hinh.clear()


def test_ve_tuoi_tho_va_daly_moi_gioi_mot_khung(cau_hinh_mau, bang_phan_tich):
    """Hinh 5: moi gioi tinh mot khung, co duong nguong doc va ngang."""
    pt, bo_ve = _bo_ve(bang_phan_tich)
    danh_dau = pt.danh_dau_nam_tang_it(pt.tinh_thay_doi())
    hinh = bo_ve.ve_tuoi_tho_va_daly(danh_dau)
    try:
        assert len(hinh.axes) == danh_dau["gioi_tinh"].nunique()
        for truc in hinh.axes:
            assert len(truc.lines) >= 3  # nguong doc, nguong ngang, truc 0
    finally:
        hinh.clear()


def test_ve_tuoi_tho_va_daly_thieu_cot(cau_hinh_mau, bang_phan_tich, loi):
    """Hinh 5 thieu cot danh dau phai bao ThieuCotError."""
    pt, bo_ve = _bo_ve(bang_phan_tich)
    danh_dau = pt.danh_dau_nam_tang_it(pt.tinh_thay_doi())
    with pytest.raises(loi.ThieuCotError):
        bo_ve.ve_tuoi_tho_va_daly(danh_dau.drop(columns="co_dong_thoi"))
