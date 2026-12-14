"""Kiem thu nap_du_lieu, cac bo nap va GhepNguon."""

from importlib import import_module

import pandas as pd
import pytest
from pandas.testing import assert_frame_equal


@pytest.fixture
def nap(cau_hinh_mau):
    """Tra ve mo-dun nap voi cau hinh mau da duoc thiet lap."""
    return import_module("chi_tieu_y_te.nap")


def doc_chuoi(tep):
    """Doc CSV mau, giu nguyen moi o o dang chuoi."""
    return pd.read_csv(tep, dtype=str, keep_default_na=False)


def ghi_de(tep, **cot_moi):
    """Gan lai gia tri cho mot so cot cua CSV mau."""
    doc_chuoi(tep).assign(**cot_moi).to_csv(tep, index=False)


def test_nap_du_lieu_thuong(api, kho_raw):
    """Nap day du cac dong, khong loc truoc pham vi nghien cuu."""
    bang = api.nap_du_lieu(kho_raw)

    assert len(bang) == 37
    assert bang["nguon"].value_counts().to_dict() == {"gbd": 26, "who": 11}
    assert "1990" in set(bang["nam"].astype(str))
    assert "TEST_TEXT" in set(bang["ma_chi_so_who"].dropna())


def test_nap_du_lieu_thieu_tep(api, loi, kho_raw, cau_hinh_mau):
    """Nguon bat buoc khong ton tai phai bao loi."""
    cau_hinh_mau.duong_dan_nguon("who").unlink()

    with pytest.raises(loi.NguonDuLieuError):
        api.nap_du_lieu(kho_raw)


def test_nap_du_lieu_khong_phai_thu_muc(api, loi, kho_raw, cau_hinh_mau):
    """Truyen duong dan toi mot tep thay vi thu muc phai bao loi."""
    with pytest.raises(loi.NguonDuLieuError):
        api.nap_du_lieu(cau_hinh_mau.duong_dan_nguon("gbd"))


def test_nap_du_lieu_tep_khong_co_noi_dung(api, loi, kho_raw, cau_hinh_mau):
    """CSV 0 byte phai bao BangRongError."""
    cau_hinh_mau.duong_dan_nguon("gbd").write_text("", encoding="utf-8")

    with pytest.raises(loi.BangRongError):
        api.nap_du_lieu(kho_raw)


def test_nap_du_lieu_bang_rong(api, loi, kho_raw, cau_hinh_mau):
    """CSV chi co dong tieu de phai bao BangRongError."""
    tep = cau_hinh_mau.duong_dan_nguon("gbd")
    doc_chuoi(tep).iloc[:0].to_csv(tep, index=False)

    with pytest.raises(loi.BangRongError):
        api.nap_du_lieu(kho_raw)


def test_nap_du_lieu_thieu_cot(api, loi, kho_raw, cau_hinh_mau):
    """Thieu cot bat buoc phai bao ThieuCotError."""
    tep = cau_hinh_mau.duong_dan_nguon("gbd")
    doc_chuoi(tep).drop(columns="val").to_csv(tep, index=False)

    with pytest.raises(loi.ThieuCotError) as thong_tin:
        api.nap_du_lieu(kho_raw)

    assert thong_tin.value.cot_thieu == ["gia_tri_gbd"]


@pytest.mark.parametrize("ky_hieu", ["", "   ", "n/a", ". . ."])
def test_nap_du_lieu_cot_toan_thieu(api, loi, kho_raw, cau_hinh_mau, ky_hieu):
    """Cot gia tri GBD toan ky hieu thieu phai bao CotRongError."""
    ghi_de(cau_hinh_mau.duong_dan_nguon("gbd"), val=ky_hieu)

    with pytest.raises(loi.CotRongError) as thong_tin:
        api.nap_du_lieu(kho_raw)

    assert thong_tin.value.cot == ["gia_tri_gbd"]


