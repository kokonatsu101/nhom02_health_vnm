"""Kiem thu ve_bieu_do va lua chon chi tieu cho hinh 2."""

from importlib import import_module

import numpy as np
import pytest


def test_ve_bieu_do_thuong(api, bang_phan_tich, tmp_path):
    """Tao dung bon tep PNG trong thu muc duoc truyen vao."""
    thu_muc = tmp_path / "hinh"
    cac_tep = api.ve_bieu_do(bang_phan_tich, thu_muc)

    assert len(cac_tep) == 4
    assert len(set(cac_tep)) == 4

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


def test_ve_chi_y_te_dung_gia_hien_hanh(
    cau_hinh_mau,
    bang_phan_tich,
):
    """Hinh 2 dung chuoi hien hanh khi chua bat dieu chinh gia."""
    pt_module = import_module("chi_tieu_y_te.phan_tich")
    ve_module = import_module("chi_tieu_y_te.bieu_do")

    pt = pt_module.PhanTichChiYTe.tu_tep_cau_hinh(bang_phan_tich)
    bo_ve = ve_module.VeBieuDo(pt)
    hinh = bo_ve.ve_chi_y_te(pt.tinh_thay_doi())

    try:
        duong = hinh.axes[0].lines[0]
        np.testing.assert_allclose(
            duong.get_ydata(),
            [10, 12, 15],
        )
    finally:
        hinh.clear()
