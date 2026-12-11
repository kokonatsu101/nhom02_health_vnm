"""Kiem thu cho bieu_do.py: VeBieuDo va ve_bieu_do."""
from dataclasses import replace

import pandas as pd
import pytest
from matplotlib.figure import Figure
from PIL import Image

from chi_tieu_y_te.lop_co_so import BangRongError, CauHinhError, CotRongError, ThieuCotError
from chi_tieu_y_te.bieu_do import TEN_TEP_HINH, VeBieuDo, ve_bieu_do
from chi_tieu_y_te.phan_tich import PhanTichChiYTe, ThamSoPhanTich


@pytest.fixture
def tham_so() -> ThamSoPhanTich:
    return ThamSoPhanTich(
        cot_nam="nam", cot_gioi_tinh="gioi_tinh", cot_nhom_benh="nhom_benh",
        cot_tuoi_tho="tuoi_tho", cot_chi_cong="chi_y_te_cong_binh_quan_usd",
        cot_daly="daly_chuan_hoa_tuoi", cot_chi_so_gia=None, nam_goc_gia=None,
        nhom_benh_tong="tat_ca", gioi_tinh=("nam", "nu"), nam_loai_tru=(),
        cac_giai_doan=((2000, 2001), (2002, 2003)),
        phan_vi_tang_it=0.5, phan_vi_giam_it=0.5,
        sai_so_mau_so=1e-9, so_chu_so_lam_tron=4, don_vi_chi="Chi (US$)",
        don_vi_daly="DALY", dpi_hinh=150)


@pytest.fixture
def bang_mau() -> pd.DataFrame:
    """4 nam x 2 gioi tinh x (2 nhom benh + dong tong)."""
    dong = []
    for gioi, lech in (("nam", 0.0), ("nu", 5.0)):
        for i, nam in enumerate(range(2000, 2004)):
            a, b = 100.0 - 2 * i, 50.0 - 3 * i
            for nhom, gia_tri in (("truyen_nhiem", a), ("khong_lay", b), ("tat_ca", a + b)):
                dong.append({"nam": nam, "gioi_tinh": gioi, "nhom_benh": nhom,
                             "tuoi_tho": 70.0 + lech + 0.5 * i * (1 + i % 2),
                             "chi_y_te_cong_binh_quan_usd": 10.0 + 3 * i,
                             "daly_chuan_hoa_tuoi": gia_tri})
    return pd.DataFrame(dong)


@pytest.fixture
def ve(bang_mau, tham_so) -> VeBieuDo:
    return VeBieuDo(PhanTichChiYTe(bang_mau, tham_so))


def _bang(ve):
    pt = ve._phan_tich
    thay_doi = pt.tinh_thay_doi()
    return thay_doi, pt.danh_dau_nam_tang_it(thay_doi)


def test_ve_tuoi_tho_co_nhan_truc_va_chu_giai(ve):
    thay_doi, _ = _bang(ve)
    hinh = ve.ve_tuoi_tho(thay_doi)
    truc = hinh.axes[0]
    assert isinstance(hinh, Figure)
    assert truc.get_xlabel() == "Năm"
    assert "năm" in truc.get_ylabel()
    assert truc.get_legend() is not None
    assert len(truc.lines) == 2  # nam va nu


def test_ve_chi_y_te_dung_don_vi_tu_cau_hinh(ve):
    thay_doi, _ = _bang(ve)
    truc = ve.ve_chi_y_te(thay_doi).axes[0]
    assert truc.get_ylabel() == "Chi (US$)"
    assert truc.get_ylim()[0] == 0


def test_ve_nam_tang_cham_mot_khung_moi_gioi(ve):
    _, bang = _bang(ve)
    hinh = ve.ve_nam_tang_cham(bang)
    assert len(hinh.axes) == 2
    assert all(truc.get_legend() is not None for truc in hinh.axes)


def test_ve_dong_gop_co_chu_giai_theo_nhom_benh(ve):
    _, bang = _bang(ve)
    dong_gop = ve._phan_tich.dong_gop_nhom_benh(bang, ["giai_doan"])
    hinh = ve.ve_dong_gop(dong_gop)
    nhan = [t.get_text() for t in hinh.legends[0].get_texts()]
    assert len(nhan) == 2
    assert "Không lây nhiễm" in nhan


def test_ve_tat_ca_luu_bon_tep_png_dung_dpi(ve, tmp_path):
    thu_muc = tmp_path / "ket_qua" / "hinh"
    duong_dan = ve.ve_tat_ca(thu_muc)
    assert [p.name for p in duong_dan] == list(TEN_TEP_HINH)
    assert sorted(p.name for p in thu_muc.iterdir()) == sorted(TEN_TEP_HINH)
    for tep in duong_dan:
        with Image.open(tep) as anh:
            assert anh.format == "PNG"
            assert anh.info["dpi"][0] >= 149.9


def test_ve_tat_ca_khi_khong_co_nam_nao_duoc_danh_dau(bang_mau, tham_so, tmp_path):
    df = bang_mau.assign(chi_y_te_cong_binh_quan_usd=10.0)  # chi khong tang
    duong_dan = VeBieuDo(PhanTichChiYTe(df, tham_so)).ve_tat_ca(tmp_path)
    assert all(p.exists() for p in duong_dan)


def test_ve_bieu_do_ham_vo_tra_ve_bon_duong_dan(bang_mau, tmp_path):
    duong_dan = ve_bieu_do(bang_mau, tmp_path)
    assert len(duong_dan) == 4
    assert all(p.parent == tmp_path and p.stat().st_size > 0 for p in duong_dan)


def test_ve_bieu_do_bang_rong(bang_mau, tmp_path):
    with pytest.raises(BangRongError):
        ve_bieu_do(bang_mau.iloc[0:0], tmp_path)
    assert list(tmp_path.iterdir()) == []


def test_ve_bieu_do_thieu_cot_bat_buoc(bang_mau, tmp_path):
    with pytest.raises(ThieuCotError):
        ve_bieu_do(bang_mau.drop(columns="nhom_benh"), tmp_path)


def test_ve_bieu_do_cot_toan_thieu(bang_mau, tmp_path):
    with pytest.raises(CotRongError):
        ve_bieu_do(bang_mau.assign(tuoi_tho=float("nan")), tmp_path)


def test_ve_bieu_do_dpi_qua_thap_bao_loi(bang_mau, tham_so):
    with pytest.raises(CauHinhError):
        VeBieuDo(PhanTichChiYTe(bang_mau, replace(tham_so, dpi_hinh=72)))
