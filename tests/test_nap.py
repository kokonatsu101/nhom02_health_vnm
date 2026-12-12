"""Kiem thu don vi cho mo-dun nap va ghep du lieu (src/chi_tieu_y_te/nap.py)."""

import logging
from pathlib import Path

import pandas as pd
import pytest

from chi_tieu_y_te.nap import (
    BangRongError,
    CotRongError,
    GhepNguon,
    NapChiSoGiaCSV,
    NapGBDCSV,
    NapWHOCSV,
    NguonDuLieuError,
    ThieuCotError,
    nap_du_lieu,
)


def _tao_gbd_csv(duong_dan: Path, rows: list[dict]) -> Path:
    """Ghi tep CSV mau cho du lieu GBD."""
    df = pd.DataFrame(rows)
    df.to_csv(duong_dan, index=False, encoding="utf-8-sig")
    return duong_dan


def _tao_who_csv(duong_dan: Path, rows: list[dict]) -> Path:
    """Ghi tep CSV mau cho du lieu WHO."""
    df = pd.DataFrame(rows)
    df.to_csv(duong_dan, index=False, encoding="utf-8-sig")
    return duong_dan


def test_nap_gbd_loc_va_bo_cot_hang_so(tmp_path: Path) -> None:
    """Kiem tra NapGBDCSV doi ten cot, bo cot hang so va loc Age-standardized + Rate."""
    tep_gbd = _tao_gbd_csv(
        tmp_path / "gbd.csv",
        [
            {
                "location_name": "Viet Nam",
                "sex_name": "Male",
                "age_name": "Age-standardized",
                "cause_name": "All causes",
                "metric_name": "Rate",
                "year": 2020,
                "val": 25000.0,
            },
            {
                "location_name": "Viet Nam",
                "sex_name": "Male",
                "age_name": "All ages",
                "cause_name": "All causes",
                "metric_name": "Number",
                "year": 2020,
                "val": 99999.0,
            },
        ],
    )

    df = NapGBDCSV(tep_gbd).nap()
    assert len(df) == 1
    assert "ten_dia_diem" not in df.columns
    assert df.loc[df.index[0], "gioi_tinh"] == "nam"
    assert df.loc[df.index[0], "nam"] == 2020
    assert df.loc[df.index[0], "gia_tri_gbd"] == 25000.0


