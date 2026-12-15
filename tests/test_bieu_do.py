"""Kiem thu bo nam hinh va tap nam dung de ve dong gop nhom benh."""

from importlib import import_module

import numpy as np
import pandas as pd
import pytest
from pandas.testing import assert_frame_equal


def _bo_ve(bang_phan_tich):
    """Tao doi tuong phan tich va bo ve tu cau hinh hien hanh."""
    pt_module = import_module("chi_tieu_y_te.phan_tich")
    ve_module = import_module("chi_tieu_y_te.bieu_do")

    pt = pt_module.PhanTichChiYTe.tu_tep_cau_hinh(bang_phan_tich)
    return pt, ve_module.VeBieuDo(pt)


def test_ve_bieu_do_thuong(api, bang_phan_tich, tmp_path):
    """Tao dung nam tep PNG trong thu muc truyen vao."""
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


def test_hinh_1_co_hai_truc(
    cau_hinh_mau,
    bang_phan_tich,
):
    """Hinh 1 gom tuoi tho va DALY, moi truc co du cac gioi."""
    pt, bo_ve = _bo_ve(bang_phan_tich)
    thay = pt.tinh_thay_doi()

    hinh = bo_ve.ve_tuoi_tho(thay)
    try:
        assert len(hinh.axes) == 2

        so_gioi = thay["gioi_tinh"].nunique()
        assert len(hinh.axes[0].lines) == so_gioi
        assert len(hinh.axes[1].lines) == so_gioi

        assert "Tuổi thọ" in hinh.axes[0].get_ylabel()
        assert "DALY" in hinh.axes[1].get_ylabel()
    finally:
        hinh.clear()


def test_hinh_2_mot_chuoi_chi_toan_quoc(
    cau_hinh_mau,
    bang_phan_tich,
):
    """Chi tieu khong bi ve thanh hai chuoi nam va nu."""
    pt, bo_ve = _bo_ve(bang_phan_tich)
    thay = pt.tinh_thay_doi()
    hinh = bo_ve.ve_chi_y_te(thay)

    try:
        assert len(hinh.axes) == 2

        truc_chi = hinh.axes[0]
        assert len(truc_chi.lines) == 1
        assert truc_chi.get_xscale() == "linear"

        np.testing.assert_allclose(
            truc_chi.lines[0].get_xdata(),
            [2000, 2001, 2002],
        )
        np.testing.assert_allclose(
            truc_chi.lines[0].get_ydata(),
            [10, 12, 15],
        )
    finally:
        hinh.clear()


def test_hinh_2_ty_le_thay_doi_dung_phan_tram(
    cau_hinh_mau,
    bang_phan_tich,
):
    """10 -> 12 -> 15 tuong ung muc tang 20% va 25%."""
    pt, bo_ve = _bo_ve(bang_phan_tich)
    hinh = bo_ve.ve_chi_y_te(pt.tinh_thay_doi())

    try:
        chieu_cao = [
            cot.get_height()
            for cot in hinh.axes[1].patches
        ]
        np.testing.assert_allclose(
            sorted(chieu_cao),
            [20, 25],
        )
    finally:
        hinh.clear()


def test_hinh_2_chi_khac_nhau_cung_nam_bao_loi(
    cau_hinh_mau,
    bang_phan_tich,
    loi,
):
    """Khong tu lay trung binh khi chi tieu chung mau thuan."""
    pt, bo_ve = _bo_ve(bang_phan_tich)
    thay = pt.tinh_thay_doi()

    vi_tri = thay.index[
        thay["nam"].eq(2001) & thay["gioi_tinh"].eq("nu")
    ][0]
    thay.loc[vi_tri, "chi_y_te_cong_phan_tich"] += 1

    with pytest.raises(loi.LoiDuAn, match="khong nhat quan"):
        bo_ve.ve_chi_y_te(thay)


def test_hinh_2_giu_nam_chi_giam(
    cau_hinh_mau,
    bang_phan_tich,
):
    """Nam chi giam van duoc giu, khong loai nhu ngoai le."""
    bang = bang_phan_tich.copy()
    bang.loc[
        bang["nam"].eq(2002),
        "chi_y_te_cong_binh_quan_usd",
    ] = 9.0

    pt, bo_ve = _bo_ve(bang)
    hinh = bo_ve.ve_chi_y_te(pt.tinh_thay_doi())

    try:
        np.testing.assert_allclose(
            hinh.axes[0].lines[0].get_ydata(),
            [10, 12, 9],
        )
        chieu_cao = [
            cot.get_height()
            for cot in hinh.axes[1].patches
        ]
        np.testing.assert_allclose(
            sorted(chieu_cao),
            [-25, 20],
        )
    finally:
        hinh.clear()


