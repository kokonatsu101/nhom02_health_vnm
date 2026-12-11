"""Kiem thu cho phan_tich.py: PhanTichChiYTe, tong_hop va tra_loi_cau_hoi."""
from dataclasses import replace
 
import pandas as pd
import pytest
 
from chi_tieu_y_te.cau_hinh import CauHinh
from chi_tieu_y_te.lop_co_so import BangRongError, CotRongError, LoiDuAn, ThieuCotError
from chi_tieu_y_te.phan_tich import PhanTichChiYTe, ThamSoPhanTich, tong_hop, tra_loi_cau_hoi
 
 
@pytest.fixture
def tham_so() -> ThamSoPhanTich:
    return ThamSoPhanTich(
        cot_nam="nam", cot_gioi_tinh="gioi_tinh", cot_nhom_benh="nhom_benh",
        cot_tuoi_tho="tuoi_tho", cot_chi_cong="chi_y_te_cong_binh_quan_usd",
        cot_daly="daly_chuan_hoa_tuoi", cot_chi_so_gia=None, nam_goc_gia=None,
        nhom_benh_tong="tat_ca", gioi_tinh=("nam",), nam_loai_tru=(),
        cac_giai_doan=((2000, 2001), (2002, 2003)),
        phan_vi_tang_it=0.5, phan_vi_giam_it=0.5,
        sai_so_mau_so=1e-9, so_chu_so_lam_tron=4, don_vi_chi="US$", don_vi_daly="DALY",
        dpi_hinh=150)
 
 
@pytest.fixture
def bang_mau() -> pd.DataFrame:
    """4 nam x 1 gioi tinh x 2 nhom benh + dong tong; dap so tinh tay trong cac test.
 
    Thay doi tuoi tho: 0,5; 1,0; 0,5. Muc giam DALY tong: 3; 10; 2. Chi tang moi nam.
    """
    tuoi_tho = {2000: 70.0, 2001: 70.5, 2002: 71.5, 2003: 72.0}
    chi = {2000: 10.0, 2001: 12.0, 2002: 15.0, 2003: 20.0}
    a = {2000: 100.0, 2001: 98.0, 2002: 97.0, 2003: 96.0}
    b = {2000: 50.0, 2001: 49.0, 2002: 40.0, 2003: 39.0}
    dong = []
    for nam in tuoi_tho:
        for nhom, gia_tri in (("truyen_nhiem", a[nam]), ("khong_lay", b[nam]),
                              ("tat_ca", a[nam] + b[nam])):
            dong.append({"nam": nam, "gioi_tinh": "nam", "nhom_benh": nhom,
                         "tuoi_tho": tuoi_tho[nam], "chi_y_te_cong_binh_quan_usd": chi[nam],
                         "daly_chuan_hoa_tuoi": gia_tri})
    return pd.DataFrame(dong)
 
 
# ---- tong_hop
def test_tong_hop_theo_nhom_benh_thuong(bang_mau, tham_so):
    kq = PhanTichChiYTe(bang_mau, tham_so).tong_hop(["nhom_benh"])
    dong = kq[kq["nhom_benh"] == "truyen_nhiem"].iloc[0]
    assert dong["so_dong"] == 4
    assert dong["daly_chuan_hoa_tuoi_trung_binh"] == pytest.approx(97.75)
 
 
def test_tong_hop_cot_nhom_khong_ton_tai(bang_mau, tham_so):
    with pytest.raises(ThieuCotError):
        PhanTichChiYTe(bang_mau, tham_so).tong_hop(["khong_co_cot_nay"])
 
 
def test_tong_hop_ham_vo_theo_gioi_tinh(bang_mau):
    assert tong_hop(bang_mau, ["gioi_tinh"])["so_dong"].iloc[0] == 12
 
 
# ---- P1, P2: thay doi lien nam
def test_thay_doi_tinh_tay(bang_mau, tham_so):
    kq = PhanTichChiYTe(bang_mau, tham_so).tinh_thay_doi().set_index("nam")
    assert kq["thay_doi_tuoi_tho"].tolist()[1:] == pytest.approx([0.5, 1.0, 0.5])
    assert kq["thay_doi_chi_y_te_cong_thuc"].tolist()[1:] == pytest.approx([2.0, 3.0, 5.0])
    assert kq.loc[2001, "ty_le_thay_doi_chi_y_te_cong_thuc"] == pytest.approx(0.2)
    assert kq.loc[2003, "thay_doi_daly_chuan_hoa"] == pytest.approx(-2.0)
 
 