def test_ghep_nguon_va_ghi_nhat_ky_khoa_lech(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """Kiem tra GhepNguon ghep dung khoa va ghi log khi co khoa khong khop."""
    tep_gbd = _tao_gbd_csv(
        tmp_path / "gbd.csv",
        [
            {
                "sex_name": "Male",
                "age_name": "Age-standardized",
                "cause_name": "All causes",
                "metric_name": "Rate",
                "year": 2020,
                "val": 24000.0,
            },
            {
                "sex_name": "Female",
                "age_name": "Age-standardized",
                "cause_name": "All causes",
                "metric_name": "Rate",
                "year": 2021,
                "val": 21000.0,
            },
        ],
    )
    tep_who = _tao_who_csv(
        tmp_path / "who.csv",
        [
            {
                "GHO (CODE)": "WHOSIS_000001",
                "YEAR (DISPLAY)": 2020,
                "DIMENSION (NAME)": "Male",
                "Numeric": 71.5,
            },
            {
                "GHO (CODE)": "GHED_GGHE-D_pc_US_SHA2011",
                "YEAR (DISPLAY)": 2020,
                "DIMENSION (NAME)": None,
                "Numeric": 85.0,
            },
        ],
    )

    with caplog.at_level(logging.INFO, logger="chi_tieu_y_te.nap"):
        bo_ghep = GhepNguon(NapGBDCSV(tep_gbd), NapWHOCSV(tep_who))
        ket_qua = bo_ghep.ghep()

    assert len(ket_qua) == 2
    assert "tuoi_tho" in ket_qua.columns
    assert "chi_y_te_cong_binh_quan_usd" in ket_qua.columns
    assert bo_ghep.so_khoa_khong_khop["gbd_khong_khop_who"] == 1
    assert any("Doi chieu khoa" in rec.message for rec in caplog.records)

    df_ham = nap_du_lieu(tep_gbd, tep_who)
    assert df_ham.shape == ket_qua.shape


def test_tep_khong_ton_tai_bao_loi(tmp_path: Path) -> None:
    """Kiem tra bao NguonDuLieuError khi duong dan tep khong ton tai."""
    with pytest.raises(NguonDuLieuError):
        NapGBDCSV(tmp_path / "khong_co.csv").nap()


def test_bang_rong_bao_loi(tmp_path: Path) -> None:
    """Kiem tra bao BangRongError khi tep CSV chi co dong tieu de."""
    tep_rong = tmp_path / "rong.csv"
    tep_rong.write_text(
        "sex_name,age_name,cause_name,metric_name,year,val\n",
        encoding="utf-8",
    )
    with pytest.raises(BangRongError):
        NapGBDCSV(tep_rong).nap()


def test_thieu_cot_bat_buoc_bao_loi(tmp_path: Path) -> None:
    """Kiem tra bao ThieuCotError khi thieu cot bat buoc."""
    tep_thieu_cot = _tao_gbd_csv(
        tmp_path / "thieu_cot.csv",
        [
            {
                "sex_name": "Male",
                "age_name": "Age-standardized",
                "cause_name": "All causes",
                "metric_name": "Rate",
                "year": 2020,
            }
        ],
    )
    with pytest.raises(ThieuCotError):
        NapGBDCSV(tep_thieu_cot).nap()


def test_cot_toan_gia_tri_thieu_bao_loi(tmp_path: Path) -> None:
    """Cot bat buoc toan gia tri thieu thi bao CotRongError."""
    tep = _tao_who_csv(tmp_path / "cpi.csv", [{"nam": 2020, "chi_so_gia": None}])
    with pytest.raises(CotRongError):
        NapChiSoGiaCSV(tep).nap()


def _gbd_mau(tmp_path: Path) -> Path:
    """Tao tep GBD mot dong."""
    dong = {
        "sex_name": "Male",
        "age_name": "Age-standardized",
        "cause_name": "All causes",
        "metric_name": "Rate",
        "year": 2020,
        "val": 1.0,
    }
    return _tao_gbd_csv(tmp_path / "gbd_mau.csv", [dong])


def _dong_who(ma: str, gioi: str | None, so: float | None, chuoi: str = "") -> dict:
    """Tao mot dong WHO mau."""
    return {
        "GHO (CODE)": ma,
        "YEAR (DISPLAY)": 2020,
        "DIMENSION (NAME)": gioi,
        "Numeric": so,
        "Value": chuoi,
    }


TUOI_THO = "WHOSIS_000001"
CHI_CONG = "GHED_GGHE-D_pc_US_SHA2011"


def test_chi_so_gia_trung_nam_bao_loi(tmp_path: Path) -> None:
    """Nam bi lap trong chi so gia khong duoc lam nhan doi dong."""
    tep = _tao_who_csv(
        tmp_path / "cpi.csv",
        [{"nam": 2020, "chi_so_gia": 100}, {"nam": 2020, "chi_so_gia": 105}],
    )
    with pytest.raises(NguonDuLieuError):
        NapChiSoGiaCSV(tep).nap()


def test_chi_so_vua_co_vua_thieu_gioi_tinh(tmp_path: Path) -> None:
    """Mot ma chi so chi sinh ra mot cot."""
    who = _tao_who_csv(
        tmp_path / "who.csv",
        [_dong_who(CHI_CONG, None, 100.0), _dong_who(CHI_CONG, "Male", 90.0)],
    )
    df = nap_du_lieu(_gbd_mau(tmp_path), who)
    assert [c for c in df.columns if c.startswith("chi_y_te")] == [
        "chi_y_te_cong_binh_quan_usd"
    ]


def test_gia_tri_chi_co_o_cot_value(tmp_path: Path) -> None:
    """Numeric trong thi lay Value."""
    who = _tao_who_csv(
        tmp_path / "who.csv",
        [
            _dong_who(TUOI_THO, "Male", 71.5),
            _dong_who(CHI_CONG, None, None, "180"),
        ],
    )
    df = nap_du_lieu(_gbd_mau(tmp_path), who)
    assert df["chi_y_te_cong_binh_quan_usd"].iloc[0] == 180


def test_who_trung_khoa_mau_thuan_bao_loi(tmp_path: Path) -> None:
    """Cung khoa nhung khac gia tri thi bao loi."""
    who = _tao_who_csv(
        tmp_path / "who.csv",
        [_dong_who(TUOI_THO, "Male", 71.5), _dong_who(TUOI_THO, "Male", 60.0)],
    )
    with pytest.raises(NguonDuLieuError):
        NapWHOCSV(who).nap()


def test_who_thieu_cot_gia_tri_bao_loi(tmp_path: Path) -> None:
    """WHO khong co Numeric va Value."""
    who = _tao_who_csv(
        tmp_path / "who.csv", [{"GHO (CODE)": TUOI_THO, "YEAR (DISPLAY)": 2020}]
    )
    with pytest.raises(ThieuCotError):
        NapWHOCSV(who).nap()


def test_bang_rong_sau_khi_loc_bao_loi(tmp_path: Path) -> None:
    """Khong con dong nao sau khi loc ma chi so."""
    who = _tao_who_csv(tmp_path / "who.csv", [_dong_who("KHAC", None, 1.0)])
    with pytest.raises(BangRongError):
        NapWHOCSV(who).nap()


def test_ghep_thieu_tep_bao_loi(tmp_path: Path) -> None:
    """GhepNguon bao loi khi tep WHO khong ton tai."""
    with pytest.raises(NguonDuLieuError):
        nap_du_lieu(_gbd_mau(tmp_path), tmp_path / "khong_co.csv")


def test_tach_ba_bang_khong_lap(tmp_path: Path) -> None:
    """Ba bang co khoa duy nhat."""
    who = _tao_who_csv(
        tmp_path / "who.csv",
        [_dong_who(TUOI_THO, "Male", 71.5), _dong_who(CHI_CONG, None, 85.0)],
    )
    ba_bang = GhepNguon.tach_ba_bang(nap_du_lieu(_gbd_mau(tmp_path), who))
    assert set(ba_bang) == {"tuoi_tho", "chi_tieu", "daly"}
    assert [len(b) for b in ba_bang.values()] == [1, 1, 1]