def test_hinh_2_khong_tinh_tang_qua_nam_thieu(
    cau_hinh_mau,
    bang_phan_tich,
):
    """Thieu nam giua chuoi thi khong tao cot tang truong gia."""
    bang = bang_phan_tich.loc[
        bang_phan_tich["nam"].ne(2001)
    ].copy()

    pt, bo_ve = _bo_ve(bang)
    hinh = bo_ve.ve_chi_y_te(pt.tinh_thay_doi())

    try:
        assert len(hinh.axes[1].patches) == 0
    finally:
        hinh.clear()


def test_hinh_4_chi_dung_nam_duoc_chon(
    cau_hinh_mau,
    bang_phan_tich,
):
    """Hinh 4 khong tinh dong gop tren toan bo giai doan."""
    pt, bo_ve = _bo_ve(bang_phan_tich)
    dau = pt.danh_dau_nam_tang_it(pt.tinh_thay_doi())
    truoc = dau.copy(deep=True)

    ket = bo_ve.chuan_bi_dong_gop(dau)
    khoa = ["gioi_tinh", "nam"]
    mong_doi = dau.loc[
        dau["tang_cham_du_chi_tang"],
        khoa,
    ]

    assert not mong_doi.empty
    assert set(ket[khoa].itertuples(index=False, name=None)) == set(
        mong_doi.itertuples(index=False, name=None)
    )
    assert_frame_equal(dau, truoc)


def test_hinh_4_khong_loc_theo_co_dong_thoi(
    cau_hinh_mau,
    bang_phan_tich,
):
    """Nam duoc chon van tinh dong gop du DALY khong giam cham."""
    pt, bo_ve = _bo_ve(bang_phan_tich)
    dau = pt.danh_dau_nam_tang_it(pt.tinh_thay_doi())
    dau["co_dong_thoi"] = False

    ket = bo_ve.chuan_bi_dong_gop(dau)

    assert not ket.empty
    assert set(ket["nam"]) == set(
        dau.loc[dau["tang_cham_du_chi_tang"], "nam"]
    )


def test_hinh_4_dong_gop_dung_chenh_lech_tung_nhom(
    cau_hinh_mau,
    bang_phan_tich,
):
    """Doi chieu dong gop voi DALY nam duoc chon tru nam truoc."""
    pt, bo_ve = _bo_ve(bang_phan_tich)
    dau = pt.danh_dau_nam_tang_it(pt.tinh_thay_doi())
    ket = bo_ve.chuan_bi_dong_gop(dau)

    goc = bang_phan_tich.set_index(
        ["gioi_tinh", "nam", "nhom_benh"]
    )["daly_chuan_hoa_tuoi"]

    assert not ket.empty
    for _, dong in ket.iterrows():
        gioi = dong["gioi_tinh"]
        nam = int(dong["nam"])
        nhom = dong["nhom_benh"]

        mong_doi = (
            goc.loc[(gioi, nam, nhom)]
            - goc.loc[(gioi, nam - 1, nhom)]
        )
        assert dong["dong_gop_nhom_benh"] == pytest.approx(mong_doi)
        assert dong["so_nam"] == 1


def test_hinh_4_khong_co_nam_duoc_chon_van_tao_hinh(
    cau_hinh_mau,
    bang_phan_tich,
):
    """Khong gia tao cot 0 khi tap nam duoc chon rong."""
    pt, bo_ve = _bo_ve(bang_phan_tich)
    dau = pt.danh_dau_nam_tang_it(pt.tinh_thay_doi())
    dau["tang_cham_du_chi_tang"] = False
    dau["co_dong_thoi"] = False

    ket = bo_ve.chuan_bi_dong_gop(dau)
    assert ket.empty

    hinh = bo_ve.ve_dong_gop(ket)
    try:
        assert len(hinh.axes) == len(pt.tham_so.gioi_tinh)
        assert all(len(truc.patches) == 0 for truc in hinh.axes)
    finally:
        hinh.clear()