def test_nap_du_lieu_who_thieu_ca_hai_cot_gia_tri(
    api,
    loi,
    kho_raw,
    cau_hinh_mau,
):
    """WHO khong con gia tri o ca Numeric va Value thi bao loi."""
    ghi_de(cau_hinh_mau.duong_dan_nguon("who"), Numeric="", Value="")

    with pytest.raises(loi.CotRongError):
        api.nap_du_lieu(kho_raw)


def test_nap_du_lieu_who_chi_co_cot_value(api, kho_raw, cau_hinh_mau):
    """Numeric trong nhung Value co gia tri thi van nap duoc."""
    ghi_de(cau_hinh_mau.duong_dan_nguon("who"), Numeric="")

    bang = api.nap_du_lieu(kho_raw)

    assert bang["nguon"].eq("who").sum() == 11


def test_nap_du_lieu_giu_ky_hieu_thieu(api, kho_raw, cau_hinh_mau):
    """Khau nap khong tu doi ky hieu thieu, viec do cua khau lam sach."""
    tep = cau_hinh_mau.duong_dan_nguon("who")
    bang = doc_chuoi(tep)
    bang.loc[0, "Value"] = "n/a"
    bang.to_csv(tep, index=False)

    ket = api.nap_du_lieu(kho_raw)

    assert "n/a" in set(ket["gia_tri_chuoi_who"].dropna())


def test_nap_du_lieu_khong_ghi_tep(api, kho_raw, cau_hinh_mau):
    """Nap khong sua tep nguon va khong tao tep moi."""
    goc = cau_hinh_mau.thu_muc_goc

    def chup():
        """Noi dung moi tep trong kho mau."""
        return {p: p.read_bytes() for p in goc.rglob("*") if p.is_file()}

    truoc = chup()
    api.nap_du_lieu(kho_raw)

    assert chup() == truoc


def test_nap_du_lieu_hai_lan_giong_nhau(api, kho_raw):
    """Hai lan nap cung nguon cho ket qua giong nhau."""
    assert_frame_equal(
        api.nap_du_lieu(kho_raw),
        api.nap_du_lieu(kho_raw),
    )


def test_ghep_noi_doc_va_dem_so_dong(nap, kho_raw):
    """Bang ghep co so dong bang tong so dong cua tung nguon."""
    bo_ghep = nap.GhepNguon.tu_thu_muc(kho_raw)

    bang = bo_ghep.ghep()

    assert bo_ghep.so_dong_theo_nguon == {"gbd": 26, "who": 11}
    assert len(bang) == sum(bo_ghep.so_dong_theo_nguon.values())


def test_ghep_nguon_khong_co_bo_nap(nap, loi):
    """Danh sach bo nap rong phai bao CauHinhError."""
    with pytest.raises(loi.CauHinhError):
        nap.GhepNguon([])


def test_ghep_nguon_bi_lap(nap, loi, kho_raw, cau_hinh_mau):
    """Khai bao mot nguon hai lan phai bao CauHinhError."""
    bo = nap.NapGBDCSV(cau_hinh_mau.duong_dan_nguon("gbd"), cau_hinh_mau)

    with pytest.raises(loi.CauHinhError):
        nap.GhepNguon([bo, bo])


def test_nap_du_lieu_base_khong_tao_truc_tiep(nap, kho_raw):
    """Lop truu tuong khong duoc khoi tao truc tiep."""
    with pytest.raises(TypeError):
        nap.NapDuLieuBase(kho_raw)


def test_repr_cho_biet_lop_va_tep(nap, kho_raw, cau_hinh_mau):
    """__repr__ cua bo nap va bo ghep neu ten lop va ten tep."""
    bo = nap.NapGBDCSV(cau_hinh_mau.duong_dan_nguon("gbd"), cau_hinh_mau)

    assert "NapGBDCSV" in repr(bo)
    assert "gbd.csv" in repr(nap.GhepNguon([bo]))