def test_thay_doi_bo_qua_nam_khong_lien_tiep(bang_mau, tham_so):
    bo = bang_mau[bang_mau["nam"] != 2001]
    kq = PhanTichChiYTe(bo, tham_so).tinh_thay_doi()
    assert pd.isna(kq.loc[kq["nam"] == 2002, "thay_doi_tuoi_tho"]).all()
    assert kq.loc[kq["nam"] == 2003, "thay_doi_daly_chuan_hoa"].iloc[0] == pytest.approx(-2.0)
 
 
def test_thay_doi_loai_tru_nam_theo_cau_hinh(bang_mau, tham_so):
    kq = PhanTichChiYTe(bang_mau, replace(tham_so, nam_loai_tru=(2002,))).tinh_thay_doi()
    assert 2002 not in kq["nam"].tolist()
    assert pd.isna(kq.loc[kq["nam"] == 2003, "thay_doi_tuoi_tho"]).all()
 
 
def test_chi_y_te_cong_thuc_quy_ve_gia_nam_goc(bang_mau, tham_so):
    df = bang_mau.assign(chi_so_gia=100.0 * (1 + bang_mau["nam"] - 2000))
    ts = replace(tham_so, cot_chi_so_gia="chi_so_gia", nam_goc_gia=2000)
    kq = PhanTichChiYTe(df, ts).tinh_thay_doi()
    assert kq.loc[kq["nam"] == 2001, "chi_y_te_cong_thuc"].iloc[0] == pytest.approx(6.0)
 
 
# ---- P3, P4: nam tang cham, dong thoi
def test_danh_dau_nam_tang_cham_va_co_dong_thoi(bang_mau, tham_so):
    p = PhanTichChiYTe(bang_mau, tham_so)
    bang = p.danh_dau_nam_tang_it(p.tinh_thay_doi())
    # Tuoi tho tang 0,5; 1,0; 0,5 -> phan vi 50% = 0,5. Muc giam DALY 3; 10; 2 -> nguong 3.
    assert bang.loc[bang["tuoi_tho_tang_it"], "nam"].tolist() == [2001, 2003]
    assert bang.loc[bang["tang_cham_du_chi_tang"], "nam"].tolist() == [2001, 2003]
    assert bang.loc[bang["daly_giam_it"], "nam"].tolist() == [2001, 2003]
    assert bang.loc[bang["co_dong_thoi"], "nam"].tolist() == [2001, 2003]
 
 
def test_tang_cham_khong_co_khi_chi_khong_tang(bang_mau, tham_so):
    p = PhanTichChiYTe(bang_mau.assign(chi_y_te_cong_binh_quan_usd=10.0), tham_so)
    bang = p.danh_dau_nam_tang_it(p.tinh_thay_doi())
    assert bang["tuoi_tho_tang_it"].any()
    assert not bang["tang_cham_du_chi_tang"].any()
    assert pd.isna(p.so_sanh_ganh_nang(bang).loc[0, "ty_le_dong_thoi"])
 
 
def test_so_sanh_ganh_nang_ty_le_dong_thoi(bang_mau, tham_so):
    p = PhanTichChiYTe(bang_mau, tham_so)
    kq = p.so_sanh_ganh_nang(p.danh_dau_nam_tang_it(p.tinh_thay_doi())).iloc[0]
    assert kq["so_nam_tang_cham"] == 2
    assert kq["so_nam_co_dong_thoi"] == 2
    assert kq["ty_le_dong_thoi"] == pytest.approx(1.0)
    assert kq["ty_le_daly_giam_it_nam_con_lai"] == pytest.approx(0.0)
 
 