def test_hinh_4_thieu_nhom_khong_dien_bang_khong(
    cau_hinh_mau,
    bang_phan_tich,
):
    """Thieu DALY thanh phan thi dong gop de thieu, khong dien 0."""
    pt_goc, _ = _bo_ve(bang_phan_tich)
    dau_goc = pt_goc.danh_dau_nam_tang_it(
        pt_goc.tinh_thay_doi()
    )
    chon = dau_goc.loc[dau_goc["tang_cham_du_chi_tang"]]
    assert not chon.empty

    dong = chon.iloc[0]
    gioi = dong["gioi_tinh"]
    nam = int(dong["nam"])

    bang = bang_phan_tich.copy()
    mat_na = (
        bang["gioi_tinh"].eq(gioi)
        & bang["nam"].eq(nam)
        & bang["nhom_benh"].eq("chan_thuong")
    )
    bang.loc[mat_na, "daly_chuan_hoa_tuoi"] = np.nan

    pt, bo_ve = _bo_ve(bang)
    dau = pt.danh_dau_nam_tang_it(pt.tinh_thay_doi())
    ket = bo_ve.chuan_bi_dong_gop(dau)

    nhom = ket.loc[
        ket["gioi_tinh"].eq(gioi) & ket["nam"].eq(nam)
    ]
    assert not nhom.empty
    assert nhom["so_nam"].eq(0).all()
    assert nhom["dong_gop_nhom_benh"].isna().all()


def test_hinh_5_moi_gioi_mot_khung(
    cau_hinh_mau,
    bang_phan_tich,
):
    """Hinh 5 co khung theo gioi va cac duong nguong."""
    pt, bo_ve = _bo_ve(bang_phan_tich)
    dau = pt.danh_dau_nam_tang_it(pt.tinh_thay_doi())

    hinh = bo_ve.ve_tuoi_tho_va_daly(dau)
    try:
        assert len(hinh.axes) == dau["gioi_tinh"].nunique()
        for truc in hinh.axes:
            assert len(truc.lines) >= 3
    finally:
        hinh.clear()


def test_hinh_5_thieu_cot(
    cau_hinh_mau,
    bang_phan_tich,
    loi,
):
    """Hinh 5 thieu cot danh dau phai bao ThieuCotError."""
    pt, bo_ve = _bo_ve(bang_phan_tich)
    dau = pt.danh_dau_nam_tang_it(pt.tinh_thay_doi())

    with pytest.raises(loi.ThieuCotError):
        bo_ve.ve_tuoi_tho_va_daly(
            dau.drop(columns="co_dong_thoi")
        )


def test_hinh_5_khong_ve_nam_thieu_thay_doi_chi(
    cau_hinh_mau,
    bang_phan_tich,
):
    """Diem doi chieu phai co du ba chi tieu thay doi."""
    pt, bo_ve = _bo_ve(bang_phan_tich)
    dau = pt.danh_dau_nam_tang_it(pt.tinh_thay_doi())
    dau["thay_doi_chi_y_te_cong_phan_tich"] = np.nan

    hinh = bo_ve.ve_tuoi_tho_va_daly(dau)
    try:
        assert all(len(truc.collections) == 0 for truc in hinh.axes)
    finally:
        hinh.clear()


def test_ve_khong_sua_bang_dau_vao(
    cau_hinh_mau,
    bang_phan_tich,
):
    """Cac ham ve khong thay doi bang phan tich truyen vao."""
    pt, bo_ve = _bo_ve(bang_phan_tich)
    thay = pt.tinh_thay_doi()
    dau = pt.danh_dau_nam_tang_it(thay)

    truoc_thay = thay.copy(deep=True)
    truoc_dau = dau.copy(deep=True)

    cac_hinh = [
        bo_ve.ve_tuoi_tho(thay),
        bo_ve.ve_chi_y_te(thay),
        bo_ve.ve_nam_tang_cham(dau),
        bo_ve.ve_tuoi_tho_va_daly(dau),
    ]
    try:
        assert_frame_equal(thay, truoc_thay)
        assert_frame_equal(dau, truoc_dau)
    finally:
        for hinh in cac_hinh:
            hinh.clear()
