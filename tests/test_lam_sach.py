from __future__ import annotations

import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from chi_tieu_y_te.cau_hinh import CauHinh  
from chi_tieu_y_te.lam_sach import (BuocChuanHoaKieu, BuocLamSach, QuyTrinhLamSach,  # noqa: E402
                              lam_sach, thong_ke_lam_sach)
from chi_tieu_y_te.lop_co_so import (BangRongError, CotRongError, LoiDuAn,  # noqa: E402
                               ThieuCotError)

THU_MUC_MAU = Path(__file__).resolve().parent / "du_lieu_mau"
CHI_SO_CON_LAI = [0, 1, 2, 3, 5, 6, 10, 11, 12, 13, 14, 16]


@pytest.fixture(autouse=True)
def dung_cau_hinh_mau(monkeypatch: pytest.MonkeyPatch) -> None:
    """Tro cac ham vo cong khai sang cau_hinh_mau.yaml thay vi cau_hinh.yaml that."""
    monkeypatch.setenv("CAU_HINH_YAML", str(THU_MUC_MAU / "cau_hinh_mau.yaml"))

@pytest.fixture
def df_mau() -> pd.DataFrame:
    """Bang mau doc o dang chuoi, giong bang ma nap.py giao cho lam_sach."""
    return pd.read_csv(THU_MUC_MAU / "ten_file.csv", dtype=str)

@pytest.fixture
def cau_hinh() -> CauHinh:
    """Doi tuong CauHinh doc tu cau_hinh_mau.yaml."""
    return CauHinh.tu_tep(THU_MUC_MAU / "cau_hinh_mau.yaml")

def test_lam_sach_thuong(df_mau: pd.DataFrame) -> None:
    """Truong hop thuong: con 12 dong, dung kieu, nhan da chuan hoa, nam trong moc."""
    ket = lam_sach(df_mau)
    assert len(ket) == 12
    assert ket["nam"].dtype == "int64"
    assert ket["gia_tri_gbd"].dtype == "float64"
    assert ket["gia_tri_so_who"].dtype == "float64"
    assert set(ket["gioi_tinh"].dropna()) <= {"nam", "nu", "chung"}
    assert set(ket["nhom_benh"].dropna()) == {"tat_ca", "truyen_nhiem", 
                                              "khong_lay", "chan_thuong"}
    assert ket["nam"].between(2000, 2023).all()
    assert "nam_co_o_moi_nguon" in ket.columns

def test_lam_sach_giu_nguyen_chi_so(df_mau: pd.DataFrame) -> None:
    """Chi so dong cua cac dong con lai khong bi danh lai (khong reset_index)."""
    ket = lam_sach(df_mau)
    assert list(ket.index) == CHI_SO_CON_LAI

def test_lam_sach_khong_sua_dau_vao(df_mau: pd.DataFrame) -> None:
    """lam_sach khong duoc sua bang dau vao."""
    ban_sao = df_mau.copy(deep=True)
    lam_sach(df_mau)
    pd.testing.assert_frame_equal(df_mau, ban_sao)

def test_lam_sach_hai_lan_bang_nhau(df_mau: pd.DataFrame) -> None:
    """Goi hai lan tren cung mot bang phai cho hai ket qua bang nhau."""
    assert lam_sach(df_mau).equals(lam_sach(df_mau))

def test_lam_sach_khong_ghi_tep(df_mau: pd.DataFrame, tmp_path: Path,
                                monkeypatch: pytest.MonkeyPatch) -> None:
    """lam_sach khong ghi tep: thu muc dang chay van trong sau khi goi."""
    monkeypatch.chdir(tmp_path)
    lam_sach(df_mau)
    assert list(tmp_path.iterdir()) == []
