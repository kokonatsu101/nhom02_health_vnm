from __future__ import annotations

import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from chi_tieu_y_te.cau_hinh import CauHinh  
from chi_tieu_y_te.lam_sach import lam_sach, thong_ke_lam_sach
from chi_tieu_y_te.lop_co_so import (BangRongError, CotRongError, LoiDuAn, ThieuCotError)

THU_MUC_MAU = Path(__file__).resolve().parent / "du_lieu_mau"
YAML_MAU = THU_MUC_MAU / "cau_hinh_mau.yaml"
COT = ["nam", "gioi_tinh", "nhom_benh", "gia_tri_gbd", "can_duoi_gbd", 
       "can_tren_gbd", "ma_chi_so_who", "ten_chieu", "gia_tri_so_who", 
       "gia_tri_chuoi_who", "can_duoi_who", "can_tren_who"]

TUOI_THO, CHI_YTE = "WHOSIS_000001", "GHED_GGHE-D_pc_US_SHA2011"
RAC = ["abc", "No", "", " ", "10 to 50", "NaN", "--"]

def _who(ma, nam, chieu, so, chuoi, duoi=None, tren=None):
    """Tao mot dong WHO (cot GBD de trong)."""
    return [nam, None, None, None, None, None, ma, chieu, so, chuoi, duoi, tren]

def _gbd(nam, gioi, benh, val, duoi, tren):
    """Tao mot dong GBD (cot WHO de trong)."""
    return [nam, gioi, benh, val, duoi, tren] + [None] * 6

@pytest.fixture(autouse=True)
def dung_cau_hinh_mau(monkeypatch: pytest.MonkeyPatch) -> None:
    """Tro cac ham vo cong khai sang cau_hinh_mau.yaml thay vi cau_hinh.yaml that."""
    monkeypatch.setenv("CAU_HINH_YAML", str(YAML_MAU))

@pytest.fixture
def df_mau() -> pd.DataFrame:
    """Bang mau nho, dap so tinh tay o test_thong_ke_lam_sach_so_tay (chi so dong 0-10).

    Dong 1 trung dong 0; dong 2 thieu so nhung chuoi la 12.5; dong 3 co khoang trang va
    can_duoi_who = "high"; dong 4 chi co chu "No"; dong 5 nam 1980; dong 10 gia_tri_gbd = "abc".
    Con lai sau lam sach: chi so 0, 2, 3, 6, 7, 8, 9.
    """
    benh = "Communicable, maternal, neonatal, and nutritional diseases"
    dong = [
        _who(TUOI_THO, "2000", "Both sexes", "60.5", "60.5", "58.0", "63.0"),
        _who(TUOI_THO, "2000", "Both sexes", "60.5", "60.5", "58.0", "63.0"),
        _who(CHI_YTE, "2001", None, None, "12.5"),
        _who(TUOI_THO, " 2001", "Female ", "62.9", "62.9", "high", "65.2"),
        _who(TUOI_THO, "2002", "Male", None, "No"),
        _who(TUOI_THO, "1980", "Both sexes", "55.0", "55.0", "52.0", "58.0"),
        _gbd("2000", "Both", "All causes", "5000.5", "4800.0", "5200.0"),
        _gbd("2000", "Male", "Injuries", "300.2", "280.0", "320.0"),
        _gbd("2001", "Female", "Non-communicable diseases", "2500.7", "2400.0", "2600.0"),
        _gbd("2001", "Female", benh, "1200.3", "1100.0", "1300.0"),
        _gbd("2001", "Male", "Injuries", "abc", "1.0", "2.0"),
    ]
    return pd.DataFrame(dong, columns=COT, dtype=object)

@pytest.fixture
def cau_hinh() -> CauHinh:
    """Doi tuong CauHinh doc tu cau_hinh_mau.yaml."""
    return CauHinh.tu_tep(YAML_MAU)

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
