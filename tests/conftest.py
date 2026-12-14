"""Cac fixture dung chung, khong doc hai dataset that cua du an."""

from __future__ import annotations

import sys
from importlib import import_module
from pathlib import Path

import pandas as pd
import pytest
import yaml


# Phai them src ngay khi pytest doc conftest.py.
# Neu doi den luc fixture chay thi cac import o dau test_nap.py
# da xay ra truoc do.
GOC_DU_AN = Path(__file__).resolve().parents[1]
THU_MUC_SRC = str(GOC_DU_AN / "src")

if THU_MUC_SRC not in sys.path:
    sys.path.insert(0, THU_MUC_SRC)


@pytest.fixture
def noi_dung_yaml():
    """Doc mot ban cau hinh moi cho moi test."""
    tep = GOC_DU_AN / "cau_hinh.yaml"
    return yaml.safe_load(tep.read_text(encoding="utf-8-sig"))


@pytest.fixture
def cau_hinh_mau(monkeypatch, tmp_path, noi_dung_yaml):
    """Tao cau hinh rieng va dat lam cau hinh hien hanh.

    Monkeypatch tu khoi phuc cau hinh hien hanh sau moi test.
    """
    CauHinh = import_module("chi_tieu_y_te.cau_hinh").CauHinh
    du_lieu = noi_dung_yaml

    du_lieu["tham_so"].update({
        "nam_bat_dau": 2000,
        "nam_ket_thuc": 2002,
        "nam_goc_gia": 2002,
        "so_nam_moi_giai_doan": 3,
        "nam_loai_tru": [],
        "dieu_chinh_gia": False,
    })

    du_lieu["nguon"]["gbd"]["duong_dan"] = "data/raw/gbd.csv"
    du_lieu["nguon"]["who"]["duong_dan"] = "data/raw/who.csv"
    du_lieu["nguon"]["chi_so_gia"]["bat_buoc"] = False

    ch = CauHinh(du_lieu, tmp_path / "kho_mau")
    monkeypatch.setattr(CauHinh, "_hien_hanh", ch)
    return ch


@pytest.fixture
def api(cau_hinh_mau):
    """Tra ve goi cong khai voi cau hinh mau da duoc thiet lap."""
    return import_module("chi_tieu_y_te")


@pytest.fixture
def loi(cau_hinh_mau):
    """Tra ve mo-dun ngoai le cua chuong trinh."""
    return import_module("chi_tieu_y_te.lop_co_so")


@pytest.fixture
def bang_phan_tich():
    """Doc bang nghien cuu gia lap co tong DALY bang tong ba nhom."""
    tep = (
        Path(__file__).resolve().parent
        / "du_lieu_mau"
        / "phan_tich_mau.csv"
    )
    return pd.read_csv(tep)


@pytest.fixture
def bang_lam_sach():
    """Doc bang dai mau, giu dang chuoi de kiem thu lam sach."""
    tep = (
        Path(__file__).resolve().parent
        / "du_lieu_mau"
        / "lam_sach_mau.csv"
    )
    return pd.read_csv(tep, dtype="string")


@pytest.fixture
def kho_raw(cau_hinh_mau, bang_phan_tich):
    """Tao hai CSV nguon trong thu muc tam.

    GBD co them mot dong ngoai pham vi va mot ban sao.
    WHO co them chi so dang chu va mot ban sao.
    """
    ch = cau_hinh_mau
    raw = ch.duong_dan("raw")
    raw.mkdir(parents=True, exist_ok=True)

    gioi = {
        "nam": (1, "Male"),
        "nu": (2, "Female"),
    }
    benh = {
        "tat_ca": (294, "All causes"),
        "truyen_nhiem": (
            295,
            "Communicable, maternal, neonatal, and nutritional diseases",
        ),
        "khong_lay": (409, "Non-communicable diseases"),
        "chan_thuong": (687, "Injuries"),
    }

    cac_dong = []
    for _, d in bang_phan_tich.iterrows():
        ma_gioi, ten_gioi = gioi[d["gioi_tinh"]]
        ma_benh, ten_benh = benh[d["nhom_benh"]]
        val = float(d["daly_chuan_hoa_tuoi"])

        cac_dong.append({
            "population_group_id": 1,
            "population_group_name": "All Population",
            "measure_id": 2,
            "measure_name": "DALYs (Disability-Adjusted Life Years)",
            "location_id": 20,
            "location_name": "Viet Nam",
            "sex_id": ma_gioi,
            "sex_name": ten_gioi,
            "age_id": 27,
            "age_name": "Age-standardized",
            "cause_id": ma_benh,
            "cause_name": ten_benh,
            "metric_id": 3,
            "metric_name": "Rate",
            "year": int(d["nam"]),
            "val": val,
            "upper": val + 10,
            "lower": max(0, val - 10),
        })

    gbd = pd.DataFrame(cac_dong)

    ngoai = gbd.iloc[[0]].copy()
    ngoai["year"] = 1990
    ngoai["age_id"] = 1
    ngoai["age_name"] = "<5 years"
    ngoai["metric_id"] = 1
    ngoai["metric_name"] = "Number"

    gbd = pd.concat(
        [gbd, ngoai, gbd.iloc[[0]]],
        ignore_index=True,
    )
    gbd.to_csv(ch.duong_dan_nguon("gbd"), index=False)

    def dong_who(nam, ma, ten, numeric, value, gioi_tinh=None):
        """Tao ban ghi WHO voi day du cac cot nguon."""
        return {
            "GHO (CODE)": ma,
            "GHO (DISPLAY)": ten,
            "GHO (URL)": "",
            "YEAR (DISPLAY)": nam,
            "STARTYEAR": nam,
            "ENDYEAR": nam,
            "REGION (CODE)": "WPR",
            "REGION (DISPLAY)": "Western Pacific",
            "COUNTRY (CODE)": "VNM",
            "COUNTRY (DISPLAY)": "Viet Nam",
            "DIMENSION (TYPE)": "SEX" if gioi_tinh else "",
            "DIMENSION (CODE)": (
                {"nam": "SEX_MLE", "nu": "SEX_FMLE"}[gioi_tinh]
                if gioi_tinh else ""
            ),
            "DIMENSION (NAME)": (
                gioi[gioi_tinh][1] if gioi_tinh else ""
            ),
            "Numeric": numeric,
            "Value": value,
            "Low": "",
            "High": "",
        }

    cac_dong = []
    tuoi_tho = bang_phan_tich.drop_duplicates(["nam", "gioi_tinh"])

    for _, d in tuoi_tho.iterrows():
        val = str(d["tuoi_tho"])
        cac_dong.append(dong_who(
            int(d["nam"]),
            "WHOSIS_000001",
            "Life expectancy",
            val,
            val,
            d["gioi_tinh"],
        ))

    cac_dong[0]["Numeric"] = ""
    cac_dong[0]["Value"] = "70 [69-71]"

    for _, d in bang_phan_tich.drop_duplicates("nam").iterrows():
        val = str(d["chi_y_te_cong_binh_quan_usd"])
        cac_dong.append(dong_who(
            int(d["nam"]),
            "GHED_GGHE-D_pc_US_SHA2011",
            "Public health spending",
            val,
            val,
        ))

    cac_dong.append(
        dong_who(1995, "TEST_TEXT", "Text indicator", "", "Yes")
    )
    cac_dong.append(dict(cac_dong[0]))

    pd.DataFrame(cac_dong).to_csv(
        ch.duong_dan_nguon("who"),
        index=False,
    )
    return raw
