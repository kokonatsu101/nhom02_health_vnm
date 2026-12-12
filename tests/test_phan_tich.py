"""Kiem thu tong hop, cau tra loi va dong gop nhom benh."""

from importlib import import_module

import pandas as pd
import pytest


def tao_phan_tich(bang):
    module = import_module("chi_tieu_y_te.phan_tich")
    return module.PhanTichChiYTe.tu_tep_cau_hinh(bang)


def tinh_dong_gop(bang):
    pt = tao_phan_tich(bang)
    thay = pt.tinh_thay_doi()
    danh_dau = pt.danh_dau_nam_tang_it(thay)
    return pt.dong_gop_nhom_benh(danh_dau, [])


def test_tong_hop_thuong(api, bang_phan_tich):
    ket = api.tong_hop(bang_phan_tich, ["nam", "gioi_tinh"])
    assert len(ket) == 6


def test_tong_hop_daly_khong_tron_tong_va_thanh_phan(api, bang_phan_tich):
    ket = api.tong_hop(bang_phan_tich, ["nam", "gioi_tinh"])
    dong = ket.loc[
        ket["nam"].eq(2000) & ket["gioi_tinh"].eq("nam")
    ].iloc[0]

    assert dong["daly_chuan_hoa_tuoi_trung_binh"] == pytest.approx(1000)
    assert dong["daly_chuan_hoa_tuoi_so_quan_sat"] == 1
    assert dong["tuoi_tho_so_quan_sat"] == 1
    assert dong["chi_y_te_cong_binh_quan_usd_so_quan_sat"] == 1
    assert dong["so_dong"] == 4


def test_tong_hop_khong_dem_lap_chi_tieu(api, bang_phan_tich):
    ket = api.tong_hop(bang_phan_tich, ["nhom_benh"])
    dong = ket.loc[ket["nhom_benh"].eq("tat_ca")].iloc[0]

    assert dong["chi_y_te_cong_binh_quan_usd_so_quan_sat"] == 3
    assert dong["tuoi_tho_so_quan_sat"] == 6
    assert dong["chi_y_te_cong_binh_quan_usd_trung_binh"] == pytest.approx(37 / 3)


def test_tong_hop_thieu_cot_nhom(api, loi, bang_phan_tich):
    with pytest.raises(loi.ThieuCotError):
        api.tong_hop(bang_phan_tich, ["cot_khong_ton_tai"])


def test_tong_hop_nhan_bang_sach_day_du(api, kho_raw):
    sach = api.lam_sach(api.nap_du_lieu(kho_raw))
    ket = api.tong_hop(sach, ["nam", "gioi_tinh"])
    assert len(ket) == 6
    assert ket["nam"].between(2000, 2002).all()


def test_tra_loi_cau_hoi_thuong(api, bang_phan_tich):
    ket = api.tra_loi_cau_hoi(bang_phan_tich)
    assert isinstance(ket, dict)
    assert len(ket) >= 3
    assert ket["chi_y_te_da_quy_ve_gia_co_dinh"] is False
    assert ket["so_nam_tang_cham_nam"] == 1
    assert ket["so_nam_tang_cham_nu"] == 1


def test_tra_loi_cau_hoi_bang_rong(api, loi, bang_phan_tich):
    with pytest.raises(loi.BangRongError):
        api.tra_loi_cau_hoi(bang_phan_tich.iloc[:0])


def test_tra_loi_cau_hoi_cot_toan_thieu(api, loi, bang_phan_tich):
    bang = bang_phan_tich.copy()
    bang["tuoi_tho"] = float("nan")
    with pytest.raises(loi.CotRongError):
        api.tra_loi_cau_hoi(bang)


def test_tinh_thay_doi_khong_noi_qua_nam_thieu(
    cau_hinh_mau, bang_phan_tich
):
    bang = bang_phan_tich.loc[bang_phan_tich["nam"].ne(2001)]
    thay = tao_phan_tich(bang).tinh_thay_doi()
    assert thay["thay_doi_tuoi_tho"].isna().all()


def test_dong_gop_bang_thay_doi_tong_tren_mau_day_du(
    cau_hinh_mau, bang_phan_tich
):
    pt = tao_phan_tich(bang_phan_tich)
    thay = pt.tinh_thay_doi()
    danh_dau = pt.danh_dau_nam_tang_it(thay)
    dong_gop = pt.dong_gop_nhom_benh(danh_dau, [])

    tong_nhom = dong_gop.groupby("gioi_tinh")["dong_gop_nhom_benh"].sum()
    tong_daly = thay.groupby("gioi_tinh")["thay_doi_daly_chuan_hoa"].sum()

    pd.testing.assert_series_equal(
        tong_nhom.sort_index(),
        tong_daly.sort_index(),
        check_names=False,
        check_dtype=False,
        rtol=1e-10,
        atol=1e-10,
    )
    assert tong_nhom["nam"] == pytest.approx(-100)
    assert tong_nhom["nu"] == pytest.approx(-70)


