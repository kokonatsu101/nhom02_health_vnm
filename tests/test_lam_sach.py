"""Kiem thu lam sach day du va nhan dien trung sau chuan hoa."""

from importlib import import_module

import pandas as pd
import pytest
from pandas.testing import assert_frame_equal


def test_lam_sach_thuong(api, bang_lam_sach):
    """Lam sach bang dai va loai ban sao trung."""
    ket = api.lam_sach(bang_lam_sach)

    assert len(ket) == 4
    assert pd.api.types.is_integer_dtype(ket["nam"])
    assert set(ket["nguon"]) == {"gbd", "who"}


def test_lam_sach_giu_nam_va_nhom_tuoi(api, bang_lam_sach):
    """Giu du lieu ngoai pham vi nghien cuu."""
    ket = api.lam_sach(bang_lam_sach)

    assert {1990, 1995}.issubset(set(ket["nam"]))
    gbd = ket.loc[ket["nguon"].eq("gbd")]
    assert "<5 years" in set(gbd["nhom_tuoi"])
    assert "Number" in set(gbd["loai_chi_so"])


def test_lam_sach_giu_chi_so_dang_chu(api, bang_lam_sach):
    """Khong xoa chi so dang chu chi vi Numeric thieu."""
    ket = api.lam_sach(bang_lam_sach)
    dong = ket.loc[
        ket["ma_chi_so_who"].eq("CHI_SO_KHAC")
    ].iloc[0]

    assert dong["gia_tri_chuoi_who"] == "Yes"
    assert pd.isna(dong["gia_tri_so_who"])


def test_lam_sach_gach_dai_la_thieu(api, bang_lam_sach):
    """Dau gach dai trong Value duoc coi la thieu theo cau hinh."""
    them = bang_lam_sach.iloc[[3]].copy()
    them["nam"] = "1996"
    them["gia_tri_chuoi_who"] = "—"

    truoc = pd.concat([bang_lam_sach, them], ignore_index=True)
    sau = api.lam_sach(truoc)
    dong = sau.loc[
        sau["ma_chi_so_who"].eq("CHI_SO_KHAC") & sau["nam"].eq(1996)
    ].iloc[0]

    assert pd.isna(dong["gia_tri_chuoi_who"])
    assert pd.isna(dong["gia_tri_so_who"])


def test_lam_sach_rut_gon_khoang_trang_ten_chi_so(api, bang_lam_sach):
    """Rut gon khoang trang thua trong ten chi tieu WHO va dem vao thong ke."""
    truoc = bang_lam_sach.copy()
    truoc["ten_chi_so_who"] = pd.Series(pd.NA, index=truoc.index, dtype="string")
    truoc.loc[truoc["nguon"].eq("who"), "ten_chi_so_who"] = "Life  expectancy   at birth"

    sau = api.lam_sach(truoc)
    ten = sau.loc[sau["nguon"].eq("who"), "ten_chi_so_who"]
    assert ten.eq("Life expectancy at birth").all()

    goc = api.thong_ke_lam_sach(bang_lam_sach, api.lam_sach(bang_lam_sach))
    moi = api.thong_ke_lam_sach(truoc, sau)
    assert moi["danh_muc_chuan_hoa"] == goc["danh_muc_chuan_hoa"] + 2


def test_lam_sach_trich_so_tu_value(api, bang_lam_sach):
    """Lay gia tri trung tam tu Value khi Numeric thieu."""
    ket = api.lam_sach(bang_lam_sach)
    dong = ket.loc[
        ket["ma_chi_so_who"].eq("WHOSIS_000001")
    ].iloc[0]

    assert dong["gia_tri_so_who"] == pytest.approx(68.2)


def test_lam_sach_chuan_hoa_danh_muc(api, bang_lam_sach):
    """Chuan hoa gioi tinh va nhom benh theo YAML."""
    ket = api.lam_sach(bang_lam_sach)
    gbd = ket.loc[ket["nguon"].eq("gbd")]

    assert set(gbd["gioi_tinh"]) == {"nam"}
    assert set(gbd["nhom_benh"]) == {"tat_ca"}


def test_lam_sach_khong_sua_dau_vao(api, bang_lam_sach):
    """Bang dau vao khong bi thay doi."""
    truoc = bang_lam_sach.copy(deep=True)
    api.lam_sach(bang_lam_sach)
    assert_frame_equal(truoc, bang_lam_sach)


