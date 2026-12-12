"""Kiem thu don vi cho mo-dun nap va ghep du lieu (src/chi_tieu_y_te/nap.py)."""

import logging
from pathlib import Path

import pandas as pd
import pytest

from chi_tieu_y_te.nap import (
    GhepNguon,
    NapChiSoGiaCSV,
    NapGBDCSV,
    NapWHOCSV,
    NguonDuLieuError,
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
    """Kiem tra bao NguonDuLieuError khi tep CSV chi co dong tieu de."""
    tep_rong = tmp_path / "rong.csv"
    tep_rong.write_text(
        "sex_name,age_name,cause_name,metric_name,year,val\n",
        encoding="utf-8",
    )
    with pytest.raises(NguonDuLieuError):
        NapGBDCSV(tep_rong).nap()


def test_thieu_cot_bat_buoc_bao_loi(tmp_path: Path) -> None:
    """Kiem tra bao NguonDuLieuError khi thieu cot bat buoc."""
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
    with pytest.raises(NguonDuLieuError):
        NapGBDCSV(tep_thieu_cot).nap()


def test_cot_toan_gia_tri_thieu_ghi_canh_bao(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """Kiem tra canh bao khi cot chi so gia toan gia tri thieu."""
    tep_cpi = tmp_path / "cpi.csv"
    pd.DataFrame({"nam": [2020, 2021], "chi_so_gia": [None, None]}).to_csv(
        tep_cpi, index=False, encoding="utf-8-sig"
    )

    with caplog.at_level(logging.WARNING, logger="chi_tieu_y_te.nap"):
        df_cpi = NapChiSoGiaCSV(tep_cpi).nap()

    assert len(df_cpi) == 2
    assert any("toan gia tri thieu" in rec.message for rec in caplog.records)