# ---- P5: dong gop nhom benh
def test_dong_gop_nhom_benh_tinh_tay(bang_mau, tham_so):
    p = PhanTichChiYTe(bang_mau, tham_so)
    dg = p.dong_gop_nhom_benh(p.danh_dau_nam_tang_it(p.tinh_thay_doi()), ["tuoi_tho_tang_it"])
    tap = dg[dg["tuoi_tho_tang_it"]].set_index("nhom_benh")
    # nam 2001: -2 va -1; nam 2003: -1 va -1 => -3 va -2, tong -5
    assert tap.loc["truyen_nhiem", "dong_gop_nhom_benh"] == pytest.approx(-3.0)
    assert tap.loc["truyen_nhiem", "ty_le_dong_gop_nhom_benh"] == pytest.approx(0.6)
 
 
def test_dong_gop_nhom_benh_bat_bien_tong_bang_thay_doi_daly(bang_mau, tham_so):
    """Bat bien: tong dong gop cac nhom benh bang thay doi DALY tat ca theo giai doan."""
    p = PhanTichChiYTe(bang_mau, tham_so)
    bang = p.danh_dau_nam_tang_it(p.tinh_thay_doi())
    dg = p.dong_gop_nhom_benh(bang, ["giai_doan"])
    tong_nhom = dg.groupby("giai_doan")["dong_gop_nhom_benh"].sum()
    tong_that = bang.dropna(subset=["giai_doan", "thay_doi_daly_chuan_hoa"]).groupby(
        "giai_doan")["thay_doi_daly_chuan_hoa"].sum()
    pd.testing.assert_series_equal(tong_nhom, tong_that, check_names=False)
    assert dg.groupby("giai_doan")["ty_le_dong_gop_nhom_benh"].sum().tolist() == pytest.approx(
        [1.0, 1.0])
 
 
def test_dong_gop_nhom_benh_cot_chia_khong_ton_tai(bang_mau, tham_so):
    p = PhanTichChiYTe(bang_mau, tham_so)
    bang = p.danh_dau_nam_tang_it(p.tinh_thay_doi())
    with pytest.raises(ThieuCotError):
        p.dong_gop_nhom_benh(bang, ["cot_la"])
 
 
# ---- P6: tra_loi_cau_hoi va ca bien
def test_tra_loi_cau_hoi_cac_khoa_theo_ke_hoach(bang_mau):
    kq = tra_loi_cau_hoi(bang_mau)
    assert len(kq) >= 3
    assert kq["so_nam_tang_cham_nam"] == 2
    assert kq["he_so_chi_y_te_cong_thuc_nam"] == pytest.approx(2.0)
    assert 0.0 <= kq["ty_le_dong_thoi_nam"] <= 1.0
    assert kq["nhom_benh_dong_gop_lon_nhat_nam"] == "khong_lay"  # -11 so voi -4
 
 
def test_tra_loi_cau_hoi_bang_rong(bang_mau):
    with pytest.raises(BangRongError):
        tra_loi_cau_hoi(bang_mau.iloc[0:0])
 
 
def test_tra_loi_cau_hoi_thieu_cot_bat_buoc(bang_mau):
    with pytest.raises(ThieuCotError) as loi:
        tra_loi_cau_hoi(bang_mau.drop(columns="tuoi_tho"))
    assert loi.value.cot_thieu == ["tuoi_tho"]
 
 
def test_tra_loi_cau_hoi_cot_toan_thieu(bang_mau):
    with pytest.raises(CotRongError):
        tra_loi_cau_hoi(bang_mau.assign(chi_y_te_cong_binh_quan_usd=float("nan")))
 
 
def test_thieu_dong_nhom_tong_bao_loi(bang_mau, tham_so):
    with pytest.raises(LoiDuAn):
        PhanTichChiYTe(bang_mau[bang_mau["nhom_benh"] != "tat_ca"], tham_so)
 
 
def test_tham_so_tu_cau_hinh_doc_yaml_that():
    ts = ThamSoPhanTich.tu_cau_hinh(CauHinh.tu_tep("cau_hinh.yaml"))
    assert ts.phan_vi_tang_it == 0.25
    assert ts.phan_vi_giam_it == 0.25
    assert ts.cac_giai_doan[0] == (2000, 2004)   # so_nam_moi_giai_doan: 5
    assert ts.cac_giai_doan[-1] == (2020, 2023)
 
 
def test_phan_tich_khong_sua_bang_goc(bang_mau, tham_so):
    truoc = bang_mau.copy()
    PhanTichChiYTe(bang_mau, tham_so).tra_loi()
    pd.testing.assert_frame_equal(bang_mau, truoc)
 