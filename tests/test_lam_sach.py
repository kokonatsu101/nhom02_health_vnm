"""Kiem thu lam sach day du va nhan dien trung sau chuan hoa."""

from importlib import import_module

import pandas as pd
import pytest
from pandas.testing import assert_frame_equal


def test_lam_sach_thuong(api, bang_lam_sach):
    """Lam sach bang dai va loai ban sao trung"""
    ket = api.lam_sach(bang_lam_sach)

    assert len(ket) == 4
    assert pd.api.types.is_integer_dtype(ket["nam"])
    assert set(ket["nguon"]) == {"gbd", "who"}


def test_lam_sach_giu_nam_va_nhom_tuoi(api, bang_lam_sach):
    """Giu nam va nhom tuoi ngoai pham vi nghien cuu"""
    ket = api.lam_sach(bang_lam_sach)

    assert {1990, 1995}.issubset(set(ket["nam"]))

    gbd = ket.loc[ket["nguon"].eq("gbd")]
    assert "<5 years" in set(gbd["nhom_tuoi"])
    assert "Number" in set(gbd["loai_chi_so"])


def test_lam_sach_giu_chi_so_dang_chu(api, bang_lam_sach):
    """Khong xoa chi so dang chu chi vi Numeric thieu"""
    ket = api.lam_sach(bang_lam_sach)
    dong = ket.loc[
        ket["ma_chi_so_who"].eq("CHI_SO_KHAC")
    ].iloc[0]

    assert dong["gia_tri_chuoi_who"] == "Yes"
    assert pd.isna(dong["gia_tri_so_who"])


def test_lam_sach_trich_so_tu_value(api, bang_lam_sach):
    """Lay gia tri trung tam tu Value khi Numeric thieu"""
    ket = api.lam_sach(bang_lam_sach)
    dong = ket.loc[
        ket["ma_chi_so_who"].eq("WHOSIS_000001")
    ].iloc[0]

    assert dong["gia_tri_so_who"] == pytest.approx(68.2)


def test_lam_sach_chuan_hoa_danh_muc(api, bang_lam_sach):
    """Chuan hoa gioi tinh va nhom benh theo YAML"""
    ket = api.lam_sach(bang_lam_sach)
    gbd = ket.loc[ket["nguon"].eq("gbd")]

    assert set(gbd["gioi_tinh"]) == {"nam"}
    assert set(gbd["nhom_benh"]) == {"tat_ca"}


def test_lam_sach_khong_sua_dau_vao(api, bang_lam_sach):
    """Bang dau vao khong bi thay doi"""
    truoc = bang_lam_sach.copy(deep=True)

    api.lam_sach(bang_lam_sach)

    assert_frame_equal(truoc, bang_lam_sach)


def test_lam_sach_hai_lan_bang_nhau(api, bang_lam_sach):
    """Hai lan goi tren cung dau vao cho ket qua bang nhau"""
    assert_frame_equal(
        api.lam_sach(bang_lam_sach),
        api.lam_sach(bang_lam_sach),
    )


def test_lam_sach_khong_ghi_tep(
    api,
    bang_lam_sach,
    tmp_path,
    monkeypatch,
):
    """Khong xuat CSV va khong tao tep trong thu muc lam viec"""
    def cam_ghi(*args, **kwargs):
        pytest.fail("lam_sach khong duoc ghi CSV")

    noi_chay = tmp_path / "noi_chay"
    noi_chay.mkdir()

    monkeypatch.chdir(noi_chay)
    monkeypatch.setattr(pd.DataFrame, "to_csv", cam_ghi)

    api.lam_sach(bang_lam_sach)

    assert list(noi_chay.iterdir()) == []

def test_lam_sach_bang_rong(api, loi, bang_lam_sach):
    """Bang rong phai bao BangRongError"""
    with pytest.raises(loi.BangRongError):
        api.lam_sach(bang_lam_sach.iloc[:0])


def test_lam_sach_thieu_cot(api, loi, bang_lam_sach):
    """Thieu cot nguon phai bao ThieuCotError"""
    with pytest.raises(loi.ThieuCotError):
        api.lam_sach(bang_lam_sach.drop(columns="nguon"))


def test_lam_sach_cot_nam_toan_thieu(api, loi, bang_lam_sach):
    """Cot nam toan thieu phai bao CotRongError"""
    bang = bang_lam_sach.copy()
    bang["nam"] = pd.NA

    with pytest.raises(loi.CotRongError):
        api.lam_sach(bang)