def test_dong_gop_thieu_nhom_mot_nam_dung_cung_tap_nam(
    cau_hinh_mau, bang_phan_tich
):
    bang = bang_phan_tich.copy()
    mat_na = (
        bang["nam"].eq(2002)
        & bang["gioi_tinh"].eq("nam")
        & bang["nhom_benh"].eq("chan_thuong")
    )
    bang.loc[mat_na, "daly_chuan_hoa_tuoi"] = float("nan")

    ket = tinh_dong_gop(bang)
    nam = ket.loc[ket["gioi_tinh"].eq("nam")]
    nu = ket.loc[ket["gioi_tinh"].eq("nu")]

    assert nam["so_nam"].eq(1).all()
    assert nam["dong_gop_nhom_benh"].sum() == pytest.approx(-60)
    assert nam["thay_doi_daly_tong"].eq(-60).all()
    assert nu["so_nam"].eq(2).all()
    assert nu["dong_gop_nhom_benh"].sum() == pytest.approx(-70)


def test_dong_gop_thieu_giua_chuoi_khong_tu_dien(
    cau_hinh_mau, bang_phan_tich
):
    bang = bang_phan_tich.copy()
    mat_na = (
        bang["nam"].eq(2001)
        & bang["gioi_tinh"].eq("nam")
        & bang["nhom_benh"].eq("chan_thuong")
    )
    bang.loc[mat_na, "daly_chuan_hoa_tuoi"] = float("nan")

    ket = tinh_dong_gop(bang)
    nam = ket.loc[ket["gioi_tinh"].eq("nam")]

    assert nam["so_nam"].eq(0).all()
    assert nam["dong_gop_nhom_benh"].isna().all()
    assert nam["ty_le_dong_gop_nhom_benh"].isna().all()


def test_dong_gop_thieu_ca_mot_nhom_khong_gia_tao_tong(
    cau_hinh_mau, bang_phan_tich
):
    bang = bang_phan_tich.loc[
        bang_phan_tich["nhom_benh"].ne("chan_thuong")
    ].copy()

    ket = tinh_dong_gop(bang)
    assert len(ket) == 6
    assert ket["so_nam"].eq(0).all()
    assert ket["dong_gop_nhom_benh"].isna().all()


def test_dong_gop_tong_khong_khop_bao_loi(
    cau_hinh_mau, loi, bang_phan_tich
):
    bang = bang_phan_tich.copy()
    mat_na = (
        bang["nam"].eq(2001)
        & bang["gioi_tinh"].eq("nam")
        & bang["nhom_benh"].eq("truyen_nhiem")
    )
    bang.loc[mat_na, "daly_chuan_hoa_tuoi"] += 1

    with pytest.raises(loi.LoiDuAn, match="khong khop"):
        tinh_dong_gop(bang)


def test_tra_loi_cau_hoi_mau_so_dong_gop_bang_khong(
    api, bang_phan_tich
):
    bang = bang_phan_tich.copy()
    gia_tri_goc = (
        bang.loc[bang["nam"].eq(2000)]
        .set_index(["gioi_tinh", "nhom_benh"])["daly_chuan_hoa_tuoi"]
    )
    bang["daly_chuan_hoa_tuoi"] = [
        gia_tri_goc.loc[(d["gioi_tinh"], d["nhom_benh"])]
        for _, d in bang.iterrows()
    ]

    ket = api.tra_loi_cau_hoi(bang)
    assert ket["nhom_benh_dong_gop_lon_nhat_nam"] is None
    assert ket["nhom_benh_dong_gop_lon_nhat_nu"] is None

def test_he_so_chi_y_te_co_gia_tri_khi_chua_dieu_chinh_gia(api, bang_phan_tich):
    ket = api.tra_loi_cau_hoi(bang_phan_tich)
    assert ket["chi_y_te_da_quy_ve_gia_co_dinh"] is False
    for gioi in ("nam", "nu"):
        khoa = f"he_so_chi_y_te_cong_thuc_{gioi}"
        if khoa in ket:
            assert ket[khoa] is not None