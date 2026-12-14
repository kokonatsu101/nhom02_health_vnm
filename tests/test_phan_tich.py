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


def test_phan_tich_khong_sua_dau_vao(
    cau_hinh_mau,
    bang_phan_tich,
):
    """Khoi tao va tinh thay doi khong sua bang goc."""
    truoc = bang_phan_tich.copy(deep=True)

    pt = tao_phan_tich(bang_phan_tich)
    pt.tinh_thay_doi()

    pd.testing.assert_frame_equal(truoc, bang_phan_tich)


def test_chi_tieu_chung_khac_nhau_giua_hai_gioi_bao_loi(
    cau_hinh_mau,
    loi,
    bang_phan_tich,
):
    """Mot nam khong duoc co hai gia tri chi toan quoc."""
    bang = bang_phan_tich.copy()
    mat_na = bang["nam"].eq(2001) & bang["gioi_tinh"].eq("nu")
    bang.loc[mat_na, "chi_y_te_cong_binh_quan_usd"] += 1

    with pytest.raises(loi.LoiDuAn, match="khong nhat quan"):
        tao_phan_tich(bang)


def test_tuoi_tho_khac_nhau_giua_nhom_benh_bao_loi(
    cau_hinh_mau,
    loi,
    bang_phan_tich,
):
    """Tuoi tho cua mot nam-gioi khong phu thuoc nhom benh."""
    bang = bang_phan_tich.copy()
    bang.loc[bang.index[0], "tuoi_tho"] += 1

    with pytest.raises(loi.LoiDuAn, match="khong nhat quan"):
        tao_phan_tich(bang)


def test_bang_nghien_cuu_trung_khoa_bao_loi(
    cau_hinh_mau,
    loi,
    bang_phan_tich,
):
    """Bang nghien cuu phai duy nhat theo nam-gioi-nhom benh."""
    bang = pd.concat(
        [bang_phan_tich, bang_phan_tich.iloc[[0]]],
        ignore_index=True,
    )

    with pytest.raises(loi.LoiDuAn):
        tao_phan_tich(bang)


def test_tinh_thay_doi_mot_dong_moi_nam_gioi(
    cau_hinh_mau,
    bang_phan_tich,
):
    """Khong tao nhieu diem tuoi tho do lap theo nhom benh."""
    thay = tao_phan_tich(bang_phan_tich).tinh_thay_doi()

    assert len(thay) == 6
    assert not thay.duplicated(["nam", "gioi_tinh"]).any()


def test_nam_dau_khong_bi_dien_thay_doi_bang_khong(
    cau_hinh_mau,
    bang_phan_tich,
):
    """Khong co nam nen thi thay doi nam dau phai la thieu."""
    thay = tao_phan_tich(bang_phan_tich).tinh_thay_doi()
    dau = thay.loc[thay["nam"].eq(2000)]

    assert dau["thay_doi_tuoi_tho"].isna().all()
    assert dau["thay_doi_daly_chuan_hoa"].isna().all()
    assert dau["thay_doi_chi_y_te_cong_phan_tich"].isna().all()


def test_ty_le_tang_chi_y_te_tinh_dung(
    cau_hinh_mau,
    bang_phan_tich,
):
    """10 -> 12 -> 15 tuong ung ty le 0.2 va 0.25."""
    thay = tao_phan_tich(bang_phan_tich).tinh_thay_doi()
    cot = "ty_le_thay_doi_chi_y_te_cong_phan_tich"

    assert thay.loc[thay["nam"].eq(2001), cot].tolist() == pytest.approx(
        [0.2, 0.2]
    )
    assert thay.loc[thay["nam"].eq(2002), cot].tolist() == pytest.approx(
        [0.25, 0.25]
    )


def test_so_sanh_khong_dem_nam_thieu_daly(
    cau_hinh_mau,
    bang_phan_tich,
):
    """Mau so ty le dong thoi chi tinh nam du du lieu doi chieu."""
    pt = tao_phan_tich(bang_phan_tich)
    dau = pt.danh_dau_nam_tang_it(pt.tinh_thay_doi())

    chon = dau["tang_cham_du_chi_tang"]
    assert chon.any()
    dau.loc[chon, "thay_doi_daly_chuan_hoa"] = float("nan")

    ket = pt.so_sanh_ganh_nang(dau)

    assert ket["so_nam_tang_cham"].eq(0).all()
    assert ket["ty_le_dong_thoi"].isna().all()


def test_dong_gop_loc_nam_van_giu_nam_nen(
    cau_hinh_mau,
    bang_phan_tich,
):
    """Truyen nam duoc chon khong lam mat du lieu nam truoc."""
    pt = tao_phan_tich(bang_phan_tich)
    dau = pt.danh_dau_nam_tang_it(pt.tinh_thay_doi())
    chon = dau.loc[dau["tang_cham_du_chi_tang"]].copy()

    assert not chon.empty
    ket = pt.dong_gop_nhom_benh(chon, ["nam"])

    khoa = ["gioi_tinh", "nam"]
    assert set(ket[khoa].itertuples(index=False, name=None)) == set(
        chon[khoa].itertuples(index=False, name=None)
    )
    assert ket["so_nam"].eq(1).all()
    assert ket["dong_gop_nhom_benh"].notna().all()


def test_he_so_chi_y_te_co_khoa_va_dung_gia_tri(
    api,
    bang_phan_tich,
):
    """Kiem tra khoa bat buoc va he so cuoi/dau, khong bo qua khoa thieu.

    Ten khoa hien tai co hau to 'thuc' de tuong thich code cu.
    Khi dieu_chinh_gia=False, gia tri nay duoc tinh tu chi gia hien hanh.
    """
    ket = api.tra_loi_cau_hoi(bang_phan_tich)

    assert ket["chi_y_te_da_quy_ve_gia_co_dinh"] is False
    assert ket["co_so_gia_chi_y_te"] == "gia_hien_hanh"

    for gioi in ("nam", "nu"):
        khoa = f"he_so_chi_y_te_cong_thuc_{gioi}"
        assert khoa in ket
        assert ket[khoa] == pytest.approx(1.5)


def test_tham_so_phan_tich_phan_vi_ngoai_khoang(cau_hinh_mau, loi):
    """Phan vi bang 1 phai bao CauHinhError ngay khi tao tham so."""
    import dataclasses

    mod = import_module("chi_tieu_y_te.phan_tich")
    ts = mod.ThamSoPhanTich.tu_cau_hinh(cau_hinh_mau)

    with pytest.raises(loi.CauHinhError):
        dataclasses.replace(ts, phan_vi_nguong=1.0)