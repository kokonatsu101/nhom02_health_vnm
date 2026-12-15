"""Kiem thu giao dien nap_du_lieu."""

import pandas as pd
import pytest
from pandas.testing import assert_frame_equal


def test_nap_du_lieu_thuong(api, kho_raw):
    """Nap day du cac dong, khong loc truoc pham vi nghien cuu."""
    bang = api.nap_du_lieu(kho_raw)

    assert len(bang) == 37
    assert bang["nguon"].value_counts().to_dict() == {
        "gbd": 26,
        "who": 11,
    }
    assert "1990" in set(bang["nam"].astype(str))
    assert "TEST_TEXT" in set(bang["ma_chi_so_who"].dropna())


def test_nap_du_lieu_thieu_tep(api, loi, kho_raw, cau_hinh_mau):
    """Nguon bat buoc khong ton tai phai bao loi."""
    cau_hinh_mau.duong_dan_nguon("who").unlink()

    with pytest.raises(loi.NguonDuLieuError):
        api.nap_du_lieu(kho_raw)


def test_nap_du_lieu_csv_rong(api, loi, kho_raw, cau_hinh_mau):
    """CSV khong co noi dung phai bao BangRongError."""
    cau_hinh_mau.duong_dan_nguon("gbd").write_text(
        "",
        encoding="utf-8",
    )

    with pytest.raises(loi.BangRongError):
        api.nap_du_lieu(kho_raw)


def test_nap_du_lieu_thieu_cot(api, loi, kho_raw, cau_hinh_mau):
    """Thieu cot bat buoc phai bao ThieuCotError."""
    tep = cau_hinh_mau.duong_dan_nguon("gbd")
    bang = pd.read_csv(tep).drop(columns="val")
    bang.to_csv(tep, index=False)

    with pytest.raises(loi.ThieuCotError):
        api.nap_du_lieu(kho_raw)


def test_nap_du_lieu_khong_sua_nguon(api, kho_raw):
    """Cac CSV nguon phai nguyen ven sau khi nap."""
    truoc = {
        tep: tep.read_bytes()
        for tep in kho_raw.glob("*.csv")
    }

    api.nap_du_lieu(kho_raw)

    sau = {
        tep: tep.read_bytes()
        for tep in kho_raw.glob("*.csv")
    }
    assert sau == truoc


def test_nap_du_lieu_hai_lan_giong_nhau(api, kho_raw):
    """Hai lan nap cung nguon cho ket qua giong nhau."""
    assert_frame_equal(
        api.nap_du_lieu(kho_raw),
        api.nap_du_lieu(kho_raw),
    )