def test_lam_sach_hai_lan_bang_nhau(api, bang_lam_sach):
    """Hai lan goi tren cung dau vao cho ket qua bang nhau."""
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
    """Ham lam sach khong ghi CSV hoac tao tep trong thu muc chay."""
    def cam_ghi(*args, **kwargs):
        pytest.fail("lam_sach khong duoc ghi CSV")

    noi_chay = tmp_path / "noi_chay"
    noi_chay.mkdir()
    monkeypatch.chdir(noi_chay)
    monkeypatch.setattr(pd.DataFrame, "to_csv", cam_ghi)

    api.lam_sach(bang_lam_sach)
    assert list(noi_chay.iterdir()) == []


def test_lam_sach_bang_rong(api, loi, bang_lam_sach):
    """Bang rong phai bao BangRongError."""
    with pytest.raises(loi.BangRongError):
        api.lam_sach(bang_lam_sach.iloc[:0])


def test_lam_sach_thieu_cot(api, loi, bang_lam_sach):
    """Thieu cot nguon phai bao ThieuCotError."""
    with pytest.raises(loi.ThieuCotError):
        api.lam_sach(bang_lam_sach.drop(columns="nguon"))


def test_lam_sach_cot_nam_toan_thieu(api, loi, bang_lam_sach):
    """Cot nam toan thieu phai bao CotRongError."""
    bang = bang_lam_sach.copy()
    bang["nam"] = pd.NA

    with pytest.raises(loi.CotRongError):
        api.lam_sach(bang)


def test_lam_sach_nguon_khong_hop_le(api, loi, bang_lam_sach):
    """Nguon khong duoc ho tro phai bao loi."""
    bang = bang_lam_sach.copy()
    bang.loc[bang.index[0], "nguon"] = "nguon_khong_co"

    with pytest.raises(loi.LoiDuAn):
        api.lam_sach(bang)


def test_thong_ke_lam_sach_dung_bon_khoa(api, bang_lam_sach):
    """Thong ke co dung bon khoa va so nguyen khong am."""
    sau = api.lam_sach(bang_lam_sach)
    ket = api.thong_ke_lam_sach(bang_lam_sach, sau)

    assert set(ket) == {
        "gia_tri_thieu",
        "ban_ghi_trung",
        "kieu_sai",
        "danh_muc_chuan_hoa",
    }
    assert all(type(x) is int and x >= 0 for x in ket.values())


def test_thong_ke_lam_sach_bat_bien_tep_mau(api, bang_lam_sach):
    """Giu dap an tinh tay cua tep mau, khong tu sua de test qua."""
    sau = api.lam_sach(bang_lam_sach)

    assert api.thong_ke_lam_sach(bang_lam_sach, sau) == {
        "gia_tri_thieu": 1,
        "ban_ghi_trung": 1,
        "kieu_sai": 0,
        "danh_muc_chuan_hoa": 5,
    }


def test_thong_ke_lam_sach_bang_truoc_rong(
    api,
    loi,
    bang_lam_sach,
):
    """Thong ke bang truoc rong phai bao loi."""
    rong = bang_lam_sach.iloc[:0]

    with pytest.raises(loi.BangRongError):
        api.thong_ke_lam_sach(rong, rong)


def test_thong_ke_lam_sach_sau_khong_khop(
    api,
    loi,
    bang_lam_sach,
):
    """Khong tra thong ke cho bang sau bi cat bot."""
    sau = api.lam_sach(bang_lam_sach)

    with pytest.raises(loi.LoiDuAn):
        api.thong_ke_lam_sach(bang_lam_sach, sau.head(1))


def test_lam_sach_trung_khac_hoa_thuong(api, bang_lam_sach):
    """Nhan dien ban sao khac cach viet cac danh muc duoc phep."""
    them = bang_lam_sach.iloc[[0]].copy()
    them["gioi_tinh"] = "male"
    them["nhom_benh"] = "ALL CAUSES"
    them["nhom_tuoi"] = "<5 YEARS"

    truoc = pd.concat([bang_lam_sach, them], ignore_index=True)
    sau = api.lam_sach(truoc)

    assert len(sau) == 4
    assert api.thong_ke_lam_sach(truoc, sau)["ban_ghi_trung"] == 2


def test_lam_sach_khac_nam_khong_la_trung(api, bang_lam_sach):
    """Khong xoa nham quan sat khac nam."""
    them = bang_lam_sach.iloc[[0]].copy()
    them["nam"] = "1991"
    them["gioi_tinh"] = "male"
    them["nhom_benh"] = "ALL CAUSES"

    truoc = pd.concat([bang_lam_sach, them], ignore_index=True)
    sau = api.lam_sach(truoc)

    assert len(sau) == 5
    assert 1991 in set(sau["nam"])


def test_lam_sach_khac_gia_tri_khong_la_trung(api, bang_lam_sach):
    """Khong xoa nham ban ghi khac gia tri do luong."""
    them = bang_lam_sach.iloc[[0]].copy()
    them["gia_tri_gbd"] = "999"
    them["gioi_tinh"] = "male"

    truoc = pd.concat([bang_lam_sach, them], ignore_index=True)
    sau = api.lam_sach(truoc)

    assert len(sau) == 5
    assert 999.0 in sau.loc[
        sau["nguon"].eq("gbd"),
        "gia_tri_gbd",
    ].tolist()


def test_khong_casefold_ma_chi_so_who(api, bang_lam_sach):
    """Ma chi so la dinh danh, khong tu xem khac hoa thuong la trung."""
    mau = bang_lam_sach.loc[
        bang_lam_sach["nguon"].eq("who")
    ].iloc[[0]].copy()

    a = mau.copy()
    b = mau.copy()
    a["ma_chi_so_who"] = "Test_Code"
    b["ma_chi_so_who"] = "test_code"

    ket = api.lam_sach(pd.concat([a, b], ignore_index=True))

    assert len(ket) == 2
    assert set(ket["ma_chi_so_who"]) == {"Test_Code", "test_code"}


def test_khong_casefold_url(api, bang_lam_sach):
    """Khong gop hai URL co duong dan khac hoa thuong."""
    mau = bang_lam_sach.loc[
        bang_lam_sach["nguon"].eq("who")
    ].iloc[[0]].copy()

    a = mau.copy()
    b = mau.copy()
    a["duong_dan_chi_so"] = "https://example.org/Data/ABC"
    b["duong_dan_chi_so"] = "https://example.org/data/abc"

    ket = api.lam_sach(pd.concat([a, b], ignore_index=True))

    assert len(ket) == 2
    assert set(ket["duong_dan_chi_so"]) == {
        "https://example.org/Data/ABC",
        "https://example.org/data/abc",
    }


def test_lam_sach_nguon_khong_tao_truc_tiep(cau_hinh_mau):
    """Lop truu tuong khong duoc tao doi tuong truc tiep."""
    module = import_module("chi_tieu_y_te.lam_sach")

    with pytest.raises(TypeError):
        module.LamSachNguon(cau_hinh_mau)


def test_lam_sach_nguon_hai_lop_ke_thua(
    cau_hinh_mau,
    bang_lam_sach,
):
    """Hai lop con dung chung ap_dung va khong sua dau vao."""
    module = import_module("chi_tieu_y_te.lam_sach")

    for lop, ten in (
        (module.LamSachGBD, "gbd"),
        (module.LamSachWHO, "who"),
    ):
        assert issubclass(lop, module.LamSachNguon)
        assert lop.ap_dung is module.LamSachNguon.ap_dung

        bo = lop(cau_hinh_mau)
        assert isinstance(bo, module.LamSachNguon)
        assert bo.TEN_NGUON == ten

        nhom = bang_lam_sach.loc[bang_lam_sach["nguon"].eq(ten)]
        truoc = nhom.copy(deep=True)
        ket = bo.ap_dung(nhom)

        assert_frame_equal(truoc, nhom)
        assert ket.index.equals(nhom.index)
        assert isinstance(bo.kieu_sai, int)
        assert isinstance(bo.danh_muc_chuan_hoa, int)


def test_thong_ke_lam_sach_dem_kieu_sai(api, bang_lam_sach):
    """Mot o gia tri GBD khong doc duoc thanh so tinh la mot o kieu sai."""
    them = bang_lam_sach.loc[bang_lam_sach["nguon"].eq("gbd")].iloc[[0]].copy()
    them["nam"] = "2010"
    them["gia_tri_gbd"] = "abc"
    bang = pd.concat([bang_lam_sach, them], ignore_index=True)

    sau = api.lam_sach(bang)
    ket = api.thong_ke_lam_sach(bang, sau)

    assert ket["kieu_sai"] == 1
